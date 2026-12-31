import runpy
import json
from pathlib import Path
import pytest

root = Path(__file__).resolve().parents[1]/"skills/primitives"
flow = runpy.run_path(str(root/"research-assistant/scripts/commission_flow.py"))


def test_unseen_table(tmp_path):
    row = dict(source="a", role="nearest", access="abstract", quote="method",
               locator="p1", attempt="repository", finding="x", difference="y", reversal="z")
    (tmp_path/"a").write_text("method equation and table")
    (tmp_path/"b").write_text("another method")
    rows = [row, dict(row, source="b", role="context")]
    assert flow["evidence"](tmp_path, rows) == ["novelty:a"]
    row.update(access="full", equation="equation", table="unseen")
    assert flow["evidence"](tmp_path, rows) == ["novelty:a"]
    row.update(table="table")
    assert not flow["evidence"](tmp_path, rows)
    row.update(source="../a")
    with pytest.raises(ValueError):
        flow["evidence"](tmp_path, rows)


def test_inheritance(tmp_path):
    inherit = runpy.run_path(str(root/"research-review/scripts/settle.py"))["inherit"]
    (tmp_path/"revision-book").mkdir()
    assert inherit(tmp_path, {"new_issues":["clock"]}) == ["new:clock", "section:missing-review"]


def test_reopen(tmp_path):
    reports = tmp_path/"reviews"
    reports.mkdir()
    paper = tmp_path/"main.tex"
    paper.write_text("changed")
    row = dict(decision="open", reason="missing")
    def record(i):
        (reports/str(i)).with_suffix(".json").write_text(json.dumps(dict(reader="r", issues={"x":row})))
    record(1)
    row.update(decision="accepted", quote="changed", manuscript=flow["digest"](paper))
    record(2)
    assert not flow["objections"](tmp_path, paper)
    paper.write_text("changed again")
    assert flow["objections"](tmp_path, paper) == ["review:r:x"]


def test_natural_route(tmp_path):
    for name in flow["CORE"] + ["field"]:
        folder = tmp_path/name
        (folder/"references").mkdir(parents=True)
        (folder/"SKILL.md").write_text(name)
    (tmp_path/"research-writing/references/argument-revision.md").write_text("revise")
    (folder/"references/application.json").write_text('{"cues":["VECM"]}')
    assert "field" in flow["route"](tmp_path, "vecm")["skills"]
    assert "field" not in flow["route"](tmp_path, "poetry")["skills"]
