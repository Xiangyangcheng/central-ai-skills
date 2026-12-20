---
name: unlimited-svg-cloud
description: 透過百度官方 Unlimited-SVG Hugging Face Space（ZeroGPU）將教材圖示與 3D UI 標誌轉為可編輯 SVG。禁止在本機下載 2.5 GB ONNX/PyTorch 權重，禁止上傳敏感圖檔。
---

# Unlimited-SVG（雲端 ZeroGPU）

- 官方 Space：https://huggingface.co/spaces/baidu/Unlimited-SVG（支援 JPG/PNG/WEBP，上限 32 MB，2048×2048 畫布）
- GitHub：https://github.com/baidu/Unlimited-SVG

## 參數建議
- 圖表／CAD／圖示／Logo：Temperature 設 `0–0.3`（維持精確幾何）
- 照片／自然場景：Temperature 設 `0.5–0.8`（避免重複筆劃迴圈）
- 啟動：`bash scripts/open_unlimited_svg.sh`
