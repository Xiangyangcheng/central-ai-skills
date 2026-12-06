---
name: termux-helper
description: 專為 Android Termux 環境設計，在安裝套件或執行系統指令前，優先檢查 pkg 預編譯包以避免漫長的 C++/Rust 本地編譯，並自動避開 Android 權限與路徑限制。
---

# Termux 環境與套件避坑技能 (Termux Helper)

在 Termux（ARM64 Android 環境）進行套件安裝、環境建置或腳本撰寫前，**嚴格禁止直接執行容易觸發漫長本地編譯的 `pip install` 指令**，必須先檢查最佳安裝路徑。

## 執行流程

1. **Termux 專屬檢查**：
   * **避免原地編譯地獄**：若需要安裝含 C/C++/Rust 擴充的 Python 套件（如 `grpcio`、`cryptography`、`numpy`、`pydantic`、`pillow` 等），優先檢查 Termux 官方倉庫是否有預編譯套件（如 `pkg install python-grpcio`、`python-numpy`）。
   * **路徑與權限保護**：確保腳本使用 `#!/data/data/com.termux/files/usr/bin/env python` 或相對路徑，避免寫死 `/usr/bin/` 或存取受限的系統目錄。
   * **背景保活提醒**：若任務需長時間運行，提醒或協助配置 `termux-wake-lock`。
2. **提出安裝建議清單**：向使用者列出預計執行的 `pkg` 或 `pip` 指令，說明原因與預估耗時。
3. **確認後才安裝**：獲得使用者回覆「**確認執行**」後，才在終端機執行安裝與設定指令。
