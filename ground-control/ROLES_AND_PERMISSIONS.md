# ROLES, DIVISION OF LABOR & THREE-COLOR RISK GATE MATRIX
> **核心鐵律**：GM（人類）定方向並核准紅燈 `[RED-WAIT-GM]` / `[WAIT-GM]`｜雲端 AI（PM）做深度規劃與驗收｜本地 AGY 終端機做精準施工、自檢與全自動回報。

## 1. 協作角色權責矩陣

| 協作角色 | 身份定位 | `STATE.md` (派工單) | `INBOX.md` (收件匣) | 檢驗與閘門責任 |
| :--- | :--- | :--- | :--- | :--- |
| **GM（人類指揮官 / Approver）** | **最終決策者** | 執行 `python ground-control/gc_engine.py approve [TaskID]` 解除 `[WAIT-GM]` / `[RED-WAIT-GM]` | 抽查關鍵成果與記憶健檢報告 | **最高閘門**：確認紅燈高風險變更與記憶淘汰後才放行 |
| **雲端 AI (PM / 網頁版 Gemini)** | **策略大腦 & 專案經理** | **專屬讀寫**：拆解任務、輸出定案施工清單、標記風險燈號、結案 `[x]` | **唯讀驗收**：讀取回報與 `02-outbox/` 並清空已驗收項 | **第二道把關**：核對回報是否符合規格、零幻覺與低規防崩潰底線 |
| **本地 AGY 終端機 (Maker)** | **精準施工工程師** | **唯讀（僅 `mem-audit` 掛審核單例外）**：遇紅燈鎖定必須立即暫停 | **專屬附加**：自檢通過後以 `gc_engine.py inbox` 投遞回報並產出 `02-outbox/` | **第一道把關**：先刷新面板並交由 Checker 唯讀審查，不自簽 `PASS` |
| **獨立 Checker（唯讀監工）** | **唯讀審計官** | **嚴格唯讀** | **嚴格唯讀** | 執行 `gc_engine.py check` 開立 `GXX-NNN` 或核發 JSON `PASS` |

## 2. 紅・黃・綠三色風險分級閘門（任務與記憶操作通用）

| 風險燈號 | 標記代碼 | 適用操作範圍 | AGY 授權行為與放行規則 |
| :--- | :--- | :--- | :--- |
| **🟢 綠燈** | `[GREEN]` | 例行盤點、唯讀查詢、只讀健檢（`check`、`mem-audit`、`handoff`、`build_dashboard.py`）、狀態查閱 | **自主執行**：AGY 可直接自主處理，無需打斷 GM |
| **🟡 黃燈** | `[YELLOW]` | 新增技能、調整技能分類、整理或建議合併重複記憶、一般功能開發 | **整理提醒**：AGY 完成整理／提案清單並明確提醒 GM 判斷 |
| **🔴 紅燈** | `[RED-WAIT-GM]`（相容 `[WAIT-GM]`） | 覆寫核心治理規範、淘汰／歸檔舊記憶（`LESSONS_LEARNED.md` / `logs/` 清理）、刪除重複檔、對外發送通知 | **強制暫停**：嚴禁自動修改或刪除，必須等 GM 執行 `python ground-control/gc_engine.py approve [TaskID]` 點頭核准轉為 `[APPROVED]` 才可執行 |

## 3. 記憶維護鐵律（先健檢、後確認、再更新）
1. 定期透過 `python ground-control/gc_engine.py mem-audit` 執行**純唯讀記憶健檢**，產出《每週記憶健檢與審核待確認清單》（保留／建議合併／建議歸檔淘汰）。
2. 嚴禁 AI 自動刪除或覆寫記憶檔；若偵測到過期 `[x]` 任務、重複避坑條目或超過 30 天歷史紀錄，自動在 `STATE.md` 掛上 `[RED-WAIT-GM]` 審核任務，待 GM 點頭核准後才進行歸檔更新。
3. 所有 Git 推送前必須先 `git pull --rebase origin main`，嚴禁 `git push --force`。
