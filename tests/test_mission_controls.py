"""Structural route cases. These are not host-trigger or academic-merit tests."""
import csv
import hashlib
import json
from pathlib import Path
import runpy
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "skills/primitives"
C = P / "research-workspace-contract/scripts"
M = runpy.run_path(str(P / "research-assistant/scripts/mission.py"))
N = runpy.run_path(str(C / "next_step.py"))["next_step"]
RULES = M["RULES"]


def test_catalog_coverage():
    rows = list(csv.DictReader((P / "research-assistant/assets/signals.tsv").read_text().splitlines(),
                               delimiter="\t"))
    catalog = [ROOT / "skills/catalog.yaml", *ROOT.glob("profiles/*/catalog.yaml")]
    expected = {s["name"]: s.get("invocation", "user") for f in catalog
                for s in yaml.safe_load(f.read_text())["skills"]}
    assert len(rows) == len(expected) == len(RULES)
    assert {r["skill"]: r["selection"] for r in rows} == expected
    assert all(all(v.strip() for v in r.values()) for r in rows)


@pytest.mark.parametrize("need", sorted(RULES))
@pytest.mark.parametrize("case", ["explicit", "guided", "implicit", "excluded", "declined", "missing"])
def test_selection_contract(need, case):
    r = RULES[need]
    mode = case if case in ("explicit", "guided", "implicit") else (
        "guided" if case == "declined" else "explicit")
    result = M["route"](need, mode, case != "missing", case in ("declined", "excluded"))
    expected = "inspect"
    if case in ("excluded", "declined"):
        expected = "exclude"
    elif case == "missing":
        expected = "prerequisite"
    elif mode != "explicit" and r["selection"] == "user":
        if mode == "implicit" or r["skill"] not in M["WORKFLOWS"]:
            expected = "explicit-only"
    assert result["action"] == expected and result["skill"] == r["skill"]
    assert not result["authorization_granted"] and not result["executed"]


def test_handoff_requires_destination_specific_paths(tmp_path):
    runpy.run_path(str(C / "init_research_workspace.py"))["receipt"](tmp_path, False, False)
    path = tmp_path / ".research/config.yaml"
    conf = yaml.safe_load(path.read_text())
    del conf["canonical"]["papers"]
    path.write_text(yaml.safe_dump(conf))
    preflight = runpy.run_path(str(P / "research-assistant/scripts/prepare_workflow_handoff.py"))["prepare"]
    assert preflight(tmp_path, "to-paper", local_writes=True)["action"] == "blocked"
    assert preflight(tmp_path, "research-1-grill", local_writes=True)["action"] == "delegate"


def test_rejected_receipt_and_changed_source(tmp_path):
    r = dict(destination="paper", paper_goal="master", goal_source="turn1",
             interest="prices", use_or_stage="idea", checks={}, dataset_sha256="old")
    for k in ("direction", "scan", "topic"):
        r[k] = dict(basis=N(r)["basis"], by="user", source="turn2", choice="x", literature="l", data="d")
    for k in ("literature", "evidence", "design"):
        r["checks"][k] = dict(basis=N(r)["basis"], status="checked", receipt="missing")
    assert N(r, tmp_path)["action"] == "reconcile"
    r["checks"]["design"]["verdict"] = "reject"
    assert N(r)["action"] == "reconcile" and N(r)["stage"] == "design"
    r["dataset_sha256"] = "new"
    assert N(r)["stage"] == "evidence"
    r["module"] = "history"
    assert N(r)["stage"] == "direction"


def test_trace_binding(tmp_path):
    source = P / "research-assistant/SKILL.md"
    target = tmp_path / "result.txt"
    target.write_text("v1")
    row = dict(id="1", need="guide", mode="guided", skill="research-assistant", state="executed",
               actor="guide", why="question", input="A", handoff="review", operation="read",
               interface="followthrough", output=target.name, output_sha256=M["digest"](target),
               instruction_sha256=M["digest"](source))
    assert M["audit"](tmp_path, [row])["next"] == "readback"
    target.write_text("v2")
    assert M["audit"](tmp_path, [row])["next"] == "reconcile"
    with pytest.raises(ValueError):
        M["audit"](tmp_path, [row, row])
    with pytest.raises(ValueError):
        M["audit"](tmp_path, [dict(row, interface="native")])


def test_anchors_are_not_merit(tmp_path):
    panel = runpy.run_path(str(P / "research-review/scripts/check_review.py"))
    text = tmp_path / "brief.md"
    text.write_text("sample text")
    record = tmp_path / "r.json"
    row = dict(target_sha256=panel["digest"](text), reviewer="reader",
               axes={k: dict(verdict="pass", page=1, locator="source", quote="sample",
                             evidence=k, challenge="why", consequence="impact") for k in panel["AXES"]})
    def inspect():
        record.write_text(json.dumps(row))
        return panel["check"](text, "author", [record], require_evidence=True)
    assert inspect()["quotes_checked"] and not inspect()["merit_verified"]
    axis = row["axes"]["measurement"]
    for field, bad in (("page", 999), ("quote", "fabricated"), ("evidence", "theory")):
        saved = axis[field]
        axis[field] = bad
        with pytest.raises(ValueError):
            inspect()
        axis[field] = saved


def test_empty_screen():
    cover = runpy.run_path(str(P / "literature-landscape/scripts/check_coverage.py"))["check"]
    rows = [dict(date="2025-01-01", kind=k, seed=s, query="alternative", source="db",
                 locator="entry", status="checked", new=[], reason="empty", screened=0)
            for k, s in [("backward","a"), ("forward","a"), ("reformulated","")]]
    report = cover(dict(initial_query="q", scope="scope", seeds=["a"], passes=rows))
    assert report["empty_search"] and not report["bounded_saturation"]


def test_price_bases_repeats_and_coverage(tmp_path):
    audit = runpy.run_path(str(P / "data-feasibility/scripts/audit_series.py"))["audit"]
    src, ref = tmp_path / "series.csv", tmp_path / "official.csv"
    header = "date,series,value,basis\n"
    src.write_text(header+"2025-05-02,A,1,price\n2025-05-03,A,1,price\n")
    ref.write_text(header+"2025-05-02,A,2,price\n")
    r = audit(src,ref)
    assert r["checked"] == r["unchecked"] == 1 and r["repeated_snapshots"] and r["discrepancies"]
    ref.write_text(header+"2025-05-02,A,2,total\n")
    with pytest.raises(ValueError):
        audit(src,ref)


def test_track_obligations(tmp_path):
    from argparse import Namespace
    composer = runpy.run_path(str(C / "compose_study.py"))
    context = tmp_path / "context.md"
    tests = set()
    for key in ["time-series", "panel", "interview"]:
        context.write_text("## Mission\n  - 研究模組： finance-social-science:"+key)
        result = composer["compose"](json.loads(composer["FRAMEWORK"].read_text()),
                                    Namespace(context=context, skills_root=None, stage=["review"],
                                              destination="paper"))
        check = result["stages"]["review"]["discipline_checks"]["finance-social-science"]
        assert check["track"] == key and check["return_if"]
        tests.add(check["test"])
    assert len(tests) == 3
