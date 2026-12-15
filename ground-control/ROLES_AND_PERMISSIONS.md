# ROLES & PERMISSIONS MATRIX
> **Principle**: 雲端（含 AGY）負責「架構設計與推演」，本機負責「環境執行與狀態落盤」。

| 維度 | 本機端 AI (Termux / CLI / 本地模型) | 雲端 AI (AGY / 網頁版 Gemini & Claude) |
| :--- | :--- | :--- |
| **核心定位** | **執行官**：檔案讀寫、Git 操作、腳本測試 | **架構師**：複雜邏輯推演、長文解析、技能藍圖設計 |
| **`MISSION.md`** | 唯讀 | 可建議修訂，需人工確認 |
| **`STATE.md`** | **直接讀寫**：任務完成後即時更新 | **輸出更新區塊**：產生標準 Markdown 區塊供本機寫入 |
| **`logs/YYYY-MM.md`** | **僅限附加 (Append-Only)** | 唯讀參考（僅在除錯時按需讀取） |
