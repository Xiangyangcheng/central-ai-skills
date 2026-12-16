---
name: retro-mario-chiptune-audio
description: 免費、MIT 授權、零外部 MP3 依賴的日式紅白機 8-bit ＋ 超級瑪利歐銀河 Web Audio API 合成音效引擎與三級硬體特效探測技能。適用手機、平板、4GB RAM 低規筆電的跨瀏覽器自動喚醒、防爆音節流與無聲視覺／觸覺降級規範。
license: MIT
---

# 日式紅白機 8-bit ＋ 瑪利歐銀河 Web Audio 音效與特效自適應規範 (`retro-mario-chiptune-audio`)

## 1. 核心鐵律（零依賴、零洩漏、跨手機與平板不失聲）
1. **純原生 Web Audio 單例合成**：嚴禁載入外部 MP3 / WAV 或重型音訊套件，全程單例複用 `window.AudioContext || window.webkitAudioContext`。
2. **跨系統自動喚醒 (`ensureAudioReady()`)**：
   - 解決 iOS Safari、Android Chrome、小米平板切換分頁後失聲問題：每次 `play(type)` 前先檢查 `if (!ctx) initContext()`；若 `ctx.state === 'suspended' || ctx.state === 'interrupted'`，必須以非同步 `ctx.resume().then(...)` 確認轉為 `running` 後才排程振盪器，避免首音被吞掉。
   - 全域綁定 `{ passive: true }` 之 `touchstart`、`pointerdown`、`keydown`、`pageshow` 與 `visibilitychange` 持續喚醒守衛，確保手指觸控、觸控筆、外接鍵盤及切回前景分頁皆可即時恢復音訊。
3. **防爆音節流與零記憶體洩漏**：
   - 同類型音效設定 **`60ms` 節流閥**，防止連點關卡節點爆音。
   - 併發振盪器上限鎖定 **`activeOscillators <= 6`**。
   - 每個 `OscillatorNode` 與 `GainNode` 於 `onended` 強制執行 `osc.disconnect()` 與 `gain.disconnect()` 釋放記憶體。
4. **無聲環境觸覺與視覺雙重降級**：
   - 裝置不支援 Web Audio、使用者開啟靜音（`🔇`）或瀏覽器封鎖播放時，靜默降級絕不噴錯，並提供節點脈衝高亮＋安全包裹於 `try/catch` 的輕量觸覺回饋（`if (navigator.vibrate) navigator.vibrate(12)`）。

## 2. 標準五組瑪利歐銀河 Chiptune 音效契約
| 音效代碼 | 觸發時機 | 波形與音高設計 |
| :--- | :--- | :--- |
| `jump` | 點擊地圖關卡節點或切換選項 | `square` 上揚滑音 `180Hz → 520Hz`（約 `0.13s`） |
| `coin` | 答對題目或收集星星 | `square` 經典雙音階 `B5 (987.77Hz) → E6 (1318.51Hz)` |
| `starLaunch` | 開啟下一層挑戰／銀河發射星飛行 | `triangle`＋`sine` 星光琶音 `C5-E5-G5-B5-D6` |
| `stageClear` | 單關 5 題結算及格（`>= 80` 分） | `square` 勝利號角上行旋律 |
| `wrong` | 答錯題目 | `triangle` 柔和低頻雙音 `240Hz → 165Hz` |

## 3. 平板／手機三級特效自適應分級器 (`probeGraphicsTier()`)
修正單靠 `navigator.deviceMemory`（Safari／部分平板回傳 `undefined`）誤判問題，綜合判定三級並支援使用者手動切換（安全存入 `localStorage` 附記憶體備援）：
- **`off` 級**：`prefers-reduced-motion: reduce` 為真，或 `deviceMemory <= 2` → 關閉所有動態粒子、濾鏡光暈與位移動畫，僅呈現高對比靜態 SVG。
- **`lite` 級**（手機與一般平板預設）：僅啟用 GPU 合成層 `transform` / `opacity` 動畫，禁用高耗能 `filter: blur/drop-shadow` 與大量 SVG 粒子。
- **`full` 級**（高階平板與桌面）：啟用銀河星塵閃爍、發射星弧線光軌與過關星星灑落，**嚴格控制粒子總數 `<= 18`** 確保穩定 `60fps`。
