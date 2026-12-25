#!/usr/bin/env bash
# 关键节点 Git 同步辅助脚本
# 用法：
#   ./scripts/sync.sh status
#   ./scripts/sync.sh pull
#   ./scripts/sync.sh push "commit message"
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# 默认不交互等待凭据；如未登录，直接报错提示（先 gh auth login）
export GIT_TERMINAL_PROMPT="${GIT_TERMINAL_PROMPT:-0}"

cmd="${1:-status}"
branch="$(git rev-parse --abbrev-ref HEAD)"

case "$cmd" in
  status)
    git status -sb
    ;;
  pull)
    echo "== git pull --rebase origin $branch =="
    git pull --rebase origin "$branch"
    ;;
  push)
    msg="${2:-}"
    if [ -z "$msg" ]; then
      echo "usage: ./scripts/sync.sh push \"commit message\"" >&2
      exit 1
    fi
    git add -A
    if git diff --cached --quiet; then
      echo "no changes to commit"
      exit 0
    fi
    git commit -m "$msg"
    git push -u origin "$branch"
    ;;
  *)
    echo "usage: ./scripts/sync.sh status|pull|push \"message\"" >&2
    exit 1
    ;;
esac
