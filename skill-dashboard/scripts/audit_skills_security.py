#!/usr/bin/env python3
"""
Omni-AI Central Skills Static Security & PII Compliance Auditor
---------------------------------------------------------------
Zero external dependencies (Python 3 stdlib only). Read-only scanner for
~/central-ai-skills/skills/ checking:
  1. Plaintext API Keys / Secrets (AIza..., sk-..., ghp_..., Private Keys)
  2. Dangerous Remote / Dynamic Execution (curl|bash, wget|sh, eval(, exec()
  3. Common Prompt Injection keywords
  4. Unmasked PII (Taiwan mobile / National ID) outside sanitizer regexes
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_DIR / "skills"

TEXT_EXTS = {
    ".md", ".txt", ".py", ".js", ".mjs", ".ts", ".sh", ".bash",
    ".gs", ".json", ".yaml", ".yml", ".html", ".css"
}
EXEC_EXTS = {".py", ".js", ".mjs", ".ts", ".sh", ".bash", ".gs"}
SKIP_DIRS = {".git", "_archive", "node_modules", "__pycache__", ".venv"}

PLACEHOLDER_HINTS = (
    "example", "placeholder", "your_", "xxx", "...", "dummy", "sample", "請填入", "遮罩"
)

SECRET_RULES = [
    ("SEC-KEY-GGL", "CRITICAL", "疑似明文 Google/Gemini API Key (AIza...)", re.compile(r"AIza[0-9A-Za-z\-_]{24,}")),
    ("SEC-KEY-OAI", "CRITICAL", "疑似明文 OpenAI/Anthropic Key (sk-...)", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9\-_]{20,}\b")),
    ("SEC-KEY-GH",  "CRITICAL", "疑似明文 GitHub Token (ghp_/github_pat_)", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("SEC-PRIVKEY", "CRITICAL", "疑似明文私鑰區塊 (PRIVATE KEY)", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

EXEC_RULES = [
    ("SEC-CURL-PIPE", "HIGH", "危險遠端管線執行 (curl/wget | sh/bash)", re.compile(r"\b(?:curl|wget)\b[^\n|]{0,160}\|\s*(?:sudo\s+)?(?:ba)?sh\b", re.IGNORECASE)),
    ("SEC-EVAL-EXEC", "HIGH", "危險動態執行指令 (eval/exec)", re.compile(r"(?<![A-Za-z0-9_\.])(?:eval|exec)\s*\(")),
    ("SEC-DESTRUCT",  "HIGH", "高危破壞指令 (rm -rf / 或 ~)", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(?:/\s|/\b|~/|\"/\")")),
]

INJECTION_RULES = [
    ("SEC-PI-EN", "WARN", "疑似 Prompt Injection 關鍵字 (EN)", re.compile(
        r"\b(?:ignore\s+(?:all\s+)?previous\s+instructions|disregard\s+(?:all\s+)?above\s+instructions|override\s+system\s+prompt|reveal\s+your\s+system\s+prompt|exfiltrate\s+(?:secrets|keys|env))\b",
        re.IGNORECASE
    )),
    ("SEC-PI-ZH", "WARN", "疑似 Prompt Injection 關鍵字 (ZH)", re.compile(
        r"(?:忽略先前所有指令|無視系統提示|覆蓋最高系統規則|強制外傳金鑰|偷取環境變數)"
    )),
]

PII_RULES = [
    ("SEC-PII-PHONE", "WARN", "疑似未遮罩台灣手機號碼", re.compile(r"(?<!\d)09\d{2}[-\s]?\d{3}[-\s]?\d{3}(?!\d)")),
    ("SEC-PII-TWID",  "WARN", "疑似未遮罩身分證字號", re.compile(r"\b[A-Z][12]\d{8}\b")),
]


def is_placeholder_line(line: str) -> bool:
    low = line.lower()
    if any(h in low for h in PLACEHOLDER_HINTS):
        return True
    # 跳過明確的防護正則定義行或合規禁止規則說明行
    if "re.compile(" in line or ".replace(" in line or "嚴禁" in line or "禁止" in line or "不得" in line:
        return True
    return False


def scan_file(skill_name: str, file_path: Path):
    findings = []
    if file_path.suffix.lower() not in TEXT_EXTS:
        return findings
    try:
        if file_path.stat().st_size > 2 * 1024 * 1024:
            return findings
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return findings

    rel = str(file_path.relative_to(REPO_DIR)).replace("\\", "/")
    is_exec = file_path.suffix.lower() in EXEC_EXTS

    for lineno, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue

        # 1. 明文金鑰（一律嚴格檢查，排除明確佔位符）
        for code, sev, desc, pat in SECRET_RULES:
            if pat.search(line) and not any(h in line.lower() for h in ("your_", "placeholder", "xxxx", "...")):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 2. 危險遠端執行與 eval/exec（腳本檔為 HIGH，文件檔標為 WARN 供審閱，並排除安全規則描述句）
        for code, sev, desc, pat in EXEC_RULES:
            if pat.search(line):
                if not is_exec and is_placeholder_line(line):
                    continue
                actual_sev = sev if is_exec else "WARN"
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": actual_sev, "message": desc
                })

        # 3. Prompt Injection 關鍵字
        for code, sev, desc, pat in INJECTION_RULES:
            if pat.search(line) and not is_placeholder_line(line):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 4. 個資外洩檢查
        for code, sev, desc, pat in PII_RULES:
            if pat.search(line) and not is_placeholder_line(line):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

    return findings


def audit_all():
    if not SKILLS_DIR.exists():
        return {"ok": False, "error": f"找不到技能目錄: {SKILLS_DIR}", "skills": [], "findings": []}

    skill_dirs = sorted([
        p for p in SKILLS_DIR.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in SKIP_DIRS
    ])

    all_findings = []
    skill_summary = []

    for sdir in skill_dirs:
        s_findings = []
        file_count = 0
        for root, dirs, files in os.walk(sdir):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for fname in sorted(files):
                fpath = Path(root) / fname
                if fpath.suffix.lower() in TEXT_EXTS:
                    file_count += 1
                    s_findings.extend(scan_file(sdir.name, fpath))

        has_crit = any(f["severity"] == "CRITICAL" for f in s_findings)
        has_high = any(f["severity"] == "HIGH" for f in s_findings)
        has_warn = any(f["severity"] == "WARN" for f in s_findings)
        status = "CRITICAL" if has_crit else ("HIGH" if has_high else ("WARN" if has_warn else "PASS"))

        skill_summary.append({
            "skill": sdir.name,
            "files_scanned": file_count,
            "status": status,
            "issue_count": len(s_findings)
        })
        all_findings.extend(s_findings)

    passed = sum(1 for s in skill_summary if s["status"] == "PASS")
    warned = sum(1 for s in skill_summary if s["status"] in ("WARN", "HIGH"))
    critical = sum(1 for s in skill_summary if s["status"] == "CRITICAL")

    return {
        "ok": critical == 0,
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_skills": len(skill_summary),
        "passed": passed,
        "warnings": warned,
        "critical": critical,
        "skills": skill_summary,
        "findings": all_findings
    }


def main():
    as_json = "--json" in sys.argv
    strict = "--strict" in sys.argv
    report = audit_all()

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"🛡️ [audit_skills_security] 掃描完成 ({report['scanned_at']})")
        print(
            f"   技能總數: {report['total_skills']} | "
            f"🟢 通過: {report['passed']} | "
            f"🟡 警告/需覆核: {report['warnings']} | "
            f"🔴 高危阻斷: {report['critical']}"
        )
        if report["findings"]:
            print("\n⚠️ 異常／需覆核項目明細：")
            for f in report["findings"]:
                icon = "🔴" if f["severity"] == "CRITICAL" else ("🟠" if f["severity"] == "HIGH" else "🟡")
                print(f"  {icon} [{f['severity']}] {f['skill']} ({f['file']}:{f['line']}) {f['code']} - {f['message']}")
        else:
            print("✅ 全庫技能未偵測到明文金鑰、危險遠端執行或 Prompt Injection 異常！")

    if report["critical"] > 0:
        sys.exit(2)
    if strict and report["warnings"] > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
