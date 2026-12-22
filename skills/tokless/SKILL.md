---
name: tokless
description: 零外部依賴 Node.js（>=18）程式碼骨架提取、跨目錄抗漂移符號切片與離線 0-Token 會話帳單／MCP 底座審計技能（daoif/tokless），有效降低大檔盲讀與快取滾雪球消耗。
---

# Tokless — 程式碼骨架省流與離線 Token 帳單審計

上游專案：[`daoif/tokless`](https://github.com/daoif/tokless)（MIT，Node.js >= 18，純標準庫零外部依賴，零網路外連）。

## 適用情境與分工邊界

1. **大檔探索先看骨架再精準切片**（探索大型程式碼庫、跨目錄定位函式／類別定義）：
   - 詳見 [`references/code-skeleton.md`](references/code-skeleton.md)。
   - 若本機 Antigravity 已啟用 `agy-fast`，大檔導航優先交給 `agy-fast` 的 `quick_outline` / `read_slices`，**不要同時掛載兩套讀檔路由規則**，避免規則搶道與重複底座稅。
2. **離線 0-Token 帳單體檢與 MCP 瘦身**（排查為什麼額度消耗過快、定位 Prefix Cache 斷層、揪出閒置 Eager MCP）：
   - 詳見 [`references/token-audit.md`](references/token-audit.md)。
   - 此能力為 Tokless 獨有，與 `agy-fast` 完全互補。

## 常用安全指令

```bash
# 1. 全倉行數地圖與目錄骨架
npx -y tokless@latest skeleton . --map
npx -y tokless@latest skeleton ./src --depth 3

# 2. 按符號名精準切片（抗行號漂移）
npx -y tokless@latest slice ./src/server.ts#Server.start --line-numbers

# 3. 離線 0-Token 審計專案常駐規則與 MCP 底座稅
npx -y tokless@latest audit project .

# 4. Antigravity 會話帳單剖析與 A/B 對照（本機環境）
npx -y tokless@latest audit list --source all
npx -y tokless@latest audit session latest
npx -y tokless@latest audit compare latest~1 latest
```

## 安全與避坑守則

- **預設不啟用 `--with-guard`**：`PreToolUse` 子進程攔截鉤子會讓每次讀檔額外啟動 Node 子進程造成延遲，先以規則引導即可；若確需啟用，僅攔截 `>800` 行且未帶行號的盲讀。
- **安裝升級務必帶 `@latest`**：避免 `npx` 命中舊版快取殘留過時設定。
- **配合 `agy mcp disable <name>`**：先用 `audit project` 找出閒置 MCP 再關閉，顯著降低每步固定底座消耗。
