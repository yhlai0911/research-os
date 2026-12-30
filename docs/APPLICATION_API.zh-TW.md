# Research OS 社群應用 API v1 規格

本規格適用於可攜式領域與方法應用。**必須（MUST）** 表示相容或發布所需的條件。**建議（SHOULD）** 表示可依專業需求調整的做法。實際操作請看[建立、交換與安裝](APPLICATIONS.zh-TW.md)，可對照[交通規劃範例](../examples/applications/transport-planning/catalog.yaml)。

## 套件與版本

套件根目錄必須有 `catalog.yaml` 和一個入口 `skills/orchestrators/research-<id>/`。以下除目錄清單外的相對路徑均以此入口為基準。檔案採 UTF-8，JSON 與 YAML 映射不得重複鍵名。套件內容不得使用符號連結。發布前必須移除未完成的 `TODO:`，指引及素材只可引用套件內可攜的相對路徑或清楚標明的外部來源。

- 應用 ID 必須符合 `^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`，保留 `core`、`none`。社群 ID 不得與內建應用同名，入口名稱不得與核心技能重複。
- `api` 與兩個 `schema` 欄位使用整數 `1`。應用 `version` 獨立採三段數字，每段除零外不得以零開頭。`requires_core` 必須精確等於[核心目錄](../skills/catalog.yaml)的 `version`，不接受版本範圍。相同 API 代號不保證跨核心版本可直接安裝。
- 建議修正文案時遞增修訂號、增加相容能力時遞增次版本、改變既有判準的含義時遞增主版本。升級核心時先重驗相依、變更相容宣告並發行新版本，保留原套件及既有研究收據。

## 四份資料文件

[可攜式 JSON Schema](../skills/primitives/research-workspace-contract/references/application-v1.schema.json) 採 Draft 2020-12。根節點每次檢查一份解析後的文件，`catalog.yaml` 先解析為映射。編輯器或驗證器可在同一份 Schema 依下表指定片段。下列欄位除明列選填者外均必填，文字必須有實質內容。`discipline.json` 頂層可保留額外中繼資料，流程只讀取規格欄位。其餘固定欄位物件不接受未宣告欄位。

| 文件與 Schema 片段 | 欄位與約束 |
|---|---|
| `catalog.yaml` · `#/$defs/catalog` | `profile` 等於應用 ID。`version`、`requires_core` 必須與應用宣告一致。`skills` 是單項陣列，該項的 `name` 為 `research-<id>`，`bucket` 為 `orchestrators`，`invocation` 為 `user`。可選填 `display_name`、`short_description`、`default_prompt`，建議使用文字。 |
| `references/application.json` · `#/$defs/application` | `api`、`id`、`version`、`requires_core` 依前述規則。`kind` 取 `domain`、`method`、`knowledge`、`data`、`writing` 或 `review`。`requires_skills` 僅列核心技能名稱。`cues` 是字面觸發詞，`conventions` 是學術慣例。`sources` 至少一項，每項列 `name`、含主機且無帳密的 HTTPS `url` 及具體核對用途 `use`。 |
| `references/discipline.json` · `#/$defs/discipline` | `schema`、`module`（應用 ID）、`practice`、`checks`、`tracks`。三個物件的精確內容見下節。 |
| `assets/professional-checks.json` · `#/$defs/professionalChecks` | `schema`、`criteria` 與 `specialists`。無專項時仍須提供空陣列 `[]`。 |

`requires_skills`、`conventions`、每組 `cues` 及每組 `stages` 都必須是非空文字陣列，各組內經 Unicode NFKC、大小寫摺疊及空白合併後不得重複。核心以主宣告及專項的觸發詞探索應用，ASCII 英數詞端有邊界限制。作者應測試命中、相似但不應命中及跨領域的案例。

### 學術流程與審查

- `practice` 必須包含 `framing`、`search`、`method`、`voice`、`structure`、`plan`、`citation` 七段文字。組合時主領域控制文體、結構及引用，其他應用補充方法與證據要求。
- `checks` 必須涵蓋[核心八階段](../skills/primitives/research-workspace-contract/references/study-framework.json)的 `idea`、`literature`、`data`、`topic`、`design`、`analysis`、`writing`、`review`，每階段各寫 `test` 和 `stop` 兩段文字。
- `tracks` 至少對應一個主題鍵，每個鍵下必須有 `question`、`terms`、`method`、`writing`、`countercheck`、`return_if` 六段文字。建議使用穩定的短鍵名，供 `--module <id>:<track>` 指定。
- 每組 `criteria` 至少一項，每項列 `id`、`stages`（前述八階段的非空子集）、`requirement`（所需證據）、`retest`（另一位讀者能重做的檢驗）。每個 `specialists` 元素列 `id`、`cues`、`criteria`、`guide`。`guide` 必須符合 `^references/[a-zA-Z0-9][a-zA-Z0-9_-]*\.md$` 且指向非空指引。建議專項與對應的主題使用相同鍵名。
- 通則、專項及其判準共用同一個 ID 空間，同一應用內不得重複，格式為 `^[a-zA-Z][a-zA-Z0-9-]*$`。這些 ID 會出現在獨立審查與回讀紀錄中。

## 入口、來源與信任

`SKILL.md` 的 YAML 標頭必須僅含 `name`（入口名稱）和非空 `description`，正文必須有操作指引。`agents/openai.yaml` 的 `interface.default_prompt` 必須包含 `$research-<id>`，`policy.allow_implicit_invocation` 必須為 `false`。助理可按研究需求讀取指引。匹配、安裝成功與收據只記錄本機狀態，不能證明宿主原生呼叫、專家認可或使用者授權執行程式及對外發布。

分享者必須有再散布權，並遵守原始授權與署名要求。建議在入口內的 `SKILL.md` 或授權檔列出作者、原作者、來源版本、修改內容與適用授權，附可查核的原始來源。僅放在套件根目錄的附加說明不會隨入口封裝。不得夾帶私有資料、憑證或無權轉發的全文。

## 驗證範圍

Schema 可檢查欄位、類型、陣列與路徑格式。正式驗收還必須核對跨檔案名稱、實際版本、正規化後的重複值、來源網址、指引檔案及相依。建立工具的 [assemble.py](../skills/primitives/research-knowledge-creator/scripts/assemble.py)、[安裝器](../scripts/install_skills.py)及研究執行時共用 [application_contract.py](../skills/primitives/research-workspace-contract/scripts/application_contract.py)，其中 [compose_study.py](../skills/primitives/research-workspace-contract/scripts/compose_study.py) 負責學門與階段契約。建立工具可另檢查作者訪談與知識計畫。安裝後另核對目標、收據和檔案摘要。來源真實性、授權與學術判斷仍由人員核閱。

在可信任的原始碼根目錄，用第一行驗證待分享的套件。第二行為維護者選用的規格測試，會在暫時環境載入 JSON Schema 驗證器。

```bash
uv run python scripts/applications.py validate "$APP_DIR"
uv run --with 'jsonschema>=4.18' python -m pytest tests/test_application_spec.py
```
