# ROLES, DIVISION OF LABOR & GM GATEKEEPING MATRIX
> **核心鐵律**：GM（人類）定方向並核准 `[WAIT-GM]`｜雲端 AI（PM）做拆解與驗收｜本地 AGY 終端機做執行、自檢與全自動回報。

| 協作角色 | 身份定位 | `STATE.md` (派工單) | `INBOX.md` (收件匣) | 檢驗與閘門責任 |
| :--- | :--- | :--- | :--- | :--- |
| **GM（人類指揮官）** | **最終決策者** | 執行 `python ground-control/gc_engine.py approve [TaskID]` 核准 `[WAIT-GM]` | 抽查關鍵成果與驗收報告 | **最高閘門**：確認重大變更或批量覆寫後才放行執行 |
| **雲端 AI (PM)** | **專案經理** | **專屬讀寫**：拆解任務、派工、標記 `[WAIT-GM]`、結案 `[x]` | **唯讀驗收**：讀取回報並清空已驗收項目 | **第二道把關**：核對回報是否符合規格與低規防崩潰底線 |
| **本地 AGY 終端機** | **現場工程師** | **唯讀 (Read-Only)**：遇 `[WAIT-GM]` 必須立即暫停 | **專屬附加**：完工後強制執行全自動一條龍投遞回報 | **第一道把關**：刷新面板並通過 `gc_engine.py audit` 才推送回報 |

## 雙軌隔離與防呆紅線
1. **寫入物理隔離**：雲端 PM 嚴禁附加寫入 `INBOX.md`；本地 AGY 終端機嚴禁直接改寫 `STATE.md`（除非執行 GM 明確下達之 `approve` 指令）。
2. **重大變更閘門**：涉及核心技能修改、批次覆寫或歸檔清理時，任務必須標記 `[WAIT-GM]`，待 GM 核准轉為 `[APPROVED]` 後方可動手。
3. **跨平台無 Termux 依賴**：所有控制與驗收命令一律透過純 Python `ground-control/gc_engine.py` 與 `ground-control/auto_patrol.py` 執行。

## 完工全自動一條龍流程（Zero-Touch Pipeline）
本地 AGY 終端機每次完成檔案新增或修改後，無需等待手動提示，須依序執行：
1. `python skill-dashboard/scripts/build_dashboard.py`（唯讀刷新 `skill-dashboard.html` 與 `ground-control/SKILL_INDEX.md`）
2. `python ground-control/gc_engine.py audit`（全面檢核與自動修復）
3. `python ground-control/gc_engine.py inbox "<Agent>" "<TaskID>" "<自檢通過摘要>"`（寫入 `INBOX.md`＋`logs/YYYY-MM.md` 並 `git pull --rebase && git push`）
