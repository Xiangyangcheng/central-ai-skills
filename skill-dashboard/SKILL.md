---
name: skill-dashboard
description: 免費、MIT 授權、免 Key、無 Termux 依賴的全生態專屬技能管理面板生成器。當使用者需要供本地 AGY 終端機與雲端 AI 唯讀盤點、分類、檢查健康度與複製跨平台呼叫指令時觸發。
license: MIT
---

# 全生態專屬技能管理面板 (Omni-AI Skill Dashboard) 規範

## 1. 兩大不可逾越鐵律
1. **全程唯讀與可還原歸檔**：掃描所有技能目錄時僅執行讀取（Read-Only），絕不自動修改或刪除任何技能檔案。清理重複技能前必須取得 GM 人工確認，並先移動至 `_archive/YYYY-MM-DD/` 確保隨時可還原。
2. **零幻覺誠實數據**：查無真實執行日誌時，使用次數一律老實標示「未知」，嚴禁拿檔案大小、行數或修改時間冒充使用頻率。

## 2. 跨平台與雙輸出串接機制
執行 `python skill-dashboard/scripts/build_dashboard.py`（純 Python `pathlib`，支援 Windows / macOS / Linux，零 Termux 依賴）時，同步產出兩份產物：
1. `skill-dashboard.html`：供電腦、平板離線沙盒與 4GB RAM 低規筆電開啟的單檔零依賴視覺面板，內建總數／自訂／系統統計、用途分類、四色健康燈號、重複技能比對、需 Key／付費標記，以及「☁️ 複製雲端呼叫」與「💻 複製終端呼叫」雙按鈕。
2. `ground-control/SKILL_INDEX.md`：供所有雲端 AI（AGY / Gemini / Claude / Codex）與本地小模型快速讀取的低 Token 唯讀技能總表。
