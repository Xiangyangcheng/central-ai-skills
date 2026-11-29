import os, shutil, json, re
from pathlib import Path

HOME = Path.home()
CENTRAL = HOME / ".central-skills"
REPO_USER = "Xiangyangcheng"
REPO_NAME = "central-ai-skills"

# 優先順序：越前面的來源在同名去重時優先保留（hermes > agents > copilot > vault > knowledge-base）
SOURCES = [
    ("hermes", HOME / ".hermes/skills"),
    ("agents", HOME / "my-knowledge-base/.agents/skills"),
    ("copilot", HOME / "vault/copilot/skills"),
    ("vault", HOME / "vault/skills"),
    ("knowledge-base", HOME / "my-knowledge-base/skills"),
]

sources_dir = CENTRAL / "sources"
unified_dir = CENTRAL / "skills"

# 清空舊的統一目錄以確保與本機完全同步
if unified_dir.exists():
    shutil.rmtree(unified_dir)
unified_dir.mkdir(parents=True, exist_ok=True)

manifest = []
seen_skills = {}

def extract_desc(skill_md_path):
    try:
        text = skill_md_path.read_text(encoding="utf-8", errors="ignore")
        # 嘗試抓取 YAML frontmatter 的 description
        m = re.search(r'description:\s*["\']?(.*?)["\']?\n', text)
        if m and m.group(1).strip():
            return m.group(1).strip()
        # 否則抓取第一個非標題的實質段落
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith(("#", "---", "name:", "description:")):
                return line[:120]
    except Exception:
        pass
    return "No description provided."

for src_name, src_root in SOURCES:
    if not src_root.exists():
        continue
    
    skill_dirs = sorted({
        p.parent for p in src_root.rglob("SKILL.md")
        if ".agents/skills/.agents" not in str(p)
    })
    
    top_skills = []
    for d in skill_dirs:
        if not any(parent in top_skills for parent in d.parents):
            top_skills.append(d)

    for skill_dir in top_skills:
        rel_path = skill_dir.relative_to(src_root)
        skill_name = skill_dir.name
        
        # 1. 保留原始分類備份至 sources/
        dest_src = sources_dir / src_name / rel_path
        if dest_src.exists():
            shutil.rmtree(dest_src)
        shutil.copytree(skill_dir, dest_src, ignore=shutil.ignore_patterns(".git"))
        
        # 2. 寫入統一讀取區 skills/<skill_name>（自動去重）
        is_duplicate = skill_name in seen_skills
        if not is_duplicate:
            dest_uni = unified_dir / skill_name
            shutil.copytree(skill_dir, dest_uni, ignore=shutil.ignore_patterns(".git"))
            seen_skills[skill_name] = src_name

        file_count = sum(1 for f in dest_src.rglob("*") if f.is_file())
        desc = extract_desc(dest_src / "SKILL.md")
        raw_url = f"https://raw.githubusercontent.com/{REPO_USER}/{REPO_NAME}/main/skills/{skill_name}/SKILL.md"
        
        manifest.append({
            "name": skill_name,
            "source": src_name,
            "original_path": str(rel_path),
            "deduplicated_into_unified": not is_duplicate,
            "files": file_count,
            "description": desc,
            "raw_url": raw_url
        })

# 輸出 JSON 清單
with open(CENTRAL / "manifest/skills.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

# 生成供所有 AI 讀取的總目錄 INDEX.md
unique_items = [m for m in manifest if m["deduplicated_into_unified"]]
index_lines = [
    f"# Central AI Skills Index ({len(unique_items)} Active Skills)",
    "",
    "本倉庫為統一 AI 技能庫。所有 AI 代理或模型可直接透過下方 Raw URL 讀取對應的 `SKILL.md` 規範。",
    "",
    "| Skill 名稱 | 來源分類 | 檔案數 | 功能摘要 | 統一讀取路徑 |",
    "| :--- | :--- | :---: | :--- | :--- |"
]
for item in sorted(unique_items, key=lambda x: x["name"]):
    safe_desc = item["description"].replace("|", "\\|")
    index_lines.append(
        f"| `{item['name']}` | {item['source']} | {item['files']} | {safe_desc} | `skills/{item['name']}/SKILL.md` |"
    )

(CENTRAL / "INDEX.md").write_text("\n".join(index_lines), encoding="utf-8")
print(f"✅ 整合完成！原始收錄 {len(manifest)} 個，去重後統一可用 Skill 共 {len(unique_items)} 個。")
