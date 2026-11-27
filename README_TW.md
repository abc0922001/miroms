# Xiaomi ROM Tracker & Open Data · 小米台灣版更新追蹤與全量韌體資料庫

> 語言切換：**正體中文（台灣）** · [简体中文](README.md) · [English](README_EN.md)

本儲存庫（`tw_version` 分支）結合了兩項核心服務：**專為台灣 Xiaomi、REDMI、POCO 使用者打造的「[小米台灣版更新追蹤站](https://abc0922001.github.io/miroms/tw.html)」**，以及**開放免金鑰的「全球全量韌體資料集」**。系統收錄自 2011 年起超過 330 款裝置、5.5 萬筆以上官方韌體紀錄與多語言更新日誌，並自動追蹤超過 130 款台灣販售機型的 HyperOS（澎湃 OS）與 MIUI 更新動態。

| 服務入口 | 適用對象 | 連結 |
| --- | --- | --- |
| **台灣版更新追蹤網頁** | 一般使用者、購機族、刷機玩家 | [開啟 Xiaomi ROM Tracker（tw.html）](https://abc0922001.github.io/miroms/tw.html) |
| **全球全量韌體檢索站** | 查詢全球各區 ROM 與開發版週更 | [前往上游主站 hub.miuier.com](https://hub.miuier.com) |
| **開放 JSON API（V3）** | 開發者、機器人作者、資料分析 | [瀏覽 `api/v3/` 目錄](api/v3/index.json)（亦支援 `https://api.miuier.com/api/v3/`） |

---

## 這個專案能幫你解決什麼問題？

### 一般使用者與購機族：不再盲猜更新進度與維護壽命

- **台版與全球進度同場比對**：每張機型卡片皆將「台灣版（`TWXM`）」與「國際版（`MIXM`）」、中國版、歐洲 EEA 版等分支並列，直接標示 **領先**、**同步** 或 **落後**，不必再到各大論壇詢問「台版推播了沒」。
- **購機前必查「疑似棄更」指標**：系統依據該機型歷次發版的真實間隔天數，以中位數與中位數絕對偏差（MAD）計算動態門檻，並同時參考歷史最大間隔上限；一旦未更新天數異常超標，即自動標示 **疑似棄更**。入手二手機或過季機款前，先看一眼官方維護是否仍在線。
- **更新節奏與安全性更新透明化**：點擊任一地區卡片即可展開完整歷史版本表，逐版檢視發版日期、每次更新的相隔天數、Android 大版本升級軌跡，以及 Android 安全性更新月份。

### 刷機玩家與進階愛好者：跨世代篩選與一鍵分享

- **HyperOS 與 MIUI 自由切換**：網頁預設聚焦最新 HyperOS 機型，可隨時切換至「全部（HyperOS + MIUI）」或純「MIUI」世代，並為從 MIUI 一路升級上來的機種標註 **跨代（含 MIUI）**。
- **篩選網址即時同步，方便社群討論分享**：搜尋關鍵字、品牌（Xiaomi / REDMI / POCO）與更新天數範圍會即時寫入網址參數，複製網址即可把篩選結果直接貼給版友。
- **零廣告、輕量且支援深色／淺色主題**：純靜態網頁搭配隨選載入（On-Demand Rendering）歷史表格，手機與電腦皆能快速開啟，支援跟隨系統或手動切換深色／淺色主題與完整鍵盤無障礙操作。

### 開發者與資料分析玩家：免金鑰、結構化的開放 JSON

- **零門檻串接**：不需申請 API Key，也不必自行維護爬蟲與解密腳本，直接透過 HTTPS 即可讀取結構化的 V3 JSON 資料。
- **多元應用場景**：適合用來打造 Telegram / Discord / LINE 新版韌體推播機器人、統計各品牌與地區的更新頻率差異，或整合進刷機輔助工具。

---

## 台灣版追蹤網頁（`tw.html`）實用查詢範例

網頁會將篩選條件同步至網址參數，你可以直接點擊下方常用連結，或依需求組合參數建立書籤：

| 查詢情境 | 直接開啟連結 |
| --- | --- |
| **台灣版 HyperOS 全部機型（預設）** | `https://abc0922001.github.io/miroms/tw.html` |
| **近 14 天內剛釋出更新的台灣版機型** | `https://abc0922001.github.io/miroms/tw.html?days=14` |
| **篩選 POCO 品牌台灣版機型** | `https://abc0922001.github.io/miroms/tw.html?brand=POCO` |
| **搜尋特定型號或機型代號（以 `14T` 為例）** | `https://abc0922001.github.io/miroms/tw.html?q=14T` |
| **檢視橫跨 HyperOS 與 MIUI 的全世代機型** | `https://abc0922001.github.io/miroms/tw.html?sys=all` |

### 支援的網址參數一覽

| 參數 | 說明 | 可用值 |
| --- | --- | --- |
| `sys` | 篩選系統世代 | `hyperos`（預設）、`all`、`miui` |
| `q` | 關鍵字搜尋 | 機型中文／英文名稱、開發代號（如 `agate`）或版本號 |
| `brand` | 篩選品牌 | `Xiaomi`、`REDMI`、`POCO`、`all` |
| `days` | 篩選最近 N 天內有更新的機型 | `7`、`14`、`30`、`60`、`90`、`365`，亦支援自訂正整數天數 |

---

## 三秒看懂小米韌體版本號

以 **Xiaomi 11T（開發代號 `agate`）** 的台灣版 HyperOS 韌體 `OS1.0.15.0.UKWTWXM`（對應先前 MIUI 世代的 `V14.0.5.0.TKWTWXM`）為例，版本號每一段都藏著關鍵資訊：

| 區段 | 範例 | 含義說明 |
| --- | --- | --- |
| **系統與版號** | `OS1.0.15.0` / `V14.0.5.0` | `OS` 代表 **HyperOS**，`V` 代表 **MIUI**，後方為大版本與修訂號 |
| **尾碼第 1 碼** | `U` | Android 大版本代號：`T` = Android 13、`U` = Android 14、`V` = Android 15、`W` = Android 16、`X` = Android 17 |
| **尾碼第 2–3 碼** | `KW` | 機型專屬識別碼（例如 `KW` 代表 Xiaomi 11T） |
| **尾碼第 4–5 碼** | `TW` | 銷售區域代號：`TW` = 台灣、`MI` = 國際版、`CN` = 中國、`EA` = 歐洲 EEA、`HK` = 香港、`JP` = 日本、`IN` = 印度、`RU` = 俄羅斯、`ID` = 印尼 |
| **尾碼末 2 碼** | `XM` | 通路與電信商代號：`XM` 代表小米官方公開版；若為其他字母組合，則屬特定電信商客製版 |

### 安裝包格式差異

- **Recovery 卡刷包（`.zip`）**：供系統內建更新器手動選擇安裝包，或於 Recovery 模式升級使用（例如 `miui_AGATETWGlobal_OS1.0.15.0.UKWTWXM_04ec99268e_14.0.zip`）。
- **Fastboot 線刷包（`.tgz`）**：完整分區映像壓縮檔，供解鎖 Bootloader 後透過電腦 MiFlash 工具線刷救磚或跨區刷機使用（例如 `agate_tw_global_images_OS1.0.15.0.UKWTWXM_20250905.0000.00_14.0_tw_1615b6324d.tgz`）。

---

## 開放資料 API 快速上手（推薦使用 V3）

所有資料皆為純靜態 JSON，可直接透過 GitHub Raw 或上游 CDN（`api.miuier.com`）讀取：

```bash
# 讀取單一機型完整分支與歷代韌體清單（以 Xiaomi 11T / agate 為例）
curl -fsSL https://raw.githubusercontent.com/abc0922001/miroms/tw_version/api/v3/devices/agate.json

# 讀取最近 7 天全球新增韌體統計（適合製作更新通知機器人）
curl -fsSL https://api.miuier.com/api/v3/stats.json
```

### V3 機型資料結構節錄

台灣版追蹤頁面透過 `tags.branch == "CNTP"` 精準辨識**台灣正式版**，並以 `tags.branch == "GBOO"` 比對**國際正式版**（節錄自 [`api/v3/devices/agate.json`](api/v3/devices/agate.json)）：

```json
{
  "device": "agate",
  "codename": "agate",
  "name": { "zh": "小米 11T", "en": "Xiaomi 11T" },
  "brand": ["Xiaomi"],
  "android": ["14.0", "13.0", "12.0", "11.0"],
  "supports": ["OS1", "V14", "V13", "V12.5", "V12"],
  "branches": [
    {
      "id": "agate_tw_global",
      "name": { "zh": "中国台湾地区正式版", "en": "China Taiwan Stable" },
      "region": "tw",
      "tags": { "branch": "CNTP", "tag": "TWXM", "branchtag": "F", "btag": "F" },
      "roms": [
        {
          "miui": "OS1.0.15.0.UKWTWXM",
          "android": "14.0",
          "release": "2025-09-15",
          "aspatch": "2025-08-01",
          "recovery": "miui_AGATETWGlobal_OS1.0.15.0.UKWTWXM_04ec99268e_14.0.zip",
          "fastboot": "agate_tw_global_images_OS1.0.15.0.UKWTWXM_20250905.0000.00_14.0_tw_1615b6324d.tgz"
        }
      ]
    }
  ]
}
```

### 核心 V3 端點一覽

| 檔案路徑 | 內容說明 |
| --- | --- |
| `api/v3/devices/<codename>.json` | 單一機型完整資料，涵蓋 HyperOS 與 MIUI 全部分支與版本紀錄 |
| `api/v3/logs/<device>/[region/]<version>.json` | 單一韌體版本的多語言更新日誌（含正體中文 `logs_zh_tw`、英文 `logs_en` 等） |
| [`api/v3/stats.json`](api/v3/stats.json) | 最近 7 天全球新增韌體統計與明細清單 |
| [`api/v3/index.json`](api/v3/index.json) | 全庫機型索引，包含品牌、系列、支援系統與各區域／電信商對照 |
| `api/v3/releases/<year>.json` | 依發版日期與年份分片的全球韌體發布紀錄 |
| `api/v3/dev/index.json` | 開發版（週更）期數索引與支援地區清單 |
| `api/v3/tools.json` | 常用刷機工具下載清單與版本資訊 |

> `api/v1/`（MIUI 舊版相容格式）與 `api/v2/`（HyperOS 舊版格式）仍保留供既有客戶端使用。若想深入了解完整的 V1／V2 欄位規格、MySQL 資料表設計或上游匯出管線腳本，請參閱 [简体中文說明（README.md）](README.md) 或 [English Documentation（README_EN.md）](README_EN.md)。

---

## 自動化運作機制與本機建置

本分支透過兩條 GitHub Actions 工作流程維持資料與網頁自動更新：

1. **上游資料同步**（[`.github/workflows/sync.yml`](.github/workflows/sync.yml)）：每 12 小時自動從上游 [`HegeKen/miroms`](https://github.com/HegeKen/miroms) 同步最新韌體 JSON 與機身圖片。
2. **追蹤頁面自動編譯**（[`.github/workflows/update-tw-page.yml`](.github/workflows/update-tw-page.yml)）：每當 `api/v3/devices/`、`images/` 或前端產生器異動時，自動編譯壓縮 Tailwind CSS、執行 [`generate_tw_focus.py`](generate_tw_focus.py) 重新產出 [`tw.html`](tw.html) 並發布至 GitHub Pages。

### 本機重新產生 `tw.html`

若你想在本機自訂版面或測試頁面生成邏輯，只需安裝 Node.js 與 `uv`（Python 腳本僅相依標準函式庫）：

```bash
# 1. 安裝前端樣式編譯依賴（僅 Tailwind CSS CLI）
npm install --ignore-scripts

# 2. 編譯並壓縮樣式表至 assets/css/tw.css
npm run build:css

# 3. 讀取 api/v3/devices/*.json 產出最新 tw.html
uv run generate_tw_focus.py
```

### 關鍵目錄速覽

- [`tw.html`](tw.html)：自動產出的台灣版更新追蹤靜態網頁（請勿手動編輯）。
- [`generate_tw_focus.py`](generate_tw_focus.py)：台灣版追蹤頁面的靜態網站產生器。
- `assets/css/`：Tailwind CSS 原始設定（`input.css`）與編譯後樣式（`tw.css`）。
- `api/v3/`：V3 全量韌體 JSON 與多語言更新日誌資料目錄。
- `images/`：各機型官方機身圖檔。
- `.github/workflows/`：上游同步與頁面自動建置工作流程設定。

---

## 致謝、聲明與授權條款

- 感謝 [`HegeKen/miroms`](https://github.com/HegeKen/miroms) 與 [`hub.miuier.com`](https://hub.miuier.com) 持續維護全球小米韌體資料庫與多語言更新日誌。
- Xiaomi、REDMI、POCO、MIUI、HyperOS（澎湃 OS）等名稱與相關機身圖檔之商標及著作權，均歸小米科技或其關係企業所有；本專案為獨立開源社群工具，與小米官方無隸屬關係。
- 本儲存庫採用 [Apache License 2.0](LICENSE) 授權條款。
