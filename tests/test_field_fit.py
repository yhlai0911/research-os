"""Field choice is research guidance, not an audit invocation or a new install."""
import importlib.util
import json
from pathlib import Path
import shlex
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
FINANCE = "finance-social-science"
EDUCATION = "education-psychology"


def load(skills):
    path = skills / "research-assistant/scripts/field_fit.py"
    spec = importlib.util.spec_from_file_location("field_fit", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fit = load(ROOT / "skills/primitives")


@pytest.mark.parametrize(("text", "name"), [
    ("master 台灣類股輪動與 AI 世代前後", FINANCE),
    ("master sector rotation in Taiwan", FINANCE),
    ("doctoral 學生缺課與教育政策", EDUCATION),
    ("journal software engineering", "computing-engineering"),
    ("proposal 口述歷史", "humanities-history"),
])
def test_confirmed_direction_guides_the_survey_without_choosing_the_method(tmp_path, text, name):
    field = fit.bind(tmp_path, text)
    assert field["status"] == "active" and field["modules"] == [name]
    study = fit.handoff(field, "survey")
    assert list(study["stages"]) == ["literature"] and study["status"] == "checklist-only"
    assert study["stages"]["literature"]["discipline_checks"][name]["stop"]
    assert study["disciplines"][name]["track"] is None
    assert Path(study["module_instructions"][name]).name == "SKILL.md"
    assert not list(tmp_path.iterdir())


def test_manual_choice_overrides_ambiguity_and_preserves_destination(tmp_path):
    direction = "master 機器學習預測股票報酬"
    request = fit.bind(tmp_path, direction)
    assert request["status"] == "ambiguous" and len(request["suggestions"]) == 2
    with pytest.raises(ValueError):
        fit.handoff(request, "survey")
    assert fit.bind(tmp_path, "master AI 世代")["status"] == "core"
    assert fit.handoff(fit.bind(tmp_path, direction, ["none"]), "survey") == {}
    modules = [FINANCE + ":time-series", "computing-engineering"]
    field = fit.bind(tmp_path, direction, modules, destination="plan")
    study = fit.handoff(field, "execute")
    assert study["stages"]["analysis"]["check_mode"] == "prospective-only"
    assert "Granger" in study["stages"]["analysis"]["discipline_checks"][FINANCE]["test"]
    assert "Feasibility" in study["disciplines"][FINANCE]["practice"]["structure"]
    assert "voice" not in study["disciplines"]["computing-engineering"]["practice"]
    paper = fit.handoff(fit.bind(tmp_path, direction, modules), "write")
    assert paper["stages"]["writing"]["manuscript"]["draft_default"] == "academic"


@pytest.mark.parametrize("invalid", [[FINANCE, FINANCE], [FINANCE, "none"], ["../" + FINANCE],
                                     [FINANCE + ":unknown"], ["none:time-series"]])
def test_reject_incompatible_selections(tmp_path, invalid):
    attempt = fit.bind(tmp_path, "master topic", invalid)
    assert attempt["status"] == "invalid" and attempt["modules"] == invalid


def test_saved_mission_conflict_and_refresh(tmp_path):
    config = tmp_path / ".research/config.yaml"
    config.parent.mkdir()
    config.write_text("canonical:\n  context: notes.md\n")
    notes = tmp_path / "notes.md"
    notes.write_text("## Mission\n- 研究模組：finance-social-science:event\n## Other\n- Research modules: none\n")
    direction = "master 股票"
    current = fit.bind(tmp_path, direction)
    assert current["modules"] == [FINANCE + ":event"]
    assert fit.bind(tmp_path, "master 教育")["status"] == "conflict"
    assert fit.bind(tmp_path, "master 教育", [EDUCATION])["modules"] == [EDUCATION]
    notes.write_text("## Mission\n- Research modules: none\n")
    assert fit.refresh(tmp_path, current)["status"] == "changed"
    assert fit.bind(tmp_path, direction)["status"] == "core"
    notes.write_text("- Research modules: none\n- Research modules: humanities-history\n")
    assert fit.bind(tmp_path, direction)["status"] == "invalid"
    config.write_text("canonical:\n  context: ../external.md\n")
    assert "超出" in fit.bind(tmp_path, direction)["prompt"]


def run(args, code=0):
    result = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == code, (result.stderr + result.stdout)[:1200]
    return result.stdout


def test_runtime_cache_does_not_look_like_an_edited_installation(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts.install_skills import expected_tree_hash, materialize_skill, tree_hash

    source, dest = tmp_path / "source", tmp_path / "dest"
    cache = source / "__pycache__"
    cache.mkdir(parents=True)
    (source / "helper.py").write_text("x = 1\n")
    plain = tree_hash(source)
    (cache / "helper.cpython-312.pyc").write_bytes(b"runtime")
    assert plain == tree_hash(source) == expected_tree_hash(source, "model", "codex")
    materialize_skill(source, dest, "model", "codex")
    assert not list(dest.rglob("*.pyc"))
    (dest / "different.pyc").write_bytes(b"unmanaged")
    assert tree_hash(dest) != plain
    (source / "helper.py").write_text("x = 2\n")
    assert tree_hash(source) != plain


@pytest.mark.parametrize(("mode", "harness"), [("copy", "claude-code"), ("symlink", "codex")])
def test_installed_core_does_not_reach_back_into_sources(tmp_path, mode, harness):
    target = tmp_path / "local skills"
    run(["scripts/install_skills.py", "--target", target, "--harness", harness, "--mode", mode])
    installed = load(target)
    text = "master 台灣類股輪動"
    dispatch = target / "research-assistant/scripts/dispatch.py"
    options = ["--root", tmp_path, "--journal", tmp_path / "ledger", "--actor", "coordinator"]

    def invoke(*args):
        return json.loads(run([dispatch, *args, *options]))

    before = installed.bind(tmp_path, text)
    assert before["status"] == "missing"
    assert invoke("intake", text, "--deliverable", "paper")["field"]["status"] == "missing"
    assert invoke("advance")["required"] == "field"
    profile = target / ("research-" + FINANCE)
    commands = {key: shlex.split(value)[3:] for key, value in before["install"][FINANCE].items()}
    preview = json.loads(run(commands["dry_run"]))
    assert preview["mode"] == mode and preview["harness"] == harness and not profile.exists()
    if mode == "copy":
        conflict = profile.with_name(profile.name + ".save")
        profile.mkdir()
        (profile / "user.md").write_text("private")
        assert json.loads(run(commands["dry_run"], 2))["conflicts"]
        assert (profile / "user.md").read_text() == "private"
        profile.rename(conflict)
    run(commands["install"])
    run(commands["verify"])
    assert installed.refresh(tmp_path, before)["status"] == "missing"
    assert invoke("field", "profile verified")["field"]["modules"] == [FINANCE]
    if mode == "symlink":
        moved = profile.rename(tmp_path / "removed-link")
        next_step = target / "research-workspace-contract/scripts/next_step.py"
        frontier = json.loads(run([next_step, "--root", tmp_path, "--journal", tmp_path / "ledger"], 3))
        assert frontier == invoke("status")["frontier"]
        assert frontier["field"]["status"] == "changed"
        moved.rename(profile)
    survey = invoke("advance")
    assert survey["stage"] == "landscape"
    assert FINANCE in survey["field_context"]["stages"]["literature"]["discipline_checks"]
    current = installed.bind(tmp_path, text)
    assert current["status"] == "active"
    assert installed.handoff(current, "review")["module_instructions"][FINANCE] == str(profile / "SKILL.md")
    if mode == "copy":
        for path in (profile / "references/discipline.json", profile / "SKILL.md",
                     target / "research-workspace-contract/references/study-framework.json"):
            current = installed.bind(tmp_path, text)
            path.write_bytes(path.read_bytes() + b"\n")
            assert installed.refresh(tmp_path, current)["status"] == "changed"
            with pytest.raises(ValueError):
                installed.handoff(current, "method")
