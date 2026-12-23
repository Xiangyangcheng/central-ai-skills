#!/usr/bin/env python3
"""
Ground Control 3.0 Unified Cross-Platform Engine (gc_engine.py)
- Zero Termux / Bash dependency; pure Python 3 standard library (Windows / macOS / Linux).
- Subcommands:
  - dedup-clean                                   : GM-approved second-check & direct deletion of confirmed duplicate skills + dashboard refresh.
  - skill-sanitize [--scan | --execute]           : Two-stage security/duplicate/paid/missing-doc audit & GM-approved archive cleanup.
  - switch-key <paid|free|status>                 : Zero-latency API key mode switch with masked output.
  - check                                         : Strict READ-ONLY Checker mode outputting JSON verdict (PASS / FAIL / BLOCKED).
  - mem-audit                                     : Read-only weekly memory health audit (Keep / Merge / Archive) + [RED-WAIT-GM] flag.
  - audit                                         : Full integrity audit + Auto-Heal + Git status inspection.
  - handoff                                       : Scan docs/handoffs/{01-inbox,02-outbox} *.md first-line STATUS tags.
  - learn "<缺陷編號>" "<問題原因>" "<永久避坑規則>" : Append resolved defect lesson into ground-control/LESSONS_LEARNED.md.
  - inbox <Agent> <TaskID> "<摘要>"                : Append report to INBOX.md + logs/YYYY-MM.md, commit & push origin main.
  - approve [TaskID]                              : GM gate approval ([WAIT-GM] & [RED-WAIT-GM] -> [APPROVED]).
  - sync                                          : Pull latest & display core Ground Control context.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_DIR = Path(__file__).resolve().parents[1]
GC_DIR = REPO_DIR / "ground-control"
LOGS_DIR = GC_DIR / "logs"
HANDOFF_DIR = REPO_DIR / "docs" / "handoffs"
HANDOFF_INBOX_DIR = HANDOFF_DIR / "01-inbox"
HANDOFF_OUTBOX_DIR = HANDOFF_DIR / "02-outbox"
LESSONS_FILE = GC_DIR / "LESSONS_LEARNED.md"
ENV_FILE = REPO_DIR / ".env"
ENV_EXAMPLE_FILE = REPO_DIR / ".env.example"
GITIGNORE_FILE = REPO_DIR / ".gitignore"
SANITIZE_REPORT_FILE = HANDOFF_OUTBOX_DIR / "SKILL_SANITIZE_REPORT.md"
SANITIZE_PLAN_FILE = GC_DIR / "sanitize_plan.json"

REQUIRED_DIRS = [
    GC_DIR / "logs",
    REPO_DIR / ".antigravity",
    REPO_DIR / "skill-dashboard" / "scripts",
    REPO_DIR / "archify",
    REPO_DIR / "_archive",
    HANDOFF_INBOX_DIR,
    HANDOFF_OUTBOX_DIR,
]

REQUIRED_FILES = [
    REPO_DIR / ".gitignore",
    REPO_DIR / ".env.example",
    REPO_DIR / "index.html",
    GC_DIR / "data-map.md",
    GC_DIR / "MISSION.md",
    GC_DIR / "LESSONS_LEARNED.md",
    GC_DIR / "DUAL_BRAIN_WORKFLOW.md",
    GC_DIR / "ROLES_AND_PERMISSIONS.md",
    GC_DIR / "SYNC_PROTOCOL.md",
    GC_DIR / "GATE_PROTOCOL.md",
    GC_DIR / "STATE.md",
    GC_DIR / "INBOX.md",
    HANDOFF_DIR / "HANDOFF_TEMPLATE.md",
    REPO_DIR / "archify" / "SKILL.md",
    REPO_DIR / "skill-dashboard" / "SKILL.md",
    REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py",
]

ENTRY_FILES = [
    REPO_DIR / ".antigravity" / "rules.md",
    REPO_DIR / "GEMINI.md",
    REPO_DIR / "CLAUDE.md",
    REPO_DIR / "AGENTS.md",
]

VALID_HANDOFF_STATUSES = {
    "STATUS: DONE": "DONE",
    "STATUS: STOP": "STOP",
    "STATUS: WAIT-GM": "WAIT-GM",
}

REQUIRED_GITIGNORE_RULES = [".env", ".env.local", "*.key"]

KNOWN_STRUCTURAL_DIRS = {
    "data",
    "manifest",
    "memory",
    "rules",
    "sources",
    "docs",
    "workflows",
    "assets",
    "templates",
    "schema",
    "batches",
}

EXCLUDED_SCAN_DIRS = {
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

DEFAULT_ENV_TEMPLATE = """GEMINI_KEY_MODE=paid
GEMINI_API_KEY=請填入目前啟用的金鑰
GEMINI_API_KEY_PAID=請填入綁定計費帳戶的付費專案金鑰
GEMINI_API_KEY_FREE=請填入未綁定任何計費帳戶的純免費專案金鑰
"""

# Only forbids actual external asset loading tags/directives; permits plain-text raw.githubusercontent.com clipboard strings
EXTERNAL_ASSET_RE = re.compile(
    r"<script[^>]+src\s*=\s*[\"']?https?://"
    r"|<link[^>]+href\s*=\s*[\"']?https?://"
    r"|<img[^>]+src\s*=\s*[\"']?https?://"
    r"|<iframe[^>]+src\s*=\s*[\"']?https?://"
    r"|url\(\s*[\"']?https?://"
    r"|@import\s+[\"']?https?://",
    re.IGNORECASE,
)

LEAKED_PATH_RE = re.compile(
    r"/data/data/com\.termux/files/home(?=/|\"|'|\s)"
    r"|/Users/[^/\"'<>\s]+"
    r"|/home/[^/\"'<>\s]+"
    r"|[A-Za-z]:\\\\Users\\\\[^\\\\\"'<>\s]+",
    re.IGNORECASE,
)

# Real Google/Gemini/OpenAI/GitHub secret patterns
REAL_API_KEY_RE = re.compile(r"AIza[0-9A-Za-z\-_]{20,}")
OTHER_SECRET_RE = re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{15,})\b")

# Security hazard rules for skill-sanitize (A)
SECURITY_PATTERNS: List[Tuple[str, str, re.Pattern[str]]] = [
    ("DESTRUCTIVE_RM", "高危破壞指令 rm -rf", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r")),
    ("DESTRUCTIVE_WIN", "高危破壞指令 format / del /f /s", re.compile(r"\bdel\s+/[fqsa\s]*/s|\bformat\s+[A-Za-z]:|\bmkfs\.|\bdd\s+if=", re.IGNORECASE)),
    ("DYNAMIC_EXEC", "動態執行風險 eval()/exec()/curl|bash", re.compile(r"\beval\s*\(|\bexec\s*\(|curl\s+[^|\n]+\|\s*(?:ba)?sh|wget\s+[^|\n]+\|\s*(?:ba)?sh|Invoke-Expression", re.IGNORECASE)),
    ("PLAINTEXT_KEY", "疑似明文金鑰外洩", re.compile(r"AIza[0-9A-Za-z\-_]{20,}|\bsk-[A-Za-z0-9]{20,}\b|\bghp_[A-Za-z0-9]{20,}\b")),
    ("EXT_EXFIL", "外部資料 POST 傳送端點（需核對授權）", re.compile(r"curl\s+[^\n]*(?:-X\s*POST|--data|-d\s)|requests\.post\s*\(|https?://api\.openai\.com", re.IGNORECASE)),
]

# True paid dependency rules for skill-sanitize (C) - excludes bare "pro" false positives
PAID_DEPENDENCY_RE = re.compile(
    r"requires\s+an?\s+active\s+copilot\s+plus"
    r"|license:\s*copilot\s+plus"
    r"|paid\s+per\s+image"
    r"|paid\s+subscription\s+required"
    r"|billing\s+account\s+required"
    r"|https?://api\.openai\.com"
    r"|l4\s+gpu"
    r"|強制付費|付費訂閱|商用訂閱",
    re.IGNORECASE,
)

FREE_ALTERNATIVE_MAP: Dict[str, Tuple[str, str]] = {
    "copilot-youtube-transcript": (
        "保留既有機制 `youtube-agent-builder`（或純開源免 Key `yt-dlp` / `youtube-transcript-api`）",
        "已有免費開源替代，建議歸檔淘汰付費 Copilot Plus 技能",
    ),
    "copilot-fetch-x": (
        "改以免費公開 oEmbed / FxTwitter JSON API + 純 Python `urllib`（免 Key、MIT 授權）",
        "建議建立免費替代 `free-web-fetch` 並歸檔淘汰付費 Copilot Plus 技能",
    ),
    "generate-image": (
        "優先改用倉庫既有 `skills/gemini-native-draw`（Gemini 免費層）或 `archify`（零依賴 HTML+SVG 圖表）",
        "可移除 OpenAI 付費路徑，改保留免費 Gemini 路徑或整合至 `gemini-native-draw`",
    ),
}

TS_LINE_RE = re.compile(r"^-\s*\[(20\d{2}-\d{2}-\d{2})(?:\s+\d{2}:\d{2})?\]\s*(.*)$")

DEFAULT_POINTER = """# Ground Control 3.0 全生態治理、雙 Key 熔斷、技能清查與 GitHub Pages 面板規範
每次啟動對話或執行任務時，請嚴格遵守 **母資料夾隔離原則**、**雙腦洞額度分工**、**90% 預警 / 95% 切換 `switch-key free`**、**Hindsight 避坑記憶層**、**紅黃綠三色風險閘門**、**兩階段技能清查 (`skill-sanitize`)** 與 **Maker / Checker Gate 00–07**：

## 1. 完整啟動讀取順序（強制）
1. `ground-control/data-map.md`（唯一資料地圖與母資料夾隔離邊界）
2. `ground-control/MISSION.md`（SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線）
3. `ground-control/LESSONS_LEARNED.md`（長期避坑與反思記憶庫：環境事實、歷史教訓與強制護欄）
4. `ground-control/DUAL_BRAIN_WORKFLOW.md`（雙腦洞額度節流與 90% 預警 / 95% `switch-key free` 零延遲切換）
5. `ground-control/ROLES_AND_PERMISSIONS.md` 與 `ground-control/GATE_PROTOCOL.md`（三色風險閘門、雙軌隔離與 Gate 00–07）
6. `ground-control/STATE.md`（雲端派工看板）與 `ground-control/INBOX.md`（本地回報收件匣）
7. `ground-control/SKILL_INDEX.md`（全生態唯讀技能總表；對應 GitHub Pages 首頁 `index.html` 與離線面板 `skill-dashboard.html`，點擊技能名稱即可一鍵複製雲端 AI 喚起指令）

## 2. 額度守衛、三色閘門與兩階段技能清查鐵律
- **90% 預警 / 95% 強制切換免費 Key**：額度達 90% 告警；達 95% 立即執行 `python ground-control/gc_engine.py switch-key free`（查狀態用 `switch-key status`，全程遮罩不印明文）。
- **金鑰防外洩紅線 (`G00-SEC-001`)**：`.gitignore` 必須排除 `.env`、`.env.local`、`*.key`，嚴禁於工作樹寫入明文 `AIza` 金鑰；違規即由 Checker 裁決 `BLOCKED`。
- **技能安裝前審查硬規則 (`G00-SEC-002`)**：導入任何外部技能（`skills.sh` / `npx` / GitHub / ZIP / 貼上 `SKILL.md`）前必依 `rules/skill-preinstall-audit.md` 執行三關審查（查來源 → 逐檔審內容、禁跑檔內指令 → 隔離跑 `python3 skill-dashboard/scripts/audit_skills_security.py --target <暫存路徑> --strict` 產出審查單），命中 `.exe`/`.ps1` 載荷、`irm|iex`/`curl|sh`、憑證竊取或隱蔽混淆一律 `BLOCKED` 拒裝，未經 `[RED-WAIT-GM]` 核准嚴禁落盤或 `save_skill`。
- **兩階段技能清查 (`skill-sanitize`)**：
  1. 先執行 `python ground-control/gc_engine.py skill-sanitize --scan`（唯讀盤點資安／重複／付費／無說明檔，產出 `docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md` 並於 `STATE.md` 掛 `[RED-WAIT-GM] [SANITIZE-CLEANUP]`）。
  2. 嚴禁未核准刪除！待 GM 審閱並執行 `python ground-control/gc_engine.py approve SANITIZE-CLEANUP` 轉為 `[APPROVED]` 後，方可執行 `python ground-control/gc_engine.py skill-sanitize --execute`（一律先完整移至 `_archive/YYYY-MM-DD_sanitize/` 確保可還原，並自動更新白名單與雙頁面板）。
- **🟢 `[GREEN]`** 自主處理 ｜ **🟡 `[YELLOW]`** 整理提醒 GM ｜ **🔴 `[RED-WAIT-GM]` / `[WAIT-GM]`** 強制暫停待 `approve`。
- **權責分離、隱私保護與強制交接**：Maker 嚴禁自簽 `PASS`；公開頁面 `index.html` 與 `skill-dashboard.html` 必須遮罩本機帳號路徑（`~/...`）且禁載外部 CDN；每次完工須於 `docs/handoffs/02-outbox/` 產出首行帶 `STATUS: DONE` / `STATUS: STOP` / `STATUS: WAIT-GM` 之交接單。

## 3. 完工全自動一條龍（雙頁面板刷新 ＋ 唯讀審查 ＋ 記憶健檢 ＋ 推送上雲）
1. `python skill-dashboard/scripts/build_dashboard.py`
2. `python ground-control/gc_engine.py switch-key status`
3. `python ground-control/gc_engine.py check`
4. `python ground-control/gc_engine.py mem-audit`
5. `python ground-control/gc_engine.py audit`
6. `python ground-control/gc_engine.py handoff`
7. `python ground-control/gc_engine.py inbox "AGY-Maker" "<任務編號>" "<自檢與 Checker PASS 摘要>"`
"""

DEFAULT_STATE = """# CURRENT GROUND STATE
- **Active Lock**: `NONE`
- **Last Sync**: `AUTO-HEAL`

## 🎯 進行中任務 (In-Progress)
- （尚無進行中派工）

## 📌 下一步交接指令 (Next Action Prompt)
> 請先依序讀取 data-map.md、MISSION.md、LESSONS_LEARNED.md、DUAL_BRAIN_WORKFLOW.md、ROLES_AND_PERMISSIONS.md、GATE_PROTOCOL.md、STATE.md、INBOX.md 與 SKILL_INDEX.md。
"""

DEFAULT_INBOX = """# PM INBOX (本機執行官回報收件匣)
> **規則**：本機端執行完任務後透過 `gc_engine.py inbox` 附加於此；雲端 PM 驗收並更新 `STATE.md` 後清空已處理項目。

## 📥 待驗收回報 (Pending Review)
"""


def run_git(args: List[str], cwd: Path = REPO_DIR) -> Tuple[int, str, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except FileNotFoundError:
        return 127, "", "git executable not found"
    except OSError as exc:
        return 1, "", str(exc)


def append_line(path: Path, line: str, header_if_new: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        content = header_if_new
        if content and not content.endswith("\n"):
            content += "\n"
        path.write_text(content + line + "\n", encoding="utf-8")
        return

    existing = path.read_text(encoding="utf-8", errors="replace")
    prefix = "" if (not existing or existing.endswith("\n")) else "\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(f"{prefix}{line}\n")


def regenerate_dashboard() -> Tuple[bool, str]:
    builder = REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py"
    if not builder.exists():
        return False, f"找不到面板生成器：{builder}"
    try:
        proc = subprocess.run(
            [sys.executable, str(builder)],
            cwd=str(REPO_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode == 0:
            return True, proc.stdout.strip() or "已重新生成雙頁技能面板與索引"
        return False, proc.stderr.strip() or proc.stdout.strip() or f"exit={proc.returncode}"
    except OSError as exc:
        return False, str(exc)


def check_python_ast_readonly(py_path: Path) -> Tuple[bool, str]:
    """Pure read-only Python syntax check using ast.parse (writes zero .pyc files)."""
    try:
        src = py_path.read_text(encoding="utf-8", errors="replace")
        ast.parse(src, filename=str(py_path))
        return True, ""
    except SyntaxError as exc:
        return False, f"line {exc.lineno}: {exc.msg}"
    except OSError as exc:
        return False, str(exc)


def mask_path_display(path: Path) -> str:
    """Mask local home directory / username for safe display in reports."""
    home = Path.home()
    try:
        return "~/" + path.resolve().relative_to(home.resolve()).as_posix()
    except Exception:
        pass
    try:
        return path.resolve().relative_to(REPO_DIR.resolve()).as_posix()
    except Exception:
        return LEAKED_PATH_RE.sub("~", path.as_posix())


def mask_api_key(val: str) -> str:
    """Strictly mask API key to first 6 and last 4 chars; never print full plaintext."""
    v = val.strip().strip("\"'")
    if not v or v.startswith("請填入"):
        return "(尚未設定／範本佔位)"
    if len(v) <= 10:
        return "******(過短已遮罩)"
    return f"{v[:6]}...{v[-4:]}"


def parse_env_file(path: Path) -> Tuple[List[str], Dict[str, str]]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    data: Dict[str, str] = {}
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        data[k.strip()] = v.strip()
    return lines, data


def write_env_updates(path: Path, updates: Dict[str, str]) -> None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []
    remaining = dict(updates)
    new_lines: List[str] = []
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#") and "=" in s:
            k = s.split("=", 1)[0].strip()
            if k in remaining:
                new_lines.append(f"{k}={remaining.pop(k)}")
                continue
        new_lines.append(ln)
    for k, v in remaining.items():
        new_lines.append(f"{k}={v}")
    path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def cmd_switch_key(mode: str) -> int:
    """Zero-latency switch between paid and free Gemini API keys in local .env (never prints plaintext)."""
    if not ENV_FILE.exists():
        if ENV_EXAMPLE_FILE.exists():
            ENV_FILE.write_text(ENV_EXAMPLE_FILE.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
            print("ℹ️ 偵測到本機尚無 .env，已自動從 .env.example 初始化（此檔案受 .gitignore 保護不推上雲）。")
        else:
            ENV_FILE.write_text(DEFAULT_ENV_TEMPLATE, encoding="utf-8")
            print("ℹ️ 偵測到本機尚無 .env，已建立預設範本。")

    _, env_data = parse_env_file(ENV_FILE)
    current_mode = env_data.get("GEMINI_KEY_MODE", "unknown")
    active_key = env_data.get("GEMINI_API_KEY", "")
    paid_key = env_data.get("GEMINI_API_KEY_PAID", "")
    free_key = env_data.get("GEMINI_API_KEY_FREE", "")

    if mode == "status":
        print("=== Ground Control 雙 API Key 狀態 (MASKED) ===")
        print(f"  - 目前模式 (GEMINI_KEY_MODE)      : {current_mode}")
        print(f"  - 啟用金鑰 (GEMINI_API_KEY)       : {mask_api_key(active_key)}")
        print(f"  - 付費備源 (GEMINI_API_KEY_PAID)  : {mask_api_key(paid_key)}")
        print(f"  - 免費備源 (GEMINI_API_KEY_FREE)  : {mask_api_key(free_key)}")
        return 0

    if mode == "free":
        if not free_key:
            print("❌ .env 中缺少 GEMINI_API_KEY_FREE 欄位，請先填入純免費專案金鑰。")
            return 1
        write_env_updates(ENV_FILE, {"GEMINI_KEY_MODE": "free", "GEMINI_API_KEY": free_key})
        print(f"🟢 已零延遲切換至 [FREE] 純免費金鑰模式 | 識別碼：{mask_api_key(free_key)}")
        return 0

    if mode == "paid":
        if not paid_key:
            print("❌ .env 中缺少 GEMINI_API_KEY_PAID 欄位，請先填入計費專案金鑰。")
            return 1
        write_env_updates(ENV_FILE, {"GEMINI_KEY_MODE": "paid", "GEMINI_API_KEY": paid_key})
        print(f"🔵 已零延遲切換至 [PAID] 計費金鑰模式 | 識別碼：{mask_api_key(paid_key)}")
        return 0

    print(f"❌ 不支援的模式：{mode}（僅支援 paid / free / status）")
    return 1


def flag_task_in_state(task_tag: str, task_line: str) -> bool:
    """Idempotently insert a [RED-WAIT-GM] task into STATE.md under In-Progress."""
    state_path = GC_DIR / "STATE.md"
    if not state_path.exists():
        state_path.write_text(DEFAULT_STATE, encoding="utf-8")

    lines = state_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for ln in lines:
        if task_tag in ln and ("[RED-WAIT-GM]" in ln or "[WAIT-GM]" in ln):
            return False

    inserted = False
    new_lines: List[str] = []
    for ln in lines:
        new_lines.append(ln)
        if not inserted and "進行中任務" in ln and ln.strip().startswith("##"):
            new_lines.append(task_line)
            inserted = True

    if not inserted:
        new_lines.append("")
        new_lines.append("## 🎯 進行中任務 (In-Progress)")
        new_lines.append(task_line)

    state_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return True


def collect_all_skill_entries() -> List[Dict[str, object]]:
    """Read-only inventory of repo and local skill directories for skill-sanitize."""
    home = Path.home()
    roots: List[Tuple[str, Path, bool, bool]] = [
        ("雲端倉庫 (Central)", REPO_DIR, True, True),
    ]
    if (REPO_DIR / "skills").is_dir():
        roots.append(("雲端倉庫 (Central/skills)", REPO_DIR / "skills", True, False))
    roots.extend(
        [
            ("本機技能 (Gemini)", home / ".gemini" / "skills", False, False),
            ("本機技能 (Claude)", home / ".claude" / "skills", False, False),
            ("本機技能 (Codex)", home / ".codex" / "skills", False, False),
            ("本機技能 (Muse)", home / ".muse" / "skills", False, False),
            ("本機技能 (Agents)", home / ".agents" / "skills", False, False),
            ("本機技能 (Antigravity)", home / ".antigravity" / "skills", False, False),
        ]
    )

    repo_resolved = REPO_DIR.resolve()
    central_skills_resolved = (REPO_DIR / "skills").resolve()
    items: List[Dict[str, object]] = []
    for origin, root_path, in_repo, is_repo_root in roots:
        if not root_path.exists() or not root_path.is_dir():
            continue
        if not in_repo and root_path.is_symlink():
            try:
                rres = root_path.resolve()
                if rres == central_skills_resolved or rres == repo_resolved or repo_resolved in rres.parents:
                    continue
            except OSError:
                pass
        try:
            subdirs = sorted(root_path.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue

        for sub in subdirs:
            if not sub.is_dir() or sub.name.startswith(".") or sub.name in EXCLUDED_SCAN_DIRS:
                continue
            if is_repo_root and sub.name == "skills":
                continue
            if not in_repo and sub.is_symlink():
                try:
                    sres = sub.resolve()
                    if sres == central_skills_resolved or repo_resolved in sres.parents:
                        continue
                except OSError:
                    pass

            skill_md = sub / "SKILL.md"
            readme_md = sub / "README.md"
            doc_file = skill_md if skill_md.exists() else (readme_md if readme_md.exists() else None)
            doc_text = ""
            if doc_file:
                try:
                    doc_text = doc_file.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    doc_text = ""

            # Count contained files (non-recursive + recursive)
            try:
                all_files = [f for f in sub.rglob("*") if f.is_file()]
            except OSError:
                all_files = []

            rel_repo_path = ""
            if in_repo:
                try:
                    rel_repo_path = sub.resolve().relative_to(REPO_DIR.resolve()).as_posix()
                except Exception:
                    rel_repo_path = sub.name

            items.append(
                {
                    "name": sub.name,
                    "norm_key": sub.name.lower().replace("-", "").replace("_", ""),
                    "origin": origin,
                    "in_repo": in_repo,
                    "is_repo_root": is_repo_root,
                    "abs_path": sub,
                    "display_path": rel_repo_path if in_repo else mask_path_display(sub),
                    "rel_repo_path": rel_repo_path,
                    "has_doc": bool(doc_file and doc_text.strip()),
                    "doc_len": len(doc_text.strip()),
                    "doc_text": doc_text,
                    "file_count": len(all_files),
                    "files": all_files,
                }
            )
    return items


def cmd_skill_sanitize(execute_mode: bool) -> int:
    """Two-stage Skill Sanitize Engine: --scan (read-only) & --execute (GM-approved archival)."""
    if execute_mode:
        return _skill_sanitize_execute()
    return _skill_sanitize_scan()


def _skill_sanitize_scan() -> int:
    print("=== Ground Control 技能資安／重複／收費／無說明檔唯讀清查 (skill-sanitize --scan) ===")
    entries = collect_all_skill_entries()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # (A) Security hazards scan across SKILL.md + scripts
    security_findings: List[Dict[str, str]] = []
    script_exts = {".md", ".py", ".sh", ".bash", ".js", ".ts", ".ps1", ".cmd", ".bat"}
    for ent in entries:
        hits: List[str] = []
        for fpath in ent["files"]:
            if fpath.suffix.lower() not in script_exts:
                continue
            try:
                if fpath.stat().st_size > 1_000_000:
                    continue
                txt = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for code, label, pat in SECURITY_PATTERNS:
                if pat.search(txt):
                    hits.append(f"{code}({label} @ {fpath.name})")
        if hits:
            unique_hits = sorted(set(hits))
            security_findings.append(
                {
                    "name": str(ent["name"]),
                    "path": str(ent["display_path"]),
                    "in_repo": "是" if ent["in_repo"] else "本機",
                    "risks": "；".join(unique_hits[:4]),
                    "action": "人工複核腳本安全性（確認非破壞性或移入 _archive/）",
                }
            )

    # (B) Duplicate skill groups (normalized name & stem similarity)
    groups: Dict[str, List[Dict[str, object]]] = {}
    for ent in entries:
        groups.setdefault(str(ent["norm_key"]), []).append(ent)

    dup_findings: List[Dict[str, str]] = []
    archive_candidates: List[Dict[str, str]] = []

    for norm_key, grp in sorted(groups.items()):
        if len(grp) < 2:
            continue
        # Pick primary: prefer in_repo + has_doc + longest doc_text
        ranked = sorted(
            grp,
            key=lambda e: (1 if e["in_repo"] else 0, 1 if e["has_doc"] else 0, int(e["doc_len"])),
            reverse=True,
        )
        primary = ranked[0]
        for dup in ranked[1:]:
            if dup["in_repo"]:
                suggestion = f"建議合併淘汰（歸檔至 `_archive/`，保留主技能 `{primary['display_path']}`）"
                archive_candidates.append(
                    {
                        "rel_repo_path": str(dup["rel_repo_path"]),
                        "name": str(dup["name"]),
                        "reason": f"重複技能（主版本為 {primary['display_path']}）",
                    }
                )
            else:
                suggestion = f"本機重複副本（保留 `{primary['display_path']}`；屬外部目錄僅提醒人工確認，不自動刪）"
            dup_findings.append(
                {
                    "group": norm_key,
                    "primary": f"{primary['display_path']} ({primary['origin']})",
                    "duplicate": f"{dup['display_path']} ({dup['origin']})",
                    "suggestion": suggestion,
                }
            )

    # (C) Paid / commercial API skills (excluding false-positive bare "pro")
    paid_findings: List[Dict[str, str]] = []
    free_alt_create: List[Dict[str, str]] = []
    for ent in entries:
        doc_text = str(ent["doc_text"])
        if not doc_text:
            continue
        m = PAID_DEPENDENCY_RE.search(doc_text)
        if not m:
            continue
        name = str(ent["name"])
        alt_desc, action = FREE_ALTERNATIVE_MAP.get(
            name,
            ("尚無內建免費替代，建議改寫為純 Python 標準庫＋免費層或淘汰", "建議歸檔淘汰（若確認無免費替代）"),
        )
        paid_findings.append(
            {
                "name": name,
                "path": str(ent["display_path"]),
                "evidence": m.group(0),
                "alternative": alt_desc,
                "action": action,
            }
        )
        if ent["in_repo"] and name in {"copilot-youtube-transcript", "copilot-fetch-x"}:
            archive_candidates.append(
                {
                    "rel_repo_path": str(ent["rel_repo_path"]),
                    "name": name,
                    "reason": f"強制付費授權（{m.group(0)}）；替代方案：{alt_desc}",
                }
            )
            if name == "copilot-fetch-x":
                free_alt_create.append(
                    {
                        "rel_repo_path": "skills/free-web-fetch/SKILL.md",
                        "replaces": "skills/copilot-fetch-x",
                        "description": "免費、MIT 授權、免 Key 的公開網頁與社群貼文（oEmbed / 公開 JSON）純 Python 讀取技能，取代付費 Copilot Plus。",
                    }
                )

    # (D) Missing documentation skills vs known structural architecture dirs
    structural_whitelist: List[str] = []
    missing_doc_findings: List[Dict[str, str]] = []
    for ent in entries:
        if ent["has_doc"]:
            continue
        name = str(ent["name"])
        if ent["is_repo_root"] and name in KNOWN_STRUCTURAL_DIRS:
            structural_whitelist.append(name)
            missing_doc_findings.append(
                {
                    "name": name,
                    "path": str(ent["display_path"]),
                    "files": str(ent["file_count"]),
                    "kind": "已知架構子目錄",
                    "action": "加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除）",
                }
            )
        else:
            missing_doc_findings.append(
                {
                    "name": name,
                    "path": str(ent["display_path"]),
                    "files": str(ent["file_count"]),
                    "kind": "無說明檔空殼目錄",
                    "action": "建議歸檔刪除至 `_archive/`（可隨時還原）" if ent["in_repo"] else "本機缺說明檔，建議人工補齊或移除",
                }
            )
            if ent["in_repo"]:
                archive_candidates.append(
                    {
                        "rel_repo_path": str(ent["rel_repo_path"]),
                        "name": name,
                        "reason": f"無 SKILL.md / README.md 空殼目錄（檔數={ent['file_count']}）",
                    }
                )

    # Deduplicate archive candidates by rel_repo_path
    dedup_archive: List[Dict[str, str]] = []
    seen_arch: set[str] = set()
    for item in archive_candidates:
        rp = item["rel_repo_path"]
        if rp and rp not in seen_arch:
            seen_arch.add(rp)
            dedup_archive.append(item)

    # Build Markdown Report (first line MUST be STATUS: WAIT-GM)
    lines: List[str] = [
        "STATUS: WAIT-GM",
        "",
        "# 🛡️ 全倉庫技能資安、重複、收費與無說明檔清查報告 (`SKILL_SANITIZE_REPORT`)",
        f"- **清查時間**：{now_str}",
        f"- **掃描總數**：{len(entries)} 個技能／目錄（全程唯讀，未刪除任何檔案）",
        f"- **清查統計**：資安提醒 {len(security_findings)} ｜ 重複項 {len(dup_findings)} ｜ 付費項 {len(paid_findings)} ｜ 無說明檔 {len(missing_doc_findings)}",
        "",
        "## (A) 資訊安全漏洞與高危評估",
    ]
    if not security_findings:
        lines.append("- ✅ 未檢出高危破壞指令、動態執行或明文金鑰外洩。")
    else:
        lines.extend(["| 技能名稱 | 位置 | 歸屬 | 偵測風險特徵 | 處理建議 |", "| :--- | :--- | :--- | :--- | :--- |"])
        for f in security_findings:
            lines.append(f"| `{f['name']}` | `{f['path']}` | {f['in_repo']} | {f['risks']} | {f['action']} |")

    lines.extend(["", "## (B) 疑似重複技能組別"])
    if not dup_findings:
        lines.append("- ✅ 未發現重複技能。")
    else:
        lines.extend(["| 重複群組 | 建議保留主技能 | 疑似重複副本 | 處理建議 |", "| :--- | :--- | :--- | :--- |"])
        for f in dup_findings:
            lines.append(f"| `{f['group']}` | `{f['primary']}` | `{f['duplicate']}` | {f['suggestion']} |")

    lines.extend(["", "## (C) 真正收費／強制付費 API 技能與免費安全替代方案"])
    if not paid_findings:
        lines.append("- ✅ 未發現強制付費技能（已排除英文單字含 `pro` 等純說明文字誤判）。")
    else:
        lines.extend(["| 技能名稱 | 位置 | 付費依據 | 免費開源安全替代方案 | 處理建議 |", "| :--- | :--- | :--- | :--- | :--- |"])
        for f in paid_findings:
            lines.append(f"| `{f['name']}` | `{f['path']}` | `{f['evidence']}` | {f['alternative']} | {f['action']} |")

    lines.extend(["", "## (D) 無說明檔目錄分類（架構白名單 vs 空殼淘汰）"])
    if not missing_doc_findings:
        lines.append("- ✅ 所有技能目錄均含完整說明檔。")
    else:
        lines.extend(["| 目錄名稱 | 位置 | 內含檔數 | 類型判定 | 處理建議 |", "| :--- | :--- | :--- | :--- | :--- |"])
        for f in missing_doc_findings:
            lines.append(f"| `{f['name']}` | `{f['path']}` | {f['files']} | {f['kind']} | {f['action']} |")

    lines.extend(
        [
            "",
            "## 📦 待 GM 核准之 `--execute` 執行清單（紅燈閘門保護）",
            f"- **預計加入 `build_dashboard.py` 白名單（保留不刪）**：`{', '.join(sorted(set(structural_whitelist))) or '無'}`",
            f"- **預計建立免費替代技能**：`{', '.join(a['rel_repo_path'] for a in free_alt_create) or '無'}`",
            f"- **預計移動備份至 `_archive/YYYY-MM-DD_sanitize/`（共 {len(dedup_archive)} 項）**：",
        ]
    )
    if not dedup_archive:
        lines.append("  - （無須歸檔項目）")
    else:
        for item in dedup_archive:
            lines.append(f"  - `{item['rel_repo_path']}`：{item['reason']}")

    lines.extend(
        [
            "",
            "## 🚦 GM 核准與執行指令",
            "1. 審閱無誤後核准放行：`python ground-control/gc_engine.py approve SANITIZE-CLEANUP`",
            "2. 執行可還原歸檔與重建面板：`python ground-control/gc_engine.py skill-sanitize --execute`",
        ]
    )

    SANITIZE_REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    SANITIZE_REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")

    plan_payload = {
        "generated_at": now_str,
        "whitelist_dirs": sorted(set(structural_whitelist)),
        "archive_targets": dedup_archive,
        "free_alternatives": free_alt_create,
    }
    SANITIZE_PLAN_FILE.write_text(json.dumps(plan_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    wl_str = ",".join(sorted(set(structural_whitelist))) or "無"
    arch_str = ",".join(a["rel_repo_path"] for a in dedup_archive) or "無"
    state_task = (
        f"- [ ] **[SANITIZE-CLEANUP] [RED-WAIT-GM] 核准技能清查歸檔計畫"
        f"（白名單保留：{wl_str}｜預計移至 _archive/：{arch_str}）** "
        f"| 負責人: `GM` | 狀態: 請審閱 docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md 後執行 approve SANITIZE-CLEANUP"
    )
    added = flag_task_in_state("[SANITIZE-CLEANUP]", state_task)

    print(f"📄 已產出清查報告：{SANITIZE_REPORT_FILE.relative_to(REPO_DIR)}（首行 STATUS: WAIT-GM）")
    print(f"🧾 已產出核准計畫：{SANITIZE_PLAN_FILE.relative_to(REPO_DIR)}")
    print(
        f"📊 統計：資安提醒={len(security_findings)} | 重複={len(dup_findings)} | "
        f"真付費={len(paid_findings)} | 無說明檔={len(missing_doc_findings)} | "
        f"待歸檔={len(dedup_archive)} | 白名單={len(set(structural_whitelist))}"
    )
    if added:
        print("🚨 已於 ground-control/STATE.md 掛上 [RED-WAIT-GM] [SANITIZE-CLEANUP] 任務，等待 GM 核准。")
    else:
        print("ℹ️ ground-control/STATE.md 已有待核准之 [SANITIZE-CLEANUP] 任務。")
    return 0


def _update_builder_whitelist(extra_dirs: List[str]) -> bool:
    """Safely add approved structural directories into NON_SKILL_HELPER_DIRS in build_dashboard.py."""
    if not extra_dirs:
        return False
    builder = REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py"
    if not builder.exists():
        return False
    txt = builder.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"(NON_SKILL_HELPER_DIRS\s*=\s*\{)(.*?)(\})", txt, re.DOTALL)
    if not m:
        return False
    existing = set(re.findall(r'"([^"]+)"', m.group(2)))
    merged = sorted(existing.union(extra_dirs))
    if merged == sorted(existing):
        return False
    formatted = "\n" + "".join(f'    "{d}",\n' for d in merged)
    new_txt = txt[: m.start(2)] + formatted + txt[m.end(2) :]
    builder.write_text(new_txt, encoding="utf-8")
    return True


def _skill_sanitize_execute() -> int:
    print("=== Ground Control 技能清查核准執行 (skill-sanitize --execute) ===")
    state_path = GC_DIR / "STATE.md"
    if not state_path.exists():
        print("❌ 找不到 ground-control/STATE.md，拒絕執行。")
        return 1

    state_lines = state_path.read_text(encoding="utf-8", errors="replace").splitlines()
    approved = False
    still_locked = False
    for ln in state_lines:
        if "[SANITIZE-CLEANUP]" in ln:
            if "[RED-WAIT-GM]" in ln or "[WAIT-GM]" in ln:
                still_locked = True
            elif "[APPROVED]" in ln:
                approved = True

    if still_locked or not approved:
        print("🛑 拒絕執行：[SANITIZE-CLEANUP] 尚未獲 GM 核准（仍受 [RED-WAIT-GM] 紅燈閘門保護）！")
        print("   請先檢閱 docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md，並執行：")
        print("   python ground-control/gc_engine.py approve SANITIZE-CLEANUP")
        return 1

    if not SANITIZE_PLAN_FILE.exists():
        print("❌ 找不到 ground-control/sanitize_plan.json，請先執行 skill-sanitize --scan。")
        return 1

    plan = json.loads(SANITIZE_PLAN_FILE.read_text(encoding="utf-8", errors="replace"))
    archive_root = REPO_DIR / "_archive" / f"{datetime.now().strftime('%Y-%m-%d')}_sanitize"
    archive_root.mkdir(parents=True, exist_ok=True)

    moved: List[str] = []
    for item in plan.get("archive_targets", []):
        rel_path = str(item.get("rel_repo_path", "")).strip()
        if not rel_path:
            continue
        src = (REPO_DIR / rel_path).resolve()
        # Strict parent-folder isolation guard
        try:
            src.relative_to(REPO_DIR.resolve())
        except ValueError:
            print(f"⚠️ 略過越界路徑：{rel_path}")
            continue
        if not src.exists():
            continue
        dst = archive_root / rel_path
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            shutil.rmtree(dst)
        shutil.move(str(src), str(dst))
        moved.append(rel_path)
        print(f"📦 已可還原歸檔：{rel_path} -> {dst.relative_to(REPO_DIR)}")

    created_alts: List[str] = []
    for alt in plan.get("free_alternatives", []):
        rel_p = str(alt.get("rel_repo_path", "")).strip()
        if not rel_p:
            continue
        target = REPO_DIR / rel_p
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                "---\n"
                "name: free-web-fetch\n"
                f"description: {alt.get('description', '免費免 Key 網頁內容擷取技能')}\n"
                "license: MIT\n"
                "---\n\n"
                "# Free Web Fetch（免費免 Key 公開網頁／社群貼文擷取技能）\n\n"
                "取代付費 Copilot Plus 擷取技能，全面採用純 Python 標準庫 `urllib.request` 與公開 oEmbed／JSON 介面（免 API Key、免訂閱）。\n",
                encoding="utf-8",
            )
            created_alts.append(rel_p)
            print(f"🌱 已建立免費安全替代技能：{rel_p}")

    wl_updated = _update_builder_whitelist(list(plan.get("whitelist_dirs", [])))
    if wl_updated:
        print(f"🛡️ 已將結構白名單寫入 build_dashboard.py：{', '.join(plan.get('whitelist_dirs', []))}")

    ok, detail = regenerate_dashboard()
    if ok:
        print(f"🔄 已重新生成雙頁面板與索引：\n{detail}")
    else:
        print(f"⚠️ 面板重建警示：{detail}")

    now = datetime.now()
    log_path = LOGS_DIR / f"{now.strftime('%Y-%m')}.md"
    append_line(
        log_path,
        f"- [{now.strftime('%Y-%m-%d %H:%M')}] [AGY-Sanitize] [SANITIZE-CLEANUP] "
        f"歸檔 {len(moved)} 項至 {archive_root.relative_to(REPO_DIR)}，新建免費替代 {len(created_alts)} 項，更新白名單={wl_updated}",
    )
    print("✅ skill-sanitize --execute 核准執行完成！")
    return 0


def scan_secret_leaks_readonly() -> Tuple[List[str], List[str]]:
    """
    Read-only security audit for G00-SEC-001:
    Returns (gitignore_or_tracking_issues, leaked_key_files).
    """
    issues: List[str] = []
    leaked_files: List[str] = []

    if not GITIGNORE_FILE.exists():
        issues.append("缺失根目錄 .gitignore")
    else:
        gi_lines = {ln.strip() for ln in GITIGNORE_FILE.read_text(encoding="utf-8", errors="replace").splitlines()}
        missing_gi = [rule for rule in REQUIRED_GITIGNORE_RULES if rule not in gi_lines]
        if missing_gi:
            issues.append(f".gitignore 缺少資安排除規則：{', '.join(missing_gi)}")

    if (REPO_DIR / ".git").exists():
        rc, out, _ = run_git(["ls-files", ".env", ".env.local"])
        if rc == 0 and out.strip():
            issues.append(f"敏感檔已被 Git 追蹤（請立即 git rm --cached）：{out.strip()}")

    skip_dirs = {".git", "__pycache__", "node_modules", "_archive"}
    skip_files = {".env", ".env.local"}
    for path in REPO_DIR.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.name in skip_files or path.suffix.lower() == ".key":
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
            txt = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if REAL_API_KEY_RE.search(txt):
            leaked_files.append(str(path.relative_to(REPO_DIR)))

    return issues, leaked_files


def scan_handoff_boxes() -> Dict[str, object]:
    """Read-only scan of docs/handoffs/01-inbox and 02-outbox *.md first-line STATUS."""
    totals = {"DONE": 0, "STOP": 0, "WAIT-GM": 0, "INVALID": 0}
    boxes: Dict[str, List[Dict[str, str]]] = {"01-inbox": [], "02-outbox": []}

    for box_name, box_dir in [("01-inbox", HANDOFF_INBOX_DIR), ("02-outbox", HANDOFF_OUTBOX_DIR)]:
        if not box_dir.exists() or not box_dir.is_dir():
            continue
        for md in sorted(box_dir.glob("*.md"), key=lambda p: p.name.lower()):
            try:
                lines = md.read_text(encoding="utf-8", errors="replace").splitlines()
                first_line = lines[0].strip() if lines else ""
            except OSError:
                first_line = ""
            status = VALID_HANDOFF_STATUSES.get(first_line, "INVALID")
            totals[status] += 1
            boxes[box_name].append(
                {
                    "file": str(md.relative_to(REPO_DIR)),
                    "first_line": first_line or "(empty)",
                    "status": status,
                }
            )

    return {"totals": totals, "boxes": boxes}


def cmd_mem_audit() -> int:
    """Read-only weekly memory health audit (Keep / Suggest Merge / Suggest Archive)."""
    cutoff = datetime.now() - timedelta(days=30)
    keep_items: List[str] = []
    merge_items: List[str] = []
    archive_items: List[str] = []

    state_path = GC_DIR / "STATE.md"
    if state_path.exists():
        for ln in state_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            if s.startswith("- [x]") or s.startswith("- [X]"):
                archive_items.append(f"[STATE.md 已結案未清理] {s[:90]}")
            elif s.startswith("- [ ]"):
                keep_items.append(f"[STATE.md 進行中] {s[:90]}")

    if LESSONS_FILE.exists():
        seen_lessons: Dict[str, str] = {}
        for ln in LESSONS_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            m = TS_LINE_RE.match(s)
            if not m:
                continue
            date_str, body = m.group(1), m.group(2)
            norm = re.sub(r"[\W_]+", "", body.lower())
            if norm in seen_lessons:
                merge_items.append(f"[LESSONS_LEARNED.md 重複條目] {s[:90]}（與 {seen_lessons[norm]} 重複）")
            else:
                seen_lessons[norm] = date_str
                try:
                    dt = datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    dt = datetime.now()
                if dt < cutoff:
                    archive_items.append(f"[LESSONS_LEARNED.md 逾30天] {s[:90]}")
                else:
                    keep_items.append(f"[LESSONS_LEARNED.md 有效] {s[:90]}")

    inbox_path = GC_DIR / "INBOX.md"
    if inbox_path.exists():
        for ln in inbox_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            m = TS_LINE_RE.match(s)
            if not m:
                continue
            date_str = m.group(1)
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                dt = datetime.now()
            if dt < cutoff:
                archive_items.append(f"[INBOX.md 逾30天未清空] {s[:90]}")
            else:
                keep_items.append(f"[INBOX.md 待驗收] {s[:90]}")

    if LOGS_DIR.exists():
        for log_file in sorted(LOGS_DIR.glob("*.md"), key=lambda p: p.name.lower()):
            old_count = 0
            recent_count = 0
            for ln in log_file.read_text(encoding="utf-8", errors="replace").splitlines():
                m = TS_LINE_RE.match(ln.strip())
                if not m:
                    continue
                try:
                    dt = datetime.strptime(m.group(1), "%Y-%m-%d")
                except ValueError:
                    dt = datetime.now()
                if dt < cutoff:
                    old_count += 1
                else:
                    recent_count += 1
            if old_count > 0:
                archive_items.append(f"[logs/{log_file.name}] 含 {old_count} 筆超過 30 天歷史紀錄（建議歸檔至 _archive/）")
            if recent_count > 0:
                keep_items.append(f"[logs/{log_file.name}] 含 {recent_count} 筆 30 天內活躍日誌")

    print("=== 《每週記憶健檢與審核待確認清單》(MEM-AUDIT · 唯讀掃描) ===")
    print(f"健檢時間：{datetime.now().strftime('%Y-%m-%d %H:%M')} | 30 天基準日：{cutoff.strftime('%Y-%m-%d')}")
    print("原則：Step 1 先檢查、不直接修改記憶檔；你點頭 (approve)，AI 才能更新。\n")

    print(f"### 🟢 保留 (Keep) - 共 {len(keep_items)} 項")
    for it in keep_items[:12]:
        print(f"  - {it}")
    if len(keep_items) > 12:
        print(f"  - ...（另有 {len(keep_items) - 12} 項有效紀錄保留）")

    print(f"\n### 🟡 建議合併 (Suggest Merge) - 共 {len(merge_items)} 項")
    if not merge_items:
        print("  - （無重複條目）")
    for it in merge_items:
        print(f"  - {it}")

    print(f"\n### 🔴 建議歸檔淘汰 (Suggest Archive) - 共 {len(archive_items)} 項")
    if not archive_items:
        print("  - （無過期 [x] 任務或逾 30 天紀錄）")
    for it in archive_items:
        print(f"  - {it}")

    if merge_items or archive_items:
        task_line = (
            f"- [ ] **[MEM-AUDIT] [RED-WAIT-GM] 審核每週記憶健檢清單"
            f"（建議合併 {len(merge_items)} 項／建議歸檔淘汰 {len(archive_items)} 項）** "
            f"| 負責人: `GM` | 狀態: 等待 GM 執行 approve 點頭放行"
        )
        added = flag_task_in_state("[MEM-AUDIT]", task_line)
        if added:
            print("\n🚨 已於 ground-control/STATE.md 自動掛上 [RED-WAIT-GM] 審核任務，等待 GM 執行 approve 點頭核准。")
        else:
            print("\nℹ️ ground-control/STATE.md 已有待審核之 [MEM-AUDIT] [RED-WAIT-GM] 任務，等待 GM 核准。")
    else:
        print("\n✅ 記憶庫健康無過期或重複項目，無需清理，未動用任何寫入。")
    return 0


def cmd_learn(defect_id: str, root_cause: str, guardrail: str) -> int:
    """Append a resolved defect lesson into the Experiences section of LESSONS_LEARNED.md."""
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M")
    ym_str = now.strftime("%Y-%m")
    lesson_line = f"- [{now_str}] [{defect_id}] 原因：{root_cause} ｜ 避坑規則：{guardrail}"

    if not LESSONS_FILE.exists():
        LESSONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        LESSONS_FILE.write_text(
            "# LESSONS LEARNED: 長期避坑與反思記憶庫 (Hindsight Memory Layer)\n\n"
            "## 1. 環境事實 (Facts)\n\n"
            "## 2. 歷史經驗教訓 (Experiences)\n"
            f"{lesson_line}\n\n"
            "## 3. 強制避坑規則 (Guardrails)\n",
            encoding="utf-8",
        )
    else:
        lines = LESSONS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        insert_idx = None
        for idx, ln in enumerate(lines):
            if ln.strip().startswith("## 3."):
                insert_idx = idx
                break
        if insert_idx is not None:
            while insert_idx > 0 and lines[insert_idx - 1].strip() == "":
                insert_idx -= 1
            lines.insert(insert_idx, lesson_line)
            if insert_idx + 1 < len(lines) and lines[insert_idx + 1].strip() != "":
                lines.insert(insert_idx + 1, "")
            LESSONS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        else:
            append_line(LESSONS_FILE, lesson_line)

    log_path = LOGS_DIR / f"{ym_str}.md"
    append_line(log_path, f"- [{now_str}] [Hindsight-Learn] [{defect_id}] {root_cause} -> {guardrail}")
    print(f"🧠 已將經驗寫入記憶庫：{LESSONS_FILE.relative_to(REPO_DIR)}")
    print(f"   {lesson_line}")
    return 0


def cmd_handoff() -> int:
    """Scan docs/handoffs/01-inbox and 02-outbox *.md first-line status markers."""
    data = scan_handoff_boxes()
    totals = data["totals"]
    boxes = data["boxes"]

    print("=== Ground Control 跨代理交接信箱掃描 (HANDOFF) ===")
    for box_name in ("01-inbox", "02-outbox"):
        items = boxes[box_name]
        print(f"\n[{box_name}] 共 {len(items)} 份交接檔：")
        if not items:
            print("  - （目前無 .md 交接檔）")
        for it in items:
            print(f"  - [{it['status']}] {it['file']} | 首行: {it['first_line']}")

    print(
        f"\n📊 狀態統計：DONE={totals['DONE']} | STOP={totals['STOP']} | "
        f"WAIT-GM={totals['WAIT-GM']} | INVALID={totals['INVALID']}"
    )
    if totals["INVALID"] > 0:
        print("⚠️ 發現不符合首行 STATUS 規範之交接檔，請改為 STATUS: DONE / STATUS: STOP / STATUS: WAIT-GM。")
        return 1
    print("✅ 所有交接檔首行狀態均符合規範。")
    return 0


def cmd_check() -> int:
    """Strict READ-ONLY Checker mode: inspects security (G00-SEC-001) + Gate 00-07 compliance and outputs JSON."""
    defects: List[Dict[str, str]] = []
    checks_total = 11
    checks_passed = 0
    security_blocked = False

    def add_defect(defect_id: str, gate: str, severity: str, target: str, message: str) -> None:
        defects.append(
            {
                "id": defect_id,
                "gate": gate,
                "severity": severity,
                "status": "OPEN",
                "target": target,
                "message": message,
            }
        )

    # Check 0 (G00-SEC-001): Key leak & .gitignore / git tracking security gate -> BLOCKED on violation
    sec_issues, leaked_files = scan_secret_leaks_readonly()
    if sec_issues or leaked_files:
        security_blocked = True
        details = list(sec_issues)
        if leaked_files:
            details.append(f"偵測到疑似明文 AIza 金鑰外洩檔案：{', '.join(leaked_files[:5])}")
        add_defect(
            "G00-SEC-001",
            "Gate 00 (Security)",
            "CRITICAL",
            ", ".join(leaked_files) if leaked_files else ".gitignore / .env",
            "；".join(details),
        )
    else:
        checks_passed += 1

    # Check 1 (G00-001): All REQUIRED_FILES exist and are non-empty
    missing_core = [str(p.relative_to(REPO_DIR)) for p in REQUIRED_FILES if not p.exists() or p.stat().st_size == 0]
    if missing_core:
        add_defect("G00-001", "Gate 00", "HIGH", ", ".join(missing_core), "缺失或空白的核心治理／資安範本／雙腦洞／首頁必要檔案")
    else:
        checks_passed += 1

    # Check 2 (G00-002): Unresolved Git conflict markers
    conflict_targets: List[str] = []
    for p in [*REQUIRED_FILES, *ENTRY_FILES]:
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="replace")
            if "<<<<<<<" in txt and ">>>>>>>" in txt:
                conflict_targets.append(str(p.relative_to(REPO_DIR)))
    if conflict_targets:
        add_defect("G00-002", "Gate 00", "CRITICAL", ", ".join(conflict_targets), "偵測到未解決之 Git 衝突標記")
    else:
        checks_passed += 1

    # Check 3 (G01-001): All 4 unified entry files contain GC 3.0 + switch-key + skill-sanitize + index.html tokens
    required_tokens = [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "DUAL_BRAIN_WORKFLOW.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
        "SKILL_INDEX.md",
        "index.html",
        "switch-key free",
        "skill-sanitize",
        "docs/handoffs/02-outbox/",
        "[RED-WAIT-GM]",
        "mem-audit",
        "Maker",
        "Checker",
    ]
    bad_entries: List[str] = []
    for ef in ENTRY_FILES:
        if not ef.exists() or ef.stat().st_size == 0:
            bad_entries.append(str(ef.relative_to(REPO_DIR)))
            continue
        txt = ef.read_text(encoding="utf-8", errors="replace")
        if not all(tok in txt for tok in required_tokens):
            bad_entries.append(str(ef.relative_to(REPO_DIR)))
    if bad_entries:
        add_defect(
            "G01-001",
            "Gate 01",
            "HIGH",
            ", ".join(bad_entries),
            "入口規範檔缺失或未完整納入 GC 3.0、switch-key、skill-sanitize 與 index.html 面板規範",
        )
    else:
        checks_passed += 1

    # Check 4 (G05-001): Required directories
    missing_dirs = [str(d.relative_to(REPO_DIR)) for d in REQUIRED_DIRS if not d.is_dir()]
    if missing_dirs:
        add_defect("G05-001", "Gate 05", "HIGH", ", ".join(missing_dirs), "缺失必要架構、技能或交接信箱目錄")
    else:
        checks_passed += 1

    # Check 5 (G06-001): Read-only Python AST syntax check
    py_errors: List[str] = []
    for pyf in [
        REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py",
        GC_DIR / "gc_engine.py",
        GC_DIR / "auto_patrol.py",
    ]:
        if pyf.exists():
            ok, err = check_python_ast_readonly(pyf)
            if not ok:
                py_errors.append(f"{pyf.relative_to(REPO_DIR)} ({err})")
    if py_errors:
        add_defect("G06-001", "Gate 06", "CRITICAL", ", ".join(py_errors), "Python 腳本靜態語法檢核失敗")
    else:
        checks_passed += 1

    # Check 6 (G06-002): Dual-sync dashboard outputs (index.html == skill-dashboard.html) & SKILL_INDEX.md
    index_html = REPO_DIR / "index.html"
    dash_html = REPO_DIR / "skill-dashboard.html"
    skill_idx = GC_DIR / "SKILL_INDEX.md"
    idx_html_txt = index_html.read_text(encoding="utf-8", errors="replace") if index_html.exists() else ""
    dash_html_txt = dash_html.read_text(encoding="utf-8", errors="replace") if dash_html.exists() else ""
    skill_idx_txt = skill_idx.read_text(encoding="utf-8", errors="replace") if skill_idx.exists() else ""

    dual_ok = (
        index_html.exists()
        and dash_html.exists()
        and skill_idx.exists()
        and idx_html_txt == dash_html_txt
        and "</html>" in idx_html_txt
        and "const SKILLS =" in idx_html_txt
        and "OMNI-AI SKILL INDEX" in skill_idx_txt
        and "archify" in skill_idx_txt
    )
    if not dual_ok:
        add_defect(
            "G06-002",
            "Gate 06",
            "HIGH",
            "index.html, skill-dashboard.html, ground-control/SKILL_INDEX.md",
            "雙頁面板未同步一致、結構殘缺或尚未納入 archify（請先執行 build_dashboard.py）",
        )
    else:
        checks_passed += 1

    # Check 7 (G06-003): Zero external resource loading (<script src="http..., <link href="http..., etc.)
    ext_hits: List[str] = []
    for fpath, txt in [(index_html, idx_html_txt), (dash_html, dash_html_txt)]:
        if fpath.exists():
            matches = EXTERNAL_ASSET_RE.findall(txt)
            if matches:
                ext_hits.append(f"{fpath.name}: {matches[0]}")
    if not index_html.exists() or not dash_html.exists():
        add_defect("G06-003", "Gate 06", "HIGH", "index.html, skill-dashboard.html", "缺少面板檔案，無法驗證零外部資源載入規則")
    elif ext_hits:
        add_defect(
            "G06-003",
            "Gate 06",
            "CRITICAL",
            "index.html, skill-dashboard.html",
            f"檢出外部資源載入標籤（違反單檔零依賴底線）：{'; '.join(ext_hits[:3])}",
        )
    else:
        checks_passed += 1

    # Check 8 (G06-004): Public repo privacy check (no raw OS home/username paths leaked)
    privacy_leaks: List[str] = []
    for fpath, txt in [(index_html, idx_html_txt), (dash_html, dash_html_txt), (skill_idx, skill_idx_txt)]:
        if fpath.exists():
            leaks = LEAKED_PATH_RE.findall(txt)
            if leaks:
                privacy_leaks.append(f"{fpath.name}: {leaks[0]}")
    if privacy_leaks:
        add_defect(
            "G06-004",
            "Gate 06",
            "CRITICAL",
            "index.html, skill-dashboard.html, ground-control/SKILL_INDEX.md",
            f"檢出未遮罩之本機帳號絕對路徑（公開倉庫隱私風險）：{'; '.join(privacy_leaks[:3])}",
        )
    else:
        checks_passed += 1

    # Check 9 (G07-001): Zero-hallucination honesty rule
    builder_path = REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py"
    builder_txt = builder_path.read_text(encoding="utf-8", errors="replace") if builder_path.exists() else ""
    honesty_ok = ('"usage_count": "未知"' in builder_txt) and (not index_html.exists() or ("使用次數" in idx_html_txt and "唯讀盤點" in idx_html_txt))
    if not honesty_ok:
        add_defect(
            "G07-001",
            "Gate 07",
            "HIGH",
            "skill-dashboard/scripts/build_dashboard.py, index.html",
            "未符合零幻覺誠實數據規範（使用次數須明確標示「未知」且標記唯讀盤點）",
        )
    else:
        checks_passed += 1

    # Check 10 (G07-002): Cross-agent handoff first-line STATUS compliance
    handoff_data = scan_handoff_boxes()
    invalid_files = [
        it["file"]
        for box_items in handoff_data["boxes"].values()
        for it in box_items
        if it["status"] == "INVALID"
    ]
    if invalid_files:
        add_defect(
            "G07-002",
            "Gate 07",
            "MEDIUM",
            ", ".join(invalid_files),
            "交接信箱中存在首行非 STATUS: DONE / STOP / WAIT-GM 之檔案",
        )
    else:
        checks_passed += 1

    if security_blocked:
        verdict = "BLOCKED"
    elif len(defects) == 0:
        verdict = "PASS"
    else:
        verdict = "FAIL"

    report = {
        "checker": "GroundControl-ReadOnly-Checker",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "READ_ONLY",
        "verdict": verdict,
        "summary": {
            "checks_total": checks_total,
            "checks_passed": checks_passed,
            "open_defects": len(defects),
            "resolved_defects": 0,
            "handoff_totals": handoff_data["totals"],
        },
        "defects": defects,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if verdict == "PASS" else 1


def cmd_audit() -> int:
    print("=== Ground Control 3.0 自動化檢核與除錯 (AUDIT) ===")
    passed: List[str] = []
    healed: List[str] = []
    failed: List[str] = []
    warnings: List[str] = []

    if not GITIGNORE_FILE.exists():
        GITIGNORE_FILE.write_text("\n".join(REQUIRED_GITIGNORE_RULES) + "\n", encoding="utf-8")
        healed.append("已自動建立 .gitignore 並寫入 .env/.env.local/*.key")
    else:
        gi_lines = GITIGNORE_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        gi_set = {ln.strip() for ln in gi_lines}
        missing_gi = [r for r in REQUIRED_GITIGNORE_RULES if r not in gi_set]
        if missing_gi:
            for r in missing_gi:
                append_line(GITIGNORE_FILE, r)
            healed.append(f"已自動補齊 .gitignore 規則：{', '.join(missing_gi)}")
        else:
            passed.append("資安防線正常: .gitignore 已排除 .env / .env.local / *.key")

    sec_issues, leaked_files = scan_secret_leaks_readonly()
    if sec_issues or leaked_files:
        for iss in sec_issues:
            failed.append(f"[G00-SEC-001] {iss}")
        if leaked_files:
            failed.append(f"[G00-SEC-001] 偵測到明文 AIza 金鑰外洩：{', '.join(leaked_files[:5])}")
    else:
        passed.append("金鑰防外洩掃描通過: 無 .env 被 Git 追蹤且工作樹零明文 AIza 金鑰")

    for d in REQUIRED_DIRS:
        if d.exists() and d.is_dir():
            passed.append(f"目錄存在: {d.relative_to(REPO_DIR)}")
        else:
            d.mkdir(parents=True, exist_ok=True)
            healed.append(f"已自動建立缺失目錄: {d.relative_to(REPO_DIR)}")

    for keep_dir in [REPO_DIR / "_archive", HANDOFF_INBOX_DIR, HANDOFF_OUTBOX_DIR]:
        gitkeep = keep_dir / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("# 目錄保留檔\n", encoding="utf-8")
            healed.append(f"已補建 {gitkeep.relative_to(REPO_DIR)}")

    auto_defaults = {
        GC_DIR / "STATE.md": DEFAULT_STATE,
        GC_DIR / "INBOX.md": DEFAULT_INBOX,
        ENV_EXAMPLE_FILE: DEFAULT_ENV_TEMPLATE,
    }
    for fpath in REQUIRED_FILES:
        rel = fpath.relative_to(REPO_DIR)
        if fpath.exists() and fpath.stat().st_size > 0:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if "<<<<<<<" in text and ">>>>>>>" in text:
                failed.append(f"檔案含未解決 Git 衝突標記: {rel}")
            else:
                passed.append(f"核心檔案正常: {rel}")
        elif fpath in auto_defaults:
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(auto_defaults[fpath], encoding="utf-8")
            healed.append(f"已自動補建核心檔案: {rel}")
        elif fpath == REPO_DIR / "index.html":
            ok, detail = regenerate_dashboard()
            if ok:
                healed.append(f"已自動補建 index.html 雙頁面板 ({detail.splitlines()[0]})")
            else:
                failed.append(f"缺失 index.html 且重建失敗: {detail}")
        else:
            failed.append(f"缺失必要核心檔案: {rel}")

    required_refs = [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "DUAL_BRAIN_WORKFLOW.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
        "SKILL_INDEX.md",
        "index.html",
        "switch-key free",
        "skill-sanitize",
        "docs/handoffs/02-outbox/",
        "[RED-WAIT-GM]",
        "mem-audit",
    ]
    for ef in ENTRY_FILES:
        rel = ef.relative_to(REPO_DIR)
        needs_heal = False
        if not ef.exists() or ef.stat().st_size == 0:
            needs_heal = True
        else:
            txt = ef.read_text(encoding="utf-8", errors="replace")
            if not all(ref in txt for ref in required_refs):
                needs_heal = True
        if needs_heal:
            ef.parent.mkdir(parents=True, exist_ok=True)
            ef.write_text(DEFAULT_POINTER, encoding="utf-8")
            healed.append(f"已自動修復入口規範檔: {rel}")
        else:
            passed.append(f"入口規範檔正常: {rel}")

    for pyf in [
        REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py",
        GC_DIR / "auto_patrol.py",
        Path(__file__).resolve(),
    ]:
        if pyf.exists():
            ok, err = check_python_ast_readonly(pyf)
            if ok:
                passed.append(f"Python 語法通過: {pyf.relative_to(REPO_DIR)}")
            else:
                failed.append(f"Python 語法錯誤 ({pyf.relative_to(REPO_DIR)}): {err}")

    index_html = REPO_DIR / "index.html"
    dash_html = REPO_DIR / "skill-dashboard.html"
    skill_idx = GC_DIR / "SKILL_INDEX.md"
    dashboard_ok = False
    if index_html.exists() and dash_html.exists() and skill_idx.exists():
        i_txt = index_html.read_text(encoding="utf-8", errors="replace")
        d_txt = dash_html.read_text(encoding="utf-8", errors="replace")
        s_txt = skill_idx.read_text(encoding="utf-8", errors="replace")
        has_ext = bool(EXTERNAL_ASSET_RE.search(i_txt) or EXTERNAL_ASSET_RE.search(d_txt))
        has_leak = bool(LEAKED_PATH_RE.search(i_txt) or LEAKED_PATH_RE.search(d_txt) or LEAKED_PATH_RE.search(s_txt))
        if (
            i_txt == d_txt
            and "</html>" in i_txt
            and "const SKILLS =" in i_txt
            and "OMNI-AI SKILL INDEX" in s_txt
            and "archify" in s_txt
            and not has_ext
            and not has_leak
        ):
            dashboard_ok = True

    if dashboard_ok:
        passed.append("雙頁面板與索引同步正常（無外部資源載入且無路徑隱私外洩）: index.html == skill-dashboard.html")
    else:
        ok, detail = regenerate_dashboard()
        if ok:
            i_txt2 = index_html.read_text(encoding="utf-8", errors="replace") if index_html.exists() else ""
            if EXTERNAL_ASSET_RE.search(i_txt2):
                failed.append("面板重建後仍檢出外部資源載入標籤，請檢查 build_dashboard.py")
            elif LEAKED_PATH_RE.search(i_txt2):
                failed.append("面板重建後仍檢出未遮罩之本機帳號路徑，請檢查 mask_local_path()")
            else:
                healed.append(f"已自動同步重建雙頁面板與索引 ({detail.splitlines()[0]})")
        else:
            failed.append(f"面板產物異常且自動重建失敗: {detail}")

    ho = scan_handoff_boxes()["totals"]
    if ho["INVALID"] > 0:
        failed.append(f"交接信箱含 {ho['INVALID']} 份未依首行 STATUS 規範之 .md 檔")
    else:
        passed.append(f"交接信箱正常: DONE={ho['DONE']}, STOP={ho['STOP']}, WAIT-GM={ho['WAIT-GM']}")

    state_file = GC_DIR / "STATE.md"
    if state_file.exists():
        wait_lines = [
            ln.strip()
            for ln in state_file.read_text(encoding="utf-8", errors="replace").splitlines()
            if "[WAIT-GM]" in ln or "[RED-WAIT-GM]" in ln
        ]
        if wait_lines:
            warnings.append(f"偵測到 {len(wait_lines)} 筆紅燈 [RED-WAIT-GM]/[WAIT-GM] 待 GM 核准項目（執行 approve 放行）")

    if (REPO_DIR / ".git").exists():
        rc_b, branch, err_b = run_git(["rev-parse", "--abbrev-ref", "HEAD"])
        rc_s, status_out, err_s = run_git(["status", "--short"])
        if rc_b == 0 and rc_s == 0:
            changed_cnt = len([ln for ln in status_out.splitlines() if ln.strip()])
            passed.append(f"Git 狀態正常: branch={branch}, 變更檔案={changed_cnt}")
        else:
            warnings.append(f"Git 狀態讀取異常: {err_b or err_s}")
    else:
        warnings.append("目前目錄尚未初始化 .git 儲存庫")

    print(f"\n[PASS] 通過項目 ({len(passed)}):")
    for item in passed:
        print(f"  - {item}")

    if healed:
        print(f"\n[HEALED] 自動修復紀錄 ({len(healed)}):")
        for item in healed:
            print(f"  - {item}")

    if warnings:
        print(f"\n[WARN] 提醒事項 ({len(warnings)}):")
        for item in warnings:
            print(f"  - {item}")

    if failed:
        print(f"\n[FAIL] 未解異常 ({len(failed)}):")
        for item in failed:
            print(f"  - {item}")
        return 1

    print("\n✅ AUDIT 檢核通過（零阻斷異常）。")
    return 0


def cmd_inbox(agent: str, task_id: str, summary: str) -> int:
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M")
    ym_str = now.strftime("%Y-%m")
    entry = f"- [{now_str}] [{agent}] [{task_id}] {summary}"

    inbox_path = GC_DIR / "INBOX.md"
    log_path = LOGS_DIR / f"{ym_str}.md"

    append_line(inbox_path, entry, header_if_new=DEFAULT_INBOX)
    append_line(log_path, entry)
    print(f"📥 已寫入收件匣：{inbox_path.relative_to(REPO_DIR)}")
    print(f"📝 已歸檔月誌：{log_path.relative_to(REPO_DIR)}")

    if not (REPO_DIR / ".git").exists():
        print("⚠️ 非 Git 儲存庫，略過 git commit/push。")
        return 0

    rc_add, _, err_add = run_git(["add", "-A"])
    if rc_add != 0:
        print(f"❌ git add 失敗：{err_add}")
        return 1

    rc_diff, _, _ = run_git(["diff", "--cached", "--quiet"])
    if rc_diff != 0:
        commit_msg = f"chore(gc-inbox): [{task_id}] {summary}"
        rc_cm, out_cm, err_cm = run_git(["commit", "-m", commit_msg])
        if rc_cm != 0:
            print(f"❌ git commit 失敗：{err_cm or out_cm}")
            return 1
        print(f"✅ git commit 完成：{commit_msg}")
    else:
        print("ℹ️ 無新增暫存變更，略過 commit。")

    rc_pull, out_pull, err_pull = run_git(["pull", "--rebase", "origin", "main"])
    if rc_pull != 0:
        print(f"⚠️ git pull --rebase origin main 警告：{err_pull or out_pull}")

    rc_push, out_push, err_push = run_git(["push", "origin", "main"])
    if rc_push == 0:
        print("🚀 git push origin main 推送成功！")
        return 0
    print(f"⚠️ git push origin main 失敗（本地提交已保留，請檢查網路或權限）：{err_push or out_push}")
    return 1


def cmd_approve(task_id: str | None) -> int:
    """Unlock both [WAIT-GM] and [RED-WAIT-GM] tasks into [APPROVED]."""
    state_path = GC_DIR / "STATE.md"
    if not state_path.exists():
        print(f"❌ 找不到 {state_path}")
        return 1

    lines = state_path.read_text(encoding="utf-8", errors="replace").splitlines()
    changed = 0
    new_lines: List[str] = []
    for ln in lines:
        has_gate = ("[RED-WAIT-GM]" in ln) or ("[WAIT-GM]" in ln)
        if has_gate and (not task_id or task_id in ln):
            updated = ln.replace("[RED-WAIT-GM]", "[APPROVED]").replace("[WAIT-GM]", "[APPROVED]")
            new_lines.append(updated)
            changed += 1
        else:
            new_lines.append(ln)

    if changed == 0:
        target_label = task_id if task_id else "ALL"
        print(f"ℹ️ 未在 STATE.md 找到符合 [{target_label}] 的 [WAIT-GM] 或 [RED-WAIT-GM] 任務。")
        return 0

    state_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    now = datetime.now()
    log_path = LOGS_DIR / f"{now.strftime('%Y-%m')}.md"
    target_label = task_id if task_id else "ALL"
    append_line(
        log_path,
        f"- [{now.strftime('%Y-%m-%d %H:%M')}] [GM] [{target_label}] 核准放行 {changed} 筆 [RED-WAIT-GM]/[WAIT-GM] -> [APPROVED]",
    )
    print(f"✅ GM 已核准放行 {changed} 筆紅燈鎖定任務（目標：{target_label}）。")

    if (REPO_DIR / ".git").exists():
        run_git(["add", str(state_path.relative_to(REPO_DIR)), str(log_path.relative_to(REPO_DIR))])
        run_git(["commit", "-m", f"chore(gc-gm): approve {target_label}"])
        run_git(["pull", "--rebase", "origin", "main"])
        rc_push, _, err_push = run_git(["push", "origin", "main"])
        if rc_push == 0:
            print("🚀 核准狀態已同步推送至 origin main。")
        else:
            print(f"⚠️ 核准已本地提交，遠端推送未完成：{err_push}")
    return 0


def cmd_sync() -> int:
    if (REPO_DIR / ".git").exists():
        run_git(["pull", "--rebase", "origin", "main"])
    print("=== GROUND CONTROL 3.0 CONTEXT ===")
    for name in [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "DUAL_BRAIN_WORKFLOW.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
    ]:
        p = GC_DIR / name
        if p.exists():
            print(f"\n--- {name} ---")
            print(p.read_text(encoding="utf-8", errors="replace").strip())
    print("\n==================================")
    return 0


def _mask_raw_path(path: Path) -> str:
    """Mask home directory WITHOUT resolving symlinks so symlink location is shown accurately."""
    raw = path.as_posix()
    home_posix = Path.home().as_posix().rstrip("/")
    if home_posix and raw.startswith(home_posix):
        return "~" + raw[len(home_posix) :]
    return LEAKED_PATH_RE.sub("~", raw)


def _safe_remove_duplicate(target: Path, protected_resolved: set[Path]) -> Tuple[bool, str]:
    """Delete confirmed duplicate safely: unlink symlinks without touching targets; rmtree real redundant dirs."""
    if not target.exists() and not target.is_symlink():
        return False, "not-found"
    if target.is_symlink():
        target.unlink()
        return True, "symlink-unlinked"
    try:
        resolved = target.resolve()
    except OSError:
        resolved = target
    if resolved in protected_resolved:
        return False, "skipped-protected-master"
    if target.is_dir():
        shutil.rmtree(target)
        return True, "dir-deleted"
    return False, "not-dir"


def cmd_dedup_clean() -> int:
    """GM-approved second-check and direct deletion of confirmed duplicate skill copies, followed by dashboard rebuild."""
    print("=== Ground Control 重複技能二次確認與直接刪除 (dedup-clean) ===")
    home = Path.home()

    # Collect repo skills and local skills separately while keeping symlink info intact
    repo_roots: List[Tuple[str, Path, bool]] = [("雲端倉庫 (Central)", REPO_DIR, True)]
    if (REPO_DIR / "skills").is_dir():
        repo_roots.append(("雲端倉庫 (Central/skills)", REPO_DIR / "skills", False))

    local_roots: List[Tuple[str, Path]] = [
        ("本機技能 (Gemini)", home / ".gemini" / "skills"),
        ("本機技能 (Claude)", home / ".claude" / "skills"),
        ("本機技能 (Codex)", home / ".codex" / "skills"),
        ("本機技能 (Agents)", home / ".agents" / "skills"),
        ("本機技能 (Muse)", home / ".muse" / "skills"),
        ("本機技能 (Antigravity)", home / ".antigravity" / "skills"),
    ]

    def inspect_dir(origin: str, sub: Path, in_repo: bool, is_repo_root: bool, priority: int) -> Dict[str, object]:
        skill_md = sub / "SKILL.md"
        readme_md = sub / "README.md"
        doc_file = skill_md if skill_md.exists() else (readme_md if readme_md.exists() else None)
        doc_text = ""
        if doc_file:
            try:
                doc_text = doc_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                doc_text = ""
        return {
            "name": sub.name,
            "norm_key": sub.name.lower().replace("-", "").replace("_", ""),
            "origin": origin,
            "path": sub,
            "display": _mask_raw_path(sub),
            "in_repo": in_repo,
            "is_repo_root": is_repo_root,
            "is_symlink": sub.is_symlink(),
            "has_doc": bool(doc_file and doc_text.strip()),
            "doc_len": len(doc_text.strip()),
            "doc_lines": len(doc_text.splitlines()),
            "priority": priority,
        }

    repo_groups: Dict[str, List[Dict[str, object]]] = {}
    for idx, (origin, root_path, is_repo_root) in enumerate(repo_roots):
        if not root_path.is_dir():
            continue
        for sub in sorted(root_path.iterdir(), key=lambda p: p.name.lower()):
            if not sub.is_dir() or sub.name.startswith(".") or sub.name in EXCLUDED_SCAN_DIRS:
                continue
            if is_repo_root and (sub.name == "skills" or (sub.name in KNOWN_STRUCTURAL_DIRS and not (sub / "SKILL.md").exists())):
                continue
            ent = inspect_dir(origin, sub, True, is_repo_root, idx)
            repo_groups.setdefault(str(ent["norm_key"]), []).append(ent)

    repo_resolved = REPO_DIR.resolve()
    central_skills_resolved = (REPO_DIR / "skills").resolve()
    local_groups: Dict[str, List[Dict[str, object]]] = {}
    for idx, (origin, root_path) in enumerate(local_roots):
        if not root_path.is_dir():
            continue
        if root_path.is_symlink():
            try:
                rres = root_path.resolve()
                if rres == central_skills_resolved or rres == repo_resolved or repo_resolved in rres.parents:
                    print(f"🔗 [SSOT 跳過] {origin} ({_mask_raw_path(root_path)}) 已指向中央庫，非重複副本")
                    continue
            except OSError:
                pass
        for sub in sorted(root_path.iterdir(), key=lambda p: p.name.lower()):
            if not sub.is_dir() or sub.name.startswith(".") or sub.name in EXCLUDED_SCAN_DIRS:
                continue
            ent = inspect_dir(origin, sub, False, False, idx)
            local_groups.setdefault(str(ent["norm_key"]), []).append(ent)

    protected_resolved: set[Path] = set()
    kept_masters: List[str] = []
    deleted_items: List[str] = []

    # 1. Deduplicate within central-ai-skills repo (keep most complete root master)
    for norm_key, grp in sorted(repo_groups.items()):
        ranked = sorted(
            grp,
            key=lambda e: (1 if e["has_doc"] else 0, 1 if e["is_repo_root"] else 0, int(e["doc_len"]), -int(e["priority"])),
            reverse=True,
        )
        master = ranked[0]
        try:
            protected_resolved.add(Path(master["path"]).resolve())
        except OSError:
            pass
        if len(ranked) > 1:
            kept_masters.append(f"{master['name']} -> {master['display']} ({master['origin']})")
            for dup in ranked[1:]:
                ok, how = _safe_remove_duplicate(Path(dup["path"]), protected_resolved)
                if ok:
                    deleted_items.append(f"{dup['name']} -> {dup['display']} ({dup['origin']}, {how})")

    # 2. Deduplicate across local system skill directories (keep at most 1 highest-priority local master)
    for norm_key, grp in sorted(local_groups.items()):
        ranked = sorted(
            grp,
            key=lambda e: (
                0 if e["is_symlink"] else 1,
                1 if e["has_doc"] else 0,
                int(e["doc_len"]),
                -int(e["priority"]),
            ),
            reverse=True,
        )
        # If cloud repo already owns the master, prefer highest-priority local binding (smallest priority index)
        if norm_key in repo_groups:
            ranked = sorted(grp, key=lambda e: int(e["priority"]))
        local_master = ranked[0]
        try:
            protected_resolved.add(Path(local_master["path"]).resolve())
        except OSError:
            pass
        if len(ranked) > 1:
            if norm_key in repo_groups:
                cloud_m = repo_groups[norm_key][0]
                kept_masters.append(
                    f"{cloud_m['name']} -> 雲端主版 {cloud_m['display']} ＋ 本機唯一掛載 {local_master['display']} ({local_master['origin']})"
                )
            else:
                kept_masters.append(f"{local_master['name']} -> {local_master['display']} ({local_master['origin']})")
            for dup in ranked[1:]:
                ok, how = _safe_remove_duplicate(Path(dup["path"]), protected_resolved)
                if ok:
                    deleted_items.append(f"{dup['name']} -> {dup['display']} ({dup['origin']}, {how})")

    # 3. Secondary confirmation: redundant tiny stub `skills/reverse-engineer` when full `reverse-engineering` exists
    if "reverseengineering" in local_groups and "reverseengineer" in repo_groups:
        for stub in repo_groups["reverseengineer"]:
            if int(stub["doc_lines"]) <= 15 and str(stub["name"]) == "reverse-engineer":
                ok, how = _safe_remove_duplicate(Path(stub["path"]), protected_resolved)
                if ok:
                    deleted_items.append(f"{stub['name']} -> {stub['display']} (逆向工程 9 行冗餘存根，主版為 reverse-engineering, {how})")

    print("\n=== ✅ 保留唯一主版清單 ===")
    if not kept_masters:
        print("  - （目前無重複群組，既有技能均已為唯一主版）")
    for item in kept_masters:
        print(f"  - {item}")

    print("\n=== 🗑️ 已直接刪除冗餘副本清單 ===")
    if not deleted_items:
        print("  - （無待刪除重複副本）")
    for item in deleted_items:
        print(f"  - {item}")

    # 4. Auto-refresh dual dashboard & SKILL_INDEX.md and verify dup_cnt == 0
    ok, detail = regenerate_dashboard()
    print("\n=== 🔄 面板與索引刷新結果 ===")
    print(detail)
    if not ok:
        return 1

    skill_idx = GC_DIR / "SKILL_INDEX.md"
    summary_line = ""
    dup_zero = False
    if skill_idx.exists():
        for ln in skill_idx.read_text(encoding="utf-8", errors="replace").splitlines():
            if "Updated" in ln and "Total" in ln:
                summary_line = ln.strip()
                if "疑似重複 0" in ln:
                    dup_zero = True
                break

    if summary_line:
        print(f"\n=== 📊 最新面板統計數字 ===\n  {summary_line}")
    if dup_zero:
        print("✅ 驗證通過：面板「🟠 疑似重複」已正式歸零 (0)！")
    else:
        print("⚠️ 請核對最新 SKILL_INDEX.md，仍有殘餘重複標記。")

    now = datetime.now()
    log_path = LOGS_DIR / f"{now.strftime('%Y-%m')}.md"
    append_line(
        log_path,
        f"- [{now.strftime('%Y-%m-%d %H:%M')}] [AGY-Dedup] [DEDUP-CLEAN] "
        f"GM 核准直接刪除 {len(deleted_items)} 項重複副本，保留 {len(kept_masters)} 組主版，dup_zero={dup_zero}",
    )
    return 0 if dup_zero else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ground Control 3.0 跨平台檢核、重複清理、技能清查、雙 Key 切換、記憶健檢與交接信箱引擎 (無 Termux 依賴)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("dedup-clean", help="GM 核准：二次確認重複技能並直接刪除冗餘副本（軟連結防誤刪）且重建雙頁面板")

    p_san = sub.add_parser("skill-sanitize", help="兩階段技能資安／重複／付費／無說明檔清查與核准歸檔引擎")
    san_grp = p_san.add_mutually_exclusive_group()
    san_grp.add_argument("--scan", action="store_true", help="唯讀清查並產出 SKILL_SANITIZE_REPORT.md 與 [RED-WAIT-GM] 任務（預設）")
    san_grp.add_argument("--execute", action="store_true", help="經 GM approve SANITIZE-CLEANUP 後執行可還原歸檔至 _archive/ 與更新白名單")

    p_sw = sub.add_parser("switch-key", help="雙 API Key 零延遲切換與遮罩狀態查詢（paid / free / status）")
    p_sw.add_argument("mode", choices=["paid", "free", "status"], help="切換目標模式或查詢狀態")

    sub.add_parser("check", help="Checker 唯讀監工模式：檢查 G00-SEC-001 防外洩、Gate 00–07、雙頁面板零外載並輸出 JSON 裁決")
    sub.add_parser("mem-audit", help="唯讀每週記憶健檢：產出保留／建議合併／建議歸檔淘汰清單，遇異常掛 [RED-WAIT-GM]")
    sub.add_parser("audit", help="全面體檢核心檔案、資安排除、入口檔、交接信箱、雙頁面板與 Git 狀態並自動修復")
    sub.add_parser("handoff", help="掃描 docs/handoffs/01-inbox 與 02-outbox 所有 .md 首行 STATUS 狀態並輸出統計")

    p_learn = sub.add_parser("learn", help="將 GXX-NNN 修復經驗自動寫入 LESSONS_LEARNED.md 歷史經驗教訓區塊")
    p_learn.add_argument("defect_id", help="缺陷編號，例如 G06-003")
    p_learn.add_argument("root_cause", help="問題根因描述")
    p_learn.add_argument("guardrail", help="永久避坑規則")

    p_inbox = sub.add_parser("inbox", help="附加執行回報至 INBOX.md 與當月日誌並推送 origin main")
    p_inbox.add_argument("agent", help="執行代理名稱，例如 AGY-Maker")
    p_inbox.add_argument("task_id", help="任務編號，例如 SKILL-SANITIZE")
    p_inbox.add_argument("summary", help="執行結果摘要")

    p_approve = sub.add_parser("approve", help="GM 核准放行 STATE.md 內之 [WAIT-GM] 與 [RED-WAIT-GM] 任務")
    p_approve.add_argument("task_id", nargs="?", default=None, help="選填：指定核准的任務編號")

    sub.add_parser("sync", help="拉取最新進度並輸出核心治理、記憶庫、雙腦洞與資料地圖檔案")
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "dedup-clean":
        return cmd_dedup_clean()
    if args.command == "skill-sanitize":
        return cmd_skill_sanitize(execute_mode=bool(args.execute))
    if args.command == "switch-key":
        return cmd_switch_key(args.mode)
    if args.command == "check":
        return cmd_check()
    if args.command == "mem-audit":
        return cmd_mem_audit()
    if args.command == "audit":
        return cmd_audit()
    if args.command == "handoff":
        return cmd_handoff()
    if args.command == "learn":
        return cmd_learn(args.defect_id, args.root_cause, args.guardrail)
    if args.command == "inbox":
        return cmd_inbox(args.agent, args.task_id, args.summary)
    if args.command == "approve":
        return cmd_approve(args.task_id)
    if args.command == "sync":
        return cmd_sync()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
