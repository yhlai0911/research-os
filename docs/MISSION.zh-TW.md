# 從新手提問到可複核的研究

輸入「我想研究一個現象，請帶我從頭做」。若用途未定，先分論文與計畫。指定學位後仍須區別初稿、教師討論稿、口試準備稿。選定方向前先解釋不同問題的代價，保留使用者同意、拒絕和委派的來源。範例、教學測試和預設資料不能偷換研究者的問題。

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

## 測試範圍

`uv run pytest tests/test_mission_controls.py` 對 47 項各做六種結構化選路條件，另測目錄、證據、拒絕、路徑、領域與資料異常。這 282 個選路案例不代表 282 次真人或模型對話。另須以無前情角色測試自然語言，保存初次結果及失敗，避免讓作者看到預設答案。實際錄影與逐則示範頁要分開標示。
