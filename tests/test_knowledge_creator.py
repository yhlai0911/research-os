"""Author interviews and application checks in a checkout and a clean installation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ENTRY = Path("research-knowledge-creator/scripts/creator.py")
CREATOR = ROOT / "skills/primitives" / ENTRY
DEMO = ROOT / "examples/applications/transport-planning/skills/orchestrators/research-transport-planning"
PROMPTS = ("--include", "GTFS service calendar", "--include", "公共運輸可及性研究",
           "--exclude", "Investigate mode preferences")
ANSWERS = {
    "scope": "Measure opportunities reachable by scheduled public transport.",
    "kind": "domain",
    "include": "Audit transit access.",
    "exclude": "Estimate realized transit reliability.",
    "source": "https://gtfs.org/documentation/schedule/reference/",
    "convention": "State the service date, time zone, transfer penalties and catchment.",
    "stop": "A service date rolls over at calendar midnight.",
    "retest": "Replay a late connection using the archived service calendar, exceptions and minimum transfer time.",
    "rights": "private",
}


def run(script, *args, code=0):
    result = subprocess.run([sys.executable, str(script), *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == code, (result.stdout, result.stderr)
    return json.loads(result.stdout) if result.stdout else result.stderr


def interview(script, state):
    result = run(script, "next", state)
    for key, value in ANSWERS.items():
        assert result["question"]["field"] == key
        result = run(script, "answer", state, key, value)
    assert result == {"status": "ready-to-author", "kind": "domain", "use": "private"}


def test_model_selected_in_core():
    catalog = yaml.safe_load((ROOT / "skills/catalog.yaml").read_text(encoding="utf-8"))
    entry = next(s for s in catalog["skills"] if s["name"] == ENTRY.parts[0])
    assert entry["invocation"] == "model" and entry["bucket"] == "primitives"
    assert "建立領域應用" in entry["description"]


def test_resumes_one_gap_never_reasks_known_answers_or_writes_early(tmp_path):
    state = tmp_path / "private.json"
    assert run(CREATOR, "answer", state, "kind", "method")["question"]["field"] == "scope"
    assert run(CREATOR, "answer", state, "scope", "跨領域的重複訪談方法")["question"]["field"] == "include"
    assert run(CREATOR, "next", state)["question"]["field"] == "include"
    draft = tmp_path / "research-interviews"
    result = run(CREATOR, "scaffold", state, draft, "--cue", "重複訪談", code=2)
    assert result["status"] == "needs-author" and result["question"]["field"] == "include"
    assert not draft.exists()
    assert not state.stat().st_mode & 0o077


@pytest.mark.parametrize(("field", "value"), [
    ("scope", "不知道"), ("stop", "  "), ("source", "https://bob:pass@example.org"),
    ("source", "file:///private"), ("rights", "yes"), ("terms", "share freely"),
])
def test_reject_bad_inputs_without_saving(tmp_path, field, value):
    state = tmp_path / "private.json"
    run(CREATOR, "answer", state, field, value, code=2)
    assert not state.exists()


def test_unrelated_file_and_symlink_preserved(tmp_path):
    state = tmp_path / "notes"
    state.write_text('{"answers": {}}', encoding="utf-8")
    link = tmp_path / "alias"
    link.symlink_to(state)
    for path in (state, link):
        run(CREATOR, "answer", path, "kind", "method", code=2)
    assert state.read_text() == '{"answers": {}}' and link.is_symlink()


def test_unknown_rights_and_missing_terms_are_blocking_and_changes_reopen(tmp_path):
    state = tmp_path / "private.json"
    interview(CREATOR, state)
    run(CREATOR, "answer", state, "rights", "unknown")
    for command in (("check", state, DEMO), ("scaffold", state, DEMO, "--cue", "GTFS")):
        assert run(CREATOR, *command, code=2)["question"]["field"] == "rights"
    assert run(CREATOR, "answer", state, "rights", "share")["question"]["field"] == "terms"
    assert run(CREATOR, "check", state, DEMO, *PROMPTS, code=2)["question"]["field"] == "terms"
    draft = shutil.copytree(DEMO, tmp_path / DEMO.name)
    run(CREATOR, "answer", state, "terms", "Demo contribution under CC BY 4.0")
    assert "reuse terms" in run(CREATOR, "check", state, draft, *PROMPTS, code=2)
    with (draft / "SKILL.md").open("a", encoding="utf-8") as f:
        f.write("\nDemo contribution under CC BY 4.0\n")
    result = run(CREATOR, "check", state, draft, *PROMPTS)
    assert result["use"] == "share" and result["publication_authorized"] is False
    result = run(CREATOR, "answer", state, "scope", "Changed evidence base")
    assert result["question"]["field"] == "rights"
    assert "terms" not in json.loads(state.read_text())["answers"]


@pytest.mark.parametrize("harness", ["codex", "claude-code"])
def test_clean_install_scaffolds_and_replays_contract_in_new_directory(tmp_path, harness):
    target = tmp_path / "skills"
    run(ROOT / "scripts/install_skills.py", "--target", target, "--harness", harness)
    creator = target / ENTRY
    state = tmp_path / "private.json"
    interview(creator, state)
    draft = tmp_path / DEMO.name
    draft.mkdir()
    shutil.copy(DEMO / "SKILL.md", draft)
    shutil.copytree(DEMO / "agents", draft / "agents")
    assert "exclude" in run(creator, "scaffold", state, draft, "--cue", "transit", code=2)
    assert not (draft / "references").exists()
    assert run(creator, "scaffold", state, draft, "--cue", "transit access")["status"] == "draft"
    assert "overwrite" in run(creator, "scaffold", state, draft, "--cue", "transit access", code=2)
    assert "unfinished" in run(creator, "check", state, draft, *PROMPTS, code=2)
    shutil.copytree(DEMO, draft, dirs_exist_ok=True)
    result = run(creator, "check", state, draft, *PROMPTS)
    assert result["status"] == "local-checks-passed"
    assert (result["positives"], result["negatives"], result["use"]) == (3, 2, "private")
    assert "include" in run(creator, "check", state, draft, *PROMPTS, "--include", "registration", code=2)
    assert "exclude" in run(creator, "check", state, draft, *PROMPTS, "--exclude", "GTFS", code=2)
    checks = draft / "assets/professional-checks.json"
    spec = json.loads(checks.read_text())
    spec["criteria"][0]["stages"] = ["idea"]
    checks.write_text(json.dumps(spec), encoding="utf-8")
    assert "same stage" in run(creator, "check", state, draft, *PROMPTS, code=2)
    assert not list(draft.rglob("private.json"))
