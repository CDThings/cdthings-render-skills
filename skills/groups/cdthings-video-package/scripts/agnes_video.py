#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdthings-video-package · Agnes Video 2.5 Flash 视频生成（reference 多图 + keyframe 尾帧衔接）。

本脚本是 cdthings-video-package 技能的核心出片脚本，封装了 Agnes 视频 API 的全部坑：
  - reference 多图模式：把 N 张角色定稿图作为参考图喂进生成（`images`），物种从根上锁死，
    优先级高于 keyframe。多张参考图自动压到 ~1600 宽（3 张上限 30MB，4K 原图会超）。
  - keyframe 模式：首尾帧锁循环（同一张图做 first/last frame），用于表情包式循环。
  - reference 与 keyframe 互斥（API 400）。二者都传时 reference 优先。
  - 429/503/402 当"通道阻塞"退避重试（用户 Agnes 额度不限，不跳号、不刷额度）。
  - 轮询长间隔（15s）避开 429；任务成功从顶层 url 下载 mp4。

依赖：仅标准库（urllib）+ Pillow（可选，用于参考图压缩；无 Pillow 时参考图直传原图，可能超 30MB）。
凭证：AGNES_API_KEY 环境变量（或 --key 参数 / 项目根 .env，脚本启动自动加载）。

用法示例：
  # reference 多图模式（推荐，角色一致性最稳）：三只定稿图 + 每段一个 prompt
  python agnes_video.py --themes themes_fight4.json --refs 定稿/finA.png 定稿/finB.png 定稿/finC.png \
         --out 视频/ --ids h1 h2 h3 h4
  # keyframe 循环模式（表情包）：底图目录 + 首尾帧锁循环
  python agnes_video.py --src 生成/ --out 视频/ --ids 01 02 --seconds 6
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.request, urllib.error
try:
    from PIL import Image
    _HAS_PIL = True
except Exception:
    _HAS_PIL = False


def load_dotenv(path=".env"):
    """轻量 .env 加载器（不覆盖已存在的环境变量）。找不到文件就静默跳过。"""
    if not path or not os.path.isfile(path):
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


def to_data_uri(path, max_side=1600):
    """参考图压到 ~max_side 宽（reference 模式 3 张上限 30MB，4K 原图会超 400）。
    有 Pillow 就压成 1600 宽 PNG（约 1.3MB/张）；没有就直传原图（可能超限，调用方需自查）。"""
    raw = open(path, "rb").read()
    if _HAS_PIL:
        import io
        im = Image.open(io.BytesIO(raw))
        im.thumbnail((max_side, max_side))
        buf = io.BytesIO(); im.save(buf, format="PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return "data:image/png;base64," + base64.b64encode(raw).decode()


API_KEY = os.environ.get("AGNES_API_KEY") or os.environ.get("AGNES_KEY")
BASE = os.environ.get("AGNES_BASE_URL", "https://apihub.agnes-ai.com")
ENDPOINT = BASE + "/v1/videos"
POLL = BASE + "/agnesapi"


def create_task(prompt, cfg, ref_uris=None, keyframe_uri=None, loop_frame=None):
    """reference 多图模式（ref_uris 非空）与 keyframe 模式互斥；都传时 reference 优先。
    loop_frame：首尾帧锁同一张（循环视频）。"""
    body = {"model": cfg["model"], "prompt": prompt, "seconds": cfg["seconds"], "size": cfg["size"]}
    if loop_frame:
        body["mode"] = "keyframe"
        body["first_frame"] = loop_frame
        body["last_frame"] = loop_frame   # 首尾同帧 → 循环播放无跳变
    elif ref_uris:
        body["mode"] = "reference"
        body["images"] = ref_uris         # 多张角色定稿作参考图，物种锁定
        if keyframe_uri:
            body["first_frame"] = keyframe_uri   # reference+尾帧协同：尾帧锁衔接，reference 锁物种
    elif keyframe_uri:
        body["mode"] = "keyframe"
        # keyframe 模式按输入图比例输出，API 不允许带 aspect_ratio（否则 400 invalid_request）
        body["first_frame"] = keyframe_uri
        body["last_frame"] = keyframe_uri
    else:
        raise ValueError("create_task: 需传 ref_uris / keyframe_uri / loop_frame 之一")

    data = json.dumps(body).encode()
    backoff = 5
    for attempt in range(30):
        req = urllib.request.Request(ENDPOINT, data=data,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
        try:
            r = urllib.request.urlopen(req, timeout=60)
            j = json.loads(r.read().decode())
            return j.get("video_id")
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 503, 402) or "queue" in msg or "quota" in msg:
                # 429 限流 / 503 队列满 / 402 通道抖动 / 当日额度用尽后 1 请求每 5 分钟 —— 全当阻塞退避
                print(f"    通道阻塞({e.code if e.code else 0})，{backoff}s 后重试({attempt+1})", flush=True)
                time.sleep(backoff)
                backoff = min(backoff + 5, 40)
                continue
            print(f"    HTTP {e.code}: {msg}", flush=True)
            return None
        except Exception as e:
            print(f"    网络错误 {e}，{backoff}s 后重试", flush=True)
            time.sleep(backoff)
            backoff = min(backoff + 5, 40)
    print("    创建重试耗尽", flush=True)
    return None


def poll(vid, cfg):
    url = f"{POLL}?video_id={vid}&model_name={cfg['model']}"
    for _ in range(180):
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {API_KEY}"})
        try:
            j = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
            st = j.get("status")
            if st == "completed":
                return j.get("url")
            if st in ("failed", "cancelled"):
                print(f"    status={st} error={j.get('error')}", flush=True)
                return None
            time.sleep(15)   # 长间隔，避开 429
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20); continue
            print(f"    poll HTTP {e.code}", flush=True)
            time.sleep(20)
        except Exception as e:
            print(f"    poll err {e}", flush=True)
            time.sleep(20)
    print("    轮询超时", flush=True)
    return None


def download(url, out_path):
    """分块下载 mp4，读超时自动重试，避免大文件一次性 read 被拖垮。"""
    last_err = None
    for attempt in range(5):
        tmp = out_path + ".part"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=300) as r:
                with open(tmp, "wb") as f:
                    while True:
                        chunk = r.read(1024 * 256)
                        if not chunk:
                            break
                        f.write(chunk)
            os.replace(tmp, out_path)
            print(f"    下载 {os.path.getsize(out_path)//1024}KB → {out_path}", flush=True)
            return
        except Exception as e:
            last_err = e
            print(f"    下载失败({attempt+1}/5): {e}，{15*(attempt+1)}s 后重试", flush=True)
            time.sleep(15 * (attempt + 1))
            if os.path.exists(tmp):
                os.remove(tmp)
    print(f"    放弃下载: {last_err}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=None, help="keyframe 底图目录（NN.png）；reference 模式可省")
    ap.add_argument("--out", required=True, help="mp4 输出目录")
    ap.add_argument("--ids", nargs="*", help="要处理的编号列表")
    ap.add_argument("--themes", help="themes.json（含 per-id prompt）")
    ap.add_argument("--key", help="AGNES_API_KEY（优先于环境变量）")
    ap.add_argument("--refs", nargs="*", default=None, help="角色参考图路径列表（reference 多图模式，优先级最高）")
    ap.add_argument("--continuity", default="auto",
                    choices=["auto", "keyframe", "reference", "loop", "none"],
                    help="段间衔接模式：keyframe=尾帧接首帧（单角色连续动作叙事）；"
                         "reference=物种锁定（多角色）；loop=首尾同帧循环；none=独立硬切；"
                         "auto=自动判定（默认）")
    ap.add_argument("--tail-check", action="store_true",
                    help="keyframe/loop 模式每段下载后抽末帧存 <id>_tail.jpg（尾帧门禁，人眼核对）")
    ap.add_argument("--model", default=os.environ.get("AGNES_MODEL", "agnes-video-2.5-flash"))
    ap.add_argument("--seconds", default=os.environ.get("AGNES_SECONDS", "8"))
    ap.add_argument("--size", default=os.environ.get("AGNES_SIZE", "720P"), help="仅 720P（视频 API 唯一合法 size）")
    a = ap.parse_args()

    load_dotenv(".env")
    global API_KEY
    if a.key:
        API_KEY = a.key
    API_KEY = API_KEY or os.environ.get("AGNES_API_KEY") or os.environ.get("AGNES_KEY")
    if not API_KEY:
        print("缺少 AGNES_API_KEY（env / .env / --key）"); sys.exit(1)
    cfg = {"model": a.model, "seconds": a.seconds, "size": a.size}

    prompts = {}
    if a.themes and os.path.exists(a.themes):
        for t in json.load(open(a.themes, encoding="utf-8")):
            prompts[t["id"]] = t.get("prompt", "")
    ids = a.ids or ([str(t["id"]) for t in json.load(open(a.themes, encoding="utf-8"))]
                    if a.themes and os.path.exists(a.themes) else
                    (sorted(f[:-4] for f in os.listdir(a.src) if f.lower().endswith(".png")) if a.src else []))

    # 预先把参考图转成 data URI（reference 模式共用）
    ref_uris = None
    if a.refs:
        ref_uris = []
        for rp in a.refs:
            if not os.path.exists(rp):
                print(f"参考图缺失 {rp}"); sys.exit(1)
            ref_uris.append(to_data_uri(rp))

    os.makedirs(a.out, exist_ok=True)

    # ---- continuity 判定 ----
    cont = a.continuity
    if cont == "auto":
        # 自动：有 reference 参考图且 >1 段且非循环 → keyframe（尾帧衔接，单角色连续叙事）
        # 多角色 reference 仍要锁物种 → 保持 reference；显式 --continuity reference/none/loop 才覆盖
        cont = "keyframe" if (ref_uris and not a.src) else ("reference" if ref_uris else "none")
        print(f"[auto] 连续性判定为 {cont}", flush=True)

    # keyframe/loop 需要 ffmpeg 抽末帧
    def ffmpeg_ok():
        try:
            subprocess  # noqa
            return True
        except Exception:
            return False

    prev_tail_uri = None   # 上一段末帧 data URI，作为下一段 first_frame（尾帧链式衔接）
    for n in ids:
        out = os.path.join(a.out, f"{n}.mp4")
        if os.path.exists(out) and os.path.getsize(out) > 100000:
            print(f"[{n}] 已存在，跳过", flush=True); continue
        p = prompts.get(n, "固定机位，角色做出一组自然小动作后回到起始姿势，可无缝循环。不要文字、水印、其他角色。")
        keyframe_uri = None
        loop_frame = None
        # 上一段的尾帧 → 本段首帧（仅 keyframe 链式衔接）
        if cont in ("keyframe",) and prev_tail_uri:
            keyframe_uri = prev_tail_uri
        # loop 模式：首尾帧锁同一张底图
        if cont == "loop" and a.src:
            lp = os.path.join(a.src, f"{n}.png")
            if os.path.exists(lp):
                loop_frame = "data:image/png;base64," + base64.b64encode(open(lp, "rb").read()).decode()
            else:
                print(f"[{n}] loop 底图不存在 {lp}", flush=True); continue
        elif cont in ("keyframe", "none") and not ref_uris and a.src:
            img_path = os.path.join(a.src, f"{n}.png")
            if os.path.exists(img_path):
                keyframe_uri = "data:image/png;base64," + base64.b64encode(open(img_path, "rb").read()).decode()
        print(f"[{n}] 创建任务... ({'reference' if ref_uris else ('keyframe' if keyframe_uri else 'loop' if loop_frame else 'keyframe')})", flush=True)
        vid = create_task(p, cfg, ref_uris=ref_uris, keyframe_uri=keyframe_uri, loop_frame=loop_frame)
        if not vid:
            continue
        vurl = poll(vid, cfg)
        if vurl:
            download(vurl, out)
            # ---- 尾帧门禁 + 链式衔接 ----
            if cont in ("keyframe", "loop") and os.path.exists(out):
                tail_jpg = os.path.join(a.out, f"{n}_tail.jpg")
                r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out,
                                    "-sseof", "-0.1", "-frames:v", "1", "-q:v", "2", tail_jpg],
                                   capture_output=True, text=True)
                if r.returncode == 0 and os.path.exists(tail_jpg):
                    if a.tail_check:
                        print(f"[{n}] 尾帧已抽 → {tail_jpg}（人眼核对，漂移先重出）", flush=True)
                    # 末帧转 data URI，喂给下一段首帧（keyframe 链式衔接）
                    prev_tail_uri = "data:image/jpeg;base64," + base64.b64encode(open(tail_jpg, "rb").read()).decode()
                else:
                    _err = (r.stderr or "").strip()[:120]
                    print(f"[{n}] 尾帧抽帧失败: {_err or 'ffmpeg 未输出错误（可能 ffmpeg 不在 PATH）'}", flush=True)
        time.sleep(3)
    print("=== 完成 ===", flush=True)


if __name__ == "__main__":
    main()
