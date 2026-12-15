# ROLES & PERMISSIONS MATRIX
> **Principle**: 雲端架構層（AGY / Gemini / Claude）負責「設計與推演」，本機執行層（Termux / CLI / Ollama）負責「執行與 Git 落盤」。

| 維度 | 本機執行層 (Termux / Claude Code / Codex / Ollama) | 雲端架構層 (AGY / Gemini / Apps Script / Claude) |
| :--- | :--- | :--- |
| **核心定位** | **執行官**：檔案讀寫、Git 推送、本地腳本測試 | **架構師與自動化中樞**：複雜邏輯、長文解析、定時巡檢 |
| **`MISSION.md`** | 唯讀 | 可建議修訂，需人工確認 |
| **`STATE.md`** | **直接讀寫**：任務完成後即時更新狀態 | **AGY/CLI 直接讀寫**；網頁版輸出標準更新區塊供本機寫入 |
| **`logs/YYYY-MM.md`** | **僅限附加 (Append-Only)** | 唯讀參考（僅在除錯或 Apps Script 查房時讀取） |
