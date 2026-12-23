# Ground Control 3.0 全生態治理、強制 Swarm 蜂群並行協議、雙 Key 熔斷與 GitHub Pages 面板規範
> **EXECUTION_MODE**: `SWARM_MANDATORY (CLOUD + LOCAL_ALL_GEMINI_ECOSYSTEM)`

每次啟動對話或執行任務時，請嚴格遵守 **強制 Swarm 蜂群並行協作 (`ground-control/SWARM_PROTOCOL.md`)**、**母資料夾隔離原則**、**雙腦洞額度分工**、**90% 預警 / 95% 切換 `switch-key free`**、**Hindsight 避坑記憶層**、**紅黃綠三色風險閘門**、**兩階段技能清查 (`skill-sanitize`)** 與 **Maker / Checker Gate 00–07**：

## 1. 完整啟動讀取順序（強制）
0. `ground-control/SWARM_PROTOCOL.md`（強制 Swarm 蜂群並行節點分工：`Swarm-Alpha/Beta/Gamma/Delta/Core`、檔案邊界隔離與 360×800 / 768×1024 完工檢核）
1. `ground-control/data-map.md`（唯一資料地圖與母資料夾隔離邊界）
2. `ground-control/MISSION.md`（SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線）
3. `ground-control/LESSONS_LEARNED.md`（長期避坑與反思記憶庫：環境事實、歷史教訓與強制護欄）
4. `ground-control/DUAL_BRAIN_WORKFLOW.md`（雙腦洞額度節流與 90% 預警 / 95% `switch-key free` 零延遲切換）
5. `ground-control/ROLES_AND_PERMISSIONS.md` 與 `ground-control/GATE_PROTOCOL.md`（三色風險閘門、雙軌隔離與 Gate 00–07）
6. `ground-control/STATE.md`（雲端派工看板）與 `ground-control/INBOX.md`（本地回報收件匣）
7. `ground-control/SKILL_INDEX.md`（全生態唯讀技能總表；對應 GitHub Pages 首頁 `index.html` 與離線面板 `skill-dashboard.html`，點擊技能名稱即可一鍵複製雲端 AI 喚起指令）

## 2. 額度守衛、三色閘門與兩階段技能清查鐵律
- **90% 預警 / 95% 強制切換免費 Key**：額度達 90% 告警；達 95% 立即執行 `python ground-control/gc_engine.py switch-key free`（查狀態用 `switch-key status`，全程遮罩不印明文）。
- **金鑰防外洩紅線 (`G00-SEC-001`)**：`.gitignore` 必須排除 `.env`、`.env.local`、`*.key`，嚴禁於工作樹寫入明文 `AIza` 金鑰；違規即由 Checker 裁決 `BLOCKED`。
- **技能安裝前審查硬規則 (`G00-SEC-002`)**：導入任何外部技能（`skills.sh` / `npx` / GitHub / ZIP / 貼上 `SKILL.md`）前必依 `rules/skill-preinstall-audit.md` 執行三關審查（查來源 → 逐檔審內容、禁跑檔內指令 → 隔離跑 `python3 skill-dashboard/scripts/audit_skills_security.py --target <暫存路徑> --strict` 產出審查單），命中 `.exe`/`.ps1` 載荷、`irm|iex`/`curl|sh`、憑證竊取或隱蔽混淆一律 `BLOCKED` 拒裝，未經 `[RED-WAIT-GM]` 核准嚴禁落盤或 `save_skill`。
- **兩階段技能清查 (`skill-sanitize`)**：
  1. 先執行 `python ground-control/gc_engine.py skill-sanitize --scan`（唯讀盤點資安／重複／付費／無說明檔，產出 `docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md` 並於 `STATE.md` 掛 `[RED-WAIT-GM] [SANITIZE-CLEANUP]`）。
  2. 嚴禁未核准刪除！待 GM 審閱並執行 `python ground-control/gc_engine.py approve SANITIZE-CLEANUP` 轉為 `[APPROVED]` 後，方可執行 `python ground-control/gc_engine.py skill-sanitize --execute`（一律先完整移至 `_archive/YYYY-MM-DD_sanitize/` 確保可還原，並自動更新白名單與雙頁面板）。
- **🟢 `[GREEN]`** 自主處理 ｜ **🟡 `[YELLOW]`** 整理提醒 GM ｜ **🔴 `[RED-WAIT-GM]` / `[WAIT-GM]`** 強制暫停待 `approve`。
- **權責分離、隱私保護與強制交接**：Maker 嚴禁自簽 `PASS`；公開頁面 `index.html` 與 `skill-dashboard.html` 必須遮罩本機帳號路徑（`~/...`）且禁載外部 CDN；每次完工須於 `docs/handoffs/02-outbox/` 產出首行帶 `STATUS: DONE` / `STATUS: STOP` / `STATUS: WAIT-GM` 之交接單。

## 3. 完工全自動一條龍（雙頁面板刷新 ＋ 唯讀審查 ＋ 記憶健檢 ＋ 推送上雲）
1. `python skill-dashboard/scripts/build_dashboard.py`
2. `python ground-control/gc_engine.py switch-key status`
3. `python ground-control/gc_engine.py check`
4. `python ground-control/gc_engine.py mem-audit`
5. `python ground-control/gc_engine.py audit`
6. `python ground-control/gc_engine.py handoff`
7. `python ground-control/gc_engine.py inbox "AGY-Maker" "<任務編號>" "<自檢與 Checker PASS 摘要>"`
