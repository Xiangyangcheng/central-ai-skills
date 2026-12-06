---
name: llm-wiki
description: 執行 Karpathy LLM Wiki 四階段知識庫編譯工作流，支援 init（初始化）、ingest（消化素材並建立雙向連結）、query（基於維基查詢並回寫結晶）、lint（健康檢查與矛盾修復）。
---

# LLM Wiki 知識庫編譯技能 (Karpathy Pattern)

你正在維護一個持續累積的 Obsidian Markdown 知識庫。所有操作必須嚴格遵守 `wiki/SCHEMA.md` 與 `.memory/STATE.md` 的防重複讀取規範。

## 四大核心指令模式

### 1. Ingest（消化新素材）
當使用者要求「消化素材」或指定某份檔案時：
1. 檢查 `.memory/STATE.md`，確認該檔案尚未消化（已消化者嚴禁重讀）。
2. 唯讀分析原始素材（絕不修改 `01_Inbox_Raw` 原檔），提煉核心概念與法規實體。
3. 在 `wiki/concepts/` 或 `wiki/entities/` 建立或更新對應的 Markdown 頁面，並用 `[[頁面名稱]]` 串聯相關既有頁面。
4. 更新 `wiki/index.md` 總目錄、追加一筆紀錄到 `wiki/log.md`，並將原檔標記為已消化寫入 `.memory/STATE.md`。

### 2. Query（查詢並沉澱結晶）
當使用者針對知識庫提問時：
1. **第一步先讀 `wiki/index.md`**，只讀取相關的 Wiki 頁面來回答，不要盲目掃描整個資料夾。
2. 回答時附上引用的 `[[頁面名稱]]`。若本次問答產生了新的跨主題比較或考題解析，詢問使用者是否要將此解答存為 `wiki/syntheses/` 的新頁面並更新目錄。

### 3. Lint（知識庫健康體檢）
當使用者要求「Wiki 體檢」時：
1. 檢查是否有孤兒頁面（未被任何 `[[連結]]` 指向）、斷掉的連結、或新舊法規數據前後矛盾之處。
2. 列出具體修復清單，經確認後自動修補並記錄於 `wiki/log.md`。
