# 可選學術寫作能力包

## 從外部技能改善既有能力

計量包新增 [差異估計工具](../profiles/econometrics/skills/orchestrators/research-econometrics/scripts/contrast.py) 與[使用例](../profiles/econometrics/skills/orchestrators/research-econometrics/references/writing.md)。依 [Gelman 與 Stern（2006）](https://doi.org/10.1198/000313006X152649) 的比較原則，先估兩者之差，再考慮聯合不確定性。若兩組估計共享樣本且沒有共變異數，僅提供點差。

遇到重複退修、陌生方法或領域包缺少判斷依據，先區分缺資料、技能未啟動及能力不足。能力不足時由 Research Knowledge Creator 主動搜尋公開技能，查對原始方法與授權，保留原始失敗案例、反例和跨題測試。詳見 [操作指引](../skills/primitives/research-knowledge-creator/references/external-practice.md)。研究進行中不更換盲測條件。查不到全文仍需限縮主張。

下列 K-Dense Scientific Agent Skills 的技能檔均標示 MIT，見[授權](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/LICENSE.md)。只參考公開流程，採 Research OS 自行撰寫的指引和檢查程式。括號為查閱時的 Git blob 短碼。

| 參考技能與位置 | 導入的判斷 | 執行位置 |
|---|---|---|
| [Scientific Writing](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-writing/SKILL.md) Workflow 4–7（446993fcd4） | 先組織證據，再反查每段推論和方法結果對應 | research-writing |
| [Literature Review](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/literature-review/SKILL.md) Core Workflow（5178dce641） | 按可比較的研究問題綜合，避免重複計入同一樣本 | literature-landscape |
| [Statistical Analysis](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/statistical-analysis/SKILL.md) Analysis Workflow（4ea7453a12） | 先判定觀察單位與依賴性，再考慮假設、效果量及不確定性 | methodology-designer |
| [Scientific Critical Thinking](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-critical-thinking/SKILL.md) Appraisal Workflow（2a2fc151b5） | 區分未報告與未執行，檢查反例是否改變結論 | research-review |

寫作參考 [Mensh 與 Kording，2017，規則 1、3、8、9](https://doi.org/10.1371/journal.pcbi.1005619)。證據綜合參考 [Cochrane Handbook 第 12 章 §12.2.2.1](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-12#section-12-2-2-1)，採用其對顯著性票數的警示。各領域的分析規格仍由適用的方法文獻及領域包決定。

核心保留共通的研究規劃、證據、撰寫及退修流程。安裝核心後，按研究問題和方法搭配下列原生應用。在儲存庫根目錄用同一個目標目錄執行。

```bash
uv run python scripts/install_skills.py --target ~/.codex/skills
uv run python scripts/install_skills.py --target ~/.codex/skills --profile finance-social-science
uv run python scripts/install_skills.py --target ~/.codex/skills --profile econometrics
```

| 安裝代號 | 寫作與審查工作 | 延伸閱讀 |
|---|---|---|
| finance-social-science | 市場時點、部位、資料契約與經濟意義 | [期貨交易時段實證範例](https://doi.org/10.1371/journal.pone.0299207) |
| econometrics | 從估計對象推導模型、聯合檢定、替代設定 | [實證研究設計](https://doi.org/10.1257/jep.24.2.3) |
| education-psychology | 衡量效度、樣本流失、分群及可概化範圍 | [JARS–Quant](https://doi.org/10.1037/amp0000191) |
| computing-engineering | 可重現環境、同預算比較、消融及失敗案例 | [可重現計算研究](https://doi.org/10.1371/journal.pcbi.1003285) |
| humanities-history | 史料版本、翻譯、解釋競爭與缺席證據 | [AHA 專業規範](https://www.historians.org/resource/statement-on-standards-of-professional-conduct/) |

每包的 references/writing.md 提供核心問題、段落發展順序、反例與退修條件。這些條件是本專案的編輯設計，文獻與案例只供參考。共通參考包括 [Ten simple rules for structuring papers](https://doi.org/10.1371/journal.pcbi.1005619)。使用前另查目標期刊最新要求。

## 公開技能調查與來源

查閱以下公開專案的 README 與 LICENSE，比較功能後自行編寫本庫規則。未複製第三方程式、指令或範本，也未執行其安裝腳本。以下授權只描述所查版本，另行引入其檔案時須重新確認。

- [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) · MIT · README blob `8af1f9d583` · 以可定位證據支持研究缺口與模擬評閱
- [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) · CC BY-SA 4.0 · README blob `e41b45ff9f` · 先做識別與替代設計，再談穩健性
- [ganzhi-black/humanities-thesis-skill](https://github.com/ganzhi-black/humanities-thesis-skill) · MIT · README blob `6b11942491` · 理論選擇、材料邊界和術語核對
- [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) · MIT · README blob `82ca6bcd77` · 論點與證據對應及投稿前自查
- [WenyuChiou/academic-writing-skills](https://github.com/WenyuChiou/academic-writing-skills) · MIT · README blob `997cd0602a` · 從證據整理、發展、撰寫到退修

## 可稽核的寫作實驗

### 如何接到執行環境

1. 每個作者用獨立的空白專案。控制端將相同的資料目錄、以相對檔名對應 SHA-256 的 JSON 及該作者獨享的空回執目錄唯讀掛入，分別設定 `RESEARCH_INPUTS`、`RESEARCH_MATCHED`、`RESEARCH_RECEIPTS`。只有控制端可寫入回執。單獨安裝技能不會自行取得主機管理權。
2. 控制端只代理固定參數的 `paired.py read`、`folio.py <book> open`。不得將作者指定的 shell 指令當成可信輸出。以二進位模式分開收取標準輸出和錯誤，檢查成功退出，將原文交付作者並保留有序事件紀錄。任何截斷、傳輸失敗或缺頁均應重送。以下為控制端的 Python 接口，`events` 為外部儲存，`send_all` 須等候接收端確認。

```python
import runpy

def deliver(script_dir, receipt_dir, result, events, send_all):
    result.check_returncode()
    packet = result.stdout
    seq = events.append_and_get_number(packet)
    if send_all(packet) != len(packet):
        raise IOError("incomplete delivery")
    issue = runpy.run_path(str(script_dir / "delivery.py"))["issue"]
    return issue(receipt_dir, packet, seq)
```

3. 作者按 `folio.md` 執行每節的 write、improve 及章節組裝。遇到未解的可驗證問題，選 again 重新檢驗。缺少可取得的證據時選 bounded，清楚縮限結論。初審交接時另附每一份 .part，複審再次交付修訂後的 .part。逐節審查仍有 return 或 unresolved 時，列出問題與補件選項，明確標示待決，交由使用者決定。
4. 已開始受控的實驗不可切回一般模式。非受控的工作階段仍可使用一般寫作技能，報告須標明未驗證交付。比較包的效果時，分列安裝清單、原文交付、作者使用證據、審查者的判斷及其他可能解釋。

配對試驗的輸入清單與完整輸出回執由作者環境外部維護，詳見 research-writing/references/folio.md。每節先形成候選，再提出有原始定位的反證、改寫及必要的再次退回。獨立評閱人按每節原文交回 units.json，以 research-review/scripts/units.py 比對。初審與複審必須用各自的版本。不能把結構檢查當成已充分理解、真實同行評議或投稿保證。
