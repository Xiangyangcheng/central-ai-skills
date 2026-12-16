# GATE PROTOCOL: Google 全生態雙 AI 權責分離與 Gate 00–07 治理規範
> **核心原則**：Maker 不可自審自簽 PASS｜Checker 嚴守唯讀並以 `GXX-NNN` 跨輪追責｜Approver（GM）掌握最終放行權。

## 1. 三權分立角色矩陣（Maker / Checker / Approver）

| 角色 | 對應實體 | 權限邊界 | 核心職責 | 絕對紅線 |
| :--- | :--- | :--- | :--- | :--- |
| **Maker（執行者）** | **Antigravity AGY**（本機／雲端實作代理） | 讀寫專案工作區、執行建置與測試 | 負責 **Gate 01–05** 規格確認、**Gate 06** 程式碼實作（單檔零依賴 HTML5、跨平台 Python）、**Gate 07** 實測證據蒐集與缺陷修復 | **嚴禁自行核發最終 `PASS` 裁決**；嚴禁未經 GM 核准覆寫 `[WAIT-GM]` 或受保護核心檔；嚴禁捏造未實跑數據 |
| **Checker（唯讀監工）** | **獨立審查行程／Gemini CLI 唯讀模式／`gc_engine.py check`** | **嚴格唯讀（Read-Only）**，零檔案寫入權限 | 獨立審查工作樹變更與產物合規性（零外部 `http://`/`https://` 依賴、核心治理檔齊全、語法與零幻覺規則）；對違規項開立 `GXX-NNN` 並跨輪追蹤至 `RESOLVED` 才輸出 JSON `PASS` | 嚴禁修改任何專案檔案；不得在尚有未結案 `OPEN` 缺陷時核發 `PASS` |
| **Approver（最終決策者）** | **人類 GM（指揮官）** | 最終核准與合併權 | 審閱已獲 Checker `PASS` JSON 裁決之交付結果與證據，執行 `python ground-control/gc_engine.py approve [TaskID]` 或於 GitHub PR 簽核放行 | 未獲 Checker `PASS` 前不應盲目放行高風險變更 |

## 2. Gate 00–07 工程關卡標準

| 關卡 | 名稱 | 責任角色 | 檢核重點與缺陷碼前綴 |
| :--- | :--- | :--- | :--- |
| **Gate 00** | 治理憲法與工作樹完整性 | Checker / Maker | `MISSION.md`、`ROLES_AND_PERMISSIONS.md`、`SYNC_PROTOCOL.md`、`GATE_PROTOCOL.md`、`STATE.md`、`INBOX.md` 齊全且無 Git 衝突標記（`G00-NNN`） |
| **Gate 01** | 生態入口對齊與需求確認 | Maker / Checker | 四大入口（`.antigravity/rules.md`、`GEMINI.md`、`CLAUDE.md`、`AGENTS.md`）完整對齊雙軌隔離、Gate 00–07 與全自動流程（`G01-NNN`） |
| **Gate 02** | 範疇鎖定與受保護檔盤點 | Maker | 確認不誤動受保護檔（如既定首頁、外部試算表結構），高風險變更標記 `[WAIT-GM]`（`G02-NNN`） |
| **Gate 03** | 架構與低規防溢位設計 | Maker | 確認零 Termux／Bash 依賴、跨平台 Python 3 標準函式庫、4GB RAM 筆電相容（`G03-NNN`） |
| **Gate 04** | 唯讀與資料契約防呆 | Maker | 技能盤點全程唯讀不刪改（清理先確認並歸檔 `_archive/`）、無紀錄使用次數一律標示「未知」（`G04-NNN`） |
| **Gate 05** | 工具鏈與前置依賴就位 | Maker / Checker | `skill-dashboard/SKILL.md`、`build_dashboard.py`、`gc_engine.py` 與 `_archive/` 就位（`G05-NNN`） |
| **Gate 06** | 程式碼實作與離線零依賴 | Maker / Checker | Python 語法零錯、`skill-dashboard.html` 與 `SKILL_INDEX.md` 完整產出且 HTML **零外部 `http://`／`https://` 連結**（`G06-NNN`） |
| **Gate 07** | 實測證據、唯讀裁決與上雲 | Maker -> Checker -> Approver | 實跑面板生成 -> `gc_engine.py check` 輸出 JSON `verdict: "PASS"` -> `gc_engine.py audit` -> `gc_engine.py inbox` 推送 `origin main` -> GM 簽核（`G07-NNN`） |

## 3. 缺陷編號與跨輪追蹤規範 (`GXX-NNN`)
- **編號格式**：`G<兩位關卡號>-<三位流水號>`，例如：
  - `G00-001`：缺失核心治理檔案
  - `G00-002`：工作樹存在未解 Git 衝突標記
  - `G01-001`：四大入口檔缺失或未含 Gate / Maker-Checker 規範
  - `G05-001`：技能面板腳本或 `_archive/` 缺失
  - `G06-001`：Python 腳本靜態語法錯誤
  - `G06-002`：`skill-dashboard.html` 或 `SKILL_INDEX.md` 缺失或結構殘缺
  - `G06-003`：`skill-dashboard.html` 檢出外部 `http://` 或 `https://` 連結（違反離線零依賴底線）
  - `G07-001`：違反零幻覺誠實數據規範（未鎖定使用次數為「未知」）
- **狀態流轉**：`OPEN` -> Maker 修復 -> Checker 重新唯讀審查 -> `RESOLVED`。僅當所有缺陷為 `RESOLVED`（`open_defects == 0`）時，Checker 才輸出 `"verdict": "PASS"`。

## 4. Checker JSON 裁決標準格式
```json
{
  "checker": "GroundControl-ReadOnly-Checker",
  "timestamp": "YYYY-MM-DD HH:MM:SS",
  "mode": "READ_ONLY",
  "verdict": "PASS",
  "summary": {
    "checks_total": 8,
    "checks_passed": 8,
    "open_defects": 0,
    "resolved_defects": 0
  },
  "defects": []
}
```
