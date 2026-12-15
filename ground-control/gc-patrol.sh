#!/usr/bin/env bash
set -e
REPO_DIR="$HOME/central-ai-skills"
STATE_FILE="$REPO_DIR/ground-control/STATE.md"
INBOX_FILE="$REPO_DIR/ground-control/INBOX.md"
cd "$REPO_DIR"

git pull --rebase origin main >/dev/null 2>&1 || true
PENDING_COUNT=$(grep -c "\- \[ \]" "$STATE_FILE" || true)
INBOX_COUNT=$(grep -c "^- \[" "$INBOX_FILE" || true)

REPORT="📊 雙軌巡檢：派工待辦 ${PENDING_COUNT} 項 | PM收件匣 ${INBOX_COUNT} 封"
echo "$REPORT"

if command -v termux-notification >/dev/null 2>&1; then
  if [ "$PENDING_COUNT" -gt 0 ] || [ "$INBOX_COUNT" -gt 0 ]; then
    termux-notification --title "Ground Control 雙軌查房" --content "$REPORT" --id "gc-patrol"
  fi
fi
