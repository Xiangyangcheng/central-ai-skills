# Antigravity (agy) 系統整合與四重品質護欄規則

## 1. 核心架構與硬體紅線（Zero-Crash 鐵律）
- **跨裝置相容性**：所有產出的 Markdown 筆記、HTML 工具與自動化腳本，必須確保在 **4GB RAM Windows 筆電、小米平板 8 與紅米手機** 上穩定運行，禁止引入肥大第三方依賴或無限制記憶體佔用的迴圈。
- **最小破壞原則（Karpathy Principle）**：修改現有倉庫（`my-knowledge-base`）時，嚴格保留 `00_Meta`、`90_ExamBank`、`config`、`content`、`data` 等系統路徑不動，僅針對直接相關程序與上層筆記結構進行最小必要調整，禁止未經確認的大規模重構。
- **雙軌題庫物理隔離**：`iPAS 淨零碳規劃管理師中級`（`domain: ipas`）與 `IPMVP`（`domain: ipmvp`）為完全獨立的考科與題庫，同步與出題腳本必須嚴格分流至 `90_ExamBank/ipas/` 與 `90_ExamBank/ipmvp/`，嚴禁交叉寫入。
- **資安遮罩紅線**：任何日誌、記憶檔或 Git 提交內容，若涉及 API Key、Token 或密碼，必須以 `<private>...</private>` 遮罩，並於推送前通過紅線檢查。
- **技能安裝前審查紅線（`G00-SEC-002`）**：安裝或匯入任何外部技能／外掛／MCP 前，一律強制執行 `rules/skill-preinstall-audit.md`（查來源、逐檔審 `SKILL.md` 與腳本、隔離執行 `audit_skills_security.py --target <路徑> --strict` 並產出審查單待人類核准），禁止盲裝熱門榜技能或直跑遠端下載管線。

## 2. 先問後做紀律（Grill-Me & Superpowers）
- 接收到模糊或跨檔案修改指令時，**禁止直接動手改碼**。必須先透過結構化追問補齊規格，列出分階段計畫與可量化驗收條件（Acceptance Criteria），獲得人類明確確認後才執行寫入。

## 3. 除錯、檢核、查驗、驗證（四重品質護欄）
每次執行整合、同步或程式修改任務，必須依序通過以下四道關卡：
1. **【檢核 Inspection】**：修改前檢查 Git 狀態與目標檔案 Schema（YAML 屬性、CSV 欄位）；修改後執行靜態語法與敏感詞掃描。
2. **【除錯 Debugging】**：自動化測試或修復循環（如 `ralph-loop`）強制設定 `--max-iterations 5` 上限。達第 5 次仍未通過即觸發熔斷，停止執行並將根因診斷寫入 `00_Meta/error_log.md` 交由人類接手。
3. **【查驗 Verification】**：確認「把系統做對」——題庫同步後必須比對 Google Sheets 與 `90_ExamBank` 的有效題數 100% 一致；前端頁面必須透過無頭瀏覽器（Chrome DevTools MCP）查驗 Console 零報錯且手機視口無破版。
4. **【驗證 Validation】**：確認「做對的系統」——新生成的知識筆記必須包含「費曼重述（說得出）」與「實戰檢核（用得上）」區塊，確保完成認知卸載閉環，杜絕「只存不取」。
