# DATA MAP: Gemini 全生態唯一資料導航地圖
> **適用對象**：本地 AGY 終端機、Gemini CLI、網頁版 Gemini、Google Drive 隔離交接空間與全生態 AI 代理。

## 1. 核心倉庫位置與母資料夾隔離原則
- **唯一真相倉庫 (SSOT)**：`central-ai-skills`（GitHub 遠端：`origin/main`）。
- **母資料夾隔離紅線**：
  1. 本專案所有自動化讀寫、審查與交接動作**嚴格限制於 `central-ai-skills` 根目錄之內**，嚴禁讀取、修改或刪除外部非本專案目錄之個人檔案或敏感設定。
  2. 唯一允許的跨目錄讀取例外：執行 `skill-dashboard/scripts/build_dashboard.py` 時，僅針對本機技能資料夾（`~/.claude/skills`、`~/.gemini/skills`、`~/.codex/skills`、`~/.muse/skills`、`~/.agents/skills`、`~/.antigravity/skills`）執行**純唯讀掃描（Read-Only）**，絕不寫入或刪除。
  3. 與 Google Drive／網頁版 Gemini 進行跨雲端交接時，僅透過 `docs/handoffs/`（`01-inbox/` 與 `02-outbox/`）隔離信箱交換 Markdown 交接單，不直接掛載或曝露整顆硬碟。

## 2. 核心檔案與目錄功能對照表

| 路徑 | 類型 | 功能定位 | 寫入權限 |
| :--- | :--- | :--- | :--- |
| `ground-control/data-map.md` | 導航地圖 | 本檔案；全生態進場第一步讀取的唯一資料地圖與隔離邊界 | GM / 雲端 PM |
| `ground-control/MISSION.md` | 系統憲法 | 全域 SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線 | GM / 雲端 PM |
| `ground-control/LESSONS_LEARNED.md` | 經驗記憶庫 | Hindsight 分層記憶（Facts / Experiences / Guardrails），開工必讀避坑 | `gc_engine.py learn` 附加 |
| `ground-control/ROLES_AND_PERMISSIONS.md` | 權責矩陣 | 雙軌寫入隔離（`STATE.md` / `INBOX.md`）與 `[WAIT-GM]` 防呆閘門 | GM / 雲端 PM |
| `ground-control/GATE_PROTOCOL.md` | 工程關卡 | Gate 00–07 關卡、Maker / Checker / Approver 權責分離與 `GXX-NNN` 追責 | GM / 雲端 PM |
| `ground-control/STATE.md` | 雲端派工單 | 雲端 PM 專屬派工看板與 `[WAIT-GM]` / `[APPROVED]` 狀態 | 雲端 PM（GM `approve`） |
| `ground-control/INBOX.md` | 本地收件匣 | 本地 AGY 完工自檢後附加之回報收件匣 | 本地 AGY 專屬附加 |
| `ground-control/SKILL_INDEX.md` | 低 Token 索引 | 供雲端與本地 AI 快速讀取的全生態唯讀技能總表（含 `archify` 與 `skill-dashboard`） | `build_dashboard.py` 自動生成 |
| `skill-dashboard.html` | 離線面板 | 單檔零依賴（零外部 `http/https`）HTML5 全生態技能管理面板 | `build_dashboard.py` 自動生成 |
| `archify/SKILL.md` | 架構視覺化技能 | MIT 免 Key 技能：將架構與 PR 診斷轉為單檔零依賴 HTML + 內嵌 SVG（如 `docs/architecture-diagram.html`） | Maker 維護 |
| `ground-control/gc_engine.py` | 控制引擎 | 跨平台純 Python 引擎：`check`、`audit`、`handoff`、`learn`、`inbox`、`approve`、`sync` | Maker 維護 |
| `docs/handoffs/01-inbox/` | 跨代理收件區 | 雲端 Gemini／Google Drive 投遞給本地 AGY 的派工交接單 | 雲端 Gemini / GM |
| `docs/handoffs/02-outbox/` | 跨代理回件區 | 本地 AGY 完工後產出、首行帶 `STATUS: DONE/STOP/WAIT-GM` 的交接回件 | 本地 AGY 專屬產出 |
| `docs/handoffs/HANDOFF_TEMPLATE.md` | 交接範本 | 強制規範首行狀態碼與標準四段式交接格式 | GM / 雲端 PM |
| `_archive/` | 唯讀歸檔區 | 經人工確認後才移入的舊／重複技能可還原備份區 | 需 GM 核准 |

## 3. 標準進場讀取順序（強制）
1. `ground-control/data-map.md`
2. `ground-control/MISSION.md`
3. `ground-control/LESSONS_LEARNED.md`
4. `ground-control/GATE_PROTOCOL.md`（同步參照 `ground-control/ROLES_AND_PERMISSIONS.md`）
5. `ground-control/STATE.md`
6. `ground-control/INBOX.md`
7. `ground-control/SKILL_INDEX.md`
