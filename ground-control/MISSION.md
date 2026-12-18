# Ground Control: MISSION & SYSTEM CONSTITUTION
> **Token Budget**: < 300 tokens

## 1. 核心使命 (SSOT)
本倉庫（`central-ai-skills`）為「Google AI 全生態」與「本機／開源 AI 生態」共同讀寫的唯一真相來源（Single Source of Truth, SSOT）：
1. **跨裝置技能與自動化**：維護 `central-ai-skills`、雲端排程、知識庫同步與跨平台面板。
2. **專業認證與知識內化**：支援 iPAS 淨零碳規劃管理師中級與 IPMVP 題庫健檢與學習系統。
3. **全生態無縫接力**：確保本地 AGY 終端機、Gemini、Claude、Codex 與本地模型零摩擦接續進度。

## 2. 跨裝置硬體與執行鐵律（無 Termux 依賴）
- **執行環境**：本地 AGY 終端機與 4GB RAM 低規筆電，**完全移除 Termux／Bash 依賴**，全數改採跨平台 Python 3 標準函式庫驅動（支援 Windows / macOS / Linux）。
- **零依賴與防溢位**：前端工具一律採用單檔零依賴 HTML5 / CSS / JS，嚴格控管記憶體與 DOM 開銷，確保低規裝置離線可開不崩潰。
- **行動端閱讀友善**：所有文件與回覆優先採用精簡清單、短段落與單層表格。

## 3. 啟動讀取順序
1. `ground-control/MISSION.md`
2. `ground-control/ROLES_AND_PERMISSIONS.md`
3. `ground-control/STATE.md`
4. `ground-control/INBOX.md`
5. `ground-control/SKILL_INDEX.md`（按需查閱全生態唯讀技能總表）

## 4. 每週目標校準（軍師團 3 問）
1. 本週的修改或自動化，是否直接推進核心目標（iPAS 淨零碳中級、`jh-cap-exam` 實測、水質外勤排程穩定）？
2. 有哪些工具或開源專案只是研究有趣但暫無剛需？直接移入 `04_References/` 冷凍，不開新支線。
3. 下週只需要收尾哪 1 件最關鍵的事？

### 第七天 3 問止損規則（防過度維護）
1. 有沒有更早發現真正值得讀或用到的關鍵資料／法規？
2. 有沒有完成至少一次精讀、實測或寫下明確判斷？
3. 維護自動化與工具的時間，是否小於實際省下的時間？
- **觸發條件**：上述 3 題若出現 **2 個以上「否」**，立即縮小範圍（減量、降頻或暫停該自動蒐集／支線任務）；否則繼續保留並微調規則。
