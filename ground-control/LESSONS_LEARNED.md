# LESSONS LEARNED: 長期避坑與反思記憶庫 (Hindsight Memory Layer)
> **鐵律**：所有本地與雲端 AI 代理於開工前必須優先讀取本記憶庫，避免重複踩坑；每次修復 `GXX-NNN` 缺陷後，須透過 `python ground-control/gc_engine.py learn "<缺陷編號>" "<問題原因>" "<永久避坑規則>"` 將經驗沉澱於此。

## 1. 環境事實 (Facts)
- **核心執行環境**：本地 AGY 終端機與 4GB RAM 低規筆電，**完全無 Termux／Bash 依賴**，全數採用跨平台 Python 3 標準函式庫（`pathlib`、`ast`、`json`、`subprocess`）支援 Windows / macOS / Linux。
- **前端工具規格**：所有視覺化面板與架構圖（如 `skill-dashboard.html`、`docs/architecture-diagram.html`）一律採「單檔零依賴 HTML5 + 內嵌 SVG / 原生 JS」，嚴禁任何外部 `http://` 或 `https://` CDN 依賴，確保離線沙盒秒開不崩潰。
- **治理與交接架構**：採雙軌寫入隔離（`STATE.md` 雲端 PM 專屬／`INBOX.md` 本地 AGY 專屬）、Maker / Checker / Approver 三權分立（Gate 00–07），以及 `docs/handoffs/{01-inbox,02-outbox}` 首行 `STATUS: DONE/STOP/WAIT-GM` 非同步交接信箱。

## 2. 歷史經驗教訓 (Experiences)
- [2026-12-15] [GC-OPT] 原因：行動端剪貼簿貼上多行 Bash 腳本時，內含 `#` 註解行在斷行或壓縮執行下易導致語法中斷報錯 ｜ 避坑規則：若須於行動端提供一鍵指令，去除 `#` 註解行並優先以跨平台 Python 腳本檔封裝複雜邏輯，避免超長 `python -c` 貼上截斷。
- [2026-12-15] [GC-OPT] 原因：收件匣 `INBOX.md` 若直接以行數或 `- ` 粗略統計待驗收筆數，會將說明列與標題誤算為任務回報 ｜ 避坑規則：收件匣與月誌計數必須精準比對時間戳前綴 `^- \[20`（ISO 年份開頭），確保回報計數零誤差。
- [2026-12-16] [ENV-SANDBOX] 原因：在受限對話沙盒中呼叫終端工具可能觸發 `bash: permission denied`，若強行宣稱已完成實跑或自行核發 `PASS` 將違反零幻覺與權責分離 ｜ 避坑規則：遇對話沙盒權限受限時，禁止捏造掃描統計或自簽 `PASS`，必須誠實標記交接單首行為 `STATUS: STOP` 並提供可一鍵執行的外層終端機收尾指令。
- [2026-12-16] [G06-003] 原因：若被掃描之技能 `SKILL.md` 簡介文字本身帶有外部網址，直接內嵌進 `skill-dashboard.html` 會導致離線零外連檢核（`G06-003`）誤報失敗 ｜ 避坑規則：`build_dashboard.py` 必須先對簡介執行過濾，且 Checker 應精準攔截外部資源載入標籤（`<script src="http` / `<link href="http`），同時放行純文字剪貼簿中的 `raw.githubusercontent.com` 網址。
- [2026-12-16] [SANITIZE-FALSE-POS] 原因：早期 `build_dashboard.py` 以子字串 `"pro"` 判斷付費技能，誤將含 `project`/`prompt`/`protocol` 的大量免費技能標記為「需付費」 ｜ 避坑規則：收費檢核與 `skill-sanitize --scan` 一律改採精準詞界／授權比對（如 `Copilot Plus`、`paid per image`、`api.openai.com`、`付費訂閱`），排除純說明文字誤判；任何技能淘汰均須走 `skill-sanitize --scan` -> `approve SANITIZE-CLEANUP` -> `skill-sanitize --execute` 先歸檔 `_archive/` 兩階段閘門。

## 3. 強制避坑規則 (Guardrails)
1. **開工必讀記憶庫**：所有 AI 代理啟動任務時，必須依序讀取 `data-map.md` -> `MISSION.md` -> `LESSONS_LEARNED.md` -> `GATE_PROTOCOL.md` -> `STATE.md` -> `INBOX.md` -> `SKILL_INDEX.md`，嚴禁跳過避坑記憶層直接修改核心檔案。
2. **權責分離零妥協**：Maker 絕不可自審自簽最終 `PASS`；凡由獨立 Checker 開立之 `GXX-NNN` 缺陷，修復並複驗通過後必須立即執行 `gc_engine.py learn` 寫入長期記憶。
3. **唯讀與可還原底線**：掃描技能目錄全程唯讀，清理重複項前須取得 GM 確認並移至 `_archive/YYYY-MM-DD/`；查無真實執行日誌時，使用次數一律標示「未知」。
4. **Git 安全同步紅線**：推送前必須先執行 `git pull --rebase origin main`，嚴禁 `git push --force`，且嚴禁在任何檔案寫入明文金鑰或密碼。
