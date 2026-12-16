---
name: tw-gemini-edu-modular-skill-builder
description: 免費、MIT 授權的 Document 2 Skill 繁體中文教育與法規模組化技能生成器。將 PDF 講義、環境法規、iPAS 淨零碳／IPMVP 考綱或學校考卷，轉化為具備「固定輸出範本」、「常見錯誤防呆清單」與「資訊不足先詢問再執行」的高穩定度標準 SKILL.md。
license: MIT
---

# Document 2 Skill 教育與法規模組化技能建置規範 (`tw-gemini-edu-modular-skill-builder`)

## 1. 適用情境與單一職責邊界
- **適用素材**：台灣國中段考／會考考卷、iPAS 淨零碳規劃管理師講義、IPMVP 量測驗證手冊、環境／ESG 官方 PDF 法規與 SOP 文件。
- **單一職責**：每份轉化出的技能僅解決一個明確領域任務，嚴禁把不相關的規範塞進同一份 `SKILL.md`；產物須通過 `skill-dashboard/scripts/audit_skills_security.py` 安全檢核。

---

## 2. 三大強制品質檢核規則（不可略過）

### 規則一：資訊不足時「先詢問再執行」（Clarify-Before-Build Gate）
在開始撰寫新 `SKILL.md` 或萃取 PDF 內容前，若發現以下任一資訊缺漏，**強制暫停產出並一次列出精簡問題向使用者確認**，嚴禁擅自腦補：
1. **目標受眾與年級／認證別**不明（例如：國二段考第 3 冊 vs iPAS 中級考科一）。
2. **權威來源檔案或法規版本年度**缺失（例如：未提供 PDF 頁碼、未註明法規修訂年份）。
3. **預期輸出用途與格式**未定（例如：刷題 JSON、費曼白話解析卡、還是條文檢核表）。

### 規則二：常見錯誤防呆清單（Anti-Hallucination & Privacy Guardrails）
所有透過 Document 2 Skill 產出的技能與教材，必須在 `SKILL.md` 內明確寫入並遵守以下三條紅線：
1. **不得虛構來源（Zero Fabricated Citations）**：每條公式、法規條號、數據門檻與考點皆須溯源至使用者提供的 PDF／本地文件；原始素材未記載或無法核實者，一律明確標註 **`【待查核】`**，嚴禁自行編造法條編號或出處年份。
2. **不得越界增補（Strict Scope Boundary）**：嚴格鎖定來源文件範圍與課綱界線；不得擅自將國三／高中超綱觀念混入國二段考技能，亦不得混用 iPAS 與 IPMVP 兩套獨立題庫規格。
3. **嚴禁個資與金鑰外洩（Zero PII & Secrets）**：萃取學校考卷、簽到表或公文 PDF 時，自動移除或遮罩學生姓名、學號、手機號碼（`09XX-XXX-XXX`）、身分證字號、個人信箱與任何 API Key（`AIza...`、`sk-...`、`ghp_...`），絕不寫入公開或共享技能檔。

### 規則三：固定輸出範本（Deterministic Output Template）
每次產出新技能 `SKILL.md` 時，必須嚴格套用下列標準結構（不得遺漏任一區塊）：

```markdown
---
name: <kebab-case-skill-name>
description: <50~120 字繁體中文精準觸發說明，含適用對象與輸入輸出>
license: MIT
---

# <技能繁體中文名稱>

## 1. 來源依據與適用範圍
- **權威來源**：<檔名 / 法規名稱 / 版本日期>
- **適用對象與邊界**：<年級或認證範圍；明確寫出不適用範圍>

## 2. 前置確認（資訊不足先詢問）
- 若缺 <必填條件 1 / 2 / 3>，先提問確認再開始產出。

## 3. 標準執行步驟與固定輸出範本
- Step 1：...
- Step 2：...
- **固定輸出格式**：<明確表格欄位 / JSON Schema / 段落順序>

## 4. 常見錯誤與禁令清單
- [ ] 不得虛構來源與數據（查無一律標 `【待查核】`）
- [ ] 不得越界增補超綱內容
- [ ] 嚴禁明文寫入個資與 API Key
- [ ] 前端／工具產物嚴守零外部重型 CDN 與低規裝置防崩潰底線
```

---

## 3. 完工驗證流程
建立或更新技能後，於外層終端執行：
1. `python skill-dashboard/scripts/audit_skills_security.py`（驗證零明文金鑰、零危險執行與零個資外洩）
2. `python skill-dashboard/scripts/build_dashboard.py`（刷新全生態 `index.html` 與 `SKILL_INDEX.md`）
