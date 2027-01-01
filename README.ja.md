<p align="center">
  <img src="./kanducloud-logo.webp" alt="kanducloud" width="96">
</p>

<h1 align="center">レンダリングスキル集 · cdthings-render-skills</h1>

<p align="center">
  ひとつの指示で、画像から動画・3D・Webモーションまで、端到端で納品。<br>
  4 つのメディアパイプラインと 20 超のスキルソースを <strong>378 の実行可能スキル</strong>として一括展開。
  コーディングアシスタントに搭載し、自然な言葉で作業を始められる。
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
  <a href="#コア優位性">優位性</a> ·
  <a href="#スキル全体像">スキル全体像</a> ·
  <a href="#はじめる">はじめる</a> ·
  <a href="#技術マニュアル">技術マニュアル</a> ·
  <a href="#スターを押す">スターを押す</a><br><br>
  <a href="./README.md">中文</a> ·
  <a href="./README.en.md">English</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.th.md">ไทย</a> ·
  <a href="./README.ru.md">Русский</a>
</p>

---

## 🎯 コア優位性

### 統合は私たちの仕事です

このコレクション最大の価値は、**あなたが 20 個超のリポジトリを自分でつなぎ合わせるのではなく、統合作業を代わりに済ませた**ことです。

GitHub には、3D レンダリング用スキルリポジトリ、Blender 用スキルライブラリ、three.js 用メソドロジー、動画編集プロンプト規範、Web モーション用デザインシステム……が散在しています。命名も構造もトリガー語もバラバラ。全部手動で clone してつなぎ合わせるか、ゼロからメソドロジーを書き直すか——前者は時間がかかり、後者は脳が疲れます。

私たちは **20 超のスキルソース、4 つのパイプライン（画像 / 動画 / 3D / Web モーション）の 378 スキルをひとつのコレクションにすべて展開**しました。命名・構造・トリガー語を統一し、1 つのエントリから最も狭いスキルへルーティングします。届いたまま使えるため、統合に時間を費やす必要はありません。

### アシスタント横断：DSH と WorkBuddy の両方で実測済み

このスキル群は特定の製品に縛られていません。純粋な markdown の方法論文書＋依存ゼロのスクリプトで、**2 つの異なるアシスタントで完全な納品フローを走り切っています**：

- **DSH**（DeepSeek Harness）：サイドバーのプラグインとしてインストールし、会話中の `skill` ツールが必要に応じて読み込みます。
- **WorkBuddy**：同一のスキル群で完全な納品フローを踏破済み——ホログラムコレクションカード、スタンプパック、アニメ動画パッケージ、キャラリファレンスシート等。ローカルツールチェーン＋ユーザー独自の Agnes モデル（Image 2.5 / Video 2.5）のみを使用し、WorkBuddy の自带額度は消費しません。
- **その他のアシスタント**：Agent Skills をサポートするあらゆるアシスタント（Claude Code、Codex、Cursor など）で `npx skills add` して直接再利用できます。

方法論は同一で、実行はあなたのローカルツールチェーンに依存するため、アシスタントを替えてもスキルを書き直さなくて済みます。

### ローカル優先、リプレイ可能

ffmpeg 編集、rembg カッティング、Blender レンダリングはすべてローカルで完結し、有料クラウド额度を消費しません。各段階で中間成果物をディスクに落とし、壊れたらある段階から再実行でき、全チェーンを最初からやり直すことはありません。

### 検収駆動

動画は ffprobe サムズ＋ラウドネス、3D シーンは doctor 巡回検査、前後ピクセル diff——各ステップに定量的な閾値があり、「それっぽく見える」で済ませません。

---

## 📦 スキル全体像

コレクションは 4 つのパイプラインで組織され、計 378 スキル。

### 4 つのパイプライン

| パイプライン | ひとこと説明 | 代表スキル |
|:---|:---|:---|
| **🖼️ 画像** | 出図プロンプト、バッチ生成、ローカルカッティング、スタンプ / ポスター / 立絵合成、圧縮 | `image-render` · `sticker-pack` · `holo-card` |
| **🎬 動画** | Seedance テキスト生動画、ffmpeg 編集合成、長編から短編へ、チュートリアル動画、TikTok 公開 | `seedance-video` · `ffmpeg-edit` · `anime-video` |
| **🧊 3D** | three.js シーン / マテリアル / ライティング / アニメーション、Blender 建模 / リギング / レンダリング / エクスポート、都市 3D、手続き生成ショートフィルム | `threejs` · `blender` · `city3d` |
| **🎨 Web モーション** | スクロールストーリー、GSAP / Lenis モーション、WebGL 背景、シェーダーマウス操作、ランディング / 料金ページデザインシステム | `web-design` · `3d` · `illustration` |

### 21 のスキルグループ、すべて展開

以下で 21 グループを**一つずつ紹介**——各グループが何を做什么、どこから来たか、どう復元するかを一目で把握できます。

#### ⚙️ 組み込み 6 · cdthings-*

本リポジトリのオリジナルで、プラグインとともに登録され、コレクションの骨格となります。

| スキル名 | 做什么 |
|:---|:---|
| `cdthings-render-workflow` | **総ルーティング**：あらゆるメディアタスクの第一歩。どのパイプラインを歩くか、どのスキルを起動するか、検収基準は何かを判断します |
| `cdthings-image-render` | **画像パイプライン**：出図プロンプト規範、バッチ生成、ローカルカッティング、スタンプ / ポスター / 立絵合成、圧縮 |
| `cdthings-seedance-video` | **Seedance 2.0 テキスト生動画**：@ 参照構文、絵コンテ表、ロック行、時分割区間と継続生成プロトコル |
| `cdthings-ffmpeg-edit` | **ffmpeg 編集合成**：単一コマンド複数操作、プラットフォームプリセット、字幕、顔追従縦画面、複数動画の結合と検証駆動エンコード |
| `cdthings-threejs-render` | **three.js 3D レンダリング**：シーン構築、PBR ライティング、モデル inspect / optimize チェーン、性能巡回検査 |
| `cdthings-motion-graphics` | **モーショングラフィックス**：HTML 決定論的レンダリングタイムライン、ショットレシピカード、BGM ビート同期、マルチプラットフォーム裁断 |

#### 🏦 サードパーティ上位組 · 5 組 143 スキル

本リポジトリには登記ファイル（`UPSTREAM.md`）のみを残し、必要時に `git clone` 一発で復元します。すべて元ライセンスを保持。

| 組名 | スキル数 | この組は何をするか | 上位 |
|:---|:---|:---|:---|
| `blender-skills` | 95 | **Blender 用ゲームアセット生産パイプライン**：建模（ハードサーフェス / キャラ / 環境 / クリエイチャ）、スカルプト、UV、リギング、ジオメトリノード手続き生成、マテリアル / ライティング / レンダリング、ゲームエクスポート（Unity / Unreal / Godot）まで。BlenderMCP 自動ルーティングとリファレンス画像マッチング付き。 | [arjun988](https://github.com/arjun988/blender-skills) · MIT |
| `emilio-threejs` | 28 | **three.js / R3F フルチェーン**：シーン、ジオメトリ、マテリアル、ライティング、アニメーション、シェーダ、性能最適化、モデル inspect / fix / optimize / generate、WebXR、Gaussian splats、React Three Fiber。 | [emiliodominguez](https://github.com/emiliodominguez/threejs-skills) · MIT |
| `cloudai-threejs` | 18 | **three.js 基礎サブスキル（WebGL + WebGPU/TSL）**：fundamentals、geometry、materials、lighting、animation、shaders、physics（Rapier）、splats、postprocessing、R3F——シーン初期化から glTF エクスポートまでの全チェーン。 | [CloudAI-X](https://github.com/CloudAI-X/threejs-skills) · MIT |
| `city3d` | 1 | **実在都市の 3D 再建**：OpenStreetMap データ＋自分の写真・動画で、各建物に 1 つの 3D モデルを割り、成長可能な 1 枚の地形に敷き詰せ、移動可能な実在都市マップを生成。スタイル変更、Blender / USD / Unreal / Unity エクスポートに対応。 | [ildargiv](https://github.com/ildargiv/city3d-skill) · MIT + ODbL |
| `awesome-3d` | 1 | **3D スキル / リソース索引**：上述各组およびさらに多くの 3D リソースへの索引仓库。新スキルソースの発見に使用。 | 上位索引仓库 |

#### ✍️ 著者オリジナル組 · 7 組 204 スキル

すべてオリジナルで、本リポジトリとともに配布され、追加 clone は不要。

| 組名 | スキル数 | この組は何をするか |
|:---|:---|:---|
| `mengto-3d` | 48 | **Three.js 3D シーンとマテリアル**：cloth / wood / metal / water / sky などの超写実 PBR マテリアル、手続き生成キャラ（アニメーション / 衣装変更可能）、カメラ制御（焦点距離 / 追尾 / 浅景深）、パーティクル（落ち葉 / 花粉 / 雪）、ライティングスコアカード、仮想ツアー、四季シーン、サイバーパンクルーム等。 |
| `mengto-web-design` | 117 | **Web モーションとデザインシステム**：three.js スクロールワールド（3D 叙事）、GSAP / Lenis / ScrollTrigger モーションシステム、WebGL 背景（パーティクル / グリッド / レーザー / 炎）、シェーダーマウス操作（スポットライト / リップル / ハルフトンートレイル）、Awwwards 級ランディング / 料金ページデザイン、100 超のデザインパターン。 |
| `mengto-video-editing` | 14 | **動画編集ワークフロー**：長編から短編へ（60 秒 9:16）、YouTube チュートリアルの計画と制作、プロジェクト→チュートリアル動画、短編動画制作、TikTok 公開（TikTok Studio）、メイキング動画、週間プロジェクト roundup、動画 QA 審査。 |
| `mengto-illustration` | 15 | **SVG イラスト風ライブラリ**：15 種の手描き SVG イラスト風——flat / line / halftone / gouache / isometric / ink-sketch / one-line / outlined-cartoon / vintage-emblem / two-colour-brush。各々に識別特徴、配色規範、トリガー語を同梱。 |
| `mengto-media` | 7 | **AI メディア生成**：AI アバター（HeyGen デジタルツイン）、デジタルツイン（photoreal stills + talking clips）、HTML explainer 動画（1 分間製品解説）、HTML reel（9:16 短編）、素材ライブラリ（Aura / Unsplash 高品質画像検索）。 |
| `mengto-procedural-film` | 9 | **手続き生成ショートフィルム制作**：コードで 3D ショートフィルムをレンダリング——ロゴアニメーション（液体金属 logo）、一人称手 / ロボット手アニメーション、プロップ駆動のショットトランジション、AR 読数設計、2.5D 深度マップシーン、ライトエフェクト（ガラス屈折 / 風の動く肖像 / レーザースキャン UI）、写実ライティング。 |
| `mengto-workflow` | 6 | **開発ワークフロー**：プロジェクト履歴ファイル（HISTORY.md 自動メンテ）、ThreeUI 公開（HTML プレビュー + 4K60 動画 + オープンソーススキル + Fil 投稿）、スクリーンショット進捗表示、スコアリングによる目標到達（rubric 駆動イテレーション）、公開フロー（スクショ + changelog + テスト + commit）、マルチセッションスレッド管理。 |

#### 🧩 本リポジトリの独立スキル · 8 個

それぞれが完全なエンドToEndワークフローで、MIT + Apache-2.0 デュアルライセンス。

| スキル名 | 做什么 |
|:---|:---|
| `ai-holo-card` | **3D レーザーホログラムコレクションカード**：3 つのオープンソースエンジン（レイヤードホロ + レーザー光沢二形態 + POM リエフ）を統合し、Agnes Image 2.5 でレイヤーを出力。可翻面、二形態、ピクセル logo アニメーションに対応。 |
| `cdthings-anime-video` | **アニメ動画の完全パイプライン**：キャラ定稿図 → 可灵 4.5 メソドロジー絵コンテ → Agnes reference 多図出稿 → 結合成片。複数キャラ一貫性、擬人化動物 / 機甲変身、都市 / 森林 / 宇宙マルチシーン、爆発エンディングに対応。 |
| `cdthings-video-package` | **Agnes キャラ動画パッケージ**：キャラ定稿図 → 複数セグメント動画 → シームレス結合。キャラ一貫性ロック（reference 多図モード）、ループ動画（keyframe）、長編動画の分割結合、擬人化ペット / 複数キャラシーン。 |
| `char-refboard` | **キャラ多角度リファレンスシート**：任意のキャラリファレンス画像から 6 方向セットシート（正面 / 側面 / 背面 / 顔クローズアップ / 局部 / 腹部）を出力。Agnes で純ビジュアル設定板（文字なし）＋ローカル Pillow で日本語ラベルを重畳し、文字化けを回避。 |
| `pixel2motion-skill` | **ピクセル logo アニメーション**：ピクセル logo（PNG/JPG/WebP）→ 滑らかな編集可能 SVG → ブランド logo アニメーション（独立 JS レンダリング HTML + GIF/動画プレビュー）。ディズニー 12 のアニメーション原則を適用。 |
| `retro-pixel-icon` | **レトロフルカラーピクセル風アイコン**：任意テーマ → 1:1 正方形レトロ CRT フルカラー 8-bit ピクセルアイコン。走査線・VHS 粒子付き、画面フレーム・モダン UI なし。 |
| `sculta-modeling` | **Sculta ヘッドレス 3D 建模**：純 Rust ヘッドレスエンジンで秒速に水密パラメトリック実体を生成——機械部品、外殻、ブレース、ギア、ネジ、配管、3D 印刷品、CAD エクスポート。 |
| `sticker-pack-studio` | **キャラスタンプ工房**：AIGC キャラベース画像 → 240×240 タイトル付き静止 PNG + ループ GIF + N 段組総覧。rembg でローカルカッティング、Agnes で出図＋動画。 |

> 💡 サードパーティの上位組は本リポジトリに登記（`UPSTREAM.md`）のみを残し、`skills/groups/<組名>/UPSTREAM.md` のリンクから `git clone` 一発で復元します。

<details>
<summary>📋 21 グループ技能の完全リスト（クリックで展開）</summary>

```
組み込み cdthings-* ...... 6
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
合計 ..................... 378
```

</details>

---

## 🚀 はじめる

### インストール

**DSH プラグインとして**：DSH で **Plugins > Add plugin** に本ディレクトリを選択するか、`plugin_manager` で `install_bundle`（`target` に本ディレクトリの絶対パス）を実行。

**独立スキルソースとして**（その他のアシスタント）：

```bash
npx skills@1 add <org>/cdthings-render-skills --agent claude-code --global
# または必要スキルグループを手動で ~/.claude/skills 等に clone
```

### 使い方：自然な言葉で

会話で欲しい成果物をそのまま説明すれば、アシスタントがまず総ルーティングを読み込み、どのパイプラインを歩くか判定し、最も狭いスキルを起動します：

```
> 1024×1024 のレトロフルカラーピクセル風「こま」アイコンを作る
> このキャラ立絵を多角度リファレンスシートにする
> 9:16、1080p、-14 LUFS の Douyin 縦動画に字幕で編集する
> OSM で自分の住むこの街を移動できる 3D 街区に再建する
```

スキル名を直接指定もできます：`cdthings-ffmpeg-edit`、`emilio-threejs-threejs-shaders`、`retro-pixel-icon`……

### サイドバーパネル（DSH）

インストール後、サイドバーに「レンダリングスキル集」パネルが表示されます。4 つのパイプラインで一覧、スキル本文を展開、現在セッションへワンクリック投入、プロンプトテンプレートの複製。

---

## 🛠️ 技術マニュアル

### リポジトリ構造

```
cdthings-render-skills/
├── index.js / client.js        # Host / Client 側：組み込みスキル登録＋サイドバーパネル
├── cordis.patch.yml            # プラグインパッチ
├── package.json                # @local/cdthings-render-skills
├── locale/{zh,en}.json         # パネル表示文案
├── docs/DETAIL.md              # パネル詳細（スキル一覧／出典／制限）
├── LICENSE-MIT · LICENSE-APACHE-2.0   # デュアルライセンス
├── README.md / .en / .ja / .th / .ru  # 多言語说明
├── sponsor/                    # サポンス QR
└── skills/
    ├── groups/                 # 21 スキルグループ（UPSTREAM.md 登記＋ENV-REGISTRY＋NOTICE）
    └── cdthings-*.md          # 組み込み 6 スキル本文（プラグインで登録）
```

### 環境要件

スキルは方法論で、実行はローカルツールに依存します。

| ツール／変数 | 用途 |
|:---|:---|
| `ffmpeg` | ローカル編集合成（動画／モーショングラフィックスパイプライン） |
| `python` ＋ `Pillow` / `numpy` / `rembg`（`PYTHON_EXE`） | カッティング、スタンプ、ホロカード層 |
| `AGNES_API_KEY`（`.env` へ、**ソースに絶対に書かない**） | Agnes 出図／出動画 |
| `blender` ＋ `uv`（`BLENDER_PATH`） | Blender 建模／レンダリング（BlenderMCP 時） |
| `node` ＋ `npx`（`NPX_CACHE`） | three.js シーン、Sculta 建模 |
| `CARD_PROJECTS` / `STICKER_WORKSPACE` | ホロカード／スタンプ ワークスペース |

完全な変数一覧と「ハードコード経路 → 環境変数」対照表は [`skills/groups/ENV-REGISTRY.md`](./skills/groups/ENV-REGISTRY.md) 参照。

### ライセンス

本リポジトリは **MIT + Apache-2.0 デュアルライセンス**（`LICENSE-MIT` と `LICENSE-APACHE-2.0` 参照）で、どちらでも利用可。
サードパーティの上位グループ（blender-skills / city3d / cloudai-threejs / emilio-threejs / awesome-3d）は元のライセンス（多くが MIT、city3d の OSM データは ODbL）を保持。方法論参照（seedance2-skill、ffmpeg-skill、hyperframes、video-shotcraft、openmotion、OpenMontage 等）は**文字の借鉴のみで、コードを複製していません**。

---

## ⭐ スターを押す？

気に入ったら、GitHub Star を押して人気にしてもらえると嬉しいです。もしくはスキャンして作者にエネルギーをチャージ。

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills" target="_blank">
    <img src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=for-the-badge&label=★%20Star&labelColor=0f172a&color=f1f5f9" alt="Star on GitHub" height="36">
  </a>
  <br>
  <sub>Star を押すと、より多くの人に届きます ⭐</sub>
</p>

<p align="center">
  <sub>個人チャージ · 扫码即到、エネルギー量自由 ⚡</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/支付宝红包.jpg" alt="Alipay Red Packet" width="180"><br><sub>Alipay · 紅包</sub></td>
    <td align="center"><img src="./sponsor/支付宝收款码.png" alt="Alipay" width="180"><br><sub>Alipay</sub></td>
  </tr>
</table>

<p align="center">
  <sub>法人 / 高額 · 会社チャネル、請求書発行可 🏢</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信收款码.png" alt="WeChat Pay" width="180"><br><sub>WeChat</sub></td>
    <td align="center"><img src="./sponsor/公司收款码.jpg" alt="Company QR" width="180"><br><sub>会社の口座</sub></td>
  </tr>
</table>

<p align="center">
  <sub>チャージのたびにスキル庫のバッテリーが減らない。ありがとうございます 🙌</sub>
</p>

<p align="center">
  <sub><strong>MIT + Apache-2.0 デュアルライセンス</strong> · サードパーティ部品は元のライセンスを保持</sub>
</p>

---

## 📮 お問い合わせ

ご質問・コラボ・バグ発見など、お気軽にどうぞ。

<p align="center">
  <sub>📧 <a href="mailto:mozziechu@kanducloud.com">mozziechu@kanducloud.com</a></sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信联系我.png" alt="WeChat Contact" width="180"><br><sub>WeChat · 連絡はこちら</sub></td>
  </tr>
</table>
