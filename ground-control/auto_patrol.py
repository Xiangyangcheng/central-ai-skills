#!/usr/bin/env python3
"""
Ground Control 3.0 Silent Auto-Patrol (Cross-Platform / Zero Termux Dependency)
- Pulls latest remote changes via rebase
- Refreshes Omni-AI Skill Dashboard & SKILL_INDEX.md (read-only scan)
- Runs Read-Only Checker (check), Weekly Memory Health Audit (mem-audit), and Audit (audit)
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]


def main() -> int:
    subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=str(REPO_DIR), capture_output=True)
    subprocess.run(
        [sys.executable, str(REPO_DIR / "skill-dashboard" / "scripts" / "build_dashboard.py")],
        cwd=str(REPO_DIR),
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, str(REPO_DIR / "ground-control" / "gc_engine.py"), "check"],
        cwd=str(REPO_DIR),
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, str(REPO_DIR / "ground-control" / "gc_engine.py"), "mem-audit"],
        cwd=str(REPO_DIR),
        capture_output=True,
    )
    proc = subprocess.run(
        [sys.executable, str(REPO_DIR / "ground-control" / "gc_engine.py"), "audit"],
        cwd=str(REPO_DIR),
        capture_output=True,
    )
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
