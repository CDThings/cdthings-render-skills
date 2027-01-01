#!/usr/bin/env bash
# Sculta 便捷调用器 —— 免去每次记 npx 参数。
#
# ⚠️ 性能：本机实测（2026-12-13）
#   npx -y sculta-3d      → 4.5~5.6 秒（npx 解析层是瓶颈，不是引擎）
#   node <pkg>/bin/sculta.mjs → 0.31~0.36 秒（快约 15 倍）
#   引擎内核求值本身     → 15~37 毫秒
# 所以本脚本优先走已缓存包的 sculta.mjs，找不到才回退 npx。
#
# 用法：
#   sculta.sh spec                    # 语言速查
#   sculta.sh spec deform             # 加载主题
#   sculta.sh eval --out part.glb script.sculta      # 求值+导出
#   sculta.sh eval --scene --out a.step --render a.png script.sculta
#   sculta.sh lint --json part.sculta
#   sculta.sh inspect part.stl
#
# 多部件导出务必带 --scene，否则只导出最后一个部件。
set -uo pipefail

SCULTA_PKG="sculta-3d"
# npx 缓存目录：默认取系统 npm-cache（Windows 为 %LOCALAPPDATA%\npm-cache，Unix 为 ~/.npm/_npx），
# 也可用 $NPX_CACHE 环境变量覆盖。缓存不存在时自动回退 npx。
if [ -z "${NPX_CACHE:-}" ]; then
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) NPX_CACHE="$LOCALAPPDATA/npm-cache/_npx" ;;
    *)                     NPX_CACHE="$HOME/.npm/_npx" ;;
  esac
fi

# 找到已缓存的 sculta.mjs
SCULTA_MJS=""
if [ -d "$NPX_CACHE" ]; then
  for d in "$NPX_CACHE"/*/node_modules/$SCULTA_PKG/bin; do
    if [ -f "$d/sculta.mjs" ]; then
      SCULTA_MJS="$d/sculta.mjs"
      break
    fi
  done
fi

run() {
  if [ -n "$SCULTA_MJS" ]; then
    node "$SCULTA_MJS" "$@"
  else
    npx -y "$SCULTA_PKG" "$@"
  fi
}

cmd="${1:-spec}"
shift || true

case "$cmd" in
  spec|lint|inspect|draw)
    run "$cmd" "$@"
    ;;
  eval)
    # 读 stdin（heredoc 方式）或最后一个参数为脚本文件
    if [ "${1:-}" = "--" ]; then
      shift
      run eval "$@" < /dev/stdin
    else
      script="${@: -1}"
      args=("${@:1:$#-1}")
      if [ -f "$script" ]; then
        run eval "${args[@]}" < "$script"
      else
        run eval "$@"
      fi
    fi
    ;;
  *)
    echo "用法: sculta.sh {spec|eval|lint|inspect|draw} ..." >&2
    exit 1
    ;;
esac
