window.__ModuleLoader__.load({
  id: '@local/cdthings-render-skills',
  factory(require) {
    const React = require('react');
    const h = React.createElement;

    const SKILLS = [
      { id: 'cdthings-render-workflow', cat: '路由', title: '渲染技能总路由', desc: '三层路由表：内置 6 + campus 7 组 + WorkBuddy 9 组，372 个外部技能' },
      { id: 'cdthings-image-render', cat: '图片', title: '图片渲染', desc: '出图提示词 / 抠图 / 表情包合成 / 压缩' },
      { id: 'cdthings-seedance-video', cat: 'AI 视频', title: 'Seedance 视频生成', desc: '@引用语法 / 分镜表 / 锁定行 / 续写' },
      { id: 'cdthings-ffmpeg-edit', cat: '剪辑', title: 'ffmpeg 剪辑合成', desc: '单命令多操作 / 平台预设 / 字幕 / 验证' },
      { id: 'cdthings-threejs-render', cat: '3D', title: 'three.js 3D 渲染', desc: '模型链路 / PBR / 性能巡检' },
      { id: 'cdthings-motion-graphics', cat: '动效', title: '图形动效', desc: 'HTML 时间轴 / 镜头配方 / 节拍同步' },
    ];

    const GROUPS = [
      { id: 'emilio-threejs', title: 'emilio-threejs（28）', desc: 'three.js/R3F 场景·材质·动画·shader·性能·模型链路' },
      { id: 'cloudai-threejs', title: 'cloudai-threejs（18）', desc: 'three.js 子技能（cloudai 版）' },
      { id: 'city3d', title: 'city3d', desc: 'OSM/DEM → three.js 城市' },
      { id: 'geo-3d-terrain', title: 'geo-3d-terrain', desc: '卫星影像 + 高程 → 3D 地形' },
      { id: 'awesome-3d', title: 'awesome-3d', desc: '3D 技能/资源索引' },
      { id: 'mengto-media', title: 'mengto 媒体（7）', desc: 'AI 头像/数字孪生/HTML 视频/Unsplash/URL→动效' },
      { id: 'mengto-video-editing', title: 'mengto 剪辑（14）', desc: '长转短/教程片/短视频/TikTok/making-of' },
      { id: 'mengto-3d', title: 'mengto 3D（51）', desc: '3D 材质/程序化角色/镜头/粒子/光照' },
      { id: 'mengto-illustration', title: 'mengto 插画（15）', desc: 'flat/line/halftone/gouache/isometric 等风格' },
      { id: 'mengto-procedural-film', title: 'mengto 程序化短片（9）', desc: 'chrome 字标/手/转场/AR 读数' },
      { id: 'mengto-web-design', title: 'mengto 网页动效（117）', desc: 'three.js 滚动世界/GSAP/WebGL/landing/风格' },
      { id: 'mengto-workflow', title: 'mengto 工作流（6）', desc: '开发工作流' },
      { id: 'blender-skills', title: 'blender-skills（96）', desc: 'Blender 全流程：建模/雕刻/绑定/材质/灯光/渲染' },
      { id: 'ai-holo-card', title: 'ai-holo-card', desc: '全息卡片（AR）' },
      { id: 'cdthings-anime-video', title: 'cdthings-anime-video', desc: '动漫视频包' },
      { id: 'cdthings-video-package', title: 'cdthings-video-package', desc: '视频包管线' },
      { id: 'char-refboard', title: 'char-refboard', desc: '角色参考板' },
      { id: 'pixel2motion-skill', title: 'pixel2motion', desc: '像素动效' },
      { id: 'retro-pixel-icon', title: 'retro-pixel-icon', desc: '复古像素图标' },
      { id: 'sculta-modeling', title: 'sculta-modeling', desc: 'Sculta 建模' },
      { id: 'sticker-pack-studio', title: 'sticker-pack-studio', desc: '表情包工坊' },
    ];

    function PanelIcon({ size, active }) {
      return h('svg', {
        viewBox: '0 0 24 24',
        width: size || 18,
        height: size || 18,
        'aria-hidden': true,
        style: { color: active ? 'var(--dsw-alias-accent, #247bbf)' : 'var(--dsw-alias-text, currentColor)', display: 'block' },
      },
        h('path', { d: 'M12 2 L21 7 L21 17 L12 22 L3 17 L3 7 Z', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.5, 'stroke-linejoin': 'round' }),
        h('path', { d: 'M10 9 L16 12 L10 15 Z', fill: 'currentColor' }),
      );
    }

    function SectionTitle({ children }) {
      return h('div', {
        style: { padding: '8px 16px 4px', fontSize: 11, fontWeight: 600, letterSpacing: '0.05em', textTransform: 'uppercase', opacity: 0.5 },
      }, children);
    }

    function Panel() {
      const [copied, setCopied] = React.useState('');
      const [open, setOpen] = React.useState(null);

      function copySkill(name) {
        const t = '/skill ' + name;
        (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(
          () => { setCopied(name); setTimeout(() => setCopied(''), 1500); },
          () => {},
        );
      }

      function detail(s) {
        const body = SKILL_BODIES[s.id];
        if (!body) return null;
        return h('div', {
          key: s.id + '-detail',
          style: { padding: '10px 12px', borderBottom: '1px solid var(--dsw-alias-border, rgba(128,128,128,0.2))', fontSize: 12, lineHeight: 1.6, whiteSpace: 'pre-wrap', fontFamily: 'inherit', maxHeight: 360, overflowY: 'auto' },
        }, body);
      }

      return h('div', { style: { display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' } },
        h('div', { style: { padding: '14px 16px 4px', fontSize: 15, fontWeight: 600 } }, '渲染技能合集'),
        h('div', { style: { padding: '0 16px 10px', fontSize: 12, opacity: 0.7 } },
          '按需执行的媒体工作流技能：先读总路由，再按任务加载对应技能。外部组（campus-digital-twin + WorkBuddy）已随插件打包，共 372 个。'),
        h('div', { style: { flex: 1, overflowY: 'auto' } },
          h(SectionTitle, null, '内置 6 技能（管线方法论）'),
          SKILLS.flatMap(s => [
            h('div', { key: s.id, style: { cursor: 'pointer' } },
              h('div', {
                onClick: () => setOpen(open === s.id ? null : s.id),
                style: {
                  display: 'flex', alignItems: 'center', gap: 10,
                  padding: '10px 12px',
                  borderBottom: '1px solid var(--dsw-alias-border, rgba(128,128,128,0.2))',
                },
              },
                h('span', { style: { fontSize: 11, padding: '2px 6px', borderRadius: 4, background: 'var(--dsw-alias-badge-bg, rgba(128,128,128,0.15))', color: 'var(--dsw-alias-text-secondary, inherit)', minWidth: 48, textAlign: 'center', flexShrink: 0 } }, s.cat),
                h('div', { style: { flex: 1, minWidth: 0 } },
                  h('div', { style: { fontWeight: 500, fontSize: 13 } }, s.title),
                  h('div', { style: { fontSize: 12, opacity: 0.7, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' } }, s.desc),
                ),
                h('button', {
                  onClick: (e) => { e.stopPropagation(); copySkill(s.id); },
                  style: { fontSize: 12, padding: '4px 10px', borderRadius: 6, border: '1px solid var(--dsw-alias-border, rgba(128,128,128,0.3))', background: 'var(--dsw-alias-button-bg, transparent)', color: 'inherit', cursor: 'pointer', whiteSpace: 'nowrap' },
                }, copied === s.id ? '已复制 ✓' : '复制指令'),
              ),
              open === s.id ? detail(s) : null,
            ),
          ]),
          h(SectionTitle, null, '外部技能组（campus-digital-twin + WorkBuddy，随插件分发）'),
          GROUPS.flatMap(g => [
            h('div', {
              key: g.id,
              style: { display: 'flex', alignItems: 'center', gap: 10, padding: '8px 12px', borderBottom: '1px solid var(--dsw-alias-border, rgba(128,128,128,0.2))', fontSize: 13 },
            },
              h('div', { style: { flex: 1, minWidth: 0 } },
                h('div', { style: { fontWeight: 500 } }, g.title),
                h('div', { style: { fontSize: 12, opacity: 0.7, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' } }, g.desc),
              ),
            ),
          ]),
        ),
        h('div', { style: { padding: '10px 16px', borderTop: '1px solid var(--dsw-alias-border, rgba(128,128,128,0.2))', fontSize: 11, opacity: 0.65 } },
          '外部技能在会话内以 /skill <组名>-<技能名> 调用；组清单见 skills/groups/ 下 _meta.json。'),
      );
    }

    const SKILL_BODIES = {
      'cdthings-render-workflow': [
        '渲染技能总路由（任何媒体任务的第一步）',
        '',
        '三层路由表：',
        '1. 内置 6 技能（管线方法论）：',
        '   - 出图/海报/表情包 → cdthings-image-render',
        '   - AI 视频（Seedance）→ cdthings-seedance-video',
        '   - 剪辑/拼接/字幕/多平台裁切 → cdthings-ffmpeg-edit',
        '   - 3D 场景/模型检查压缩 → cdthings-threejs-render',
        '   - 图形动效/HTML 时间轴 → cdthings-motion-graphics',
        '2. 外部组（campus-digital-twin 7 组 + WorkBuddy 9 组，共 372 技能）：',
        '   - three.js：emilio-threejs-* / cloudai-threejs-*',
        '   - 城市/地形：city3d / geo-3d-terrain',
        '   - 媒体/剪辑/3D/插画/短片/网页/工作流：mengto-*',
        '   - Blender：blender-skills-*（96 子技能）',
        '   - 独立工具：ai-holo-card / cdthings-anime-video / cdthings-video-package / char-refboard / pixel2motion / retro-pixel-icon / sculta-modeling / sticker-pack-studio',
        '',
        '管线阶段：策划 → 素材 → 生成/拍摄 → 剪辑合成 → 动效包装 → 验收',
        '规则：本地优先；小预算试跑；阶段产物可重放；素材来源记录。',
      ].join('\n'),
      'cdthings-image-render': [
        '图片渲染管线',
        '',
        '提示词结构：主体+细节+风格+镜头+光影+负面清单',
        '工作流：生成（单组）→ rembg 抠图 → Pillow 合成（宫格/海报/GIF）→ 压缩',
        '命名：<scene>_<idx>_<variant>；输出目录只含产物 + sources.md',
        '相关外部：sticker-pack-studio / char-refboard',
        '验收：抠图边缘 4x 无锯齿；GIF 首尾无跳变。',
      ].join('\n'),
      'cdthings-seedance-video': [
        'Seedance 2.0 视频生成',
        '',
        '约束：素材 ≤12（图9/视频3/音频3）；无真人脸；480–720p；4–15s/段',
        '@引用：@Image1 as first frame / @Video1 camera movement / @Audio1 soundtrack',
        '分镜表：镜号/景别/机位/画面内/视线/动作/光影/锁定行',
        '锁定行：每镜结尾重申光影/人物/站位',
        '续写：以已接受片段结尾帧为新首帧',
        '相关外部：cdthings-anime-video / mengto-video-editing-*',
        '验收：每段结尾帧符合锁定行；跨段抽 3 帧查色温连续。',
      ].join('\n'),
      'cdthings-ffmpeg-edit': [
        'ffmpeg 剪辑合成',
        '',
        '原则：一条命令完成多操作（裁剪+竖屏+字幕+响度一次编码）',
        '平台预设：tiktok/reels/shorts=9:16/1080x1920/-14LUFS；youtube=16:9/1920x1080',
        '字幕：Whisper 转写 → ASS 样式 → 烧录或外挂轨',
        '拼接：同编码 concat demuxer；跨编码先统一转码；xfade 转场',
        '相关外部：mengto-video-editing-*（长转短/教程/TikTok）',
        '验收：ffprobe 可解析；响度 -14±1 LUFS；拼接处音画同步。',
      ].join('\n'),
      'cdthings-threejs-render': [
        'three.js 3D 渲染',
        '',
        '模型链路：inspect → fix → optimize → animate/customize',
        '场景：三点光+体积光；PBR 走 KTX2；后处理按需',
        '巡检：draw call/内存泄漏/色彩空间/mixer 卡死',
        '相关外部：emilio-threejs-*（具体技能）/ city3d / geo-3d-terrain / mengto-3d-*',
        '验收：移动端 60fps（draw call <100，纹理 <128MB）。',
      ].join('\n'),
      'cdthings-motion-graphics': [
        '图形动效',
        '',
        'HTML 时间轴：.clip + data-start/data-duration/data-track-index',
        '确定性规则：禁 Date.now()/无种子 random/网络 fetch/play-pause',
        '镜头配方卡 10 类；BGM 同步：librosa BPM → 抽帧回测 ≤3 帧',
        '相关外部：pixel2motion-skill / mengto-web-design-* / mengto-procedural-film-*',
        '验收：两次渲染逐帧 diff 为空；抽 10 帧无穿帮。',
      ].join('\n'),
    };

    return {
      inject: ['slots'],
      apply(ctx) {
        // 左侧栏面板图标
        ctx.slots.inject('sidebar.panellist', () => ctx.slots.register({
          name: 'sidebar.panellist',
          id: 'render-skills',
          order: 50,
          label: '渲染技能合集',
        }, PanelIcon));

        // 主面板内容
        ctx.slots.inject('main', () => ctx.slots.register({
          name: 'main',
          key: 'render-skills',
        }, Panel));
      },
    };
  },
});
