#!/usr/bin/env python3
import os
import sys
import json
import base64
import urllib.request
import urllib.error
from datetime import datetime

def load_api_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    env_path = os.path.expanduser("~/.hermes/.env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def generate_image(prompt, output_path, model="gemini-2.5-flash-image"):
    api_key = load_api_key()
    if not api_key:
        print("錯誤：找不到 GEMINI_API_KEY，請確認 ~/.hermes/.env 設定。", file=sys.stderr)
        sys.exit(1)

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"]
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"API 請求失敗 (HTTP {e.code}): {err_body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"連線異常: {e}", file=sys.stderr)
        sys.exit(1)

    for cand in result.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and "data" in inline:
                img_bytes = base64.b64decode(inline["data"])
                os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(img_bytes)
                print(f"圖片已成功儲存至：{output_path}")
                return

    print("API 回應中未包含圖片資料，請調整提示詞後重試。", file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 draw.py \"生圖提示詞\" [輸出路徑]")
        sys.exit(1)
    user_prompt = sys.argv[1]
    default_name = f"img_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    out_file = sys.argv[2] if len(sys.argv) >= 3 else os.path.join("03_Resources/attachments", default_name)
    generate_image(user_prompt, out_file)
