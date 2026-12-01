---
name: youtube-agent-builder
description: 賦予本機所有 AI 代理「聽懂逐字稿（耳朵）」與「看懂畫面時間軸（眼睛）」的 YouTube 影音解析能力，並將多支教學影片沉澱為專屬領域專家 Skill。
---

# YouTube 影音解析與專家孵化技能 (For All Local AIs)

## 1. 觸發時機
當使用者提供 YouTube 網址，要求「解析影片、提取逐字稿、分析畫面步驟」或「將多支教學影片轉化為專屬領域 Skill / Agent」時自動啟用。

## 2. 第一階段：裝上耳朵（提取逐字稿與關鍵知識）
- **優先使用輕量工具**：在 Termux 環境下嚴禁下載龐大影片檔。優先透過 `yt-dlp --skip-download --write-auto-sub --sub-lang zh-Hant,zh-Hans,en` 或現有 Transcript 工具提取字幕與時間軸。
- **產出結構**：將逐字稿壓縮為「核心結論、時間軸重點、關鍵步驟與專有名詞」。

## 3. 第二階段：裝上眼睛（串接 Gemini 多模態畫面解析）
- **多模態視覺解析**：當影片包含操作畫面、圖表或無字幕資訊時，調用本機環境變數中的 `GEMINI_API_KEY`（Google AI Studio 免費額度），透過 Gemini API 或 YT Analysis MCP 直接解析影片真實畫面與聲音時間軸。
- **跨工具設定位置**：確保本機 MCP 設定檔（如 `~/.claude.json` 或各 CLI 設定檔）已掛載 Gemini API 金鑰以支援影音分析。

## 4. 第三階段：造出專家 Agent（知識沉澱為新 Skill）
- **多片聚合**：當使用者餵入同一主題的多支教學影片（例如 3～10 支）時，綜合所有逐字稿與畫面操作細節，提煉出標準作業程序（SOP）與避坑指南。
- **自動產出新 Skill**：將提煉結果直接建立為新的標準 `SKILL.md` 資料夾，寫入 `~/central-ai-skills/<新專家名稱>/SKILL.md`，並同步更新進度與推送到 GitHub `central-ai-skills` 儲存庫，供全機所有 AI 讀取。
