---
name: agy-fast
description: Google Antigravity 原生零依賴本機 MCP 批量加速插件（INK-Q/agy-fast）安全安裝與工具路由指南：單次合併搜尋、符號大綱、原子跨檔編輯與並發檢查，需 Node.js >= 20，並規範與 Tokless 的互補分工。
---

# agy-fast — Antigravity 本地批量打包提速插件指南

上游專案：[`INK-Q/agy-fast`](https://github.com/INK-Q/agy-fast)（MIT，零運行期依賴，不修改用戶端 `app.asar`）。

## 環境需求與安全安裝（本機 Antigravity CLI / Desktop / IDE）

- **硬性門檻**：本機必須安裝 **Node.js >= 20**（建議另裝 `ripgrep (rg)` 進一步加速搜尋）。
- **推薦安全安裝方式**（不透過遠端腳本管線直跑，確保可審計）：

```bash
# 方式一：透過 npm / npx 安裝至 ~/.gemini/config/plugins/agy-fast
npx -y agy-fast install

# 方式二：手動克隆後檢視並安裝
git clone --depth 1 https://github.com/INK-Q/agy-fast.git ~/.gemini/config/plugins/agy-fast
node ~/.gemini/config/plugins/agy-fast/scripts/install.mjs doctor
```

## 核心 MCP 工具路由速查

| 任務類型 | 建議工具 | 優勢說明 |
| :--- | :--- | :--- |
| 2 條以上文字／正則／Glob／唯讀 Git 查詢 | `batch_search` | 單次併發最多 20 條查詢，硬控 `<= 8.8 KB` 防溢盤 |
| 探索未知大檔結構（`>800` 行或多檔 `>300` 行） | `quick_outline` / `read_slices` | 一次提取多檔符號大綱，避免盲讀整份檔案 |
| 讀取 1–2 個小檔（`<=800` 行）或已知行段 | 內建 `read_file` | 本地直放，不佔額外 MCP 往返 |
| 同輪多處／跨檔編輯或「編輯＋驗證」 | `apply_edits` | 支援原子寫入、工作區邊界防護與內聯 `verify` |
| 2 條以上獨立建置／Lint／測試命令 | `run_checks` | 受控併發執行並折疊雜訊，只保留關鍵報錯 |

## 安全與共存守則（對齊 `GUARDRAILS.md`）

1. **與 `tokless` 共存分工**：在 Antigravity 內以 `agy-fast` 負責日常搜尋、大綱與批處理；`tokless` 僅作離線 `audit` 帳單與 MCP 審計工具，避免兩套讀檔規則重複注入。
2. **維持手動確認更新**：保留預設 `--auto-update notify`（僅提醒不靜默覆寫本機檔案），需要時手動執行 `npx -y agy-fast update`。
3. **嚴守寫入與權限邊界**：保持預設工作區寫入鎖定（不設定跨目錄覆寫環境變數），並**嚴禁**在日常工作區使用跳過審批參數啟動 CLI（遵守 `GUARDRAILS.md` 手動確認鐵律）。
