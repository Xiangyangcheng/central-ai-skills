# PROGRESS SYNC & CONFLICT-FREE PROTOCOL

## 1. 雙軌零衝突鐵律
1. **寫入物理隔離**：雲端 AI 僅修改 `STATE.md`；本機 AI 僅附加寫入 `INBOX.md`，雙方絕不同時編輯同一檔案。
2. **歷史只增不改**：所有完成動作同步寫入 `logs/YYYY-MM.md` 最末行，確保 Git 自動合併 100% 順暢。
3. **開工只讀一次**：`MISSION.md` 與 `ROLES_AND_PERMISSIONS.md` 僅在工作階段啟動時讀取一次，節省 Token。

## 2. 雲端 PM 驗收後標準交接區塊
```markdown
<!-- GC-STATE-UPDATE -->
- Last Sync: YYYY-MM-DD HH:MM by Cloud-PM
- Cleared Inbox: 已驗收之本機回報編號
- Next Action: 下一階段派工指令
<!-- /GC-STATE-UPDATE -->


