Markdown
# 智慧停車場系統（Smart Parking System - Python）

本專案以鍵盤輸入模擬 Webcam 車牌辨識，搭配柵門開關提示、進出場防呆、時間差計費、JSON 持久化存檔與 CSV 報表匯出，完成期末專題實作。

## 專案結構

```text
smart-parking-python/
├── parking.py          # 核心類別：進場、防呆、出場、計費、存檔、CSV 匯出
├── main.py             # 終端機互動選單（含模擬經過 N 分鐘出場）
├── .gitignore          # 排除快取與本機測試存檔
└── README.md           # 專案說明與差異對照