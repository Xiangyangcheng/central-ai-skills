---
name: blender-mcp-safe-workflow
description: Safe, structured workflow, two-sided setup & troubleshooting SOP, and prompt toolkit for operating Blender 5.1+ via the official Google Antigravity Blender plugin (Blender Lab MCP server). Covers Antigravity App/CLI & Blender Lab MCP installation, port 9876 / uv / Remote Control troubleshooting, strict bpy safety guardrails (no OS/network/destructive calls, read-only inspect first, incremental .blend backup, plan-first confirmation, isolated AI_Studio collection, draft-first rendering), and 4 modular workflows — scene health audit, batch hierarchy/naming cleanup, commercial 3-point studio lighting with cyclorama, and multi-material A/B draft rendering. Use whenever installing, troubleshooting, or operating Blender through MCP, auditing a .blend scene, organizing collections, lighting products, or running batch draft renders (Blender MCP, Blender 5.1 安裝, Blender MCP 排錯, 安全操作 Blender, Blender 場景健檢, Blender 三點打光, Blender 批次算圖, Antigravity Blender 插件, blender-mcp-safe-workflow).
version: 1.0.0
language: zh-TW
---

# Blender MCP 安全工作流與雙端安裝排錯 SOP（Antigravity × Blender Lab）

本技能規範透過 **Google Antigravity 官方 Blender 外掛程式（對接 Blender Lab 官方 MCP 伺服器）** 進行**雙端安裝、連線排錯、安全防護紅線**與**四階段標準實務流程**。由於 Blender Lab 官方 MCP 會在 Blender 內直接執行 AI 生成的 Python（`bpy`）程式碼且無額外沙箱隔離，執行任何修改前皆須嚴格遵守本技能規範。

---

## 0. Blender 5.1+ 雙端安裝與連線排錯 SOP

### 0.1 環境需求確認（Pre-Flight）

- **Blender 版本**：必須為 **Blender 5.1 以上版本**（官方 Blender Lab MCP 附加元件的最低版本需求；若專案受限於 Blender 3.0–5.0，無法使用官方版，需改評估第三方社群版 `MCP for Blender`）。
- **同機運行條件**：Antigravity（桌面版 App、本機 `agy` CLI，或已配對的 **Remote Control** 本機電腦）必須與 Blender 運行在**同一台本機作業系統**上；純雲端遠端代理程式（Remote）無法直接連到本機 `localhost:9876`。
- **測試檔案隔離**：首次連線測試請使用全新空白檔，或將專案另存副本（如 `test_sandbox.blend`）。

---

### 0.2 步驟一：Blender 端安裝與啟動（Blender 5.1+）

1. **允許線上存取**：開啟 Blender → `Edit > Preferences > System > Network` → 勾選 **Allow Online Access**（安裝 Blender Lab 套件庫與 MCP Bridge 所需）。
2. **停用衝突的舊版外掛**：若曾安裝社群版 `MCP for Blender`（舊名 `blender-mcp`）或 `MCP Connect`，請先到 `Edit > Preferences > Add-ons` **取消勾選停用**，避免雙方搶佔 Port `9876`。
3. **安裝官方 Blender Lab MCP 附加元件**（前往 `blender.org/lab/mcp-server` 擇一方式）：
   - **方式 A（拖曳安裝 — 務必拖曳兩次）**：將 Blender 視窗與網頁並排，把頁面上的 `Drag and Drop into Blender` 按鈕拖進 Blender 視窗：
     - **第 1 次拖曳**：授權並新增 Blender Lab 擴充套件庫（Repository）。
     - **第 2 次拖曳**：真正安裝官方 MCP 附加元件。
   - **方式 B（離線 ZIP 安裝）**：下載 `.zip` 檔後，在 Blender 開啟 `Edit > Preferences > Get Extensions`（或 `Add-ons`）→ 右上角選單點選 **Install from Disk...** 匯入安裝。
4. **啟動 MCP Server**：
   - 到 `Edit > Preferences > Add-ons` 搜尋 `MCP`，勾選啟用並展開設定面板。
   - 確認連線位址為 `Host = localhost`（或 `127.0.0.1`）、`Port = 9876`。
   - 點擊 **Start MCP Server**（或 `Start MCP Bridge Server`），確認狀態顯示運行中。
   - 建議勾選 **Auto Start**，避免日後重開 Blender 時忘記手動啟動。

---

### 0.3 步驟二：Antigravity 端安裝與驗證

1. **安裝官方 Blender 外掛程式**（擇一，App 與 CLI 會自動同步）：
   - **Antigravity App**：左側邊欄點 **外掛程式 > 市集（Plugins > Marketplace）** → 在 **使用 Google 打造（Build with Google）** 專區搜尋 `Blender` → 點擊 **Add**（或 `+`）。
   - **Antigravity CLI（Shell）**：
     ```bash
     agy plugin install blender
     ```
   - **Antigravity 對話列行內指令**：
     ```text
     /plugin install blender@antigravity-plugins-official
     ```
2. **確認 MCP 連線狀態**：
   - **CLI**：在對話框輸入 `/mcp`，確認 Blender MCP Server 狀態顯示 `✓ connected`。
   - **App**：前往 **Plugins > Installed** 檢視 MCP Servers 狀態（若使用 Knowledge Work 介面版型看不到 MCP Servers 區塊，可先將 `Settings > General > Interface Layout` 切換為 `Software Engineering` 檢視）。
3. **破冰驗證**：先執行本技能的「**流程 A（場景健檢與唯讀盤點）**」，確認 AI 能正確讀出預設場景物件（Camera / Cube / Light）再開始實務操作。

---

### 0.4 常見問題排錯對照表（Troubleshooting Matrix）

| 異常現象 | 常見原因 | 排除步驟 |
| :--- | :--- | :--- |
| **連線被拒 / `Connection Refused` (`localhost:9876`)** | 1. Blender 未開啟或未按 Start Server<br>2. 在雲端 Remote 對話操作<br>3. Port 9876 被佔用 | 1. 到 Blender `Add-ons > MCP` 確認 Server 為運行中（建議勾選 Auto Start）。<br>2. 確認使用桌面版 Antigravity 本機工作區或配對 Remote Control 本機，而非純雲端 Remote。<br>3. 檢查埠口佔用：macOS/Linux 跑 `lsof -i :9876`；Windows 跑 `netstat -ano \| findstr 9876`，關閉重複的 Blender 視窗或停用社群版 `MCP for Blender`。 |
| **拖曳網頁按鈕進 Blender 後找不到外掛** | 只拖曳了一次（只加了套件庫，尚未安裝外掛本體） | 再次將 `Drag and Drop into Blender` 拖進 Blender 視窗完成第二次安裝；或直接下載 `.zip` 改用 `Install from Disk...`。 |
| **無法啟用外掛 / 報版本錯誤** | Blender 版本低於 5.1 | 升級至 **Blender 5.1+**。若專案鎖定 Blender 3.0–5.0 無法升級，請改評估社群版 `MCP for Blender`（不透過此官方外掛）。 |
| **MCP 啟動失敗 / `spawn uvx ENOENT`** | 系統未安裝 `uv` 或 Antigravity 尚未讀到最新 `PATH` | 安裝 `uv` 後**完全退出並重開 Antigravity**（macOS 需 Cmd+Q / Windows 系統列右鍵 Quit），再於 `/mcp` 選擇 **Restart** 重連。 |
| **指令延遲、無回應或場景亂跳** | 多個 AI 用戶端（如 Antigravity + Claude Desktop / Cursor）同時連同一個 Blender | 同一時間僅保留**一個** MCP 用戶端連線至 Blender，避免多個代理搶佔同一個 socket 與場景狀態。 |
| **執行時 Blender UI 卡死無回應** | 誤觸發高採樣 Cycles 算圖或長迴圈 `bpy` 腳本 | 強制中止後重開 Blender，開啟前一步自動另存的增量備份 `*_ai_bak_XX.blend`，並重申第 1 節「草圖優先算圖」規則。 |

---

## 1. 安全護欄紅線（Mandatory Safety Guardrails）

在執行任何 Blender MCP 工具或生成 `bpy` 程式碼時，**全程強制遵守**：

1. **禁止系統與網路操作**：嚴禁呼叫任何檔案刪除、系統命令或外部網路模組（包含但不限於 `os.remove`、`os.unlink`、`shutil.rmtree`、`subprocess`、`socket`、`urllib`、`requests`、`http.client`）。只允許操作目前 Blender 場景資料、另存專案備份檔，以及寫入指定草圖算圖資料夾（預設 `./renders_draft/`）。
2. **先唯讀、後修改**：任何任務的第一步必須先唯讀檢查場景現況，不可在未盤點場景前直接覆寫或重建。
3. **改動前先做增量備份**：執行批次整理、重寫材質、建立棚拍環境或任何破壞性操作前，先將目前專案另存增量備份（例如 `<檔名>_ai_bak_01.blend`），不可覆蓋原始 `.blend` 檔。
4. **Plan-First 確認閘門**：涉及**刪除物件、覆寫既有材質、套用 Transform（Apply Scale/Rotation）、批次重新命名**前，必須先輸出精簡的「預計變更清單（Dry-Run Plan）」，待使用者明確同意後再執行。
5. **資產層級隔離**：所有由 AI 新增的燈光、攝影機與背景板一律集中放入獨立 Collection（預設 `AI_Studio`），不可混入使用者原本的模型層級，確保隨時可一鍵隱藏或移除。
6. **草圖優先算圖**：預設一律使用快速草圖設定（`1080×1080`、EEVEE 或 Cycles `32–64 samples` 搭配 `OpenImageDenoise`），輸出至 `./renders_draft/`。除非使用者明確要求最終高畫質算圖，否則不啟動高採樣 Cycles 算圖以避免卡住 Blender 介面。
7. **單一維度漸進修改**：將「場景盤點」、「層級整理」、「打光構圖」、「材質試做」、「批次算圖」拆成獨立輪次，每輪只改一個維度並回報結果。

### 可直接貼給對話的開場護欄範本

```text
接下來你會透過 Blender MCP 協助我操作場景，請全程遵守以下安全規則：
1. 禁止執行任何系統層級或網路指令（禁止使用 os.remove、shutil.rmtree、subprocess、urllib、requests 等），僅操作目前 Blender 場景內的物件與設定。
2. 任何「刪除物件、重寫材質、批次改名」操作前，必須先列出「預計變更清單」給我確認，未獲同意前只做唯讀檢查。
3. 每次開始大改動前，先幫我把目前檔案另存一個增量備份（例如加上 _ai_bak_01）。
4. 新增的燈光、攝影機與背景一律放進獨立的 Collection（例如 AI_Studio），不要混進我原本的物件層級。
5. 算圖預設使用快速草圖設定（低採樣數＋開啟 Denoise），除非我明確要求最終高畫質輸出。

了解的話請先回覆「已套用安全規則」，不要執行任何操作。
```

---

## 2. 四大標準實務工作流

依使用者需求選擇對應模組執行；若使用者僅說「幫我安全試玩 Blender MCP」，依序引導從 **流程 A** 開始。

### 流程 A：場景健檢與唯讀盤點（Read-Only Scene Audit）

**適用時機**：首次驗證 MCP 連線、接手外部模型／同事 `.blend` 檔、準備整理專案前。

**執行步驟（嚴格唯讀，不更動場景）**：
1. 盤點所有 Collection 與主要物件（名稱、類型 `MESH`/`LIGHT`/`CAMERA`、頂點與面數概況）。
2. 掃描常見 3D 專案地雷：
   - Scale 非 `(1.0, 1.0, 1.0)` 的 Mesh 物件
   - 孤立／未被使用的材質與貼圖（`users == 0`）
   - 遺失外部檔案路徑的貼圖（Missing External Files）
   - Viewport 隱藏（`hide_viewport`）但仍開啟算圖（`hide_render == False`）的物件
3. 回報目前算圖引擎（EEVEE / Cycles）、輸出解析度、採樣設定與 Active Camera 資訊。
4. 提出「前 3 項最優先整理建議」，詢問使用者是否進入流程 B。

---

### 流程 B：批次整理層級與命名（Batch Hierarchy & Naming）

**適用時機**：匯入 CAD / STEP / FBX / GLB 檔案後 Outliner 結構雜亂時。

**執行步驟（必須先輸出計畫再動手）**：
1. **先提出整理計畫**：列出預計建立的 4 個主 Collection 與物件搬移／改名對照表：
   - `01_Subject`（主體模型）
   - `02_Props`（配角道具）
   - `03_Lights`（既有燈光）
   - `04_Cameras`（既有攝影機）
2. 命名規範採用 `類型_簡短英文名_01`（保留原始語意與辨識度，不可任意改成無意義編號）。
3. 檢查 `01_Subject` 內所有 Mesh 的 Scale，若非 `(1, 1, 1)`，先列出清單請使用者確認是否執行 Apply Scale（避免影響動畫或 Modifier 結果）。
4. 獲同意後先另存 `_ai_bak_XX.blend`，再執行整理並輸出**修改前後階層對照表**。

---

### 流程 C：商業產品三點打光與無縫攝影棚（3-Point Studio & Cyclorama）

**適用時機**：產品圖提案、快速建立乾淨棚拍光影氛圍。

**執行步驟**：
1. 確認場景中心主體物件（若為空場景，詢問或建立一個帶倒角的展示方塊／猴頭 Suzanne 作為測試主體）。
2. 所有新增元素一律建立於獨立 Collection：`AI_Studio`。
3. **無縫背景板（Cyclorama）**：依主體尺寸等比建立平滑弧形背景，套用低反光暖灰材質（預設 `Roughness = 0.85`）。
4. **三點打光（Area Lights）**：
   - `Key_Light`（主光）：左前方約 45°、偏暖白（約 `5200K`）、較大柔光面。
   - `Fill_Light`（補光）：右前方較低能量、偏微冷白（約 `6500K`），柔化陰影同時保留立體感。
   - `Rim_Light`（輪廓光）：主體後方高角度，勾勒邊緣輪廓高光。
5. **攝影機設定**：預設使用 `85mm` 焦段減少廣角變形，對準主體視覺中心並保留適當構圖留白，設為 Active Camera。
6. **先回報、不算圖**：列出各燈光能量、色溫、距離與相機參數，讓使用者確認或微調後再算圖。

---

### 流程 D：多材質 A/B 提案與批次草圖算圖（Material A/B & Draft Render）

**適用時機**：快速產出多配色／多質感提案草圖供內部或客戶比對。

**執行步驟**：
1. 確認目標主體物件名稱與待比較的材質方案（若未指定，預設提供 3 組常見商業質感）：
   - 方案 A：`Mat_MatteBlack`（消光深灰黑、`Roughness 0.45`）
   - 方案 B：`Mat_CeramicWhite`（溫潤陶瓷白、`Clearcoat 0.3`、`Roughness 0.25`）
   - 方案 C：`Mat_BrushedGold`（霧面拉絲香檳金、`Metallic 0.9`、`Roughness 0.35`）
2. 另存備份並記錄物件原本的材質槽（Material Slots）。
3. 設定草圖算圖參數：`1080×1080`、EEVEE 或 Cycles `32 samples` + `OpenImageDenoise`。
4. 依序切換材質並輸出至專案目錄下的 `./renders_draft/`：
   - `draft_A_black.png`
   - `draft_B_white.png`
   - `draft_C_gold.png`
5. 算圖結束後，**自動還原主體原本的材質**，並回報各檔案路徑與每張算圖耗時。

---

## 3. 實戰回滾與輸出習慣

- **勿過度依賴 `Ctrl + Z`**：經由 Python 腳本批次執行的複合操作，Blender 的 Undo Stack 有時無法完整還原；務必依靠本技能的增量備份檔（`*_ai_bak_XX.blend`）進行回滾。
- **避免 UI 假死**：執行高解析度 Cycles 算圖前，提醒使用者先確認算圖裝置（GPU/CPU）與採樣數，草圖確認後再交由使用者手動啟動最終算圖。
- **輸出語言**：預設使用繁體中文（台灣常用 3D 術語：算圖、材質、打光、集合、解析度、採樣數、攝影機）。
