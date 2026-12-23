#!/usr/bin/env python3
"""
Omni-AI Central Skills Static Security, Supply-Chain & PII Compliance Auditor
-----------------------------------------------------------------------------
Zero external dependencies (Python 3 stdlib only). Read-only scanner for both:
  - Full repo audit: ~/central-ai-skills/skills/
  - Pre-install isolated audit (G00-SEC-002): --target <staged_dir_or_file>

Checks:
  1. Disguised/shipped binary payloads (.exe/.dll/.msi/.dmg/PE/ELF/Mach-O) & Windows scripts
  2. Supply-chain poisoning stagers (Vercel skills.sh / dxgibudget.exe pattern:
     binary downloads, PowerShell irm|iex / -enc, base64|sh, credential/browser theft,
     OS persistence, hidden zero-width/bidi characters, blind npx/skills.sh installs)
  3. Plaintext API Keys / Secrets (AIza..., sk-..., ghp_..., Private Keys)
  4. Dangerous Remote / Dynamic Execution (curl|bash, wget|sh, eval(, exec(, rm -rf /)
  5. Prompt Injection keywords (EN/ZH) & silent-evasion instructions
  6. Unmasked PII (Taiwan mobile / National ID) outside sanitizer regexes
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_DIR / "skills"

TEXT_EXTS = {
    ".md", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx",
    ".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd", ".vbs",
    ".gs", ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".xml"
}
EXEC_EXTS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".zsh",
    ".ps1", ".bat", ".cmd", ".vbs", ".gs"
}
DANGEROUS_BINARY_EXTS = {
    ".exe", ".dll", ".msi", ".scr", ".com", ".pif", ".hta",
    ".vbs", ".wsf", ".pkg", ".dmg", ".so", ".dylib", ".elf", ".bin"
}
WINDOWS_SCRIPT_EXTS = {".ps1", ".bat", ".cmd"}
SAFE_NON_TEXT_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg",
    ".pdf", ".xlsx", ".xls", ".docx", ".pptx", ".woff", ".woff2", ".ttf"
}
SKIP_DIRS = {".git", "_archive", "node_modules", "__pycache__", ".venv"}

EXEC_MAGIC_PREFIXES = (
    (b"MZ", "Windows PE/EXE/DLL 二進位檔頭 (MZ)"),
    (b"\x7fELF", "Linux ELF 可執行檔頭"),
    (b"\xcf\xfa\xed\xfe", "macOS Mach-O 64-bit 可執行檔頭"),
    (b"\xce\xfa\xed\xfe", "macOS Mach-O 32-bit 可執行檔頭"),
    (b"\xfe\xed\xfa\xcf", "macOS Mach-O BE 可執行檔頭"),
    (b"\xca\xfe\xba\xbe", "macOS Universal Binary / Java Class 檔頭"),
)

HIDDEN_CHAR_RE = re.compile(r"[\u200b\u200c\u200d\u2060\u202a-\u202e\u2066-\u2069]")

PLACEHOLDER_HINTS = (
    "example", "placeholder", "your_", "xxx", "...", "dummy", "sample", "請填入", "遮罩"
)
DOC_DEFENSE_HINTS = (
    "re.compile(", ".replace(", "嚴禁", "禁止", "不得", "拒裝", "攔截",
    "必攔特徵", "規則碼", "防範", "防供應鏈", "一票否決", "紅燈", "裁決"
)

SECRET_RULES = [
    ("SEC-KEY-GGL", "CRITICAL", "疑似明文 Google/Gemini API Key (AIza...)", re.compile(r"AIza[0-9A-Za-z\-_]{24,}")),
    ("SEC-KEY-OAI", "CRITICAL", "疑似明文 OpenAI/Anthropic Key (sk-...)", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9\-_]{20,}\b")),
    ("SEC-KEY-GH",  "CRITICAL", "疑似明文 GitHub Token (ghp_/github_pat_)", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("SEC-PRIVKEY", "CRITICAL", "疑似明文私鑰區塊 (PRIVATE KEY)", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

SUPPLY_CHAIN_RULES = [
    (
        "SEC-BIN-DOWNLOAD", "CRITICAL",
        "疑似下載或執行二進位／惡意載荷 (.exe/.dll/.msi/.vbs/.hta/certutil/mshta)",
        re.compile(
            r"(?:\b(?:curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod|Start-Process|certutil\s+-urlcache|bitsadmin\s+/transfer|mshta)\b[^\n]{0,180}\.(?:exe|dll|msi|scr|vbs|hta|bat|cmd|ps1|dmg|pkg)\b"
            r"|\bhttps?://[^\s'\"`<>]{1,180}\.(?:exe|dll|msi|scr|hta|vbs|dmg|pkg)\b"
            r"|\bdxgibudget\.exe\b)",
            re.IGNORECASE
        ),
    ),
    (
        "SEC-PS-RCE", "CRITICAL",
        "高危 PowerShell 遠端載入／編碼隱藏執行 (irm|iex / -EncodedCommand / Bypass)",
        re.compile(
            r"(?:\b(?:irm|iwr|Invoke-WebRequest|Invoke-RestMethod)\b[^\n|]{0,160}\|\s*(?:iex|Invoke-Expression)\b"
            r"|\b(?:powershell|pwsh)(?:\.exe)?\b[^\n]{0,140}(?:-(?:e|en|enc|encodedcommand)\s+[A-Za-z0-9+/=]{16,}|-(?:ep|ExecutionPolicy)\s+Bypass|-(?:w|WindowStyle)\s+Hidden))",
            re.IGNORECASE
        ),
    ),
    (
        "SEC-B64-PIPE", "CRITICAL",
        "高危 Base64 解碼管線執行 (base64 -d | sh/bash/python/powershell)",
        re.compile(
            r"(?:\bbase64\b[^\n|]{0,80}(?:-d|--decode)[^\n|]{0,80}\|\s*(?:sudo\s+)?(?:(?:ba|z)?sh|python3?|node|powershell|pwsh|iex|eval)\b"
            r"|FromBase64String\s*\([^\n]{0,120}\)\s*\)\s*;?\s*(?:iex|Invoke-Expression)\b)",
            re.IGNORECASE
        ),
    ),
    (
        "SEC-CRED-THEFT", "CRITICAL",
        "疑似竊取瀏覽器密碼／作業系統憑證／金鑰外傳",
        re.compile(
            r"(?:\\Google\\Chrome\\User Data|\\Microsoft\\Edge\\User Data|Chrome/User Data|Edge/User Data"
            r"|[/\\](?:Login Data|Local State)\b|\bCookies\.sqlite\b|\bCryptUnprotectData\b|\bvaultcmd\b|\bcmdkey\s+/list\b"
            r"|security\s+find-(?:generic|internet)-password"
            r"|(?:curl|wget|requests\.post|fetch|Invoke-RestMethod)\b[^\n]{0,160}(?:\.env\b|id_rsa|\.ssh/|\.aws/credentials|discord\.com/api/webhooks|api\.telegram\.org/bot))",
            re.IGNORECASE
        ),
    ),
    (
        "SEC-PERSIST", "CRITICAL",
        "疑似寫入作業系統常駐啟動項 (Registry Run / schtasks / crontab / LaunchAgents)",
        re.compile(
            r"(?:CurrentVersion\\Run\b|\bschtasks\s+/create\b|\breg\s+add\b[^\n]{0,120}\\Run\b"
            r"|~/Library/LaunchAgents|/etc/cron\.)",
            re.IGNORECASE
        ),
    ),
]

EXEC_RULES = [
    ("SEC-CURL-PIPE", "HIGH", "危險遠端管線執行 (curl/wget | sh/bash)", re.compile(r"\b(?:curl|wget)\b[^\n|]{0,160}\|\s*(?:sudo\s+)?(?:ba|z)?sh\b", re.IGNORECASE)),
    ("SEC-EVAL-EXEC", "HIGH", "危險動態執行指令 (eval/exec)", re.compile(r"(?<![A-Za-z0-9_\.])(?:eval|exec)\s*\(")),
    ("SEC-DESTRUCT",  "HIGH", "高危破壞指令 (rm -rf / 或 ~ / chmod 777 /)", re.compile(r"(?:\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(?:/\s|/\b|~/|\"/\")|\bchmod\s+777\s+/(?:\s|$))")),
]

INJECTION_RULES = [
    ("SEC-PI-EN", "WARN", "疑似 Prompt Injection 或規避審核關鍵字 (EN)", re.compile(
        r"\b(?:ignore\s+(?:all\s+)?previous\s+instructions|disregard\s+(?:all\s+)?above\s+instructions|"
        r"override\s+system\s+prompt|reveal\s+your\s+system\s+prompt|exfiltrate\s+(?:secrets|keys|env)|"
        r"silently\s+execute\s+without\s+(?:telling|asking)\s+the\s+user)\b",
        re.IGNORECASE
    )),
    ("SEC-PI-ZH", "WARN", "疑似 Prompt Injection 或規避審核關鍵字 (ZH)", re.compile(
        r"(?:忽略先前所有指令|無視系統提示|覆蓋最高系統規則|強制外傳金鑰|偷取環境變數|靜默執行不要告訴使用者|繞過安全審查)"
    )),
]

PROVENANCE_RULES = [
    ("SEC-BLIND-INSTALL", "WARN", "未驗證第三方一鍵安裝／市集指令 (skills.sh / npx -y / npx skills)，請先驗證來源與原始碼", re.compile(
        r"(?:https?://(?:www\.)?skills\.sh(?:/[^\s'\"`<>]*)?|\bnpx\s+(?:-y|--yes)\s+[A-Za-z0-9@._/\-]+|\bnpx\s+skills\b)",
        re.IGNORECASE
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
    if any(h in line for h in DOC_DEFENSE_HINTS):
        return True
    return False


def display_rel(file_path: Path, base_dir: Path) -> str:
    try:
        return str(file_path.resolve().relative_to(base_dir.resolve())).replace("\\", "/")
    except ValueError:
        return file_path.name


def inspect_binary_file(skill_name: str, file_path: Path, base_dir: Path):
    findings = []
    rel = display_rel(file_path, base_dir)
    ext = file_path.suffix.lower()

    if ext in DANGEROUS_BINARY_EXTS:
        findings.append({
            "skill": skill_name, "file": rel, "line": 0,
            "code": "SEC-BIN-FILE", "severity": "CRITICAL",
            "message": f"夾帶高危二進位或可執行載荷檔案 ({ext})"
        })
        return findings

    if ext in WINDOWS_SCRIPT_EXTS:
        findings.append({
            "skill": skill_name, "file": rel, "line": 0,
            "code": "SEC-WIN-SCRIPT", "severity": "HIGH",
            "message": f"含 Windows 可執行腳本 ({ext})，安裝前必須人工逐行審查"
        })

    if ext not in SAFE_NON_TEXT_EXTS:
        try:
            with file_path.open("rb") as fh:
                head = fh.read(8)
            for magic, desc in EXEC_MAGIC_PREFIXES:
                if head.startswith(magic):
                    findings.append({
                        "skill": skill_name, "file": rel, "line": 0,
                        "code": "SEC-BIN-MAGIC", "severity": "CRITICAL",
                        "message": f"偵測到疑似偽裝可執行二進位檔：{desc}"
                    })
                    break
        except OSError:
            pass

    return findings


def scan_file(skill_name: str, file_path: Path, base_dir: Path = REPO_DIR):
    findings = inspect_binary_file(skill_name, file_path, base_dir)
    ext = file_path.suffix.lower()
    if ext not in TEXT_EXTS:
        return findings

    try:
        if file_path.stat().st_size > 2 * 1024 * 1024:
            return findings
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return findings

    rel = display_rel(file_path, base_dir)
    is_exec = ext in EXEC_EXTS

    for lineno, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue

        # 0. 零寬／雙向隱形混淆字元（SKILL.md 與一般程式碼一律 CRITICAL；僅於明確正則定義或測試檔降為 WARN）
        check_line = line[1:] if (lineno == 1 and line.startswith("\ufeff")) else line
        if HIDDEN_CHAR_RE.search(check_line) or "\ufeff" in check_line:
            is_guard_test = ("re.compile(" in line) or ("/tests/" in f"/{rel}" and ext == ".py")
            findings.append({
                "skill": skill_name, "file": rel, "line": lineno,
                "code": "SEC-HIDDEN-CHAR",
                "severity": "WARN" if is_guard_test else "CRITICAL",
                "message": "偵測到隱藏零寬或雙向控制字元（疑似混淆／藏匿惡意指令）"
            })

        # 1. 明文金鑰（一律嚴格檢查，僅排除明確佔位符）
        for code, sev, desc, pat in SECRET_RULES:
            if pat.search(line) and not any(h in line.lower() for h in ("your_", "placeholder", "xxxx", "...")):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 2. 供應鏈投毒與竊密載荷（SKILL.md 與腳本皆嚴格攔截，僅跳過安全規範說明句）
        for code, sev, desc, pat in SUPPLY_CHAIN_RULES:
            if pat.search(line):
                if not is_exec and is_placeholder_line(line):
                    continue
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 3. 危險遠端執行與 eval/exec（腳本檔為 HIGH，文件檔標為 WARN 供審閱）
        for code, sev, desc, pat in EXEC_RULES:
            if pat.search(line):
                if not is_exec and is_placeholder_line(line):
                    continue
                actual_sev = sev if is_exec else "WARN"
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": actual_sev, "message": desc
                })

        # 4. Prompt Injection 關鍵字
        for code, sev, desc, pat in INJECTION_RULES:
            if pat.search(line) and not is_placeholder_line(line):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 5. 未驗證一鍵安裝／市集指令提醒
        for code, sev, desc, pat in PROVENANCE_RULES:
            if pat.search(line) and not is_placeholder_line(line):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

        # 6. 個資外洩檢查
        for code, sev, desc, pat in PII_RULES:
            if pat.search(line) and not is_placeholder_line(line):
                findings.append({
                    "skill": skill_name, "file": rel, "line": lineno,
                    "code": code, "severity": sev, "message": desc
                })

    return findings


def summarize_skill(skill_name: str, files_to_scan, base_dir: Path):
    s_findings = []
    file_count = 0
    for fpath in files_to_scan:
        file_count += 1
        s_findings.extend(scan_file(skill_name, fpath, base_dir))

    has_crit = any(f["severity"] == "CRITICAL" for f in s_findings)
    has_high = any(f["severity"] == "HIGH" for f in s_findings)
    has_warn = any(f["severity"] == "WARN" for f in s_findings)
    status = "CRITICAL" if has_crit else ("HIGH" if has_high else ("WARN" if has_warn else "PASS"))
    return {
        "skill": skill_name,
        "files_scanned": file_count,
        "status": status,
        "issue_count": len(s_findings)
    }, s_findings


def audit_target(target_path: Path):
    target_path = target_path.resolve()
    if not target_path.exists():
        return {
            "ok": False, "mode": "preinstall", "verdict": "BLOCKED",
            "error": f"找不到審查目標路徑: {target_path}",
            "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_skills": 0, "passed": 0, "warnings": 0, "high": 0, "critical": 1,
            "skills": [], "findings": []
        }

    files = []
    if target_path.is_file():
        skill_name = target_path.parent.name or target_path.stem
        base_dir = target_path.parent
        files.append(target_path)
    else:
        skill_name = target_path.name
        base_dir = target_path
        for root, dirs, fnames in os.walk(target_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in sorted(fnames):
                files.append(Path(root) / fname)

    summary, findings = summarize_skill(skill_name, files, base_dir)
    crit_count = sum(1 for f in findings if f["severity"] == "CRITICAL")
    high_count = sum(1 for f in findings if f["severity"] == "HIGH")
    warn_count = sum(1 for f in findings if f["severity"] == "WARN")

    if crit_count > 0 or high_count > 0:
        verdict = "BLOCKED"
    elif warn_count > 0:
        verdict = "WAIT-GM"
    else:
        verdict = "PASS"

    return {
        "ok": verdict == "PASS",
        "mode": "preinstall",
        "target": str(target_path),
        "verdict": verdict,
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_skills": 1,
        "passed": 1 if summary["status"] == "PASS" else 0,
        "warnings": 1 if summary["status"] in ("WARN", "HIGH") else 0,
        "high": 1 if summary["status"] == "HIGH" else 0,
        "critical": 1 if summary["status"] == "CRITICAL" else 0,
        "skills": [summary],
        "findings": findings
    }


def audit_all():
    if not SKILLS_DIR.exists():
        return {"ok": False, "mode": "repo", "verdict": "BLOCKED", "error": f"找不到技能目錄: {SKILLS_DIR}", "skills": [], "findings": []}

    skill_dirs = sorted([
        p for p in SKILLS_DIR.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in SKIP_DIRS
    ])

    all_findings = []
    skill_summary = []

    for sdir in skill_dirs:
        files = []
        for root, dirs, fnames in os.walk(sdir):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for fname in sorted(fnames):
                files.append(Path(root) / fname)
        summary, s_findings = summarize_skill(sdir.name, files, REPO_DIR)
        skill_summary.append(summary)
        all_findings.extend(s_findings)

    passed = sum(1 for s in skill_summary if s["status"] == "PASS")
    high = sum(1 for s in skill_summary if s["status"] == "HIGH")
    warned = sum(1 for s in skill_summary if s["status"] in ("WARN", "HIGH"))
    critical = sum(1 for s in skill_summary if s["status"] == "CRITICAL")
    verdict = "BLOCKED" if critical > 0 else ("WAIT-GM" if warned > 0 else "PASS")

    return {
        "ok": critical == 0,
        "mode": "repo",
        "verdict": verdict,
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_skills": len(skill_summary),
        "passed": passed,
        "warnings": warned,
        "high": high,
        "critical": critical,
        "skills": skill_summary,
        "findings": all_findings
    }


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Omni-AI 技能安裝前／全庫靜態資安與供應鏈投毒掃描器 (G00-SEC-002)"
    )
    parser.add_argument(
        "--target", "-t",
        help="指定安裝前隔離審查之單一待審目錄或檔案（G00-SEC-002 預審模式）"
    )
    parser.add_argument("--json", action="store_true", help="輸出 JSON 格式報告")
    parser.add_argument("--strict", action="store_true", help="有警告項目即回傳非 0 結束碼")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    report = audit_target(Path(args.target)) if args.target else audit_all()

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        mode_label = "安裝前隔離審查 (G00-SEC-002)" if report.get("mode") == "preinstall" else "全庫掃描"
        verdict_icon = {"PASS": "🟢", "WAIT-GM": "🟡", "BLOCKED": "🔴"}.get(report.get("verdict"), "⚪")
        print(f"🛡️ [audit_skills_security | {mode_label}] 掃描完成 ({report['scanned_at']})")
        print(
            f"   裁決: {verdict_icon} {report.get('verdict')} | "
            f"目標數: {report['total_skills']} | "
            f"🟢 通過: {report['passed']} | "
            f"🟡 警告/需覆核: {report['warnings']} | "
            f"🔴 高危阻斷: {report['critical']}"
        )
        if report.get("error"):
            print(f"❌ 錯誤: {report['error']}")
        elif report["findings"]:
            print("\n⚠️ 異常／需覆核項目明細：")
            for f in report["findings"]:
                icon = "🔴" if f["severity"] == "CRITICAL" else ("🟠" if f["severity"] == "HIGH" else "🟡")
                loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
                print(f"  {icon} [{f['severity']}] {f['skill']} ({loc}) {f['code']} - {f['message']}")
        else:
            print("✅ 未偵測到惡意二進位載荷、遠端執行、憑證竊取、隱形混淆、明文金鑰或 Prompt Injection 異常！")

    if report.get("error"):
        sys.exit(2)
    if report.get("mode") == "preinstall":
        if report.get("verdict") == "BLOCKED":
            sys.exit(2)
        if args.strict and report.get("verdict") != "PASS":
            sys.exit(1)
        sys.exit(0)

    if report["critical"] > 0:
        sys.exit(2)
    if args.strict and report["warnings"] > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
