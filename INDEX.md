# Central AI Skills Index (57 Active Skills)

本倉庫為統一 AI 技能庫。所有 AI 代理或模型可直接透過下方 Raw URL 讀取對應的 `SKILL.md` 規範。

| Skill 名稱 | 來源分類 | 檔案數 | 功能摘要 | 統一讀取路徑 |
| :--- | :--- | :---: | :--- | :--- |
| `anthropic-skills` | hermes | 1 | 套用官方標準技能設計與結構化文件處理規範（支援 Markdown、試算表與 PDF 結構化萃取）。 | `skills/anthropic-skills/SKILL.md` |
| `archify` | hermes | 1 | 將程式碼或系統描述轉換為可互動的 HTML/SVG 架構圖、流程圖與時序圖。\n--- | `skills/archify/SKILL.md` |
| `auto-verify-deliver` | hermes | 1 | 在計畫確認後，自動連續執行程式碼與測試；同步在當前目錄建立 CHECKLIST.md 檢查表，透過實際運行結果逐項驗證並勾選確認所有目標皆已達成。 | `skills/auto-verify-deliver/SKILL.md` |
| `autoharness` | hermes | 1 | 在執行自動化任務外圍建立安全檢查閘門（輸入格式檢查、輸出結果驗證、失敗自動回滾），防止 AI 誤改正常檔案。 | `skills/autoharness/SKILL.md` |
| `billion-context` | hermes | 1 | 長對話上下文壓縮與記憶提煉技術：將冗長日誌與文件濃縮為高密度摘要，節省 Token 並防止記憶遺忘。 | `skills/billion-context/SKILL.md` |
| `board-exam-prep` | agents | 4 | > | `skills/board-exam-prep/SKILL.md` |
| `clarify-first` | hermes | 1 | 在執行任何專案計畫、建立專案檔案、修改程式碼或呼叫系統工具之前，強制先將所有關鍵問題一次列出進行需求訪談；獲得使用者明確同意後，自動將計畫存成 PLAN.md 並開始執行。 | `skills/clarify-first/SKILL.md` |
| `clean-deliverable` | hermes | 1 | 任務完成後，過濾所有繁瑣的內部思考過程、指令流水帳與冗餘日誌，僅輸出結構清晰、段落分明且可直接使用的最終成果摘要。 | `skills/clean-deliverable/SKILL.md` |
| `code-review` | hermes | 1 | 在完成程式撰寫或接手現有程式碼時，從安全性、效能、可讀性與極簡原則（KISS/YAGNI）進行體檢，列出改進清單並取得同意後才進行重構。 | `skills/code-review/SKILL.md` |
| `competency-unpacker` | agents | 1 | Unpack a broad standard or competency descriptor into specific, assessable success criteria and sub-skills. Use when interpreting curriculum standards or writing learning objectives. | `skills/competency-unpacker/SKILL.md` |
| `copilot-fetch-x` | copilot | 4 | Fetch the content of an X (Twitter) post using Copilot Plus. Use when the user shares an x.com or twitter.com URL and wants its text or context. Requires an active Copilot Plus license. | `skills/copilot-fetch-x/SKILL.md` |
| `copilot-youtube-transcript` | copilot | 4 | Fetch the transcript of a YouTube video using Copilot Plus. Use when the user shares a YouTube URL and wants its contents, a summary, or quotes. Requires an active Copilot Plus license. | `skills/copilot-youtube-transcript/SKILL.md` |
| `coverage-audit` | agents | 1 | Takes a curriculum framework and a statutory or accreditation requirement list; produces a coverage table, gap summary, and CSV showing which framework content covers each requirement and where gaps exist. | `skills/coverage-audit/SKILL.md` |
| `edu-exam-master` | agents | 1 | 主 Skill：專為 IPMVP 與 iPAS 中級淨零碳規劃管理師考試設計的七階段學習筆記、出題與出題者視角誘答剖析主控規範。所有外部 skill 僅作為補充，不得覆蓋本主 Skill。 | `skills/edu-exam-master/SKILL.md` |
| `edu-learning-hub` | hermes | 1 | version: 3.0.0 | `skills/edu-learning-hub/SKILL.md` |
| `env-health-verify` | hermes | 1 | 檢查 Termux 本機已安裝套件狀態、剩餘儲存空間，以及 Hermes 雲端與試算表連線健康度。 | `skills/env-health-verify/SKILL.md` |
| `exam-cram-coach` | hermes | 1 | 備考教練（Exam Cram Coach）：匯入講義、筆記或考綱，進行逐章節教學、自動出題測驗、錯題追蹤與考前重點整理。 | `skills/exam-cram-coach/SKILL.md` |
| `exam-maker` | hermes | 1 | 依據七大主題結構化筆記產出實戰單選題與詳解 | `skills/exam-maker/SKILL.md` |
| `exam-prep-learning-plan-builder` | agents | 3 | Build a personalized, day-by-day study plan for an upcoming exam, certification, or test. Use this skill whenever someone mentions studying for an exam, prepping for a certification, needs a study schedule, is trying to pass a test by a certain date, or asks for help organizing exam prep, even if they don't use the word "plan" explicitly (e.g. "I have my PMP in 6 weeks and don't know where to start", "help me study for the bar", "I need to prep for the AZ-900"). Also use when someone wants to revise or adjust an existing study plan because their timeline changed, they fell behind, or their confidence in a topic shifted. | `skills/exam-prep-learning-plan-builder/SKILL.md` |
| `exam-ready` | agents | 1 | > | `skills/exam-ready/SKILL.md` |
| `exam-tutor` | hermes | 1 | 專為考試複習與自學打造，先確認學習目標與程度後，啟動「一次一題」互動刷題與蘇格拉底引導模式（嚴禁提前劇透答案），並自動將答錯的題目與弱點寫入當前目錄的 MISTAKES.md。 | `skills/exam-tutor/SKILL.md` |
| `gemini-native-draw` | hermes | 2 | 使用純 Python 標準庫呼叫 Google Gemini 原生生圖 API，產出 PNG 圖片並存入 Obsidian 附件夾。 | `skills/gemini-native-draw/SKILL.md` |
| `generate-image` | hermes | 1 | >- | `skills/generate-image/SKILL.md` |
| `git-safe-commit` | hermes | 1 | 在執行 git add、commit 或 push 前，自動檢查是否誤在系統根目錄操作、是否包含敏感金鑰或龐大快取（如 .cargo、node_modules），生成繁體中文提交訊息並確認後才執行。 | `skills/git-safe-commit/SKILL.md` |
| `gm-assessment-design` | agents | 1 | 鎖定補充 Skill 1/5（GarethManning／評量設計／出題設計）：僅輔助 edu-exam-master 第 05 階段考題效度與評量藍圖設計，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。 | `skills/gm-assessment-design/SKILL.md` |
| `gm-concept-mapping` | agents | 1 | 鎖定補充 Skill 2/5（GarethManning／概念圖解／核心架構）：僅輔助 edu-exam-master 第 02 與第 03 階段建構樹狀核心架構與概念關聯，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。 | `skills/gm-concept-mapping/SKILL.md` |
| `gm-domain20-learner-memory` | agents | 1 | 鎖定補充 Skill 3/5（GarethManning／第 20 領域／學習者互動與記憶強化）：運用 retrieve-first、信心校準與漸進提示策略強化考前記憶與弱點診斷，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。 | `skills/gm-domain20-learner-memory/SKILL.md` |
| `gstack` | hermes | 1 | 產品與全端工程師協作模式：從使用者痛點出發規劃架構，執行嚴格的程式碼審查與自動化驗收。 | `skills/gstack/SKILL.md` |
| `harness2` | hermes | 1 | 透過提案、測試、組合迴圈自動優化 Agent 提示詞與工作流護欄。\n--- | `skills/harness2/SKILL.md` |
| `json-canvas` | copilot | 2 | Create and edit JSON Canvas (.canvas) files with valid nodes, edges, groups, colors, layout, IDs, and referential integrity. Use for Obsidian Canvas files, visual maps, flowcharts, project boards, or any request involving the JSON Canvas format. | `skills/json-canvas/SKILL.md` |
| `learning-agentos` | hermes | 1 | 整合 Obsidian PARA 記憶庫、GAS 弱點同步與 iPAS 淨零碳／IPMVP 國家考試七大主題的自動化學習伴讀技能。 | `skills/learning-agentos/SKILL.md` |
| `llm-wiki` | hermes | 1 | 執行 Karpathy LLM Wiki 四階段知識庫編譯工作流，支援 init（初始化）、ingest（消化素材並建立雙向連結）、query（基於維基查詢並回寫結晶）、lint（健康檢查與矛盾修復）。 | `skills/llm-wiki/SKILL.md` |
| `mattpocock-skills` | hermes | 1 | 工程師實戰開發工作流：強調小步快跑、嚴格型別與防錯邊界檢查、先寫測試再重構。 | `skills/mattpocock-skills/SKILL.md` |
| `memory-keeper` | hermes | 1 | 跨對話保存與接續專案執行記憶，自動維護專案獨立的 .memory/STATE.md 狀態快照與「已消化檔案清單」，強制 AI 下次啟動時直接讀取濃縮記憶，嚴禁重新掃描或讀取已處理過的原始大檔。 | `skills/memory-keeper/SKILL.md` |
| `note-architect` | hermes | 1 | 將原始情報轉化為符合七大主題與 Obsidian 樹狀結構的學習筆記 | `skills/note-architect/SKILL.md` |
| `obsidian-bases` | copilot | 3 | Create and edit Obsidian Bases (.base files) with valid YAML schemas, filters, formulas, properties, summaries, and views. Use for database-like Obsidian views or when the user mentions Bases, .base files, table/card/list views, filters, formulas, or summaries. | `skills/obsidian-bases/SKILL.md` |
| `obsidian-cli` | copilot | 1 | Use the official Obsidian CLI when a task needs Obsidian's running app, index, configured features, command registry, or developer runtime. Use for currently open notes and tabs, workspace state, daily notes, typed properties, tasks, links/backlinks, Bases queries, template resolution, link-aware moves, plugin commands, and plugin/theme debugging; do not use it for ordinary filesystem operations. | `skills/obsidian-cli/SKILL.md` |
| `obsidian-markdown` | copilot | 1 | Create and edit Obsidian-specific Markdown syntax, including wikilinks, embeds, block references and block IDs, callouts, properties, tags, aliases, and comments. Load before adding or changing any of these in a note. | `skills/obsidian-markdown/SKILL.md` |
| `okf` | vault | 3 | Author and maintain Open Knowledge Format (OKF) knowledge bundles — directories of markdown files with YAML frontmatter that capture curated domain knowledge (metrics, tables, datasets, playbooks, glossaries). Use when the user asks to create, generate, or update an OKF bundle, a knowledge bundle, or curated domain context for chat. Once authored, the bundle can be registered as an OKF knowledge source in supported LLM Hub ecosystem hosts. | `skills/okf/SKILL.md` |
| `playwright-cli` | hermes | 1 | 使用低 Token 消耗的 playwright-cli 指令進行網頁點擊、表單填寫與截圖測試；在 Android/Termux 環境下優先使用現有瀏覽器或遠端除錯埠，避免下載肥大核心。 | `skills/playwright-cli/SKILL.md` |
| `pstack` | hermes | 1 | 執行嚴謹的工程除錯與開發流程：先重現問題並建立最小測試案例，確認失敗原因後再修改程式碼，最後驗證測試通過。 | `skills/pstack/SKILL.md` |
| `reg-collector` | hermes | 1 | 永續、能源與認證官方考情與法規搜集員 | `skills/reg-collector/SKILL.md` |
| `replica-skill` | hermes | 1 | 分析現有專案的操作步驟、腳本結構或網頁流程，將其自動提煉並封裝成可重複使用的標準繁體中文 SKILL.md 檔案。 | `skills/replica-skill/SKILL.md` |
| `reverse-engineer` | hermes | 1 | Systematic black-box and white-box reverse engineering workflow for binaries, APKs, APIs, and scripts. | `skills/reverse-engineer/SKILL.md` |
| `reverse-engineer-anything` | hermes | 7 | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA. Use shipped-artifact or requested runtime evidence to explain features, compare versions, decompile code, or guide a reconstruction. Skip REA for ordinary source-repository architecture analysis. | `skills/reverse-engineer-anything/SKILL.md` |
| `spec-kit` | hermes | 1 | 規格驅動開發規範：先寫清楚功能規格、輸入輸出格式與驗收標準（PLAN.md），確認後才允許生成實作程式碼。 | `skills/spec-kit/SKILL.md` |
| `systematic-debug` | hermes | 1 | 當遇到程式報錯、指令失敗或非預期行為時，強制先收集錯誤日誌與分析根本原因（Root Cause），列出修復方案並經使用者確認後，才允許修改程式碼。 | `skills/systematic-debug/SKILL.md` |
| `tablet-anti-truncation-guard` | hermes | 1 | version: 2.0.0 | `skills/tablet-anti-truncation-guard/SKILL.md` |
| `teaching-designer` | hermes | 1 | 專為教師與課程設計者打造，在撰寫教案、講義或考卷前，強制先一次問完教學對象、課綱範圍、題型與難度比例；確認藍圖後才生成 SYLLABUS.md 與完整試題檔案。 | `skills/teaching-designer/SKILL.md` |
| `termux-disk-cleaner` | hermes | 2 | Android 平板 Termux 專屬硬體空間清理與瘦身專家。執行「先掃描確認、再安全清理」流程，釋放套件快取、AI 開發殘留與大型暫存檔。 | `skills/termux-disk-cleaner/SKILL.md` |
| `termux-helper` | hermes | 1 | 專為 Android Termux 環境設計，在安裝套件或執行系統指令前，優先檢查 pkg 預編譯包以避免漫長的 C++/Rust 本地編譯，並自動避開 Android 權限與路徑限制。 | `skills/termux-helper/SKILL.md` |
| `termux-router-cleaner` | agents | 1 | 一鍵清理 Termux 本地路由器與知識庫的殘留快取、日誌與暫存檔，並自動檢測補齊缺失的 Node.js 套件與設定檔。 | `skills/termux-router-cleaner/SKILL.md` |
| `tri-agent-orchestrator` | hermes | 1 | 協調 Hermes、Gemini CLI 與 Claude Code 之間的記憶交接、任務分工編排，並在每次任務完成後執行自動調優與規則沉澱。 | `skills/tri-agent-orchestrator/SKILL.md` |
| `universal-examprep-skill` | agents | 603 | 帮助学生在临考前进行结构化极速复习：解析课程资料/大纲/重点，按章节生成 wiki 知识库与标准题库，组织针对性刷题与判分，并记录复习进度和错题。当用户即将考试、需要快速复习计划、练习题、错题复盘或考前小抄时使用（关键词：期末/备考/复习/刷题/划重点/错题；exam, cram, study plan, quiz, review）。不适用于长期学习规划、与考试无关的写作或编程任务。 | `skills/universal-examprep-skill/SKILL.md` |
| `verification-and-audit-discipline` | hermes | 1 | 工程與驗證稽核鐵律：禁止未經真實執行的虛假回報，規定精準驗證網頁 HTML 與指令證據的方法。 | `skills/verification-and-audit-discipline/SKILL.md` |
| `zn-distractor-error-analysis` | agents | 1 | 鎖定補充 Skill 5/5（ZeKaiNie／誘答設計／錯題剖析）：強化考場陷阱選項設計與出題者視角逐項誘答剖析，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。 | `skills/zn-distractor-error-analysis/SKILL.md` |
| `zn-source-grounding` | agents | 1 | 鎖定補充 Skill 4/5（ZeKaiNie／講義溯源防幻覺／依據本地講義出題）：強制所有考點、公式與試題溯源本地講義，超綱或不確定一律標「待查核」，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。 | `skills/zn-source-grounding/SKILL.md` |