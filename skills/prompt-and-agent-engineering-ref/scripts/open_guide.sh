#!/usr/bin/env bash
set -uo pipefail
URL="https://o2eg.github.io/prompt-and-agent-engineering/"
if command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "$URL"
else
  printf '請用瀏覽器開啟：%s\n' "$URL"
fi
