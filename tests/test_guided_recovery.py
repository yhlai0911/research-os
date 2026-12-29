"""Synthetic workflow fixtures; no assumption that the sample text is true."""
import hashlib
import json
import runpy
import pytest
from test_admission import evidence
from test_continuity import BASE, call, d  # noqa: F401

recommend = runpy.run_path(str(BASE/"research-workspace-contract/scripts/next_step.py"))["next_step"]


@pytest.fixture
def study(call, tmp_path):
    def write(name, data):
        (tmp_path / name).write_text(json.dumps(data) if isinstance(data, dict) else data)
        return name

    def step(stage, doc=None, level="master", choice="A"):
        who = "reader" if stage in ("screen", "defense") else "author"
        t = call("advance", "", actor=who)
        assert t["stage"] == stage and t["automatic"]
        key = str(t["seq"])
        data = dict(doc or evidence()[stage], level=level, stage=stage, choice=choice)
        files = [write(key+".admission.json", data), write(key+".md", "fixture "+key)]
        try:
            return call("finish", files=files, actor=who, task=t["seq"])
        except ValueError:
            call("fail", actor=who, task=t["seq"])
            raise

    def go(until):
        call("intake", "master test")
        for k in d.admission.STEPS:
            if k == until:
                break
            if k == "choice":
                q = call("ask", "A or B?")
                a = call("reply", "A", actor="student", task=q["seq"])
                call("select", "A", task=a["seq"])
            else:
                step(k)
    return go, step, write


@pytest.mark.parametrize("words", ["第一次寫碩論文，想從學生缺課開始", "我想寫論文，但完全沒有題目，應該從哪裡開始？",
                                   "first thesis on classroom attendance", "計畫書只有研究方向"])
def test_new_entry(words, call):
    assert call("open", words)["intake_required"]
    assert call("advance", "")["required"] == "intake"


def test_atomic_advance_pauses_and_hands_off(call, study):
    go, step, write = study
    go("landscape")
    q = call("ask", "limits?")
    assert call("advance", "", files=["missing"])["action"] == "wait"
    call("reply", "open access", task=q["seq"])
    job = call("advance", "")
    assert job["skill"] == "literature-landscape"
    assert call("advance", "", actor="other")["pending"] == [job["seq"]]
    with pytest.raises(ValueError, match="substantive work"):
        call("finish", files=[write("l.admission.json", {})], task=job["seq"])
    call("fail", task=job["seq"])
    for k in ("landscape", "gaps", "access", "options"):
        step(k)
    assert call("status")["admission"]["reviewer_required"]
    with pytest.raises(ValueError, match="separate reviewer"):
        call("advance", "", actor=" AUTHOR ")
    step("screen")
    assert call("advance", "")["required"] == "choice"
    a = []
    for answer in ["A", "先不要選"]:
        q = call("ask", "confirm?")
        a.append(call("reply", answer, actor="student", task=q["seq"]))
    with pytest.raises(ValueError, match="latest"):
        call("select", "A", task=a[0]["seq"])


def test_rank_repair_keeps_history(call, study):
    go, step, _ = study
    go("options")
    same = evidence()["options"]
    same["options"][1].update(basis="order", lens="association")
    result = step("options", same)
    assert result["repair"]["return_to"] == "landscape"
    assert call("status")["admission"]["completed"] == {}
    assert call("open", "選題評估")["required"] == "landscape"
    step("landscape")
    assert call("status")["admission"]["next"] == "gaps"
    assert result in call("history")


def test_counterstudy_closes_gap_and_clears_choice(call, study):
    go, step, _ = study
    go("focused")
    step("focused", dict(evidence()["focused"], gap_status="answered"))
    gate = call("status")["admission"]
    assert gate["next"] == "gaps" and not gate.get("selection")
    assert not gate["options"] and not gate["choice"]
    assert set(gate["completed"]) == {"landscape"}
    assert call("open", "方法")["required"] == "gaps"


@pytest.mark.parametrize("level,key", [("master", "replication"), ("doctoral", "originality"),
                                        ("proposal", "feasibility"), ("journal", "venue")])
def test_different_levels(call, study, level, key):
    _, step, _ = study
    call("intake", level+" direction")
    for k in ("landscape", "gaps", "access", "options"):
        step(k, level=level)
    doc = evidence()["screen"]
    doc["reviews"][0].pop(key, None)
    with pytest.raises(ValueError, match=key):
        step("screen", doc, level)
    for r in doc["reviews"]:
        r[key] = "bounded test"
    step("screen", doc, level)


@pytest.mark.parametrize("status,reason", [("blocked", "blocked evidence"), ("partial", "evidence_limit")])
def test_route_quality(study, status, reason):
    go, step, _ = study
    go("access")
    data = evidence()["access"]
    data["routes"][0].update(verification=status, stress_test="perturb each unverified date")
    step("access", data)
    step("options")
    with pytest.raises(ValueError, match=reason):
        step("screen")


def test_focused_sources_and_methods(study):
    go, step, _ = study
    go("focused")
    survey = evidence()["focused"]
    survey["works"][0]["family"] = "unrelated"
    with pytest.raises(ValueError, match="closest"):
        step("focused", survey)
    survey["works"][0].update(family="a", access="abstract")
    step("focused", survey)
    methods = evidence()["comparison"]
    with pytest.raises(ValueError, match="abstract_limit"):
        step("comparison", methods)
    for m in methods["methods"]:
        m["abstract_limit"] = "scope only"
    methods["methods"][1]["target"] = methods["methods"][0]["target"]
    with pytest.raises(ValueError, match="only in labels"):
        step("comparison", methods)
    methods["methods"][1]["diagnostics"] = "test influence"
    step("comparison", methods)
    step("brief")
    step("challenge")
    with pytest.raises(ValueError, match="commissioned method"):
        step("defense", dict(evidence()["defense"], design="something else"))


def test_exact_manuscript_recheck(call, study, tmp_path):
    go, _, write = study
    go("ready")
    assert call("advance", "")["required"] == "ready"
    draft = call("open", "整合全文", actor="writer")
    pdf = write("draft.pdf", "fictional artifact")
    call("finish", actor="writer", task=draft["seq"], files=[pdf])
    with pytest.raises(ValueError, match="non-author"):
        call("advance", "", actor="WRITER")
    reader = call("advance", "", actor="expert")
    assert reader["skill"] == "research-review" and reader["checking"] == draft["seq"]
    h = reader["inputs"][pdf]
    report = write("a-research-review.md", "Status: partial\n"+h)
    axes = {k:dict(verdict="pass", page=1, locator="first paragraph", evidence=k,
                   quote="example", challenge="rival", consequence="limit") for k in d.manuscript.AXES}
    axes["execution"].update(verdict="minor-revision", id="J6", owner="writer", retest="replicate")
    raw = write("axes.json", dict(reviewer="expert", target_sha256=h, pdf_sha256=h, axes=axes))
    digest = hashlib.sha256((tmp_path/raw).read_bytes()).hexdigest()
    panel = dict(pdf_sha256="old", target_sha256=h, missing=[], quotes_checked=True,
                 issues=["J6"], unreconciled=["J6"], verdict="minor-revision",
                 axes={k:dict(reviewer="expert", verdict=v["verdict"], record_sha256=digest)
                       for k, v in axes.items()})
    checks = write("a.check.json", panel)
    def finish():
        return call("finish", task=reader["seq"], actor="expert", files=[report, raw, checks])
    with pytest.raises(ValueError, match="this PDF"):
        finish()
    panel.update(pdf_sha256=h)
    write(checks, dict(panel, verdict="pass", issues=[]))
    with pytest.raises(ValueError, match="summary"):
        finish()
    panel["axes"]["execution"]["verdict"] = "pass"
    write(checks, panel)
    with pytest.raises(ValueError, match="axis verdict"):
        finish()
    panel["axes"]["execution"]["verdict"] = "minor-revision"
    write(checks, panel)
    assert finish()["finding"]["issues"] == ["J6"]
    audit = call("advance", "", actor="verifier")
    assert audit["need"] == "citations"
    call("finish", actor="verifier", task=audit["seq"],
         files=[write("v-citation-audit.md", "Status: partial\n"+h)])
    state = call("status")["manuscript"]
    assert state["action"] == "read-findings" and not state["academic_approval"]
    assert state["checks"]["citations"]["status"] == "partial"
    assert call("advance", "")["required"] == "read-findings"
    write(pdf, "user revision")
    assert call("status")["manuscript"]["action"] == "reconcile-version"
    assert reader["seq"] in call("status")["stale"]
    call("replace", actor="writer", task=draft["seq"])
    call("replace", actor="expert", task=reader["seq"])
    revised = call("open", "整合全文", actor="editor")
    call("finish", actor="editor", task=revised["seq"], files=[write("v2.pdf", "changed")])
    state = call("status")["manuscript"]
    assert state["open_issues"] == ["J6"] and state["next"] == "review" and not state["checks"]
    with pytest.raises(ValueError, match="non-author"):
        call("advance", "", actor="writer")


def test_issue_closure_requires_link_to_prior_panel():
    gate = dict(next="ready", protocol=2, completed=dict(defense=1))
    tasks = {2:dict(seq=2, need="write", status="finish", depends=[1],
                    result=dict(seq=3, files={"new.pdf":"hash"}))}
    for n in (4, 6):
        tasks[n] = dict(seq=n, checking=2, status="finish", need="review",
                        result=dict(seq=n+1, task=n, finding=dict(issues=["J6"] if n==4 else [],
                                    resolved=[] if n==4 else ["J6"], check_sha256=str(n), unreconciled=[])))
    assert d.manuscript.progress(gate, tasks, [])["open_issues"] == ["J6"]
    tasks[6]["result"]["finding"]["previous_check_sha256"] = "4"
    assert d.manuscript.progress(gate, tasks, [])["open_issues"] == []
    assert d.manuscript.progress(gate, tasks, [6])["open_issues"] == ["J6"]


def test_progress_does_not_bypass_pending_defense():
    r = dict(destination="paper", paper_goal="master", goal_source="turn1", interest="learning",
             use_or_stage="idea", admission=dict(protocol=2, next="choice", options=["A","B"]))
    for k in ("direction","scan","topic"):
        r[k] = dict(basis=recommend(r)["basis"], by="user", source="turn2", choice="x",
                    literature="l", data="d", option="A")
    assert recommend(r)["action"] == "ask"
    r["admission"].update(next="defense", choice="A", level="master")
    assert recommend(r)["stage"] == "defense"
    r["admission"]["next"] = "ready"
    r["topic"]["basis"] = recommend(r)["basis"]
    assert recommend(r)["stage"] == "literature"
    r["admission"]["intake"] = 101
    assert recommend(r)["action"] == "reconcile"
    r["admission"]["choice"] = "B"
    r["topic"]["basis"] = recommend(r)["basis"]
    assert recommend(r)["action"] == "reconcile"


def test_attendance_menu_survives_independent_screen(call, study):
    _, step, _ = study
    call("intake", "master 學生缺課")
    for k in ("landscape", "gaps", "access"):
        step(k)
    options = evidence()["options"]
    screen = evidence()["screen"]
    examples = [
        ("event", "prediction", "第一次缺課後能否預測連續缺席？", "次週缺課風險", "點名紀錄", "缺席理由"),
        ("text", "interpretation", "學生如何解釋請假制度？", "障礙敘事", "去識別訪談", "全校發生率"),
    ]
    for i, (basis, lens, question, target, observable, discarded) in enumerate(examples):
        options["options"][i].update(basis=basis, lens=lens, question=question, target=target,
                                     observable=observable, discarded=discarded)
        screen["reviews"][i].update(basis=basis, lens=lens)
    step("options", options)
    step("screen", screen)
    assert call("status")["admission"]["options"] == ["A", "B"]
    assert call("advance", "")["required"] == "choice"
