---
name: termux-disk-cleaner
description: Android 平板 Termux 專屬硬體空間清理與瘦身專家。執行「先掃描確認、再安全清理」流程，釋放套件快取、AI 開發殘留與大型暫存檔。
---

# Termux 硬體空間清理標準作業程序

當使用者要求「清理空間」、「釋放平板容量」或「檢查硬體空間」時，請嚴格執行以下三個步驟：

## 第一步：無損空間診斷（唯讀掃描）
執行以下指令檢查目前剩餘空間與佔用元兇，嚴禁在未確認前刪除任何檔案：
1. 執行 `df -h $HOME` 顯示目前可用空間與使用率。
2. 執行 `du -sh ~/.cache ~/.npm ~/.local/share/uv ~/.hermes/logs ~/.* 2>/dev/null | sort -hr | head -n 10` 列出前 10 大佔用空間的隱藏資料夾。
3. 執行 `find $HOME -type f -size +50M 2>/dev/null` 找出超過 50MB 的大型單一檔案（特別留意殘留的本地模型檔或壓縮檔）。

## 第二步：先問後答確認清單
將掃描結果整理成白話清單，明確列出預計清理的項目與可釋放容量，並詢問使用者：「是否執行以下安全清理？（請回覆 是 / 否）」：
- **安全自動清理項目（不影響任何設定與筆記）**：
  1. Termux 系統與 APT 安裝包快取（`pkg clean` / `apt autoremove`）
  2. Python 套件快取（`pip cache purge`、`uv cache clean`）
  3. Node.js 套件快取（`npm cache clean --force`）
  4. 超過 7 天的 AI Agent 舊對話紀錄與暫存日誌
  5. Git 倉庫無用歷史物件壓縮（`git gc --prune=now`）
- **需人工確認項目（若掃描到超過 50MB 的大型檔案或舊模型，僅列出路徑由使用者決定，絕不自動刪除）**。

## 第三步：執行安全清理與釋放報告
獲得使用者回覆「是」之後，依序執行清理指令，並再次執行 `df -h $HOME` 輸出「清理前 vs 清理後」的空間釋放對比結果。
