---
name: granite-docling-v2-cloud
description: 透過 IBM 官方 Granite Docling V2 Playground HF Space（雲端 ZeroGPU）將非敏感的 iPAS/IPMVP/法規掃描 PDF 轉為 Markdown 存入 my-knowledge-base/raw/。禁止本機跑 2B 模型，禁止上傳客戶與檢測原件。
---

# Granite Docling V2（雲端版）

- 官方 Space：https://huggingface.co/spaces/ibm-granite/granite-docling-v2-playground
- Agent API 說明：https://huggingface.co/spaces/ibm-granite/granite-docling-v2-playground/agents.md
- 模型頁：https://huggingface.co/ibm-granite/granite-docling-v2-2b（8-bit 約需 4 GB，禁止在 4 GB 筆電或 Termux 本機推論）

## 鐵律
1. 僅處理公開／已脫敏教材、法規、講義掃描檔；**含客戶名單、個資、檢測原件或內部專案資料一律禁止上傳公開 Space**。
2. 轉換後輸出 Markdown 存進 `my-knowledge-base/raw/notes/`，後續由 `$wiki-ingest-single-source` 單一來源攝取。
3. 啟動：`bash scripts/open_docling_space.sh`
