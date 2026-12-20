---
name: getfoss-discovery
description: 在小米平板 8 透過 GetFoss 探索 Android/跨平台 FOSS 應用，並僅經官方 GitHub Releases API 取得 APK 連結與核對 SHA-256 雜湊。
---

# GetFoss FOSS 應用探索與驗證

- 網頁目錄：https://getfoss.space
- GitHub：https://github.com/Setups-Works/getfoss（MIT，Android 7.0+）
- 最新 Release：https://github.com/Setups-Works/getfoss/releases/latest

## 安全鐵律
1. 只點官方 GitHub Releases 下載連結，不信任第三方鏡像站。
2. 下載 APK 後必核對雜湊：`bash scripts/fetch_getfoss_apk.sh /path/to/app.apk`
3. 瀏覽 GetFoss 目錄或查最新 APK 連結：`bash scripts/fetch_getfoss_apk.sh`
