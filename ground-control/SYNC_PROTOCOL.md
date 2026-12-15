# PROGRESS SYNC & CONFLICT-FREE PROTOCOL

## 1. 防衝突寫入鐵律
1. **狀態與歷史分離**：`STATE.md` 僅保留當前進行中快照（60 行以內）；完成項移出並附加至 `logs/YYYY-MM.md` 末端。
2. **作業鎖定機制**：修改前於 `STATE.md` 的 `Active Lock` 填入識別碼與時間；寫入前先執行 `git pull --rebase`。
3. **只增不改日誌**：`logs/` 嚴禁修改既有行數，一律從最末行往下新增。

## 2. 標準交接輸出區塊（網頁版 AI 專用）
```markdown
<!-- GC-STATE-UPDATE -->
- Active Lock: NONE
- Last Sync: YYYY-MM-DD HH:MM by AgentName
- Done: [TaskID] 簡短完成摘要
- Log Line: - [YYYY-MM-DD HH:MM] [AgentName] [TaskID] 詳細紀錄
- Next Action: 下一步給接手 AI 的具體指令
<!-- /GC-STATE-UPDATE -->
