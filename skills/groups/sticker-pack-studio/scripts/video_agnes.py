# -*- coding: utf-8 -*-
"""Stage 3 — Agnes Video 2.5 Flash 图生视频（首尾帧锁循环）。

OpenAI-Videos 兼容 API。keyframe 模式把同一张图作为 first_frame 与 last_frame，
强制首尾一致 → 循环播放无跳变。

关键可移植经验：
  - 本机图床常不可达，但 Agnes 接受 data:URI（base64）直传首尾帧，无需公开图床。
  - 创建任务遇 503 video_queue_full → 自动退避重试。
  - 轮询遇 429 → 用长间隔（15s+）退避，避免被限流拖垮。
  - 任务成功后从顶层 url 下载 mp4。

依赖：仅标准库（urllib）。
凭证：AGNES_API_KEY 环境变量（或 --key 参数）。

用法：
  python video_agnes.py --src <图目录> --out <mp4目录> --ids 01 02 03 ...
  或按 themes.json（含 per-id prompt）：
  python video_agnes.py --src <图目录> --out <mp4目录> --themes themes.json

参数均可用环境变量覆盖：AGNES_MODEL / AGNES_SECONDS / AGNES_SIZE / AGNES_ASPECT。
"""
import argparse, base64, json, os, sys, time, urllib.request, urllib.error
try:
    from PIL import Image
    _HAS_PIL = True
except Exception:
    _HAS_PIL = False


def _to_data_uri(path):
    """参考图压到 ~1600 宽（reference 模式 3 张上限 30MB，4K 原图会超），转 data URI。"""
    raw = open(path, "rb").read()
    if _HAS_PIL:
        import io
        im = Image.open(io.BytesIO(raw))
        im.thumbnail((1600, 1600))
        buf = io.BytesIO(); im.save(buf, format="PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return "data:image/png;base64," + base64.b64encode(raw).decode()


def load_dotenv(path=".env"):
    """轻量 .env 加载器（不覆盖已存在的环境变量）。找不到文件静默跳过。"""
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


API_KEY = os.environ.get("AGNES_API_KEY") or os.environ.get("AGNES_KEY")
BASE = os.environ.get("AGNES_BASE_URL", "https://apihub.agnes-ai.com")
ENDPOINT = BASE + "/v1/videos"
POLL = BASE + "/agnesapi"


def create_task(prompt, data_uri, cfg, ref_uris=None):
    """keyframe 模式（首尾帧锁循环）或 reference 多图模式（角色锚定，优先级最高）。
    ref_uris 传非空时走 reference：把角色定稿图作为参考图喂进生成，物种从根上锁死。"""
    body = {
        "model": cfg["model"],
        "prompt": prompt,
        "seconds": cfg["seconds"],
        "size": cfg["size"],
    }
    if ref_uris:
        body["mode"] = "reference"
        body["images"] = ref_uris
    else:
        body["mode"] = "keyframe"
        # keyframe 模式按输入图比例输出，API 已不允许带 aspect_ratio（否则 400 invalid_request）
        body["first_frame"] = data_uri
        body["last_frame"] = data_uri
    data = json.dumps(body).encode()
    backoff = 5
    for attempt in range(30):
        req = urllib.request.Request(
            ENDPOINT, data=data,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
        try:
            r = urllib.request.urlopen(req, timeout=60)
            j = json.loads(r.read().decode())
            return j.get("video_id")
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 503 and "queue" in msg:
                print(f"    队列满，{backoff}s 后重试({attempt+1})", flush=True)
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
    ap.add_argument("--src", required=True, help="底图目录（NN.png）")
    ap.add_argument("--out", required=True, help="mp4 输出目录")
    ap.add_argument("--ids", nargs="*", help="要处理的编号列表")
    ap.add_argument("--themes", help="themes.json（含 per-id prompt）")
    ap.add_argument("--key", help="AGNES_API_KEY（优先于环境变量）")
    ap.add_argument("--model", default=os.environ.get("AGNES_MODEL", "agnes-video-2.5-flash"))
    ap.add_argument("--seconds", default=os.environ.get("AGNES_SECONDS", "4"))
    ap.add_argument("--size", default=os.environ.get("AGNES_SIZE", "720P"))
    ap.add_argument("--aspect", default=os.environ.get("AGNES_ASPECT", "1:1"))
    ap.add_argument("--refs", nargs="*", default=None, help="角色参考图路径列表（reference 多图模式，优先级最高）")
    a = ap.parse_args()

    load_dotenv(".env")  # 启动时自动读项目根 .env（key 持久化，无需每次手填）
    global API_KEY
    if a.key:
        API_KEY = a.key
    API_KEY = API_KEY or os.environ.get("AGNES_API_KEY") or os.environ.get("AGNES_KEY")
    if not API_KEY:
        print("缺少 AGNES_API_KEY（env / .env / --key）"); sys.exit(1)
    cfg = {"model": a.model, "seconds": a.seconds, "size": a.size, "aspect": a.aspect}

    prompts = {}
    if a.themes and os.path.exists(a.themes):
        for t in json.load(open(a.themes, encoding="utf-8")):
            prompts[t["id"]] = t.get("prompt", "")
    ids = a.ids or ([str(t["id"]) for t in json.load(open(a.themes, encoding="utf-8"))]
                    if a.themes and os.path.exists(a.themes) else
                    sorted(f[:-4] for f in os.listdir(a.src) if f.lower().endswith(".png")))

    os.makedirs(a.out, exist_ok=True)
    for n in ids:
        out = os.path.join(a.out, f"{n}.mp4")
        if os.path.exists(out) and os.path.getsize(out) > 100000:
            print(f"[{n}] 已存在，跳过", flush=True); continue
        p = prompts.get(n, "写实摄影风格的奶白色萨摩耶幼犬，纯白背景，固定镜头，光线不变。"
                            "做出一组自然的小动作，动作结束后完全回到起始姿势，可无缝循环。"
                            "不要文字，不要水印，不要出现其他角色。")
        # reference 多图模式：把角色定稿图压到 ~1600 宽（过 30MB 上限）作为参考图喂进生成
        ref_uris = None
        if a.refs:
            ref_uris = []
            for rp in a.refs:
                if not os.path.exists(rp):
                    print(f"[{n}] 参考图缺失 {rp}", flush=True); ref_uris = None; break
                ref_uris.append(_to_data_uri(rp))
        # keyframe 模式才需要底图
        data_uri = None
        if not ref_uris:
            img_path = os.path.join(a.src, f"{n}.png")
            if not os.path.exists(img_path):
                print(f"[{n}] 底图不存在 {img_path}", flush=True); continue
            data_uri = "data:image/png;base64," + base64.b64encode(open(img_path, "rb").read()).decode()
        print(f"[{n}] 创建任务... ({'reference' if ref_uris else 'keyframe'})", flush=True)
        vid = create_task(p, data_uri, cfg, ref_uris=ref_uris)
        if not vid:
            continue
        vurl = poll(vid, cfg)
        if vurl:
            download(vurl, out)
            print(f"    下载 {os.path.getsize(out)//1024}KB → {out}", flush=True)
        time.sleep(3)
    print("=== 完成 ===", flush=True)


if __name__ == "__main__":
    main()
