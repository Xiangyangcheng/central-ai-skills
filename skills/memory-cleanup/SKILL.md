---
name: memory-cleanup
description: >-
  Audit and clean AI memory and rule files (SOUL.md, MEMORY.md, AGENTS.md,
  GEMINI.md, IRON_RULES.md, GUARDRAILS.md, PROGRESS.md, memory/*, HANDOFF.md)
  to remove duplicates, outdated information, contradictions, and completed
  tasks while preserving preferences, confirmed versions, decision rationale,
  and active work. Use when the user asks to organize/clean their AI memory
  ("整理大腦", "每週整理記憶", "檢查 SOUL 與 MEMORY", "memory cleanup") or
  initialize SOUL.md and MEMORY.md templates.
---

# Memory Cleanup (每週記憶整理 / 整理大腦)

This skill audits persistent AI collaboration and memory files to prevent bloat,
stale rules, and contradictions. It enforces a strict **proposal-first,
confirm-before-edit** safety protocol and integrates natively with
`Xiangyangcheng/central-ai-skills` as well as standalone project repos.

## Central Repository Reference

- **Central SSOT Repo**: `https://github.com/Xiangyangcheng/central-ai-skills`
- **Primary Memory Paths**: `memory/SOUL.md`, `memory/MEMORY.md`, `memory/RULES.md`, `memory/INDEX.md`, `memory/PROGRESS.md`, `memory/TASKS.md`
- **Root Governance Paths**: `IRON_RULES.md`, `GUARDRAILS.md`, `PROGRESS.md`, `TODO.md`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`
- **Bundled Templates** (`assets/`): `assets/SOUL.md`, `assets/MEMORY.md`

## Workflow

### Step 1: Discover Target Files

Search the current workspace (or `~/central-ai-skills` / `Xiangyangcheng/central-ai-skills` when working on central memory) for:
- `SOUL.md`, `MEMORY.md`, `memory/SOUL.md`, `memory/MEMORY.md`
- `memory/RULES.md`, `memory/INDEX.md`, `memory/PROGRESS.md`, `memory/TASKS.md`
- `IRON_RULES.md`, `GUARDRAILS.md`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`
- `PROGRESS.md`, `TODO.md`, `HANDOFF.md`, `docs/handoffs/`

If `ground-control/gc_engine.py` is available in the repo, you may run its read-only `mem-audit` check for additional signals (never auto-edit).

If no target files exist:
1. Inform the user that no `SOUL.md` or `MEMORY.md` was found in the current workspace.
2. Offer to initialize them from `assets/SOUL.md` and `assets/MEMORY.md`, or invite the user to paste the content to audit.

### Step 2: Audit Across 5 Dimensions

Read all discovered files completely and analyze them against these five checks:

1. **重複規則與冗餘內容 (Duplicates & Redundancy)**
   - Identical or overlapping rules stated across `SOUL.md`, `MEMORY.md`, `IRON_RULES.md`, `GUARDRAILS.md`, `AGENTS.md`, or `GEMINI.md`.
2. **過時資訊與舊版本紀錄 (Outdated / Superseded Info)**
   - Older versions, deprecated workflows, or stale statuses superseded by newer confirmed entries.
3. **互相矛盾的設定 (Contradictions & Conflicts)**
   - Rules or preferences that conflict with each other. **Never silently pick a winner** — quote both sides with exact file/line references and ask the user to decide.
4. **已完成的任務 (Completed Tasks)**
   - Finished items lingering in active lists (`TODO.md`, `TASKS.md`, `MEMORY.md`). Split into:
     - **值得歸檔 (Archive)**: Milestones/decisions worth summarizing briefly in Archive.
     - **可移除 (Remove)**: Transient one-off items with no long-term reference value.
5. **必須保留的核心內容 (Must-Keep Core)**
   - User preferences and hard guardrails (e.g., quota limits, zero-key-in-git, output compression)
   - Latest confirmed versions and active project state
   - Decision rationale (**Why**, not just what)
   - Unfinished work and active blockers

### Step 3: Present Cleanup Proposal (DO NOT EDIT YET)

**CRITICAL**: Never modify or delete any memory file during this step.

Present a concise, structured proposal (Traditional Chinese, result-oriented):
1. **發現衝突（需要你裁決）** — Side-by-side quote + file paths + recommended resolution.
2. **建議合併／精簡（重複規則）** — What to consolidate and proposed wording.
3. **建議更新／移除（過時資訊）** — What is superseded and why.
4. **建議歸檔／清理（已完成任務）** — Archive vs. remove breakdown.
5. **確認保留的核心項目** — Checklist verifying preferences, confirmed versions, rationale, and unfinished work stay intact.

End by asking: 「請確認以上整理建議；沒問題請回覆『確認，請執行整理』，或指定要保留／調整的項目。」

### Step 4: Execute Only After Explicit Confirmation

Once the user confirms (fully or with adjustments):
1. Apply only the approved changes to the target files.
2. Update the `最後整理日期` (Last Cleaned) date stamp in modified files.
3. Keep `SOUL.md` (stable principles) and `MEMORY.md` (evolving facts/decisions) cleanly separated.
4. If inside `central-ai-skills`, append a brief cleanup entry to `PROGRESS.md` (per `IRON_RULES.md`) and remind/offer to sync via PR or `git push`.
5. If files cannot be written directly in the current environment, output the full updated Markdown blocks for manual saving.
