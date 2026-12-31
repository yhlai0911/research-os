# 財金與社會科學 領域應用

[English](README.md) · [通用核心](../../README.md)

此擴充獨立標示版本 **0.1.0**，需要此 checkout 的 Research OS core **2.0.0**。新增 `research-finance-social-science` 一個研究設計稽核入口。核心與領域應用分開安裝。

## 安裝及驗證

先在 repository 根目錄執行 `uv sync --locked` 並完成核心安裝，再執行：

```bash
uv run python scripts/install_skills.py --profile finance-social-science --dry-run
uv run python scripts/install_skills.py --profile finance-social-science
uv run python scripts/verify_install.py --profile finance-social-science
```

Claude Code 使用者在三個指令都加上 `--harness claude-code`。若核心安裝在自訂目錄，三個指令都加上相同的 `--target /absolute/path/to/skills`。安裝器會先驗證同目錄、同 harness 的核心，再寫入獨立的 `.research-os-finance-social-science-install.json`；核心的 `.research-os-install.json` 保持不變。有同名內容衝突時停止，不覆寫。

## 使用範例

先以 `research-setup` 建立專案工作區，再於 Codex 呼叫 `$research-finance-social-science`，或在 Claude Code 使用 `/research-finance-social-science`：

> 請用繁體中文檢視我的政策效果研究設計：以公司追蹤資料分析政策對投資的影響。區分識別假設與估計方法，列出還缺的證據；不要虛構結果。

它會依財金、量化社科、質性或混合方法選用必要檢查，包括時間點資料、資訊洩漏、存活者偏誤、識別、測量、同意與重現性。稽核寫入核心設定的正式 review 位置，並建議下一個核心步驟。不會自動執行整條研究流程、另建一份競爭的 brief，或提供投資建議。

## 同一個 repo，清楚區分用途

獨立的 [catalog](catalog.yaml) 與 [skill](skills/orchestrators/research-finance-social-science/SKILL.md) 由核心工具安裝。涉及衍生性商品的題目需依[市場與契約指引](skills/orchestrators/research-finance-social-science/references/derivatives.md)檢查證據。若研究同時指定計量模型，還需載入[計量經濟應用](../econometrics/README.md)。兩者共用同一專案與證據，各自檢查適用的項目，再把未排除的風險交給獨立審查者。

安裝驗證只檢查檔案。研究結論、法規符合性與投稿品質均需另行評估。適用本 repository 的 [MIT 授權](../../LICENSE)。
