---
name: skill-dashboard
description: 免費、MIT 授權、免 Key、無 Termux 依賴的 GitHub Pages 一頁式全生態專屬技能管理面板生成器。同步輸出 index.html、skill-dashboard.html 與 SKILL_INDEX.md，支援點擊技能名稱一鍵複製雲端 AI 喚起指令、雙狀態徽章、路徑隱私遮罩與兩階段 skill-sanitize 清查連動。
license: MIT
---

# 全生態專屬技能管理面板 (Omni-AI Skill Dashboard · GitHub Pages 版) 規範

## 1. 三大不可逾越鐵律
1. **全程唯讀與可還原歸檔**：掃描所有技能目錄時僅執行讀取（Read-Only），絕不自動修改或刪除任何技能檔案。清理重複、付費或無說明檔空殼前必須走 `skill-sanitize` 兩階段流程，經 GM 核准後先完整移動備份至 `_archive/YYYY-MM-DD_sanitize/` 確保隨時可還原。
2. **零幻覺誠實數據**：查無真實執行日誌時，使用次數一律老實標示「未知」，嚴禁拿檔案大小、行數或修改時間冒充使用頻率；付費偵測須排除英文單字含 `pro`（如 `project`/`prompt`）等純說明文字誤判。
3. **公開倉庫隱私保護與零外部資源載入**：所有本機路徑自動遮罩使用者帳號名稱（統一顯示為 `~/.gemini/skills/...`），且 HTML 嚴禁載入外部 CDN（禁止 `<script src="http...` 或 `<link rel="stylesheet" href="http...`），確保 4GB RAM 筆電與手機瀏覽器秒開不卡頓。

## 2. 雙頁＋索引同步輸出與一鍵喚起機制
執行 `python skill-dashboard/scripts/build_dashboard.py` 時，同步產出三份檔案：
1. `index.html`：GitHub Pages 一頁式視覺化首頁入口。
2. `skill-dashboard.html`：與 `index.html` 內容一致之本機／離線沙盒面板。
3. `ground-control/SKILL_INDEX.md`：供所有雲端與本地 AI 讀取的低 Token 唯讀技能總表。

## 3. 兩階段技能清查流程 (`skill-sanitize`)
1. **第一階段唯讀清查**：執行 `python ground-control/gc_engine.py skill-sanitize --scan`，自動掃描資安風險、重複組別、真付費依賴（配對免費安全替代）與無說明檔（區分架構子目錄白名單 vs 空殼目錄），產出 `docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md`（首行 `STATUS: WAIT-GM`）並在 `STATE.md` 掛上 `[RED-WAIT-GM] [SANITIZE-CLEANUP]`。
2. **第二階段核准執行**：GM 審閱報告並執行 `python ground-control/gc_engine.py approve SANITIZE-CLEANUP` 後，再執行 `python ground-control/gc_engine.py skill-sanitize --execute`，將淘汰項移入 `_archive/YYYY-MM-DD_sanitize/`、建立核准免費替代、更新 `build_dashboard.py` 排除白名單並重建雙頁面板與索引。
