"""Bind field conventions to a confirmed direction. Never install or execute a domain audit."""
import hashlib
import json
import runpy
import shlex
import sys
import unicodedata
from pathlib import Path
from types import SimpleNamespace

# Imports beside a symlinked entry point can resolve to the source checkout.
# Keep the caller's flat install only if it contains this very helper.
SKILLS = Path(__file__).absolute().parents[2]
_entry = Path(sys.argv[0]).absolute()
if _entry.name == "dispatch.py" and _entry.is_file() and (
        _entry.with_name("field_fit.py").resolve() == Path(__file__).resolve()):
    SKILLS = _entry.parents[2]

STAGES = {
    "literature": "survey gap fact",
    "data": "data rights pilot",
    "topic": "anchoring scope value terms choice",
    "design": "method commission precommit inference failure mechanism measurement equation synthesize packages",
    "analysis": "execute",
    "writing": "write paper plan proposal render venue",
    "review": "review challenge citations",
}
STAGE = {need: stage for stage, needs in STAGES.items() for need in needs.split()}


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source():
    return SKILLS.name == "primitives" and SKILLS.parent.name == "skills"


def _folder(name):
    folder = SKILLS.parent.parent / "profiles" / name / "skills/orchestrators" if _source() else SKILLS
    return folder / ("research-" + name)


def _composer():
    path = SKILLS / "research-workspace-contract/scripts/compose_study.py"
    return runpy.run_path(str(path))


def _applications():
    return runpy.run_path(str(SKILLS / "research-workspace-contract/scripts/application_contract.py"))


def missing_for(field, text):
    """Detect new method needs when the selected design narrows an initial direction."""
    if not text or not field or not field.get("strict"):
        return []
    api = _applications()
    apps = api["registry"](SKILLS, _source())["applications"]
    bound = set(field.get("application_sha256", {}))
    return [name for name, spec in apps.items()
            if spec["kind"] != "domain" and name not in bound and api["matches"](text, spec["cues"])]


def requirements(field, need=None, text=""):
    """Resolve only verified apps. A later topic can activate additional specialists."""
    if not field or field.get("status") == "core" or not field.get("strict"):
        return {}
    if field["status"] != "active":
        raise ValueError("resolve required applications before transferring work")
    api = _applications()
    stage = STAGE.get(need, need if need in STAGES else "idea") if need else None
    def subset(rows):
        return [r for r in rows if not stage or stage in r["stages"]]
    result = {}
    for choice in field["modules"]:
        name = choice.partition(":")[0]
        if not api["name_ok"](name):
            raise ValueError("invalid application name")
        app = api["verified_app"](SKILLS, name, _folder(name), _source())
        if app["sha256"] != field["application_sha256"][name]:
            raise ValueError(f"application changed: {name}")
        app["criteria"] = subset(app["criteria"])
        active = field["specialists"][name]
        app["specialists"] = [
            dict(item, criteria=subset(item["criteria"])) for item in app["specialists"]
            if item["id"] in active or api["matches"](text, item["cues"])
        ]
        result[name] = app
    return result


def _saved(root):
    root = Path(root).resolve()
    config = root / ".research/config.yaml"
    if not config.exists() and not config.is_symlink():
        return []
    if not config.resolve().is_relative_to(root):
        raise ValueError("設定檔超出專案範圍")
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("讀取工作區請用 uv run --no-project --with pyyaml python 執行") from exc
    try:
        value = yaml.safe_load(config.read_text(encoding="utf-8"))["canonical"]["context"]
    except (yaml.YAMLError, KeyError, TypeError) as exc:
        raise ValueError("請核對 canonical.context") from exc
    if not isinstance(value, str) or not value.strip():
        raise ValueError("缺少研究紀錄位置")
    context = (root / value).resolve()
    if not context.is_relative_to(root):
        raise ValueError("研究紀錄超出專案範圍")
    return _composer()["selections"](SimpleNamespace(context=context), keep_none=True)


def _install(names):
    """Give the same dry-run and verifier used by the repository. No writes."""
    if _source():
        return {}
    marker = SKILLS / ".research-os-install.json"
    if not marker.is_file():
        return {}
    managed = json.loads(marker.read_text(encoding="utf-8"))
    harness, mode = managed["harness"], managed["mode"]
    if (managed.get("managed_by") != "research-os" or harness not in ("claude-code", "codex")
            or mode not in ("copy", "symlink") or Path(managed["target"]).resolve() != SKILLS.resolve()):
        raise ValueError("請核對安裝收據、目標與模式")
    commands = {}
    api = _applications()
    bundled = api["read"](api["INDEX"])["applications"]
    for name in names:
        common = ["--target", str(SKILLS), "--harness", harness, "--profile", name]
        if name not in bundled:
            common.extend(["--app-dir", "/absolute/path/to/" + name])
        install = ["uv", "run", "python", "scripts/install_skills.py", *common, "--mode", mode]
        commands[name] = dict(dry_run=shlex.join([*install, "--dry-run"]),
                              install=shlex.join(install),
                              verify=shlex.join(["uv", "run", "python", "scripts/verify_install.py", *common]))
    return commands


def _compose(field, need=None):
    composer = _composer()
    core = json.loads(composer["FRAMEWORK"].read_bytes(), object_pairs_hook=composer["unique_object"])
    args = SimpleNamespace(module=field["modules"], context=None, data=[],
                           skills_root=None if _source() else SKILLS,
                           stage=[STAGE.get(need, "idea")] if need else [],
                           destination=field["destination"])
    result = composer["compose"](core, args)
    files = {m: _folder(m) / "SKILL.md" for m in result["disciplines"]}
    result["instruction_sha256"] = {m: _digest(p) for m, p in files.items()}
    result["module_instructions"] = {m: str(p) for m, p in files.items()}
    result["framework_sha256"] = _digest(composer["FRAMEWORK"])
    result["modules"] = field["modules"]
    return result


def bind(root, text, modules=None, destination=None, *, strict=False):
    """Pin explicit choices, the project selection, or one unambiguous confirmed field."""
    folded = unicodedata.normalize("NFKC", text).casefold()
    level = folded.split(maxsplit=1)[0] if folded.strip() else ""
    destination = destination or {"proposal": "proposal", "other": None}.get(level, "paper")
    field = dict(status="core", reason="generic", destination=destination,
                 modules=[], module_sha256={}, suggestions=[], prompt="依通用學術流程進行。")
    try:
        api = _applications()
        index = api["registry"](SKILLS, _source())["applications"]
        cues = [name for name, spec in index.items() if api["matches"](folded, spec["cues"])]
        domains = [name for name in cues if index[name]["kind"] == "domain"]
        extensions = [name for name in cues if index[name]["kind"] != "domain"]
        cues = domains + extensions
        field["suggestions"] = cues
        if strict:
            field.update(strict=True, application_sha256={}, specialists={})
        saved = _saved(root)
        field["saved"] = saved
        if modules:
            choice, reason = list(modules), "explicit"
        elif saved:
            choice, reason = saved, "context"
            if saved != ["none"] and cues and not set(cues).intersection(m.split(":")[0] for m in saved):
                return dict(field, status="conflict", reason="direction",
                            prompt="新方向與原專案領域不同。請確認專案及所需領域。")
        elif len(domains if strict else cues) > 1:
            return dict(field, status="ambiguous", reason="multiple",
                        prompt="涉及多個領域。請確認主次順序，列出各領域。")
        elif cues:
            choice, reason = cues, "direction"
        else:
            return field
        field["reason"] = reason
        if strict and choice != ["none"]:
            requested = {m.partition(":")[0] for m in choice}
            choice = [*choice, *(m for m in extensions if m not in requested)]
            # Domain conventions take priority. Methods can add checks, not override authorship.
            choice.sort(key=lambda m: index.get(m.partition(":")[0], {}).get("kind") != "domain")
        if strict and not set(cues) <= {m.partition(":")[0] for m in choice}:
            return dict(field, status="conflict", reason="required-application",
                        prompt="研究方向涉及必要應用，請確認主次後載入全部相關應用：" + "、".join(cues))
        if choice == ["none"]:
            return field
        # Retain an invalid explicit choice for a retry rather than dropping to core.
        field["modules"] = choice
        names = [m.partition(":")[0] for m in choice]
        if len(set(names)) != len(names) or any(name not in index for name in names):
            raise ValueError("請選已支援的學門，每個學門僅能指定一條主題路徑")
        missing = [name for name in names if not (_folder(name) / "SKILL.md").is_file()]
        if missing:
            return dict(field, status="missing", missing=missing, install=_install(missing),
                        prompt="缺少領域模組 " + "、".join(missing) +
                        "。請在授權範圍內從同版來源試裝，無衝突再安裝並驗證。外部應用須指定原始套件。")
        if strict:
            for selection, name in zip(choice, names):
                app = api["verified_app"](SKILLS, name, _folder(name), _source())
                field["application_sha256"][name] = app["sha256"]
                field["specialists"][name] = [
                    sub["id"] for sub in app["specialists"]
                    if selection.partition(":")[2] == sub["id"] or api["matches"](text, sub["cues"])
                ]
        study = _compose(field)
        pins = {k: study[k] for k in ("module_sha256", "instruction_sha256", "framework_sha256")}
        return dict(field, **pins, status="active", prompt="已套用領域指引 " + "、".join(choice) +
                    "。變更前需確認影響並重新核對證據。")
    except (ValueError, KeyError, OSError, TypeError) as exc:
        return dict(field, status="invalid", prompt="領域設定無法驗證，請檢查安裝、模組及研究紀錄。" + str(exc))


def refresh(root, field):
    """Never adopt a new choice/version by reading status."""
    if field.get("status") not in ("active", "core"):
        return field
    try:
        current = _saved(root)
        if current != field["saved"] and current != (field["modules"] or ["none"]):
            raise ValueError("專案選擇已更新")
        if field["modules"]:
            _check(field, _compose(field))
            requirements(field)
        return field
    except (ValueError, KeyError, OSError, TypeError) as exc:
        return dict(field, status="changed", prompt="領域資料有異動，請重新核對並綁定版本。" + str(exc))


def _check(field, study):
    if any(study[k] != field[k] for k in ("module_sha256", "instruction_sha256", "framework_sha256")):
        raise ValueError("模組、技能或通用檢查表已變更")


def handoff(field, need):
    """Provide the actual composer's checks for this operation only."""
    if not field or field.get("status") == "core":
        return {}
    if field.get("status") != "active":
        raise ValueError("resolve field before transferring work")
    study = _compose(field, need)
    _check(field, study)
    if field.get("strict"):
        study["applications"] = requirements(field, need)
    return study
