# Research OS 的執行邊界

核心是可分開安裝、組合的 AI 技能庫。Plugin 可以封裝入口、安裝設定和版本。MCP 可另外提供授權全文、資料和可信紀錄服務。這版使用本機 Python 與主機回執，不依賴 MCP。單獨複製 Markdown 無法提供權限隔離。

主機將研究者原話交給 research-assistant。選中的領域包由研究助理調度，不能自動執行任意社群程式。research-knowledge-creator 產生具來源和正反例的候選包，研究者仍應委託領域審查。research-writing 管理逐節依賴，research-review 由外部分派的不同讀者使用。

主機把每次完整標準輸出交給 research-writing/scripts/delivery.py 的 issue，讀者使用唯讀 RESEARCH_RECEIPTS。作者無權簽發回執，交付端在獨立副本再次執行 sequence.py submit。檢查僅證明內容曾送出。作者可自行製作檔案，主機必須拒絕把缺少回執、未完成獨立審讀或未解決重要異議的稿件標成已通過。使用者可以選擇收下附限制的工作稿。
