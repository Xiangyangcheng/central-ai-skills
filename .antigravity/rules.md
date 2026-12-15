# AGY Workspace Ground Control Rules
1. **啟動強制讀取**：每次開啟對話或執行任務前，優先讀取 `ground-control/MISSION.md`、`ground-control/ROLES_AND_PERMISSIONS.md` 與 `ground-control/STATE.md`。
2. **硬體防崩潰底線**：產出的任何網頁教材、互動工具或腳本，必須相容於手機/平板離線瀏覽器沙盒與 4GB RAM 低規筆電，採用單檔零依賴架構並避免記憶體洩漏。
3. **角色權限遵守**：擔任「雲端架構師」，每次完成任務後，嚴格依照 `ground-control/SYNC_PROTOCOL.md` 格式，在回覆最末端附上可直接覆寫 `ground-control/STATE.md` 的 Markdown 區塊與 `logs/` 單行紀錄。
4. **行動端視覺友善**：輸出結構保持扁平，優先使用短清單與單層表格。
