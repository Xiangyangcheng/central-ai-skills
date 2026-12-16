#!/usr/bin/env python3
"""
Ground Control Unified Cross-Platform Engine (gc_engine.py)
- Zero Termux / Bash dependency; pure Python 3 standard library (Windows / macOS / Linux).
- Subcommands:
  - audit                           : Full integrity check + Auto-Heal + Git status inspection.
  - inbox <Agent> <TaskID> "<摘要>" : Append report to INBOX.md + logs/YYYY-MM.md, commit & push.
  - approve [TaskID]                : GM gate approval ([WAIT-GM] -> [APPROVED]).
  - sync                            : Pull latest & display core Ground Control context.
"""

from __future__ import annotations

import argparse
import py_compile
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_DIR = Path(__file__).resolve().parents[1]
GC_DIR = REPO_DIR / "ground-control"
LOGS_DIR = GC_DIR / "logs"

REQUIRED_DIRS = [
    GC_DIR / "logs",
    REPO_DIR / ".antigravity",
    REPO_DIR / "skill-dashboard" / "scripts",
    REPO_DIR / "_archive",
]

ENTRY_FILES = [
    REPO_DIR / ".antigravity" / "rules.md",
    REPO_DIR / "GEMINI.md",
    REPO_DIR / "CLAUDE.md",
    REPO_DIR / "AGENTS.md",
]

DEFAULT_POINTER = """# Ground Control & Skill Dashboard 全自動化執行規範
每次啟動對話或執行任務時，請嚴格遵守以下全自動化閉環（無需詢問使用者是否執行終端機指令，直接主動呼叫終端機完成）：

1. **啟動讀取**：依序讀取 `ground-control/MISSION.md`、`ground-control/ROLES_AND_PERMISSIONS.md`、`ground-control/STATE.md` 與 `ground-control/INBOX.md`（按需查閱 `ground-control/SKILL_INDEX.md`）。
2. **雙軌隔離與 GM 防呆閘門**：
   - 雲端 AI（PM）專屬讀寫 `STATE.md`、唯讀驗收 `INBOX.md`。
   - 本地 AGY 終端機唯讀 `STATE.md`、專屬附加 `INBOX.md`。
   - 若任務標記 `[WAIT-GM]`，暫停修改並請使用者執行 `python ground-control/gc_engine.py approve [TaskID]` 核准；若為 `[APPROVED]` 或 `[READY]`，直接動手執行。
3. **完工全自動一條龍（強制執行）**：每次新增、修改任何檔案或完成任務後，AI 代理必須主動在終端機依序執行以下指令完成自我驗收與同步（嚴禁 `git push --force`，推送前必須 `git pull --rebase`）：
   - `python skill-dashboard/scripts/build_dashboard.py`（刷新全生態技能面板與索引）
   - `python ground-control/gc_engine.py audit`（執行全面檢核與自動除錯）
   - `python ground-control/gc_engine.py inbox "AGY-Auto" "<任務編號>" "<自檢通過摘要>"`（寫入收件匣、歸檔月誌並自動推送上雲）
"""

DEFAULT_STATE = """# CURRENT GROUND STATE
- **Active Lock**: `NONE`
- **Last Sync**: `AUTO-HEAL`

## 🎯 進行中任務 (In-Progress)
- （尚無進行中派工）

## 📌 下一步交接指令 (Next Action Prompt)
> 請先讀取 MISSION.md、ROLES_AND_PERMISSIONS.md、STATE.md 與 INBOX.md。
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

    gitkeep = REPO_DIR / "_archive" / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("# 唯讀歸檔保留目錄\n", encoding="utf-8")
        healed.append("已補建 _archive/.gitkeep")

    # 2. Core files check + Auto-Heal
    core_required = [
        (GC_DIR / "MISSION.md", None),
        (GC_DIR / "ROLES_AND_PERMISSIONS.md", None),
        (GC_DIR / "SYNC_PROTOCOL.md", None),
        (GC_DIR / "STATE.md", DEFAULT_STATE),
        (GC_DIR / "INBOX.md", DEFAULT_INBOX),
        (REPO_DIR / "skill-dashboard" / "SKILL.md", None),
        (REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py", None),
    ]
    for fpath, default_text in core_required:
        rel = fpath.relative_to(REPO_DIR)
        if fpath.exists() and fpath.stat().st_size > 0:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if "<<<<<<<" in text and ">>>>>>>" in text:
                failed.append(f"檔案含未解決 Git 衝突標記: {rel}")
            else:
                passed.append(f"核心檔案正常: {rel}")
        elif default_text is not None:
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(default_text, encoding="utf-8")
            healed.append(f"已自動補建核心檔案: {rel}")
        else:
            failed.append(f"缺失必要核心檔案: {rel}")

    # 3. Four unified entry pointer files + Auto-Heal
    required_refs = ["MISSION.md", "ROLES_AND_PERMISSIONS.md", "STATE.md", "INBOX.md"]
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

    # 4. Python syntax verification
    for pyf in [
        REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py",
        GC_DIR / "auto_patrol.py",
        Path(__file__).resolve(),
    ]:
        if pyf.exists():
            try:
                py_compile.compile(str(pyf), doraise=True)
                passed.append(f"Python 語法通過: {pyf.relative_to(REPO_DIR)}")
            except py_compile.PyCompileError as exc:
                failed.append(f"Python 語法錯誤 ({pyf.relative_to(REPO_DIR)}): {exc}")

    # 5. Dashboard outputs check + Auto-Heal
    html_file = REPO_DIR / "skill-dashboard.html"
    index_file = GC_DIR / "SKILL_INDEX.md"
    dashboard_ok = False
    if html_file.exists() and index_file.exists():
        html_txt = html_file.read_text(encoding="utf-8", errors="replace")
        idx_txt = index_file.read_text(encoding="utf-8", errors="replace")
        if "</html>" in html_txt and "const SKILLS =" in html_txt and "OMNI-AI SKILL INDEX" in idx_txt:
            dashboard_ok = True

    if dashboard_ok:
        passed.append("面板與索引產物正常: skill-dashboard.html & ground-control/SKILL_INDEX.md")
    else:
        ok, detail = regenerate_dashboard()
        if ok:
            healed.append(f"已自動重建面板與索引 ({detail.splitlines()[0]})")
        else:
            failed.append(f"面板產物異常且自動重建失敗: {detail}")

    # 6. [WAIT-GM] gate check
    state_file = GC_DIR / "STATE.md"
    if state_file.exists():
        wait_lines = [
            ln.strip()
            for ln in state_file.read_text(encoding="utf-8", errors="replace").splitlines()
            if "[WAIT-GM]" in ln
        ]
        if wait_lines:
            warnings.append(f"偵測到 {len(wait_lines)} 筆 [WAIT-GM] 待 GM 核准項目（執行 approve 放行）")

    # 7. Git repository status check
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

    # Summary output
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

    rc_pull, out_pull, err_pull = run_git(["pull", "--rebase"])
    if rc_pull != 0:
        print(f"⚠️ git pull --rebase 警告（可能離線或無上游分支）：{err_pull or out_pull}")

    rc_push, out_push, err_push = run_git(["push"])
    if rc_push == 0:
        print("🚀 git push 推送成功！")
        return 0
    print(f"⚠️ git push 失敗（本地提交已保留，請檢查網路或權限）：{err_push or out_push}")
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
        run_git(["pull", "--rebase"])
        rc_push, _, err_push = run_git(["push"])
        if rc_push == 0:
            print("🚀 核准狀態已同步推送至遠端。")
        else:
            print(f"⚠️ 核准已本地提交，遠端推送未完成：{err_push}")
    return 0


def cmd_sync() -> int:
    if (REPO_DIR / ".git").exists():
        run_git(["pull", "--rebase"])
    print("=== GROUND CONTROL CONTEXT ===")
    for name in ["MISSION.md", "ROLES_AND_PERMISSIONS.md", "STATE.md", "INBOX.md"]:
        p = GC_DIR / name
        if p.exists():
            print(f"\n--- {name} ---")
            print(p.read_text(encoding="utf-8", errors="replace").strip())
    print("\n==============================")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ground Control 跨平台檢核與協作引擎 (無 Termux 依賴)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("audit", help="全面檢核核心檔案、入口檔、面板產物與 Git 狀態並自動修復")

    p_inbox = sub.add_parser("inbox", help="附加執行回報至 INBOX.md 與當月日誌並提交推送")
    p_inbox.add_argument("agent", help="執行代理名稱，例如 AGY-Local-Terminal")
    p_inbox.add_argument("task_id", help="任務編號，例如 GC-AGY-FULL")
    p_inbox.add_argument("summary", help="執行結果摘要")

    p_approve = sub.add_parser("approve", help="GM 核准放行 STATE.md 內之 [WAIT-GM] 任務")
    p_approve.add_argument("task_id", nargs="?", default=None, help="選填：指定核准的任務編號")

    sub.add_parser("sync", help="拉取最新進度並輸出四大核心檔案")
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "audit":
        return cmd_audit()
    if args.command == "inbox":
        return cmd_inbox(args.agent, args.task_id, args.summary)
    if args.command == "approve":
        return cmd_approve(args.task_id)
    if args.command == "sync":
        return cmd_sync()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
