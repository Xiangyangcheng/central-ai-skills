---
name: cognitive-offload-studio
description: 執行「認知卸載四階段閉環（找得到→說得出→用得上→能檢查）」與「除錯、檢核、查驗、驗證」四重品質護欄的知識工程技能。適用於 Obsidian 1.14.5 知識庫結構治理、iPAS 中級與 IPMVP 雙軌題庫隔離查驗、環境/ESG 專案拆解與互動教材產出。
---

# 認知卸載與四重品質護欄工作流（Cognitive Offload Studio）

## 1. 核心硬體與架構鐵律（Zero-Crash & Isolation）
- **跨裝置輕量化鐵律**：所有產出必須確保在 4GB RAM Windows 筆電、小米平板 8 與紅米手機上秒開不閃退，嚴禁引入肥大第三方依賴。
- **最小破壞原則（Karpathy Principle）**：操作 `my-knowledge-base` 時，嚴格保留 `00_Meta`、`90_ExamBank`、`config`、`content`、`data`、`gas`、`tests`、`schema` 等系統路徑不動。
- **雙軌題庫物理隔離**：`iPAS 中級`（`ipas_*.csv`）與 `IPMVP`（`ipmvp_*.csv`）必須嚴格分流，禁止跨庫寫入。
- **資安遮罩紅線**：涉及 API Key、Token 或密碼強制以 `<private>...</private>` 遮罩，推送前通過紅線檢查。

## 2. 先問後做紀律（Grill-Me & Superpowers）
- 接收到模糊或跨檔案修改指令時，先連續追問補齊規格，列出計畫與驗收條件，確認後再執行。

## 3. 除錯、檢核、查驗、驗證（四重品質護欄）
1. **【檢核 Inspection】**：修改前檢查 Git 狀態與 YAML/CSV 欄位；修改後執行 `bash tests/run_linters.sh`。
2. **【除錯 Debugging】**：自動化修復循環強制設定 `--max-iterations 5` 上限，達標即熔斷並寫入 `00_Meta/error_log.md`。
3. **【查驗 Verification】**：執行 `python scripts/audit_exam_banks.py`，確保雙軌題庫 100% 隔離與欄位完整。
4. **【驗證 Validation】**：筆記需完成「費曼重述（說得出）」且題庫複測通過（用得上），方可將 `status` 晉升為 `verified`。
