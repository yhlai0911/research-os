# 從新手提問到可複核的研究

輸入「我想研究一個現象，請帶我從頭做」。若用途未定，先分論文與計畫。指定學位後仍須區別初稿、教師討論稿、口試準備稿。選定方向前先解釋不同問題的代價，保留使用者同意、拒絕和委派的來源。範例、教學測試和預設資料不能偷換研究者的問題。

## 從方向到選題

新版專案採用第 2 版開題紀錄。研究助理在授權內用 `advance` 取得下一個技能，讀取指引並完成工作。若有待答問題或需要學生選題，流程會停下來。舊紀錄保留原規則，可另開一輪重新查證。

以類股輪動為例，三個方案如果都只看入榜或排名，系統會退回文獻調查。選題後若發現前人已回答同一問題，就撤銷本輪選擇並重查缺口。定稿後依同一份 PDF 分派論文審查與引用查核，保留退修意見。完成派工不代表論文通過。

初學者只知道現象時，先問用途與現實限制。讓學生說明好奇的事。不要一開始就問「想用哪個模型」。研究助理須在題目未定時先依[開題流程](../skills/primitives/research-assistant/references/admission.md)整理國內外原文、反證、未解問題和可得資料，將各方案交給另一位評閱者檢查。換頻率、換門檻、換估計器通常只是同一方案的敏感度檢驗。若只有一案存活，說明其他方案為何退回，保留重找的選項。

在授權的專案紀錄執行 `dispatch.py intake "master 研究方向和來源"`，沿用原有的 `--root`、`--journal` 和 `--actor`。用 `status` 讀取 `admission.next`，完成每一步時隨實際成果附上版本化的 `*.admission.json`。研究生在獨立審查後選擇代號時，執行 `select A --task 回答序號`。若回答是自由文字，先核對選項再保存。研究問題實質改變時重新開始，保留舊紀錄。指引與程式均不能從使用者沉默推定同意。

選定後才深讀該題的反例、比較基準和替代方法，準備暫定委託與事前反證，再交獨立評審檢查。退修會指定回去補做的位置。程式核對來源連結關係、交接順序和檔案版本，無法自動保證學術品質或角色身分。使用者可自訂評分和堅持探索尚未獲推薦的構想，另記風險，不冒稱已通過審查。

評閱人應比較實際主檢驗使用的材料。若整份清單都只看前幾名、後幾名或連續入榜，就算每個題名不同，仍須重查其他衡量途徑。對同一種現象應試著找出不同方法會給出不同答案的例子。研究生明確回答「我選 A」並附理由時保存整段回覆，若同時想選兩案或尚未想清楚才追問。

## 先看角色

- [觸發表](../skills/primitives/research-assistant/assets/signals.tsv)涵蓋核心與選配模組。先判讀原意和目前狀態，再用 need 查觸發條件、前提、排除範圍與應交成果。保留明示流程和有限委派。每輪只做適用的工作。
- [工作與交接](../skills/primitives/research-workspace-contract/references/mission.md)列出設計預審、結果審查、交接及版本失效規則。研究助理應帶入原始問題、仍有效的決策、資料版本、未決事項與權限。
- [操作紀錄](../skills/primitives/research-assistant/references/operations.md)說明如何查核真實產物。選路、執行及驗收分開記錄。沒有宿主介面時可依指令執行，須揭露限制。歷史紀錄缺證據時保留原檔並標待核。
- [程度與章節](../skills/primitives/research-review/references/level.md)說明各程度所需論證。依實際學校、學門及用途校準。計畫書檢查未來的取材、工作、時程、失敗與替代方案，不能要求虛構已完成結果。
- [資料紀錄](../skills/primitives/data-feasibility/assets/source-register.md)對應取得權、來源、單位和校正。四個模組有十五條軌道，依設計、分析和審查階段選取適用的反例或退回條件。

## 使用與驗收

在已安裝的 research-assistant 目錄，先執行下列唯讀命令。例如方法適切性的依據與獨立讀者尚未取得，應補查後再決定可做的下一段。

```sh
uv run --no-project python scripts/mission.py --need method --mode guided
uv run --no-project python scripts/mission.py --need review --mode guided --missing
```

`inspect` 只適合進一步閱讀，未代表執行。接手者依 SKILL.md 和實際材料完成任務，交回可驗成果，再使用 --audit。資料面板工具採 date、series、value、basis 四欄，須另查日曆、來源獨立性及公司行動。異常要保留原值、查證修正依據及重算下游。

正式內容審查先看原話和題意，再查六軸。全文用 check_review.py 的 --pdf 和 --require-evidence 核頁碼與逐軸引文，需 PyMuPDF。此檢查只能定位原文，無法證明審查者身分或學術價值。初稿可先交付，缺獨立查證、未修訂的嚴重疑義及使用者選擇分列。使用者保留最後決定權。

## 用原話路由與恢復中斷任務

在已安裝的 research-assistant 內執行。先用 preview 唯讀試選。正式工作須指定已獲授權的研究目錄及私有紀錄位置。

```sh
uv run --no-project python scripts/dispatch.py preview "想研究台灣類股輪動，不會寫論文"
uv run --no-project python scripts/dispatch.py open "幫我找相關論文" --root "$PROJECT" --journal "$PRIVATE/run.db" --actor researcher
uv run --no-project python scripts/dispatch.py status --root "$PROJECT" --journal "$PRIVATE/run.db"
```

open 先寫收據再交付技能全文。接手時依 status 看到的編號用 resume --task 復原。以 ask / reply 綁定等待問題，用 remember 留下決策依據，以 --depends 記錄依賴。完成要用 finish --file 提交有實體的版本。詳見[操作說明](../skills/primitives/research-assistant/references/dispatch.md)。路由按文字線索判讀，混合語意需釐清。宿主是否自動發現入口仍取決於安裝與實際選擇。

期刊全文受限時，按[版本核對](../skills/primitives/literature-landscape/references/editions.md)查 SSRN、EconPapers、IDEAS、NBER 與作者典藏。保留取得版本的頁碼與限制，同一研究只算一次。若加減樣本與修正數值並存，先比較原樣本、固定樣本原值、固定樣本修正值，再估計與送審。原始層與落後期轉換後都要驗鍵。

## 新增、改題與切換專案

遇到「我想換題」，先[確認使用者的意思](../skills/primitives/research-assistant/references/topic-choice.md)。可選只改標題、調整本篇研究問題、另開一篇、回到既有專案或先存想法。沒選就停。若變更問題或另寫，接著釐清新方向，詢問是否沿用文獻線索、資料來源、兩者或都不沿用，再核對摘要。任一步可重選或取消。

`open` 收到換題語句會保存問題。把 `question` 及 `options` 顯示給研究者，每次用 `reply "使用者回答" --task 上一問的seq` 傳回，帶原本的 --root、--journal、--actor。重啟以 status 的 topic_questions 恢復。沒有明確專案時先 preview，不要逐個打開候選專案。最後回傳待接手的行動，不自動改檔。不同專案各用自己的根目錄和記憶，選擇沿用只帶來源，舊分析與結論仍需重驗。

## 測試範圍

`uv run pytest tests/test_mission_controls.py` 對 47 項各做六種結構化選路條件，另測目錄、證據、拒絕、路徑、領域與資料異常。這 282 個選路案例不代表 282 次真人或模型對話。另須以無前情角色測試自然語言，保存初次結果及失敗，避免讓作者看到預設答案。實際錄影與逐則示範頁要分開標示。
