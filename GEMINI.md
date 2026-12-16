# Ground Control & Gemini 全生態雙 AI 權責分離與隔離交接規範
每次啟動對話或執行任務時，請嚴格遵守 **母資料夾隔離原則**、**Maker / Checker / Approver 權責分離** 與 **Gate 00–07 關卡治理**：

## 1. 完整啟動讀取順序（強制）
1. `ground-control/data-map.md`（唯一資料地圖與母資料夾隔離邊界）
2. `ground-control/MISSION.md`（SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線）
3. `ground-control/GATE_PROTOCOL.md`（Gate 00–07 關卡、Maker / Checker / Approver 權責與 `GXX-NNN` 缺陷追責；同步參照 `ground-control/ROLES_AND_PERMISSIONS.md`）
4. `ground-control/STATE.md`（雲端派工看板）
5. `ground-control/INBOX.md`（本地回報收件匣）
6. `ground-control/SKILL_INDEX.md`（全生態唯讀技能總表）

## 2. 權責分離與跨代理非同步交接規範
- **Maker（本地 AGY）**：負責 Gate 01–05 規格確認、Gate 06 程式碼實作（單檔零依賴 HTML5、跨平台 Python）、Gate 07 實測證據蒐集。**嚴禁自行核發最終 `PASS` 裁決**，遇 `[WAIT-GM]` 必須立即暫停，嚴禁存取非本專案外部目錄。
- **Checker（唯讀監工／獨立審查行程／Gemini CLI 唯讀模式）**：僅以唯讀權限審查工作樹變更，針對違規項開立 `GXX-NNN` 缺陷並跨輪追蹤至 `RESOLVED` 才輸出 JSON `PASS` 裁決。
- **Approver（人類 GM）**：審閱已獲 `PASS` 之結果，透過 `python ground-control/gc_engine.py approve [TaskID]` 或 GitHub PR 簽核放行。
- **強制交接回件（Outbox）**：本地 AGY 每次完成任務後，必須依照 `docs/handoffs/HANDOFF_TEMPLATE.md` 於 `docs/handoffs/02-outbox/` 產出交接 `.md` 檔，且**第一行必須為 `STATUS: DONE`、`STATUS: STOP` 或 `STATUS: WAIT-GM`**。

## 3. 完工全自動一條龍（面板刷新 ＋ 唯讀審查 ＋ 交接掃描 ＋ 推送上雲）
每次完成檔案新增或修改後，依序執行（若 `check` 回報任何 `GXX-NNN` 缺陷須立即修復並重跑至 `verdict: "PASS"`；嚴禁 `git push --force`，推送前必須 `git pull --rebase`）：
1. `python skill-dashboard/scripts/build_dashboard.py`（唯讀刷新 `skill-dashboard.html` 與 `ground-control/SKILL_INDEX.md`）
2. `python ground-control/gc_engine.py check`（Checker 唯讀監工審查，確認零外連與 JSON `PASS`）
3. `python ground-control/gc_engine.py handoff`（掃描 `docs/handoffs/01-inbox` 與 `02-outbox` 首行狀態統計）
4. `python ground-control/gc_engine.py audit`（全面體檢與自動除錯）
5. `python ground-control/gc_engine.py inbox "AGY-Gemini-Eco" "<任務編號>" "<自檢與 Checker PASS 摘要>"`（寫入收件匣、歸檔月誌並推送 `origin main`）
