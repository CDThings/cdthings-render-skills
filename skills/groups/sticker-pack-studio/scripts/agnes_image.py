#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agnes Image 批量生成（表情包 Stage 0 底图 / 清水印 / 重出）—— Agnes 一统基调下的默认通道。

走用户自己的 Agnes 系列模型（agnes-image-2.5-flash），不走 WorkBuddy 自带图像生成。
- 图生图：把锚点图（角色风格基准）base64 进 extra_body.image，保持角色一致。
- 文生图：不传参考图即可。
- 响应 b64_json 直返；字段有时叫 b64_json 有时叫 url，按前缀自动分支解析。
- 503/429/402 都当"通道阻塞"持续退避重试（用户 Agnes 额度不限，刷额度无意义）。

依赖：AGNES_API_KEY 环境变量（或项目根 .env，脚本启动时自动加载，无需每次手填）。Pillow 非必需（纯 stdlib 解析 base64）。

用法：
  python agnes_image.py --anchor 01.png --out 生成/ --ids 01 02 03
      # 文生图批量（每个 id 一条 prompt，prompt 取自 themes.json 的 prompt 字段）
  python agnes_image.py --themes themes_list.json --out 生成/ --ids 02 08 09
      # 图生图批量（以 anchor 为参考，保持角色一致）
  python agnes_image.py --regen 08 --anchor 01.png --out 生成/ --prompt "把图中角色...摆烂..."
      # 单张重出
  python agnes_image.py --clean 01 03 --out 生成/
      # 清水印（以原图为参考，移除 AI 水印）
"""
import os, sys, json, base64, time, argparse, urllib.request, urllib.error

EP = "https://apihub.agnes-ai.com/v1/images/generations"
MODEL = os.environ.get("AGNES_MODEL_IMAGE", "agnes-image-2.5-flash")
CLEAN_PROMPT = ("移除图片中所有 AI 生成水印、logo、文字标记和角落的小字，"
                "保留画面中角色主体与装饰元素不变，背景保持干净白底。")


def load_dotenv(path=".env"):
    """轻量 .env 加载器（不覆盖已存在的环境变量）。找不到文件就静默跳过。"""
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip()
            if k and k not in os.environ:
                os.environ[k] = v


def b64datauri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def post(payload, key, timeout=360):
    req = urllib.request.Request(EP, data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def generate(key, prompt, out_png, ref_png=None, size="1K", ratio="1:1", refs=None):
    """单张生成，通道阻塞退避。返回 True/False。refs 为多锚点列表（优先于 ref_png）。"""
    payload = {"model": MODEL, "prompt": prompt, "size": size, "ratio": ratio,
               "extra_body": {"response_format": "b64_json"}}
    rs = refs or ([ref_png] if ref_png else [])
    if rs:
        payload["extra_body"]["image"] = [b64datauri(p) for p in rs]
    backoff = 5
    attempt = 0
    while True:
        attempt += 1
        try:
            data = post(payload, key, timeout=360)
            item = (data.get("data") or [{}])[0]
            val = item.get("b64_json") or item.get("url")
            if not val:
                raise RuntimeError("no image in response: " + json.dumps(item)[:200])
            if val.startswith("data:"):
                raw = base64.b64decode(val.split(",", 1)[1])
            elif val.startswith("http"):
                with urllib.request.urlopen(val, timeout=120) as r:
                    raw = r.read()
            else:
                raw = base64.b64decode(val)  # 裸 base64（Agnes 有时把 base64 放 url 字段）
            with open(out_png, "wb") as f:
                f.write(raw)
            print("[OK] %s -> %s (%dKB)" % (os.path.basename(out_png), os.path.basename(out_png), len(raw) // 1024), flush=True)
            return True
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")
            if e.code in (429, 503, 402):
                # 429 限流 / 503 队列满 / 402 通道预校验抖动 —— 全是"通道阻塞"，退避后重试，不跳号
                time.sleep(backoff)
                backoff = min(backoff + 5, 60)
                print("[%d] %s channel-blocked, backoff %ds (attempt %d)" % (e.code, os.path.basename(out_png), backoff, attempt), flush=True)
            else:
                print("[HTTP %d] %s: %s" % (e.code, os.path.basename(out_png), body[:200]), flush=True)
                time.sleep(10)
        except Exception as ex:
            print("[ERR] %s: %s" % (os.path.basename(out_png), ex), flush=True)
            time.sleep(10)


def load_themes(path):
    """themes.json(dict) 或 themes_list.json(list) 都能读，统一成 {id: prompt}。"""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = {}
    if isinstance(data, list):
        for it in data:
            out[str(it["id"])] = it.get("prompt", "")
    elif isinstance(data, dict):
        # 阴阳怪气/小委屈的 dict 形式：{"02": {...}, "names": {...}, "titles": {...}}
        for k, v in data.items():
            if isinstance(v, dict) and "prompt" in v:
                out[k] = v["prompt"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="输出目录（底图落 NN.png）")
    ap.add_argument("--ids", nargs="*", default=None, help="要生成的编号；缺省=全部")
    ap.add_argument("--anchor", default=None, help="锚点参考图（图生图保持角色一致）")
    ap.add_argument("--themes", default=None, help="themes.json / themes_list.json（取 prompt 字段）")
    ap.add_argument("--regen", default=None, help="单张重出的编号")
    ap.add_argument("--prompt", default=None, help="配 --regen 的单张 prompt")
    ap.add_argument("--clean", default=None, help="清水印编号（逗号或空格分隔），以原图为参考")
    ap.add_argument("--refs", nargs="*", default=None, help="多锚点参考图列表（优先于 --anchor）")
    ap.add_argument("--size", default="1K")
    ap.add_argument("--ratio", default="1:1")
    ap.add_argument("--env", default=".env", help=".env 路径（启动时自动加载；传 '' 禁用）")
    args = ap.parse_args()

    if args.env:
        load_dotenv(args.env)
    key = os.environ.get("AGNES_API_KEY", "")
    if not key:
        print("AGNES_API_KEY not set (set it or put in .env)"); sys.exit(1)
    os.makedirs(args.out, exist_ok=True)

    themes = load_themes(args.themes) if args.themes else {}

    # 1) 单张重出
    if args.regen:
        p = args.prompt or themes.get(args.regen, "")
        if not p:
            print("no prompt for regen %s (need --prompt or --themes)" % args.regen); sys.exit(1)
        generate(key, p, os.path.join(args.out, args.regen + ".png"), ref_png=args.anchor,
                 size=args.size, ratio=args.ratio, refs=args.refs)

    # 2) 清水印
    if args.clean:
        for mid in args.clean.replace(" ", ",").split(","):
            p = os.path.join(args.out, mid + ".png")
            generate(key, CLEAN_PROMPT, p, ref_png=p)
            time.sleep(3)

    # 3) 批量
    if not args.regen and not args.clean:
        ids = [str(i).zfill(2) for i in args.ids] if args.ids else \
              (sorted(themes.keys()) if themes else [])
        if not ids:
            print("no ids to generate (pass --ids or --themes)"); sys.exit(1)
        for mid in ids:
            p = themes.get(mid, "")
            if not p:
                print("[skip] %s no prompt (add to themes)" % mid); continue
            out = os.path.join(args.out, mid + ".png")
            if os.path.exists(out):
                print("[skip] %s exists" % mid); continue
            generate(key, p, out, ref_png=args.anchor, size=args.size, ratio=args.ratio)
            time.sleep(3)

    print("=== done ===")


if __name__ == "__main__":
    main()
