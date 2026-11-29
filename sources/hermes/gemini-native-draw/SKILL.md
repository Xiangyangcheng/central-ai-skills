---
name: gemini-native-draw
description: 使用純 Python 標準庫呼叫 Google Gemini 原生生圖 API，產出 PNG 圖片並存入 Obsidian 附件夾。
---

# 零依賴原生 Gemini 生圖技能

當使用者要求「用 gemini-native-draw 畫圖」或「生成 PNG 示意圖」時，請使用終端機工具執行以下指令，將圖片存放在 `03_Resources/attachments/` 目錄下：

```bash
python3 ~/.hermes/skills/gemini-native-draw/scripts/draw.py "<具體視覺描述提示詞>" "03_Resources/attachments/<檔案名稱>.png"
```

生成完成後，請在回覆中附上 Obsidian 圖片嵌入語法：`![[<檔案名稱>.png]]`。
