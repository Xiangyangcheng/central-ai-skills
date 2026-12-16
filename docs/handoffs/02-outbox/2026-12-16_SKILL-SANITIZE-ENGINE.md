STATUS: STOP

# 跨代理非同步交接單 (Cross-Agent Handoff)
- **任務編號 (Task ID)**：`SKILL-SANITIZE`
- **發起代理 (From)**：`AGY-Maker`
- **目標接收 (To)**：`外層終端機 / Gemini CLI Checker / GM`
- **建立時間 (Timestamp)**：`2026-12-16 13:31`

## 1. 任務目標
- 建立全倉庫「資安漏洞、重複項、收費項與無說明檔清查暨免費安全替代方案」兩階段引擎 (`gc_engine.py skill-sanitize --scan` / `--execute`)，同步修復 `build_dashboard.py` 子字串 `"pro"` 誤判為收費技能之缺陷。

## 2. 修改檔案清單
- `ground-control/gc_engine.py`：新增 `skill-sanitize --scan`（唯讀掃描四大風險、產出首行 `STATUS: WAIT-GM` 之 `docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md` 與 `ground-control/sanitize_plan.json`，並於 `STATE.md` 掛 `[RED-WAIT-GM] [SANITIZE-CLEANUP]`）與 `--execute`（強制驗 `[APPROVED]` 後才移入 `_archive/YYYY-MM-DD_sanitize/`、建立免費替代、寫入白名單並重建雙頁面板）。
- `skill-dashboard/scripts/build_dashboard.py`：以精準詞界正則 `PAID_STRICT_RE` / `KEY_STRICT_RE` 取代子字串 `"pro"`，根除免費技能被誤標為「需付費」。
- `skill-dashboard/SKILL.md`、`ground-control/LESSONS_LEARNED.md`、`ground-control/data-map.md`、`.antigravity/rules.md`、`GEMINI.md`、`CLAUDE.md`、`AGENTS.md`：同步寫入兩階段 `skill-sanitize` 規範與避坑教訓。

## 3. Checker 審查結果
- **裁決狀態**：`PENDING_EXECUTION`（因 AGY 對話沙盒終端回傳 `bash: permission denied`，尚未實跑全樹腳本掃描，誠實標記 `STATUS: STOP`）。

## 4. 下一步接手指示
1. **第一階段（唯讀清查）**：於外層終端執行 `cd ~/central-ai-skills && python3 ground-control/gc_engine.py skill-sanitize --scan && python3 skill-dashboard/scripts/build_dashboard.py && python3 ground-control/gc_engine.py check`
2. **第二階段（GM 審閱後才執行歸檔）**：檢閱 `docs/handoffs/02-outbox/SKILL_SANITIZE_REPORT.md`，確認無誤後執行 `python3 ground-control/gc_engine.py approve SANITIZE-CLEANUP && python3 ground-control/gc_engine.py skill-sanitize --execute && python3 ground-control/gc_engine.py inbox "AGY-Maker" "SKILL-SANITIZE" "完成技能清查核准歸檔與免費替代升級"`。
