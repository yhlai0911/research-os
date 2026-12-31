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


@pytest.fixture
def scoped(tmp_path):
    from test_package_precheck import row, write as package
    from test_workpackage_gates import Package
    from test_continuity import d

    task = Package(tmp_path)
    package(task.source, extra="- Hypothesis: H1 | report\n- Hypothesis: H2 | report\n")
    first = package(tmp_path / "second.md", "WP02", "WP01", "- Requires support: WP01 H1\n")
    other = package(tmp_path / "third.md", "WP03", "WP01", "- Requires support: WP01 H1 H2\n")
    sources = [task.source, first, other]
    paths = [write(tmp_path / "plan.md", "".join(map(row, sources))), *sources]
    claim = row(task.source).split()[-1]
    task.sha = digest(task.source)
    location = site(task.output.name, 1, "4 records")
    diag = write(tmp_path / "run-diagnostics.json", dict(kind="non-estimation", claim_id=claim,
                 rationale="source coverage", basis=location, concerns=[
                     dict(finding=issue, evidence=location) for issue in ("one archive", "short period")]))
    task.data.update(claim_id=claim, source_sha256=task.sha, hypotheses=[
        dict(id="H1", outcome="supported", evidence="4 records", interpretation="local coverage"),
        dict(id="H2", outcome="inconclusive", evidence="one source", interpretation="unknown elsewhere")])
    task.data["outputs"].append(dict(path=str(diag), sha256=digest(diag)))
    task.run("claim", attempt=claim)
    task.run("seal", attempt=claim)
    events = []

    def finish(step, files, actor="agent-a"):
        state = d.project(events, tmp_path)
        key = len(events) + 1
        opened = dict(step, root=str(tmp_path), seq=key, op="open", actor=actor, lifecycle=4,
                      inputs={}, instruction=digest(d.instruction(step["skill"])))
        result = d.continuation.verify_delivery(tmp_path, opened, files, state["tasks"], "journal")
        events.extend([opened, dict(result, op="finish", root=str(tmp_path), task=key, seq=key + 1,
                                    files=files, text="preserve limitations")])
        return result

    def next_step():
        state = d.project(events, tmp_path)
        tasks = state["tasks"]
        return d.continuation.empirical(tasks, list(tasks.values()), None, state["stale"])

    finish(d.continuation.inspect("packages"), attached(*paths))
    seal = tmp_path / ".receipts" / f"{claim}.json"
    finish(next_step(), {**attached(task.receipt), str(seal.relative_to(tmp_path)): digest(seal)})
    step = next_step()
    proof = write(tmp_path / "bounds.txt", "Local data only")
    response = write(tmp_path / "run-repair.json", dict(owner="agent-a", receipt_sha256=digest(task.receipt),
        preserve_primary=True, decisions=[dict(id=i["id"], action="limit", claim="only this archive",
        reason="no extrapolation", evidence=site(proof.name, 1, "Local")) for i in step["issues"]]))
    repaired = finish(step, attached(proof, response))["repair"]
    report = write(tmp_path / "review.txt", "Independent count reproduced")
    basis = write(tmp_path / "support.txt", "Independent crosswalk for WP02 verifies local coverage")
    retained = dict(claim_id=row(first).split()[-1], source_sha256=digest(first), hypothesis="H1",
                    scope="Apply to the four local records", evidence=site(basis.name, 1, "crosswalk"),
                    limits={i["id"]: "WP02 makes no external inference" for i in step["issues"]})
    review_file = write(tmp_path / "run-repair-review.json", dict(reviewer="V", repair_sha256=digest(response),
        retained_support=[retained], decisions=[dict(id=i["id"], decision="accept-limit", finding="local only",
        evidence=site(report.name, 1, "count reproduced")) for i in step["issues"]]))
    return task, paths, repaired, review_file, report, basis, events, finish, next_step


def test_scoped_review_cli_and_replay(scoped, tmp_path):
    from test_continuity import d

    task, paths, repaired, review_file, report, basis, events, finish, next_step = scoped
    panel = d.continuation.helper("research-review", "check_review.py")
    axes = {k: dict(verdict="pass", locator="receipt", evidence=f"checked {k}", page=1,
                    quote="4 out of 4 present", challenge="compare files", consequence="local only")
            for k in panel["AXES"]}
    axes["evidence"]["observation"] = dict(output_sha256=digest(task.output), line=1,
                                           excerpt="4 records", implication="no extrapolation")
    record = write(tmp_path / "axes.json", dict(reviewer="V", target_sha256=digest(task.receipt), axes=axes))
    checked = write(tmp_path / "axes-check.json", panel["check"](task.receipt, "agent-a", [record],
                                                               require_evidence=True))
    result = finish(next_step(), attached(review_file, report, basis, checked, record), "V")
    assessment = result["assessment"]
    assert assessment["restricted"] and assessment["verdict"] == "pass"
    cmd = [sys.executable, str(SCRIPT), "--root", str(tmp_path), "--receipt", task.receipt.name,
           "--repair", repaired["source"], "--actor", "agent-a", "--review", review_file.name, "--reviewer", "V"]
    assert subprocess.run(cmd, capture_output=True).returncode == 2
    cmd += ["--index", paths[0].name]
    for source in paths[1:]:
        cmd.extend(["--source", source.name])
    assert assessment == json.loads(subprocess.check_output(cmd))
    step = next_step()
    assert step["need"] == "execute" and step["package"]["package_id"] == "WP02" and 7 in step["depends"]
    limits = step["limitations"]["WP01"]
    assert limits["claims"] == repaired["decisions"] and limits["findings"] == assessment["decisions"]
    assert limits["retained_support"] == assessment["retained_support"]
    saved = assessment.pop("retained_support")
    assert next_step().get("need") != "execute"  # Legacy record grants nothing.
    assessment["retained_support"] = saved
    saved[0]["scope"] = "broader use"
    assert next_step()["required"] == "repair-results"
    saved[0]["scope"] = read(review_file)["retained_support"][0]["scope"]
    tasks = d.project(events, tmp_path)["tasks"]
    tasks[9] = dict(step, seq=9, status="finish", result=dict(execution=dict(eligible=True)))
    blocked = d.continuation.empirical(tasks, list(tasks.values()), None, [])
    assert blocked["package"] == "WP03" and blocked["hypotheses"] == ["H1", "H2"]
    write(basis, "changed after review")
    assert next_step()["required"] == "repair-results"


def test_scoped_review_rejects_invalid_uses(scoped, tmp_path):
    from test_package_precheck import row

    task, paths, repaired, review_file, report, basis, *_ = scoped
    data = read(review_file)
    use = data["retained_support"][0]
    third = paths[-1]
    for invalid in ([use, use], [dict(use, scope="")], [dict(use, limits={})], [dict(use, hypothesis="H2")],
                    [dict(use, source_sha256="0" * 64)], [dict(use, claim_id=use["claim_id"][:-1] + "2")],
                    [dict(use, evidence=site(basis.name, 1, "missing quote"))],
                    [dict(use, evidence=site(task.output.name, 1, "4 records"))],
                    [dict(use, claim_id=row(third).split()[-1], source_sha256=digest(third), hypothesis="H2")]):
        write(review_file, dict(data, retained_support=invalid))
        with pytest.raises(ValueError):
            review(tmp_path, repaired, attached(review_file, report, basis, task.output), ["V"], plan_paths=paths)
    for action in ("withdraw", "revise", "convergence"):
        if action == "withdraw":
            repaired["decisions"][0]["action"] = "withdraw"
        elif action == "revise":
            repaired["decisions"][0]["action"] = "limit"
            data["decisions"][0]["decision"] = "revise"
        else:
            new = task.data["claim_id"] + ":convergence"
            use["limits"][new] = use["limits"].pop(data["decisions"][0]["id"])
            repaired["decisions"][0].update(id=new, action="recheck")
            data["decisions"][0].update(id=new, decision="accept-limit")
        write(review_file, data)
        with pytest.raises(ValueError, match="retained support"):
            review(tmp_path, repaired, attached(review_file, report, basis), ["V"], plan_paths=paths)
