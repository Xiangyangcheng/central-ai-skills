#!/usr/bin/env bash
set -uo pipefail
URL="https://huggingface.co/spaces/baidu/Unlimited-SVG"
read -r -p "確認上傳圖片「不含客戶機密與個資」？(Y/N): " ok
if [[ "$ok" != "Y" && "$ok" != "y" ]]; then
  printf '[阻斷] 依 GUARDRAILS.md 禁止將敏感圖檔送往公開 Space。\n'
  exit 3
fi
if command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "$URL"
else
  printf '請用瀏覽器開啟：%s\n' "$URL"
fi
