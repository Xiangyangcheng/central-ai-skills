# GATE PROTOCOL: Google 全生態雙 AI 權責分離與 Gate 00–07 治理規範
> **核心原則**：Maker 不可自審自簽 PASS｜Checker 嚴守唯讀並以 `GXX-NNN` 跨輪追責｜Approver（GM）掌握紅燈最終放行權。

## 1. 三權分立角色矩陣（Maker / Checker / Approver）

| 角色 | 對應實體 | 權限邊界 | 核心職責 | 絕對紅線 |
| :--- | :--- | :--- | :--- | :--- |
| **Maker（執行者）** | **Antigravity AGY**（本機／雲端實作代理） | 讀寫專案工作區、執行建置與測試 | 負責 **Gate 01–05** 規格確認、**Gate 06** 程式碼實作（單檔零依賴 HTML5 + 內嵌 SVG、跨平台 Python）、**Gate 07** 實測證據蒐集與缺陷修復 | **嚴禁自行核發最終 `PASS` 裁決**；遇 `[RED-WAIT-GM]` / `[WAIT-GM]` 必須立即暫停；嚴禁捏造未實跑數據 |
| **Checker（唯讀監工）** | **獨立審查行程／Gemini CLI 唯讀模式／`gc_engine.py check`** | **嚴格唯讀（Read-Only）**，零檔案寫入權限 | 獨立審查工作樹變更與產物合規性（零外部 `http://`/`https://` 依賴、核心治理檔齊全、語法與零幻覺規則）；對違規項開立 `GXX-NNN` 並跨輪追蹤至 `RESOLVED` 才輸出 JSON `PASS` | 嚴禁修改任何專案檔案；不得在尚有未結案 `OPEN` 缺陷時核發 `PASS` |
| **Approver（最終決策者）** | **人類 GM（指揮官）** | 最終核准與合併權 | 審閱已獲 Checker `PASS` 之結果與 `mem-audit` 清單，執行 `python ground-control/gc_engine.py approve [TaskID]` 或於 GitHub PR 簽核放行 | 未獲 Checker `PASS` 前不應盲目放行紅燈高風險變更 |

## 2. 紅・黃・綠三色風險分級閘門（與 Gate 02 / Gate 07 連動）
- **🟢 綠燈 (`[GREEN]`)**：例行盤點、查詢、只讀健檢（`check` / `mem-audit` / `handoff`）→ AGY 可直接自主處理。
- **🟡 黃燈 (`[YELLOW]`)**：新增技能、調整分類、合併重複記憶提案 → AGY 產出整理清單後提醒 GM 判斷。
- **🔴 紅燈 (`[RED-WAIT-GM]` / `[WAIT-GM]`)**：覆寫核心規範、淘汰／歸檔舊記憶、對外發送通知 → **強制暫停**，必須等 GM 執行 `gc_engine.py approve [TaskID]` 轉為 `[APPROVED]` 才可執行。

## 3. Gate 00–07 工程關卡標準

| 關卡 | 名稱 | 責任角色 | 檢核重點與缺陷碼前綴 |
| :--- | :--- | :--- | :--- |
| **Gate 00** | 治理憲法與工作樹完整性 | Checker / Maker | `data-map.md`、`MISSION.md`、`LESSONS_LEARNED.md`、`DUAL_BRAIN_WORKFLOW.md`、`ROLES_AND_PERMISSIONS.md`、`SYNC_PROTOCOL.md`、`GATE_PROTOCOL.md`、`STATE.md`、`INBOX.md` 齊全且無 Git 衝突標記（`G00-NNN`） |
| **Gate 01** | 生態入口對齊與需求確認 | Maker / Checker | 四大入口（`.antigravity/rules.md`、`GEMINI.md`、`CLAUDE.md`、`AGENTS.md`）完整對齊資料地圖、避坑記憶、雙腦洞分工、三色風險閘門與 Gate 00–07（`G01-NNN`） |
| **Gate 02** | 範疇鎖定與風險燈號分級 | Maker | 標註 `[GREEN]` / `[YELLOW]` / `[RED-WAIT-GM]`；紅燈變更與受保護核心檔嚴禁未核准覆寫（`G02-NNN`） |
| **Gate 03** | 架構與低規防溢位設計 | Maker | 確認零 Termux／Bash 依賴、跨平台 Python 3 標準函式庫、4GB RAM 筆電相容（`G03-NNN`） |
| **Gate 04** | 唯讀與記憶維護防呆 | Maker | 技能盤點全程唯讀不刪改（清理移 `_archive/`）；記憶維護嚴守 `mem-audit`「先健檢、後確認、再更新」；無紀錄使用次數標示「未知」（`G04-NNN`） |
| **Gate 05** | 工具鏈與前置目錄就位 | Maker / Checker | `skill-dashboard/`、`archify/`、`docs/handoffs/{01-inbox,02-outbox}` 與 `_archive/` 就位（`G05-NNN`） |
| **Gate 06** | 程式碼實作與離線零依賴 | Maker / Checker | Python AST 語法零錯、`skill-dashboard.html` 與 `SKILL_INDEX.md` 完整產出且 HTML **零外部 `http://`／`https://` 連結**（`G06-NNN`） |
| **Gate 07** | 實測證據、唯讀裁決與上雲 | Maker -> Checker -> Approver | 實跑面板生成 -> `check` JSON `PASS` -> `mem-audit` -> `audit` -> `inbox` 推送 `origin main` -> GM 簽核（`G07-NNN`） |

## 4. 缺陷編號與跨輪追蹤規範 (`GXX-NNN`)
- `G00-001`（缺核心檔）、`G00-002`（Git 衝突）、`G01-001`（入口規範不全）、`G05-001`（目錄缺失）、`G06-001`（Python 語法錯）、`G06-002`（面板／索引殘缺）、`G06-003`（HTML 檢出外部 `http/https` 連結）、`G07-001`（違反零幻覺規範）、`G07-002`（交接單首行非 `STATUS: DONE/STOP/WAIT-GM`）。
- 缺陷狀態：`OPEN` -> Maker 修復並以 `gc_engine.py learn` 寫入記憶庫 -> Checker 複驗 -> `RESOLVED`。僅當 `open_defects == 0` 時輸出 `"verdict": "PASS"`。
