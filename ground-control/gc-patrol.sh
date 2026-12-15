#!/usr/bin/env bash
set -e
REPO_DIR="$HOME/central-ai-skills"
STATE_FILE="$REPO_DIR/ground-control/STATE.md"
cd "$REPO_DIR"

git pull --rebase origin main >/dev/null 2>&1 || true
PENDING_COUNT=$(grep -c "\- \[ \]" "$STATE_FILE" || true)
LOCK_LINE=$(grep "\*\*Active Lock\*\*:" "$STATE_FILE" || true)
IS_LOCKED="NO"
[[ "$LOCK_LINE" != *"NONE"* ]] && IS_LOCKED="YES"

REPORT="📊 Ground Control 巡檢：待辦任務 ${PENDING_COUNT} 項 | 鎖定狀態: ${IS_LOCKED}"
echo "$REPORT"

if command -v termux-notification >/dev/null 2>&1; then
  if [ "$PENDING_COUNT" -gt 0 ] || [ "$IS_LOCKED" = "YES" ]; then
    termux-notification --title "Ground Control 查房提醒" --content "$REPORT" --id "gc-patrol"
  fi
fi
