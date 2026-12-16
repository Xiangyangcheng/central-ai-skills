# 全 Gemini 生態強制 Swarm 蜂群並行協作協議 (`SWARM_PROTOCOL.md`)

> **EXECUTION_MODE**: `SWARM_MANDATORY (CLOUD + LOCAL_ALL_GEMINI_ECOSYSTEM)`
> **適用範圍**：雲端 AI（網頁版 Gemini / AGY Cloud / Claude）＋ 本地代理（Gemini CLI / AGY Terminal / Codex / Claude Code）

---

## 1. 強制蜂群並行拆解原則
凡是任何開發、優化、題庫擴充或除錯任務，雲端與本地所有 AI 代理人**必須**將工作拆解為無檔案衝突的並行 Swarm 節點執行，嚴禁單一代理無邊界亂改多領域模組：

| Swarm 節點 | 職責定位 | 專屬檔案與區段邊界（Ownership） |
| :--- | :--- | :--- |
| **`Swarm-Alpha`** | 前台互動與視覺節點 | `~/jh-cap-exam/index.html`（CSS 佈局／手機單屏 `100dvh` 零滑動／日式瑪利歐銀河 S 型地圖 `renderMap()`／三級自適應特效 `probeGraphicsTier()`／零依賴 Web Audio 8-bit 音效 `MarioAudioEngine`） |
| **`Swarm-Beta`** | 教育題庫與費曼解析節點 | `~/jh-cap-exam/index.html`（國二動態段考引擎 `getActiveExamMilestone()`／每日輪替科目 `DAILY_ROTATION`／基礎 5 題＋簡→中→難 `BUILTIN_G8_BANK` 與 `buildTierQuestions()`／英文聽力優先＋逐字稿備選模式／One-by-One 三層費曼錯題解析與口訣引擎） |
| **`Swarm-Gamma`** | AI 陪讀與跨站連動節點 | `~/stitch-gemini-3d/index.html`（一頁式 3/4 AI 回覆框＋1/4 問題輸入區＋底部「回到闖關頁面」按鈕／自動套用學習 Skill／跨站參數接收 `subject,topic,scenario,q,wrong,ans,mnemonic`／安全防護與輕量音效） |
| **`Swarm-Delta`** | 後台統計與通知守衛節點 | `~/jh-cap-exam/backend/Code.gs` 與 `README_GAS.md`（交卷即時上報 `EXAM_SUBMITTED` 冪等去重／離線補發對接／每日台灣時間 `21:00` 基本 5 題未交卷自動警報／四大區塊「後台成績統計總表」與 `doGet` HTML 統計看板） |
| **`Swarm-Core`** | 中央技能與總控同步節點 | `~/central-ai-skills/`（中央技能 SSOT 軟連結維護、`skills/*`、`ground-control/STATE.md`、`SWARM_PROTOCOL.md`、`PROGRESS.md` 紀錄、面板刷新與全倉靜態驗證） |

---

## 2. 檔案寫入隔離與防衝突紅線
1. **嚴禁同區塊並寫**：**禁止多個 Swarm 節點同時寫入同一檔案的同一區塊**；當 `Swarm-Alpha` 與 `Swarm-Beta` 共同維護 `~/jh-cap-exam/index.html` 時，必須先依函式／區段切分清楚寫入邊界（例如 Alpha 鎖定 CSS／地圖／特效／音效區段，Beta 鎖定段考行事曆／題庫／語音逐字稿／費曼批改區段），或採分段接力合流，嚴禁覆蓋他節點程式碼。
2. **低規裝置防崩潰底線**：
   - 全站嚴禁載入 Three.js、Babylon.js 等外部重型 WebGL/CDN 套件。
   - 粒子總數嚴控 `<= 18`，`lite` 級僅允許 GPU 合成屬性（`transform`/`opacity`），`off` 級完全停用動畫。
   - 所有 `AudioContext`、`localStorage`、`navigator.vibrate`、`speechSynthesis` 與 `<dialog>` 呼叫必須包裹 `try/catch` 與能力檢查。
3. **Git 同步紅線**：嚴禁 `git push --force`；推送前必先執行 `git pull --rebase`。

---

## 3. 完工強制檢核閘門（Post-Swarm Verification Gate）
任一 Swarm 節點完成修改並合流後，必須立即執行以下三道檢核全部通過後方可回報完工：
1. **語法與標籤閉合檢核**：確認所有修改之 HTML 檔結尾完整閉合至 `</html>`、JS/GAS 語法無誤（無舊版 Safari 不相容正則、除數必檢 `total > 0`）。
2. **手機單屏零滑動檢核（`360×800` / `390×844`）**：確認首頁維持 `100dvh; overflow: hidden;` 零垂直與水平捲軸，右側「問問史迪奇」按鈕零裁切。
3. **平板零溢出檢核（`768×1024` / `1024×768`）**：確認平板直式置中流與橫式雙欄 HUD 皆無水平溢出，所有觸控熱區達觸控友善規範。
