# Central AI Skills — 中央技能、規則與工作流索引總表

本儲存庫為跨裝置（4GB RAM Windows 筆電、小米平板 8、紅米手機）與跨 AI 代理（Antigravity CLI、Gemini CLI、Claude Code、Hermes）的**單一真相來源（Single Source of Truth）**，自動整併本機五大來源（Hermes、Agents、Knowledge-Base、Copilot、Vault）之 Skill 套件與學習系統檔案。

- 結構清單見 `manifest/skills.json`
- 更新腳本見 `scripts/build_central.py`

---

## 1. 全域規則（`rules/`）
| 檔名 | 用途 | 對應本機路徑 |
| :--- | :--- | :--- |
| `rules/GEMINI.md` | 全域開發互動規範、Zero-Crash 鐵律、先問後做紀律與四重品質護欄（完整版） | `~/.gemini/GEMINI.md` |
| `rules/agy-system-guardrails.md` | Antigravity (agy) 系統整合與四重品質護欄獨立規則原文 | 併入 `~/.gemini/GEMINI.md` 第 5–7 節 |

## 2. 標準技能（`*/SKILL.md`）
| 技能名稱 | 路徑 | 核心能力 |
| :--- | :--- | :--- |
| `smart-file-organizer` | `smart-file-organizer/SKILL.md` | 自動備份、多圖與檔案智慧分類、標準化批次重命名、跨文件合併轉 Excel/CSV |
| `youtube-agent-builder` | `youtube-agent-builder/SKILL.md` | YouTube 逐字稿與畫面時間軸解析，沉澱教學影片為領域專家 Skill |
| `three-tier-integration-audit` | `three-tier-integration-audit/SKILL.md` | 三層系統（Obsidian 1.14.5 + 中央技能庫 + Google Sheets 雙軌題庫）漸進式整合與全自動體檢 |

## 3. 工作流定義（`workflows/`）
| 工作流 | 路徑 | 說明 |
| :--- | :--- | :--- |
| 三層系統漸進式整合與體檢 | `workflows/three-tier-integration-audit.md` | Step 0 基線快照 → Step 1 模板與效能 → Step 2 雙軌題庫查驗 → Step 3 五次熔斷測試 → Step 4 人類確認後 `git mv` |

## 4. 分層記憶庫（`memory/`）與 iPAS v8.1 學習入口
- `memory/RULES.md`：按需載入與精簡輸出鐵律。
- `memory/INDEX.md`：專案關鍵字觸發地圖（`ai-automation`、`ipas-ipmvp`、`esg-report`）。
- `memory/KNOWLEDGE_INDEX.md`：已知結論與快取索引。
- `memory/projects/`：各專案獨立隔離之 `PROGRESS.md` 與 `TASKS.md`。
- `final_plan_for_agy.md`：iPAS / IPMVP 教育學習系統重建計劃書 v8.1（正式庫 `15NRH...`、15 欄、4 分頁）。
- `Code.gs`：對齊 v8.1 之 GAS 後端（`ensureSheets()`、`migrateFromBackup()`、`doGet ?action=questions`、`doPost` 寫回 `Results` / `WrongBook`）。
- `hub.html`：對齊 v8.1 之整合備考工作台（15 欄、僅採用 GAS 題庫、交卷寫回；嚴禁修改鎖定之 `index.html`）。

---

## 🧭 AI 開發工作流實戰速查表（手機隨查版）

從釐清需求、拆解任務、界面與記憶管理到最終自動驗證的完整閉環 SOP：

### 1️⃣ 流程 1：先問清楚，再開始寫
> **核心原則**：不讓 AI 憑空猜測，先鎖定範圍與最小改動。

| 適用情境 | 對應 Skill | 常用指令 / 用法範例 |
| :--- | :--- | :--- |
| 想法還很模糊，怕寫偏 | `grill-me` | `/grill-me 我想新增 CSV 匯出`（讓 AI 連續追問補齊規格） |
| 完整功能開發前先拆計畫 | `superpowers` | 觸發 `superpowers`，要求「先列計畫與驗收條件，確認後再動手」 |
| 修改舊專案，怕改壞其他地方 | `andrej-karpathy-skills` | 限制範圍：「依 Karpathy 原則，只改動直接相關的程式，不順便重構」 |

---

### 2️⃣ 流程 2：大任務拆開做，改完再檢查
> **核心原則**：把大型需求切分為可獨立驗證的小步驟，改完立刻做 Code Review。

| 適用情境 | 對應 Skill / 工具 | 常用指令 / 用法範例 |
| :--- | :--- | :--- |
| 大型複雜專案分階段推進 | `gsd-core` *(open-gsd)* | 啟動 GSD 工作流，將大任務拆解為獨立子任務逐一執行 |
| 專案越來越亂，排定清理順序 | `ponytail` | 「用 `ponytail` 掃描目前 repo，排出最優先該修簡的項目」 |
| 改完程式碼，檢查潛在 Bug 與 PR 問題 | `code-review` | `/plugin install code-review@claude-plugins-official` 後執行審查 |

---

### 3️⃣ 記憶與界面：記住專案，也把畫面做好
> **核心原則**：跨對話延續上下文，前端設計先定風格再微調細節。

| 適用情境 | 對應 Skill / 工具 | 常用指令 / 用法範例 |
| :--- | :--- | :--- |
| 開新對話時找回先前的專案脈絡 | `claude-mem` | 自動載入歷史記憶；**⚠️ 對話中涉及密碼或金鑰務必用 `<private>...</private>` 包起** |
| 前端開發前先定視覺方向 | `frontend-design` | 先確立整體版型結構與互動邏輯，避免直接堆砌元件 |
| 挑選配色、字體與設計系統 | `ui-ux-pro-max` | 「參考 `ui-ux-pro-max` 提供適合手機閱讀的深色系風格與配色」 |
| 畫面做完後檢查排版與細節瑕疵 | `impeccable` | 「用 `impeccable` 審查目前的頁面細節、間距與對齊問題」 |

---

### 4️⃣ 驗證 3：叫它做完，也要看它真的完成
> **核心原則**：眼見為憑，設定迭代上限防止無限迴圈燒光 Token。

| 適用情境 | 對應 Skill / 工具 | 常用指令 / 用法範例 |
| :--- | :--- | :--- |
| 讓 AI 自己開瀏覽器測試與截圖 | `chrome-devtools MCP` | 透過 MCP 操作無頭瀏覽器點擊頁面、檢查 Console 報錯並截圖回傳 |
| 寫完一鍵開 PR、自審並修到測試通過 | `/ship` *(Claude Code)* | 輸入 `/ship`（個人方案額度內可用；團隊版支援 PR Steward & Approvals） |
| 讓 AI 自動修 Bug 直到通過測試 | `ralph-loop` | **⚠️ 務必加上上限參數**：`--max-iterations 5`（防止無限迴圈耗盡額度） |
| 遠端從手機通訊軟體下達任務 | `Hermes Agent` | 搭配本地 Hermes 機器人，隨時從訊息平台觸發任務與接收回報 |
| 把這次好用的流程沉澱成新 Skill | `skill-creator` | 用 `skill-creator` 封裝本次步驟，並自動跑 `eval` 驗證觸發準確率 |

---

### 🛡️ 維護與安全防呆指令（一鍵同步）
```bash
# 同步本機五大來源 + 外部精選 Skills + 自動隔離紅燈檔案 + 推送 GitHub
cd ~/central-ai-skills && ./sync_central.sh
```
