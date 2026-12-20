#!/usr/bin/env bash
set -uo pipefail
if [[ -n "${1:-}" && -f "$1" ]]; then
  printf '=== 本機 APK SHA-256 ===\n'
  sha256sum -- "$1"
  exit 0
fi

python3 - <<'PY'
import json, urllib.request
api = "https://api.github.com/repos/Setups-Works/getfoss/releases/latest"
req = urllib.request.Request(api, headers={"User-Agent": "termux-getfoss-check"})
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print(f"Latest release: {data.get('tag_name')} ({data.get('published_at')})")
    print(f"Page: {data.get('html_url')}")
    apks = [a for a in data.get("assets", []) if str(a.get("name", "")).lower().endswith(".apk")]
    if not apks:
        print("（此 Release 未附帶 .apk 檔，請改開網頁版 https://getfoss.space）")
    for a in apks:
        print(f"- {a.get('name')} | size={a.get('size')} | digest={a.get('digest') or '未提供'}")
        print(f"  {a.get('browser_download_url')}")
except Exception as e:
    print(f"[警告] GitHub API 查詢失敗：{e}")
    print("請改開：https://github.com/Setups-Works/getfoss/releases/latest")
PY
if command -v termux-open-url >/dev/null 2>&1; then
  read -r -p "開啟 https://getfoss.space 瀏覽目錄？(Y/N): " o
  [[ "$o" == "Y" || "$o" == "y" ]] && termux-open-url "https://getfoss.space"
fi
