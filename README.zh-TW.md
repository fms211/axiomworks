![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks 協助你在 Codex 中比對原始碼、硬體規格與教學目標，寫出讀者能跟著操作、審查者能逐項查證的文件。適用於軟硬體開發、機器人教學、API 與 SDK。

目前的開發版可直接從本機 `axiomworks` 原始碼目錄執行。離線範例只需 Python 3.11+ 與標準函式庫，無須帳號或憑證。

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## 在專案中試用

請在儲存庫根目錄依序執行下列指令。範例採用虛構的感測器 SDK。

```sh
python tools/aw.py doctor
python tools/aw.py plan "核對 SDK 快速入門中第一次讀取資料的步驟" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` 會檢查執行環境。`plan` 會在本機產生單一章節的工作計畫。將計畫與資料交給 Codex 即可展開工作。執行 `demo` 後開啟 `output/demo/review.html` 檢視審查頁面，再用 `verify` 檢查儲存庫。

`demo` 固定讀取 [Kestrel 審查範例](examples/review.json)。選取一個問題並加上批註，按下「導出決策」即可將決策匯出為 JSON 檔。

![離線審閱中心 · 簡體中文介面](assets/review.png)

**本機範例** · [頻率實驗](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [雙語元件範例](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [維護指南](CONTRIBUTING.md)

## 選擇工作情境

| 情境 | 可在 Codex 新工作中使用的指令 |
| --- | --- |
| **S1** 從頭建立 | `$axiomworks 根據模擬感測器的規格設計一堂實驗課，列出預期讀值，並安排一個連線失敗的練習。` |
| **S2** 擴充產品系列 | `$axiomworks 比對兩版教學板的資料，整合共用步驟，另外說明 B 版所需的轉接器。` |
| **S3** 改善既有內容 | `$axiomworks 對照 SDK 原始碼檢查快速入門，只修改首次讀取資料的小節，逐項列出修正依據。` |

只想核對 SDK 範例時，可直接使用 `$sdk-documentation-expert 請依指定版本的原始碼檢查範例的匯入路徑及回傳型別，列出待實測的步驟。`

| 選項 | 可用設定 |
| --- | --- |
| 協作 | **I** 共同撰寫 · **II** 分階段確認 · **III** 在約定範圍內自主完成 |
| 研究 | **A** 視需要查證 · **B** 選取代表性資料 · **C** 深入研究 |
| 技術依據 | **T1** 文件 · **T2** 原始碼 · **T3** 交付成果與經授權的驗證 |
| 寫作 | **W1** 排版 · **W2** 潤飾 · **W3** 補充細節 · **W4** 重整架構 · **W5** 重新研發 |
| 視覺 | **V1** 標註 · **V2** 工程圖 · **V3** 動畫 · **V4** 互動 · **V5** 模擬 |

## 團隊如何分工

主技能 `$axiomworks`（CORE）依工作需要選用六組共 18 個子技能。16 個職務包含統籌者 A00 及 A01-A15 專家。A14 從目標讀者的角度試讀，A15 負責終審。能同時執行的角色數量取決於主機環境。

| 組別 | 常見成果 |
| --- | --- |
| A · 研究 | 標明版本、結論及出處的資料清單 |
| B · 工程 | 核對過的函式簽章、介面及硬體限制 |
| C · 寫作與教學 | 操作步驟、練習及預期結果 |
| D · 圖解與前端 | 標註圖或互動式說明頁 |
| E · 品質 | 讀者試操作紀錄及待複測問題 |
| F · 知識、交付與報告 | 定稿、變更摘要及知識庫紀錄 |

## 在 Codex 中安裝

### 在沙盒中演練

先檢視計畫列出的路徑，再安裝到獨立目錄並確認狀態。

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

完整安裝獨立技能與角色後，狀態應包含以下兩行，兩組的衝突數皆為零。

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

下列操作可分別演練。還原時需要先前的安裝版本。版本和內容相同時，重複執行 `upgrade` 不會建立新的還原點。

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### 個人安裝

省略 `--home` 會使用目前使用者的家目錄。預設將 19 個技能安裝到 `~/.agents/skills/`，15 個專家角色則放在 `~/.codex/agents/`。先檢視計畫，再執行安裝。

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### 使用本機外掛程式

技能可選擇獨立安裝或透過外掛程式安裝，擇一即可。使用支援外掛程式的 Codex CLI 註冊[本機目錄](.agents/plugins/marketplace.json)，安裝外掛程式後再單獨安裝角色。

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

獨立安裝使用 `$axiomworks` 或 `$sdk-documentation-expert`。使用外掛程式時，可在選擇器中尋找 **AxiomWorks**，也可直接輸入 `$axiomworks:axiomworks` 或 `$axiomworks:sdk-documentation-expert`。

## 第一次使用

在 Codex 中開啟新工作，說明輸入路徑、產品版本、目標讀者、允許修改的範圍及驗收條件。以下以獨立技能為例。

> $axiomworks 請依 examples/mica/request.md 比對兩個版本，解釋首次讀值相差十倍的原因，並提供一條驗證修正結果的指令。

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## 驗收與存入知識庫

1. 請 A14 從初始環境依文件操作，逐項記下環境、預期結果、實際結果及佐證資料。
2. 請 A15 複核版本衝突與待解決問題。修訂後重新執行受影響的範例與 `python tools/aw.py verify`。離線演練採用範例資料，實機測試另行記錄。
3. 將定稿、資料來源、驗證紀錄及版本一併歸檔。可選用思源筆記（SiYuan），由指定人員開啟實際讀寫，確認目的地及權限，寫入後讀回核對。寫入與發布均須取得授權。

## 更新、還原與解除安裝

操作前先查詢 `status`。要更新，請進入目標版本的原始碼目錄，檢視 `plan` 後執行 `upgrade`。還原舊版使用 `rollback`，解除安裝使用 `uninstall`。每次只執行所需的指令。

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

每次變更後請再檢查 `status`，然後開啟新的 Codex 工作。更新外掛程式時，在 Codex 重新整理本機來源後再安裝，移除請用 `codex plugin remove axiomworks@axiomworks-local`。維護單獨安裝的角色時請加上 `--only agents`。
