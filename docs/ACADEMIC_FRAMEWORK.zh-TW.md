# 從發想到成文，如何裝配領域模組

研究者可以從模糊的觀察、既有資料、題目或半篇草稿開始。助理接續已有的工作，查出目前最需要補的證據。核心技能負責通用研究流程與交接。內建目錄提供四個領域應用與一個跨領域的方法應用，也能[自行開發、交換及安裝社群應用](APPLICATIONS.zh-TW.md)。

新版研究流程會比對研究方向、模型名及投稿目標。以「台灣 conditional ACD 模型實證研究」及《期貨與選擇權學刊》為例，投稿目標觸發財金領域及衍生品驗收，模型名另觸發計量方法及持續期間驗收。只寫 ACD 會觸發計量方法，不會自行指定臺指期、事件類別或樣本。兩者的文獻來源、慣例、檢查與複核條件隨階段交接。必要應用缺席時，先處理缺件，再做專業判斷。

## 先看一個例子

假設想研究「學生怎麼理解學習預警系統」。先依要回答的問題選主領域。同一套系統可以形成不同研究。

| 研究決定 | 教育心理主導，採訪談 | 資訊工程主導，採預測評測 |
|---|---|---|
| 立題 | 學生如何解讀預警訊息，哪些線索影響理解？ | 預警模型能否在未見過的學期穩定預測？ |
| 搜尋方向 | 風險溝通、學生觀點、學習分析、訪談研究 | 時間切分、資料洩漏、機率校準、跨期效能 |
| 需要的材料 | 實際訊息版本、使用場景、同意程序與去識別訪談 | 標籤定義、當時可用欄位、切分紀錄、基準模型與執行紀錄 |
| 研究與驗收 | 從逐字稿追溯主題，保留反例，檢查研究者詮釋 | 先切分再訓練，核對基準比較、校準及失敗案例 |
| 寫作 | 以情境、引文、詮釋和相反經驗組織發現 | 以任務、評測設計、表格、誤差和適用限制組織結果 |

如果主問題是學生如何理解預警，工程模組可以協助釐清模型預測的事件、時間窗和畫面文字。缺少模型測試資料時，不宣稱預測準確。只有舊簡介時，可提議使用清楚標示的模擬情境，並先確認研究者是否接受縮小推論範圍。

## 選模組和主題

| 應用 ID | 主題選項 | 常見材料或檢查 |
|---|---|---|
| `finance-social-science` | `event` 事件研究、`panel` 追蹤資料、`interview` 訪談、`time-series` 時間序列、`asset-pricing` 資產定價、`investor-behavior` 投資人行為 | 資訊時點、存活偏誤、投組成本、抽樣變動與競爭解釋 |
| `education-psychology` | `intervention` 教學介入、`psychometrics` 量表驗證、`interview` 訪談 | 參與者保護、工具效度、情境與不同經驗 |
| `computing-engineering` | `prediction` 預測、`systems` 系統效能、`prototype` 原型 | 資料切分、負載與基準、量測誤差 |
| `humanities-history` | `archive` 檔案、`close-reading` 細讀、`historiography` 史學史 | 全宗與版本、語境、異文、反向解讀 |
| `econometrics` | `duration` 持續期間、`identification` 識別、`time-series` 時間序列、`statistics` 一般統計 | 變數與模型定義、估計假設、診斷、推論界限與獨立重算 |

主題可省略。每個領域一次可指定一種主題。題目超出現有選項時，保留領域通則，再根據研究對象、可用材料和同類論文調整。不要為了套範本擅改研究問題。

## 第一次裝入專案

在這份原始碼的根目錄執行。以下 Bash 範例使用乾淨的專案目錄。把 `PROJECT` 改為實際研究專案的絕對路徑。既有安裝若版本不同，先保留舊版並在新目錄驗證。程式遇到同名衝突會停止。

```bash
set -e
PROJECT="/absolute/path/to/your-project"
TARGET="$PROJECT/.agents/skills"
uv sync --locked
for FIELD in core education-psychology computing-engineering
do
  uv run python scripts/install_skills.py --profile "$FIELD" --target "$TARGET" --dry-run
  uv run python scripts/install_skills.py --profile "$FIELD" --target "$TARGET"
  uv run python scripts/verify_install.py --profile "$FIELD" --target "$TARGET"
done
```

先裝核心，再按需加裝。已驗證同版核心時可省略迴圈中的 `core`。Claude Code 使用 `.claude/skills`，三個 install 和 verify 指令都加上 `--harness claude-code`。各模組有自己的安裝紀錄。若使用來源 ZIP，解壓後沒有 Git 歷史，安裝紀錄可能無法提供來源 commit，請保留下載時的版本資訊。

## 日常使用

第一次可以直接用下面這段話設定研究專案。

> 本專案以教育心理的訪談研究為主，資訊工程的預測評測為輔。請將這個選擇記在專案裡，後續發想、查文獻、找資料、設計、寫作和驗收都沿用。現在只有模型簡介，尚未訪談。先幫我比較可行題目，指出各自缺哪些材料。

在已授權的研究專案中，助理先讀取 `.research/config.yaml` 指向的 context，在 `## Mission` 下保留一行。還沒有工作區時先執行 `research-setup`。不用在每個技能內重複設定。

```text
- Research modules: education-psychology:interview computing-engineering:prediction
```

第一個領域主導提問、篇章、敘述方式與引用建議。其他領域及方法應用補入相關方法、文獻與證據要求。多個領域同時命中時，先確認主次。單次借用模組可說「只針對這次方法審查使用，不修改專案設定」。`none` 可取消專案偏好，若原始需求已命中必要應用，新研究流程會停止並列出衝突。

領域慣例是可調整的起點。先核對使用者要求、學校格式、期刊規定和同類研究。若學校指定數字引用，就不能因教育心理常用 APA 而改用作者年份制。未查到明文規定時，標明哪些是暫定做法。

## 實際研究與寫作如何交接

| 研究工作 | 主要承接者 | 可驗收的成果 |
|---|---|---|
| 發想 | `research-1-grill` | 原始困惑、受眾、限制與可比較的研究方向 |
| 文獻搜尋 | `literature-landscape`、`gap-audit` | 真正執行過的檢索式、版本去重、選取理由、原文位置、爭點與搜尋限制 |
| 資料搜尋與建立 | `data-feasibility`、`pilot-study`、授權工作包 | 權限、抽樣或選材、實際檢視的樣本、轉換過程與可用範圍 |
| 立題 | 研究者和 `research-1-grill` | 研究問題、暫定題目、貢獻及可行性證據。題目仍可修正 |
| 方法與停止規則 | `research-2-brief`、`research-3-falsify` | 每個問題對應材料、推論方法、替代解釋與改判條件 |
| 實作與分析 | `research-4-tasks`、`research-5-run` | 分工、相依關係、可追溯結果、失敗紀錄與複驗 |
| 寫作 | `research-writing` 和目的對應入口 | 每章的論點、證據、引用位置、推論界線及負責人 |
| 審閱與修補 | `citation-audit`、`research-6-review` | 原文能否支持主張、尚未解決的問題、修補負責人與複查結果 |

文獻和資料會反過來修正題目。已有資料先讀原檔與字典，已有草稿先核對需要修改的部分。當材料不足，只讓受影響的論點暫停。另見[工作包分工與驗收](WORKPACKAGE_GUIDE.zh-TW.md)。

### 五種資料來源處理方式

- `search` 查提供者、資料庫、原始檔案或研究附件，核對權利和能取得的樣本。
- `provided` 唯讀檢視已取得的資料、訪談或文本，留存來源、版本與限制。
- `build` 規劃新蒐集、抽取、清理、編碼或合併。先做必要的倫理、權限與小規模檢查，實作要有授權工作包。
- `synthesis` 把研究文獻或史料當研究材料，記錄納排、版本、偏差和證據整合。
- `theory` 追查前提、推導、反例及適用界線，不強制建立實證資料表。

### 寫到哪裡才算完成

| 成果 | 入口 | 寫作和驗收 |
|---|---|---|
| 學術研究計畫書 | `to-plan` | 前言、文獻與問題、理論或概念、擬用材料與方法、倫理、時程、風險及預期產出 |
| 補助或專案申請書 | `to-proposal` | 對照徵件或決策要求，補齊能力、資源、工作項目、經費依據、里程碑與評估 |
| 論文藍圖 | `to-paper` 且結果未齊 | 可以先寫有證據的章節，預定圖表與待驗證內容明確標示 |
| 論文或學位論文 | `to-paper` 且結果齊備 | 前言、文獻回顧、方法、發現、討論、結論、摘要與參考資料彼此一致。發現能回到數據、訪談、文本或推導。正式交付另依[既有交付要求](DELIVERABLES.zh-TW.md) |

## 資料夾與擴充方式

| 位置 | 用途 |
|---|---|
| [共通流程](../skills/primitives/research-workspace-contract/references/study-workflow.md) | 入口、分工、領域選擇、研究與寫作交接 |
| [共通規格](../skills/primitives/research-workspace-contract/references/study-framework.json) | 八種研究工作、五種證據路徑與四種產出 |
| [組合程式](../skills/primitives/research-workspace-contract/scripts/compose_study.py) | 唯讀組合專案選擇與領域慣例，輸出可檢查的工作指引 |
| [證據工作表](../skills/primitives/research-workspace-contract/assets/evidence-worksheet.md)與[章節交接表](../skills/primitives/research-workspace-contract/assets/section-worksheet.md) | 可複製的共用範本 |
| [領域入口範例](../profiles/humanities-history/skills/orchestrators/research-humanities-history/SKILL.md) | 適用情境、排除條件、流程、驗收與停止條件 |
| [領域慣例範例](../profiles/humanities-history/skills/orchestrators/research-humanities-history/references/discipline.json) | 提問、檢索詞、方法、寫作習慣、章節、引用及逐階段的失敗條件 |
| [領域素材範例](../profiles/humanities-history/skills/orchestrators/research-humanities-history/assets/evidence-record.md) | 領域專用證據表和示範案例 |

開發者可先從原始碼預覽，不會改動任何專案。

```bash
uv run --no-project python skills/primitives/research-workspace-contract/scripts/compose_study.py \
  --module education-psychology:interview --module computing-engineering:prediction \
  --destination plan --data provided --data build --stage literature --stage writing
```

調整現有領域的主題，在該模組的 `references/discipline.json` 新增 `tracks` 項目並提供 `question`、`terms`、`method`、`writing`、`countercheck`、`return_if`。專項的觸發詞、證據要求及複核方式在 `assets/professional-checks.json` 維護。請區分手動預覽與正式驗收，組合程式本身只顯示工作指引。

需要新增領域或跨領域方法時，請 `research-knowledge-creator` 訪談專家，再依[應用開發及交換指南](APPLICATIONS.zh-TW.md)建立獨立套件。社群作者與使用者都無須修改核心程式或內建名單。
