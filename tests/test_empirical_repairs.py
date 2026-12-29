"""Measured warnings are evidence requests, independent of grades and direction."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/orchestrators/research-5-run/scripts/check_empirical.py"
tools = runpy.run_path(str(SCRIPT))
check, repair, review = (tools[k] for k in ("check", "repair", "review"))


def write(path, content):
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def attached(*paths):
    return {p.name: digest(p) for p in paths}


def read(path):
    return json.loads(path.read_text("utf-8"))


def specimen(root):
    write(root / "scores.csv", "k,e,group,diff\n1,1,A,-4\n2,1,A,1\n3,0,B,1\n4,0,C,1\n")
    write(root / "fits.csv", "t,ok,a,b\none,1,.35,.55\ntwo,true,.51,.39\nthree,false,,\n")
    return dict(
        kind="estimation", claim_id="WP-v1-e9f42a13-a1", rationale="screen the primary estimation",
        fits=dict(file="fits.csv", key="t", converged="ok", bounds=[dict(columns=["a", "b"], max=.9)]),
        observations=dict(file="scores.csv", key="k", event="e", min_events=3,
                          min_n=6, cluster="group", max_share=.7, effect="diff"),
    )


def receipt(root, spec):
    write(root / "extra.txt", "extra output, no direct link")
    write(root / "risk-diagnostics.json", spec)
    outputs = [dict(path=str(p), sha256=digest(p)) for p in root.iterdir()
               if p.name != "execution.json" and p.is_file()]
    return write(root / "execution.json",
                 dict(status="complete", domain_verdict="continue", owner="A",
                      claim_id="WP-v1-e9f42a13-a1", outputs=outputs))


def site(name, line, quote):
    return dict(file=name, line=line, excerpt=quote)


def test_screen_reads_all_keys_and_only_carries_direct_artifacts(tmp_path):
    out = check(tmp_path, receipt(tmp_path, specimen(tmp_path)))
    issues = {r["id"].split(":")[-1] for r in out["issues"]}
    assert issues == {"boundary-1", "convergence", "events", "sample", "concentration", "influence"}
    assert {r["owner"] for r in out["issues"]} == {"methodology-designer"}
    assert all(r["id"].startswith(out["claim_id"] + ":") for r in out["issues"])
    assert out["summary"]["observations"]["examples"] == ["1"]
    assert out["summary"]["observations"]["mean"] == -.25
    assert out["summary"]["fits"]["bounds"][0]["hits"] == 2
    assert set(out["files"]) == {"fits.csv", "scores.csv", "risk-diagnostics.json"}
    assert out["merit_verified"] is False


def test_clean_inputs_do_not_flag_negative_effects_or_unrelated_methods(tmp_path):
    spec = specimen(tmp_path)
    write(tmp_path / "scores.csv", "k,e,group,diff\n1,0,A,-2\n2,0,A,-1\n3,1,B,-3\n4,1,C,-2\n")
    write(tmp_path / "fits.csv", "t,ok,a,b\none,True,.3,.4\ntwo,1,.4,.38\n")
    spec["observations"].update(min_n=4, min_events=2)
    assert not check(tmp_path, receipt(tmp_path, spec))["issues"]
    spec["fits"] = {"reason": "closed-form contrast of observed means"}
    spec["observations"] = dict(file="scores.csv", key="k", min_n=4, effect="diff",
                                event_exemption="continuous outcome", cluster_exemption="no grouping")
    assert not check(tmp_path, receipt(tmp_path, spec))["issues"]
    del spec["observations"]["event_exemption"]
    with pytest.raises(ValueError, match="event"):
        check(tmp_path, receipt(tmp_path, spec))


@pytest.mark.parametrize("bad", ["duplicate", "absent", "nan", "convergence", "ragged", "outside",
                                 "missing", "bounds", "stale", "wrong-id", "failed", "empty"])
def test_bad_diagnosis_never_becomes_a_clean_result(tmp_path, bad):
    spec = specimen(tmp_path)
    if bad == "duplicate":
        write(tmp_path / "scores.csv", "k,e,group,diff\n1,0,A,-2\n1,0,A,-1\n")
    if bad == "absent":
        del spec["fits"]
    if bad == "nan":
        write(tmp_path / "fits.csv", "t,ok,a,b\none,1,NaN,.4\n")
    if bad == "convergence":
        write(tmp_path / "fits.csv", "t,ok,a,b\none,probably,.3,.4\n")
    if bad == "ragged":
        write(tmp_path / "fits.csv", "t,ok,a,b\none,1,.3,.4,z\n")
    if bad == "outside":
        spec["observations"]["file"] = str(SCRIPT)
    if bad == "missing":
        spec["observations"]["file"] = "not-here.csv"
    if bad == "bounds":
        spec["fits"]["bounds"][0]["max"] = True
    if bad == "wrong-id":
        spec["claim_id"] = "other"
    if bad == "empty":
        write(tmp_path / "fits.csv", "t,ok,a,b\n")
    target = receipt(tmp_path, spec)
    if bad == "stale":
        write(tmp_path / "fits.csv", "different")
    if bad == "failed":
        write(target, dict(read(target), domain_verdict="kill"))
    with pytest.raises(ValueError):
        check(tmp_path, target)


def test_no_financial_metrics_for_non_estimation(tmp_path):
    write(tmp_path / "coding.md", "Translated interviews\nDirectional inconsistency\n")
    spec = dict(kind="non-estimation", claim_id="WP-v1-e9f42a13-a1",
                rationale="coding transcripts", basis=site("coding.md", 1, "interviews"))
    assert not check(tmp_path, receipt(tmp_path, spec))["issues"]
    spec["concerns"] = [dict(finding="translation mismatch", evidence=site("coding.md", 2, "inconsistency"))]
    out = check(tmp_path, receipt(tmp_path, spec))
    assert len(out["issues"]) == 1
    spec["basis"]["line"] = 2
    with pytest.raises(ValueError, match="evidence missing"):
        check(tmp_path, receipt(tmp_path, spec))


def exercise(root):
    target = receipt(root, specimen(root))
    measured = check(root, target)
    source = write(root / "countercheck.md", "Fewer events remain\nRefit required after failures\n")
    answers = []
    for issue in measured["issues"]:
        row = dict(id=issue["id"], action="limit", claim="No positive inference",
                   reason="insufficient support", evidence=site(source.name, 1, "Fewer events"))
        if issue["id"].endswith("convergence"):
            row.update(action="withdraw", evidence=site(source.name, 2, "Refit required"))
        if issue["id"].endswith("influence"):
            row.update(action="recheck", post_hoc=True, procedure="drop case",
                       comparison="effective sample decreases", evidence=site(source.name, 1, "events"))
        answers.append(row)
    response = write(root / "result-repair.json", dict(owner="M", preserve_primary=True,
                     receipt_sha256=digest(target), decisions=answers))
    return measured, source, response


def test_independent_evidence_and_recheck_rejection(tmp_path):
    measured, source, response = exercise(tmp_path)
    repaired = repair(tmp_path, measured, attached(response, source), "M")
    assert repaired["requires_review"]
    report = write(tmp_path / "reader.txt", "Same warnings on independently computed sample.\n")
    rows = [dict(id=r["id"], decision="accept-limit", finding="declined overclaim",
                 evidence=site(report.name, 1, "independently computed")) for r in repaired["decisions"]]
    data = dict(reviewer="V", repair_sha256=digest(response), decisions=rows)
    panel = write(tmp_path / "result-repair-review.json", data)
    assessment = review(tmp_path, repaired, attached(panel, report), ["V"])
    assert assessment["verdict"] == "pass" and assessment["restricted"]
    assert len(assessment["decisions"]) == len(measured["issues"])
    rows[0]["decision"] = "revise"
    write(panel, data)
    out = review(tmp_path, repaired, attached(panel, report), ["V"])
    assert out["verdict"] == "revise" and out["open"] == [rows[0]["id"]]
    rows[0]["decision"] = "accept-check"
    with pytest.raises(ValueError, match="upgraded"):
        review(tmp_path, repaired, attached(write(panel, data), report), ["V"])
    rows[0]["decision"] = "accept-limit"
    for name in ("M", "a", "other"):
        data["reviewer"] = name
        with pytest.raises(ValueError, match="independent"):
            review(tmp_path, repaired, attached(write(panel, data), report), [name if name != "other" else "V"])
    data["reviewer"] = "V"
    write(source, "overwritten")
    with pytest.raises(ValueError, match="stale"):
        review(tmp_path, repaired, attached(write(panel, data), report), ["V"])


@pytest.mark.parametrize("defect", ["omitted", "duplicate", "wrong-owner", "upgrade", "posthoc",
                                    "stale", "old-claim", "empty", "unbound", "bad-excerpt"])
def test_no_unverified_repair(tmp_path, defect):
    measured, source, response = exercise(tmp_path)
    data = read(response)
    rows = data["decisions"]
    if defect == "omitted":
        rows.pop()
    if defect == "duplicate":
        rows.append(rows[0])
    if defect == "wrong-owner":
        data["owner"] = "reader"
    if defect == "upgrade":
        data["preserve_primary"] = False
    if defect == "posthoc":
        next(x for x in rows if x["action"] == "recheck")["post_hoc"] = False
    if defect == "stale":
        write(tmp_path / "scores.csv", "updated")
    if defect == "old-claim":
        data["receipt_sha256"] = "wrong"
    if defect == "empty":
        rows[0]["claim"] = "   "
    if defect == "unbound":
        rows[0]["evidence"]["file"] = "scores.csv"
    if defect == "bad-excerpt":
        rows[0]["evidence"]["excerpt"] = "unobserved"
    with pytest.raises(ValueError):
        repair(tmp_path, measured, attached(write(response, data), source), "M")


def test_portable_cli_identical_to_dispatch(tmp_path):
    measured, source, response = exercise(tmp_path)
    reported = repair(tmp_path, measured, attached(response, source), "M")
    result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(tmp_path),
                            "--receipt", "execution.json", "--repair", response.name,
                            "--actor", "M"], text=True, capture_output=True, check=True)
    assert reported == json.loads(result.stdout)


def test_repair_is_routed_before_support_and_reopens_on_stale_files(tmp_path):
    from test_continuity import d

    diag, source, response = exercise(tmp_path)
    pkg = dict(package_id="W1", source="package.md", blocked_by=[], requires_support={})
    successor = dict(package_id="W2", source="second.md", blocked_by=["W1"],
                     requires_support={"W1": ["H1"]})
    agenda = [pkg, successor]
    plan = dict(seq=1, need="packages", status="finish", depends=[], result=dict(packages=agenda))
    run = dict(seq=2, need="execute", status="finish", depends=[1], package=pkg, actor="A",
               result=dict(execution=dict(eligible=True, execution_receipt="execution.json",
                                          diagnostics=diag, hypothesis_outcomes={"H1": "supported"})))
    tasks = {1: plan, 2: run}

    def next_step(*stale):
        return d.continuation.empirical(tasks, list(tasks.values()), None, stale)

    measured = next_step()
    assert measured["required"] == "empirical-repair" and measured["owner"] == "A"
    assert measured["issues"] == diag["issues"] and measured["repair_for"] == 2
    write(response, dict(read(response), owner="A"))
    files = attached(source, response)
    task = dict(measured, seq=3, actor="A", status="finish")
    resolved = d.continuation.verify_delivery(tmp_path, task, files, tasks, "journal")
    tasks[3] = dict(task, result=dict(resolved, files=files))
    panel = next_step()
    assert panel["required"] == "repair-review" and panel["reviewer_required"]
    assert panel["assesses"] == 3 and panel["target"] == "execution.json"
    verdict = dict(verdict="pass", restricted=True)
    tasks[4] = dict(panel, seq=4, actor="V", status="finish",
                    result=dict(panel=dict(verdict="pass"), assessment=verdict))
    assert next_step()["required"] == "unsupported-dependency"
    successor["requires_support"] = {}
    assert next_step()["required"] == "execute" and 4 in next_step()["depends"]
    agenda.pop()
    assert next_step()["required"] == "paper" and 4 in next_step()["depends"]
    assert next_step(4)["required"] == "repair-results"
    assert next_step(3)["required"] == "repair-execution"
    verdict["verdict"] = "revise"
    assert next_step()["required"] == "repair-results"
