import json
import importlib.util
from pathlib import Path
import pytest
from test_continuity import d

spec = importlib.util.spec_from_file_location("paired", Path(d.scholarship.__file__).with_name("paired.py"))
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


def test_survey_and_trace():
    rows = [dict(role=r, citation="book", url="url", access="abstract", location="p1",
                 finding="direction", design="comparison", difference="units", consequence="narrow")
            for r in ("nearest", "challenge", "original")]
    assert trial.check_sources(rows) == "limited"
    rows[0]["access"] = "full"
    assert trial.check_sources(rows) == "compare"
    with pytest.raises(ValueError):
        trial.check_sources(rows[:-1])
    entry = dict(instruction="compare", alternative="omit", test="change units",
                 result="unchanged", passage="retained", effect="confirmed")
    trial.impact({"a":entry}, {"a":"compare now"}, "retained")
    with pytest.raises(ValueError):
        trial.impact({"a":entry}, {"a":"compare now"}, "removed")
    with pytest.raises(ValueError):
        trial.impact({}, {"a":"compare now"}, "retained")


def test_stale_draft(tmp_path):
    row = dict(file="old.tex", quote="A retained passage.", objection="challenge",
               retest="replicated", consequence="unchanged", decision="supported")
    sheet = tmp_path / "a.scholarship.json"
    for name in ("old.tex","main.tex"):
        (tmp_path / name).write_text(row["quote"])
    def run():
        sheet.write_text(json.dumps({"key":row}))
        return d.scholarship.verify(tmp_path, {"scholarship":{"phase":"draft","checks":{"key":{}}}},
                                    {sheet.name, "old.tex", "main.tex"}, {"source":"main.tex"})
    with pytest.raises(ValueError, match="current"):
        run()
    row["file"] = "main.tex"
    assert run()
    row["withdrawn"] = "original"
    with pytest.raises(ValueError, match="withdrawn"):
        run()


def test_exposure_does_not_credit_undisplayed_packet(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(d.scholarship.__file__).parent))
    import exposure
    rule = "Compare the original evidence.\nReturn the inference."
    partial = exposure.coverage(rule, [(2, rule.splitlines()[0])])
    full = exposure.coverage(rule, [(3, json.dumps(rule))])
    a = {"skills/write":partial}
    b = {"skills/write":full, "applications/app":full}
    assert not exposure.compare(a,b,["app"])["comparable_output"]
    a["skills/write"] = full
    assert exposure.compare(a,b,["app"])["comparable_output"]
    with pytest.raises(ValueError):
        exposure.compare(a,b,["other"])


def test_no_winner_on_failed_calibration_or_return():
    import runpy
    module = runpy.run_path(str(Path(d.scholarship.__file__).parents[2] /
                                "research-review/scripts/discriminate.py"))
    key = dict(zip("abcd", "1234"))
    paper = {k:dict(score=3, quote="sample", reason="trace", repair="verify")
             for k in module["AXES"]}
    reports = [dict(reader=x, order=list(x), calibration=key, preference="B",
                    contrast="contrast", papers={c:dict(paper, returns=[]) for c in x})
               for x in ("AB","BA")]
    def check():
        return module["compare"](key, reports, dict(A="sample", B="sample"))
    assert check()["preference"] == "B"
    reports[0]["calibration"] = {}
    assert check()["preference"] is None
    reports[0]["calibration"] = key
    reports[1]["papers"]["B"]["returns"].append("unsupported")
    assert check()["preference"] is None
    paper["method"]["score"] = 4
    with pytest.raises(ValueError, match="reconstruction"):
        check()
