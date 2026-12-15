#!/usr/bin/env bash
set -e
CMD="${1:-sync}"
YM=$(date +%Y-%m)
NOW=$(date "+%Y-%m-%d %H:%M")

case "$CMD" in
  sync)
    git pull --rebase 2>/dev/null || true
    echo "=== GROUND CONTROL CONTEXT ==="
    cat ground-control/MISSION.md ground-control/ROLES_AND_PERMISSIONS.md ground-control/STATE.md
    echo "=============================="
    ;;
  lock)
    AGENT="${2:-Local-CLI}"
    sed -i.bak "s|- \*\*Active Lock\*\*:.*|- **Active Lock**: \`${AGENT} @ ${NOW}\`|" ground-control/STATE.md && rm -f ground-control/STATE.md.bak
    echo "🔒 已由 ${AGENT} 鎖定 STATE.md"
    ;;
  done)
    AGENT="${2:-Local-CLI}"
    TID="${3:-TASK}"
    MSG="${4:-完成任務}"
    LOG="ground-control/logs/${YM}.md"
    sed -i.bak "s|- \*\*Active Lock\*\*:.*|- **Active Lock**: \`NONE\`|" ground-control/STATE.md
    sed -i.bak "s|- \*\*Last Sync\*\*:.*|- **Last Sync**: \`${NOW}\` by \`${AGENT}\`|" ground-control/STATE.md
    rm -f ground-control/STATE.md.bak
    echo "- [${NOW}] [${AGENT}] [${TID}] ${MSG}" >> "$LOG"
    if [ -d .git ]; then
      git add ground-control .antigravity
      git commit -m "chore(gc): [${TID}] ${MSG}" || true
      git push 2>/dev/null || echo "⚠️ 本地已提交（無遠端倉庫或離線狀態）"
    fi
    echo "✅ [${TID}] 已解鎖、寫入日誌並完成同步！"
    ;;
  *)
    echo "用法: ./ground-control/gc.sh [sync | lock <Agent> | done <Agent> <TaskID> <摘要>]"
    ;;
esac
