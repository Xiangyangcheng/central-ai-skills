import os
import re

skill_dir = os.path.expanduser("~/central-ai-skills/skills")
danger_patterns = [
    r"rm\s+-rf\s+/",
    r"curl\s+.*\|\s*(bash|sh)",
    r"wget\s+.*\|\s*(bash|sh)",
    r"base64\s+-d.*\|\s*(bash|sh)",
    r"eval\s+\$\(curl",
    r"chmod\s+777\s+/",
    r":\(\)\{\s*:\|:&\s*\};:"
]

flagged = []
for root, _, files in os.walk(skill_dir):
    for file in files:
        if file.endswith(".md") or file.endswith(".sh"):
            path = os.path.join(root, file)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            for pat in danger_patterns:
                if re.search(pat, content, re.IGNORECASE):
                    flagged.append((path, pat))
                    break

print("=== Skill 安全掃描報告 (紅燈檢測) ===")
if not flagged:
    print("✅ 全數通過！未發現包含高風險遠端執行或破壞性指令的紅燈 Skill。")
else:
    for path, pat in flagged:
        print(f"🚨 發現紅燈風險檔案: {path} (命中規則: {pat})")
        os.remove(path)
        print(f"🗑️ 已自動移除該危險檔案以保護系統安全。")
