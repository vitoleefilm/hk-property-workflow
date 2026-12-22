# 港樓與港經每日選題、標題與實拍頭版封面工作流（零政治・雙模式融合版）

本倉庫封裝了完整的香港樓市與民生財經每日選題自動化工作流（跨平台支援 **Google 雲端 Linux / macOS / Windows**），融合「港樓講事」穩定雙頭條基本盤與「Wally Magazine」S 級單題深挖高上限，並自動抓取網上真實建築／公司門市／人物實拍圖合成 1280×720 港聞財經頭版報紙風封面。

## 目錄結構

| 檔案 | 說明 |
|---|---|
| `playbook.md` | 完整無刪減選題規則手冊（絕對零政治紅線、T0–T4 五級矩陣、量化門檻、雙模式切換、5 套拼盤公式、100 分評審卡、三大粵語爆款詞庫） |
| `fetch_photos.py` | 自動從網上抓取真實香港建築／銀行公司門市／新聞人物實拍原圖（支援新聞頁 `og:image`、Bing Images async 與 Wikimedia 兜底） |
| `render_cover.py` | 跨平台 1280×720 港聞財經頭版報紙風封面合成腳本（支援 `"mode": "split"` 雙頭條版與 `"mode": "single"` S 級單題特刊版；自動適配 Mac / Linux / Windows 繁體粗黑體） |
| `EXPORT_FULL_PROMPT.md` | 兩版完整導出提示詞（版本 A 配合倉庫版；版本 B 零依賴獨立完整版） |
| `MIGRATION_GUIDE.md` | 雲端 Linux（`antigravity.google.com`）與另一台電腦本機遷移保姆級手冊 |
| `requirements.txt` | Python 依賴（`pillow>=10.0.0`） |
| `examples/` | 雙模式封面配置 JSON 範例（`2026-12-21_cover.json`、`2026-12-21_single_demo.json`）與日報範例（`2026-12-21.md`） |
| `docs/` | 頻道深度調研原始報告（`topic_selection_playbook.md`）與近一年半播放量 Top 160 完整榜單（`top160_videos_ranked.md`） |

## 另一台客戶端／雲端快速啟用

1. 在 Antigravity（網頁端 `antigravity.google.com` 或桌面版）掛載或 clone 本倉庫；
2. 確保已安裝 Pillow：`pip3 install -r requirements.txt`；
3. 複製 `EXPORT_FULL_PROMPT.md` 中的 **「版本 A」**（將 `<WORKFLOW_DIR>` 換為本倉庫路徑，雲端掛載通常填 `.`），發送 `/automation` 即可建立每天早上 **9:00（Asia/Shanghai）** 定時任務，試跑無誤後點 **Enable** 啟用。
