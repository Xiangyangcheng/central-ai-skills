# Ground Control 3.0 全生態治理、雙腦洞分工與 GitHub Pages 面板規範
每次啟動對話或執行任務時，請嚴格遵守 **母資料夾隔離原則**、**雙腦洞額度分工**、**Hindsight 避坑記憶層**、**紅黃綠三色風險閘門** 與 **Maker / Checker Gate 00–07**：

## 1. 完整啟動讀取順序（強制）
1. `ground-control/data-map.md`（唯一資料地圖與母資料夾隔離邊界）
2. `ground-control/MISSION.md`（SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線）
3. `ground-control/LESSONS_LEARNED.md`（長期避坑與反思記憶庫：環境事實、歷史教訓與強制護欄）
4. `ground-control/DUAL_BRAIN_WORKFLOW.md`（雙腦洞額度節流：AGY 發包 → 網頁版 Gemini 解題 → 回 AGY 精準施工）
5. `ground-control/ROLES_AND_PERMISSIONS.md` 與 `ground-control/GATE_PROTOCOL.md`（三色風險閘門、雙軌隔離與 Gate 00–07）
6. `ground-control/STATE.md`（雲端派工看板）與 `ground-control/INBOX.md`（本地回報收件匣）
7. `ground-control/SKILL_INDEX.md`（全生態唯讀技能總表；對應 GitHub Pages 首頁 `index.html` 與離線面板 `skill-dashboard.html`，點擊技能名稱即可一鍵複製雲端 AI 喚起指令）

## 2. 紅・黃・綠三色風險分級閘門與記憶維護鐵律
- **🟢 綠燈 (`[GREEN]`)**：例行盤點、查詢、只讀健檢（`check` / `mem-audit` / `handoff`）→ AGY 直接自主處理。
- **🟡 黃燈 (`[YELLOW]`)**：新增技能、調整分類、合併重複記憶提案 → AGY 產出整理清單並提醒 GM 判斷。
- **🔴 紅燈 (`[RED-WAIT-GM]` / `[WAIT-GM]`)**：覆寫核心規範、淘汰／歸檔舊記憶、對外發送通知 → **強制暫停**，等 GM 執行 `python ground-control/gc_engine.py approve [TaskID]` 點頭核准後才可執行。
- **記憶維護「先健檢、後確認、再更新」**：嚴禁自動刪除或覆寫記憶檔；定期透過 `mem-audit` 唯讀盤點，發現過期或重複項時掛上 `[RED-WAIT-GM]` 等待 GM 點頭。
- **權責分離、隱私保護與強制交接**：Maker（本地 AGY）嚴禁自簽 `PASS`；公開頁面 `index.html` 與 `skill-dashboard.html` 必須遮罩本機帳號路徑（顯示為 `~/...`）且禁載外部 CDN；每次完工須於 `docs/handoffs/02-outbox/` 產出首行帶 `STATUS: DONE` / `STATUS: STOP` / `STATUS: WAIT-GM` 之交接單。

## 3. 完工全自動一條龍（雙頁面板刷新 ＋ 唯讀審查 ＋ 記憶健檢 ＋ 推送上雲）
1. `python skill-dashboard/scripts/build_dashboard.py`（唯讀同步產出 `index.html`、`skill-dashboard.html` 與 `ground-control/SKILL_INDEX.md`）
2. `python ground-control/gc_engine.py check`（Checker 唯讀監工審查，確認無外載資源、無帳號路徑外洩且 JSON `PASS`）
3. `python ground-control/gc_engine.py mem-audit`（每週記憶健檢，嚴守只檢查不自動刪除）
4. `python ground-control/gc_engine.py audit`（全面體檢與自動除錯）
5. `python ground-control/gc_engine.py handoff`（掃描 `docs/handoffs/01-inbox` 與 `02-outbox` 首行狀態）
6. `python ground-control/gc_engine.py inbox "AGY-Maker" "<任務編號>" "<自檢與 Checker PASS 摘要>"`（寫入收件匣、歸檔月誌並推送 `origin main`，嚴禁 `git push --force`）
