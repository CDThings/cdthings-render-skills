#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdthings-video-package · Agnes Image 批量出定稿/底图（文生图 + 图生图锚点 + 多锚点参考）。

与 agnes_video.py 同一把 AGNES_API_KEY 通吃。用途：
  - 出角色定稿立绘（文生图，不传参考图）
  - 出带背景的场景图 / 时期图（文生图）
  - 图生图：以锚点图为参考保持角色一致（--anchor 或 --refs 多锚点）
  - 清水印（--clean，移除 AI 水印）
默认走 Agnes（用户额度不限不限量、当前免费），不耗 WorkBuddy 自带额度。

依赖：仅标准库。凭证：AGNES_API_KEY（或 --key / 项目根 .env，启动自动加载）。

用法：
  # 文生图批量（themes.json 的 prompt 字段）
  python agnes_image.py --themes themes.json --out 定稿/ --ids 01 02 03 --size 4K --ratio 16:9
  # 图生图单张重出（多锚点保持角色一致）
  python agnes_image.py --regen 08 --refs 定稿/01.png 定稿/02.png --out 定稿/ --prompt "把图中角色…摆烂…"
  # 清水印
  python agnes_image.py --out 定稿/ --clean 01,03
"""
import os, sys, json, base64, time, argparse, urllib.request, urllib.error

EP = "https://apihub.agnes-ai.com/v1/images/generations"
MODEL = os.environ.get("AGNES_MODEL_IMAGE", "agnes-image-2.5-flash")
CLEAN_PROMPT = ("移除图片中所有 AI 生成水印、logo、文字标记和角落的小字，"
                "保留画面中角色主体与装饰元素不变，背景保持干净。")


def load_dotenv(path=".env"):
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() and k.strip() not in os.environ:
                os.environ[k.strip()] = v.strip()


def b64datauri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def post(payload, key, timeout=360):
    req = urllib.request.Request(EP, data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def generate(key, prompt, out_png, refs=None, size="1K", ratio="1:1"):
    """refs 为参考图列表（图生图/多锚点）；429/503/402 一律退避重试，不跳号。"""
    payload = {"model": MODEL, "prompt": prompt, "size": size, "ratio": ratio,
               "extra_body": {"response_format": "b64_json"}}
    if refs:
        payload["extra_body"]["image"] = [b64datauri(p) for p in refs]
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
                raw = base64.b64decode(val)
            with open(out_png, "wb") as f:
                f.write(raw)
            print("[OK] %s -> %s (%dKB)" % (os.path.basename(out_png), os.path.basename(out_png), len(raw)//1024), flush=True)
            return True
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")
            if e.code in (429, 503, 402):
                time.sleep(backoff); backoff = min(backoff + 5, 60)
                print("[%d] %s channel-blocked, backoff %ds (attempt %d)" % (e.code, os.path.basename(out_png), backoff, attempt), flush=True)
            else:
                print("[HTTP %d] %s: %s" % (e.code, os.path.basename(out_png), body[:200]), flush=True)
                time.sleep(10)
        except Exception as ex:
            print("[ERR] %s: %s" % (os.path.basename(out_png), ex), flush=True)
            time.sleep(10)


def load_themes(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = {}
    if isinstance(data, list):
        for it in data:
            out[str(it["id"])] = it.get("prompt", "")
    elif isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, dict) and "prompt" in v:
                out[k] = v["prompt"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="输出目录（落 NN.png）")
    ap.add_argument("--ids", nargs="*", default=None, help="要生成的编号；缺省=全部")
    ap.add_argument("--refs", nargs="*", default=None, help="多锚点参考图列表（图生图保持角色一致，优先于 --anchor）")
    ap.add_argument("--anchor", default=None, help="单张锚点参考图（--refs 缺省时用）")
    ap.add_argument("--themes", default=None, help="themes.json / themes_list.json（取 prompt 字段）")
    ap.add_argument("--regen", default=None, help="单张重出的编号")
    ap.add_argument("--prompt", default=None, help="配 --regen 的单张 prompt")
    ap.add_argument("--clean", default=None, help="清水印编号（逗号/空格），以原图为参考")
    ap.add_argument("--size", default="1K")
    ap.add_argument("--ratio", default="1:1")
    ap.add_argument("--env", default=".env")
    ap.add_argument("--key", default=None, help="AGNES_API_KEY（优先于环境变量）")
    args = ap.parse_args()

    if args.env:
        load_dotenv(args.env)
    key = args.key or os.environ.get("AGNES_API_KEY", "")
    if not key:
        print("AGNES_API_KEY not set (set it, put in .env, or pass --key)"); sys.exit(1)
    os.makedirs(args.out, exist_ok=True)

    themes = load_themes(args.themes) if args.themes else {}

    if args.regen:
        p = args.prompt or themes.get(args.regen, "")
        if not p:
            print("no prompt for regen %s (need --prompt or --themes)" % args.regen); sys.exit(1)
        refs = args.refs or ([args.anchor] if args.anchor else [])
        generate(key, p, os.path.join(args.out, args.regen + ".png"), refs=refs, size=args.size, ratio=args.ratio)

    if args.clean:
        for mid in args.clean.replace(" ", ",").split(","):
            p = os.path.join(args.out, mid + ".png")
            generate(key, CLEAN_PROMPT, p, refs=[p], size=args.size, ratio=args.ratio)
            time.sleep(3)

    if not args.regen and not args.clean:
        ids = [str(i).zfill(2) for i in args.ids] if args.ids else (sorted(themes.keys()) if themes else [])
        if not ids:
            print("no ids to generate (pass --ids or --themes)"); sys.exit(1)
        for mid in ids:
            p = themes.get(mid, "")
            if not p:
                print("[skip] %s no prompt (add to themes)" % mid); continue
            out = os.path.join(args.out, mid + ".png")
            if os.path.exists(out):
                print("[skip] %s exists" % mid); continue
            refs = args.refs or ([args.anchor] if args.anchor else None)
            generate(key, p, out, refs=refs, size=args.size, ratio=args.ratio)
            time.sleep(3)

    print("=== done ===")


if __name__ == "__main__":
    main()
