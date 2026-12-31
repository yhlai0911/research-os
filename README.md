# Research OS

[五種可選領域寫作包、安裝與來源](docs/starter-writing.md)

**第一次寫期刊論文**　[從空白專案到編輯評讀](skills/primitives/research-assistant/references/lifecycle.md)。AI 先核對相近文章，再依實證疑點回查方法，逐章交由另一位讀者評閱。修稿保留前稿和兩份審查意見。最後另請未參與研究的模擬編輯從頭判讀。評語供作者決策，篇幅與程式檢查都不能保證學術品質。

**Research OS 是給 AI 助理使用的學術研究技能庫。** 研究者可以只帶著一個模糊方向來。AI 負責釐清用途、調查文獻、提出值得研究的問題，陪研究者完成研究計畫或論文。研究者決定方向、授權與定稿。無須自己學指令或選技能。

每個技能說明何時接手、要讀什麼、如何做、交出什麼證據，以及什麼情況該退回重做。領域模組補充學門慣例。程式協助記憶、核對資料和版本。詳見[分級研究、技能觸發與獨立驗收](docs/MISSION.zh-TW.md)。

**第一次寫論文也能從一個方向開始。** [新手逐章協作指南](docs/CHAPTER_WORKFLOW.zh-TW.md)說明如何依用途規劃、補查證據、寫出整章、在中斷後接續，並以台股研究示範一次實際改寫。

[文獻精讀、方法核對與匿名複審](docs/EMPIRICAL_REVIEW.zh-TW.md)說明如何把相反證據寫進正文、核對研究推論、使用中英文黑白學術範本，以及固定題目與資料進行盲評。

**從「我要寫計畫書還是論文」開始。** 研究助理一次釐清一個關鍵決定，方向確定後先查文獻與取材，再由研究者選題。需要本人提供資料或改變研究範圍時，保留進度並等候答覆。參閱[對話示範與兩份評分表](docs/RESEARCH_RUBRICS.zh-TW.md)。目標可調，評語供參考，定稿由研究者決定。

**由研究助理帶路，從沒有題目到成文。** `research-assistant` 已隨 [PR #6](https://github.com/yhlai0911/research-os/pull/6) 合併到 `main`，包含在同一套 **44 個核心 skills** 與安裝流程中。它辨認階段、選擇並交接適用 skill，再讀回產物與下一步；具體研究由接收 skill 實施。新手不必先記技能名稱。先看[研究助理入門](docs/RESEARCH_ASSISTANT.zh-TW.md)。既有安裝需核對來源 commit；合併不會自動更新你電腦上的副本。

**繁體中文** · [English](README.en.md) · [English quickstart](docs/QUICKSTART.en.md) · [繁體中文使用教學](docs/USAGE_GUIDE.zh-TW.md)

[學術論文寫作與排版](docs/MANUSCRIPT_FORMAT.zh-TW.md)收錄財金匿名稿與具名稿、教育心理專業稿、工程雙欄稿及歷史初稿的 LaTeX 範本、依據和逐頁驗收方式。

**既有影片範例：**[Granger 有聲 v4（7:57.93）](https://github.com/yhlai0911/research-os/releases/download/granger-tutorial-voiced-v4/research-os-granger-follow-along-voiced-v4.mp4) · [逐步說明](docs/TUTORIAL_GRANGER.zh-TW.md) · [40 場景與重建來源](jobs/research-os-granger-tutorial/v4/README.md)。這是較早的公開公債資料案例；目前技能與安裝方式以本文件為準，舊片不作為新版研究助理原生啟動證據。銀行碩士教學案例的 ElevenLabs 重配尚在製作，尚無可在此提供的公開新版影片 release 或下載連結（狀態：2026-10-25）。

Research OS 是一套可組合的 Agent Skills，用來把一個主題、方向、方程式、現象、資料、草稿或審查意見，透過自適應對話推進成可反駁、可執行、可審查的研究計畫、企劃案或論文。它不把「寫出很多字」當作完成；它會主動查證文獻與資料、區分研究者決策和可查事實、模擬審查攻擊、修補根因，再把已驗證狀態封裝成單一 Research Brief，最後依目的轉譯成所需成果。

本專案研究了 [Matt Pocock Skills](https://github.com/mattpocock/skills) 的 skill 架構與提示詞設計，但沒有逐句移植。Research OS 採用其主要設計原則：router 與 primitive 分工、leading concept、可檢查的 completion criterion、progressive disclosure、single source of truth、feedback loop；並補上學術研究需要的 claim-evidence ledger、counterfactual、falsification、資料可得性、倫理、重現性與交接 receipt。

**版本與安裝：**本文件說明 v2 六步主線、雙語操作與選用領域擴充。以下指令使用 `main`；安裝後請以 receipt 的 source commit 確認實際版本。既有 v1.1 使用者請先閱讀 [升級指南](docs/MIGRATION-v2.md)。

**44 個核心技能與五個可安裝的領域應用。** 核心負責建案、保存原始需求、調度技能、傳遞證據與獨立審查。財金與社會科學、教育心理、資訊工程、人文歷史提供學門判準，計量經濟可與不同學門一起使用。詳見[應用開發與分享](docs/APPLICATIONS.zh-TW.md)、[學術研究與寫作指南](docs/ACADEMIC_FRAMEWORK.zh-TW.md)及[檢索與獨立審稿實例](docs/EVIDENCE_REVIEW.zh-TW.md)。

**建立自己的領域應用。** 對 AI 說「我想把我的研究方法整理成領域應用」，由 [research-knowledge-creator](skills/primitives/research-knowledge-creator/SKILL.md) 逐次確認適用範圍、反例、可靠來源、驗收與使用權。將方法、報表、文獻與工具放在獨立的版本目錄。通過檢查後可封裝，其他人可解包、試裝與驗證。使用者自行決定是否公開。

例如「台灣指數期貨 ACD 模型」會同時載入財金的衍生品指引和計量經濟的持續期間指引。若只指定模型和期刊，市場、變數和抽樣頻率仍待文獻調查、資料驗證與研究者選擇。

若有自寫講義、文獻、欄位表或審查意見，請 creator 先整理來源與用途，再補問缺口、製作應用包。參閱[核心與應用分工](docs/KNOWLEDGE_DESIGN.zh-TW.md)、[共通規格 v1](docs/APPLICATION_API.zh-TW.md)及[素材到成品的步驟](skills/primitives/research-knowledge-creator/references/studio.md)。

## 語言與說明

- `/research-help` 可用繁體中文或英文描述目前狀態；它推薦一個入口後停止，不會代你執行整條流程。
- 對話與研究成果優先依照你明確指定的語言；未指定時配合你目前使用的語言。可分別要求「用繁體中文討論，論文草稿用英文」。
- skill 名稱、命令、檔案路徑、claim IDs 與機械可讀狀態保持原樣；來源標題與引用不因翻譯而變成已查證證據。
- 詳細慣例見 [語言規範](docs/LANGUAGE.md)。英文讀者可從 [English README](README.en.md) 或 [English quickstart](docs/QUICKSTART.en.md) 開始。

## 主線：六步，打 `/research-` 就照號碼排好

下列以 `/skill-name` 顯示入口；Claude Code 使用這個 slash command，Codex 可用 `$skill-name` 明確指定同一個 skill。名稱與六步順序相同。

```text
一次性
  /research-setup        建立 .research/ 工作區

主線
  /research-1-grill      逼問：把模糊想法問成可研究的問題
  /research-2-brief      鎖定：把討論收斂成一份研究契約
  /research-3-falsify    找碴：先講清楚什麼結果會推翻你
  /research-4-tasks      拆解：切成可獨立驗證的研究任務
  /research-5-run        執行：認領並跑一個任務，留下 receipt
  /research-6-review     審查：用期刊審稿人的角度攻擊自己

隨時
  $research-assistant    辨認階段、選擇與交接 skill、核對產物與下一步
  /research-status       我在第幾步、已經有什麼、還缺什麼

成果
  /to-plan   /to-proposal   /to-paper
```

**每一步有可檢查的門檻。** 直接呼叫主線時，該 skill 完成自己的工作、指出下一步後停止。透過研究助理委託流程時，助理會讀回同一產物、領域判斷與檢查結果，確認前置成立後再交接下一個適用 skill。必要研究選擇、證據或授權仍缺時，停在該門檻並指出補足方式；不是寫出文件就算通過。

`/research-3-falsify` 刻意排在拆任務之前。理由跟 TDD 先寫失敗測試一樣：先講定什麼結果會殺死這個設計，才不會把成本投進一個無法被推翻的主張。事後才調閾值不算數。

**不需要背完全部技能。** 每篇研究只使用適用技能，不強迫跑齊 44 項。 另外 27 個 model-invoked primitives（文獻地圖、gap 稽核、識別設計、資料可行性、引用查核……）由 Agent 依當下瓶頸自動取用，不需要你記、也不需要你叫。

新手只要說「我想寫論文，但完全沒有題目」。助理先弄清楚用途、程度、興趣和限制，再交給各技能查找文獻、檢驗缺口及試取資料。另一位評閱者檢查各方案後，才由你選題或決定重找。`research-1-grill` 接著協助界定問題。重要研究決策由你確認，單純翻譯或潤稿不啟動這套流程。

不想逐步下指令時，可明確呼叫 `/research-auto`，一次交代研究目標與執行範圍：它每次只解決最影響下游的 frontier，並保留你排除過的領域、方法與資料限制。啟動後由它選用適用的研究技能，不必逐一呼叫內部工具。研究助理仍可解釋產物、核對進度與協助續做。其餘入口見下方「其他入口」。

### 誰負責執行，什麼時候能往下做？

第 4 步先指定決策者、執行角色、驗收者與修補負責人，列出每項檢查的門檻。第 5 步一次認領一個工作包，交付後重新核對檔案與判定。只有 `complete` 且 `continue`、證據仍有效時，相依任務才能開始。若全部任務都卡住，助理會指出誰要補哪項證據。第 6 步另行審查研究推論。

參考[分工與驗收實例](docs/WORKPACKAGE_GUIDE.zh-TW.md)，包含單人自檢、多人複核、平行工作與舊回執的處理方式。

## 安裝到 Codex（完整 44 skills）

Research OS 是一套 **44 個 skills 的集合**，不是一個可由 repository 根網址當成單一 skill 安裝的 skill。不要對 `https://github.com/yhlai0911/research-os` 直接使用 Codex 的單一 skill GitHub 安裝器；它需要每個 skill 的內部路徑，也不具備本專案的整批 preflight 與 receipt。這條 Codex 安裝流程不需要 `.claude-plugin/plugin.json`。

### 直接交給 Codex 安裝

把下面整段貼給 Codex：

```text
請從 https://github.com/yhlai0911/research-os 安裝完整 Research OS。
請使用 main 分支，並在安裝後回報實際 source commit。
只安裝到已確認研究專案的 .agents/skills，所有 install/verify 命令
使用同一 --target；未確認位置前不要寫入個人 skills 目錄。
這是 44 個 skills 的集合，不是單一 skill。
請 clone repository，使用 uv 執行：
1. uv sync --locked
2. uv run python scripts/install_skills.py --dry-run
3. dry-run 沒有 conflicts 才執行 uv run python scripts/install_skills.py
4. uv run python scripts/verify_install.py
不要使用單一 skill GitHub 安裝器處理 repository 根網址，
也不要尋找或建立 .claude-plugin/plugin.json。
最後讀回 .research-os-install.json，回報 source commit，
並確認結果為 INSTALL OK: 44 skills。
```

### 在終端機手動安裝

以下未帶 `--target` 的命令會寫入個人預設目錄。若只供一個研究專案使用，先 clone 與 `uv sync --locked`，再對每個 install／verify 命令加上同一個 `--target /absolute/path/to/project/.agents/skills`。建議先用專案範圍；[使用教學](docs/USAGE_GUIDE.zh-TW.md)提供 Bash 與 PowerShell 寫法。

```bash
git clone --branch main https://github.com/yhlai0911/research-os.git
cd research-os
uv sync --locked
uv run python scripts/install_skills.py --dry-run
uv run python scripts/install_skills.py
uv run python scripts/verify_install.py
```

此安裝器省略 `--target` 時使用 `$CODEX_HOME/skills`，未設定則是 `~/.codex/skills`；這是安裝器的既有預設，不是所有新版宿主的通用 discovery 保證。Codex 官方目前說明的專案位置是 `.agents/skills`；個人位置也應依宿主版本選定並明確傳入 target。先查實際清單與來源，不靠複製同名技能猜測修復。[Codex 官方 skills 說明](https://developers.openai.com/codex/build-skills)

安裝器會先完成 44 個目標的全批 preflight；任何同名 skill 內容不同時，整批停止、不覆寫，也不留下半套新安裝。複製模式會將來源 bucket 間的 Markdown 連結轉為扁平安裝的相對路徑，並在暫存的整套技能中逐一讀取共享依賴；symlink 模式保留來源路徑。成功後寫入 `.research-os-install.json`，`verify_install.py` 會核對 catalog、目錄、metadata、hash、receipt，以及每個本地 Markdown 依賴是否存在且可讀。已有舊副本不會自動覆寫，應先保留版本，再在乾淨目錄驗證更新。

`INSTALL OK` 只代表安裝檔案與依賴的靜態驗證通過，不等於宿主選單已列出、技能已載入、主線已執行或研究已完成。仍須在正確的專案範圍核對實際發現及呼叫結果；未列出的原因未經實測不得歸為單一因素。研究助理可以持續引導與協助授權內工作，但推薦主線並不代表主線已跑。新手實操示範的真實證據及畫面語言要求見 [`novice-demonstration.md`](skills/primitives/research-assistant/references/novice-demonstration.md)。

第一次使用可接著閱讀 [`docs/USAGE_GUIDE.zh-TW.md`](docs/USAGE_GUIDE.zh-TW.md)。常用提示詞可直接複製自 [`docs/PROMPT_COOKBOOK.zh-TW.md`](docs/PROMPT_COOKBOOK.zh-TW.md)，遇到卡關則查閱 [`docs/TROUBLESHOOTING.zh-TW.md`](docs/TROUBLESHOOTING.zh-TW.md)。

## 真實閱讀頁與學術交付

助理可交給 `render-research-deliverable`，將實際表格與段落產生為自包含 HTML：依真實輸入提供排序、篩選、同步圖表、高亮及前後修訂對照。回覆是「簡短說明 → 真實產物標題與可開啟連結 → 下一步」；先產檔與驗證目標，缺檔或交付不可用就明說。本機路徑／localhost 不冒充跨裝置網址，沒有兩版文字也不造對照。

`research-writing` 與 `to-paper` 要求專業學術散文、完整論證鏈、已核實文獻與符合指定格式的書目。引用優先依使用者、學校和期刊規定，再參考領域慣例，通用預設為 APA。使用方程式時要編號並定義符號及單位。正文使用學科語言；程式、技能和操作資訊另放技術附錄，AI 協助按適用規範揭露。中文採清楚精確與術語一致的原則，不宣稱中文正式符合英文 ASD-STE100，也不靠固定篇數或字數湊完整度。

正式論文交付含可編輯 `.tex`／`.bib`、必要圖表、**同版來源真正 LaTeX 編譯的 PDF**、編譯與引用檢查、首次全頁視覺 QA 及重現來源包。HTML 或 Word 轉 PDF 不能取代 LaTeX。Git、uv 與 agent 宿主用於安裝；瀏覽器、統計套件、LaTeX 引擎、Biber 與中文字型則按實際任務提供，安裝 skills 不會一併供應或授權它們。詳見[閱讀頁、論文與工具需求](docs/DELIVERABLES.zh-TW.md)。

## 安裝到 Claude Code（完整 44 skills）

Claude Code 官方支援個人 `~/.claude/skills/` 與專案 `.claude/skills/`。Research OS 會在安裝時從同一份 catalog 生成 Claude Code invocation adapter：17 個 user-only skills（16 個 orchestrators 加 1 個 meta skill）加上 `disable-model-invocation: true`，27 個 model-only skills 加上 `user-invocable: false`；repository 內的 canonical `SKILL.md` 不會被改寫。這是純 skills 安裝，不需要 plugin manifest。[Claude Code 官方 skills 文件](https://code.claude.com/docs/en/skills#where-skills-live)

### 直接交給 Claude Code 安裝

把下面整段貼給 Claude Code：

```text
請從 https://github.com/yhlai0911/research-os 安裝完整 Research OS。
請使用 main 分支，並在安裝後回報實際 source commit。
這是 44 個 skills 的集合，不是單一 skill。
請 clone repository，使用 uv 執行：
1. uv sync --locked
2. uv run python scripts/install_skills.py --harness claude-code --dry-run
3. dry-run 沒有 conflicts 才執行
   uv run python scripts/install_skills.py --harness claude-code
4. uv run python scripts/verify_install.py --harness claude-code
最後讀回 ~/.claude/skills/.research-os-install.json，
回報 source commit，並確認結果為 INSTALL OK: 44 skills。
```

### 在終端機安裝為個人 skills

```bash
git clone --branch main https://github.com/yhlai0911/research-os.git
cd research-os
uv sync --locked
uv run python scripts/install_skills.py --harness claude-code --dry-run
uv run python scripts/install_skills.py --harness claude-code
uv run python scripts/verify_install.py --harness claude-code
```

### 安裝到單一專案

在 Research OS repository 根目錄執行，並把目標 project 換成明確路徑：

```bash
uv run python scripts/install_skills.py \
  --harness claude-code \
  --target /absolute/path/to/project/.claude/skills \
  --dry-run
uv run python scripts/install_skills.py \
  --harness claude-code \
  --target /absolute/path/to/project/.claude/skills
uv run python scripts/verify_install.py \
  --harness claude-code \
  --target /absolute/path/to/project/.claude/skills
```

如果 `~/.claude/skills/` 或專案 `.claude/skills/` 在 Claude Code session 啟動時已存在，新增 skills 可被即時偵測；若頂層 skills 目錄是安裝時才建立，請重啟 Claude Code。可用 `/skills` 檢查清單；輸入 `/research-` 應看到主線六步依號碼排列。[Claude Code 官方 live change detection](https://code.claude.com/docs/en/skills#live-change-detection)

Claude Code 官方安裝規格、standalone skills 與 Marketplace plugin 的差異，整理於 [`docs/research/claude-code-skills-installation.md`](docs/research/claude-code-skills-installation.md)。

### 選用金融與社會科學 profile

先完成並驗證上述 44 個核心 skills，再視研究需求另外安裝：

```bash
uv run python scripts/install_skills.py --profile finance-social-science --dry-run
uv run python scripts/install_skills.py --profile finance-social-science
uv run python scripts/verify_install.py --profile finance-social-science
```

使用 Claude Code 時，三個指令都加上 `--harness claude-code`。核心使用自訂 `--target` 時應用也要指定同一目錄。計量經濟請再以 `--profile econometrics` 執行三步。完整委託會依題意自動綁定相關的已驗證應用，缺件時先回報。單獨呼叫領域稽核仍由使用者決定。

### 維護者驗證 repository

```bash
uv sync --locked --all-groups
uv run python scripts/sync_catalog.py --check
uv run python scripts/validate_repository.py
uv run pytest
```

最簡單的使用方式，從主線第一步開始：

```text
/research-setup

（建立 .research/ 之後）

/research-1-grill

我想研究「生成式 AI 是否改善大學生的財務素養」，
最後要形成一份可以交給校內審查的研究計畫。
目前只有題目，沒有文獻、資料或方法。
```

它會一次問一個決策，收斂後告訴你下一步是 `/research-2-brief`。隨時可以用 `/research-status` 查看自己在第幾步。

不想逐步走的話，改用自動駕駛：

```text
/research-auto

（同樣的題目描述）
```

從 v1.1 升級請先讀 [`docs/MIGRATION-v2.md`](docs/MIGRATION-v2.md)：12 個 orchestrators 改名、`to-proposal` 保留，另新增三個入口；已改名的舊目錄需要先備份並手動處理。

端到端主流程也會在明確授權的專案範圍內自動建立這份 additive contract。`.research/` 包含研究脈絡、決策紀錄、claim ledger、研究 brief、研究計畫、workpackage、review、pilot、proposal、paper 與 handoff 的 canonical paths。

### 其他入口

主線之外的入口，都是為了特定情境而存在：

| 你的狀態 | 入口 | 會得到什麼 |
|---|---|---|
| 不想自己逐步走 | `/research-auto` | 自動駕駛：查證與追問後形成 Research Brief 及指定成果 |
| 想先判斷題目值不值得做 | `/research-triage` | `kill / repair / pilot / advance` 判決 |
| 題目大到一個 session 裝不下 | `/research-map` | 跨 session 的決策地圖，逐步散霧 |
| 要換 session 或交給別人接手 | `/research-save` | 可驗證的交接文件，不用倒轉錄檔 |
| 不知道該用哪個 | `/research-help` | 診斷現況、推薦一個入口，然後停下 |

<details>
<summary>27 個 model-invoked primitives（你不需要記，Agent 會自己取用）</summary>

開發領域應用可使用 `research-knowledge-creator`。

文獻與定位：`literature-landscape`、`gap-audit`、`evidence-research`、`contribution-design`、`journal-fit`

理論與測量：`theory-builder`、`construct-design`、`equation-builder`、`research-domain-modeling`

設計與執行：`identification-design`、`methodology-designer`、`data-feasibility`、`design-research-three-ways`、`falsification-first`、`pilot-study`

品質與收尾：`research-review`、`research-diagnosis`、`citation-audit`、`research-writing`、`ethics-reproducibility`

系統層：`research-assistant`、`research-workspace-contract`、`artifact-reconciliation`、`research-grilling`、`synthesize-research-brief`、`render-research-deliverable`

完整說明見 [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)。

</details>

完整的「金融衝擊 Wave–Diffusion」案例導覽見 [`examples/financial-wave-diffusion/WALKTHROUGH.zh-TW.md`](examples/financial-wave-diffusion/WALKTHROUGH.zh-TW.md)。

### 影片教學

建議先看[完整有聲 v4](docs/TUTORIAL_GRANGER.zh-TW.md)：40 場景、7 分 57.93 秒，示範從 GitHub 安裝到實際研究初稿。影片與下載校驗碼放在 [GitHub Release](https://github.com/yhlai0911/research-os/releases/tag/granger-tutorial-voiced-v4)，重建來源保存在本 repo，無須重新付費配音。

原有 4 分 01 秒的繁體中文 HyperFrames 教學仍保留，適合先看六步主線概要：

- [觀看 MP4](jobs/research-os-tutorial/output/research-os-tutorial-zh-TW.mp4)
- [分鏡與重製說明](jobs/research-os-tutorial/README.md)
- [視覺 contact sheet](jobs/research-os-tutorial/snapshots/contact-sheet.jpg)

## Skill 組成

- user-invoked orchestrators：直接呼叫需明確啟動；也可承接研究助理在有效研究委託內的交接，由接收 skill 負責實施與門檻。
- model-invoked primitives：Agent 可依任務自動取用的研究紀律。
- meta skill：維護 Research OS 本身的 skill engineering 規格。

v2.0 共 44 個 catalogued skills：16 個 orchestrators、27 個 primitives、1 個 meta skill。

完整清單由 [`skills/catalog.yaml`](skills/catalog.yaml) 單點管理，並自動生成 [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)。架構、invocation 與品質標準見 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) 與 [`docs/QUALITY_GATES.md`](docs/QUALITY_GATES.md)。

41 個 upstream skills 的逐檔 prompt 稽核、移植矩陣與修補紀錄見 [`docs/MATT_SKILLS_ANALYSIS.md`](docs/MATT_SKILLS_ANALYSIS.md)、[`docs/MATT_PORT_MAP.yaml`](docs/MATT_PORT_MAP.yaml) 與 [`docs/PORT_REMEDIATION.md`](docs/PORT_REMEDIATION.md)；forward-evaluation 情境與評估材料收在 [`tests/forward-evals/`](tests/forward-evals/)。這些材料的存在，以及 catalog／安裝／單元測試通過，都不能單獨證明 fresh-agent 行為測試已執行或研究品質已改善。雙語支援與 profile 的實際行為效果需另以已記錄的評估結果判斷。

本版以 catalog 作為跨 harness source of truth：Codex 的 `agents/openai.yaml` 由 catalog 生成並機械驗證；Claude Code 則在安裝時生成對應的 `disable-model-invocation`／`user-invocable` frontmatter 並做 readback。其他 Agent harness 在沒有 generated adapter 與驗證前，不宣稱具備相同的 invocation enforcement。

從乾淨且已提交的來源建立 deterministic release：

```bash
uv run python scripts/package_release.py
```

ZIP 內含逐檔 `MANIFEST.sha256`；外部另產生 archive checksum 與指向來源 commit 的 release receipt。

## 設計邊界

- 研究者保留價值判斷與不可逆決策；Agent 自行查找可驗證事實。
- 每輪只問一個真正依賴前一答案的人類決策，並提供建議與代價；可查事實不丟回給使用者。
- 未直接查證的外部主張維持 `unverified`、`contested` 或 `blocked`。
- 找不到文獻只代表目前搜尋邊界內未找到，不等於證明「首次」或「沒人做過」。
- 公開投稿、寄信、建 issue、推送、付費資料或其他外部寫入，不會因研究流程自動獲得授權。
- 論文與 proposal 只能從已有 provenance 的研究 artifacts 草擬；缺證據不以流暢 prose 補齊。

## English documentation

Read the [English README](README.en.md) for the full overview and the [English quickstart](docs/QUICKSTART.en.md) for installation, a first run, migration guidance, and permission boundaries.

## License and attribution

Research OS is released under the MIT License. Its design was informed by Matt Pocock’s MIT-licensed skills repository at a pinned source commit; see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`docs/MATT_SKILLS_ANALYSIS.md`](docs/MATT_SKILLS_ANALYSIS.md).

Version history is in [`CHANGELOG.md`](CHANGELOG.md).
