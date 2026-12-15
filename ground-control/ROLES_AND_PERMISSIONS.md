# ROLES & PERMISSIONS MATRIX
> **Principle**: 雲端 PM（AGY / Gemini / Claude）負責「派工與裁決（寫 STATE.md）」，本機工程師（Termux / CLI / Ollama）負責「執行與回報（寫 INBOX.md）」。

| 維度 | 本機執行層 (Termux / Claude Code / Codex / Ollama) | 雲端架構層 (AGY / Gemini / Apps Script / Claude) |
| :--- | :--- | :--- |
| **核心定位** | **工程師 (Executor)**：環境執行、測試、Git 推送 | **雲端 PM (Architect)**：任務拆解、規格設計、驗收裁決 |
| **`MISSION.md`** | 唯讀 | 可建議修訂，需人工確認 |
| **`STATE.md` (派工)** | **唯讀 (Read-Only)**：接取任務與查看規範 | **專屬讀寫**：發布新任務、更新狀態、清空已驗收回報 |
| **`INBOX.md` (回報)** | **專屬附加 (Append-Only)**：執行完畢後寫入回報 | **唯讀驗收**：讀取本機回報並整併至 `STATE.md` |
| **`logs/YYYY-MM.md`** | **自動附加**：由 `gc.sh` 自動記錄歷史軌跡 | 唯讀參考 |
