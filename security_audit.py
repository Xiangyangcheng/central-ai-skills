import os
import re
import sys
from pathlib import Path

skill_dir = Path(__file__).resolve().parent / "skills"
danger_patterns = [
    r"rm\s+-rf\s+/",
    r"curl\s+.*\|\s*(bash|sh)",
    r"wget\s+.*\|\s*(bash|sh)",
    r"base64\s+-d.*\|\s*(bash|sh)",
    r"eval\s+\$\(curl",
    r"chmod\s+777\s+/",
    r":\(\)\{\s*:\|:&\s*\};:"
]

DOC_PROHIBITION_HINTS = ("嚴禁", "禁止", "不得", "re.compile(")

flagged = []
for root, _, files in os.walk(skill_dir):
    for file in files:
        if file.endswith(".md") or file.endswith(".sh"):
            path = os.path.join(root, file)
            is_doc = file.endswith(".md")
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                for lineno, line in enumerate(f, start=1):
                    if is_doc and any(h in line for h in DOC_PROHIBITION_HINTS):
                        continue
                    matched = False
                    for pat in danger_patterns:
                        if re.search(pat, line, re.IGNORECASE):
                            flagged.append((path, lineno, pat))
                            matched = True
                            break
                    if matched:
                        break

print("=== Skill 安全掃描報告 (唯讀紅燈檢測) ===")
if not flagged:
    print("✅ 全數通過！未發現包含高風險遠端執行或破壞性指令的紅燈 Skill。")
    sys.exit(0)
else:
    for path, lineno, pat in flagged:
        print(f"🚨 發現紅燈風險檔案: {path}:{lineno} (命中規則: {pat})")
    print("⚠️ 本工具為唯讀模式（不自動刪檔）；請人工複核上述檔案，或執行 skill-dashboard/scripts/audit_skills_security.py 進行完整掃描。")
    sys.exit(1)
