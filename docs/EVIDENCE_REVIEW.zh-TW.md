# 從文獻查找、工作包驗收到獨立審稿

以「股市波動和投資人的恐慌有關嗎」為例。先選問題與資料，再確認要檢驗情緒、信念或行為。領域模組提供選項，實際能用何種說法仍取決於資料。以下從 repo 根目錄使用，變數指向本機檔案。若使用安裝版，直接用各技能的同名目錄。

## 先看領域與可查證的問題

```bash
S=skills/primitives
C="$S/research-workspace-contract/scripts"
uv run --no-project python "$C/compose_study.py" --module finance-social-science:investor-behavior --destination paper --data search
```

投資人行為要先核對問卷門檻和母體。時間序列可選 `time-series`，檢查資訊時點、缺月與預測樣本。資產定價可選 `asset-pricing`，檢查組合形成時點、下市及成本。跨方法時指定一個主分支，將其他方法適用的檢查寫入同一設計。

## 哪些搜尋需要繼續

複製 [搜尋紀錄範本](../skills/primitives/literature-landscape/assets/search-passes.json)，置於解析後的文獻地圖旁。將同作異版合併，列出最近似文獻。每次記錄檢索式、日期、來源、篩選數及可回查位置。對各篇分別追參考文獻與引用者，另以改寫的詞組搜尋。新結果若只增加同類樣本，寫入篩選表。新增機制、方法或爭點才列入 new，並重跑可能受影響的搜尋，整輪無實質新增才考慮停搜。

```bash
uv run --no-project python "$S/literature-landscape/scripts/check_coverage.py" "$LEDGER"
```

退出碼 3 表示仍有查找工作。查詢被拒絕應保存原因，不能當成零筆結果。退出碼 0 僅表示指定種子與查詢的紀錄達到停搜條件。仍須核對全文、反例及未涵蓋的資料庫，不據此主張首創。

將其他資料庫的取用限制另記在 access_limits，逐筆填 source、query、locator、reason、impact。即使已完成界定範圍內的搜尋，coverage 仍可顯示 restricted。必要檢索尚未完成時，不能靠這份清單取代。

## 能交付的研究與能採信的主張

工作包核准前，逐行列出假說及判準。例如下列工作必須如實報告兩項檢驗。

```text
- Hypothesis: H1 | report
- Hypothesis: H2 | report
```

在執行回執填入實際結果，以下數字僅供示範。

```json
{"hypotheses":[
  {"id":"H1","outcome":"supported","evidence":"表二，區間 [1,3]","interpretation":"樣本內條件關聯為正"},
  {"id":"H2","outcome":"inconclusive","evidence":"表三，區間 [-2,4]","interpretation":"撤回穩定方向的主張"}
]}
```

程序檢查確認反證是否確實執行且如實揭露。若核准時設定 `require-support`，未支持便不可繼續。真正的失敗檢查仍須記為 fail。先按[工作包指南](WORKPACKAGE_GUIDE.zh-TW.md)完成認領、封存和驗證，再依下游用途複驗。

```bash
uv run --no-project python "$C/atomic_claim.py" verify --state-root "$WORKPACKAGES" --claim-id "$ATTEMPT" --source "$PACKAGE" --expected-sha256 "$HASH" --requires-support H2
```

例中的描述性報告可以完成。若下一步以 H2 為前提，上述命令回傳 3。舊回執保留原本的驗證行為，未記載的假說不能當作已支持。程式只核對紀錄和檔案，無法判斷研究者有沒有錯讀數字。

## 獨立審稿與修訂

作者交付初稿與證據。由另一位審稿者獨立判讀，依[審查範本](../skills/primitives/research-review/assets/independent-review.json)填寫紀錄。單一審稿者可涵蓋六軸，分工時每個面向只分配一次。第一輪將 target_sha256 指向稿件主檔、packet_sha256 留為 null，審查時另核對 PDF 與輸入清單。修訂後作者寫回覆，原審查紀錄保持不變，複審者逐項檢查同一份差異檔及修訂內容。

```bash
R="$S/research-review/scripts/check_review.py"
uv run --no-project python "$R" --author author-a --target v1/main.tex --pdf v1/main.pdf review.json
uv run --no-project python "$C/build_comparison_packet.py" --base v1/main.tex --target v2/main.tex --include rows.tex --include refs.bib --output delta.json
sha256sum v2/main.tex delta.json
uv run --no-project python "$R" --author author-a --target v2/main.tex --packet delta.json --pdf v2/main.pdf --base v1/main.tex --previous review.json --response response.md recheck.json
```

複審記錄應填寫新稿及差異檔兩個雜湊。審查工具拒收作者自審、目標不符和過期的比較檔。退出碼 3 表示尚有意見或缺軸，2 表示輸入不合規。工具不驗證真人身分。無法安排獨立審稿時標示為自審。

差異工具辨識一般 LaTeX 章節、表格、展示公式、引用命令及明列的附檔。遇到自訂巨集、行內公式、圖檔、跨檔章節和未指定的輸入，請另檢視原始碼及編譯頁面。差異檔不代表學術判決。

兩輪均填 pdf_sha256，複審另填 response_sha256 和 resolved 陣列。每項結案需列原 id、修訂位置 locator 及重驗證據 evidence。多人初審時重複指定 --previous。若仍有舊意見未處置，不能只憑新版六軸全部通過結案。舊式呼叫保留相容性，結果 closure_checked 為 false 時未執行逐項核對。版面與原始碼重建請依[論文初稿體例](MANUSCRIPT_FORMAT.zh-TW.md)另行檢查。
