<p align="center">
  <img src="./kanducloud-logo.webp" alt="kanducloud" width="96">
</p>

<h1 align="center">Rendering Skills Collection · cdthings-render-skills</h1>

<p align="center">
  One command takes you from image to video, 3D and web motion — end to end.<br>
  4 media pipelines and 20+ skill sources flattened into <strong>378 ready-to-run skills</strong>,
  install into your coding assistant and start working in plain language.
</p>

<p align="center">
  <img alt="skills" src="https://img.shields.io/badge/skills-378-0284c7?style=flat-square">
  <img alt="pipelines" src="https://img.shields.io/badge/pipelines-4-0f172a?style=flat-square">
  <img alt="groups" src="https://img.shields.io/badge/groups-21-0f172a?style=flat-square">
  <img alt="zero-dep" src="https://img.shields.io/badge/deps-zero-15803d?style=flat-square">
</p>

<p align="center">
  <img alt="dsh" src="https://img.shields.io/badge/DSH-plugin-38bdf8?style=flat-square">
  <img alt="workbuddy" src="https://img.shields.io/badge/WorkBuddy-tested-38bdf8?style=flat-square">
</p>

<p align="center">
  <a href="https://github.com/deepseek-ai/deepseek-harness" target="_blank">
    <img alt="powered by dsh" src="https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white" width="121" height="20">
  </a>
  <a href="https://kanducloud.com" target="_blank">
    <img alt="by kanducloud.com: cndo+" src="./kanducloud.svg" width="121" height="20">
  </a>
</p>

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills/stargazers"><img alt="stars" src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=flat-square&label=stars&labelColor=0f172a&color=38bdf8"></a>
  <a href="https://github.com/CDThings/cdthings-render-skills/network/members"><img alt="forks" src="https://img.shields.io/github/forks/CDThings/cdthings-render-skills?style=flat-square&label=forks&labelColor=0f172a&color=94a3b8"></a>
</p>

<p align="center">
  <a href="#key-advantages">Advantages</a> ·
  <a href="#skill-overview">Skill Overview</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#technical-manual">Technical Manual</a> ·
  <a href="#give-a-star">Give a star</a><br><br>
  <a href="./README.md">中文</a> ·
  <a href="./README.en.md">English</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.th.md">ไทย</a> ·
  <a href="./README.ru.md">Русский</a>
</p>

---

## 🎯 Key Advantages

### We built the mega-collection for you

The biggest value of this collection is that **we did the integration work for you**, rather than handing you 20+ repos to piece together yourself.

Out in the wild, skill repos for 3D rendering, Blender skill libraries, three.js methodology, video-editing prompt specs, web-motion design systems... are scattered across GitHub, each with its own naming, structure and trigger words. You either clone each one and assemble it by hand (costs time), or write the methodology from scratch (costs brain).

We **flattened 20+ skill sources across 4 pipelines (image / video / 3D / web motion) — 378 skills in total — into one single collection**, with unified naming, unified structure, unified trigger words. One entry routes to the narrowest skill. You get it and it works; no integration time on your side.

### Assistant-agnostic: proven on both DSH and WorkBuddy

This skill set is not locked to any single product. It is pure markdown methodology + zero-dependency scripts, and has **run the full production workflow on two different assistants**:

- **DSH** (DeepSeek Harness): install as a sidebar plugin; the `skill` tool loads it on demand during a session;
- **WorkBuddy**: the same skills have already run a complete production flow — holo collector cards, sticker packs, anime video packages, character reference sheets, etc., all on the local toolchain plus the user's own Agnes models (Image 2.5 / Video 2.5), without consuming WorkBuddy's built-in quota;
- **Other assistants**: any assistant that supports Agent Skills (Claude Code, Codex, Cursor, etc.) can reuse it via `npx skills add`.

Same methodology, execution on your local toolchain, so switching assistants never means rewriting skills.

### Local-first, replayable

ffmpeg editing, rembg cutout and Blender rendering all run locally, free and without cloud quota; each stage writes intermediate artifacts to disk, so a failure restarts from that stage, not the whole chain.

### Acceptance-driven

Video ffprobe frame sampling + loudness, 3D scene doctor checks, before/after pixel diff — every step has a quantified gate, not "looks about right".

---

## 📦 Skill Overview

The collection is organized into 4 pipelines, 378 skills in total.

### The 4 pipelines

| Pipeline | In one line | Representative skills |
|:---|:---|:---|
| **🖼️ Image** | Image prompt specs, batch generation, local cutout, sticker / poster / character compositing, compression | `image-render` · `sticker-pack` · `holo-card` |
| **🎬 Video** | Seedance text-to-video, local ffmpeg editing/compositing, long-to-short, tutorial films, TikTok publishing | `seedance-video` · `ffmpeg-edit` · `anime-video` |
| **🧊 3D** | three.js scene / material / lighting / animation, Blender modeling / rigging / rendering / export, city 3D, procedural shorts | `threejs` · `blender` · `city3d` |
| **🎨 Web motion** | Scroll storytelling, GSAP / Lenis motion, WebGL backgrounds, shader mouse interaction, landing / pricing page design systems | `web-design` · `3d` · `illustration` |

### All 21 skill groups, laid out in full

Each of the 21 groups is **introduced clearly below** — what it does, where it comes from, and how to restore it, at a glance.

#### ⚙️ 6 built-in · cdthings-*

Original to this repo, registered with the plugin, and the backbone of the whole collection.

| Skill | What it does |
|:---|:---|
| `cdthings-render-workflow` | **Master router**: the first step of any media task — which pipeline to take, which skill to call, what the acceptance criteria are |
| `cdthings-image-render` | **Image pipeline**: image prompt specs, batch generation, local cutout, sticker / poster / character compositing, compression |
| `cdthings-seedance-video` | **Seedance 2.0 text-to-video**: @ reference syntax, storyboard sheets, lock lines, time-segmentation and continuation protocol |
| `cdthings-ffmpeg-edit` | **ffmpeg editing/compositing**: multi-operation single commands, platform presets, subtitles, face-following vertical video, multi-clip stitching and verification-driven encoding |
| `cdthings-threejs-render` | **three.js 3D rendering**: scene setup, PBR lighting, model inspect / optimize chain, performance checks |
| `cdthings-motion-graphics` | **Motion graphics**: HTML deterministic-render timelines, shot recipe cards, BGM beat sync, multi-platform crops |

#### 🏦 5 third-party upstream groups · 143 skills

This repo keeps only the registration files (`UPSTREAM.md`); restore with one `git clone` when needed. All original licenses are preserved.

| Group | Count | What it is | Upstream |
|:---|:---|:---|:---|
| `blender-skills` | 95 | **Blender game-asset production pipeline**: modeling (hard-surface / character / environment / creature), sculpting, UV, rigging, procedural via Geometry Nodes, materials / lighting / rendering, game export (Unity / Unreal / Godot), plus BlenderMCP auto-routing and reference-image matching. | [arjun988](https://github.com/arjun988/blender-skills) · MIT |
| `emilio-threejs` | 28 | **three.js / R3F full chain**: scene, geometry, materials, lighting, animation, shaders, performance, model inspect / fix / optimize / generate, WebXR, Gaussian splats, React Three Fiber. | [emiliodominguez](https://github.com/emiliodominguez/threejs-skills) · MIT |
| `cloudai-threejs` | 18 | **three.js foundational sub-skills (WebGL + WebGPU/TSL)**: fundamentals, geometry, materials, lighting, animation, shaders, physics (Rapier), splats, postprocessing, R3F — the full chain from scene initialization to glTF export. | [CloudAI-X](https://github.com/CloudAI-X/threejs-skills) · MIT |
| `city3d` | 1 | **Real-city 3D reconstruction**: OpenStreetMap data plus your own photos and video, one 3D model per building laid onto one shared growable landscape, producing a walkable real-city map. Supports later restyling and export to Blender / USD / Unreal / Unity. | [ildargiv](https://github.com/ildargiv/city3d-skill) · MIT + ODbL |
| `awesome-3d` | 1 | **3D skill / resource index**: an index repo pointing to the groups above and other 3D resources, for discovering new skill sources. | Upstream index repo |

#### ✍️ 7 author-original groups · 204 skills

All original, shipped with this repo, no extra cloning required.

| Group | Count | What it is |
|:---|:---|:---|
| `mengto-3d` | 48 | **Three.js 3D scenes and materials**: cloth / wood / metal / water / sky ultra-realistic PBR materials, procedural characters (animatable, dressable), camera control (focal length / follow / shallow depth of field), particles (falling leaves / pollen / snow), lighting scorecards, virtual tours, four-seasons scenes, cyberpunk rooms, and more. |
| `mengto-web-design` | 117 | **Web motion and design systems**: three.js scroll worlds (3D narrative), GSAP / Lenis / ScrollTrigger motion systems, WebGL backgrounds (particles / grid / laser / fire), shader mouse interaction (spotlight / ripple / halftone trail), Awwwards-grade landing / pricing page design, a hundred-plus design patterns. |
| `mengto-video-editing` | 14 | **Video-editing workflows**: long-to-short (60 s 9:16), YouTube tutorial planning & production, project → tutorial film, short-video production, TikTok publishing (TikTok Studio), making-of, weekly project roundup, video QA review. |
| `mengto-illustration` | 15 | **SVG illustration style library**: 15 hand-authored SVG illustration styles — flat / line / halftone / gouache / isometric / ink-sketch / one-line / outlined-cartoon / vintage-emblem / two-colour-brush — each with identifying traits, color specs and trigger words. |
| `mengto-media` | 7 | **AI media generation**: AI avatars (HeyGen digital twin), digital twin (photoreal stills + talking clips), HTML explainer video (1-minute product walkthrough), HTML reel (9:16 shorts), asset library (Aura / Unsplash stock search). |
| `mengto-procedural-film` | 9 | **Procedural short-film production**: code-rendered 3D shorts — wordmark animation (liquid-metal logo), first-person hand / robot hand animation, prop-driven shot transitions, AR readout design, 2.5D depth-mapped scenes, light effects (glass refraction / wind-blown portrait / laser-scan UI), realistic lighting. |
| `mengto-workflow` | 6 | **Development workflows**: project history ledger (HISTORY.md auto-maintenance), ThreeUI release (HTML preview + 4K60 video + open-source skill + Fil post), screenshot progress display, score-to-target (rubric-driven iteration), ship flow (screenshots + changelog + tests + commit), multi-session thread management. |

#### 🧩 8 standalone skills in this repo

Each is a complete end-to-end workflow, dual-licensed MIT + Apache-2.0.

| Skill | What it does |
|:---|:---|
| `ai-holo-card` | **3D laser holo collector cards**: integrates three open-source engines (layered holo + laser/lenticular dual form + POM relief), rendering layers via Agnes Image 2.5; supports flip, dual form, animated pixel logos. |
| `cdthings-anime-video` | **Complete anime video pipeline**: character final art → Kling 4.5 methodology storyboards → Agnes reference multi-image generation → stitched final. Multi-character consistency, anthropomorphic animals / mech transforms, city / forest / space scenes, explosive finale. |
| `cdthings-video-package` | **Agnes character video package**: character final art → multiple segments → seamless stitching. Character consistency lock (multi-reference mode), loop videos (keyframe), long-video segment stitching, anthropomorphic pets / multi-character scenes. |
| `char-refboard` | **Multi-angle character reference sheet**: from any character reference, produce a six-view sheet (front / side / back / face close-up / detail / belly). Agnes produces a pure-visual sheet (no text); local Pillow overlays Chinese labels, avoiding text garbling. |
| `pixel2motion-skill` | **Pixel logo animation**: pixel logo (PNG/JPG/WebP) → smooth editable SVG → brand logo animation (standalone JS-rendered HTML + GIF/video preview), applying the 12 Disney animation principles. |
| `retro-pixel-icon` | **Retro full-color pixel icons**: any subject → 1:1 square retro-CRT full-color 8-bit pixel icon, with scanlines and VHS grain, no screen frame, no modern UI. |
| `sculta-modeling` | **Sculta headless 3D modeling**: a pure-Rust headless engine that generates watertight parametric solids in seconds — mechanical parts, housings, brackets, gears, threads, pipes, 3D-print parts, CAD export. |
| `sticker-pack-studio` | **Character sticker pack studio**: AIGC character base → 240×240 titled static PNG + looping GIF + N-tile overview, local rembg cutout, Agnes image + video. |

> 💡 Third-party upstream groups keep only a registration in this repo (`UPSTREAM.md`); restore with one `git clone` per the link in `skills/groups/<group>/UPSTREAM.md`.

<details>
<summary>📋 Full list of all 21 groups (click to expand)</summary>

```
built-in cdthings-* ..... 6
blender-skills .......... 95
emilio-threejs .......... 28
cloudai-threejs ......... 18
mengto-3d ............... 48
mengto-web-design ....... 117
mengto-video-editing .... 14
mengto-illustration ..... 15
mengto-media ............ 7
mengto-procedural-film .. 9
mengto-workflow ......... 6
city3d .................. 1
geo-3d-terrain .......... 1
awesome-3d .............. 1
ai-holo-card ............ 1
cdthings-anime-video .... 1
cdthings-video-package .. 1
char-refboard ........... 1
pixel2motion-skill ...... 1
retro-pixel-icon ........ 1
sculta-modeling ......... 1
sticker-pack-studio ..... 1
────────────────────────────────
total ................... 378
```

</details>

---

## 🚀 Quick Start

### Install

**As a DSH plugin**: in DSH, **Plugins > Add plugin** and select this directory, or run `install_bundle` via `plugin_manager` (`target` pointing to this directory's absolute path).

**As a standalone skill source** (other assistants):

```bash
npx skills@1 add <org>/cdthings-render-skills --agent claude-code --global
# or manually clone the skill groups you need into ~/.claude/skills or similar
```

### Use: plain language

Describe the artifact you want directly in the session; the assistant first loads the master router to decide which pipeline to take, then invokes the narrowest skill:

```
> Make a 1024×1024 retro full-color pixel "top" icon
> Turn this character portrait into a multi-angle reference sheet
> Cut a 9:16, 1080p, -14 LUFS Douyin vertical video with subtitles
> Rebuild my street as a walkable 3D block from OSM
```

Or call a skill by name: `cdthings-ffmpeg-edit`, `emilio-threejs-threejs-shaders`, `retro-pixel-icon`…

### Sidebar panel (DSH)

After install, a "Rendering Skills" panel appears in the sidebar: browse by the 4 pipelines, expand skill bodies, one-click paste into the current session, copy prompt templates.

---

## 🛠️ Technical Manual

### Repo layout

```
cdthings-render-skills/
├── index.js / client.js        # Host / Client side: register built-in skills + sidebar panel
├── cordis.patch.yml            # Plugin patch
├── package.json                # @local/cdthings-render-skills
├── locale/{zh,en}.json         # Panel display strings
├── docs/DETAIL.md              # Panel details (skill list / sources / limits)
├── LICENSE-MIT · LICENSE-APACHE-2.0   # Dual license
├── README.md / .en / .ja / .th / .ru  # Multilingual docs
├── sponsor/                    # Sponsorship QR
└── skills/
    ├── groups/                 # 21 skill groups (UPSTREAM.md + ENV-REGISTRY + NOTICE)
    └── cdthings-*.md          # 6 built-in skill bodies (registered with the plugin)
```

### Environment requirements

Skills are methodology; execution depends on local tools.

| Tool / variable | Purpose |
|:---|:---|
| `ffmpeg` | Local editing/compositing (video / motion-graphics pipelines) |
| `python` + `Pillow` / `numpy` / `rembg` (`PYTHON_EXE`) | Cutout, stickers, holo-card layers |
| `AGNES_API_KEY` (in `.env`, **never in source**) | Agnes image / video generation |
| `blender` + `uv` (`BLENDER_PATH`) | Blender modeling / rendering (with BlenderMCP) |
| `node` + `npx` (`NPX_CACHE`) | three.js scenes, Sculta modeling |
| `CARD_PROJECTS` / `STICKER_WORKSPACE` | Holo-card / sticker workspaces |

The full variable list and the "hardcoded path → env var" mapping are in [`skills/groups/ENV-REGISTRY.md`](./skills/groups/ENV-REGISTRY.md).

### Licensing

This repo is **dual-licensed MIT + Apache-2.0** (see `LICENSE-MIT` and `LICENSE-APACHE-2.0`); pick either.
Third-party upstream groups keep their original licenses (mostly MIT; city3d's OSM data is ODbL). Methodology references (seedance2-skill, ffmpeg-skill, hyperframes, video-shotcraft, openmotion, OpenMontage, etc.) are **text-only borrowings — no code copied**.

---

## ⭐ Give it a star?

If you like this stuff, drop a GitHub star to help it trend, or scan to top up the author's energy.

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills" target="_blank">
    <img src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=for-the-badge&label=★%20Star&labelColor=0f172a&color=f1f5f9" alt="Star on GitHub" height="36">
  </a>
  <br>
  <sub>Star it so more people find it ⭐</sub>
</p>

<p align="center">
  <sub>Personal tip · scan to charge, any energy amount ⚡</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/支付宝红包.jpg" alt="Alipay Red Packet" width="180"><br><sub>Alipay · Red Packet</sub></td>
    <td align="center"><img src="./sponsor/支付宝收款码.png" alt="Alipay" width="180"><br><sub>Alipay</sub></td>
  </tr>
</table>

<p align="center">
  <sub>Business / large · company channel, invoiceable 🏢</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信收款码.png" alt="WeChat Pay" width="180"><br><sub>WeChat</sub></td>
    <td align="center"><img src="./sponsor/公司收款码.jpg" alt="Company QR" width="180"><br><sub>Company account</sub></td>
  </tr>
</table>

<p align="center">
  <sub>Every tip keeps this library's battery charged. Thanks 🙌</sub>
</p>

<p align="center">
  <sub><strong>Dual MIT + Apache-2.0</strong> · third-party components keep their original licenses</sub>
</p>

---

## 📮 Contact

Questions, collabs, or a bug you found? Reach out directly.

<p align="center">
  <sub>📧 <a href="mailto:mozziechu@kanducloud.com">mozziechu@kanducloud.com</a></sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信联系我.png" alt="WeChat Contact" width="180"><br><sub>WeChat · reach me</sub></td>
  </tr>
</table>
