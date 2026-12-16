# DATA MAP: Ground Control 3.0 全生態唯一資料導航地圖
> **適用對象**：本地 AGY 終端機、Gemini CLI、網頁版 Gemini、Google Drive 隔離交接空間與全生態 AI 代理。

## 1. 核心倉庫位置與母資料夾隔離原則
- **唯一真相倉庫 (SSOT)**：`central-ai-skills`（GitHub 遠端：`origin/main`）。
- **母資料夾隔離紅線**：
  1. 本專案所有自動化讀寫、審查與交接動作**嚴格限制於 `central-ai-skills` 根目錄之內**，嚴禁讀取、修改或刪除外部非本專案目錄之個人檔案或敏感設定。
  2. 唯一允許的跨目錄讀取例外：執行 `skill-dashboard/scripts/build_dashboard.py` 時，僅針對本機技能資料夾（`~/.gemini/skills`、`~/.claude/skills`、`~/.codex/skills`、`~/.muse/skills`、`~/.agents/skills`、`~/.antigravity/skills`）執行**純唯讀掃描（Read-Only）**，且所有輸出路徑強制遮罩為 `~/...` 保護隱私。
  3. 與 Google Drive／網頁版 Gemini 進行跨雲端雙腦洞交接時，僅透過 `docs/handoffs/`（`01-inbox/` 與 `02-outbox/`）隔離信箱交換 Markdown 交接單。

## 2. 核心檔案與目錄功能對照表

| 路徑 | 類型 | 功能定位 | 風險等級／寫入權限 |
| :--- | :--- | :--- | :--- |
| `index.html` | GitHub Pages 首頁 | 一頁式視覺化 Skill 管理面板首頁（點擊技能名稱即可一鍵複製 GitHub Raw 雲端喚起指令，與 `skill-dashboard.html` 同步） | `[GREEN]` 自動同步生成 |
| `skill-dashboard.html` | 離線管理面板 | 與 `index.html` 內容一致之單檔零依賴面板（供 4GB RAM 筆電與平板離線開啟） | `[GREEN]` 自動同步生成 |
| `ground-control/SKILL_INDEX.md` | 低 Token 索引 | 供雲端與本地 AI 快速讀取的全生態唯讀技能總表（含雙狀態徽章、`archify`、`skill-dashboard`） | `[GREEN]` 自動生成 |
| `ground-control/data-map.md` | 導航地圖 | 全生態進場第一步讀取的唯一資料地圖與隔離邊界 | `[RED-WAIT-GM]` 核心規範 |
| `ground-control/MISSION.md` | 系統憲法 | 全域 SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線 | `[RED-WAIT-GM]` 核心規範 |
| `ground-control/LESSONS_LEARNED.md` | 經驗記憶庫 | Hindsight 分層記憶（Facts / Experiences / Guardrails）；先健檢、後確認、再更新 | `learn` 附加；淘汰須 `[RED-WAIT-GM]` |
| `ground-control/DUAL_BRAIN_WORKFLOW.md` | 雙腦洞規範 | 高消耗任務「AGY 發包 → 網頁版 Gemini 解題 → 回 AGY 施工」額度節流標準 | `[RED-WAIT-GM]` 核心規範 |
| `ground-control/ROLES_AND_PERMISSIONS.md` | 權責與三色閘門 | 雙軌隔離與 🟢`[GREEN]` / 🟡`[YELLOW]` / 🔴`[RED-WAIT-GM]` 分級矩陣 | `[RED-WAIT-GM]` 核心規範 |
| `ground-control/GATE_PROTOCOL.md` | 工程關卡 | Gate 00–07 關卡、Maker / Checker / Approver 權責分離與 `GXX-NNN` 追責 | `[RED-WAIT-GM]` 核心規範 |
| `ground-control/STATE.md` | 雲端派工單 | 雲端 PM 派工看板、`mem-audit` 紅燈審核單與 GM `approve` 放行狀態 | 雲端 PM / GM `approve` |
| `ground-control/INBOX.md` | 本地收件匣 | 本地 AGY 完工自檢後附加之回報收件匣 | 本地 AGY 專屬附加 |
| `archify/SKILL.md` | 架構視覺化技能 | MIT 免 Key 技能：產出單檔零依賴 HTML + 內嵌 SVG 架構圖 | `[YELLOW]` 技能維護 |
| `ground-control/gc_engine.py` | 控制與健檢引擎 | 跨平台純 Python：`check`、`mem-audit`、`audit`、`handoff`、`learn`、`inbox`、`approve` | Maker 維護 |
| `ground-control/auto_patrol.py` | 靜默巡檢腳本 | 背景定期執行 `pull --rebase`、`build_dashboard.py`、`check`、`mem-audit`、`audit` | `[GREEN]` 唯讀巡檢 |
| `docs/handoffs/01-inbox/` | 發包／派工信箱 | AGY 發包問題包或雲端 Gemini 派工定案單 | 雙腦洞交接區 |
| `docs/handoffs/02-outbox/` | 完工回件信箱 | 本地 AGY 產出、首行帶 `STATUS: DONE/STOP/WAIT-GM` 的完工回件 | 本地 AGY 專屬產出 |
| `_archive/` | 唯讀歸檔區 | 可還原備份區（含 `2026-12-16/index.html.bak` 舊預覽首頁備份） | 須 `[RED-WAIT-GM]` 核准 |

## 3. 標準進場讀取順序（強制）
1. `ground-control/data-map.md`
2. `ground-control/MISSION.md`
3. `ground-control/LESSONS_LEARNED.md`
4. `ground-control/DUAL_BRAIN_WORKFLOW.md`
5. `ground-control/ROLES_AND_PERMISSIONS.md` 與 `ground-control/GATE_PROTOCOL.md`
6. `ground-control/STATE.md` 與 `ground-control/INBOX.md`
7. `ground-control/SKILL_INDEX.md`（對應 GitHub Pages 首頁 `index.html`）
