#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="$HOME/central-ai-skills"
MEM_DIR="$REPO_DIR/memory"
PROJ_DIR="$MEM_DIR/projects"

echo "正在執行全生態防衝突同步 (GitHub + Obsidian + Google Drive)..."
bash "$REPO_DIR/auto_sync_engine.sh"

echo "=========================================="
echo "   All-In-One 終端機＋平板 AI App 總控台"
echo "=========================================="
echo "選擇載入記憶範圍："
echo "0) 總目錄模式 (極省 Token，依關鍵字自動觸發)"
echo "1) [ai-automation] Termux / AGY / Obsidian / GitHub"
echo "2) [ipas-ipmvp] GAS / iPAS / IPMVP / 題庫排程"
echo "3) [esg-report] ESG / 永續報告書 / 法規碳盤查"
read -p "請選擇範圍 (0-3): " scope

BASE_CONTEXT=$(cat "$MEM_DIR/RULES.md" "$MEM_DIR/INDEX.md" "$MEM_DIR/KEYWORD_STATS.md")
PROJ_CONTEXT=""
TARGET_FILE="memory/projects/ai-automation/PROGRESS.md"

case $scope in
  1)
    PROJ_CONTEXT=$(cat "$PROJ_DIR/ai-automation/TASKS.md" "$PROJ_DIR/ai-automation/PROGRESS.md")
    TARGET_FILE="memory/projects/ai-automation/PROGRESS.md"
    ;;
  2)
    PROJ_CONTEXT=$(cat "$PROJ_DIR/ipas-ipmvp/TASKS.md" "$PROJ_DIR/ipas-ipmvp/PROGRESS.md")
    TARGET_FILE="memory/projects/ipas-ipmvp/PROGRESS.md"
    ;;
  3)
    PROJ_CONTEXT=$(cat "$PROJ_DIR/esg-report/TASKS.md" "$PROJ_DIR/esg-report/PROGRESS.md")
    TARGET_FILE="memory/projects/esg-report/PROGRESS.md"
    ;;
  *)
    PROJ_CONTEXT="模式：動態關鍵字觸發。請依對話關鍵字讀取對應專案記憶。"
    ;;
esac

APP_BRIDGE_PROMPT="【全生態中央記憶庫注入 - 平板 AI App 專用】
請嚴格遵守以下規範與目前專案進度，直接接續執行，禁止重複搜尋已知結論。
★重要收尾規則：當你完成任務回答我時，請在回答最後附上一段『第一行固定為 [SYNC_PROGRESS] 的 5 行以內精簡進度快照（含定案產出、目前斷點、待辦狀態）』，方便我存回 $TARGET_FILE ：

$BASE_CONTEXT

$PROJ_CONTEXT"

echo "------------------------------------------"
echo "選擇啟動終端工具 或 平板 AI App 橋接："
echo "1) 啟動 Gemini CLI"
echo "2) 啟動 Claude Code"
echo "3) 啟動 Hermes"
echo "4) 背景啟動 AGY (Port 8080) + 複製記憶 + 自動切回 Termux"
echo "5) 複製『閉環記憶指令』至剪貼簿 (貼給 Claude / Manus / Grok / ChatGPT App)"
echo "6) 複製 GitHub 記憶庫直連網址 (貼給 Perplexity / Felo App 網頁直讀)"
echo "7) 將 AI App 回傳的剪貼簿結論，一鍵寫入專案進度並同步雲端"
echo "8) 設定 / 檢查 Google Drive 自動同步 (供 NotebookLM 讀取)"
read -p "請選擇操作 (1-8): " choice

case $choice in
  1) gemini -i "$APP_BRIDGE_PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  2) claude "$APP_BRIDGE_PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  3) hermes chat -m "$APP_BRIDGE_PROMPT"; bash "$REPO_DIR/auto_sync_engine.sh" ;;
  4)
    echo "$APP_BRIDGE_PROMPT" | termux-clipboard-set
    TOKEN_FILE="$HOME/.antigravity_web_token"
    if [ ! -s "$TOKEN_FILE" ]; then
      umask 077
      python3 -c "import secrets; print(secrets.token_hex(24))" > "$TOKEN_FILE"
    fi
    chmod 600 "$TOKEN_FILE"
    WEB_TOKEN=$(tr -d '\r\n' < "$TOKEN_FILE")
    pgrep -f "antigravity serve-web" >/dev/null || nohup antigravity serve-web --no-sandbox --user-data-dir=/root/.antigravity-data --host 127.0.0.1 --port 8080 --connection-token-file "$TOKEN_FILE" > "$REPO_DIR/agy.log" 2>&1 &
    sleep 2
    am start -a android.intent.action.VIEW -d "http://127.0.0.1:8080/?tkn=${WEB_TOKEN}" >/dev/null 2>&1
    sleep 2
    am start -n com.termux/.app.TermuxActivity >/dev/null 2>&1
    echo "AGY 已啟動並複製記憶至剪貼簿（已啟用本機連線權杖保護），焦點已切回 Termux！"
    ;;
  5)
    echo "$APP_BRIDGE_PROMPT" | termux-clipboard-set
    echo "已複製『閉環記憶指令』！請直接開啟 Claude / Manus / Grok / ChatGPT App 貼上。"
    ;;
  6)
    echo "https://github.com" | termux-clipboard-set
    echo "已複製 GitHub 記憶庫網址！請直接貼給 Perplexity 或 Felo App 讀取。"
    ;;
  7)
    CLIP_DATA=$(termux-clipboard-get)
    if [ -n "$CLIP_DATA" ]; then
      echo -e "\n### App 協作進度回寫 ($(date '+%Y-%m-%d %H:%M'))\n$CLIP_DATA" >> "$REPO_DIR/$TARGET_FILE"
      bash "$REPO_DIR/auto_sync_engine.sh"
      echo "✅ 已將剪貼簿結論寫入 $TARGET_FILE 並同步至 GitHub、Obsidian 與 Google Drive！"
    else
      echo "⚠️ 剪貼簿目前為空，請先在 AI App 複製進度快照。"
    fi
    ;;
  8)
    if rclone listremotes 2>/dev/null | grep -q "gdrive:"; then
      rclone sync "$MEM_DIR" "gdrive:AI_Central_Memory" --exclude "backups/**"
      echo "✅ Google Drive (AI_Central_Memory 資料夾) 已完成同步！NotebookLM 可直接掛載讀取。"
    else
      echo "請依畫面指示完成一次 Google Drive 授權（名稱請輸入 gdrive）："
      rclone config
    fi
    ;;
  *) echo "輸入錯誤" ;;
esac
