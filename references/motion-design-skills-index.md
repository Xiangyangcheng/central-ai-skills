# 動態設計開源技能按需參考索引（Motion Design Skills Index）

> **定位與使用方式**：本檔為按需查閱之純文字參考索引（不列入開工必讀，零 Token 常駐稅；無須預先 `git clone` 進本機）。所有專案套用時皆須優先遵守專案 `DESIGN.md`、`AGENTS.md` 低規裝置防崩潰底線（手機／小米平板 8／4GB RAM 筆電、禁 `backdrop-filter: blur()`、尊重 `prefers-reduced-motion`）與「唯讀提案 → `ok` 放行 → 獨立審查」三棒接力流程。

---

## 1. 動態設計開源技能收錄總表

| 優先級／定位 | 開源儲存庫 | 核心能力與專長 | 本生態適用邊界與紅線 |
| :--- | :--- | :--- | :--- |
| **1. 優先參考** | `AThevon/genjutsu` | 跨端互動動態設計技能（支援 GSAP / Three.js / CSS / Android / Apple），核心工作流採「**先提出互動構想、經使用者批准後再實作**」。 | 協作節奏與本生態「三棒接力標準 v1.0（唯讀提案 → `ok` 放行 → 獨立審查）」高度一致；零依賴主線專案僅取其純 CSS／互動提案方法論，不引入重型外部套件。 |
| **2. 按需參考** | `CloudAI-X/threejs-skills` | 網頁 3D 幾何建構、材質、三點打光與著色器（Shaders）技能集。 | 套用至 `jh-cap-exam` 時，**必須嚴格遵守專案低面數與低規降級規範**：單場景 `< 250 tris`、`shadowMap.enabled = false`、`Points <= 18`、`pixelRatio <= 1.5`、全站 WebGL Context `<= 1`、零 `.glb`、僅 `full` 級寬螢幕啟用、`lite`/`off` 與低規自動無縫降級 CSS 3D＋SVG。 |
| **3. 僅借鏡規範** | `LottieFiles/motion-design-skill` | 動效緩動曲線（Easing）、時長節奏（Duration）與多元素動作編排（Choreography）原則。 | **僅參考動效規格與時序原則，不導入 Lottie 執行期套件或外部 JSON 動畫資產**；零依賴專案一律維持純 CSS `transform`/`opacity` 實作。 |
| **4. 獨立展示頁備查** | `greensock/gsap-skills` | GSAP 捲動觸發（ScrollTrigger）與複雜時間軸（Timeline）編排技能包。 | 僅限未來獨立行銷／視覺展示頁按需評估；**嚴禁導入零外部依賴主線專案**（如 `jh-cap-exam`、`skill-dashboard.html`）。 |
| **5. 暫緩／備查** | `zanwei/design-dna` | 視覺設計系統與風格基因萃取參考技能。 | 儲存庫較久未更新，暫緩導入；既有專案設計規格一律以專案根目錄純文件型 **`DESIGN.md`** 作為唯一設計基準。 |

---

## 2. 查閱與落地守則（Quick Guardrails）

1. **按需查閱**：僅在規劃互動動效、3D 視覺微調或建立新展示頁時查閱本索引，不增加日常對話上下文負擔。
2. **零依賴優先**：主線學習工具優先採純 CSS 合成動畫（`transform`、`opacity`）與輕量內聯 SVG；禁止為單一動效引入 React、Vite、GSAP 或外部 CDN。
3. **三棒接力落地**：借鏡任何技能構想前，必先產出唯讀互動提案（含低規降級方案與觸控熱區 `>= 44px` 確認），經 GM 回覆 `ok` 後才單線實作並交由獨立審查把關。
