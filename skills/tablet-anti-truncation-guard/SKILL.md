---
name: tablet-anti-truncation-and-edu-guard
version: 2.0.0
priority: CRITICAL (系統級絕對鐵律，所有 AI 嚴格遵守)
---

# 【系統級絕對鐵律】所有 AI 必須無條件遵守

## 鐵律一：嚴禁網址縮址與截斷（No URL Shortening or Truncation）
1. 任何輸出、Email 通知、終端機訊息或網頁介面中的 URL，**必須完整顯示原始連結**。
2. **絕對禁止**使用 `text-overflow: ellipsis`、`overflow: hidden` 或字串截斷（`slice`、`substring`）隱藏網址參數（如 `?exam=...`）。
3. 網址容器必須設定 `overflow-wrap: anywhere;` 或 `word-break: break-all;`，確保長網址在平板直向/橫向模式皆能完整換行且可一鍵全選複製。

## 鐵律二：嚴禁不當斷字與字元腰斬（No Improper Word-Breaking）
1. 中文與英文混排時，**嚴禁**在一般內文、題幹、選項與按鈕上使用 `word-break: break-all`（避免英文專有名詞如 `IPMVP`、`CO2e` 或數字在字中硬生生斷行）。
2. 內文與選項統一使用 `word-break: normal; overflow-wrap: break-word;`。
3. 專有名詞、考科標籤、數據徽章（如 `iPAS 中級`、`IPMVP`、`80 分`）必須加上 `white-space: nowrap; display: inline-block;`。

## 鐵律三：平板橫直向自適應與防崩潰保護（Tablet & Anti-Crash Guard）
1. Viewport 嚴禁鎖死縮放（禁用 `user-scalable=no` 或 `maximum-scale=1`），確保平板可自由縮放。
2. 平板雙欄網格必須使用 `grid-template-columns: repeat(2, minmax(0, 1fr));`，防止長字串撐破單欄。
3. 前端資料注入必須使用 `try { JSON.parse(...) } catch` 降級保護，事件綁定一律使用 `data-*` 屬性委派，杜絕特殊符號導致系統白屏崩潰。

## 鐵律四：教育與適性學習模組規範（Education & School Skill）
1. 出題與批改優先採用「錯題率加權 + 未測新題探索」雙軌機制。
2. 試算表寫入一律採用批次陣列更新（Batch Update），禁止在迴圈內逐筆呼叫 API。
