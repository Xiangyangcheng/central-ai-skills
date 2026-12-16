# Ground Control & Skill Dashboard 全自動化執行規範
每次啟動對話或執行任務時，請嚴格遵守以下全自動化閉環（無需詢問使用者是否執行終端機指令，直接主動呼叫終端機完成）：

1. **啟動讀取**：依序讀取 `ground-control/MISSION.md`、`ground-control/ROLES_AND_PERMISSIONS.md`、`ground-control/STATE.md` 與 `ground-control/INBOX.md`（按需查閱 `ground-control/SKILL_INDEX.md`）。
2. **雙軌隔離與 GM 防呆閘門**：
   - 雲端 AI（PM）專屬讀寫 `STATE.md`、唯讀驗收 `INBOX.md`。
   - 本地 AGY 終端機唯讀 `STATE.md`、專屬附加 `INBOX.md`。
   - 若任務標記 `[WAIT-GM]`，暫停修改並請使用者執行 `python ground-control/gc_engine.py approve [TaskID]` 核准；若為 `[APPROVED]` 或 `[READY]`，直接動手執行。
3. **完工全自動一條龍（強制執行）**：每次新增、修改任何檔案或完成任務後，AI 代理必須主動在終端機依序執行以下指令完成自我驗收與同步（嚴禁 `git push --force`，推送前必須 `git pull --rebase`）：
   - `python skill-dashboard/scripts/build_dashboard.py`（刷新全生態技能面板與索引）
   - `python ground-control/gc_engine.py audit`（執行全面檢核與自動除錯）
   - `python ground-control/gc_engine.py inbox "AGY-Auto" "<任務編號>" "<自檢通過摘要>"`（寫入收件匣、歸檔月誌並自動推送上雲）
