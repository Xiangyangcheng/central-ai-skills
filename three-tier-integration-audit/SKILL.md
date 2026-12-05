---
name: three-tier-integration-audit
description: 執行三層系統（Obsidian 1.14.5 + 中央技能庫 + Google Sheets 雙軌題庫）安全整合與四重品質查驗
---

# 三層系統漸進式整合與全自動體檢工作流

## Step 0：基線快照與狀態檢核（Inspection）
1. 執行 `git status` 確認工作區無未保存衝突，建立還原標籤 `git tag -f pre-integration-baseline`。
2. 檢核 `.gitignore` 是否已包含 `.obsidian/workspace*.json`、`.obsidian-tablet/workspace*.json` 與 `*.conflicted copy*`，若無則補齊，防止 Dropbox 與 Git 雙向同步鎖死。

## Step 1：Obsidian 1.14.5 效能與模板部署（Validation 基礎）
1. 檢查 `00_Meta/Templates/` 是否存在以下 4 張標準閉環模板（若無則依據標準 Schema 建立）：
   - `TPL_Concept_原子概念卡.md`
   - `TPL_Project_專案與外勤看板.md`
   - `TPL_QA_錯題與檢核卡.md`
   - `TPL_Asset_教學與合規產出.md`
2. 確認 `.obsidian/app.json`（若受版控）的排除檔案清單已屏蔽 `90_ExamBank/` 與 `data/`，保護 4GB RAM 筆電記憶體水位。

## Step 2：雙軌題庫隔離與結構查驗（Verification）
1. 檢查 `90_ExamBank/` 下是否嚴格分離 `ipas/` 與 `ipmvp/` 兩個子目錄。
2. 比對題庫 JSON/CSV 欄位完整性（題號、題幹、選項 A-D、正解、解析、單元代碼），確認無空值或亂碼。

## Step 3：受控除錯與自動化管線測試（Debugging with Circuit Breaker）
1. 執行端到端驗證腳本（測試上限嚴格鎖定 `--max-iterations 5`）。
2. 若連續 5 次未通過，立即中止後續目錄遷移，輸出錯誤報告至 `00_Meta/error_log.md`。

## Step 4：漸進式目錄收斂（Karpathy 最小改動原則）
1. 列出重複編號目錄（如雙 `01_`、雙 `03_`）與散落專題目錄的 `git mv` 對應清單（併入 `10_iPAS_NetZero` 與 `20_IPMVP_Energy`）。
2. **暫停並請求人類確認**：輸出完整對應表，獲得明確許可後才執行 `git mv`。
