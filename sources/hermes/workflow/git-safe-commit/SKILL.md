---
name: git-safe-commit
description: 在執行 git add、commit 或 push 前，自動檢查是否誤在系統根目錄操作、是否包含敏感金鑰或龐大快取（如 .cargo、node_modules），生成繁體中文提交訊息並確認後才執行。
---

# Git 安全提交與備份技能 (Git Safe Commit)

在協助使用者進行版本控制、備份或上傳 GitHub 時，**嚴格禁止直接執行 `git add .` 或 `git push`**，必須先完成安全體檢與確認。

## 執行流程

1. **安全與垃圾檔案檢查（唯讀）**：
   * 確認目前不在 Termux 家目錄（`~`）直接建立儲存庫（避免把 `.cargo`、`.cache` 掃進去）。
   * 檢查 `.gitignore` 是否已排除 `.env`（API 金鑰）、`__pycache__`、`node_modules`、`.cargo` 與大型暫存檔。
   * 執行 `git status` 與 `git diff` 檢視實際變更內容。
2. **提出提交預覽清單**：向使用者報告：
   * **安全檢查結果**：是否發現敏感金鑰或大型快取風險（若有，主動建議加入 `.gitignore`）。
   * **預計提交的檔案清單**。
   * **建議的 Commit 訊息**：依照規範撰寫清晰的繁體中文摘要。
3. **確認後才執行**：詢問使用者「**確認以上檔案與提交訊息無誤嗎？回覆『確認提交』後我將執行 Git 操作。**」獲得同意後才執行 `git add`、`commit` 或 `push`。
