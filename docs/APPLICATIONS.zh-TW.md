# 開發、交換及安裝 Research OS 應用

開發與驗收請查閱 [API v1 規格](APPLICATION_API.zh-TW.md)與[機器可讀的 JSON Schema](../skills/primitives/research-workspace-contract/references/application-v1.schema.json)。下文示範如何將單一應用交給另一位研究者。

核心負責釐清需求、研究程序、證據追溯、交接與審查。應用負責提供專業知識、來源、慣例及可重現的檢驗。應用 API v1 沿用一個標準 skill 作為入口。作者在自己的資料夾開發，接收者按專案安裝，雙方都不用改 Research OS 原始碼。

| 應用類型 | 適用情況 | 範例 |
|---|---|---|
| `domain` | 提供領域問題、材料與寫作慣例 | 財金投資、教育心理、資訊工程、人文歷史、交通規劃 |
| `method` | 提供跨領域的方法、假設、診斷與複核 | 計量經濟的持續期間模型、時間序列、統計推論 |

**匹配依據可查核。** 核心以 Unicode 正規化及大小寫無關的字面詞比對，英文縮寫具英數邊界。ACD 會命中，MACD 不會誤觸。領域的篇章慣例優先，方法應用可同時加入驗收。多個領域同時命中時先確認主次。應用有自身專項時，僅啟動匹配的專項和通則。詳見[實際研究流程](ACADEMIC_FRAMEWORK.zh-TW.md)。

內建目錄讓只裝核心的環境也能辨識缺少的內建應用。社群應用由接收者明確安裝後才會加入該目標的目錄，不會掃描網路或自動下載任何套件。若已有領域知識未被關鍵詞涵蓋，請明確選擇應用並檢查主次，將漏判案例回報作者補測。沒有命中不等於所有必要專業都已齊備。

## 先走一遍作者與接收者流程

下列 Bash 指令都在可信任的 Research OS 原始碼根目錄執行。用隨附的[交通規劃範例](../examples/applications/transport-planning/skills/orchestrators/research-transport-planning/SKILL.md)示範，範例不在內建目錄。每個示範都用新的目錄，不會更動個人環境。

### 作者封裝

```bash
set -e
uv sync --locked
DEMO="$(mktemp -d)"
SKILL="$PWD/examples/applications/transport-planning/skills/orchestrators/research-transport-planning"
uv run python scripts/applications.py pack "$SKILL" "$DEMO/transport"
uv run python scripts/applications.py validate "$DEMO/transport"
uv run python scripts/applications.py archive "$DEMO/transport" "$DEMO/transport.zip" > "$DEMO/release.json"
cat "$DEMO/release.json"
```

`pack` 依據入口中的規格建立含 `catalog.yaml` 與 `skills/orchestrators/research-<id>/` 的新目錄。`archive` 只收錄目錄清單與宣告的 skill 檔案，排除快取。ZIP 限一般檔案，至多 1024 檔及解壓後 64 MiB。請保留來源、授權、版本、相容核心與變更紀錄，確認可轉發後再分享。避免加入受限資料、密鑰、私有手稿或未授權全文。

### 接收者驗證

交換時請向可信任的作者另行取得 SHA-256。雜湊能確認檔案一致，無法證明專業內容正確或作者可信。下方僅為同機示範，直接使用剛才產生的摘要。

```bash
DIGEST="$(uv run python -c 'import json,sys; print(json.load(sys.stdin)["sha256"])' < "$DEMO/release.json")"
uv run python scripts/applications.py unpack "$DEMO/transport.zip" "$DEMO/received" --sha256 "$DIGEST"
uv run python scripts/applications.py validate "$DEMO/received"
```

若已取得可信的完整套件目錄，直接以 `validate` 檢查該目錄即可。請先閱讀 SKILL.md、所有指引、授權和程式。探索、解封、驗證及安裝均不匯入應用程式碼，也不執行安裝鉤子。應用中的指令仍需審核，尤其涉及外部連線、個資、專案寫入或付費服務時。不要因驗證成功就執行陌生程式。

### 安裝與跨領域測試

```bash
TARGET="$DEMO/project/.agents/skills"
for NAME in core econometrics
do
  uv run python scripts/install_skills.py --profile "$NAME" --target "$TARGET" --dry-run
  uv run python scripts/install_skills.py --profile "$NAME" --target "$TARGET"
  uv run python scripts/verify_install.py --profile "$NAME" --target "$TARGET"
done
OPTIONS=(--app-dir "$DEMO/received" --profile transport-planning --target "$TARGET")
uv run python scripts/install_skills.py "${OPTIONS[@]}" --dry-run
uv run python scripts/install_skills.py "${OPTIONS[@]}"
uv run python scripts/verify_install.py "${OPTIONS[@]}"
uv run python scripts/applications.py discover 'GTFS 時間序列' --target "$TARGET"
uv run pytest tests/test_app_ecosystem.py
```

最後一個探索指令應列出 `transport-planning` 與 `econometrics`，兩者的 `installed` 都為真。測試還會執行實際的研究綁定與階段驗收讀取，驗證第三方應用遭竄改會被攔下。探索只回報詞彙匹配，不會自行建立研究專案或證明研究已通過審查。

Codex 專案可指定 `專案/.agents/skills`，Claude Code 可指定 `專案/.claude/skills` 並於所有安裝與查核指令加入 `--harness claude-code`。使用已驗證的同版核心時可略過重新安裝核心。省略 `--target` 會使用該工具的個人目錄。若工具已載入清單，重新開啟專案以更新。各應用分別保留安裝紀錄，重裝相同核心會保留既有應用。同名異版或本機修改會產生衝突，請保留舊環境與社群原始套件，在新目錄安裝新版核心、核對相容性、逐一重裝並驗證，確認專案可重現後才切換。切勿把舊環境的安裝紀錄直接複製到新位置。

## 自行建立應用

請 `research-knowledge-creator` 引導整理專業知識，或自行依下列規格撰寫。使用技能初始化工具先建立名為 `research-<id>` 的 skill。若已完成初始化，以下兩種指令擇一使用，`SKILL` 必須指向**新建**的 skill 根目錄。

```bash
SKILL=/absolute/path/to/research-city-policy
uv run python scripts/applications.py scaffold "$SKILL" --kind domain --cue 都市政策 --cue 'urban policy'
```

安裝版也可在無原始碼的情況下準備草稿，使用相同的格式。

```bash
uv run --no-project python "$TARGET/research-workspace-contract/scripts/application_contract.py" \
  scaffold "$SKILL" --kind domain --cue 都市政策 --cue 'urban policy'
```

草稿不覆寫既有檔案。正式封裝前請填妥所有 `TODO:`，更新代理設定與既有初始化文字，使用可信原始碼的 `pack`、`validate` 和測試流程。學術主張須由專家及可查核來源支持，欄位齊全只是結構檢查。

| 檔案 | API v1 契約 |
|---|---|
| `SKILL.md` | YAML 標頭只含 `name`、`description`。正文說明觸發與排除、輸入、決策、工作步驟、交接、驗收、限制與失敗處理。附作者與授權或另附授權檔。 |
| `agents/openai.yaml` | `interface.default_prompt` 包含 `$research-<id>`，`policy.allow_implicit_invocation` 設為 `false`。由通用助理判定專業需求，避免重複入口競爭。 |
| [references/application.json](../examples/applications/transport-planning/skills/orchestrators/research-transport-planning/references/application.json) | `api` 為整數 1。英文字母開頭的小寫英數及連字號 `id` 須與目錄一致。選擇 `kind`，提供三段式 `version`、精確 `requires_core` 版本、`requires_skills` 核心技能清單、`cues` 觸發詞、`sources` 來源及 `conventions` 學術慣例。每個來源均需名稱 `name`、HTTPS `url` 與核對用途 `use`。 |
| [references/discipline.json](../examples/applications/transport-planning/skills/orchestrators/research-transport-planning/references/discipline.json) | `schema` 為 1，`module` 等於 ID。填妥 `practice` 七類慣例、`checks` 八階段的 `test` 及 `stop`、至少一條 `tracks` 的研究問題、關鍵詞、方法、寫作、反證與退回理由。 |
| [assets/professional-checks.json](../profiles/econometrics/skills/orchestrators/research-econometrics/assets/professional-checks.json) | `schema` 為 1。通則 `criteria` 至少一項，每項含不重複 `id`、適用 `stages`、證據 `requirement` 及獨立重驗 `retest`。在 `specialists` 加入各專項 ID、觸發詞 `cues`、相對路徑 `guide` 與專項 `criteria`，無專項則留空陣列。 |
| `references/<專項>.md`、`assets/`、`scripts/` | 各專項需有對應指引。另可放置範本、可公開的小型素材與可審閱的計算程式。專項指引應列出方法前提、可推翻結論的反例、停止條件和獨立複核方法。 |

### 發布前驗收

- 用一個應觸發案例、一個相似但不應觸發案例、一個跨領域案例及一個資料不足案例測試。逐一核對研究問題、來源、方法前提和審查要求，確認所有專業檢查都有可重做的證據。
- 在空白目標執行試裝、安裝、查核、探索與研究綁定。核心和應用有獨立安裝紀錄，已綁定的研究會記住應用版本內容。若檔案改動，應重新確認影響及重驗受影響證據。
- 避免與內建或已安裝應用同名。API v1 只宣告核心相依，跨應用組合由研究方向與明確選擇決定。不要在套件內綁死另一領域的程式位置。
- **僅內建應用維護者**在 `profiles/<id>/` 維護相同套件格式。更新內建清單、版本或觸發詞時，以 `uv run python scripts/applications.py index --write` 產生核心探索目錄，再執行 `uv run python scripts/validate_repository.py` 及完整測試。社群使用者無需重建目錄。
