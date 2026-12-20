#!/usr/bin/env python3
"""
Omni-AI Skill Dashboard Builder (Symlink SSOT / GitHub Pages Dual-Sync / MIT / Zero-Dependency / Cross-Platform)
- Strictly Read-Only scanning across Windows, macOS, and Linux via pathlib.
- Symlink SSOT Deduplication:
  When local skill roots (~/.gemini/skills, ~/.claude/skills, ~/.codex/skills, ~/.agents/skills, etc.)
  or individual skill items symlink to ~/central-ai-skills/skills (or inside central-ai-skills),
  they are merged into a SINGLE card tagged `🔗 跨端同步（Gemini / Claude / Codex / Agents 共用）`
  with ZERO duplicate cards and ZERO false `🟠 疑似重複` warnings.
- Privacy protection: automatically masks local home directory / username paths as `~/...`.
- Zero hallucination: usage_count is always "未知" when no real execution log exists.
- Zero external asset loading: all CSS & JS inline, no external CDN/fonts/frameworks.
- Outputs:
  1. <repo>/index.html                     (GitHub Pages single-page portal)
  2. <repo>/skill-dashboard.html           (Identical local/offline sandbox copy)
  3. <repo>/ground-control/SKILL_INDEX.md  (Low-token shared index)
  4. <repo>/manifest/skills.json           (Unified machine-readable skills manifest)
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_DIR = Path(__file__).resolve().parents[2]
RAW_BASE_URL = "https://raw.githubusercontent.com/Xiangyangcheng/central-ai-skills/main"

EXCLUDED_DIRS = {
    "ground-control",
    "_archive",
    "logs",
    "scripts",
    "node_modules",
    "__pycache__",
    ".git",
    ".antigravity",
    ".github",
}

NON_SKILL_HELPER_DIRS = {
    "assets",
    "batches",
    "data",
    "docs",
    "manifest",
    "memory",
    "rules",
    "schema",
    "sources",
    "templates",
    "workflows",
}

PAID_STRICT_RE = re.compile(
    r"requires\s+an?\s+active\s+copilot\s+plus"
    r"|license:\s*copilot\s+plus"
    r"|paid\s+per\s+image"
    r"|paid\s+subscription"
    r"|billing\s+account\s+required"
    r"|api\.openai\.com"
    r"|l4\s+gpu"
    r"|強制付費|付費訂閱|商用訂閱",
    re.IGNORECASE,
)

KEY_STRICT_RE = re.compile(
    r"\b(?:api_key|apikey|openai_key|gemini_api_key|bearer\s+<|oauth)\b|需配\s*key|需要\s*api\s*key",
    re.IGNORECASE,
)

CATEGORY_KEYWORDS = {
    "系統稽核": ["audit", "patrol", "check", "health", "dashboard", "健檢", "稽核", "巡檢", "面板", "整理", "organizer"],
    "程式開發": ["code", "script", "git", "html", "apps", "ground", "archify", "架構", "svg", "程式", "開發", "部署", "逆向", "reverse"],
    "搜尋檢索": ["search", "web", "fetch", "collector", "reg", "搜尋", "爬蟲", "法規", "檢索"],
    "教育測驗": ["exam", "quiz", "flashcard", "edu", "ipas", "ipmvp", "題庫", "教材", "學習", "測驗"],
    "影音多媒體": ["video", "youtube", "audio", "comfyui", "image", "3d", "影片", "圖像", "影音"],
}

USER_PATH_PATTERNS = [
    re.compile(r"/data/data/com\.termux/files/home(?=/|$)", re.IGNORECASE),
    re.compile(r"/Users/[^/\\]+(?=[/\\]|$)"),
    re.compile(r"/home/[^/\\]+(?=[/\\]|$)"),
    re.compile(r"[A-Za-z]:\\Users\\[^\\]+(?=\\|$)", re.IGNORECASE),
    re.compile(r"[A-Za-z]:/Users/[^/]+(?=/|$)", re.IGNORECASE),
]


def mask_local_path(path: Path) -> str:
    """Mask local home directory and OS username WITHOUT leaking personal paths."""
    raw = path.as_posix()
    home_posix = Path.home().as_posix().rstrip("/")
    if home_posix and raw.startswith(home_posix):
        return "~" + raw[len(home_posix):]
    for pat in USER_PATH_PATTERNS:
        raw = pat.sub("~", raw)
    return raw.replace("\\", "/")


def sanitize_text_privacy(text: str) -> str:
    """Mask any leaked home directory paths inside descriptions."""
    out = text
    home_posix = Path.home().as_posix().rstrip("/")
    if home_posix:
        out = out.replace(home_posix, "~")
    for pat in USER_PATH_PATTERNS:
        out = pat.sub("~", out)
    return out


def safe_resolve(path: Path) -> Path:
    """Resolve symlinks and ancestor links reliably via os.path.realpath."""
    try:
        return Path(os.path.realpath(str(path)))
    except OSError:
        return path


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def get_scan_targets(repo_dir: Path) -> Tuple[List[Tuple[str, Path, bool]], List[Tuple[str, str, Path]]]:
    """
    Returns:
      - cloud_repo_dirs: (label, path, is_repo_root)
      - local_dirs: (agent_short_name, origin_label, path)
    """
    home = Path.home()
    cloud_repo_dirs: List[Tuple[str, Path, bool]] = [
        ("雲端倉庫 (Central)", repo_dir, True),
    ]
    nested_central_skills = repo_dir / "skills"
    if nested_central_skills.exists() and nested_central_skills.is_dir():
        cloud_repo_dirs.append(("雲端倉庫 (Central/skills)", nested_central_skills, False))

    local_dirs: List[Tuple[str, str, Path]] = [
        ("Gemini", "本機技能 (Gemini)", home / ".gemini" / "skills"),
        ("Claude", "本機技能 (Claude)", home / ".claude" / "skills"),
        ("Codex", "本機技能 (Codex)", home / ".codex" / "skills"),
        ("Agents", "本機技能 (Agents)", home / ".agents" / "skills"),
        ("Muse", "本機技能 (Muse)", home / ".muse" / "skills"),
        ("Antigravity", "本機技能 (Antigravity)", home / ".antigravity" / "skills"),
    ]
    return cloud_repo_dirs, local_dirs


def classify_skill(text: str) -> str:
    low = text.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(k in low for k in kws):
            return cat
    return "其他工具"


def extract_description(raw_text: str) -> str:
    default_desc = "尚無中文簡介（建議補充 description 欄位）"
    if not raw_text.strip():
        return default_desc

    in_frontmatter = False
    lines = raw_text.splitlines()
    for idx, line in enumerate(lines):
        s = line.strip()
        if idx == 0 and s == "---":
            in_frontmatter = True
            continue
        if in_frontmatter and s == "---":
            in_frontmatter = False
            continue
        if s.lower().startswith("description:"):
            val = s.split(":", 1)[1].strip().strip("\"'")
            if val and val not in {">", ">-", "|", "|-"}:
                return sanitize_text_privacy(val)[:120]
            if val in {">", ">-", "|", "|-"}:
                block_parts = []
                for next_ln in lines[idx + 1 :]:
                    if next_ln.startswith(" ") or next_ln.startswith("\t"):
                        block_parts.append(next_ln.strip())
                    else:
                        break
                joined = " ".join(block_parts).strip()
                if joined:
                    return sanitize_text_privacy(joined)[:120]

    for line in lines:
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith(">"):
            continue
        if ":" in s and s.split(":", 1)[0].strip().lower() in {"name", "license", "version", "author", "priority"}:
            continue
        if len(s) > 8:
            return sanitize_text_privacy(s)[:100]
    return default_desc


def build_cloud_prompt(repo_rel_folder: str) -> str:
    return (
        f"請先讀取 {RAW_BASE_URL}/{repo_rel_folder}/SKILL.md "
        f"的完整技能規範與鐵律，確認載入後，使用此技能協助我執行以下任務："
    )


def format_cross_sync_label(shared_agents: List[str]) -> str:
    if not shared_agents:
        return ""
    return f"🔗 跨端共用（{' / '.join(shared_agents)}）"


def scan_skills(repo_dir: Path = REPO_DIR) -> Tuple[List[Dict[str, object]], List[str]]:
    """
    Read-only scan of cloud repo skills and local system skill directories.
    Returns (skills, ssot_linked_agents).
    """
    skills: List[Dict[str, object]] = []
    by_norm_cloud: Dict[str, Dict[str, object]] = {}
    by_resolved_path: Dict[Path, Dict[str, object]] = {}
    seen_all_physical: Dict[str, Tuple[str, Path]] = {}

    repo_resolved = safe_resolve(repo_dir)
    central_skills_resolved = safe_resolve(repo_dir / "skills")
    cloud_repo_dirs, local_dirs = get_scan_targets(repo_dir)

    def inspect_entry(
        origin_label: str,
        item: Path,
        in_cloud: bool,
        in_local: bool,
        is_repo_root: bool,
    ) -> Dict[str, object]:
        skill_md = item / "SKILL.md"
        readme_md = item / "README.md"
        target_file = skill_md if skill_md.exists() else (readme_md if readme_md.exists() else None)

        raw_text = ""
        if target_file:
            try:
                raw_text = target_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                raw_text = ""

        try:
            file_count = sum(1 for f in item.rglob("*") if f.is_file())
        except OSError:
            file_count = 0

        desc = extract_description(raw_text)
        low_text = (item.name + " " + raw_text).lower()
        free_disclaimer = ("免 key" in low_text or "免api key" in low_text or "免 api key" in low_text)
        needs_key = bool(KEY_STRICT_RE.search(raw_text)) and not free_disclaimer
        needs_paid = bool(PAID_STRICT_RE.search(raw_text))
        category = classify_skill(item.name + " " + desc)

        health = "green"
        health_label = "🟢 正常"
        if not target_file or len(raw_text.strip()) == 0:
            health = "red"
            health_label = "🔴 缺說明檔"
        elif "尚無中文簡介" in desc:
            health = "yellow"
            health_label = "🟡 缺完整簡介"

        resolved_item = safe_resolve(item)
        if in_cloud:
            try:
                rel_folder = resolved_item.relative_to(repo_resolved).as_posix()
            except ValueError:
                rel_folder = item.name
            masked_cli_path = f"{rel_folder}/SKILL.md"
        else:
            rel_folder = item.name
            masked_cli_path = mask_local_path(skill_md)

        return {
            "name": item.name,
            "rel_folder": rel_folder,
            "origin": origin_label,
            "is_system": in_local and not in_cloud,
            "in_cloud": in_cloud,
            "in_local": in_local,
            "shared_agents": [],
            "cross_sync_label": "",
            "local_paths": [masked_cli_path] if in_local else [],
            "files": file_count,
            "category": category,
            "desc": desc,
            "health": health,
            "health_label": health_label,
            "dup_of": "",
            "needs_key": needs_key,
            "needs_paid": needs_paid,
            "usage_count": "未知",
            "raw_url": f"{RAW_BASE_URL}/{rel_folder}/SKILL.md" if in_cloud else "",
            "cloud_cmd": build_cloud_prompt(rel_folder),
            "cli_cmd": f"請讀取 {masked_cli_path} 並執行任務",
            "_resolved": resolved_item,
        }

    # 1. Scan central-ai-skills cloud repo skills first (SSOT)
    for label, root_path, is_repo_root in cloud_repo_dirs:
        if not root_path.exists() or not root_path.is_dir():
            continue
        try:
            entries = sorted(root_path.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue
        for item in entries:
            if not item.is_dir():
                continue
            if item.name.startswith(".") or item.name in EXCLUDED_DIRS:
                continue
            if is_repo_root and item.name == "skills":
                continue
            skill_md = item / "SKILL.md"
            if is_repo_root and item.name in NON_SKILL_HELPER_DIRS and not skill_md.exists():
                continue

            entry = inspect_entry(label, item, in_cloud=True, in_local=False, is_repo_root=is_repo_root)
            if entry.get("health_label") == "🔴 缺說明檔":
                continue
            resolved_item = entry["_resolved"]
            norm_key = item.name.lower().replace("-", "").replace("_", "")

            # Same physical directory symlinked inside repo -> merge silently
            if resolved_item in by_resolved_path:
                continue

            if norm_key in seen_all_physical:
                prev_origin, prev_res = seen_all_physical[norm_key]
                if prev_res != resolved_item:
                    entry["health"] = "orange"
                    entry["health_label"] = "🟠 疑似重複"
                    entry["dup_of"] = prev_origin
            else:
                seen_all_physical[norm_key] = (f"{label}:{item.name}", resolved_item)
                by_norm_cloud[norm_key] = entry
            by_resolved_path[resolved_item] = entry
            skills.append(entry)

    # 2. Scan local agent skill directories with Symlink SSOT awareness
    ssot_linked_agents: List[str] = []
    seen_local_physical: Dict[str, Tuple[str, Path]] = {}

    def attach_shared_agent(target_entry: Dict[str, object], agent_name: str, masked_path: str) -> None:
        target_entry["in_local"] = True
        agents = target_entry["shared_agents"]
        if isinstance(agents, list) and agent_name not in agents:
            agents.append(agent_name)
        target_entry["cross_sync_label"] = format_cross_sync_label(agents)
        lpaths = target_entry["local_paths"]
        if isinstance(lpaths, list) and masked_path not in lpaths:
            lpaths.append(masked_path)

    for agent_name, label, root_path in local_dirs:
        if not root_path.exists() or not root_path.is_dir():
            continue

        root_resolved = safe_resolve(root_path)
        root_points_to_central = (
            root_resolved == central_skills_resolved
            or root_resolved == repo_resolved
            or is_within(root_resolved, repo_resolved)
        )
        if root_points_to_central:
            if agent_name not in ssot_linked_agents:
                ssot_linked_agents.append(agent_name)
            # Merge all skills hosted under that realpath SSOT root directly into their single cloud card
            for s in skills:
                s_res = s["_resolved"]
                if isinstance(s_res, Path) and (
                    s_res == root_resolved
                    or is_within(s_res, root_resolved)
                    or (root_resolved / str(s["name"])).exists()
                ):
                    attach_shared_agent(s, agent_name, mask_local_path(root_path / str(s["name"]) / "SKILL.md"))
            continue

        try:
            entries = sorted(root_path.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue

        for item in entries:
            if not item.is_dir() or item.name.startswith(".") or item.name in EXCLUDED_DIRS:
                continue

            resolved_item = safe_resolve(item)
            norm_key = item.name.lower().replace("-", "").replace("_", "")
            masked_path = mask_local_path(item / "SKILL.md")

            # Case A: Realpath matches an already-indexed cloud or local skill -> merge cleanly!
            if resolved_item in by_resolved_path:
                attach_shared_agent(by_resolved_path[resolved_item], agent_name, masked_path)
                continue

            # Case B: Realpath resides inside ~/central-ai-skills/skills or repo -> merge by norm_key!
            if (is_within(resolved_item, central_skills_resolved) or is_within(resolved_item, repo_resolved)) and norm_key in by_norm_cloud:
                attach_shared_agent(by_norm_cloud[norm_key], agent_name, masked_path)
                continue

            # Case C: Non-symlink local copy matching a cloud skill
            if norm_key in by_norm_cloud:
                attach_shared_agent(by_norm_cloud[norm_key], agent_name, masked_path)
                if norm_key in seen_local_physical:
                    prev_origin, prev_res = seen_local_physical[norm_key]
                    if prev_res != resolved_item:
                        dup_entry = inspect_entry(label, item, in_cloud=True, in_local=True, is_repo_root=False)
                        dup_entry["health"] = "orange"
                        dup_entry["health_label"] = "🟠 疑似重複"
                        dup_entry["dup_of"] = prev_origin
                        skills.append(dup_entry)
                else:
                    seen_local_physical[norm_key] = (f"{label}:{item.name}", resolved_item)
                continue

            # Case D: Local-only skill not in cloud repo
            entry = inspect_entry(label, item, in_cloud=False, in_local=True, is_repo_root=False)
            attach_shared_agent(entry, agent_name, masked_path)
            if norm_key in seen_local_physical:
                prev_origin, prev_res = seen_local_physical[norm_key]
                if prev_res != resolved_item:
                    entry["health"] = "orange"
                    entry["health_label"] = "🟠 疑似重複"
                    entry["dup_of"] = prev_origin
            else:
                seen_local_physical[norm_key] = (f"{label}:{item.name}", resolved_item)
            by_resolved_path[resolved_item] = entry
            skills.append(entry)

    # Strip private helper key `_resolved` before JSON serialization
    for s in skills:
        s.pop("_resolved", None)

    return skills, ssot_linked_agents


def build_manifest_json(skills: List[Dict[str, object]]) -> str:
    """Build synchronized manifest/skills.json with Symlink SSOT cross-sync metadata."""
    manifest = []
    for s in skills:
        if not s["in_cloud"]:
            continue
        manifest.append(
            {
                "name": s["name"],
                "files": s["files"],
                "description": s["desc"],
                "raw_url": s["raw_url"],
                "category": s["category"],
                "in_cloud": s["in_cloud"],
                "in_local": s["in_local"],
                "shared_agents": s["shared_agents"],
                "cross_sync_label": s["cross_sync_label"],
                "health": s["health"],
            }
        )
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def build_markdown_index(skills: List[Dict[str, object]], ssot_agents: List[str]) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = len(skills)
    cloud_cnt = sum(1 for s in skills if s["in_cloud"])
    sync_cnt = sum(1 for s in skills if s["cross_sync_label"])
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")
    ssot_note = f" | **SSOT 軟連結共用**：{' / '.join(ssot_agents)}" if ssot_agents else ""

    lines = [
        "# OMNI-AI SKILL INDEX (全生態唯讀盤點共享索引)",
        f"> **Updated**: {now_str} | **Total**: {total} (☁️ 雲端可用 {cloud_cnt} / 🔗 跨端同步 {sync_cnt} / 🟠 疑似重複 {dup_cnt}){ssot_note}",
        "> **鐵律**: 全程唯讀不刪改任何檔案（清理須確認並歸檔至 `_archive/`）；Symlink 指向 `~/central-ai-skills/skills` 自動合併為單一卡片不重複警示；本機路徑已遮罩為 `~/...`；查無真實日誌時使用次數一律標示「未知」。",
        "",
        "| 技能名稱 | 部署與跨端狀態 | 來源 | 用途分類 | 健康狀態 | 依賴標記 | 使用次數 | 中文簡介 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in skills:
        status_badges = []
        if s["in_cloud"]:
            status_badges.append("☁️雲端")
        if s["cross_sync_label"]:
            status_badges.append(str(s["cross_sync_label"]))
        elif s["in_local"]:
            status_badges.append("💻本機")
        status_str = "＋".join(status_badges) or "未知"

        deps = []
        if s["needs_key"]:
            deps.append("需Key")
        if s["needs_paid"]:
            deps.append("需付費")
        dep_str = "/".join(deps) if deps else "免Key免費"
        short_desc = str(s["desc"]).replace("|", "｜").replace("\n", " ")[:55]
        lines.append(
            f"| `{s['name']}` | {status_str} | {s['origin']} | {s['category']} | {s['health_label']} | {dep_str} | {s['usage_count']} | {short_desc} |"
        )
    return "\n".join(lines) + "\n"


def build_html(skills: List[Dict[str, object]], ssot_agents: List[str]) -> str:
    total = len(skills)
    cloud_cnt = sum(1 for s in skills if s["in_cloud"])
    sync_cnt = sum(1 for s in skills if s["cross_sync_label"])
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    ssot_banner = (
        f"🔗 <strong>單一真相來源 (SSOT) 已啟用</strong>：已偵測符號連結整合（{' / '.join(ssot_agents)} 共用 <code>~/central-ai-skills/skills</code>），自動合併去重為單一卡片。"
        if ssot_agents
        else "⚡ <strong>一鍵喚起技巧</strong>：直接<strong>點擊任一技能名稱</strong>或【☁️ 複製雲端呼叫】，即可複製 GitHub Raw 雲端喚起指令貼給任何連網 AI。"
    )
    data_json = json.dumps(skills, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>全生態專屬技能管理面板 (GitHub Pages · SSOT · 零依賴)</title>
<style>
  :root {{ --bg:#0f172a; --card:#1e293b; --text:#f8fafc; --muted:#94a3b8; --accent:#38bdf8; --border:#334155; }}
  *, *::before, *::after {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); padding:16px; line-height:1.5; max-width:100vw; overflow-x:hidden; }}
  .container {{ max-width:1040px; margin:0 auto; padding-bottom:48px; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:14px; border-bottom:1px solid var(--border); padding-bottom:12px; }}
  h1 {{ font-size:1.25rem; }}
  .badge-mit {{ font-size:0.74rem; background:#0284c7; padding:2px 8px; border-radius:999px; vertical-align:middle; }}
  .notice {{ background:#1e293b; border-left:4px solid #10b981; padding:10px 12px; font-size:0.84rem; color:#cbd5e1; margin-bottom:14px; border-radius:4px; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:10px; margin-bottom:14px; }}
  .stat-box {{ background:var(--card); padding:12px; border-radius:8px; border:1px solid var(--border); text-align:center; }}
  .stat-num {{ font-size:1.45rem; font-weight:700; color:var(--accent); }}
  .stat-label {{ font-size:0.78rem; color:var(--muted); }}
  .controls {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:16px; }}
  input, select {{ background:var(--card); color:var(--text); border:1px solid var(--border); padding:8px 12px; border-radius:6px; font-size:0.88rem; min-height:42px; }}
  input {{ flex:1; min-width:180px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:12px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px; display:flex; flex-direction:column; justify-content:space-between; gap:10px; min-width:0; }}
  .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }}
  .skill-name-btn {{ background:none; border:none; color:#f8fafc; font-weight:700; font-size:1.05rem; text-align:left; cursor:pointer; padding:2px 4px; margin:-2px -4px; border-radius:6px; word-break:break-all; transition:background 0.15s, color 0.15s; }}
  .skill-name-btn:hover {{ background:#0f172a; color:#38bdf8; }}
  .skill-name-btn .copy-hint {{ font-size:0.72rem; color:#38bdf8; font-weight:500; margin-left:4px; opacity:0.85; }}
  .tags {{ display:flex; flex-wrap:wrap; gap:5px; margin-top:6px; }}
  .tag {{ font-size:0.72rem; padding:2px 7px; border-radius:4px; background:#334155; color:#e2e8f0; }}
  .tag-cloud {{ background:#0369a1; color:#e0f2fe; font-weight:600; }}
  .tag-local {{ background:#065f46; color:#d1fae5; font-weight:600; }}
  .tag-sync {{ background:#4f46e5; color:#e0e7ff; font-weight:600; }}
  .tag-key {{ background:#854d0e; color:#fef08a; }}
  .tag-paid {{ background:#991b1b; color:#fecaca; }}
  .tag-dup {{ background:#9a3412; color:#fed7aa; }}
  .desc {{ font-size:0.87rem; color:#cbd5e1; margin-top:8px; word-break:break-word; }}
  .meta {{ font-size:0.76rem; color:var(--muted); display:flex; justify-content:space-between; gap:8px; border-top:1px solid var(--border); padding-top:8px; }}
  .btn-row {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:8px; }}
  .btn-action {{ background:#0284c7; color:#fff; border:none; padding:10px 8px; min-height:44px; border-radius:6px; cursor:pointer; font-size:0.8rem; font-weight:600; }}
  .btn-action.btn-cli {{ background:#334155; border:1px solid #475569; }}
  .btn-action:active {{ opacity:0.8; }}
  .empty {{ grid-column:1/-1; text-align:center; padding:32px; color:var(--muted); background:var(--card); border-radius:8px; border:1px dashed var(--border); }}
  .toast {{ position:fixed; left:50%; bottom:22px; transform:translateX(-50%) translateY(20px); background:#10b981; color:#06281e; font-weight:700; font-size:0.86rem; padding:10px 16px; border-radius:999px; box-shadow:0 8px 24px rgba(0,0,0,0.45); opacity:0; pointer-events:none; transition:opacity 0.2s ease, transform 0.2s ease; max-width:92vw; text-align:center; z-index:999; }}
  .toast.show {{ opacity:1; transform:translateX(-50%) translateY(0); }}
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🧭 全生態專屬技能管理面板 <span class="badge-mit">GitHub Pages · SSOT · 零依賴</span></h1>
    <span style="font-size:0.78rem;color:var(--muted)">唯讀盤點：{now_str}</span>
  </header>
  <div class="notice">
    {ssot_banner}<br>
    🛡️ 點擊<strong>技能名稱</strong>或【☁️ 複製雲端呼叫】即可一鍵複製 GitHub Raw 喚起指令；全程唯讀、已遮罩本機帳號路徑，使用次數一律老實標示「未知」。
  </div>
  <div class="stats">
    <div class="stat-box"><div class="stat-num">{total}</div><div class="stat-label">技能總數（去重後）</div></div>
    <div class="stat-box"><div class="stat-num" style="color:#38bdf8">{cloud_cnt}</div><div class="stat-label">☁️ 雲端可用</div></div>
    <div class="stat-box"><div class="stat-num" style="color:#a78bfa">{sync_cnt}</div><div class="stat-label">🔗 跨端同步共用</div></div>
    <div class="stat-box"><div class="stat-num" style="color:{'#34d399' if dup_cnt == 0 else '#fb923c'}">{dup_cnt}</div><div class="stat-label">🟠 疑似重複</div></div>
  </div>
  <div class="controls">
    <input type="text" id="searchInput" placeholder="搜尋技能名稱、跨端同步標籤或中文簡介..." oninput="render()">
    <select id="envFilter" onchange="render()">
      <option value="ALL">所有部署狀態</option>
      <option value="SYNC">🔗 跨端同步共用</option>
      <option value="CLOUD">☁️ 雲端可用</option>
      <option value="LOCAL">💻 本機已安裝</option>
    </select>
    <select id="catFilter" onchange="render()">
      <option value="ALL">所有用途分類</option>
      <option value="程式開發">程式開發</option>
      <option value="搜尋檢索">搜尋檢索</option>
      <option value="影音多媒體">影音多媒體</option>
      <option value="教育測驗">教育測驗</option>
      <option value="系統稽核">系統稽核</option>
      <option value="其他工具">其他工具</option>
    </select>
    <select id="healthFilter" onchange="render()">
      <option value="ALL">所有健康狀態</option>
      <option value="green">🟢 正常</option>
      <option value="yellow">🟡 缺完整簡介</option>
      <option value="orange">🟠 疑似重複</option>
      <option value="red">🔴 缺說明檔</option>
    </select>
  </div>
  <div class="grid" id="cardGrid"></div>
</div>
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<script>
const SKILLS = {data_json};
let toastTimer = null;

function esc(str) {{
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}}

function showToast(msg) {{
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("show");
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {{ el.classList.remove("show"); }}, 2200);
}}

function fallbackCopy(text, onSuccess) {{
  try {{
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    if (ok) {{ onSuccess(); return; }}
  }} catch (e) {{}}
  prompt("請手動複製喚起指令：", text);
}}

function copyByIndex(btn, idx, mode) {{
  const item = SKILLS[idx];
  if (!item) return;
  const text = mode === "cloud" ? item.cloud_cmd : item.cli_cmd;
  const label = mode === "cloud" ? "雲端 AI 喚起指令" : "本機終端呼叫指令";
  const onSuccess = () => {{
    showToast("✅ 已複製「" + item.name + "」" + label + "！");
    if (btn && btn.classList.contains("btn-action")) {{
      const orig = btn.innerText;
      btn.innerText = "✅ 已複製！";
      setTimeout(() => {{ btn.innerText = orig; }}, 1400);
    }}
  }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(text).then(onSuccess).catch(() => fallbackCopy(text, onSuccess));
  }} else {{
    fallbackCopy(text, onSuccess);
  }}
}}

function render() {{
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  const env = document.getElementById("envFilter").value;
  const cat = document.getElementById("catFilter").value;
  const hl = document.getElementById("healthFilter").value;
  const grid = document.getElementById("cardGrid");
  const matched = [];

  for (let i = 0; i < SKILLS.length; i++) {{
    const s = SKILLS[i];
    const matchQ = !q
      || s.name.toLowerCase().includes(q)
      || s.desc.toLowerCase().includes(q)
      || s.origin.toLowerCase().includes(q)
      || (s.cross_sync_label && s.cross_sync_label.toLowerCase().includes(q));
    const matchEnv = (env === "ALL")
      || (env === "SYNC" && Boolean(s.cross_sync_label))
      || (env === "CLOUD" && s.in_cloud)
      || (env === "LOCAL" && s.in_local);
    const matchCat = (cat === "ALL" || s.category === cat);
    const matchHl = (hl === "ALL" || s.health === hl);
    if (matchQ && matchEnv && matchCat && matchHl) matched.push({{ idx: i, s }});
  }}

  if (matched.length === 0) {{
    grid.innerHTML = `<div class="empty">查無符合條件的技能項目。</div>`;
    return;
  }}

  grid.innerHTML = matched.map(({{ idx, s }}) => `
    <div class="card">
      <div>
        <div class="card-top">
          <button type="button" class="skill-name-btn" title="點擊一鍵複製雲端 AI 喚起指令" onclick="copyByIndex(this, ${{idx}}, 'cloud')">
            ${{esc(s.name)}}<span class="copy-hint">📋點擊複製</span>
          </button>
          <span style="font-size:0.8rem;white-space:nowrap">${{esc(s.health_label)}}</span>
        </div>
        <div class="tags">
          ${{s.in_cloud ? `<span class="tag tag-cloud">☁️ 雲端可用</span>` : ``}}
          ${{s.cross_sync_label ? `<span class="tag tag-sync">${{esc(s.cross_sync_label)}}</span>` : (s.in_local ? `<span class="tag tag-local">💻 本機已安裝</span>` : ``)}}
          <span class="tag">${{esc(s.category)}}</span>
          <span class="tag">${{esc(s.origin)}}</span>
          ${{s.needs_key ? `<span class="tag tag-key">🔑 需配 Key</span>` : ``}}
          ${{s.needs_paid ? `<span class="tag tag-paid">💳 可能需付費</span>` : ``}}
          ${{s.dup_of ? `<span class="tag tag-dup">⚠️ 重複於 ${{esc(s.dup_of)}}</span>` : ``}}
        </div>
        <div class="desc">${{esc(s.desc)}}</div>
      </div>
      <div>
        <div class="meta">
          <span>使用次數：${{esc(s.usage_count)}}</span>
          <span>模式：唯讀盤點</span>
        </div>
        <div class="btn-row">
          <button type="button" class="btn-action" onclick="copyByIndex(this, ${{idx}}, 'cloud')">☁️ 複製雲端呼叫</button>
          <button type="button" class="btn-action btn-cli" onclick="copyByIndex(this, ${{idx}}, 'cli')">💻 複製終端呼叫</button>
        </div>
      </div>
    </div>
  `).join("");
}}

render();
</script>
</body>
</html>
"""


def build_all(repo_dir: Path = REPO_DIR) -> Tuple[List[Dict[str, object]], List[str], Path, Path, Path, Path]:
    skills, ssot_agents = scan_skills(repo_dir)
    html_content = build_html(skills, ssot_agents)

    index_html_path = repo_dir / "index.html"
    dashboard_html_path = repo_dir / "skill-dashboard.html"
    skill_index_path = repo_dir / "ground-control" / "SKILL_INDEX.md"
    manifest_json_path = repo_dir / "manifest" / "skills.json"

    skill_index_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_json_path.parent.mkdir(parents=True, exist_ok=True)

    index_html_path.write_text(html_content, encoding="utf-8")
    dashboard_html_path.write_text(html_content, encoding="utf-8")
    skill_index_path.write_text(build_markdown_index(skills, ssot_agents), encoding="utf-8")
    manifest_json_path.write_text(build_manifest_json(skills), encoding="utf-8")
    return skills, ssot_agents, index_html_path, dashboard_html_path, skill_index_path, manifest_json_path


def main() -> int:
    skills, ssot_agents, index_html_path, dashboard_html_path, skill_index_path, manifest_json_path = build_all(REPO_DIR)
    total = len(skills)
    cloud_cnt = sum(1 for s in skills if s["in_cloud"])
    sync_cnt = sum(1 for s in skills if s["cross_sync_label"])
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")
    print(
        f"[skill-dashboard] 掃描完成：總計 {total}（☁️ 雲端可用 {cloud_cnt} / "
        f"🔗 跨端同步 {sync_cnt} / 🟠 疑似重複 {dup_cnt}）"
    )
    if ssot_agents:
        print(f"[skill-dashboard] 🔗 偵測到 SSOT 符號連結共用：{' / '.join(ssot_agents)} -> ~/central-ai-skills/skills")
    print(f"[skill-dashboard] 已同步輸出 GitHub Pages 首頁：{index_html_path}")
    print(f"[skill-dashboard] 已同步輸出離線面板：{dashboard_html_path}")
    print(f"[skill-dashboard] 已輸出低 Token 索引：{skill_index_path}")
    print(f"[skill-dashboard] 已同步更新清單：{manifest_json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
