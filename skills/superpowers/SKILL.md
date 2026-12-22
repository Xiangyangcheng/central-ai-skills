---
name: superpowers
description: 複雜多檔工程與重構專用之結構化研發流水線（obra/superpowers 精選安全無 Hook 版）：涵蓋頭腦風暴、計畫拆解、TDD、系統化除錯、交付前實證與雙向 Code Review，按需啟用避免小任務耗盡額度。
---

# Superpowers — 複雜大工程研發流水線（精選按需版）

上游專案：[`obra/superpowers`](https://github.com/obra/superpowers)（MIT，零 npm 依賴）。  
本中央技能庫版本**刻意移除原版全域強制觸發的 `SessionStart` Hook 與本機 WebSocket 伺服器腳本**，改採按需載入，嚴格對齊 `GUARDRAILS.md` 低規裝置與額度防護規範。

## 何時啟用（與何時跳過）

- **✅ 啟用情境**：跨多檔案新功能開發、架構重構、高風險修復、需要嚴格 TDD 與驗收閘門的正式工程。
- **⏭️ 跳過情境**：單檔小修、改文案／配色、快速探索性驗證（避免小改動消耗 1.3x–3x 額度）。
- **💻 低規裝置守則**：4 GB RAM 筆電維持單一 worktree，不併發多組重型子代理；所有破壞性指令維持手動確認（禁 YOLO）。

## 核心階段參考索引（按需讀取 `references/`）

| 階段 | 參考手冊 | 核心紀律 |
| :--- | :--- | :--- |
| 1. 釐清需求 | [`references/brainstorming.md`](references/brainstorming.md) | 寫碼前先釐清目標、邊界條件與設計規格 |
| 2. 拆解計畫 | [`references/writing-plans.md`](references/writing-plans.md) | 產出明確檔名、介面與驗證步驟的小步計畫 |
| 3. 隔離分支 | [`references/using-git-worktrees.md`](references/using-git-worktrees.md) | 大改動於獨立分支或單一 worktree 進行 |
| 4. 循序實作 | [`references/executing-plans.md`](references/executing-plans.md) | 逐項執行計畫，避免跨任務發散 |
| 5. 測試驅動 | [`references/test-driven-development.md`](references/test-driven-development.md) | Red → Green → Refactor，先看測試失敗再實作 |
| 6. 根因除錯 | [`references/systematic-debugging.md`](references/systematic-debugging.md) | 先收證據找根因，禁止猜測式補丁 |
| 7. 交付驗證 | [`references/verification-before-completion.md`](references/verification-before-completion.md) | 實跑驗證命令取得實證輸出後才宣稱完成 |
| 8. 雙向審查 | [`references/requesting-code-review.md`](references/requesting-code-review.md) / [`references/receiving-code-review.md`](references/receiving-code-review.md) | 嚴謹技術審查與客觀查核建議 |
| 9. 分支收尾 | [`references/finishing-a-development-branch.md`](references/finishing-a-development-branch.md) | 全部測試通過後決策合併、開 PR 或清理 |
