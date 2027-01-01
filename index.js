/**
 * cdthings-render-skills (cdthings 渲染技能合集) — Host 侧。
 *
 * 以 skills.registerProvider 注册一个文件驱动的技能 provider：
 *  - 内置 6 个：skills/*.md（路由、图片、Seedance、ffmpeg、three.js、图形动效）
 *  - 外部打包技能：skills/groups/<组>/ 下 SKILL.md 目录树（campus-digital-twin 与
 *    WorkBuddy 技能，随插件分发），_meta.json 提供清单与描述
 * 左侧栏面板与主面板由 Client 侧（client.js）注册。
 *
 * 可选服务用 ctx.inject 探测，避免在无 skills 注册表的组合中抛错。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const builtInDir = path.join(here, 'skills');
const groupsDir = path.join(here, 'skills', 'groups');

/** 内置技能 id → 文件与路由提示。 */
const BUILTIN = {
  'cdthings-render-workflow': {
    file: 'cdthings-render-workflow.md',
    whenToUse: '任何媒体任务（图片/视频/3D/动效）的第一步：用它把任务路由到最合适的技能。',
  },
  'cdthings-image-render': { file: 'cdthings-image-render.md' },
  'cdthings-seedance-video': { file: 'cdthings-seedance-video.md' },
  'cdthings-ffmpeg-edit': { file: 'cdthings-ffmpeg-edit.md' },
  'cdthings-threejs-render': { file: 'cdthings-threejs-render.md' },
  'cdthings-motion-graphics': { file: 'cdthings-motion-graphics.md' },
};

function stripFrontmatter(raw) {
  const m = raw.match(/^---\n[\s\S]*?\n---\n/);
  return m ? raw.slice(m[0].length) : raw;
}
function fmField(fmText, key) {
  const m = fmText.match(new RegExp(`^${key}:\\s*(.*)$`, 'm'));
  return m ? m[1].trim().replace(/^["']|["']$/g, '') : '';
}

/** 读取一个内置技能：{ name, description, whenToUse, content } */
function readBuiltIn(id) {
  const spec = BUILTIN[id];
  const p = path.join(builtInDir, spec.file);
  let raw;
  try {
    raw = fs.readFileSync(p, 'utf8');
  } catch {
    return { name: id, description: '（技能正文文件缺失）', content: `# ${id}\n\n(缺失：${spec.file})`, whenToUse: spec.whenToUse };
  }
  const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  const fmText = fmMatch ? fmMatch[1] : '';
  const body = fmMatch ? raw.slice(fmMatch[0].length) : raw;
  return {
    name: id,
    description: fmField(fmText, 'description') || spec.whenToUse || id,
    whenToUse: spec.whenToUse,
    content: stripFrontmatter(body),
  };
}

/** 外部打包技能条目（惰性构建，带缓存）。 */
let externalSkills;
function externalSkillList() {
  if (externalSkills) return externalSkills;
  const out = [];
  let groups;
  try {
    groups = fs.readdirSync(groupsDir, { withFileTypes: true }).filter((e) => e.isDirectory());
  } catch {
    externalSkills = out;
    return out;
  }
  for (const g of groups) {
    const metaPath = path.join(groupsDir, g.name, '_meta.json');
    let meta;
    try {
      meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
    } catch {
      continue;
    }
    const groupBase = path.join(groupsDir, g.name);
    for (const s of meta.skills || []) {
      const rel = s.path || '';
      const target = path.join(groupBase, rel);
      let raw;
      try {
        raw = fs.readFileSync(target, 'utf8');
      } catch {
        continue; // 源文件缺失时跳过
      }
      const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
      const fmText = fmMatch ? fmMatch[1] : '';
      const body = fmMatch ? raw.slice(fmMatch[0].length) : raw;
      out.push({
        id: s.id || s.name,
        displayName: s.displayName || s.name,
        group: g.name,
        description: s.description || fmField(fmText, 'description') || s.name,
        whenToUse: s.whenToUse || fmField(fmText, 'when_to_use') || '',
        content: body,
        target,
      });
    }
  }
  externalSkills = out;
  return out;
}

export function apply(ctx) {
  // skills 服务是可选的：组合未挂载 @deepseek-ai/dsh-skill 时静默跳过。
  // 注意：ctx.inject(['skills'], cb) 的回调参数是「上下文」（ctx.skills 已可用），
  // 不是服务本身 —— 与 dsh-cua 的 registerComputerUseSkill(ctx) 同一模式。
  return ctx.inject(['skills'], (scope) => {
    const skills = scope.skills;
    const disposers = [];
    // 1) 内置 6 个
    for (const id of Object.keys(BUILTIN)) {
      const s = readBuiltIn(id);
      disposers.push(skills.register({
        name: s.name,
        description: s.description,
        whenToUse: s.whenToUse,
        source: 'runtime',
        content: s.content,
        invocation: { modelInvocable: true, userInvocable: true },
        provider: 'cdthings-render-skills',
      }));
    }
    // 2) 外部打包技能（372 个）
    for (const s of externalSkillList()) {
      disposers.push(skills.register({
        name: s.id,
        description: `[${s.group}] ${s.description}`.slice(0, 500),
        whenToUse: s.whenToUse || undefined,
        source: 'runtime',
        content: `# ${s.displayName}\n\n（技能组 ${s.group}，源文件：${path.relative(here, s.target)}）\n\n` + s.content,
        invocation: { modelInvocable: true, userInvocable: true },
        provider: 'cdthings-render-skills',
      }));
    }
    return () => {
      for (const d of disposers) {
        try { d(); } catch { /* ignore */ }
      }
    };
  });
}
