"""Check opt-in field composition in a checkout and both installation layouts."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "skills/primitives/research-workspace-contract"
COMPOSER = CONTRACT / "scripts/compose_study.py"
FIELDS = sorted(path.parent.name for path in (ROOT / "profiles").glob("*/catalog.yaml"))
STAGES = {"idea", "topic", "literature", "data", "design", "analysis", "writing", "review"}


def run(script, *args, code=0):
    result = subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=45,
    )
    assert result.returncode == code, result.stdout + result.stderr
    return result.stdout if code == 0 else result.stderr


def compose(*args):
    return json.loads(run(COMPOSER, *args))


def test_core_without_modules_and_multiple_evidence_routes():
    result = compose("--data", "provided", "--data", "build", "--data", "search")
    assert result["status"] == "checklist-only"
    assert not result["disciplines"] and not result["module_sha256"]
    assert set(result["stages"]) == STAGES
    assert set(result["stages"]["data"]["routes"]) == {"provided", "build", "search"}
    core = yaml.safe_load((ROOT / "skills/catalog.yaml").read_text())
    names = {row["name"] for row in core["skills"]}
    assert all(row["owner"] in names for row in result["stages"].values())


@pytest.mark.parametrize("field", FIELDS)
def test_each_track_has_checks_and_reusable_material(field):
    profile = ROOT / "profiles" / field
    catalog = yaml.safe_load((profile / "catalog.yaml").read_text())
    assert catalog["profile"] == field
    skill = profile / "skills/orchestrators" / f"research-{field}"
    assert catalog["skills"][0]["name"] == skill.name
    header = yaml.safe_load((skill / "SKILL.md").read_text().split("---", 2)[1])
    assert set(header) == {"name", "description"} and header["name"] == skill.name
    assert header["description"].strip()
    assert (skill / "assets/evidence-record.md").is_file()
    assert yaml.safe_load((skill / "agents/openai.yaml").read_text())["policy"] == {
        "allow_implicit_invocation": False
    }
    general = compose("--module", field)
    available = general["disciplines"][field]["available_tracks"]
    assert available
    for track in available:
        result = compose("--module", f"{field}:{track}", "--destination", "paper")
        selected = result["disciplines"][field]
        assert selected["role"] == "primary" and selected["track"] == track
        assert selected["topic_guidance"]["terms"] and selected["topic_guidance"]["writing"]
        for row in result["stages"].values():
            check = row["discipline_checks"][field]
            assert check["test"] and check["stop"]


@pytest.mark.parametrize(
    ("destination", "workflow", "owner"),
    [
        ("plan", "to-plan", "methodology-designer"),
        ("proposal", "to-proposal", "methodology-designer"),
        ("blueprint", "to-paper", "methodology-designer"),
        ("paper", "to-paper", "research-5-run"),
        ("note", "research-5-run", "research-5-run"),
    ],
)
def test_planning_does_not_dispatch_execution(destination, workflow, owner):
    result = compose("--destination", destination, "--stage", "analysis", "--stage", "writing")
    assert set(result["stages"]) == {"analysis", "writing"}
    assert result["stages"]["analysis"]["owner"] == owner
    assert result["stages"]["writing"]["workflow"] == workflow
    assert result["stages"]["writing"]["results_rule"]


def test_an_empirical_note_is_not_a_plan():
    args = ["--module", "finance-social-science", "--stage", "analysis"]
    assert compose(*args)["stages"]["analysis"]["check_mode"] == "unspecified"
    note = compose(*args, "--destination", "note")
    assert "negative findings" in note["stages"]["analysis"]["gate"]
    assert note["stages"]["analysis"].get("check_mode") != "prospective-only"
    assert note["status"] == "checklist-only"


def test_project_choice_is_read_only_and_ordered(tmp_path):
    context = tmp_path / "adapted.md"
    context.write_text(
        "## Mission\n- Research modules: humanities-history:archive computing-engineering:prediction\n"
    )
    original = context.read_bytes()
    result = compose("--context", context, "--stage", "writing", "--destination", "plan")
    fields = result["disciplines"]
    assert fields["humanities-history"]["practice"]["citation"].startswith("Chicago")
    assert "citation" not in fields["computing-engineering"]["practice"]
    assert fields["computing-engineering"]["role"] == "secondary"
    assert set(result["stages"]["writing"]["discipline_checks"]) == set(fields)
    assert context.read_bytes() == original and list(tmp_path.iterdir()) == [context]
    context.write_text("- Research modules: none\n")
    assert not compose("--context", context)["disciplines"]
    context.write_text("## Mission\n```\n- Research modules: example\n```\n## Prior work\n- Research modules: old\n")
    assert not compose("--context", context)["disciplines"]
    context.write_text("- Research modules: none\n- Research modules: humanities-history\n")
    assert "ambiguous" in run(COMPOSER, "--context", context, code=2)


def test_prospective_outline_replaces_results_structure():
    args = ["--module", "computing-engineering:systems", "--destination"]
    plan = compose(*args, "plan")
    paper = compose(*args, "paper")
    assert plan["stages"]["analysis"]["check_mode"] == "prospective-only"
    assert "Milestones" in plan["disciplines"]["computing-engineering"]["practice"]["structure"]
    assert "Results" in paper["disciplines"]["computing-engineering"]["practice"]["structure"]


@pytest.mark.parametrize(
    "selection",
    [
        "../broken",
        "unknown-field",
        "education-psychology:missing",
        "humanities-history:",
    ],
)
def test_invalid_selection_cannot_silently_revert_to_generic(selection):
    assert "error:" in run(COMPOSER, "--module", selection, code=2)


def test_broken_check_cannot_appear_as_accepted(tmp_path):
    name = "research-education-psychology"
    source = ROOT / "profiles/education-psychology/skills/orchestrators" / name
    copy = Path(shutil.copytree(source, tmp_path / name))
    rules = copy / "references/discipline.json"
    content = json.loads(rules.read_text())
    del content["checks"]["data"]["stop"]
    rules.write_text(json.dumps(content))
    assert "education-psychology/data" in run(
        COMPOSER, "--skills-root", tmp_path, "--module", "education-psychology", code=2
    )


def test_handoff_carries_project_selection_and_refuses_unknown_tracks(tmp_path):
    run(CONTRACT / "scripts/init_research_workspace.py", "--root", tmp_path)
    context = tmp_path / ".research/CONTEXT.md"
    base = context.read_text()
    preflight = ROOT / "skills/primitives/research-assistant/scripts/prepare_workflow_handoff.py"
    args = ["--project", tmp_path, "--workflow", "to-plan", "--local-writes"]
    context.write_text(base.replace("Unresolved.", "- Research modules: humanities-history:archive", 1))
    result = json.loads(run(preflight, *args))
    assert result["action"] == "delegate" and not result["executed"]
    field = result["study"]["disciplines"]["humanities-history"]
    assert field["track"] == "archive" and "schedule" in field["practice"]["structure"]
    context.write_text(base.replace("Unresolved.", "- Research modules: humanities-history:bad", 1))
    failed = subprocess.run([sys.executable, str(preflight), *args], capture_output=True,
                            text=True, check=False)
    assert failed.returncode == 2
    assert json.loads(failed.stdout)["reason"] == "study_module_unavailable"


@pytest.mark.parametrize("harness", ["codex", "claude-code"])
def test_all_fields_install_together_and_compose(tmp_path, harness):
    target = tmp_path / "flat"
    args = ["--target", target, "--harness", harness]
    install = ROOT / "scripts/install_skills.py"
    verify = ROOT / "scripts/verify_install.py"
    run(install, *args)
    composer = target / "research-workspace-contract/scripts/compose_study.py"
    assert "module unavailable" in run(composer, "--module", FIELDS[0], code=2)
    selection = []
    for field in FIELDS:
        run(install, *args, "--profile", field)
        assert "INSTALL OK" in run(verify, *args, "--profile", field)
        selection.extend(["--module", field])
    assert "INSTALL OK: 44 skills" in run(verify, *args)
    assert json.loads(run(composer, *selection)) == compose(*selection)
    assert len(list(target.glob(".research-os*install.json"))) == 1 + len(FIELDS)
