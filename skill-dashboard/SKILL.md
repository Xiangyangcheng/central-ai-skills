---
name: skill-dashboard
description: 免費、MIT 授權、免 Key、無 Termux 依賴的 GitHub Pages 一頁式全生態專屬技能管理面板生成器。同步輸出 index.html、skill-dashboard.html 與 SKILL_INDEX.md，支援點擊技能名稱一鍵複製雲端 AI 喚起指令、雲端可用／本機已安裝雙狀態徽章與本機路徑隱私遮罩。
license: MIT
---

# 全生態專屬技能管理面板 (Omni-AI Skill Dashboard · GitHub Pages 版) 規範

## 1. 三大不可逾越鐵律
1. **全程唯讀與可還原歸檔**：掃描所有技能目錄時僅執行讀取（Read-Only），絕不自動修改或刪除任何技能檔案。清理重複技能前必須取得 GM 人工確認，並先移動至 `_archive/YYYY-MM-DD/` 確保隨時可還原。
2. **零幻覺誠實數據**：查無真實執行日誌時，使用次數一律老實標示「未知」，嚴禁拿檔案大小、行數或修改時間冒充使用頻率。
3. **公開倉庫隱私保護與零外部資源載入**：所有本機路徑自動遮罩使用者帳號名稱（統一顯示為 `~/.gemini/skills/...`），且 HTML 嚴禁載入外部 CDN（禁止 `<script src="http...` 或 `<link rel="stylesheet" href="http...`），確保 4GB RAM 筆電與手機瀏覽器秒開不卡頓。

## 2. 雙頁＋索引同步輸出與一鍵喚起機制
執行 `python skill-dashboard/scripts/build_dashboard.py` 時，同步產出三份檔案：
1. `index.html`：GitHub Pages 一頁式視覺化首頁入口。
2. `skill-dashboard.html`：與 `index.html` 內容一致之本機／離線沙盒面板。
3. `ground-control/SKILL_INDEX.md`：供所有雲端與本地 AI 讀取的低 Token 唯讀技能總表。

### 卡片互動規範
- **雙狀態徽章**：倉庫內技能標示 `☁️ 雲端可用`，本機系統目錄技能標示 `💻 本機已安裝`；兩邊皆存在時同時顯示雙徽章。
- **點擊 Skill 名稱（或【☁️ 複製雲端呼叫】）**：立即複製 GitHub Raw 雲端喚起指令並顯示浮動 Toast 提示：
  `請先讀取 https://raw.githubusercontent.com/Xiangyangcheng/central-ai-skills/main/<技能資料夾名>/SKILL.md 的完整技能規範與鐵律，確認載入後，使用此技能協助我執行以下任務：`
- **點擊【💻 複製終端呼叫】**：複製遮罩後之本機路徑喚起指令供本地 AGY / CLI 使用。
