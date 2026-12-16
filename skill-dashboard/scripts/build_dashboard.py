#!/usr/bin/env python3
"""
Omni-AI Skill Dashboard Builder (MIT / Zero-Dependency / Cross-Platform)
- Strictly Read-Only scanning across Windows, macOS, and Linux via pathlib.
- Zero hallucination: usage_count is always "未知" when no real execution log exists.
- Outputs:
  1. <repo>/skill-dashboard.html
  2. <repo>/ground-control/SKILL_INDEX.md
"""

from __future__ import annotations

import json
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
    "docs",
    "workflows",
    "assets",
    "templates",
    "schema",
    "batches",
}

CATEGORY_KEYWORDS = {
    "影音多媒體": ["video", "youtube", "audio", "comfyui", "image", "3d", "影片", "圖像", "視覺", "影音"],
    "搜尋檢索": ["search", "web", "fetch", "collector", "reg", "搜尋", "爬蟲", "法規", "檢索"],
    "程式開發": ["code", "script", "git", "html", "apps", "ground", "程式", "開發", "部署", "逆向", "reverse"],
    "教育測驗": ["exam", "quiz", "flashcard", "edu", "ipas", "ipmvp", "題庫", "教材", "學習", "測驗"],
    "系統稽核": ["audit", "patrol", "check", "health", "dashboard", "健檢", "稽核", "巡檢", "面板", "整理", "organizer"],
}


def get_scan_targets(repo_dir: Path) -> Tuple[List[Tuple[str, Path]], List[Tuple[str, Path]]]:
    home = Path.home()
    custom_dirs: List[Tuple[str, Path]] = [
        ("自訂技能 (Central)", repo_dir),
    ]
    nested_central_skills = repo_dir / "skills"
    if nested_central_skills.exists() and nested_central_skills.is_dir():
        custom_dirs.append(("自訂技能 (Central/skills)", nested_central_skills))
    custom_dirs.extend(
        [
            ("自訂技能 (Muse)", home / ".muse" / "skills"),
            ("自訂技能 (Agents)", home / ".agents" / "skills"),
        ]
    )

    system_dirs: List[Tuple[str, Path]] = [
        ("系統自帶 (Claude)", home / ".claude" / "skills"),
        ("系統自帶 (Gemini)", home / ".gemini" / "skills"),
        ("系統自帶 (Codex)", home / ".codex" / "skills"),
        ("系統自帶 (Antigravity)", home / ".antigravity" / "skills"),
    ]
    return custom_dirs, system_dirs


def classify_skill(text: str) -> str:
    low = text.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(k in low for k in kws):
            return cat
    return "其他工具"


def sanitize_offline_text(text: str) -> str:
    """Ensure no raw http:// or https:// URLs leak into offline zero-dependency HTML."""
    return re.sub(r"https?://\S+", "[外部連結已隱藏]", text, flags=re.IGNORECASE)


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
            if val:
                return sanitize_offline_text(val)[:120]

    for line in lines:
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith(">"):
            continue
        if ":" in s and s.split(":", 1)[0].strip().lower() in {"name", "license", "version", "author"}:
            continue
        if len(s) > 8:
            return sanitize_offline_text(s)[:100]
    return default_desc


def scan_skills(repo_dir: Path = REPO_DIR) -> List[Dict[str, object]]:
    """Read-only scan of all custom and system skill directories."""
    skills: List[Dict[str, object]] = []
    seen_names: Dict[str, str] = {}
    custom_dirs, system_dirs = get_scan_targets(repo_dir)

    def parse_dir(origin_label: str, is_system: bool, root_path: Path, is_repo_root: bool = False) -> None:
        if not root_path.exists() or not root_path.is_dir():
            return
        try:
            entries = sorted(root_path.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            return

        for item in entries:
            if not item.is_dir():
                continue
            if item.name.startswith(".") or item.name in EXCLUDED_DIRS:
                continue
            if is_repo_root and item.name == "skills":
                continue

            skill_md = item / "SKILL.md"
            readme_md = item / "README.md"
            if is_repo_root and item.name in NON_SKILL_HELPER_DIRS and not skill_md.exists():
                continue

            target_file = skill_md if skill_md.exists() else (readme_md if readme_md.exists() else None)

            raw_text = ""
            if target_file:
                try:
                    raw_text = target_file.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    raw_text = ""

            desc = extract_description(raw_text)
            low_text = (item.name + " " + raw_text).lower()
            needs_key = any(k in low_text for k in ["api_key", "apikey", "token", "secret", "金鑰", "oauth"])
            needs_paid = any(k in low_text for k in ["paid", "billing", "pro", "subscription", "付費", "訂閱", "l4 gpu"])
            category = classify_skill(item.name + " " + desc)

            health = "green"
            health_label = "🟢 正常"
            if not target_file or len(raw_text.strip()) == 0:
                health = "red"
                health_label = "🔴 缺說明檔"
            elif "尚無中文簡介" in desc:
                health = "yellow"
                health_label = "🟡 缺完整簡介"

            dup_of = ""
            norm_key = item.name.lower().replace("-", "").replace("_", "")
            if norm_key in seen_names:
                health = "orange"
                health_label = "🟠 疑似重複"
                dup_of = seen_names[norm_key]
            else:
                seen_names[norm_key] = f"{origin_label}:{item.name}"

            rel_hint = f"{item.name}/SKILL.md" if is_repo_root else str(skill_md)
            skills.append(
                {
                    "name": item.name,
                    "origin": origin_label,
                    "is_system": is_system,
                    "category": category,
                    "desc": desc,
                    "health": health,
                    "health_label": health_label,
                    "dup_of": dup_of,
                    "needs_key": needs_key,
                    "needs_paid": needs_paid,
                    "usage_count": "未知",
                    "cloud_cmd": f"請讀取技能 [{item.name}] 規範並協助我執行任務",
                    "cli_cmd": f"請讀取 {rel_hint} 並執行任務",
                }
            )

    for idx, (label, d) in enumerate(custom_dirs):
        parse_dir(label, False, d, is_repo_root=(idx == 0))
    for label, d in system_dirs:
        parse_dir(label, True, d, is_repo_root=False)
    return skills


def build_markdown_index(skills: List[Dict[str, object]]) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = len(skills)
    sys_cnt = sum(1 for s in skills if s["is_system"])
    custom_cnt = total - sys_cnt
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")

    lines = [
        "# OMNI-AI SKILL INDEX (全生態唯讀盤點共享索引)",
        f"> **Updated**: {now_str} | **Total**: {total} (自訂 {custom_cnt} / 系統 {sys_cnt} / 疑似重複 {dup_cnt})",
        "> **鐵律**: 全程唯讀不刪改任何檔案（清理須經人工確認並移至 `_archive/`）；查無真實日誌時使用次數一律標示「未知」。",
        "",
        "| 技能名稱 | 來源 | 用途分類 | 健康狀態 | 依賴標記 | 使用次數 | 中文簡介 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in skills:
        deps = []
        if s["needs_key"]:
            deps.append("需Key")
        if s["needs_paid"]:
            deps.append("需付費")
        dep_str = "/".join(deps) if deps else "免Key免費"
        short_desc = str(s["desc"]).replace("|", "｜").replace("\n", " ")[:55]
        lines.append(
            f"| `{s['name']}` | {s['origin']} | {s['category']} | {s['health_label']} | {dep_str} | {s['usage_count']} | {short_desc} |"
        )
    return "\n".join(lines) + "\n"


def build_html(skills: List[Dict[str, object]]) -> str:
    total = len(skills)
    sys_cnt = sum(1 for s in skills if s["is_system"])
    custom_cnt = total - sys_cnt
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    data_json = json.dumps(skills, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>全生態專屬技能管理面板 (MIT / 唯讀盤點)</title>
<style>
  :root {{ --bg:#0f172a; --card:#1e293b; --text:#f8fafc; --muted:#94a3b8; --accent:#38bdf8; --border:#334155; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); padding:16px; line-height:1.5; }}
  .container {{ max-width:980px; margin:0 auto; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:16px; border-bottom:1px solid var(--border); padding-bottom:12px; }}
  h1 {{ font-size:1.25rem; }}
  .badge-mit {{ font-size:0.75rem; background:#0284c7; padding:2px 8px; border-radius:999px; }}
  .notice {{ background:#1e293b; border-left:4px solid #10b981; padding:10px 12px; font-size:0.84rem; color:#cbd5e1; margin-bottom:16px; border-radius:4px; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:10px; margin-bottom:16px; }}
  .stat-box {{ background:var(--card); padding:12px; border-radius:8px; border:1px solid var(--border); text-align:center; }}
  .stat-num {{ font-size:1.45rem; font-weight:700; color:var(--accent); }}
  .stat-label {{ font-size:0.78rem; color:var(--muted); }}
  .controls {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:16px; }}
  input, select {{ background:var(--card); color:var(--text); border:1px solid var(--border); padding:8px 12px; border-radius:6px; font-size:0.9rem; }}
  input {{ flex:1; min-width:180px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(290px,1fr)); gap:12px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:8px; padding:14px; display:flex; flex-direction:column; justify-content:space-between; gap:10px; }}
  .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:6px; }}
  .skill-name {{ font-weight:700; font-size:1.05rem; word-break:break-all; }}
  .tags {{ display:flex; flex-wrap:wrap; gap:4px; margin-top:6px; }}
  .tag {{ font-size:0.72rem; padding:2px 6px; border-radius:4px; background:#334155; color:#e2e8f0; }}
  .tag-key {{ background:#854d0e; color:#fef08a; }}
  .tag-paid {{ background:#991b1b; color:#fecaca; }}
  .tag-dup {{ background:#9a3412; color:#fed7aa; }}
  .desc {{ font-size:0.88rem; color:#cbd5e1; margin-top:8px; word-break:break-word; }}
  .meta {{ font-size:0.78rem; color:var(--muted); display:flex; justify-content:space-between; gap:8px; border-top:1px solid var(--border); padding-top:8px; }}
  .btn-row {{ display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:8px; }}
  button {{ background:#0284c7; color:#fff; border:none; padding:7px 8px; border-radius:6px; cursor:pointer; font-size:0.8rem; font-weight:600; }}
  button.btn-cli {{ background:#334155; border:1px solid #475569; }}
  button:active {{ opacity:0.8; }}
  .empty {{ grid-column:1/-1; text-align:center; padding:32px; color:var(--muted); background:var(--card); border-radius:8px; border:1px dashed var(--border); }}
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🧭 全生態專屬技能管理面板 <span class="badge-mit">MIT · 免 Key · 無 Termux</span></h1>
    <span style="font-size:0.78rem;color:var(--muted)">唯讀盤點：{now_str}</span>
  </header>
  <div class="notice">
    🛡️ <strong>雙鐵律守護</strong>：全程唯讀掃描，絕不自動刪除或改寫技能檔（清理重複前須確認並移至 <code>_archive/</code> 可還原）；查無真實執行日誌時，使用次數一律老實標示「未知」。
  </div>
  <div class="stats">
    <div class="stat-box"><div class="stat-num">{total}</div><div class="stat-label">技能總數</div></div>
    <div class="stat-box"><div class="stat-num">{custom_cnt}</div><div class="stat-label">自訂技能</div></div>
    <div class="stat-box"><div class="stat-num">{sys_cnt}</div><div class="stat-label">系統自帶</div></div>
    <div class="stat-box"><div class="stat-num" style="color:#fb923c">{dup_cnt}</div><div class="stat-label">疑似重複待確認</div></div>
  </div>
  <div class="controls">
    <input type="text" id="searchInput" placeholder="搜尋技能名稱、來源或中文簡介..." oninput="render()">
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
<script>
const SKILLS = {data_json};

function esc(str) {{
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}}

function copyByIndex(btn, idx, mode) {{
  const item = SKILLS[idx];
  if (!item) return;
  const text = mode === "cloud" ? item.cloud_cmd : item.cli_cmd;
  const done = () => {{
    const orig = btn.innerText;
    btn.innerText = "✅ 已複製！";
    setTimeout(() => {{ btn.innerText = orig; }}, 1400);
  }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(text).then(done).catch(() => prompt("請手動複製指令：", text));
  }} else {{
    prompt("請手動複製指令：", text);
  }}
}}

function render() {{
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  const cat = document.getElementById("catFilter").value;
  const hl = document.getElementById("healthFilter").value;
  const grid = document.getElementById("cardGrid");
  const matched = [];
  for (let i = 0; i < SKILLS.length; i++) {{
    const s = SKILLS[i];
    const matchQ = !q || s.name.toLowerCase().includes(q) || s.desc.toLowerCase().includes(q) || s.origin.toLowerCase().includes(q);
    const matchCat = (cat === "ALL" || s.category === cat);
    const matchHl = (hl === "ALL" || s.health === hl);
    if (matchQ && matchCat && matchHl) matched.push({{ idx: i, s }});
  }}

  if (matched.length === 0) {{
    grid.innerHTML = `<div class="empty">查無符合條件的技能項目。</div>`;
    return;
  }}

  grid.innerHTML = matched.map(({{ idx, s }}) => `
    <div class="card">
      <div>
        <div class="card-top">
          <div class="skill-name">${{esc(s.name)}}</div>
          <span style="font-size:0.8rem;white-space:nowrap">${{esc(s.health_label)}}</span>
        </div>
        <div class="tags">
          <span class="tag">${{esc(s.origin)}}</span>
          <span class="tag">${{esc(s.category)}}</span>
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
          <button type="button" onclick="copyByIndex(this, ${{idx}}, 'cloud')">☁️ 複製雲端呼叫</button>
          <button type="button" class="btn-cli" onclick="copyByIndex(this, ${{idx}}, 'cli')">💻 複製終端呼叫</button>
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


def build_all(repo_dir: Path = REPO_DIR) -> Tuple[List[Dict[str, object]], Path, Path]:
    skills = scan_skills(repo_dir)
    html_path = repo_dir / "skill-dashboard.html"
    index_path = repo_dir / "ground-control" / "SKILL_INDEX.md"
    index_path.parent.mkdir(parents=True, exist_ok=True)

    html_path.write_text(build_html(skills), encoding="utf-8")
    index_path.write_text(build_markdown_index(skills), encoding="utf-8")
    return skills, html_path, index_path


def main() -> int:
    skills, html_path, index_path = build_all(REPO_DIR)
    total = len(skills)
    sys_cnt = sum(1 for s in skills if s["is_system"])
    custom_cnt = total - sys_cnt
    dup_cnt = sum(1 for s in skills if s["health"] == "orange")
    print(f"[skill-dashboard] 掃描完成：總計 {total}（自訂 {custom_cnt} / 系統 {sys_cnt} / 疑似重複 {dup_cnt}）")
    print(f"[skill-dashboard] 已輸出面板：{html_path}")
    print(f"[skill-dashboard] 已輸出索引：{index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
