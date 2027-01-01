#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agnes Image 2.5 出图层 —— ai-holo-card 技能的唯一出图通道。

走用户自有 Agnes 模型（apihub.agnes-ai.com），不耗 WorkBuddy 自带额度。

设计要点：
1. **密钥不硬编码**。只从环境变量 AGNES_API_KEY 或项目 .env 读取，读不到就报错退出。
   （历史脚本 gen_layers.py / gen_pair.py 曾把 key 明文写进源码，现已废弃。）
2. **响应解析三分支**：Agnes 返回的 base64 有时在 b64_json、有时在 url，
   且 base64 可能带 data: 前缀、可能是 http URL、也可能是裸 base64。
3. **通道阻塞退避**：429/503/402 一律当"通道阻塞"，退避后重试，不跳号。
4. **三层任务模式**：
   - layer   —— 单张出图（subject / background / effects 等）
   - pair    —— A/B 双形态（B 以 A 为参考做图生图编辑，锁身份与构图）
   - batch   —— 按 tasks.json 批量出图

用法：
  # 单张（文生图）
  python agnes_gen.py --mode layer --out assets/background.png \
      --prompt "..." --size 2K --ratio 2:3

  # 单张（以参考图做图生图，锁角色一致性）
  python agnes_gen.py --mode layer --out assets/subject_full.png \
      --prompt "..." --ref assets/anchor.png --size 2K --ratio 2:3

  # A/B 双形态：B 由 A 编辑而来
  python agnes_gen.py --mode pair --project <dir> \
      --prompt-a "..." --prompt-b "..." --size 2K --ratio 2:3

  # 批量
  python agnes_gen.py --mode batch --project <dir> --tasks tasks.json
"""
import os, sys, json, base64, time, argparse, urllib.request, urllib.error
from pathlib import Path

EP = "https://apihub.agnes-ai.com/v1/images/generations"
MODEL = os.environ.get("AGNES_MODEL_IMAGE", "agnes-image-2.5-flash")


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


def resolve_key(env_path=".env"):
    """按 项目 .env → 上级目录 .env → 环境变量 的顺序找密钥。"""
    here = Path.cwd()
    for cand in [Path(env_path), here / ".env", here.parent / ".env"]:
        if cand.is_file():
            load_dotenv(str(cand))
    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        print("AGNES_API_KEY not found. Set the env var or put it in the project .env.", file=sys.stderr)
        sys.exit(1)
    return key


def decode_response(data):
    """从 Agnes 响应里取出图片二进制。兼容 b64_json/url × data:/http/裸 base64。"""
    item = (data.get("data") or [{}])[0]
    val = item.get("b64_json") or item.get("url")
    if not val:
        raise RuntimeError("no image in response: " + json.dumps(item)[:200])
    if val.startswith("data:"):
        return base64.b64decode(val.split(",", 1)[1])
    if val.startswith("http"):
        with urllib.request.urlopen(val, timeout=180) as r:
            return r.read()
    return base64.b64decode(val)


def generate(key, prompt, out_png, ref_png=None, size="2K", ratio="2:3", timeout=420):
    """出单张图。通道阻塞持续退避重试。返回 True。"""
    payload = {"model": MODEL, "prompt": prompt, "size": size, "ratio": ratio,
               "extra_body": {"response_format": "b64_json"}}
    if ref_png:
        payload["extra_body"]["image"] = [b64datauri(ref_png)]
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    backoff = 5
    attempt = 0
    while True:
        attempt += 1
        try:
            req = urllib.request.Request(
                EP, data=json.dumps(payload).encode("utf-8"),
                headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = decode_response(json.loads(r.read().decode("utf-8")))
            out_png.write_bytes(raw)
            try:
                from PIL import Image
                import io
                im = Image.open(io.BytesIO(raw))
                print("[OK] %s %dx%d mode=%s (%dKB)" % (
                    out_png.name, im.width, im.height, im.mode, len(raw) // 1024), flush=True)
            except Exception:
                print("[OK] %s (%dKB)" % (out_png.name, len(raw) // 1024), flush=True)
            return True
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")
            if e.code in (429, 503, 402):
                time.sleep(backoff)
                backoff = min(backoff + 5, 60)
                print("[%d] %s channel-blocked, backoff %ds (attempt %d)" % (
                    e.code, out_png.name, backoff, attempt), flush=True)
            else:
                print("[HTTP %d] %s: %s" % (e.code, out_png.name, body[:300]), flush=True)
                time.sleep(10)
        except Exception as ex:
            print("[ERR] %s: %s" % (out_png.name, ex), flush=True)
            time.sleep(10)


def run_layer(key, args):
    out = Path(args.out)
    if out.exists() and not args.force:
        print("[skip] %s exists" % out)
        return
    generate(key, args.prompt, out, ref_png=args.ref, size=args.size, ratio=args.ratio)


def run_pair(key, args):
    """A 先出，B 以 A 为参考做图生图编辑 —— 这是锁身份与构图的关键。"""
    proj = Path(args.project)
    assets = proj / "assets"
    a_path = assets / "image_a.png"
    b_path = assets / "image_b.png"
    if a_path.exists() and not args.force:
        print("[skip] %s exists" % a_path)
    else:
        generate(key, args.prompt_a, a_path, size=args.size, ratio=args.ratio)
        time.sleep(5)
    if b_path.exists() and not args.force:
        print("[skip] %s exists" % b_path)
        return
    if not a_path.exists():
        print("image_a.png missing; cannot derive image_b.png from it", file=sys.stderr)
        sys.exit(1)
    generate(key, args.prompt_b, b_path, ref_png=a_path, size=args.size, ratio=args.ratio)


def run_batch(key, args):
    """tasks.json 格式：
       [{"id": "subject", "out": "assets/subject_full.png", "prompt": "...",
         "ref": "assets/anchor.png", "size": "2K", "ratio": "2:3"}, ...]
    """
    proj = Path(args.project)
    tasks = json.loads((proj / args.tasks).read_text(encoding="utf-8"))
    for t in tasks:
        out = proj / t["out"]
        if out.exists() and not args.force:
            print("[skip] %s exists" % t["out"])
            continue
        generate(key, t["prompt"], out,
                 ref_png=(proj / t["ref"]) if t.get("ref") else None,
                 size=t.get("size", args.size), ratio=t.get("ratio", args.ratio))
        time.sleep(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["layer", "pair", "batch"], default="layer")
    ap.add_argument("--project", default=".", help="卡片项目目录（pair/batch 用）")
    ap.add_argument("--out", help="单张输出路径（layer 用）")
    ap.add_argument("--prompt", help="单张提示词（layer 用）")
    ap.add_argument("--ref", help="参考图路径（layer 用，图生图）")
    ap.add_argument("--prompt-a", help="A 帧提示词（pair 用）")
    ap.add_argument("--prompt-b", help="B 帧提示词（pair 用，以 A 为参考）")
    ap.add_argument("--tasks", default="tasks.json", help="批量任务清单（batch 用）")
    ap.add_argument("--size", default="2K")
    ap.add_argument("--ratio", default="2:3")
    ap.add_argument("--env", default=".env", help=".env 路径；传 '' 禁用自动加载")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的输出")
    args = ap.parse_args()

    if args.env:
        load_dotenv(args.env)
    key = resolve_key(args.env or ".env")

    if args.mode == "layer":
        if not args.out or not args.prompt:
            ap.error("layer 模式需要 --out 与 --prompt")
        run_layer(key, args)
    elif args.mode == "pair":
        if not args.prompt_a or not args.prompt_b:
            ap.error("pair 模式需要 --prompt-a 与 --prompt-b")
        run_pair(key, args)
    else:
        run_batch(key, args)
    print("=== done ===")


if __name__ == "__main__":
    main()
