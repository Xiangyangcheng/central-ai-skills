---
name: work-handoff
description: >-
  Create structured work handoff records at the end of milestones, version
  confirmations, or long conversations, and resume seamlessly from previous
  handoff records in a new conversation. Supports both standalone HANDOFF.md
  and central-ai-skills (docs/handoffs/02-outbox/ with mandatory STATUS header
  and PROGRESS.md sync). Use when the user asks to write or save a handoff
  ("做工作交接", "寫交接紀錄", "整理交接", "結束長對話交接", "handoff") or
  to read a previous handoff before continuing ("讀取上次工作交接紀錄",
  "先看上次交接再繼續", "resume handoff").
---

# Work Handoff (工作交接紀錄與跨對話接續)

This skill standardizes how confirmed project state is captured before ending a
milestone or long conversation, and how a new conversation picks up with zero
context drift. It supports both standard projects (`HANDOFF.md`) and the user's
central hub (`https://github.com/Xiangyangcheng/central-ai-skills`).

## Central Repository Reference

- **Central SSOT Repo**: `https://github.com/Xiangyangcheng/central-ai-skills`
- **Outbox Handoffs**: `docs/handoffs/02-outbox/YYYY-MM-DD_<TOPIC>.md` (Line 1 MUST be strictly `STATUS: DONE`, `STATUS: STOP`, or `STATUS: WAIT-GM`)
- **Progress Ledger**: `PROGRESS.md` (per `IRON_RULES.md`: Read First, Save on Exit)
- **Bundled Template** (`assets/`): `assets/HANDOFF.md`

## Mode A: Writing a Handoff Record (撰寫工作交接)

Use this mode when finishing an important task, confirming a new version, or
wrapping up a long session.

### Step 1: Gather Verified Facts (Strict Separation Rule)

Inspect actual workspace/Git state (`git status`, branch, latest commit, test or
verification results) when inside a repository.

**CRITICAL RULE**: Never promote unconfirmed brainstorming, tentative options,
or open discussions into formal decisions. Strictly separate:
- **已確認事項 (Confirmed Decisions)**: Only decisions the user explicitly confirmed, paired with **決策理由 (Why)**.
- **尚未定案的討論 (Open Discussions)**: Ideas or trade-offs still pending decision, explicitly labeled non-final.

### Step 2: Choose Output Format & Storage Location

1. **Inside `central-ai-skills` (or when storing central cross-device handoffs)**:
   - Save a dated handoff file to `docs/handoffs/02-outbox/YYYY-MM-DD_<TOPIC>.md`.
   - **Mandatory Line 1** (no leading blank lines or headings): `STATUS: DONE`, `STATUS: STOP`, or `STATUS: WAIT-GM` (required by `ground-control/gc_engine.py check`).
   - Append a compressed one-line summary to `PROGRESS.md` (per `IRON_RULES.md`).
   - If long-term confirmed decisions emerged, offer to sync them into `memory/MEMORY.md`.
2. **Inside any other project repository**:
   - Update `HANDOFF.md` at the project root (using `assets/HANDOFF.md` structure), and optionally archive dated snapshots in `docs/handoffs/` if the repo uses it.
3. **Fallback when files cannot be persisted**:
   - Output the complete Markdown handoff in a clean fenced block for manual saving.

### Step 3: Required Handoff Sections

Ensure the handoff clearly covers:
1. **本次進度摘要與最新版本**: Completed milestones, latest confirmed version/branch/commit, and verification status.
2. **已確認的重要決策與理由（Confirmed Only）**: Confirmed conclusions + **Why** + impact scope.
3. **必須遵守的規則與限制**: Guardrails the next session must not break.
4. **關鍵檔案與資源位置**: Exact file paths and change summaries.
5. **尚未完成的事項與卡點**: Pending checklist items, blockers, or unblock conditions.
6. **尚未定案的討論（非正式決策）**: Explicit open questions so they are never treated as final.
7. **下次對話的下一步行動**: Ordered, concrete immediate actions.

After saving, report the exact file path(s) and remind the user they can resume in a new chat with: 「請先讀取上次的工作交接紀錄，再繼續執行。」

---

## Mode B: Resuming from a Handoff Record (讀取交接並接續)

Use this mode when starting a new conversation to pick up prior work.

### Step 1: Locate and Read Context (Read First)

1. Check the workspace (or `Xiangyangcheng/central-ai-skills` if referenced) for:
   - `HANDOFF.md` or the newest file in `docs/handoffs/02-outbox/` / `docs/handoffs/01-inbox/`
   - `PROGRESS.md` (tail/latest entries only — keep context compressed)
   - `memory/SOUL.md`, `memory/MEMORY.md`, `IRON_RULES.md`, `GUARDRAILS.md`, `AGENTS.md`, `GEMINI.md` (as applicable)
2. If no handoff file exists locally, check if the user wants to read from `Xiangyangcheng/central-ai-skills` via `gh`, or ask them to paste it.

### Step 2: Verify Workspace State Against Handoff

Quickly verify `git status` / `git log -n 3` and key referenced files to detect any state drift since the handoff was recorded.

### Step 3: Concise Alignment Summary & Execution

Report back in 3–5 concise bullets (Traditional Chinese):
- 目前最新版本與現況（註明是否與實際檔案狀態一致）
- 必須遵守的核心規則與限制
- 尚未定案的待確認事項
- 預計立即執行的第一步行動

Then proceed immediately (or pause to ask if `STATUS: STOP` / `STATUS: WAIT-GM` or state drift requires user approval).
