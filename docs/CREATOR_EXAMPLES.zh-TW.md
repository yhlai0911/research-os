# 由範例論文建立可重用能力

## 不必記名稱，也不用開 GitHub 帳號

對助理說「這幾篇也加進去，教下次的我判斷模型能不能用」。首次選擇私人資料庫的位置，跨專案時指定同一個資料庫。不同作者預設分開，只有共同工作區才共享草稿。已有檔案會標示重複，主題不明時助理列出用途，讓你選擇或另建。沒有自動跨帳號同步。

收件人可以說「幫我檢查這個包適不適合，確認後裝在這個專案」。先閱讀卡片，另向可信來源核對作者、版本與檔案指紋。檔案相同不代表內容可信。助理在空白目錄測試並報告衝突，保留舊專案。維護者才需要處理原始碼審查。

## 維護者可重播的流程

1. 在原始碼目錄以 `uv run python skills/primitives/research-knowledge-creator/scripts/route_examples.py ROOT PAPER ...` 逐篇試配。只用開頭文字提出候選，不依最近一次對話寫入。遇到同作品不同版本、不同學派或不同用途要回讀再決定。
2. 在 Creator 的 scripts 目錄執行 `library.py intake ROOT SETTINGS PAPER ...`。SETTINGS 用 assets/build.json 的規格，將經確認的同組論文一起送入。以 `library.py check ROOT ID` 查看修訂數與最新摘要。每次保留摘要到獨立可信位置，鏈結本身無法偵測末版被刪或整庫改寫。
3. 用 studio 重新核對精確段落與版本，寫下支持、相反結果、未解限制。重複出現不能證明有效。方法包需檢查輸入、反例和可重做的判準。估計程式需另行驗證。每次換版都要重新查權利及複核。
4. 按應用規格 validate、archive 後，由獨立讀者檢查同一 ZIP。審查 JSON 使用字串欄位 sha256、author、reviewer、terms（與套件逐字相符的授權行）、purpose、limits、source、positive、near_miss、missing、retest、rights（share）、decision（pass）。`library.py card BUNDLE ZIP REVIEW > card.json` 只接收 studio 的純文字包。卡片紀錄的是聲明，驗證者身分、授權真實性、論文品質需另行確認。
5. `uv run python scripts/preview_card.py card.json preview.html` 產生離線單頁。交給對方的檔案限經檢查的 ZIP、卡片與預覽頁。勿傳私人資料庫、來源 PDF、工作台紀錄或未獲授權的內容。依應用安裝文件完成驗證、試裝、正式安裝、重驗與新專案觸發測試。

## 準備材料

可以先提供幾篇有權閱讀的 PDF、一句用途與不適用範圍。例句為「請從這幾篇文章整理期距模型審查規則，限正整數事件間隔，先供實驗室使用」。沒有固定篇數。若只想模仿章節安排，可指定只產出寫作指引。

1. 由 research-knowledge-creator 先檢查既有包能否擴充。比較工具讀取本機材料，按檔案摘要排除完全相同的副本，列出段落位置與候選欄位。不同版本仍需按作品合併。
2. AI 回讀原文，區分共同做法、作者個別選擇與互相矛盾的證據。掃描版或缺頁應補文字；摘要不能支持未讀到的公式。資料庫條款和現行刊規另外查。
3. 選定一個發布主類型。domain 提供學門脈絡，method 提供程序與估計，knowledge 提供定義與來源，data 提供取得及查核，writing 提供論證及版式，review 提供評閱判準。單包可附互補內容，多包可同時交付。
4. 帶著候選段落進入 studio 訪談，請作者確認適用條件、反例、最低驗收、授權。沒有證據就留待補查。先製作私有草稿，不把論文原件自動加入套件。
5. 使用既有建立、驗證、封裝與安裝流程。在新專案測試正例、近似反例、缺證據及跨包組合，交給未參與寫作的評閱者複查。review 包只能提供標準，不得替評閱者宣告通過。

在原始碼根目錄執行下列指令，輸出僅供私下整理。

```bash
uv run --with pymupdf python skills/primitives/research-knowledge-creator/scripts/compare_examples.py A.pdf B.pdf C.pdf
```

可將上次輸出存成私有的 batch1.json，下一批加上 --previous batch1.json，另存 batch2.json。完全相同的檔案只計一次，同路徑換檔列為待確認。不同檔名、不同內容的同一作品須再對 DOI、作者與版本。程式只比檔案，學術衝突由 AI 回讀證據，作者決定採納範圍。

六類共用既有入口與階段契約，必須使用支援新類型的核心及安裝器。領域包優先決定學術慣例。其餘命中的包在嚴格研究流程按需補入。社群應用須先明確安裝，並使用各自的 ID、版本及檔案摘要。尚無自動跨包依賴求解或公開商店。
