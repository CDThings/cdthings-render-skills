<p align="center">
  <img src="./kanducloud-logo.webp" alt="kanducloud" width="96">
</p>

<h1 align="center">คลังทักษะการเรนเดอร์ · cdthings-render-skills</h1>

<p align="center">
  คำสั่งเดียว ส่งงานครบวงจรจากภาพไปจนถึงวิดีโอ 3D และมูชันเว็บ ครบวงจร。<br>
  รวบ 4 สายงานสื่อและ 20+ แหล่งทักษะมาวางเป็นระนาบเดียว <strong>378 ทักษะพร้อมใช้จริง</strong>
  ติดตั้งลง asisten โค้ดของคุณ พูดเป็นประโยคก็เริ่มงานได้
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
  <a href="#ข้อได้เปรียบหลัก">ข้อได้เปรียบ</a> ·
  <a href="#ภาพรวมทักษะ">ภาพรวมทักษะ</a> ·
  <a href="#เริ่มต้น">เริ่มต้น</a> ·
  <a href="#คู่มือเทคนิค">คู่มือเทคนิค</a> ·
  <a href="#กดสตาร์">กดสตาร์</a><br><br>
  <a href="./README.md">中文</a> ·
  <a href="./README.en.md">English</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.th.md">ไทย</a> ·
  <a href="./README.ru.md">Русский</a>
</p>

---

## 🎯 ข้อได้เปรียบหลัก

### เราจัดรวมให้คุณแล้ว — นี่คือจุดแข็งที่ใหญ่ที่สุด

คุณค่าหลักของคอลเลกชันนี้คือ **เราทำงานรวบรวมทุกอย่างให้เสร็จแล้ว** ไม่ใช่การโยน 20+ ตัวเก็บข้อมูลให้คุณไปต่อเอง

บน GitHub มีคลังทักษะการเรนเดอร์ 3D คลังทักษะ Blender เอกสารวิธีการของ three.js มาตรฐาน prompt สำหรับตัดต่อวิดีโอ ระบบดีไซน์มูชันเว็บ... กระจายอยู่ในที่ต่าง ๆ ชื่อ โครงสร้าง คำเรียกไม่เหมือนกันแต่ละแบบ คุณจะต้อง clone มาต่อเองทีละตัว (เปลืองเวลา) หรือเขียนวิธีการเองตั้งแต่ศูนย์ (เปลืองสมอง)

เรา **เอา 20+ แหล่งทักษะ 4 สายงาน (ภาพ / วิดีโอ / 3D / มูชันเว็บ) ทั้ง 378 ทักษะมาวางไว้ในที่เดียวกัน** ชื่อ โครงสร้าง คำเรียก ถูกทำให้สอดคล้องกัน ทางเข้าเดียว route ไปยังทักษะที่แคบที่สุด ได้มือก็ใช้ได้เลย ไม่ต้องเสียเวลาไปรวบรวมเอง

### ใช้ได้กับทุก asisten: ทดสอบจริงแล้วทั้ง DSH และ WorkBuddy

ทักษะชุดนี้ไม่ได้ผูกกับผลิตภัณฑ์ใดผลิตภัณฑ์หนึ่ง มันคือเอกสาร markdown ล้วน ๆ + สคริปต์ศูนย์ dependency และ**รันครบวงจรจริงบน asisten สองตัวที่ต่างกัน**:

- **DSH** (DeepSeek Harness): ติดตั้งเป็น plugin ใน sidebar เรียกผ่านเครื่องมือ `skill` ในเซสชันเมื่อจำเป็น
- **WorkBuddy**: ทักษะชุดเดียวกันรันครบวงจรแล้ว — การ์ดโฮโลแกรม ชุดสติกเกอร์ วิดีโอแอนิเมชัน ชุด reference ของตัวละคร — ใช้เครื่องมือท้องถิ่น + โมเดล Agnes ของผู้ใช้เอง (Image 2.5 / Video 2.5) ไม่กิน quota ในตัว WorkBuddy
- **asisten ตัวอื่น**: ทุกตัวที่รองรับ Agent Skills (Claude Code, Codex, Cursor ฯลฯ) ใช้ `npx skills add` แล้วใช้ได้ทันที

วิธีการเดียวกัน การรันขึ้นกับ toolchain ของคุณเอง จึงไม่ต้องเขียนทักษะใหม่เมื่อเปลี่ยน asisten

### ท้องถิ่นมาก่อน รันซ้ำได้

ตัดต่อ ffmpeg, เลาะ rembg, เรนเดอร์ Blender ทำทั้งหมดในเครื่อง ฟรี ไม่กิน quota cloud แต่ละขั้นตอนบันทึก intermediate ไป disk ชำรุดก็เริ่มใหม่จากขั้นตอนนั้น ไม่ต้องรันใหม่ทั้งสาย

### ฐานการยอมรับ

วิดีโอ ffprobe สุ่มเฟรม + ระดับความดัง, ตรวจ 3D scene ด้วย doctor, เปรียบเทียบพิกเซลก่อน-หลัง — ทุกขั้นมีเกณฑ์เชิงปริมาณ ไม่ใช่อิงว่า "ดูเหมือน"

---

## 📦 ภาพรวมทักษะ

คอลเลกชันจัดเป็น 4 สายงาน รวม 378 ทักษะ

### 4 สายงาน

| สายงาน | อธิบายสั้น ๆ | ตัวอย่างทักษะ |
|:---|:---|:---|
| **🖼️ ภาพ** | prompt ออกภาพ, สร้างแบบ batch, เลาะในเครื่อง, รวมสติกเกอร์ / ป้าย / ตัวละคร, บีบอัด | `image-render` · `sticker-pack` · `holo-card` |
| **🎬 วิดีโอ** | สร้างวิดีโอจาก Seedance, ตัดต่อ ffmpeg ในเครื่อง, ยาวตัดสั้น, วิดีโอสอน, โพสต์ TikTok | `seedance-video` · `ffmpeg-edit` · `anime-video` |
| **🧊 3D** | three.js scene / material / light / animation, Blender modeling / rigging / rendering / export, เมือง 3D, ฟิล์ม procedural | `threejs` · `blender` · `city3d` |
| **🎨 มูชันเว็บ** | เล่าเรื่องแบบเลื่อน, GSAP / Lenis, พื้นหลัง WebGL, เชอร์เดอร์เมาส์, ระบบดีไซน์หน้า landing / ราคา | `web-design` · `3d` · `illustration` |

### 21 กลุ่มทักษะ วางเรียงให้หมด

ด้านล่างอธิบาย**ทุกกลุ่มทีละกลุ่ม** — แต่ละกลุ่มทำอะไร มาจากไหน กู้คืนอย่างไร เห็นชัดในภาพเดียว

#### ⚙️ 6 ตัวใน · cdthings-*

ต้นฉบับของตัวเก็บข้อมูลนี้ ลงทะเบียนพร้อม plugin และเป็นโครงสร้างหลักของคอลเลกชัน

| ชื่อทักษะ | ทำอะไร |
|:---|:---|
| `cdthings-render-workflow` | **route หลัก**: ทุกงานสื่อ เริ่มจากตัวนี้ — เลือกสายงาน, เรียกทักษะที่แคบที่สุด, ระบุเกณฑ์การยอมรับ |
| `cdthings-image-render` | **สายงานภาพ**: มาตรฐาน prompt ออกภาพ, สร้างแบบ batch, เลาะในเครื่อง, รวมสติกเกอร์ / ป้าย / ตัวละคร, บีบอัด |
| `cdthings-seedance-video` | **สร้างวิดีโอจาก Seedance 2.0**: syntax @, ตาราง storyboard, ล็อกแถว, แบ่งช่วงและโปรโตคอลเขียนต่อ |
| `cdthings-ffmpeg-edit` | **ตัดต่อ ffmpeg**: สั่งเดียวหลายคำสั่ง, preset แพลตฟอร์ม, ซ้อนซับ, ติดตามใบหน้าแบบตั้งตรง, รวมหลายคลิปและเข้ารหัสแบบยืนยัน |
| `cdthings-threejs-render` | **เรนเดอร์ 3D three.js**: ประกอบ scene, แสง PBR, inspect / optimize โมเดล, ตรวจ performance |
| `cdthings-motion-graphics` | **มูชันกราฟิก**: timeline HTML แบบ deterministic, recipe shot, ซิงก์กับบีท BGM, ตัดหลายแพลตฟอร์ม |

#### 🏦 กลุ่ม upstream จากบุคคลที่สาม · 5 กลุ่ม 143 ทักษะ

ตัวเก็บข้อมูลนี้มีแต่เอกสารลงทะเบียน (`UPSTREAM.md`) จำเป็นก็ `git clone` คำสั่งเดียวกู้คืน อนุญาตเดิมทั้งหมดคงอยู่

| ชื่ogrup | จำนวน | กลุ่มนี้คืออะไร | ต้นทาง |
|:---|:---|:---|:---|
| `blender-skills` | 95 | **สายงานผลิต asset เกมด้วย Blender**: modeling (hard-surface / character / environment / creature), sculpt, UV, rigging, procedural ด้วย Geometry Nodes, material / light / render, export เกม (Unity / Unreal / Godot) พร้อม auto-router ของ BlenderMCP และ match reference image | [arjun988](https://github.com/arjun988/blender-skills) · MIT |
| `emilio-threejs` | 28 | **ทักษะ three.js / R3F ทั้งสายงาน**: scene, geometry, material, light, animation, shader, performance, inspect / fix / optimize / generate โมเดล, WebXR, Gaussian splats, React Three Fiber | [emiliodominguez](https://github.com/emiliodominguez/threejs-skills) · MIT |
| `cloudai-threejs` | 18 | **กลุ่มทักษะพื้นฐาน three.js (WebGL + WebGPU/TSL)**: fundamentals, geometry, materials, lighting, animation, shaders, physics (Rapier), splats, postprocessing, R3F — ตั้งแต่เริ่ม scene จนถึง export glTF | [CloudAI-X](https://github.com/CloudAI-X/threejs-skills) · MIT |
| `city3d` | 1 | **สร้างเมือง 3D จากข้อมูลจริง**: OpenStreetMap + รูปและวิดีโอของคุณ ให้ทุกอาคารมีโมเดล 3D วางบนภูมิประเทศที่ขยายได้ เกิดเป็นแผนที่เมืองจริงที่เดินสำรวจได้ รองรับเปลี่ยน style, export ไป Blender / USD / Unreal / Unity | [ildargiv](https://github.com/ildargiv/city3d-skill) · MIT + ODbL |
| `awesome-3d` | 1 | **ดัชนีทักษะ / ทรัพยากร 3D**: คลังดัชนีชี้ไปยังกลุ่มด้านบนและทรัพยากร 3D อีกมาก ใช้ค้นพบแหล่งทักษะใหม่ | คลังดัชนีต้นทาง |

#### ✍️ กลุ่มต้นฉบับ · 7 กลุ่ม 204 ทักษะ

เขียนเองทั้งหมด ปล่อยพร้อมกับตัวเก็บข้อมูลนี้ ไม่ต้อง clone เพิ่ม

| ชื่ogrup | จำนวน | กลุ่มนี้คืออะไร |
|:---|:---|:---|
| `mengto-3d` | 48 | **scene และ material 3D ของ Three.js**: PBR ultra-real ของผ้า / ไม้ / โลหะ / น้ำ / ฟ้า, ตัวละคร procedural (มี animation, เปลี่ยนชุดได้), ควบคุมกล้อง (focal / follow / depth of field), อนุภาค (ใบไม้ / ฝุ่น / หิมะ), scorecard แสง, virtual tour, four-seasons, ห้อง cyberpunk ฯลฯ |
| `mengto-web-design` | 117 | **มูชันเว็บและระบบดีไซน์**: three.js scroll-world (เล่าเรื่อง 3D ตามการเลื่อน), GSAP / Lenis / ScrollTrigger, พื้นหลัง WebGL (อนุภาค / grid / เลเซอร์ / เปลวไฟ), เชอร์เดอร์เมาส์ (spotlight / กระจาย / half-tone trail), landing / pricing ระดับ Awwwards, กว่าร้อย pattern |
| `mengto-video-editing` | 14 | **workflow ตัดต่อวิดีโอ**: ยาวตัดสั้น (60 วินาที 9:16), วางแผนและทำวิดีโอสอน YouTube, โปรเจกต์ → วิดีโอสอน, วิดีโอสั้น, โพสต์ TikTok (TikTok Studio), making-of, roundup สัปดาห์, QA วิดีโอ |
| `mengto-illustration` | 15 | **คลังสไตล์ภาพ SVG วาดมือ**: 15 สไตล์ — flat / line / halftone / gouache / isometric / ink-sketch / one-line / outlined-cartoon / vintage-emblem / two-colour-brush แต่ละตัวมีลักษณะเฉพาะ สี และคำ trigger |
| `mengto-media` | 7 | **สร้างสื่อกับ AI**: AI avatar (HeyGen digital twin), digital twin (ภาพจริง + คลิปพูด), HTML explainer (วิดีโออธิบาย 1 นาที), HTML reel (9:16), คลังคลังภาพ (Aura / Unsplash) |
| `mengto-procedural-film` | 9 | **ทำฟิล์มสั้นด้วยโค้ด**: เสนพ logo (liquid metal), มือ / หุ่นยนต์ first-person, cut จาก prop, AR readout, scene 2.5D จาก depth map, แสง (refraction, wind, laser scan), แสงแบบ real |
| `mengto-workflow` | 6 | **workflow พัฒนา**: ประวัติโปรเจกต์ (HISTORY.md อัตโนมัติ), ปล่อยผ่าน ThreeUI (preview HTML + วิดีโอ 4K60 + skill open-source + โพสต์ Fil), แสดงความคืบหน้าด้วย screenshot, ยิงคะแนนเข้าเป้า (rubric), ปล่อย (shot + changelog + test + commit), จัดการหลาย thread |

#### 🧩 ทักษะอิสระของตัวเก็บข้อมูลนี้ · 8 ตัว

แต่ละตัวเป็น workflow ครบวงจร อนุญาต MIT + Apache-2.0

| ชื่อทักษะ | ทำอะไร |
|:---|:---|
| `ai-holo-card` | **การ์ดสะสมโฮโลแกรม 3D**: รวม 3 engine open-source (holo แบ่งชั้น + เลเซอร์แบบคู่ + POM relief) ออกภาพด้วย Agnes Image 2.5 รองรับพลิก / รูปแบบคู่ / logo พิกเซลเคลื่อนไหว |
| `cdthings-anime-video` | **สายงานวิดีโอแอนิเมชันครบวงจร**: ตัวละครยืนยัน → storyboard ตามวิธีการ Kling 4.5 → ออกภาพหลายรูปด้วย Agnes reference → ต่อยเป็นคลิป รองรับหลายตัว, สัตว์แบบคน, เครื่องจักร, หลายฉาก, จบแบบระเบิด |
| `cdthings-video-package` | **แพ็กเกจวิดีโอตัวละคร Agnes**: ตัวละครยืนยัน → วิดีโอสั้นหลายช่วง → รวมแบบไม่สะดุด ล็อกความสอดคล้องตัว (reference หลายรูป), วิดีโอ loop (keyframe), แบ่งยาวเป็นช่วง, ตัวละครแบบคน / หลายตัว |
| `char-refboard` | **แผ่นข้อมูลตัวละครหลายมุม**: จากรูปอ้างอิงใด ๆ ออก sheet 6 มุม (หน้า / ข้าง / หลัง / close-up หน้า / close-up ส่วน / ท้อง) Agnes ออก visual plate ล้วน (ไม่มีตัวอักษร) + Pillow ซ้อน label ไทยในเครื่อง หลีกเลี่ยงตัวอักษรเพี้ยน |
| `pixel2motion-skill` | **แอนิเมชัน logo พิกเซล**: logo พิกเซล (PNG/JPG/WebP) → SVG เรียบแก้ไขได้ → แอนิเมชัน logo แบรนด์ (HTML + preview GIF/วิดีโอ) ใช้หลัก Disney 12 principles |
| `retro-pixel-icon` | **ไอคอนพิกเซลย้อนยุค**: หัวข้ออะไรก็ได้ → ไอคอน 8-bit สีเต็ม CRT 1:1 มี scanline, VHS grain, ไม่มีกรอบจอ ไม่มี UI สมัยใหม่ |
| `sculta-modeling` | **modeling 3D ด้วย Sculta**: engine Rust headless ล้วน สร้าง solid รั่วปิดแบบ parametric ได้ในวินาที — ชิ้นเครื่อง, เปลือก, โครง, เกียร์, เกลียว, ท่อ, ชิ้น 3D print, export CAD |
| `sticker-pack-studio` | **สตูดิโอสติกเกอร์ตัวละคร**: ภาพตัวละคร AIGC → PNG 240×240 พร้อมหัวข้อ + GIF loop + ภาพรวม N ช่อง เลาะด้วย rembg ในเครื่อง, Agnes ออกภาพ + วิดีโอ |

> 💡 กลุ่ม upstream จากบุคคลที่สาม มีแต่การลงทะเบียน (`UPSTREAM.md`) ในตัวเก็บข้อมูลนี้ กู้คืนได้โดย `git clone` ตามลิงก์ใน `skills/groups/<ชื่อกลุ่ม>/UPSTREAM.md`

<details>
<summary>📋 รายการ 21 กลุ่มครบถ้วน (คลิกเพื่อขยาย)</summary>

```
ตัวใน cdthings-* ......... 6
blender-skills ........... 95
emilio-threejs ........... 28
cloudai-threejs .......... 18
mengto-3d ................ 48
mengto-web-design ........ 117
mengto-video-editing ..... 14
mengto-illustration ...... 15
mengto-media ............. 7
mengto-procedural-film ... 9
mengto-workflow .......... 6
city3d ................... 1
geo-3d-terrain ........... 1
awesome-3d ............... 1
ai-holo-card ............. 1
cdthings-anime-video ..... 1
cdthings-video-package ... 1
char-refboard ............ 1
pixel2motion-skill ....... 1
retro-pixel-icon ......... 1
sculta-modeling .......... 1
sticker-pack-studio ...... 1
────────────────────────────────
รวมทั้งหมด ............... 378
```

</details>

---

## 🚀 เริ่มต้น

### ติดตั้ง

**เป็น plugin ของ DSH**: ใน DSH เลือก **Plugins > Add plugin** ชี้มาที่ตัวจำพวกนี้ หรือใช้ `plugin_manager` สั่ง `install_bundle` (ระบุ `target` เป็นเส้นทาง absolute ของตัวจำพวก)

**เป็นแหล่งทักษะอิสระ** (asisten ตัวอื่น):

```bash
npx skills@1 add <org>/cdthings-render-skills --agent claude-code --global
# หรือ clone กลุ่มที่จำเป็นลง ~/.claude/skills เอง
```

### วิธีใช้: พูดเป็นประโยค

ในเซสชันบอกผลลัพธ์ที่ต้องการโดยตรง asisten จะโหลด route หลักก่อน ตัดสินใจว่าจะเดินสายงานไหน แล้วเรียกทักษะที่แคบที่สุด:

```
> ทำไอคอนพิกเซลย้อนยุคสีเต็ม "ตุ้บ" ขนาด 1024×1024
> เปลี่ยนรูปตัวละครนี้ไปเป็นแผ่นข้อมูลหลายมุม
> ตัดวิดีโอยาว TikTok 9:16, 1080p, -14 LUFS พร้อมซับ
> ใช้ OSM สร้าง 3D ของเราให้สำรวจได้
```

หรือเรียกทักษะตรง ๆ: `cdthings-ffmpeg-edit`, `emilio-threejs-threejs-shaders`, `retro-pixel-icon`…

### แผงใน sidebar (DSH)

หลังติดตั้ง จะมีแผง "คลังทักษะการเรนเดอร์" ใน sidebar: เลื่อนดูตาม 4 สายงาน, เปิดเนื้อหาทักษะ, วางลงเซสชันปัจจุบันด้วยคลิกเดียว, คัดลอกเทมเพลต prompt

---

## 🛠️ คู่มือเทคนิค

### โครงสร้างตัวเก็บข้อมูล

```
cdthings-render-skills/
├── index.js / client.js        # ฝ่าย Host / Client: ลงทะเบียนทักษะใน + แผง sidebar
├── cordis.patch.yml            # patch ของ plugin
├── package.json                # @local/cdthings-render-skills
├── locale/{zh,en}.json         # ข้อความแสดงในแผง
├── docs/DETAIL.md              # รายละเอียดแผง (รายชื่อทักษะ / แหล่ง / ข้อจำกัด)
├── LICENSE-MIT · LICENSE-APACHE-2.0   # อนุญาตคู่
├── README.md / .en / .ja / .th / .ru  # คู่มือหลายภาษา
├── sponsor/                    # QR สนับสนุน
└── skills/
    ├── groups/                 # 21 กลุ่มทักษะ (UPSTREAM.md + ENV-REGISTRY + NOTICE)
    └── cdthings-*.md          # เนื้อหาทักษะใน 6 ตัว (ลงทะเบียนพร้อม plugin)
```

### สิ่งที่ต้องมี

ทักษะคือวิธีการ การรันต้องพึ่งเครื่องมือในเครื่อง

| เครื่องมือ / ตัวแปร | ใช้ทำอะไร |
|:---|:---|
| `ffmpeg` | ตัดต่อในเครื่อง (สายงานวิดีโอ / มูชันกราฟิก) |
| `python` + `Pillow` / `numpy` / `rembg` (`PYTHON_EXE`) | เลาะ, สติกเกอร์, ชั้นของโฮโลการ์ด |
| `AGNES_API_KEY` (เก็บใน `.env`, **ห้ามเขียนในโค้ดเด็ดขาด**) | Agnes ออกภาพ / วิดีโอ |
| `blender` + `uv` (`BLENDER_PATH`) | Modeling / render ด้วย Blender (เมื่อใช้ BlenderMCP) |
| `node` + `npx` (`NPX_CACHE`) | scene three.js, modeling ด้วย Sculta |
| `CARD_PROJECTS` / `STICKER_WORKSPACE` | พื้นที่ทำงานของโฮโลการ์ด / สติกเกอร์ |

รายการตัวแปรเต็มและตารางเทียบ "เส้นทางแบบตายตัว → ตัวแปรสิ่งแวดล้อม" ดูที่ [`skills/groups/ENV-REGISTRY.md`](./skills/groups/ENV-REGISTRY.md)

### การอนุญาต

ตัวเก็บข้อมูลนี้ใช้ **MIT + Apache-2.0 อนุญาตคู่** (ดู `LICENSE-MIT` และ `LICENSE-APACHE-2.0`) เลือกตัวใดตัวหนึ่งก็ได้
กลุ่ม upstream ของบุคคลที่สาม (blender-skills / city3d / cloudai-threejs / emilio-threejs / awesome-3d) คงการอนุญาตเดิม (ส่วนมาก MIT, ข้อมูล OSM ของ city3d คือ ODbL) หากต้องการโค้ด ให้ `git clone` ตามลิงก์ใน `skills/groups/<กลุ่ม>/UPSTREAM.md`
เอกสารอ้างอิงวิธีการ (seedance2-skill, ffmpeg-skill, hyperframes, video-shotcraft, openmotion, OpenMontage ฯลฯ) **อ้างอิงเฉพาะข้อความ ไม่คัดลอกโค้ด**

---

## ⭐ กดสตาร์?

ถ้าถูกใจ กด GitHub Star ช่วยดันให้ขึ้นเทรนด์ หรือสแกนเพื่อเติมพลังงานให้เจ้าของ

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills" target="_blank">
    <img src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=for-the-badge&label=★%20Star&labelColor=0f172a&color=f1f5f9" alt="Star on GitHub" height="36">
  </a>
  <br>
  <sub>กดสตาร์ ให้更多人ค้นพบ ⭐</sub>
</p>

<p align="center">
  <sub>เติมส่วนตัว · สแกนแล้วถึง พลังงานอิสระ ⚡</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/支付宝红包.jpg" alt="Alipay Red Packet" width="180"><br><sub>Alipay · โลงแดง</sub></td>
    <td align="center"><img src="./sponsor/支付宝收款码.png" alt="Alipay" width="180"><br><sub>Alipay</sub></td>
  </tr>
</table>

<p align="center">
  <sub>องค์กร / จำนวนมาก · ช่องทางบริษัท ออกบิลได้ 🏢</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信收款码.png" alt="WeChat Pay" width="180"><br><sub>WeChat</sub></td>
    <td align="center"><img src="./sponsor/公司收款码.jpg" alt="Company QR" width="180"><br><sub>บัญชีบริษัท</sub></td>
  </tr>
</table>

<p align="center">
  <sub>การเติมทุกครั้งทำให้แบตเตอรี่ของคลังทักษะไม่หมด ขอบคุณ 🙌</sub>
</p>

<p align="center">
  <sub><strong>MIT + Apache-2.0 อนุญาตคู่</strong> · ส่วนของบุคคลที่สามคงการอนุญาตเดิม</sub>
</p>

---

## 📮 ติดต่อ

มีคำถาม อยากร่วมงาน หรือพบบั๊ก ติดต่อตรงได้เลย

<p align="center">
  <sub>📧 <a href="mailto:mozziechu@kanducloud.com">mozziechu@kanducloud.com</a></sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信联系我.png" alt="WeChat Contact" width="180"><br><sub>WeChat · ติดต่อฉัน</sub></td>
  </tr>
</table>
