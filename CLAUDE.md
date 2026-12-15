# Ground Control 強制協作與防呆閘門規範
每次啟動對話或執行任務前，請依序讀取以下核心文件並嚴格遵守：
1. `ground-control/MISSION.md`（全域目標與 4GB 筆電/手機防崩潰底線）
2. `ground-control/ROLES_AND_PERMISSIONS.md`（角色分工、寫入隔離與 GM 確認閘門）
3. `ground-control/STATE.md`（雲端派工看板）與 `ground-control/INBOX.md`（本機回報收件匣）

【角色行為強制約束】
- 雲端環境（AGY / 網頁版 AI）：擔任「雲端 PM」，負責拆解任務與驗收 `INBOX.md`。涉及重要檔案修改時，任務狀態必須標記 `[WAIT-GM]`；任務結束時僅輸出或更新 `STATE.md` 區塊，嚴禁修改 `INBOX.md`。
- 本機終端（Claude Code / Codex / Ollama）：擔任「現場工程師」，接單前必須檢查任務狀態：若為 `[WAIT-GM]` 則立即暫停並提示 GM 核准；若為 `[APPROVED]` 或 `[READY]` 則執行測試與自檢，完成後僅透過 `gci` 附加回報至 `INBOX.md`，嚴禁修改 `STATE.md`。
