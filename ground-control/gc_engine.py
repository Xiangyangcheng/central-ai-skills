#!/usr/bin/env python3
"""
Ground Control Unified Cross-Platform Engine (gc_engine.py)
- Zero Termux / Bash dependency; pure Python 3 standard library (Windows / macOS / Linux).
- Supports Gemini Ecosystem Data Map, Hindsight LESSONS_LEARNED, Archify, Maker/Checker Gate 00-07, and Handoff Outbox/Inbox:
  - check                                         : Strict READ-ONLY Checker mode outputting JSON verdict (PASS / GXX-NNN defects).
  - audit                                         : Full integrity audit + Auto-Heal + Git status inspection.
  - handoff                                       : Scan docs/handoffs/{01-inbox,02-outbox} *.md first-line STATUS tags.
  - learn "<缺陷編號>" "<問題原因>" "<永久避坑規則>" : Append resolved defect lesson into ground-control/LESSONS_LEARNED.md.
  - inbox <Agent> <TaskID> "<摘要>"                : Append report to INBOX.md + logs/YYYY-MM.md, commit & push origin main.
  - approve [TaskID]                              : GM gate approval ([WAIT-GM] -> [APPROVED]).
  - sync                                          : Pull latest & display core Ground Control context.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from datetime import datetime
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
    GC_DIR / "data-map.md",
    GC_DIR / "MISSION.md",
    GC_DIR / "LESSONS_LEARNED.md",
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

EXTERNAL_URL_RE = re.compile(r"https?://[^\s\"'<>`]+", re.IGNORECASE)

DEFAULT_POINTER = """# Ground Control & Gemini 全生態雙 AI 權責分離與記憶避坑規範
每次啟動對話或執行任務時，請嚴格遵守 **母資料夾隔離原則**、**Hindsight 避坑記憶層**、**Maker / Checker / Approver 權責分離** 與 **Gate 00–07 關卡治理**：

## 1. 完整啟動讀取順序（強制）
1. `ground-control/data-map.md`（唯一資料地圖與母資料夾隔離邊界）
2. `ground-control/MISSION.md`（SSOT 目標、無 Termux 依賴與 4GB RAM 筆電防崩潰底線）
3. `ground-control/LESSONS_LEARNED.md`（長期避坑與反思記憶庫：環境事實、歷史教訓與強制護欄）
4. `ground-control/GATE_PROTOCOL.md`（Gate 00–07 關卡、Maker / Checker / Approver 權責與 `GXX-NNN` 缺陷追責；同步參照 `ground-control/ROLES_AND_PERMISSIONS.md`）
5. `ground-control/STATE.md`（雲端派工看板）
6. `ground-control/INBOX.md`（本地回報收件匣）
7. `ground-control/SKILL_INDEX.md`（全生態唯讀技能總表，涵蓋 `skill-dashboard` 與 `archify` 等技能）

## 2. 權責分離、記憶沉澱與跨代理交接規範
- **Maker（本地 AGY）**：負責 Gate 01–05 規格確認、Gate 06 程式碼與架構圖實作（單檔零依賴 HTML5 + 內嵌 SVG、跨平台 Python）、Gate 07 實測證據蒐集。**嚴禁自行核發最終 `PASS` 裁決**，遇 `[WAIT-GM]` 必須暫停。
- **Checker（唯讀監工／獨立審查行程／Gemini CLI 唯讀模式）**：僅以唯讀權限審查工作樹變更，針對違規項開立 `GXX-NNN` 缺陷並跨輪追蹤至 `RESOLVED` 才輸出 JSON `PASS` 裁決。
- **Approver（人類 GM）**：審閱獲 `PASS` 結果並執行 `approve` 或 PR 簽核。
- **經驗沉澱（Hindsight Learn）**：每次修復 `GXX-NNN` 缺陷後，須執行 `python ground-control/gc_engine.py learn "<缺陷編號>" "<問題原因>" "<永久避坑規則>"` 寫入 `LESSONS_LEARNED.md`。
- **強制交接回件（Outbox）**：本地 AGY 每次完成任務後，必須依照 `docs/handoffs/HANDOFF_TEMPLATE.md` 於 `docs/handoffs/02-outbox/` 產出交接 `.md` 檔，且**第一行必須為 `STATUS: DONE`、`STATUS: STOP` 或 `STATUS: WAIT-GM`**。

## 3. 完工全自動一條龍（面板刷新 ＋ 唯讀審查 ＋ 交接掃描 ＋ 推送上雲）
1. `python skill-dashboard/scripts/build_dashboard.py`（唯讀刷新 `skill-dashboard.html` 與 `ground-control/SKILL_INDEX.md`）
2. `python ground-control/gc_engine.py check`（Checker 唯讀監工審查，確認零外連與 JSON `PASS`）
3. `python ground-control/gc_engine.py audit`（全面體檢與自動除錯）
4. `python ground-control/gc_engine.py handoff`（掃描 `docs/handoffs/01-inbox` 與 `02-outbox` 首行狀態）
5. `python ground-control/gc_engine.py inbox "AGY-Maker" "<任務編號>" "<自檢與 Checker PASS 摘要>"`（寫入收件匣、歸檔月誌並推送 `origin main`，嚴禁 `git push --force`）
"""

DEFAULT_STATE = """# CURRENT GROUND STATE
- **Active Lock**: `NONE`
- **Last Sync**: `AUTO-HEAL`

## 🎯 進行中任務 (In-Progress)
- （尚無進行中派工）

## 📌 下一步交接指令 (Next Action Prompt)
> 請先依序讀取 data-map.md、MISSION.md、LESSONS_LEARNED.md、GATE_PROTOCOL.md、STATE.md、INBOX.md 與 SKILL_INDEX.md。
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
            return True, proc.stdout.strip() or "已重新生成技能面板與索引"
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
    """Strict READ-ONLY Checker mode: inspects Gate 00-07 compliance and outputs JSON verdict."""
    defects: List[Dict[str, str]] = []
    checks_total = 9
    checks_passed = 0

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

    # Check 1 (G00-001): All REQUIRED_FILES exist and are non-empty
    missing_core = [str(p.relative_to(REPO_DIR)) for p in REQUIRED_FILES if not p.exists() or p.stat().st_size == 0]
    if missing_core:
        add_defect("G00-001", "Gate 00", "HIGH", ", ".join(missing_core), "缺失或空白的核心治理／記憶庫／技能必要檔案")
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

    # Check 3 (G01-001): All 4 unified entry files contain data-map, LESSONS_LEARNED, Gate 00-07, Maker/Checker, Outbox
    required_tokens = [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
        "SKILL_INDEX.md",
        "docs/handoffs/02-outbox/",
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
            "入口規範檔缺失或未完整納入 data-map / LESSONS_LEARNED / Gate 00–07 / Maker-Checker / 交接規範",
        )
    else:
        checks_passed += 1

    # Check 4 (G05-001): Required directories (_archive, archify, handoffs/01-inbox, handoffs/02-outbox, etc.)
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

    # Check 6 (G06-002): Dashboard outputs integrity (and archify presence in SKILL_INDEX.md)
    html_file = REPO_DIR / "skill-dashboard.html"
    index_file = GC_DIR / "SKILL_INDEX.md"
    html_txt = html_file.read_text(encoding="utf-8", errors="replace") if html_file.exists() else ""
    idx_txt = index_file.read_text(encoding="utf-8", errors="replace") if index_file.exists() else ""
    if not (
        html_file.exists()
        and index_file.exists()
        and "</html>" in html_txt
        and "const SKILLS =" in html_txt
        and "OMNI-AI SKILL INDEX" in idx_txt
        and "archify" in idx_txt
    ):
        add_defect(
            "G06-002",
            "Gate 06",
            "HIGH",
            "skill-dashboard.html, ground-control/SKILL_INDEX.md",
            "技能面板或低 Token 索引檔缺失、結構殘缺或尚未納入 archify（請先執行 build_dashboard.py）",
        )
    else:
        checks_passed += 1

    # Check 7 (G06-003): Zero external http:// or https:// links inside skill-dashboard.html
    if html_file.exists():
        ext_urls = EXTERNAL_URL_RE.findall(html_txt)
        if ext_urls:
            sample = ", ".join(ext_urls[:3])
            add_defect(
                "G06-003",
                "Gate 06",
                "CRITICAL",
                "skill-dashboard.html",
                f"檢出 {len(ext_urls)} 處外部 http/https 連結（違反離線零依賴底線），範例：{sample}",
            )
        else:
            checks_passed += 1
    else:
        add_defect("G06-003", "Gate 06", "HIGH", "skill-dashboard.html", "因缺少 skill-dashboard.html 無法驗證離線零外連規則")

    # Check 8 (G07-001): Zero-hallucination honesty rule
    builder_path = REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py"
    builder_txt = builder_path.read_text(encoding="utf-8", errors="replace") if builder_path.exists() else ""
    honesty_ok = ('"usage_count": "未知"' in builder_txt) and (not html_file.exists() or ("使用次數" in html_txt and "唯讀盤點" in html_txt))
    if not honesty_ok:
        add_defect(
            "G07-001",
            "Gate 07",
            "HIGH",
            "skill-dashboard/scripts/build_dashboard.py, skill-dashboard.html",
            "未符合零幻覺誠實數據規範（使用次數須明確標示「未知」且標記唯讀盤點）",
        )
    else:
        checks_passed += 1

    # Check 9 (G07-002): Cross-agent handoff first-line STATUS compliance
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

    verdict = "PASS" if len(defects) == 0 else "FAIL"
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
    print("=== Ground Control 自動化檢核與除錯 (AUDIT) ===")
    passed: List[str] = []
    healed: List[str] = []
    failed: List[str] = []
    warnings: List[str] = []

    # 1. Directory checks + Auto-Heal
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

    # 2. Core REQUIRED_FILES check + Auto-Heal
    auto_defaults = {
        GC_DIR / "STATE.md": DEFAULT_STATE,
        GC_DIR / "INBOX.md": DEFAULT_INBOX,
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
        else:
            failed.append(f"缺失必要核心檔案: {rel}")

    # 3. Four unified entry pointer files + Auto-Heal
    required_refs = [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
        "SKILL_INDEX.md",
        "docs/handoffs/02-outbox/",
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

    # 4. Python syntax verification (AST read-only)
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

    # 5. Dashboard outputs & offline zero-external-link check + Auto-Heal
    html_file = REPO_DIR / "skill-dashboard.html"
    index_file = GC_DIR / "SKILL_INDEX.md"
    dashboard_ok = False
    if html_file.exists() and index_file.exists():
        html_txt = html_file.read_text(encoding="utf-8", errors="replace")
        idx_txt = index_file.read_text(encoding="utf-8", errors="replace")
        has_ext = bool(EXTERNAL_URL_RE.search(html_txt))
        if (
            "</html>" in html_txt
            and "const SKILLS =" in html_txt
            and "OMNI-AI SKILL INDEX" in idx_txt
            and "archify" in idx_txt
            and not has_ext
        ):
            dashboard_ok = True

    if dashboard_ok:
        passed.append("面板與索引產物正常（含 archify 且離線零外連）: skill-dashboard.html & ground-control/SKILL_INDEX.md")
    else:
        ok, detail = regenerate_dashboard()
        if ok:
            html_txt2 = html_file.read_text(encoding="utf-8", errors="replace") if html_file.exists() else ""
            if EXTERNAL_URL_RE.search(html_txt2):
                failed.append("面板重建後仍檢出外部 http/https 連結，請檢查 build_dashboard.py")
            else:
                healed.append(f"已自動重建面板與索引 ({detail.splitlines()[0]})")
        else:
            failed.append(f"面板產物異常且自動重建失敗: {detail}")

    # 6. Handoff boxes summary
    ho = scan_handoff_boxes()["totals"]
    if ho["INVALID"] > 0:
        failed.append(f"交接信箱含 {ho['INVALID']} 份未依首行 STATUS 規範之 .md 檔")
    else:
        passed.append(f"交接信箱正常: DONE={ho['DONE']}, STOP={ho['STOP']}, WAIT-GM={ho['WAIT-GM']}")

    # 7. [WAIT-GM] gate check
    state_file = GC_DIR / "STATE.md"
    if state_file.exists():
        wait_lines = [
            ln.strip()
            for ln in state_file.read_text(encoding="utf-8", errors="replace").splitlines()
            if "[WAIT-GM]" in ln
        ]
        if wait_lines:
            warnings.append(f"偵測到 {len(wait_lines)} 筆 [WAIT-GM] 待 GM 核准項目（執行 approve 放行）")

    # 8. Git repository status check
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
    state_path = GC_DIR / "STATE.md"
    if not state_path.exists():
        print(f"❌ 找不到 {state_path}")
        return 1

    lines = state_path.read_text(encoding="utf-8", errors="replace").splitlines()
    changed = 0
    new_lines: List[str] = []
    for ln in lines:
        if "[WAIT-GM]" in ln and (not task_id or task_id in ln):
            new_lines.append(ln.replace("[WAIT-GM]", "[APPROVED]"))
            changed += 1
        else:
            new_lines.append(ln)

    if changed == 0:
        target_label = task_id if task_id else "ALL"
        print(f"ℹ️ 未在 STATE.md 找到符合 [{target_label}] 的 [WAIT-GM] 任務。")
        return 0

    state_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    now = datetime.now()
    log_path = LOGS_DIR / f"{now.strftime('%Y-%m')}.md"
    target_label = task_id if task_id else "ALL"
    append_line(
        log_path,
        f"- [{now.strftime('%Y-%m-%d %H:%M')}] [GM] [{target_label}] 核准放行 {changed} 筆 [WAIT-GM] -> [APPROVED]",
    )
    print(f"✅ GM 已核准放行 {changed} 筆任務（目標：{target_label}）。")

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
    print("=== GROUND CONTROL CONTEXT ===")
    for name in [
        "data-map.md",
        "MISSION.md",
        "LESSONS_LEARNED.md",
        "ROLES_AND_PERMISSIONS.md",
        "GATE_PROTOCOL.md",
        "STATE.md",
        "INBOX.md",
    ]:
        p = GC_DIR / name
        if p.exists():
            print(f"\n--- {name} ---")
            print(p.read_text(encoding="utf-8", errors="replace").strip())
    print("\n==============================")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ground Control 跨平台檢核、記憶沉澱、權責分離與交接信箱引擎 (無 Termux 依賴)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Checker 唯讀監工模式：檢查 Gate 00–07、記憶庫、交接規範與零外部連結並輸出 JSON 裁決")
    sub.add_parser("audit", help="全面體檢核心檔案、入口檔、交接信箱、面板產物與 Git 狀態並自動修復")
    sub.add_parser("handoff", help="掃描 docs/handoffs/01-inbox 與 02-outbox 所有 .md 首行 STATUS 狀態並輸出統計")

    p_learn = sub.add_parser("learn", help="將 GXX-NNN 修復經驗自動寫入 LESSONS_LEARNED.md 歷史經驗教訓區塊")
    p_learn.add_argument("defect_id", help="缺陷編號，例如 G06-003")
    p_learn.add_argument("root_cause", help="問題根因描述")
    p_learn.add_argument("guardrail", help="永久避坑規則")

    p_inbox = sub.add_parser("inbox", help="附加執行回報至 INBOX.md 與當月日誌並推送 origin main")
    p_inbox.add_argument("agent", help="執行代理名稱，例如 AGY-Maker")
    p_inbox.add_argument("task_id", help="任務編號，例如 ALL-IN-UPGRADE")
    p_inbox.add_argument("summary", help="執行結果摘要")

    p_approve = sub.add_parser("approve", help="GM 核准放行 STATE.md 內之 [WAIT-GM] 任務")
    p_approve.add_argument("task_id", nargs="?", default=None, help="選填：指定核准的任務編號")

    sub.add_parser("sync", help="拉取最新進度並輸出核心治理、記憶庫與資料地圖檔案")
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "check":
        return cmd_check()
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
