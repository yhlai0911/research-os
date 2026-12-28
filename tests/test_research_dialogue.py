import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1] / "skills/primitives"
CONTRACT = ROOT / "research-workspace-contract/scripts"
REVIEW = ROOT / "research-review/scripts/score_review.py"
DEPTH = ROOT / "research-writing/scripts/check_depth.py"
step = runpy.run_path(str(CONTRACT / "next_step.py"))["next_step"]


def run(script, *args, code=0):
    p = subprocess.run([sys.executable, script, *args], text=True, capture_output=True)
    assert p.returncode == code, p.stderr + p.stdout
    if code != 2:
        return json.loads(p.stdout)


def test_one_question():
    result = run(CONTRACT / "next_step.py", code=3)
    assert result["prompt"] == "你現在想寫研究計畫書，還是學術論文？"
    assert step({"destination": "plan"})["stage"] == "use_or_stage"
    paper = {"destination": "paper", "use_or_stage": "idea"}
    assert step(paper)["stage"] == "paper_goal"
    assert step(dict(paper, paper_goal="undecided", goal_source="turn 1"))["stage"] == "interest"


def choice(r, value):
    return dict(basis=step(r)["basis"], by="user", choice=value, source="turn 2")


@pytest.mark.parametrize("dest,branch", [("plan", ["feasibility"]), ("paper", ["analysis"]),
                                         ("proposal", ["feasibility", "call"])])
def test_resume(dest, branch):
    r = dict(destination=dest, use_or_stage="advisor", interest="learning", checks={})
    if dest == "paper":
        r.update(paper_goal="article", goal_source="turn 1")
    assert step(r)["stage"] == "direction"
    r["direction"] = choice(r, "vocabulary")
    assert step(r)["action"] == "research"
    r["scan"] = dict(basis=step(r)["basis"], literature="study 1", data="new cohort")
    assert step(r)["stage"] == "topic"
    r["topic"] = choice(r, "retention")
    r["topic"]["by"] = "silence"
    with pytest.raises(ValueError):
        step(r)
    r["topic"]["by"] = "delegated"
    for key in ["literature", "evidence", "design", *branch, "writing", "review"]:
        result = step(r)
        assert result["stage"] == key and result["action"] == "verify"
        row = {"basis": result["basis"]}
        if key == "evidence":
            r["checks"][key] = dict(row, status="repair", task="check repository")
            assert step(r)["action"] == "repair"
            r["checks"][key] = dict(row, status="waiting", question="Use the cohort?",
                                    why="membership", resume="reconcile rights")
            assert step(r)["action"] == "ask" and step(r)["stage"] == "evidence"
            row["resolved_question"] = "Use the cohort?"
            r["checks"][key] = dict(row, status="checked", receipt="rights")
            with pytest.raises(ValueError):
                step(r)
            row["answer_source"] = "turn 5"
        if dest == "paper" and key == "writing":
            row["depth"] = dict(coverage="mapped", open=[], goal="article",
                                target_sha256="a"*64, ledger_sha256="b"*64)
        if dest == "paper" and key == "review":
            row.update(target_sha256="a"*64, ledger_sha256="b"*64,
                       synthesis="Section 4 limits the claim to this cohort.")
        r["checks"][key] = dict(row, status="checked", receipt="checked " + key)
    assert step(r)["stage"] == "readback" and not step(r)["execution_authorized"]
    r["topic"]["choice"] = "attention"
    assert step(r)["stage"] == "literature" and step(r)["action"] == "reconcile"
    r["constraints"] = ["new population"]
    assert step(r)["stage"] == "direction"


@pytest.mark.parametrize("kind", ["paper", "plan"])
def test_advice_does_not_block(tmp_path, kind):
    source, form = tmp_path / "main.tex", tmp_path / "form.json"
    source.write_text("draft")
    data = run(REVIEW, kind, source)
    rows = data["ratings"]
    for row in rows.values():
        row.update(status="rated", level=2, location="§1", evidence="missing rival", advice="test it")
    rows["evidence"].update(status="unassessed", level=None)
    if kind == "plan":
        rows["record"].update(status="not_applicable", level=None)
    form.write_text(json.dumps(data))
    result = run(REVIEW, kind, source, form)
    assert result["unassessed"] == ["evidence"] and result["advisory_only"]
    assert "question" in result["below_target"] and "record" not in result["below_target"]
    assert not run(REVIEW, kind, source, form, "--target", "2")["below_target"]
    for bad in [False, 5, 1.5]:
        rows["question"]["level"] = bad
        form.write_text(json.dumps(data))
        run(REVIEW, kind, source, form, code=2)
    rows["question"]["level"] = 1
    form.write_text(json.dumps(data))
    source.write_text("different")
    run(REVIEW, kind, source, form, code=2)
    source.write_text("draft")
    del rows["question"]
    form.write_text(json.dumps(data))
    run(REVIEW, kind, source, form, code=2)


def test_depth_and_reference(tmp_path):
    main, form = tmp_path / "main.tex", tmp_path / "review.json"
    keys = sorted(runpy.run_path(str(DEPTH))["FUNCTIONS"])
    main.write_text("\\begin{document}\n" + "\n\n".join(
        f"Statement for {k}.\n\nEvidence for {k}." for k in keys) + "\n\\end{document}")
    sections = {k: dict(status="complete", assessment="read", evidence="§2", chapter=k,
                        anchor=f"Statement for {k}.", development=f"Evidence for {k}.",
                        objection="Missing comparator", response="See Table 3") for k in keys}
    data = dict(genre="article", goal="article", goal_source="turn 1",
                target_sha256=hashlib.sha256(main.read_bytes()).hexdigest(),
                sections=sections)
    def check(code):
        form.write_text(json.dumps(data))
        return run(DEPTH, main, form, code=code)
    assert len(check(0)["locations"]) == 7
    sections["design"]["status"] = "partial"
    assert check(3)["open"] == ["design"]
    sections["design"].update(status="complete", anchor=sections["literature"]["anchor"])
    assert check(3)["open"] == ["design"]
    sections["design"]["anchor"] = "Statement for design."
    main.write_text("other")
    check(2)
    form.write_text('{"genre":1,"genre":2}')
    run(DEPTH, main, form, code=2)
    args = ["--module", "education-psychology", "--destination", "paper", "--style-guide", main]
    row = run(CONTRACT / "compose_study.py", *args)["stages"]["writing"]
    assert "manuscript" not in row
    assert row["style_guide"]["sha256"] == hashlib.sha256(main.read_bytes()).hexdigest()
    assert not row["style_guide"]["compliance_verified"]
