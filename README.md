# Central AI Skills — 中央技能、規則與工作流索引總表

本儲存庫為跨裝置（4GB RAM Windows 筆電、小米平板 8、紅米手機）與跨 AI 代理（Antigravity CLI、Gemini CLI、Claude Code、Hermes）的**單一真相來源（Single Source of Truth）**。

## 1. 全域規則（`rules/`）
| 檔名 | 用途 | 對應本機路徑 |
| :--- | :--- | :--- |
| `rules/GEMINI.md` | 全域開發互動規範、Zero-Crash 鐵律、先問後做紀律與四重品質護欄（完整版） | `~/.gemini/GEMINI.md` |
| `rules/agy-system-guardrails.md` | Antigravity (agy) 系統整合與四重品質護欄獨立規則原文 | 併入 `~/.gemini/GEMINI.md` 第 5–7 節 |

## 2. 標準技能（`*/SKILL.md`）
| 技能名稱 | 路徑 | 核心能力 |
| :--- | :--- | :--- |
| `smart-file-organizer` | `smart-file-organizer/SKILL.md` | 自動備份、多圖與檔案智慧分類、標準化批次重命名、跨文件合併轉 Excel/CSV |
| `youtube-agent-builder` | `youtube-agent-builder/SKILL.md` | YouTube 逐字稿與畫面時間軸解析，沉澱教學影片為領域專家 Skill |
| `three-tier-integration-audit` | `three-tier-integration-audit/SKILL.md` | 三層系統（Obsidian 1.14.5 + 中央技能庫 + Google Sheets 雙軌題庫）漸進式整合與全自動體檢 |

## 3. 工作流定義（`workflows/`）
| 工作流 | 路徑 | 說明 |
| :--- | :--- | :--- |
| 三層系統漸進式整合與體檢 | `workflows/three-tier-integration-audit.md` | Step 0 基線快照 → Step 1 模板與效能 → Step 2 雙軌題庫查驗 → Step 3 五次熔斷測試 → Step 4 人類確認後 `git mv` |

## 4. 分層記憶庫（`memory/`）
- `memory/RULES.md`：按需載入與精簡輸出鐵律。
- `memory/INDEX.md`：專案關鍵字觸發地圖（`ai-automation`、`ipas-ipmvp`、`esg-report`）。
- `memory/KNOWLEDGE_INDEX.md`：已知結論與快取索引。
- `memory/projects/`：各專案獨立隔離之 `PROGRESS.md` 與 `TASKS.md`。
