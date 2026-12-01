# ~/central-ai-skills — 工作進度與待辦清單 (2026-12-01)

## 一、 今日已完成項目 (Done)
- [x] 更新 `.gitignore`，排除金鑰（`*.key`、`*.env`、`*.pem`）、快取、Obsidian 工作區設定與 `test-reports/`
- [x] 移除 `scripts/gemini.key.txt` 與 `.hermes_keys.env` 的 Git 追蹤與外洩風險
- [x] 重建並啟用 `scripts/lib/secret_scan.py` 與 `.git/hooks/pre-commit` 提交前安全掃描鉤子
- [x] 修補 `.github/workflows/hermes_team.yml`（加入 `concurrency`、`timeout-minutes: 15`、鎖定 `actions/checkout@v4.2.2`）與 `scripts/requirements.txt`（鎖定 `PyYAML==6.0.2`）
- [x] 修補 `CP5_obsidian_vault` 系統文件過濾邏輯，通過 62 項 Wave 2 測試與 17 道 Checkpoint Gates
- [x] 刪除毀損檔案 `scripts/sync.py.py` 並同步推送至遠端 `master`（commit `1242f1b`）

## 二、 待執行任務清單 (To-Do)
- [ ] **[高優先] 換發 API Key**：至 Google AI Studio 作廢舊版 Gemini API Key 並重新換發
- [ ] **[高優先] 清理 Git 歷史金鑰**：清除 Commit `3e766c9` 歷史中殘留的 `gemini.key.txt` 紀錄
- [ ] **[中優先] 合併 Wave 3 模組**：安全合併遠端 `origin/feat/v7.3-wave3`（含 `gas/` 與 `.hermes/skills/`）至 `master`
- [ ] **[中優先] 統一主分支與清理舊分支**：統一遠端 `main` 與 `master` 並刪除已合併的 `wave1`～`wave3` 等過期分支
- [ ] **[持續維護] 技能庫同步與防呆**：同步更新 `~/central-ai-skills` 技能檔案並套用相同的 `pre-commit` 金鑰掃描鉤子
