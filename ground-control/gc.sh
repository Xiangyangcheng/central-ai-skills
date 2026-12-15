#!/usr/bin/env bash
set -e
CMD="${1:-sync}"
YM=$(date +%Y-%m)
NOW=$(date "+%Y-%m-%d %H:%M")

case "$CMD" in
  sync)
    git pull --rebase 2>/dev/null || true
    echo "=== GROUND CONTROL CONTEXT (雙軌 + GM閘門) ==="
    cat ground-control/MISSION.md ground-control/ROLES_AND_PERMISSIONS.md ground-control/STATE.md ground-control/INBOX.md
    echo "=============================================="
    ;;
  approve)
    TID="${2:-}"
    if [ -z "$TID" ]; then
      sed -i.bak "s/\[WAIT-GM\]/[APPROVED]/g" ground-control/STATE.md && rm -f ground-control/STATE.md.bak
      echo "✅ GM 已核准所有 [WAIT-GM] 任務放行！"
    else
      sed -i.bak "/${TID}/s/\[WAIT-GM\]/[APPROVED]/g" ground-control/STATE.md && rm -f ground-control/STATE.md.bak
      echo "✅ GM 已核准任務 [${TID}] 放行！"
    fi
    if [ -d .git ]; then
      git add ground-control/STATE.md
      git commit -m "chore(gc-gm): approve task ${TID:-ALL}" || true
      git push 2>/dev/null || true
    fi
    ;;
  lock)
    AGENT="${2:-Local-CLI}"
    sed -i.bak "s|- \*\*Active Lock\*\*:.*|- **Active Lock**: \`${AGENT} @ ${NOW}\`|" ground-control/STATE.md && rm -f ground-control/STATE.md.bak
    echo "🔒 已由 ${AGENT} 標記鎖定"
    ;;
  inbox|done)
    AGENT="${2:-Local-CLI}"
    TID="${3:-TASK}"
    MSG="${4:-完成任務回報}"
    LOG="ground-control/logs/${YM}.md"
    echo "- [${NOW}] [${AGENT}] [${TID}] ${MSG}" >> ground-control/INBOX.md
    echo "- [${NOW}] [${AGENT}] [${TID}] ${MSG}" >> "$LOG"
    if [ -d .git ]; then
      git add -A
      git commit -m "chore(gc-inbox): [${TID}] ${MSG}" || true
      git push 2>/dev/null || echo "⚠️ 本地已提交（離線狀態）"
    fi
    echo "📥 [${TID}] 已寫入 PM 收件匣 (INBOX.md)、歸檔日誌並推送上雲！"
    ;;
  *)
    echo "用法: gc.sh [sync | approve [TaskID] | inbox <Agent> <TaskID> <摘要> | lock <Agent>]"
    ;;
esac
