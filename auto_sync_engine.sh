#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"
BACKUP_DIR="$MEM_DIR/backups"

cd "$REPO_DIR" || exit 1

python3 "$REPO_DIR/keyword_miner.py" 2>/dev/null

TODAY=$(date '+%Y-%m-%d')
tar -czf "$BACKUP_DIR/memory_$TODAY.tar.gz" -C "$MEM_DIR" projects INDEX.md KEYWORD_STATS.md 2>/dev/null
find "$BACKUP_DIR" -type f -mtime +7 -delete 2>/dev/null

git add .
if ! git diff-index --quiet HEAD -- 2>/dev/null; then
  git commit -m "Auto-sync All-In-One Brain & App Bridge: $(date '+%Y-%m-%d %H:%M')" >/dev/null 2>&1
fi

git fetch origin main >/dev/null 2>&1
git merge -s recursive -X ours origin/main -m "Auto-merge with local priority" >/dev/null 2>&1
git push -u origin main >/dev/null 2>&1

if rclone listremotes 2>/dev/null | grep -q "gdrive:"; then
  rclone sync "$MEM_DIR" "gdrive:AI_Central_Memory" --exclude "backups/**" >/dev/null 2>&1
fi
