# DUAL BRAIN WORKFLOW: 雙腦洞額度節流與雙 API Key 零延遲熔斷切換規範
> **核心策略**：高 Token 深度規劃交給網頁版 Gemini，精準施工交給本地 AGY，並以 **90% 預警 / 95% 執行 `switch-key free`** 守住計費額度零超支。

## 1. 何時啟動雙腦洞分工
凡符合以下任一條件，本地 AGY 應優先走「發包 → 解題 → 施工」三段式閉環：
- 複雜跨模組架構設計、重構藍圖或大型規格書拆解。
- 長篇文件／日誌／法規對照解析（> 2,000 字或跨多份 PDF／Markdown）。
- 跨系統疑難除錯（涉及 GAS、Google Sheets、Obsidian LiveSync、GitHub Pages 與本機腳本多層互動）。

## 2. 標準三步驟工作流（AGY 發包 → 網頁版 Gemini 解題 → 回 AGY 施工）
1. **AGY 整理發包**：將精簡問題包存入 `docs/handoffs/01-inbox/`，明確標示風險燈號（`[GREEN]` / `[YELLOW]` / `[RED-WAIT-GM]`）。
2. **網頁版 Gemini 解題**：深度規劃並產出結構化「定案施工清單」。
3. **回 AGY 精準施工**：照定案清單執行寫入與驗證，並產出首行帶 `STATUS: DONE` / `STATUS: STOP` / `STATUS: WAIT-GM` 之回件至 `docs/handoffs/02-outbox/`。

## 3. 額度守衛與雙 Key 零延遲切換紅線（90% 預警 / 95% 切換免費 Key）
- **日常查詢（🟢 `[GREEN]`）**：執行 `python ground-control/gc_engine.py switch-key status` 檢視目前模式（`paid` / `free`）與遮罩識別碼（僅顯示前 6 碼與後 4 碼，嚴禁印出完整明文）。
- **90% 預警線**：帳單或配額達 90% 時發出明確告警，所有大型探索任務立即轉交網頁版 Gemini 處理。
- **95% 強制熔斷線**：達 95% 時立即執行：
  ```bash
  python ground-control/gc_engine.py switch-key free
  ```
  將本機 `.env` 的 `GEMINI_API_KEY` 零延遲切換至未綁定任何計費帳戶的 `GEMINI_API_KEY_FREE`（`GEMINI_KEY_MODE=free`），徹底阻斷額外扣費；待新計費週期重置後再以 `python ground-control/gc_engine.py switch-key paid` 切回。
- **金鑰防外洩紅線 (`G00-SEC-001`)**：真實金鑰僅存於本機 `.env`（受 `.gitignore` 強制排除 `.env`、`.env.local`、`*.key`），嚴禁推送至 GitHub 或於程式碼內留下明文 `AIza` 金鑰；違規時 Checker 直接裁決 `BLOCKED`。
