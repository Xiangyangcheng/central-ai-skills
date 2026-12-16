STATUS: WAIT-GM

# 🛡️ 全倉庫技能資安、重複、收費與無說明檔清查報告 (`SKILL_SANITIZE_REPORT`)
- **清查時間**：2026-12-16 13:52
- **掃描總數**：85 個技能／目錄（全程唯讀，未刪除任何檔案）
- **清查統計**：資安提醒 6 ｜ 重複項 10 ｜ 付費項 3 ｜ 無說明檔 10

## (A) 資訊安全漏洞與高危評估
| 技能名稱 | 位置 | 歸屬 | 偵測風險特徵 | 處理建議 |
| :--- | :--- | :--- | :--- | :--- |
| `smart-file-organizer` | `smart-file-organizer` | 是 | DESTRUCTIVE_RM(高危破壞指令 rm -rf @ SKILL.md) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |
| `sources` | `sources` | 是 | DESTRUCTIVE_RM(高危破壞指令 rm -rf @ clean.sh)；DESTRUCTIVE_RM(高危破壞指令 rm -rf @ running-real-runs.en.md)；DESTRUCTIVE_RM(高危破壞指令 rm -rf @ running-real-runs.md)；DYNAMIC_EXEC(動態執行風險 eval()/exec()/curl|bash @ test_build_dist.py) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |
| `generate-image` | `skills/generate-image` | 是 | EXT_EXFIL(外部資料 POST 傳送端點（需核對授權） @ SKILL.md) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |
| `termux-disk-cleaner` | `skills/termux-disk-cleaner` | 是 | DESTRUCTIVE_RM(高危破壞指令 rm -rf @ clean.sh) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |
| `universal-examprep-skill` | `skills/universal-examprep-skill` | 是 | DESTRUCTIVE_RM(高危破壞指令 rm -rf @ running-real-runs.en.md)；DESTRUCTIVE_RM(高危破壞指令 rm -rf @ running-real-runs.md)；DYNAMIC_EXEC(動態執行風險 eval()/exec()/curl|bash @ test_build_dist.py)；EXT_EXFIL(外部資料 POST 傳送端點（需核對授權） @ openai_study_guide.py) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |
| `smart-file-organizer` | `~/central-ai-skills/smart-file-organizer` | 本機 | DESTRUCTIVE_RM(高危破壞指令 rm -rf @ SKILL.md) | 人工複核腳本安全性（確認非破壞性或移入 _archive/） |

## (B) 疑似重複技能組別
| 重複群組 | 建議保留主技能 | 疑似重複副本 | 處理建議 |
| :--- | :--- | :--- | :--- |
| `archify` | `archify (雲端倉庫 (Central))` | `skills/archify (雲端倉庫 (Central/skills))` | 建議合併淘汰（歸檔至 `_archive/`，保留主技能 `archify`） |
| `modernwebguidance` | `modern-web-guidance (雲端倉庫 (Central))` | `~/central-ai-skills/modern-web-guidance (本機技能 (Claude))` | 本機重複副本（保留 `modern-web-guidance`；屬外部目錄僅提醒人工確認，不自動刪） |
| `modernwebguidance` | `modern-web-guidance (雲端倉庫 (Central))` | `~/central-ai-skills/modern-web-guidance (本機技能 (Codex))` | 本機重複副本（保留 `modern-web-guidance`；屬外部目錄僅提醒人工確認，不自動刪） |
| `modernwebguidance` | `modern-web-guidance (雲端倉庫 (Central))` | `~/central-ai-skills/modern-web-guidance (本機技能 (Agents))` | 本機重複副本（保留 `modern-web-guidance`；屬外部目錄僅提醒人工確認，不自動刪） |
| `reverseengineering` | `~/.gemini/skills/reverse-engineering (本機技能 (Gemini))` | `~/.claude/skills/reverse-engineering (本機技能 (Claude))` | 本機重複副本（保留 `~/.gemini/skills/reverse-engineering`；屬外部目錄僅提醒人工確認，不自動刪） |
| `reverseengineering` | `~/.gemini/skills/reverse-engineering (本機技能 (Gemini))` | `~/.codex/skills/reverse-engineering (本機技能 (Codex))` | 本機重複副本（保留 `~/.gemini/skills/reverse-engineering`；屬外部目錄僅提醒人工確認，不自動刪） |
| `reverseengineering` | `~/.gemini/skills/reverse-engineering (本機技能 (Gemini))` | `~/.agents/skills/reverse-engineering (本機技能 (Agents))` | 本機重複副本（保留 `~/.gemini/skills/reverse-engineering`；屬外部目錄僅提醒人工確認，不自動刪） |
| `smartfileorganizer` | `smart-file-organizer (雲端倉庫 (Central))` | `~/central-ai-skills/smart-file-organizer (本機技能 (Gemini))` | 本機重複副本（保留 `smart-file-organizer`；屬外部目錄僅提醒人工確認，不自動刪） |
| `threetierintegrationaudit` | `three-tier-integration-audit (雲端倉庫 (Central))` | `~/.gemini/skills/three-tier-integration-audit (本機技能 (Gemini))` | 本機重複副本（保留 `three-tier-integration-audit`；屬外部目錄僅提醒人工確認，不自動刪） |
| `youtubeagentbuilder` | `youtube-agent-builder (雲端倉庫 (Central))` | `~/central-ai-skills/youtube-agent-builder (本機技能 (Gemini))` | 本機重複副本（保留 `youtube-agent-builder`；屬外部目錄僅提醒人工確認，不自動刪） |

## (C) 真正收費／強制付費 API 技能與免費安全替代方案
| 技能名稱 | 位置 | 付費依據 | 免費開源安全替代方案 | 處理建議 |
| :--- | :--- | :--- | :--- | :--- |
| `copilot-fetch-x` | `skills/copilot-fetch-x` | `Requires an active Copilot Plus` | 改以免費公開 oEmbed / FxTwitter JSON API + 純 Python `urllib`（免 Key、MIT 授權） | 建議建立免費替代 `free-web-fetch` 並歸檔淘汰付費 Copilot Plus 技能 |
| `copilot-youtube-transcript` | `skills/copilot-youtube-transcript` | `Requires an active Copilot Plus` | 保留既有機制 `youtube-agent-builder`（或純開源免 Key `yt-dlp` / `youtube-transcript-api`） | 已有免費開源替代，建議歸檔淘汰付費 Copilot Plus 技能 |
| `generate-image` | `skills/generate-image` | `paid per image` | 優先改用倉庫既有 `skills/gemini-native-draw`（Gemini 免費層）或 `archify`（零依賴 HTML+SVG 圖表） | 可移除 OpenAI 付費路徑，改保留免費 Gemini 路徑或整合至 `gemini-native-draw` |

## (D) 無說明檔目錄分類（架構白名單 vs 空殼淘汰）
| 目錄名稱 | 位置 | 內含檔數 | 類型判定 | 處理建議 |
| :--- | :--- | :--- | :--- | :--- |
| `data` | `data` | 13 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `docs` | `docs` | 9 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `manifest` | `manifest` | 1 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `memory` | `memory` | 15 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `rules` | `rules` | 2 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `sources` | `sources` | 686 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `workflows` | `workflows` | 1 | 已知架構子目錄 | 加入 `build_dashboard.py` 排除白名單（保留目錄，不刪除） |
| `context-compression` | `skills/context-compression` | 0 | 無說明檔空殼目錄 | 建議歸檔刪除至 `_archive/`（可隨時還原） |
| `memory-defrag` | `skills/memory-defrag` | 0 | 無說明檔空殼目錄 | 建議歸檔刪除至 `_archive/`（可隨時還原） |
| `project-memory` | `skills/project-memory` | 0 | 無說明檔空殼目錄 | 建議歸檔刪除至 `_archive/`（可隨時還原） |

## 📦 待 GM 核准之 `--execute` 執行清單（紅燈閘門保護）
- **預計加入 `build_dashboard.py` 白名單（保留不刪）**：`data, docs, manifest, memory, rules, sources, workflows`
- **預計建立免費替代技能**：`skills/free-web-fetch/SKILL.md`
- **預計移動備份至 `_archive/YYYY-MM-DD_sanitize/`（共 6 項）**：
  - `skills/archify`：重複技能（主版本為 archify）
  - `skills/copilot-fetch-x`：強制付費授權（Requires an active Copilot Plus）；替代方案：改以免費公開 oEmbed / FxTwitter JSON API + 純 Python `urllib`（免 Key、MIT 授權）
  - `skills/copilot-youtube-transcript`：強制付費授權（Requires an active Copilot Plus）；替代方案：保留既有機制 `youtube-agent-builder`（或純開源免 Key `yt-dlp` / `youtube-transcript-api`）
  - `skills/context-compression`：無 SKILL.md / README.md 空殼目錄（檔數=0）
  - `skills/memory-defrag`：無 SKILL.md / README.md 空殼目錄（檔數=0）
  - `skills/project-memory`：無 SKILL.md / README.md 空殼目錄（檔數=0）

## 🚦 GM 核准與執行指令
1. 審閱無誤後核准放行：`python ground-control/gc_engine.py approve SANITIZE-CLEANUP`
2. 執行可還原歸檔與重建面板：`python ground-control/gc_engine.py skill-sanitize --execute`
