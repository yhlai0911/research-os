# 計量經濟與統計方法應用

[通用核心](../../README.md) · [技能入口](skills/orchestrators/research-econometrics/SKILL.md) · [版本與相容性](catalog.yaml)

計量經濟應用負責確認研究到底估計了什麼，估計式能否追溯至原始文獻，以及推論需要哪些條件。題目若涉及特定領域，需搭配該領域的應用。例如研究期貨交易時，由[財金應用](../finance-social-science/README.zh-TW.md)核對契約條款、交易時段與資料來源，由計量應用檢查不同交易時鐘如何改變估計對象。單獨提到模型名稱時，保留市場與研究問題的選擇空間。

## 安裝

先在儲存庫根目錄依核心說明安裝。以下指令須與核心使用相同的 `--target` 及 `--harness` 設定。

```bash
uv run python scripts/install_skills.py --profile econometrics --dry-run
uv run python scripts/install_skills.py --profile econometrics
uv run python scripts/verify_install.py --profile econometrics
```

## 研究與審查

依研究問題載入適用的指引。各指引提供概念辨析、查找原始文獻的起點、方法選擇與檢核方式。每次研究仍需查閱並記錄實際用到的文獻版本與段落。

| 指引 | 要查明的問題 |
| --- | --- |
| [一般統計](skills/orchestrators/research-econometrics/references/statistics.md) | 母體、樣本、測量與獨立觀察單位如何影響不確定性？ |
| [時間序列](skills/orchestrators/research-econometrics/references/time-series.md) | 估計時可用哪些資訊？哪些樣本外證據支持預測或結構性解釋？ |
| [條件持續期間](skills/orchestrators/research-econometrics/references/duration.md) | 等待時間如何定義？條件平均方程、觀測分布和估計量是否相符？ |

用[估計報告](skills/orchestrators/research-econometrics/assets/estimation-report.md)或[預測報告](skills/orchestrators/research-econometrics/assets/forecast-report.md)記錄證據。[專業檢查表](skills/orchestrators/research-econometrics/assets/professional-checks.json)的每個編號需附可重查的依據與複驗方式。檢查結果只供學術判斷與修訂使用。

線性一階持續期間模型另提供可選的[算術核對程式](skills/orchestrators/research-econometrics/scripts/duration_audit.py)。確認已載入可信任版本後，在安裝的 `research-econometrics` 資料夾內執行 `uv run --no-project python scripts/duration_audit.py assets/duration-input.json`。範例使用合成數值。實作時另存經核對的估計值與來源再指定該檔路徑。此工具只檢查指定模型的遞迴與動差計算，估計、診斷和審查仍須另做。
