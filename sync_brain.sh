#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"

echo "正在執行全生態防衝突同步..."
bash "$REPO_DIR/auto_sync_engine.sh"

CONTEXT=$(cat "$MEM_DIR/RULES.md" "$MEM_DIR/TASKS.md" "$MEM_DIR/PROGRESS.md" "$MEM_DIR/KNOWLEDGE_INDEX.md")

PROMPT="請嚴格遵守以下全生態中央記憶庫內容，直接接續目前進度執行，禁止重複搜尋已知結論。任務完成後請務必更新 memory/TASKS.md、memory/PROGRESS.md 與 memory/KNOWLEDGE_INDEX.md：

$CONTEXT"

echo "=========================================="
echo "   All-In-One 終極中央大腦完全體控制台"
echo "=========================================="
echo "1) 啟動 Gemini CLI (自動注入最新記憶)"
echo "2) 啟動 Claude Code (自動注入最新記憶)"
echo "3) 啟動 Hermes (自動注入最新記憶)"
echo "4) 背景啟動 AGY (AntiGravity) 並複製記憶 + 自動切回 Termux"
echo "5) 複製完整記憶至平板剪貼簿 (貼給 ChatGPT)"
echo "6) 立即執行防衝突同步並備份至 GitHub & Obsidian"
echo "7) 診斷 GitHub 遠端連線狀態與查看目前進度"
read -p "請選擇操作 (1-7): " choice

case $choice in
  1) 
    gemini -i "$PROMPT"
    bash "$REPO_DIR/auto_sync_engine.sh"
    ;;
  2) 
    claude "$PROMPT"
    bash "$REPO_DIR/auto_sync_engine.sh"
    ;;
  3) 
    hermes chat -m "$PROMPT"
    bash "$REPO_DIR/auto_sync_engine.sh"
    ;;
  4)
    echo "$PROMPT" | termux-clipboard-set
    pgrep -f "antigravity serve-web" >/dev/null || nohup antigravity serve-web --no-sandbox --user-data-dir=/root/.antigravity-data --host 127.0.0.1 --port 8080 --without-connection-token > "$REPO_DIR/agy.log" 2>&1 &
    sleep 2
    am start -a android.intent.action.VIEW -d "http://127.0.0.1:8080" >/dev/null 2>&1
    sleep 2
    am start -n com.termux/.app.TermuxActivity >/dev/null 2>&1
    echo "AGY 已在背景運行 (Port 8080)，記憶已複製至剪貼簿並自動切回 Termux！"
    ;;
  5) 
    echo "$PROMPT" | termux-clipboard-set
    echo "已將最新記憶庫複製到平板剪貼簿！可直接切換至 ChatGPT 貼上。"
    ;;
  6)
    bash "$REPO_DIR/auto_sync_engine.sh"
    echo "已完成全生態防衝突同步、索引壓縮與備份！"
    ;;
  7)
    cd "$REPO_DIR" || exit
    echo "=== GitHub 遠端連線診斷 ==="
    git remote -v
    git status -s
    echo "=== 目前工作清單 (TASKS.md) ==="
    cat "$MEM_DIR/TASKS.md"
    echo "=== 目前執行進度 (PROGRESS.md) ==="
    cat "$MEM_DIR/PROGRESS.md"
    ;;
  *) echo "輸入錯誤" ;;
esac
