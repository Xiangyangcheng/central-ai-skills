---
name: wiki-lint-readonly
description: 當使用者要求檢查 my-knowledge-base 的孤兒頁、失效 wikilink、重複概念卡、過期 needs_verification 項目或 index.md 遺漏時使用。全程唯讀，不修改任何檔案。
---

# Wiki 唯讀健檢（wiki-lint-readonly）

## 安全限制
- 全程唯讀：禁止建立、修改、更名或刪除任何檔案。

## 檢查項目
1. **連結完整性**：掃描 `wiki/` 內所有 `[[wikilink]]`，列出失效連結與完全沒有入鏈／出鏈的孤兒頁面。
2. **索引覆蓋率**：比對 `wiki/index.md` 與 `wiki/` 實際 `.md` 檔案清單（排除 `index.md`、`log.md`、`overview.md`），列出遺漏未收錄的頁面。
3. **待核逾期追蹤**：列出 `status: needs_verification` 且 `updated` 距離今日超過 90 天（或缺少 `updated` 欄位）的卡片。
4. **疑似重複卡與衝突**：列出標題不同但主題高度重疊的候選卡片，以及尚未結案的 `衝突待核` 區塊。
5. **格式稽核**：檢查 `02_Facts/弱點清單.md` 是否維持固定六欄表頭，且未誤植空字串以外的假內容。

## 輸出格式
以精簡 Markdown 表格依「問題類型｜檔案路徑｜具體現象｜建議處置（由使用者決定）」輸出報告，最後附上總計頁數與待處理筆數。
