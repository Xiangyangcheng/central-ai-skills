# PROGRESS SYNC & CONFLICT-FREE PROTOCOL

## 1. 雙軌零衝突鐵律
1. **寫入物理隔離**：雲端 PM 僅修改 `ground-control/STATE.md`；本地 AGY 終端機僅附加寫入 `ground-control/INBOX.md`，雙方絕不同時編輯同一檔案。
2. **人類確認閘門**：涉及修改核心技能或批量覆寫時，任務標記 `[WAIT-GM]`，待 GM 執行 `python ground-control/gc_engine.py approve [TaskID]` 轉為 `[APPROVED]` 後方可動手。
3. **歷史只增不改**：所有完成動作同步附加至 `ground-control/logs/YYYY-MM.md` 最末行，推送前先執行 `git pull --rebase`，嚴禁 `git push --force`。
4. **開工只讀一次**：`MISSION.md` 與 `ROLES_AND_PERMISSIONS.md` 僅在工作階段啟動時讀取一次，嚴守低 Token 原則。

## 2. 雲端 PM 驗收後標準交接區塊
```markdown
<!-- GC-STATE-UPDATE -->
- Last Sync: YYYY-MM-DD HH:MM by Cloud-PM
- Cleared Inbox: 已驗收之本機回報編號
- Next Action: 下一階段派工指令
<!-- /GC-STATE-UPDATE -->
```
