# 從研究問題到匿名複審

研究者只需用自然語言說明目的。助理沿用已知需求、補查可公開核對的事實，將需本人決定的問題留在原關卡等候回覆。下表是工作分配，沒有額外的使用者表單。

| 步驟 | 負責技能 | 交付給下一步的內容 |
|---|---|---|
| 釐清 | research-assistant | 確定作品類型、用途、已選問題與不可變更條件 |
| 查證 | literature-landscape | 相近研究的實際比較、相反證據、檢索及取用限制 |
| 設計 | methodology-designer | 比較對象、分母、假設、替代解釋和會讓結論改變的檢查 |
| 執行 | 既有資料與分析流程 | 輸入版本、實際輸出、第二種計算或讀法，以及負面結果 |
| 寫作 | research-writing 或計畫書流程 | 可直接通讀的稿件，含主張、證據、推論與反例 |
| 審閱 | research-review | 有定位的問題、改善建議、複查方式和可調評語 |

## 文獻要讀到哪裡

先找最接近的答案，再查競爭解釋和測量方式。舉例而言，測驗當下從選項辨認答案，與隔週自行寫出答案，是不同的比較。應讀到能指出組別、分析人數、測量時點及證據所在的表列，還要檢查相鄰結果是否限制原說法。若只能看到摘要，就只引用摘要明示的結論。用同一批樣本發表的多篇文章不能當成多次獨立驗證。

[檢索與精讀指南](../skills/primitives/literature-landscape/references/close-reading.md)及[核對工具](../skills/primitives/literature-landscape/scripts/check_trace.py)會提示關鍵來源取用不足、引文定位變動、同樣本及重複摘錄。雜湊與定位只能證明追蹤到哪一段，仍需審閱者判斷它是否支持文中說法。原文與摘錄應依權限留在本機。

## 方法要檢查什麼

執行前明訂主要問題、取樣和判準。對已看過結果的研究，據實區分既定分析和事後探索。執行後先對帳觀察值去向，再用獨立算法、相反案例或不同版本核對最重要的判斷。若刪除部分觀察值使目標母體改變，應明示新問題與原問題的差別。

[方法審核](../skills/primitives/methodology-designer/references/inference-audit.md)及[數值對帳](../skills/primitives/methodology-designer/scripts/check_contrast.py)分開檢查推論及計算。計畫書先說明取得材料的條件、敏感度、備案與決策門檻，未執行時不生成研究發現。

## 逐章修訂

遇到只查到摘要的核心研究，追查機構典藏等合法來源，記錄查找結果和需要收窄的句子。分清全文、摘要、書目及無法取得的資料。引用同一張表的兩個欄位時，逐欄核對比較對象、固定條件、分母、時間窗與標準誤。若只固定兩項活動的總時數，其中一項多一小時代表重新分配時間。這個估計無法直接回答總時數增加一小時的問題。

逐段反查結論需要的證據。若文章把作答速度的變化解讀為學習改善，應先釐清有沒有正確率或理解測驗，再修訂題名、摘要、結果和結論。不要靠堆疊引文或重述表格來擴充篇幅。見[章節修訂指南](../skills/primitives/research-writing/references/section-revision.md)。

中英文論文及計畫書預設白底黑字、襯線字體、章節編號、連續段落、表題、頁碼與參考文獻。提供的格式或明訂的送審規則優先。用下列指令可以建立繁中練習稿。請指定不存在的目錄，依機器環境安裝 XeLaTeX、xeCJK、Noto Serif CJK TC、Liberation Serif 與 BibTeX。

```bash
uv run python skills/primitives/research-writing/scripts/setup_manuscript.py education-psychology --kind plan --language zh-TW --create new-plan
```

將 plan 改成 paper 可建立論文起稿。proposal 產生一般提案起稿，仍須核對實際徵件表。彩色圖形會提示複查，經確認的必要圖例可保留。

## 同題比較的盲評

先固定題目、資料版本、主分析、量尺和揭盲時點。統籌保留組別和代碼，評審只取得匿名稿件、同一份中性任務與證據。先分開評分再鎖定結果，保留平手、分歧和待確認項。複審結果另外列出。多位評審讀同一篇文章不會增加獨立研究篇數。

[匿名評閱指南](../skills/primitives/research-review/references/blind-review.md)與[匿名閱讀副本工具](../skills/primitives/research-review/scripts/blind_copy.py)不會自動抹除正文中可辨識的資訊。交出前須人工檢查頁面與文字。評分只提供建議，不產生接受、退稿或送件授權。
