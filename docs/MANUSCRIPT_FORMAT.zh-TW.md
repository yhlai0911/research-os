# 從研究領域選擇論文初稿體例

繁中與英文預設同樣使用黑白學術版面。使用 `--language zh-TW` 取得含 xeCJK 設定的繁中初稿。使用 `--kind plan` 建立計畫書，`--kind paper` 建立論文。請參閱[設定與盲評步驟](EMPIRICAL_REVIEW.zh-TW.md)。

先釐清作品與目的，逐步確認方向和題目。研究內容優先。未指定格式可用通用學術初稿，作者隨時可以提供自己的範本。指定系所、課程或期刊時，核對版本、投稿階段和條文位置。以下皆為自製範例，未獲期刊認證。

|主領域與選項|寫作及排版重點|查核依據|
|---|---|---|
|通用 academic，預設|A4、12 點、1.5 倍行距、2.54 公分邊界、頁碼、摘要、正文及書目。中文須啟用中文字型。|[初稿來源](../skills/primitives/research-writing/assets/academic.tex)|
|金融社科 finance-review|經濟問題、競爭機制、資料時點、估計量與限制。主稿匿名，採範例首頁題名和摘要，第二頁起正文，雙行距。另備作者封面。|[RFS 初投規則](https://sfs.org/guidelines-for-submissions/)及[範例](https://sfs.org/wp-content/uploads/2019/10/manuscriptexample.pdf)|
|金融社科 finance-jf|首頁列作者與機構，接作者揭露頁。12 點，至少 1.5 倍行距，左右 1 英吋、上下 1.5 英吋。結語用非技術語言。|[JF 投稿頁](https://afajof.org/submissions/)及[指南第 1 節](https://afajof.org/wp-content/uploads/JF_Submission_Guidelines.pdf)|
|教育心理 education-apa|專業稿件的短標題、頁碼、作者註、獨立摘要頁。正文重列題名，說明受試者、測量品質、效果與外推界線。|[Purdue OWL 對 APA 7 的整理](https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html)，屬大學二手指南|
|資訊工程 engineering-ieee|採 IEEEtran 期刊雙欄、匿名、摘要與索引詞、數字引文。比較基準、消融實驗、計算條件及失敗案例。|[IEEE T-RL 作者說明](https://www.ieee-ras.org/publications/t-rl/information-for-authors/)|
|人文歷史 history-hj|交代史學爭論、史料形成與相反證詞。匿名、羅馬數字分節、頁底註與含註總字數。|[The Historical Journal 初投稿說明](https://www.cambridge.org/core/journals/historical-journal/information/author-instructions/preparing-your-materials)|

財金範本已做繁中適配。RFS 的每頁上限 28 行及至少 11 點來自投稿指南。Letter 紙張、一英吋邊界和 12 點正文是本專案的起稿選擇。其他三種領域範本以英文示範。研究計畫、學位論文或已接受稿各有自己的規範，不能直接沿用上述設定。跨領域論文由主領域決定版面，支援領域補研究方法與證據要求。

## 建立與編譯

在 repo 根目錄執行。安裝版則將 W 指向該處的 research-writing。正式研究請將 OUT 指向已解析的 papers 下全新版本目錄。程式拒絕覆蓋既有目錄。

```bash
W=skills/primitives/research-writing
OUT=example-paper
uv run --no-project python "$W/scripts/setup_manuscript.py" finance-social-science
uv run --no-project python "$W/scripts/setup_manuscript.py" finance-social-science --profile finance-review --create "$OUT"
sh "$OUT/build.sh"
```

安裝 TeX Live、XeLaTeX、BibTeX、Liberation Serif 及繁中 Noto Serif CJK TC。工程版用 pdfLaTeX 與 IEEEtran，正式寫作時移除示例的手動換欄。教育與歷史須啟用範本內標示的 biblatex 設定並安裝 Biber 和對應樣式。財金用 natbib 與 plainnat 示範作者年份制，標點及書目格式仍須核對目標刊。另見 [RFS 封面來源](../skills/primitives/research-writing/assets/finance-cover.tex)，在獨立目錄編譯，切勿併入匿名稿。

## 驗收與複審

先用未四捨五入的估計重算表格與區間。一般單行 LaTeX 表格可複製[數值核對表](../skills/primitives/research-writing/assets/table-values.json)。逐格填入唯一列首文字 prefix、從 1 起算的欄號 column 和數值位置 item。單一數值或方括號區間下界用 1，上界用 2。value 用字串記錄換算至最終單位的十進位數或精確分數，places 為小數位數，evidence 填獨立核算依據。例子中的 5439/200 保留兩位為 27.20。

```bash
uv run --no-project python "$W/scripts/check_table_values.py" "$OUT/main.tex" cells.json
```

本工具先取絕對值四捨五入，恰好一半向遠離零的方向取，再還原正負號。退出碼 2 表示定位或格式無法處理，3 表示顯示值有差異。只核對指定儲存格，單位、依據、其他進位規則與 PDF 需另查。

填入查證後的內容與書目，移除示例文字。保留初次編譯紀錄，將來源包解至空目錄後另行編譯。下例的 REBUILT 指向該份 PDF。

```bash
uv run --no-project --script "$W/scripts/check_manuscript.py" finance-review "$OUT/main.pdf" --rebuilt "$REBUILT" > layout.json
```

退出碼 2 表示輸入無效，3 表示需檢查發現項目。空白範本會故意提示未填完。0 僅表示這輪抽查未發現異常。抽樣字級、主文基線距離、行數及欄數會受表格、公式和短頁干擾。逐頁閱讀時記錄頁碼、具體判斷、修訂和覆核者。位元組、抽取文字和每英吋 100 像素的頁面影像分別比對。視覺相同時仍可能有檔案差異。

照[驗收清單](../skills/primitives/research-writing/assets/manuscript-review.md)檢查實證解讀與版面。[來源與規格表](../skills/primitives/research-writing/references/manuscripts.json)另列人工核對項目。摘要英文詞數不能用中文字數推算。未確認作者揭露、全文匿名性、文獻定位及最新投稿規範時，保留限制。最後將 PDF 雜湊連同原始碼、回覆與差異檔交給[獨立審查](EVIDENCE_REVIEW.zh-TW.md)。
