"""Bind field conventions to a confirmed direction. Never install or execute a domain audit."""
import hashlib
import json
import re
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

# Conservative topic cues. In particular, AI as a calendar marker, writing a
# thesis, and the word "student" alone don't choose a discipline or method.
CUES = {
    "finance-social-science": r"財金|金融|證券|[臺台]股|股市|股票|股價|類股|資產定價|債券|社會科學|經濟學|"
                              r"\b(financ(e|ial)|stocks?|equities|asset pricing|sector rotation|"
                              r"social science|economics|taiex|twse)\b",
    "education-psychology": r"教育|心理學|心理健康|學生缺課|課堂|教學|學習成效|心理計量|"
                            r"\b(education(al)?|classroom|psycholog(y|ical)|psychometrics?|"
                            r"student (attendance|absence|absenteeism)|student learning)\b",
    "computing-engineering": r"資訊工程|軟體工程|電機工程|計算機科學|機器學習|深度學習|演算法|"
                             r"\b(computer science|machine learning|deep learning|engineering|"
                             r"algorithms?|software systems?)\b",
    "humanities-history": r"文學史|歷史學|歷史文獻|史料|史學|檔案史|口述歷史|文本細讀|人文學|"
                          r"\b(humanities|historiography|oral history|historical archives?|"
                          r"literary (history|analysis)|close reading)\b",
}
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
    for name in names:
        common = ["--target", str(SKILLS), "--harness", harness, "--profile", name]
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


def bind(root, text, modules=None, destination=None):
    """Pin explicit choices, the project selection, or one unambiguous confirmed field."""
    folded = unicodedata.normalize("NFKC", text).casefold()
    cues = [name for name, pattern in CUES.items() if re.search(pattern, folded)]
    level = folded.split(maxsplit=1)[0] if folded.strip() else ""
    destination = destination or {"proposal": "proposal", "other": None}.get(level, "paper")
    field = dict(status="core", reason="generic", destination=destination,
                 modules=[], module_sha256={}, suggestions=cues, prompt="依通用學術流程進行。")
    try:
        saved = _saved(root)
        field["saved"] = saved
        if modules:
            choice, reason = list(modules), "explicit"
        elif saved:
            choice, reason = saved, "context"
            if saved != ["none"] and cues and not set(cues).intersection(m.split(":")[0] for m in saved):
                return dict(field, status="conflict", reason="direction",
                            prompt="新方向與原專案領域不同。請確認沿用、切換領域或改用通用流程。")
        elif len(cues) > 1:
            return dict(field, status="ambiguous", reason="multiple",
                        prompt="涉及多個領域。請確認主要學門，其他可列輔助，也可只用通用流程。")
        elif cues:
            choice, reason = cues, "direction"
        else:
            return field
        field["reason"] = reason
        if choice == ["none"]:
            return field
        # Retain an invalid explicit choice for a retry rather than dropping to core.
        field["modules"] = choice
        names = [m.partition(":")[0] for m in choice]
        if len(set(names)) != len(names) or any(name not in CUES for name in names):
            raise ValueError("請選已支援的學門，每個學門僅能指定一條主題路徑")
        missing = [name for name in names if not (_folder(name) / "SKILL.md").is_file()]
        if missing:
            return dict(field, status="missing", missing=missing, install=_install(missing),
                        prompt="缺少領域模組 " + "、".join(missing) +
                        "。可在授權範圍內從同版來源試裝，無衝突再安裝並驗證。也可明確選擇 --module none。")
        study = _compose(field)
        pins = {k: study[k] for k in ("module_sha256", "instruction_sha256", "framework_sha256")}
        return dict(field, **pins, status="active", prompt="已套用領域指引 " + "、".join(choice) +
                    "。可更換或改用通用流程。")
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
    return study
