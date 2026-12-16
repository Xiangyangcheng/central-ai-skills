---
name: reverse-engineering
description: 跨平台逆向工程與靜態安全分析專家（支援 Android APK/DEX、前端 JS 反混淆、原生二進位 ELF/PE）。遵循「優先讀、壓縮長文、結束存」鐵律。
---

# 逆向工程全領域精簡執行規範

## 0. 最高鐵律與合規邊界
1. **優先讀**：分析前先查閱 `~/central-ai-skills/PROGRESS.md` 與目標目錄現有分析報告，禁止重複反編譯或重複搜索。
2. **壓縮長文**：反編譯產出極龐大，嚴禁整份讀取原始碼；一律先用 `grep` / `rg` / `strings` 定位關鍵入口與特徵字串，僅提取核心片段進行高密度摘要。
3. **結束存**：分析完成後，將關鍵結構、演算法邏輯與發現摘要寫入 `~/central-ai-skills/PROGRESS.md` 並自動同步推送。
4. **安全與合法邊界**：僅用於授權安全審計、相容性研究、惡意軟體分析與教學除錯；嚴禁生成繞過付費/DRM 保護之破解補丁或攻擊性載荷。

## 1. 目標識別與分流工作流
收到目標檔案後，先執行 `file <目標>` 與 `ls -lh` 判斷類型並依對應管線執行：

### A. Android APK / DEX 分析管線
1. **解包與清單檢查**：執行 `apktool d -f <target.apk> -o /tmp/apk_out` 提取 `AndroidManifest.xml` 與資源。
2. **無頭 Java 反編譯**：執行 `jadx -d /tmp/jadx_out --no-res --threads-count 2 <target.apk>` 產出精簡 Java 原始碼。
3. **關鍵字定位**：優先搜尋 `Retrofit`、`OkHttp`、加密類別（`Cipher`、`MessageDigest`、`SecretKeySpec`）或特定 API 端點，僅讀取命中的 `.java` 檔案。

### B. 前端 JavaScript / WebAssembly 分析管線
1. **格式化還原**：若為單行壓縮檔，先執行 `js-beautify <target.js> -o /tmp/clean.js`。
2. **特徵定位**：搜尋 `fetch(`、`XMLHttpRequest`、`crypto`、`sign`、`token`、`atob` 或混淆器特徵（如 `_0x` 陣列）。
3. **邏輯推演**：針對單一加密或簽名函式建立純邏輯還原說明，避免一次性載入超過 300 行混淆碼。

### C. 原生執行檔 (ELF / PE) 與韌體分析管線
1. **基礎指紋與字串**：依序執行 `file`、`readelf -h -l -S`（ELF）、`strings -n 6 <target> | grep -iE "http|key|err|ver|init"`。
2. **無頭反彙編 (`radare2`)**：使用單行指令進行非互動式分析，例如：
   - 列出函數表：`r2 -q -c "aaa; afl" <target>`
   - 反彙編特定函數：`r2 -q -c "aaa; s sym.main; pdf" <target>`
   - 交叉引用追蹤：`r2 -q -c "aaa; axt @ <addr>" <target>`

## 2. 標準化精簡輸出格式
每次分析結束僅輸出以下三段精煉結論：
1. **架構指紋**：檔案類型、架構、加殼/混淆狀態與核心依賴套件。
2. **核心邏輯還原**：關鍵函數呼叫鏈、資料流向與協定/演算法摘要（附檔案路徑與行號）。
3. **安全審計建議**：潛在風險點（如硬編碼金鑰、明文傳輸、不安全加密模式）與防禦修補方案。
