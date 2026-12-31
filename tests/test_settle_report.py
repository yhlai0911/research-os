import json
from pathlib import Path
import runpy
import pytest

s = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                       "skills/primitives/research-review/scripts/settle.py"))


def test_settlement(tmp_path):
    p = tmp_path
    d = p/".trial"
    d.mkdir()
    frozen = {"a": "input"}
    (d/"input-lock").write_text(json.dumps(frozen))
    for phase in "intake survey design analysis draft critique revision handoff".split():
        ticket = d/(phase+".open")
        ticket.write_text(phase)
        (d/(phase+".json")).write_text(json.dumps({"packet": s["digest"](ticket), "files": {}}))
    files = {"main.tex": "an actual passage", "review.md": "## R1 data",
             "response.md": "## R1 open", "main.pdf": "test"}
    for name, body in files.items():
        (p/name).write_text(body)
    report = dict(reader="R", hashes={k:s["digest"](p/k) for k in files},
                  issues={}, new_issues=[])
    def run():
        return s["reconcile"](p, report, frozen, "U")
    with pytest.raises(ValueError):
        run()
    report["issues"]["R1"] = dict(decision="accepted", quote=files["main.tex"],
                                  test="read again", reason="bounded")
    assert run()["pending"] == ["R1", "section:missing-book"]
    report["reader"] = "U"
    with pytest.raises(ValueError):
        run()
    report["reader"] = "R"
    (p/"main.tex").write_text("changed version")
    with pytest.raises(ValueError):
        run()
