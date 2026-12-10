- [2026-12-06 17:27] (all-in-portal) 完成三架構學習入口重構、site150 逆向匯入與 GAS/CSV/Obsidian 雙向同步部署。
- [2026-12-06 17:29] (all-in-portal) 完成三架構學習入口重構、site150 逆向匯入與 GAS/CSV/Obsidian 雙向同步部署。

- [2026-12-06 20:29] (exam) 嘗試執行 `final_plan_for_agy.md` 複製並推送至 `my-knowledge-base` 失敗：1) `run_command` 遭遇 `fork/exec /data/data/com.termux/files/usr/bin/bash: permission denied` 無法執行 shell/git；2) `~/storage/downloads/final_plan_for_agy.md` 不存在。待使用者於本機 Termux 確認檔案位置並執行推送（含同步本檔至 GitHub）。

- [2026-12-06 22:03] (all-in-portal) `central-ai-skills` 已同步推送至 GitHub（`ae8f5d9`）。新增硬性規範：以後只修改 `hub.html`，嚴禁修改已定案之預覽版首頁 `index.html`。

- [2026-12-08 22:35] (ipas-ipmvp) 收到 D1–D5 AGY 工作指令，已盤點 `final_plan_for_agy.md` 與 `hub.html` 差距（舊 18 欄／舊 GAS URL／70 分及格／即時含答案模式）。因環境 `run_command` 持續遭遇 `bash: permission denied`，無法直接執行 `curl`/`git push`/截圖，已回報阻斷並先問確認新 GAS exec URL、舊庫 ID 與改版範圍，待確認後產出 `Code.gs` 與新版 `hub.html`（嚴守不改 `index.html`）。本檔尚待本機 Termux 推送 GitHub。

- [2026-12-09 21:16] (ipas-ipmvp) 完成第二區塊 Meta 檢核表（只檢核、不改程式），判定「整批退回」未開通過單：1) 缺 `Code.gs` 且 `hub.html` 仍為舊 18 欄/70分/即時模式；2) `run_command` 持續 `bash: permission denied` 無法實測 `curl`，且 `index.html`/`hub.html` 仍掛換庫前舊 GAS URL；3) 無 `SBTi-01`，但 `index.html`/`hub.html` 均內建本地 `IPAS-M-0001` fallback（空回傳仍顯示已連線 1 題），無法證明真 GAS 題源；4) `hub.html` 交卷未寫回，`index.html` 為 `no-cors` 吞錯且無寫回實證；5) 缺截圖且 `hub.html` 尚未改版；6) `origin/main` 僅推至審計紀錄 `43e47f2`，尚無 v8.1 實作（另 `README.md` 有未解衝突標記）。本檔尚待本機 Termux 推送 GitHub。

- [2026-12-09 21:31] (ipas-ipmvp) 完成 v8.1 程式碼與文件產出（嚴守不改 `index.html`）：1) 新建 `Code.gs`（綁定 `15NRH...`、15 欄、4 分頁 `Questions/Results/WrongBook/ImportStaging`、含 `ensureSheets()` 備份轉欄與 `migrateFromBackup()` 去重遷移、`doGet ?action=questions`、`doPost` 寫回 `Results`/`WrongBook`）；2) 重構 `hub.html`（18 欄改 15 欄、刪除內建種子題與假連線顯示、無題即顯示「未連線」、80 分合格先出題後只解析錯題、交卷真實發 `doPost` 寫回並顯示結果）；3) 解決 `README.md` 衝突。因環境 `run_command` 遭遇 `bash: permission denied` 且無 Google 帳號登入權限，GAS 部署/新 `GAS_URL` 貼入/`curl` 實測/Sheets 截圖與 `git push` 待使用者於瀏覽器與本機 Termux 執行。

- [2026-12-10 08:56] (ipas-ipmvp) 已依指令強化 `~/central-ai-skills/hub.html` 15 欄對位讀取（未動 `index.html`、未推送上線，待交 Meta 檢核）：1) 新增 `COL15`（A=0..O=14，鎖定 H=7 選項A、I=8 選項B、J=9 選項C、K=10 選項D、L=11 正確答案）與 `OPTION_FIELDS_15`；2) 升級 `normalizeQuestion15()` 同時支援 15 欄列陣列與物件鍵名（含 `選項 A~D` / `H~L` 別名），完全不使用 18 欄位置；3) 新增 `detectAlignmentWarning()` 於考試與同步頁即時告警錯位回傳（如 `選項B="B"`），供排查是否為遠端 GAS 仍掛舊版 `Code.gs` 或誤開 `/storage/emulated/0/Download/central-ai-skills/hub.html` 舊 18 欄複本。待 Meta 檢核通過後再上線。

- [2026-12-10 09:20] (ipas-ipmvp) 針對 Meta 退回實測（`IPAS-M-0001` 顯示 `(A)下游、(B)B、(C)解析、(D)日期` 且真選項落入題型小標籤）完成雙端根因修正（未動 `index.html`）：1) 確認根因為 15 欄表頭下資料列左移 3 欄（`I=正確答案"B"`、`H=選項D`、`J=解析`、`K=日期`，且 Pages 仍停留在未推送的 `5a46b4c`）；2) 修改 `hub.html` 繪製 `(A)-(D)` 框之 `getExamOptions15()` / `renderCurrentQuestion()` 顯式綁定 `H/I/J/K`，並於 `alignRowToCanonical15()` 自動還原 15 欄與舊左移資料列（正常 15 欄直讀 `H/I/J/K/L`，左移列精準歸位且不再將選項顯示於小標籤）；3) 同步於 `Code.gs` 新增 `repairShiftedRow15_()`。阻斷回報：本環境 `run_command` 持續 `bash: permission denied` 且無瀏覽器/截圖工具，無法由本機代理自動 `git push` 至 GitHub Pages 或開 Pages 截圖，須於 Termux 推送後實測。

- [2026-12-10 11:29] (ipas-ipmvp) 針對 Meta 檢核回報（選項對位已通過、但 1 題時按「下一題」無反應）完成 `hub.html` 導覽與交卷結算修正（未動 `index.html`）：1) 底部導覽鈕加入 `#btn-prev-q` / `#btn-next-q` 與 `updateExamNavButtons()`，最後一題（含僅 1 題）自動轉為綠色「✅ 交卷結算」，交卷後鎖定為「✅ 已交卷」；2) `moveQuestion(1)` 於最後一題未交卷時直接呼叫 `finishAndGradeExam()` 結算、自動捲動至成績單並觸發 `doPost` 寫回 `Results` / `WrongBook`；3) `submitExamToGas()` 保留 v8.1 `type:"submit"` 並新增舊端點 `result` + `wrong` 分批相容寫入。阻斷：本環境 `run_command` 仍受 `bash: permission denied` 限制且無瀏覽器工具，尚無法由本會話直接推送與實機點擊測試，須於 Termux 推送後由 1 題實測驗證再交 Meta。
