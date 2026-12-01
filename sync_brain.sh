#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"
PROJ_DIR="$MEM_DIR/projects"

echo "正在執行全生態關鍵字分析與防衝突同步..."
bash "$REPO_DIR/auto_sync_engine.sh"

echo "=========================================="
echo "   All-In-One 關鍵字專案導航大腦"
echo "=========================================="
echo "選擇要載入的專案記憶範圍："
echo "0) 僅載入總目錄 (極省 Token，由 AI 依對話關鍵字自動觸發)"
echo "1) [ai-automation] Termux / AGY / Obsidian / GitHub"
echo "2) [ipas-ipmvp] GAS / iPAS / IPMVP / 題庫排程"
echo "3) [esg-report] ESG / 永續報告書 / 法規碳盤查"
read -p "請選擇記憶範圍 (0-3): " scope

BASE_CONTEXT=$(cat "$MEM_DIR/RULES.md" "$MEM_DIR/INDEX.md" "$MEM_DIR/KEYWORD_STATS.md")
PROJ_CONTEXT=""

case $scope in
  1) PROJ_CONTEXT=$(cat "$PROJ_DIR/ai-automation/TASKS.md" "$PROJ_DIR/ai-automation/PROGRESS.md") ;;
  2) PROJ_CONTEXT=$(cat "$PROJ_DIR/ipas-ipmvp/TASKS.md" "$PROJ_DIR/ipas-ipmvp/PROGRESS.md") ;;
  3) PROJ_CONTEXT=$(cat "$PROJ_DIR/esg-report/TASKS.md" "$PROJ_DIR/esg-report/PROGRESS.md") ;;
  *) PROJ_CONTEXT="模式：動態關鍵字觸發。請在對話出現關鍵字時，直接讀取對應 memory/projects/ 子資料夾。" ;;
esac

PROMPT="請嚴格遵守以下分層記憶庫規範與專案進度，禁止重複搜尋已知結論。任務結束後請更新對應專案資料夾的 TASKS.md 與 PROGRESS.md：

$BASE_CONTEXT

$PROJ_CONTEXT"

echo "------------------------------------------"
echo "選擇執行的 AI 終端工具："
echo "1) 啟動 Gemini CLI"
echo "2) 啟動 Claude Code"
echo "3) 啟動 Hermes"
echo "4) 背景啟動 AGY (Port 8080) + 複製記憶 + 自動切回 Termux"
echo "5) 複製精準記憶至平板剪貼簿 (貼給 ChatGPT)"
echo "6) 檢視關鍵字統計表 (KEYWORD_STATS.md)"
read -p "請選擇操作 (1-6): " choice

case $choice in
  1) gemini -i "$PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  2) claude "$PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  3) hermes chat -m "$PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  4)
    echo "$PROMPT" | termux-clipboard-set
    pgrep -f "antigravity serve-web" >/dev/null || nohup antigravity serve-web --no-sandbox --user-data-dir=/root/.antigravity-data --host 127.0.0.1 --port 8080 --without-connection-token > "$REPO_DIR/agy.log" 2>&1 &
    sleep 2
    am start -a android.intent.action.VIEW -d "http://127.0.0.1:8080" >/dev/null 2>&1
    sleep 2
    am start -n com.termux/.app.TermuxActivity >/dev/null 2>&1
    echo "AGY 已啟動並複製指定專案記憶至剪貼簿！"
    ;;
  5)
    echo "$PROMPT" | termux-clipboard-set
    echo "已將精準專案記憶複製到平板剪貼簿，可直接切換至 ChatGPT 貼上！"
    ;;
  6)
    cat "$MEM_DIR/KEYWORD_STATS.md"
    ;;
  *) echo "輸入錯誤" ;;
esac
