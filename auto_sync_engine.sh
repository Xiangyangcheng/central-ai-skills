#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"
BACKUP_DIR="$MEM_DIR/backups"

cd "$REPO_DIR" || exit 1

TODAY=$(date '+%Y-%m-%d')
cp "$MEM_DIR/PROGRESS.md" "$BACKUP_DIR/PROGRESS_$TODAY.md" 2>/dev/null
cp "$MEM_DIR/TASKS.md" "$BACKUP_DIR/TASKS_$TODAY.md" 2>/dev/null
find "$BACKUP_DIR" -type f -mtime +7 -delete 2>/dev/null

if [ -f "$MEM_DIR/KNOWLEDGE_INDEX.md" ]; then
  awk '!seen[$0]++' "$MEM_DIR/KNOWLEDGE_INDEX.md" > "$MEM_DIR/KNOWLEDGE_INDEX.tmp" && mv "$MEM_DIR/KNOWLEDGE_INDEX.tmp" "$MEM_DIR/KNOWLEDGE_INDEX.md"
fi

git add .
if ! git diff-index --quiet HEAD -- 2>/dev/null; then
  git commit -m "Auto-sync All-In-One Brain: $(date '+%Y-%m-%d %H:%M')" >/dev/null 2>&1
fi

git fetch origin main >/dev/null 2>&1
git merge -s recursive -X ours origin/main -m "Auto-merge resolving conflict with local priority" >/dev/null 2>&1
git push -u origin main >/dev/null 2>&1
