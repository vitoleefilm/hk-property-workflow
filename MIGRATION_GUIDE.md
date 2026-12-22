# 遷移到另一台電腦或老婆 Google AI Pro 雲端帳號 — 完整保姆級操作手冊

你現在的整套工作流已經封裝在以下資料夾中（跨平台支援 **macOS / Windows / Google 雲端 Linux**）：
`/Users/lxd/.gemini/antigravity/scratch/hk-property-workflow/`

核心檔案只有 **3 個**（另加 2 份導出說明）：
1. `playbook.md` — 完整無刪減選題規則手冊（零政治、雙模式、5 套公式、三大粵語詞庫、100 分評審卡）
2. `fetch_photos.py` — 網上自動抓取真實建築／公司門市／人物實拍圖腳本
3. `render_cover.py` — 跨平台 1280×720 港聞財經頭版報紙風封面合成腳本（自動適配 Mac / Linux / Windows 字體，雲端 Linux 無字體會自動下載開源思源繁體黑體）

---

## 方案一：遷移到你老婆 Google AI Pro 的「雲端 Linux」（最推薦｜筆記本合蓋每天 9:00 照常自動跑）

你有 **兩種做法**（強烈推薦 **1A 掛載檔案版**，封面排版 100% 精準一致；如果圖最快 1 分鐘上線則用 **1B 純提示詞版**）：

### 做法 1A（最穩定｜把 3 個核心檔案放 GitHub 或 Google Drive，再建雲端定時）

1. **準備雲端檔案（二選一）**：
   - **用 GitHub（最推薦）**：用你老婆帳號在 GitHub 建一個 **Private（私有）倉庫**（例如 `hk-property-workflow`），把本機 `/Users/lxd/.gemini/antigravity/scratch/hk-property-workflow/` 裡的 `playbook.md`、`fetch_photos.py`、`render_cover.py` 這 3 個檔案上傳到倉庫根目錄。
   - **或用 Google Drive**：把這 3 個檔案上傳到你老婆 Google Drive 的一個資料夾（例如 `hk-property-workflow`）。
2. **登入 Antigravity 雲端網頁端**：
   - 用瀏覽器打開 **[https://antigravity.google.com](https://antigravity.google.com)**，登入**你老婆的 Google AI Pro 帳號**。
3. **掛載資源並檢查雲端權限**：
   - 在網頁端新建一個 Project 或對話，於 **Resources（資源）** 裡連結剛才的 GitHub 私有倉庫（或 Google Drive 資料夾）。
   - 進入網頁端右上角 **Settings → Permissions**，確認雲端 Remote 權限為默認的 **Always proceed (Turbo)**（這樣早上 9:00 雲端 Linux 跑 Python 抓圖合成封面時不會停下來等人工點確認）。
4. **建立每日早上 9:00 雲端定時任務**：
   - 打開 `EXPORT_FULL_PROMPT.md`，複製裡面的 **「版本 A」**，將 `<WORKFLOW_DIR>` 改成掛載的倉庫根路徑（通常是 `.` 或實際資料夾名），直接發送到雲端對話框。
   - Agent 會自動識別 `/automation`，建立每天早上 `9:00 AM (Asia/Shanghai)` 的雲端定時任務（建議配合試跑一次確認跑通）。
5. **關鍵最後一步：手動打開開關！**
   - 剛建好的雲端自動化默認處於 **Paused（暫停）** 狀態。
   - 點擊對話裡出現的自動化卡片上的 **Enable**，或前往左側 **Automations** 面板找到「港樓每日選題標題與封面工作流」切換為開啟，即正式生效。
   - **手機查收**：你老婆手機安裝 **Antigravity Mobile（iOS / Android）** 登入同一個 Google 帳號，每天早上 9:02 就能直接在手機上看今日選題、標題和 16:9 實拍封面圖！

### 做法 1B（最快 1 分鐘｜完全不傳任何檔案，純貼完整提示詞）

1. 瀏覽器打開 **[https://antigravity.google.com](https://antigravity.google.com)**，登入**你老婆的 Google AI Pro 帳號**。
2. 確認 **Settings → Permissions** 為 **Always proceed (Turbo)**。
3. 打開 `EXPORT_FULL_PROMPT.md`，**整段複製「版本 B（一字不漏・零檔案依賴獨立完整版）」**，直接貼進對話框發送。
4. 建議在回覆中選「先試跑一次」確認雲端 Linux 跑出日報與實拍封面，然後點擊卡片上的 **Enable**（或到 **Automations** 面板啟用）。

---

## 方案二：遷移到「另一台電腦本機」跑（macOS 或 Windows）

適合另一台電腦平時早上 9:00 會開機聯網、不休眠的情況：

### 第 1 步：拷貝檔案夾到新電腦
把你現在這台 Mac 的以下整個資料夾（至少包含 `playbook.md`、`fetch_photos.py`、`render_cover.py`、`EXPORT_FULL_PROMPT.md`）透過 AirDrop / U盤 / 微信檔案傳輸助手 / 網盤拷貝到新電腦的一個固定目錄，例如：
- 新 Mac：`/Users/<新用戶名>/hk-property-workflow`
- 新 Windows：`C:/Users/<新用戶名>/hk-property-workflow`

> 注意：不要放在「下載」或臨時資料夾裡，避免日後誤刪導致定時任務失效。

### 第 2 步：在新電腦安裝 Python 依賴（30 秒）
打開新電腦的終端機（Mac 打開 Terminal；Windows 打開 PowerShell），檢查 Python 3 並安裝圖片合成庫 `pillow`：
```bash
python3 --version
pip3 install pillow
```
（Windows 若使用 `python` 而非 `python3`，則執行 `python -m pip install pillow`。）

驗證字體與腳本是否正常（可選）：
```bash
python3 -c "import PIL; print('Pillow OK:', PIL.__version__)"
```

### 第 3 步：在新電腦的 Antigravity App 建立定時任務
1. 在新電腦打開 **Antigravity App**，登入**你老婆的 Google AI Pro 帳號**。
2. 新開一個對話，打開 `EXPORT_FULL_PROMPT.md`，複製 **「版本 A」**，把裡面的 `<WORKFLOW_DIR>` 全部替換為第 1 步在新電腦放的**絕對路徑**（例如 `/Users/wife/hk-property-workflow`），直接發送。
3. Agent 會讀取 `/automation` 技能、幫你在新電腦建好定時任務，並詢問是否立即試跑一次——**強烈建議選「立即試跑一次」**，讓 Agent 在新電腦實跑一遍並自動把 `read_file`、`write_file`、`fetch_photos.py`、`render_cover.py` 的精確權限寫入配置。
4. 試跑成功並看到今日日報與實拍封面後，點擊自動化卡片上的 **Enable**（或進左側 **Automations** 面板啟用）。

### 第 4 步：防休眠提醒（僅本機方案需要）
如果選本機跑，新電腦必須在**每天早上 9:00 處於開機、未合蓋休眠、聯網且 Antigravity App 正在運行**的狀態；若這台電腦白天也會合蓋，還是強烈建議直接用上面的**方案一（雲端 Linux）**！

---

## 遷移完成後的 4 項驗收清單

- [ ] 第一次試跑成功產出 5–6 條過去 48 小時鮮活新聞與 100 分打分表，且 **0 政治新聞**；
- [ ] 正確宣告今日觸發 **模式 A（單題深挖）** 或 **模式 B（雙頭條／三段）**，給出 3 版繁體粵語標題與 4 步口播大綱；
- [ ] 成功下載真實建築／公司門市／人物實拍圖，合成 1280×720 港聞財經頭版報紙風封面，**繁體字無方框豆腐塊、無錯字、人臉無被印章遮擋**；
- [ ] Automations 面板中該任務狀態已從 **Paused / Disabled** 切換為 **Enabled / Running**，且下次執行時間顯示為隔天 **09:00 (Asia/Shanghai)**。
