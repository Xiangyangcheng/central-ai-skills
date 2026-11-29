import os, shutil, json, re
from pathlib import Path

HOME = Path.home()
CENTRAL = HOME / ".central-skills"
REPO_USER = "Xiangyangcheng"
REPO_NAME = "central-ai-skills"

# 優先順序：越前面的來源在同名去重時優先保留
SOURCES = [
    ("hermes", HOME / ".hermes/skills"),
    ("agents", HOME / "my-knowledge-base/.agents/skills"),
    ("copilot", HOME / "vault/copilot/skills"),
    ("vault", HOME / "vault/skills"),
    ("knowledge-base", HOME / "my-knowledge-base/skills"),
]

sources_dir = CENTRAL / "sources"
unified_dir = CENTRAL / "skills"

# 檢查有哪些來源已轉為軟連結（代表它們已直接讀寫 unified_dir）
active_sources = []
for src_name, src_root in SOURCES:
    if src_root.is_symlink():
        print(f"🔗 [已連結] {src_name} ({src_root}) 已直接指向中央庫，跳過重複複製")
    elif src_root.exists():
        active_sources.append((src_name, src_root))

# 僅針對尚未軟連結的外部來源（如 copilot, vault, knowledge-base）進行增量更新
for src_name, src_root in active_sources:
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
        
        dest_src = sources_dir / src_name / rel_path
        if dest_src.exists():
            shutil.rmtree(dest_src)
        shutil.copytree(skill_dir, dest_src, ignore=shutil.ignore_patterns(".git"))
        
        # 同步更新至統一讀取區
        dest_uni = unified_dir / skill_name
        if dest_uni.exists():
            shutil.rmtree(dest_uni)
        shutil.copytree(skill_dir, dest_uni, ignore=shutil.ignore_patterns(".git"))

# 重新掃描 unified_dir 產出最新 manifest 與 INDEX.md
def extract_desc(skill_md_path):
    try:
        text = skill_md_path.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'description:\s*["\']?(.*?)["\']?\n', text)
        if m and m.group(1).strip():
            return m.group(1).strip()
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith(("#", "---", "name:", "description:")):
                return line[:120]
    except Exception:
        pass
    return "No description provided."

manifest = []
for skill_dir in sorted(unified_dir.iterdir()):
    skill_md = skill_dir / "SKILL.md"
    if skill_dir.is_dir() and skill_md.exists():
        file_count = sum(1 for f in skill_dir.rglob("*") if f.is_file())
        desc = extract_desc(skill_md)
        manifest.append({
            "name": skill_dir.name,
            "files": file_count,
            "description": desc,
            "raw_url": f"https://raw.githubusercontent.com/{REPO_USER}/{REPO_NAME}/main/skills/{skill_dir.name}/SKILL.md"
        })

with open(CENTRAL / "manifest/skills.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

index_lines = [
    f"# Central AI Skills Index ({len(manifest)} Active Skills)",
    "",
    "本倉庫為統一 AI 技能庫。所有 AI 代理或模型可直接透過下方 Raw URL 讀取對應的 `SKILL.md` 規範。",
    "",
    "| Skill 名稱 | 檔案數 | 功能摘要 | 統一讀取路徑 |",
    "| :--- | :---: | :--- | :--- |"
]
for item in manifest:
    safe_desc = item["description"].replace("|", "\\|")
    index_lines.append(
        f"| `{item['name']}` | {item['files']} | {safe_desc} | `skills/{item['name']}/SKILL.md` |"
    )

(CENTRAL / "INDEX.md").write_text("\n".join(index_lines), encoding="utf-8")
print(f"✅ 中央庫索引已更新！目前統一技能庫共 {len(manifest)} 個可用 Skill。")
