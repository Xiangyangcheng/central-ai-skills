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

## 3. 執行節奏與收尾閘門（三棒接力標準 v1.0）

### 3.1 三棒接力標準流程（唯讀提案 → `ok` 放行 → 獨立審查）
1. **第一棒｜唯讀提案**：開工按需讀取（專案 `AGENTS.md`／`handoff.md`；中控任務讀 `STATE.md`；`PROGRESS.md` 僅讀末 10 行控管 Token），最多並行 2–3 個純唯讀子任務盤點，輸出「檔案清單＋最小差異摘要」，**嚴禁提前寫檔**。
2. **第二棒｜`ok` 放行與單線寫入**：待 GM 明確回覆 `ok`（涉及紅燈 `[RED-WAIT-GM]` 須經 `approve` 放行）後，由單一主 Agent 順序寫入，嚴禁多代理同時寫檔衝突。
3. **第三棒｜獨立審查與交付**：以唯讀視角檢查邊界條件、安全與零報錯（Maker 不可自簽 `PASS`），逐項通過收尾閘門後交付無折行單行 Git 同步指令。

### 3.2 統一收尾閘門（Exit Gate）
1. **語法檢查**：執行對應靜態語法檢查（如 `node --check`、`python3 -m py_compile` / `ast.parse`）與標籤閉合確認。
2. **本機預檢（`dry-run`）**：執行專案對應預檢腳本（如 `node scripts/dry-run-verify.mjs --dry-run` 或 `gc_engine.py check`）；若執行環境受限無法實跑，必須誠實標註 `PENDING` 並附上可複現指令，嚴禁虛報。
3. **乾淨提交防護**：嚴格排除 `backups/`、`*.bak`、`.env`、`.env.local`、`*.key` 與任何明文金鑰；推送前必先 `git pull --rebase`，嚴禁 `git push --force`。
4. **單行交接摘要**：收工時僅附加 **1 行精簡交接摘要**至對應 `handoff.md` 或 `INBOX.md`，避免冗長歷史日誌膨脹開局 Token。

### 測驗系統冒煙測試清單（部署前必過）
凡涉及測驗題庫、前端作答頁或交卷後台變更，部署前皆須依序以「測試代號」完成以下實測，確認無誤後才可推送正式版：
1. **格式渲染檢查**：確認題幹與解析的重點樣式（粗體、換行、數學符號）正常顯示，無原始標記外露或版面溢出。
2. **故意答錯測錯題流**：至少將第 1 題故意答錯並送出，確認分數扣除正確、錯題解析正常展開、且不重複寫入。
3. **雙模式與待查標記檢查**（若專案已啟用）：切換即時核對與交卷後核對皆無卡死；「標記待查」紫框可切換並於重置時清空。
4. **先驗後推原則**：一律先用測試代號跑完並回報結果，待使用者明確放行後再執行正式部署或 git push。

### 3.3 輕量架構底線（4-Layer SSOT 邊界）
- 全生態維持**零常駐服務（No Daemon）**，所有巡檢與同步腳本皆採按需手動執行。
- 堅持**純檔案 SSOT（Markdown + JSON + Git）**，暫不引入 SQLite 資料庫或 Electron 桌面層。

## 四、可信度標記與兩輪熔斷規則（v1.1 補充）
1. **三級可信度分離標記**：回報與交接一律顯式標註 `[實際量測]`（實際指令輸出／瀏覽器實測，為唯一驗收依據）、`[Agent 自述]`（靜態讀碼或推理說明，僅供參考）、`[人工決策]`（使用者拍板放行）；傳輸管道本身不代表可信度。
2. **最多 2 輪自動熔斷**：同一任務經 2 輪修改後 `[實際量測]` 仍未通過，立即停工熔斷，嚴禁無上限追加第 3 輪反覆試錯，統一收斂回 `[人工決策]`。
3. **獨立互審與任務卡原則**：施工（Maker）與審查（Checker）嚴格分離；`handoff.md` 與 `STATE.md` 僅記入 `[實際量測]` 數據或誠實標記待測（`PENDING`）狀態。
