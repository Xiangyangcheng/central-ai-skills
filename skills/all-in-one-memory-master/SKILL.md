---
name: all-in-one-memory-master
description: 全生態繁體中文記憶總控技能。強制執行長文軌跡壓縮、關鍵字按需載入專案記憶、Grep 優先防重複搜尋，以及任務後自動去重同步。
---

# 全生態記憶總控執行鐵律 (All-In-One Memory Master)

## 1. 漸進式關鍵字觸發 (防重複讀取)
- 啟動時僅讀取 `memory/INDEX.md` 與 `memory/RULES.md`，嚴禁一次性讀取所有歷史檔案。
- 偵測對話關鍵字並僅載入對應專屬專案資料夾：
  - `termux`、`AGY`、`AntiGravity`、`obsidian`、`github`、`hermes` -> 僅讀取 `memory/projects/ai-automation/`
  - `GAS`、`iPAS`、`IPMVP`、`題庫`、`康軒`、`CSV` -> 僅讀取 `memory/projects/ipas-ipmvp/`
  - `ESG`、`永續`、`報告書`、`GRI`、`SASB`、`TCFD`、`TNFD`、`IFRS` -> 僅讀取 `memory/projects/esg-report/`

## 2. Grep 優先檢索協定 (防重複搜尋)
- 執行任何外部網路搜尋或全庫掃描前，必須先比對 `memory/KNOWLEDGE_INDEX.md` 與對應專案的 `PROGRESS.md`。
- 凡是已有定案結論、指令參數或法規數據，直接套用並標註「沿用記憶庫結論」，嚴禁重複搜尋。

## 3. 軌跡保留型長文壓縮 (防失憶省空間)
- 面對萬字長文或長對話時，一律壓縮為 10 行以內的結構化快照，僅保留三項核心：
  1. **定案產出**：最終確認的指令、設定值或檔案路徑。
  2. **目前斷點**：尚未解決的錯誤或下一個具體執行動作。
  3. **排除清單**：已驗證無效的做法（避免重蹈覆轍）。

## 4. 任務收尾雙向同步與碎片清理
- 每次任務結束前，必須更新對應專案的 `TASKS.md` 勾選狀態，並將精簡快照覆寫進 `PROGRESS.md`。
- 自動剔除重複行與過時暫存，確保平板儲存空間維持最佳狀態。
