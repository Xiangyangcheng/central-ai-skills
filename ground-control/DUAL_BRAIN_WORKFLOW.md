# DUAL BRAIN WORKFLOW: 雙腦洞額度節流與跨代理交接規範
> **核心策略**：將高 Token 深度思考外包給網頁版 Gemini（大額度／長上下文），將精準檔案讀寫、測試與 Git 同步交給本地 AGY 終端機，避免高消耗任務燒乾終端額度。

## 1. 何時啟動雙腦洞分工
凡符合以下任一條件，本地 AGY 應優先走「發包 → 解題 → 施工」三段式閉環：
- 複雜跨模組架構設計、重構藍圖或大型規格書拆解。
- 長篇文件／日誌／法規對照解析（> 2,000 字或跨多份 PDF／Markdown）。
- 跨系統疑難除錯（涉及 GAS、Google Sheets、Obsidian LiveSync、GitHub Pages 與本機腳本多層互動）。

## 2. 標準三步驟工作流（AGY 發包 → 網頁版 Gemini 解題 → 回 AGY 施工）

### Step 1：AGY 整理發包（存入 `docs/handoffs/01-inbox/`）
1. 本地 AGY 先唯讀盤點相關檔案與錯誤現象，壓縮為低 Token 精簡問題包（去除無關長文與重複日誌）。
2. 依 `docs/handoffs/HANDOFF_TEMPLATE.md` 產出發包交接檔至 `docs/handoffs/01-inbox/YYYY-MM-DD_<TASK-ID>_BRIEF.md`，包含：
   - 明確問題邊界與既有環境事實（參照 `LESSONS_LEARNED.md`）。
   - 不可觸碰的受保護檔案與風險等級（`[GREEN]` / `[YELLOW]` / `[RED-WAIT-GM]`）。
   - 期望產出格式（要求網頁版 Gemini 輸出可直接逐項執行的「定案施工清單」）。

### Step 2：網頁版 Gemini 深度解題（產出定案施工清單）
1. GM 將問題包（透過複製或 Google Drive 隔離交接空間）交由網頁版 Gemini 進行深度架構規劃與風險推演。
2. 網頁版 Gemini 產出結構化**「定案施工清單」**（明確列出：待改檔案路徑、預期行為、驗收條件、風險燈號）。
3. 若涉及 `[RED-WAIT-GM]` 高風險變更，由 GM 於此階段確認定案並放行。

### Step 3：回 AGY 精準施工（回件至 `docs/handoffs/02-outbox/`）
1. 本地 AGY 嚴格按照「定案施工清單」一次性完成檔案寫入、腳本實作與本機驗證，不重複發散討論以節省額度。
2. 完工後依序執行：`build_dashboard.py` -> `gc_engine.py check` -> `gc_engine.py mem-audit` -> `gc_engine.py audit` -> `gc_engine.py inbox`。
3. 產出首行具標準狀態碼（`STATUS: DONE`、`STATUS: STOP` 或 `STATUS: WAIT-GM`）的完工回件至 `docs/handoffs/02-outbox/YYYY-MM-DD_<TASK-ID>.md`。

## 3. 額度保護與防失控紅線
- **90% 告警／95% 強制熔斷**：嚴守全域配額守衛，任何高消耗探索一律切回網頁版 Gemini 解題。
- **零幻覺與母資料夾隔離**：發包與施工皆嚴格限制於 `central-ai-skills` 倉庫邊界內，受沙盒阻斷時必須誠實回報 `STATUS: STOP`。
