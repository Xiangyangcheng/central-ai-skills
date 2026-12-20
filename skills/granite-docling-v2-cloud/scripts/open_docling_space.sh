#!/usr/bin/env bash
set -uo pipefail
URL="https://huggingface.co/spaces/ibm-granite/granite-docling-v2-playground"
read -r -p "確認待轉檔 PDF/圖片「不含客戶、個資與檢測原件」？(Y/N): " ok
if [[ "$ok" != "Y" && "$ok" != "y" ]]; then
  printf '[阻斷] 依 GUARDRAILS.md 禁止將敏感原件送往公開 Space。\n'
  exit 3
fi
if command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "$URL"
else
  printf '請用瀏覽器開啟：%s\n' "$URL"
fi
