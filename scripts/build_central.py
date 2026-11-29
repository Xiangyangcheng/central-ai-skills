import os, shutil, json
from pathlib import Path

HOME = Path.home()
CENTRAL = HOME / ".central-skills"

SOURCES = {
    "hermes": HOME / ".hermes/skills",
    "agents": HOME / "my-knowledge-base/.agents/skills",
    "knowledge-base": HOME / "my-knowledge-base/skills",
    "copilot": HOME / "vault/copilot/skills",
    "vault": HOME / "vault/skills",
}

manifest = []

for src_name, src_root in SOURCES.items():
    if not src_root.exists():
        print(f"[跳過] 找不到來源: {src_root}")
        continue
    
    # 尋找所有包含 SKILL.md 的目錄，排除異常的雙層 .agents 巢狀
    skill_dirs = sorted({
        p.parent for p in src_root.rglob("SKILL.md")
        if ".agents/skills/.agents" not in str(p)
    })
    
    # 過濾掉位於其他 Skill 內部的子 Skill（例如 universal-examprep-skill/full/...）
    top_skills = []
    for d in skill_dirs:
        if not any(parent in top_skills for parent in d.parents):
            top_skills.append(d)

    for skill_dir in top_skills:
        rel_path = skill_dir.relative_to(src_root)
        dest_dir = CENTRAL / "sources" / src_name / rel_path
        if dest_dir.exists():
            shutil.rmtree(dest_dir)
        shutil.copytree(skill_dir, dest_dir, ignore=shutil.ignore_patterns(".git"))
        
        file_count = sum(1 for f in dest_dir.rglob("*") if f.is_file())
        total_bytes = sum(f.stat().st_size for f in dest_dir.rglob("*") if f.is_file())
        manifest.append({
            "source": src_name,
            "skill": str(rel_path),
            "files": file_count,
            "bytes": total_bytes
        })

with open(CENTRAL / "manifest/skills.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

print(f"✅ 整併完成！共收錄 {len(manifest)} 個頂層 Skill 套件至 {CENTRAL}")
