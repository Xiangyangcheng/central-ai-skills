STATUS: STOP

# 跨代理非同步交接單 (Cross-Agent Handoff)
- **任務編號 (Task ID)**：`SYMLINK-SSOT-SYNC`
- **發起代理 (From)**：`AGY-Maker`
- **目標接收 (To)**：`外層 Termux / Gemini CLI Checker / GM`
- **建立時間 (Timestamp)**：`2026-12-16 18:00`

## 1. 任務目標
- 適配 `~/.gemini/skills`、`~/.claude/skills`、`~/.codex/skills`、`~/.agents/skills` 全數整合為指向 `~/central-ai-skills/skills` 之單一真相來源（SSOT）符號連結，自動合併去重為單一卡片、標註「🔗 跨端同步（Gemini / Claude / Codex / Agents 共用）」、徹底消除重複卡片與「🟠 疑似重複」警告，並同步輸出 `manifest/skills.json`、`index.html`、`skill-dashboard.html` 與 `SKILL_INDEX.md`。

## 2. 修改檔案清單
- `skill-dashboard/scripts/build_dashboard.py`：升級 Symlink SSOT 合併去重引擎（目錄級與項目級符號連結皆透過實體路徑解析自動合併至單一卡片，絕不重複建卡或報 `🟠 疑似重複`）、新增紫色「🔗 跨端同步（Gemini / Claude / Codex / Agents 共用）」徽章與環境篩選、修正多行 YAML `>-` 簡介擷取，並同步寫出 `manifest/skills.json`、`index.html`、`skill-dashboard.html` 與 `ground-control/SKILL_INDEX.md`。
- `scripts/build_central.py`：改為動態偵測 `~/central-ai-skills`，自動辨識四大代理符號連結並將 `shared_agents` 與 `cross_sync_label` 寫入 `manifest/skills.json` 與 `INDEX.md`。
- `ground-control/gc_engine.py`：於 `collect_all_skill_entries()` 與 `cmd_dedup_clean()` 加入 SSOT 符號連結保護跳過，防止 `skill-sanitize` 或 `dedup-clean` 誤判共用軟連結為重複項。

## 3. Checker 審查結果
- **裁決狀態**：`PENDING_EXECUTION`（待外層 Termux 執行刷新腳本、`gc_engine.py check` 與 `git push`）。

## 4. 下一步接手指示
1. 請於外層 Termux 貼上本輪輸出之一鍵指令，刷新 `index.html`、`skill-dashboard.html`、`manifest/skills.json` 與 `SKILL_INDEX.md` 並推送至 `https://xiangyangcheng.github.io/central-ai-skills/`。
2. 確認 `🟠 疑似重複 0` 與 Checker `"verdict": "PASS"` 後，將本單首行改為 `STATUS: DONE`。
