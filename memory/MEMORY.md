# MEMORY.md — 中央長期記憶與重要決策帳本

> 位置：`memory/MEMORY.md`（單一真相來源：`https://github.com/Xiangyangcheng/central-ai-skills`）
> 維護週期：建議每週執行一次 `memory-cleanup`（整理大腦），由 AI 先列建議、經確認後更新。
> 最後整理日期：2026-12-23

## 1. 中央庫現況與核心入口
- **中央儲存庫（SSOT）**：`https://github.com/Xiangyangcheng/central-ai-skills`（預設分支：`main`）
- **技能集中目錄**：`skills/`（跨端代理統一對接來源）
- **分層記憶目錄**：`memory/`（`SOUL.md`、`MEMORY.md`、`RULES.md`、`INDEX.md`、`KNOWLEDGE_INDEX.md`、`PROGRESS.md`、`TASKS.md`、`projects/`）
- **跨代理交接目錄**：`docs/handoffs/01-inbox/`、`docs/handoffs/02-outbox/`（首行強制 `STATUS: DONE | STOP | WAIT-GM`）
- **進度總帳與最高鐵律**：`PROGRESS.md`、`IRON_RULES.md`、`GUARDRAILS.md`

## 2. 已確認的重要決策（Decisions & Rationale）
| 日期 | 決策主題 | 已確認結論 | 決策理由（Why） | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-23 | 技能、交接與重要資訊存放處 | 統一集中存放於 `Xiangyangcheng/central-ai-skills`（`skills/`、`memory/`、`docs/handoffs/`） | 作為跨裝置與跨 AI 代理的單一真相來源（SSOT），避免記憶分散與跨對話遺失 | 生效中 |
| 2026-12-23 | AI 記憶維護雙習慣 | 1) 每週以 `memory-cleanup` 健檢記憶（先提案確認再改）；2) 每次重要工作／長對話結束以 `work-handoff` 留存交接紀錄 | 避免規則越積越亂、降低長對話摘要失真並讓新對話可快速無縫接續 | 生效中 |

## 3. 必須遵守的規則與限制（Active Constraints）
- 所有放置於 `docs/handoffs/01-inbox/` 與 `docs/handoffs/02-outbox/` 的交接 `.md` 檔，第一行必須嚴格為 `STATUS: DONE`、`STATUS: STOP` 或 `STATUS: WAIT-GM`（不得有前導空行或標題）。
- 嚴格遵守 `IRON_RULES.md`（優先讀 `PROGRESS.md`、壓縮長文、結束存檔、90%/95% 額度熔斷）與 `GUARDRAILS.md`（零金鑰入 Git）。

## 4. 尚未完成的長期工作（Active Backlog）
- [ ] 建立每週一次記憶整理的固定習慣（可搭配 Antigravity `/schedule` 或本機排程提醒）。
- [ ] 後續於本機執行 `./sync_central.sh` 或 `skill-dashboard/scripts/build_dashboard.py` 將新增的 `memory-cleanup`、`work-handoff` 納入儀表板與 `manifest/skills.json`。

## 5. 待確認事項（Open Questions — 尚未定案）
> 此區塊僅供追蹤尚未定案之議題，**不可視為正式決策**。
- （目前無）

## 6. 已歸檔／已完成摘要（Archive）
- 2026-12-23：建立 `skills/memory-cleanup/`、`skills/work-handoff/`、`memory/SOUL.md` 與 `memory/MEMORY.md`，並同步註冊至 Antigravity 雲端自訂技能。
