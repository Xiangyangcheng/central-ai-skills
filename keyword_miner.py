import os
import re
from collections import Counter

repo_dir = os.path.expanduser("~/central-ai-skills")
mem_dir = os.path.join(repo_dir, "memory")
stats_file = os.path.join(mem_dir, "KEYWORD_STATS.md")

project_rules = {
    "ai-automation": ["termux", "agy", "antigravity", "obsidian", "github", "hermes", "claude", "gemini", "腳本", "同步", "mcp", "skill"],
    "ipas-ipmvp": ["gas", "ipas", "ipmvp", "題庫", "錯題", "考題", "康軒", "排程", "csv", "測驗", "綠領"],
    "esg-report": ["esg", "永續", "報告書", "gri", "sasb", "tcfd", "tnfd", "ifrs", "碳盤查", "法規", "iso", "能源"]
}

corpus = ""
for root, _, files in os.walk(mem_dir):
    if "backups" in root:
        continue
    for file in files:
        if file.endswith(".md") and file not in ["INDEX.md", "KEYWORD_STATS.md", "RULES.md"]:
            with open(os.path.join(root, file), "r", encoding="utf-8", errors="ignore") as f:
                corpus += "\n" + f.read()

tokens = re.findall(r'[A-Za-z0-9_-]{3,}|[\u4e00-\u9fa5]{3,4}', corpus)
counter = Counter(t.lower() if t.isascii() else t for t in tokens)

with open(stats_file, "w", encoding="utf-8") as f:
    f.write("# 對話與專案高頻關鍵字自動統計表\n")
    for proj, base_kw in project_rules.items():
        matched = {kw: counter.get(kw.lower(), 0) for kw in base_kw}
        sorted_kw = sorted(matched.items(), key=lambda x: x[1], reverse=True)
        kw_str = ", ".join([f"{k}({v})" for k, v in sorted_kw if v > 0] or [f"{k}(0)" for k in base_kw[:5]])
        f.write(f"- **{proj}**: {kw_str}\n")

    f.write("\n## 新發現高頻潛在關鍵字 (Top 10)\n")
    known = set(k.lower() for v in project_rules.values() for k in v)
    stopwords = {"專屬執行", "工作清單", "接續執行", "相關自動", "化與資料", "整理任務", "最新執行", "進度與已", "已知結論", "專案狀態", "已建立獨", "立隔離記", "僅在觸發", "對應關鍵"}
    emerging = [(k, v) for k, v in counter.most_common(40) if k not in known and k not in stopwords and not k.isdigit()][:10]
    for k, v in emerging:
        f.write(f"- `{k}`: 出現 {v} 次\n")
