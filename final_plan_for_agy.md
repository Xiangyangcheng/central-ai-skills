# 教育學習系統重建計劃書_IPMVP_iPAS - 更新版 v8.1
更新日期：2026-12-08，定案：GAS 資料庫以 15NRH... 為準

## 定案變更（2026-12-08 使用者定）
- GAS 資料庫：15NRHrfJUflCJM36m1GY4daKZmuypwVDolrcN2mEIstE 為唯一正式庫
- 原因：所有 API Key 已建構在該 GAS 專案內，前端不存 Key
- 舊庫 1Oii... 降為備援 / 遷移來源，不再是正式庫
- 前端 index.html / hub.html 不得寫 API Key，只存 GAS exec URL
- GAS exec URL 必須是 15NRH... 那個 GAS 專案部署出來的 exec，不是 1Oii... 那支

## 遷移檢查清單（換庫必做，缺一不可）
1. 確認 15NRH... 內有 Questions / Results / WrongBook / ImportStaging 4 分頁，沒有就跑 ensureSheets()
2. 確認 Questions 欄位 = 15 欄：ID | 考科 | 章節 | 題型1 | 題型2 | 題型3 | 題目 | 選項A | 選項B | 選項C | 選項D | 正確答案 | 解析 | 計算式 | 來源頁碼
3. 若 15NRH... 欄位是舊 21 欄或舊標題，先備份再轉成 15 欄，不要直接覆蓋
4. 把 1Oii... 的 IPAS-M-0001 遷入 15NRH...，遷入前用 題目+正確答案 去重
5. 部署 15NRH... 的 GAS，取新 exec URL，貼進 index.html / hub.html 的 GAS_URL
6. curl 驗證：curl -Ls 新exec?action=questions 必須回 ok:true 且看到遷入的題數
7. 平板驗證：開始 5 題 5 秒內出題，交卷寫回 Results / WrongBook
8. 驗證通過後，才把 1Oii... 標為備援，之前兩本都保留，不要刪

## 不變
- 15 欄為準，題型1/2/3 用位置分，不用重複題型
- 考試日 iPAS 2027-05-15 / IPMVP 2027-06-26，100 分滿分 80 分合格
- 先出題不附答案，交卷後只解析錯題
- 排程錯開：A 08:00 / B 14:00 / C 20:00 / D 22:00，單日不超 20 次
- API Key 只在 GAS，GAS 內用 PropertiesService，不寫進前端