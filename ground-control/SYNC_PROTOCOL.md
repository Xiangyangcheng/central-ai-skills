# PROGRESS SYNC & CONFLICT-FREE PROTOCOL

## 1. 防衝突寫入鐵律
1. **狀態與歷史分離**：`STATE.md` 僅保留當前進行中快照（60 行以內）；完成項移出並附加至 `logs/YYYY-MM.md` 末端。
2. **作業鎖定機制**：修改前於 `STATE.md` 的 `Active Lock` 填入識別碼與時間；寫入前先執行 `git pull --rebase`。
3. **只增不改日誌**：`logs/` 嚴禁修改既有行數，一律從最末行往下新增。

## 2. 單行日誌格式
`- [YYYY-MM-DD HH:MM] [Agent名稱] [任務編號] 簡短執行結果與變更檔案清單`
