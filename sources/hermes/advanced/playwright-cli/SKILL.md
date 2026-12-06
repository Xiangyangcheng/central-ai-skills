---
name: playwright-cli
description: 使用低 Token 消耗的 playwright-cli 指令進行網頁點擊、表單填寫與截圖測試；在 Android/Termux 環境下優先使用現有瀏覽器或遠端除錯埠，避免下載肥大核心。
---
# Playwright CLI 網頁自動化技能
1. 優先透過簡潔的 CLI 指令（如 open、click、fill、screenshot）操作網頁，節省上下文空間。
2. 在手機 Termux 環境中，若無本地 Chromium 核心，主動改用 Python requests/BeautifulSoup 或引導使用者透過遠端偵錯連線操作，嚴禁盲目執行佔用數百 MB 空間的瀏覽器下載指令。
