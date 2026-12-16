---
name: skill-creator
description: 跨 AI 生態通用標準技能建立器（對齊 tw-gemini-edu-modular-skill-builder 與安全掃描守則）。強制套用固定輸出範本、防虛構／防越界／防個資外洩錯誤清單，以及資訊不足時先詢問再執行的三道品質閘門。
license: MIT
---

# 標準技能建立器 (`skill-creator`)

## 1. 單一職責與跨端共享原則
- 所有新建技能統一落地於 `~/central-ai-skills/skills/<skill-name>/SKILL.md`（透過符號連結 SSOT 自動同步至 Gemini / Claude / Codex / Agents）。
- 每次僅建立單一職責清晰、低 Token 耗用、零外部重型依賴之技能；教育與 PDF 文件轉技能任務應連動遵循 `tw-gemini-edu-modular-skill-builder/SKILL.md`。

## 2. 三大強制檢核閘門
1. **資訊不足先詢問再執行**：目標對象、權威來源、輸入輸出格式任一不明時，強制先一次列點提問確認，禁止猜測開工。
2. **固定輸出範本**：所有新建 `SKILL.md` 必備 `YAML Frontmatter (name/description/license)`、`適用範圍與來源`、`前置確認`、`固定輸出格式` 與 `常見錯誤禁令清單`。
3. **常見錯誤清單（三條紅線）**：
   - 不得虛構來源、法條或數據（未證實者一律標 `【待查核】`）。
   - 不得越界增補超出任務與課綱邊界之內容。
   - 嚴禁寫入明文個資（手機／身分證／個人信箱）與任何 API Key／Token，亦不得包含未授權之 `curl | bash` 或動態 `eval(`。

## 3. 交付前安全與面板驗證
1. `python skill-dashboard/scripts/audit_skills_security.py`
2. `python skill-dashboard/scripts/build_dashboard.py`
