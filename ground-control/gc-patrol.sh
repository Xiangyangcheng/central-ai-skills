#!/usr/bin/env bash
set -e
REPO_DIR="$HOME/central-ai-skills"
STATE_FILE="$REPO_DIR/ground-control/STATE.md"
INBOX_FILE="$REPO_DIR/ground-control/INBOX.md"
cd "$REPO_DIR"

git pull --rebase origin main >/dev/null 2>&1 || true
PENDING_COUNT=$(grep -c "\- \[ \]" "$STATE_FILE" || true)
WAIT_GM_COUNT=$(grep -c "\[WAIT-GM\]" "$STATE_FILE" || true)
INBOX_COUNT=$(grep -c "^- \[20" "$INBOX_FILE" || true)

REPORT="📊 巡檢：待辦 ${PENDING_COUNT} 項 (待GM核准 ${WAIT_GM_COUNT}) | 收件匣 ${INBOX_COUNT} 封"
echo "$REPORT"

if command -v termux-notification >/dev/null 2>&1; then
  if [ "$PENDING_COUNT" -gt 0 ] || [ "$INBOX_COUNT" -gt 0 ]; then
    termux-notification --title "Ground Control 營運長回報" --content "$REPORT" --id "gc-patrol"
  fi
fi
