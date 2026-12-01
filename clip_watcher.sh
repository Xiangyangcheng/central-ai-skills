#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"
LAST_HASH=""

while true; do
  CLIP=$(termux-clipboard-get 2>/dev/null)
  if echo "$CLIP" | grep -q "^\[SYNC_PROGRESS\]"; then
    CUR_HASH=$(echo "$CLIP" | md5sum | awk '{print $1}')
    if [ "$CUR_HASH" != "$LAST_HASH" ]; then
      LAST_HASH="$CUR_HASH"
      TARGET="memory/projects/ai-automation/PROGRESS.md"
      echo "$CLIP" | grep -qiE "GAS|iPAS|IPMVP|題庫|康軒|CSV" && TARGET="memory/projects/ipas-ipmvp/PROGRESS.md"
      echo "$CLIP" | grep -qiE "ESG|永續|報告書|GRI|SASB|TCFD|TNFD|IFRS" && TARGET="memory/projects/esg-report/PROGRESS.md"
      CLEAN_TEXT=$(echo "$CLIP" | sed 's/^\[SYNC_PROGRESS\]//g')
      echo -e "\n### 自動紀錄工作進度 ($(date '+%Y-%m-%d %H:%M'))\n$CLEAN_TEXT" >> "$REPO_DIR/$TARGET"
      bash "$REPO_DIR/auto_sync_engine.sh"
      termux-notification -t "AI 中央記憶庫" -c "已自動紀錄今日進度至 $TARGET 並同步上雲！" 2>/dev/null
    fi
  fi
  sleep 5
done
