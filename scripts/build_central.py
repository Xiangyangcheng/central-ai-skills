#!/usr/bin/env python3
"""
Central AI Skills Manifest Builder (Symlink SSOT Aware)
- Detects ~/.gemini/skills, ~/.claude/skills, ~/.codex/skills, ~/.agents/skills symlinks
  pointing to ~/central-ai-skills/skills and merges them cleanly with cross-sync metadata.
- Updates manifest/skills.json and INDEX.md without creating duplicate entries.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

HOME = Path.home()
CENTRAL = Path(__file__).resolve().parents[1]
REPO_USER = "Xiangyangcheng"
REPO_NAME = "central-ai-skills"

AGENT_SYMLINK_DIRS = [
    ("Gemini", HOME / ".gemini" / "skills"),
    ("Claude", HOME / ".claude" / "skills"),
    ("Codex", HOME / ".codex" / "skills"),
    ("Agents", HOME / ".agents" / "skills"),
]

# 優先順序：越前面的來源在同名去重時優先保留（已軟連結至中央庫者自動跳過）
SOURCES = [
    ("hermes", HOME / ".hermes/skills"),
    ("agents", HOME / "my-knowledge-base/.agents/skills"),
    ("copilot", HOME / "vault/copilot/skills"),
    ("vault", HOME / "vault/skills"),
    ("knowledge-base", HOME / "my-knowledge-base/skills"),
]

sources_dir = CENTRAL / "sources"
unified_dir = CENTRAL / "skills"
unified_resolved = unified_dir.resolve()
central_resolved = CENTRAL.resolve()


def points_to_central(p: Path) -> bool:
    if not p.exists() and not p.is_symlink():
        return False
    try:
        res = p.resolve()
        return res == unified_resolved or res == central_resolved or central_resolved in res.parents
    except OSError:
        return False


# 1. 偵測已整合為符號連結共用 ~/central-ai-skills/skills 的跨端代理
shared_agents = []
for agent_name, link_path in AGENT_SYMLINK_DIRS:
    if link_path.is_symlink() and points_to_central(link_path):
        shared_agents.append(agent_name)
        print(f"🔗 [SSOT 跨端同步] {agent_name} ({link_path}) 已指向 ~/central-ai-skills/skills，自動合併去重")

cross_sync_label = (
    f"🔗 跨端同步（{' / '.join(shared_agents)} 共用）"
    if shared_agents
    else ""
)

# 2. 僅針對尚未軟連結的外部來源進行增量同步
active_sources = []
for src_name, src_root in SOURCES:
    if src_root.is_symlink() and points_to_central(src_root):
        print(f"🔗 [已連結] {src_name} ({src_root}) 已直接指向中央庫，跳過重複複製")
    elif src_root.exists():
        active_sources.append((src_name, src_root))

for src_name, src_root in active_sources:
    skill_dirs = sorted(
        {
            p.parent
            for p in src_root.rglob("SKILL.md")
            if ".agents/skills/.agents" not in str(p)
        }
    )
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

        dest_uni = unified_dir / skill_name
        if dest_uni.exists():
            shutil.rmtree(dest_uni)
        shutil.copytree(skill_dir, dest_uni, ignore=shutil.ignore_patterns(".git"))


def extract_desc(skill_md_path: Path) -> str:
    try:
        text = skill_md_path.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'description:\s*["\']?(.*?)["\']?\n', text)
        if m and m.group(1).strip() not in {"", ">", ">-", "|", "|-"}:
            return m.group(1).strip()
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith(("#", "---", "name:", "description:")):
                return line[:120]
    except Exception:
        pass
    return "No description provided."


# 3. 掃描中央庫（根目錄技能 + skills/ 統一目錄）並按物理路徑去重
manifest = []
seen_resolved = set()


def add_skill(skill_dir: Path, rel_folder: str, under_unified: bool) -> None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_dir.is_dir() or not skill_md.exists():
        return
    res = skill_dir.resolve()
    if res in seen_resolved:
        return
    seen_resolved.add(res)
    file_count = sum(1 for f in skill_dir.rglob("*") if f.is_file())
    desc = extract_desc(skill_md)
    manifest.append(
        {
            "name": skill_dir.name,
            "files": file_count,
            "description": desc,
            "raw_url": f"https://raw.githubusercontent.com/{REPO_USER}/{REPO_NAME}/main/{rel_folder}/SKILL.md",
            "in_cloud": True,
            "in_local": bool(shared_agents) if under_unified else False,
            "shared_agents": list(shared_agents) if under_unified else [],
            "cross_sync_label": cross_sync_label if under_unified else "",
        }
    )


for root_item in sorted(CENTRAL.iterdir(), key=lambda p: p.name.lower()):
    if root_item.name.startswith(".") or root_item.name in {"skills", "ground-control", "_archive", "sources", "scripts"}:
        continue
    if (root_item / "SKILL.md").exists():
        add_skill(root_item, root_item.name, under_unified=False)

if unified_dir.is_dir():
    for skill_dir in sorted(unified_dir.iterdir(), key=lambda p: p.name.lower()):
        add_skill(skill_dir, f"skills/{skill_dir.name}", under_unified=True)

manifest_path = CENTRAL / "manifest" / "skills.json"
manifest_path.parent.mkdir(parents=True, exist_ok=True)
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

index_lines = [
    f"# Central AI Skills Index ({len(manifest)} Active Skills)",
    "",
    f"本倉庫為統一 AI 技能庫（SSOT）。{cross_sync_label or '所有 AI 代理可直接透過 Raw URL 讀取對應 SKILL.md 規範。'}",
    "",
    "| Skill 名稱 | 跨端同步狀態 | 檔案數 | 功能摘要 | 統一讀取路徑 |",
    "| :--- | :--- | :---: | :--- | :--- |",
]
for item in manifest:
    safe_desc = item["description"].replace("|", "\\|")
    sync_col = item["cross_sync_label"] or "☁️ 雲端可用"
    rel_p = item["raw_url"].split("/main/", 1)[-1]
    index_lines.append(
        f"| `{item['name']}` | {sync_col} | {item['files']} | {safe_desc} | `{rel_p}` |"
    )

(CENTRAL / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
print(f"✅ 中央庫清單已更新！目前統一技能庫共 {len(manifest)} 個去重後 Skill（{cross_sync_label or '單機模式'}）。")
