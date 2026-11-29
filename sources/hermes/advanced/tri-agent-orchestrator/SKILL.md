---
name: tri-agent-orchestrator
description: 協調 Hermes、Gemini CLI 與 Claude Code 之間的記憶交接、任務分工編排，並在每次任務完成後執行自動調優與規則沉澱。
---

# 三代理編排與自動調優技能 (Tri-Agent Orchestrator)

## 執行流程
1. **載入共享記憶**：讀取專案根目錄的 `AGENTS.md` 與 `.memory/STATE.md`，確認上一個 AI 工具留下的進度與已讀檔案清單。
2. **任務適配性評估**：
   - 若目前任務屬於「讀取大量 PDF/長文」但使用者正開啟 Claude Code，主動建議可切換由 Gemini CLI 處理以節省額度，或先做分段摘要。
   - 若目前任務屬於「修改核心 Python/JS 程式」，啟用嚴格測試驗證護欄（先檢查語法與試跑，通過才算完成）。
3. **自動調優（Post-Task Tuning）**：
   - 任務完成並通過 `CHECKLIST.md` 驗收後，檢視本次過程是否遇到新的報錯或環境限制（例如 Termux 路徑或 API 格式問題）。
   - 將這次學到的「避坑經驗」自動濃縮成一句話，追加寫入 `AGENTS.md` 或 `.memory/STATE.md`，讓下一個接手的 AI 工具直接受惠。
