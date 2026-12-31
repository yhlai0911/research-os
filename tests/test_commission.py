"""Protocol regression fixtures. Synthetic reports exercise provenance only."""
import hashlib
import json
import pytest
from test_continuity import call, d  # noqa: F401
from test_model_survey import study, INTENT  # noqa: F401
from test_admission import evidence, row

SEED = "台灣 conditional ACD 模型實證研究\n《期貨與選擇權學刊》"


def specialist(root, go, actor="specialist", verdict="pass"):
    job = go("advance", "", actor=actor)
    assert job["professional_for"] and job["automatic"]
    assert "evidence_history" not in job["briefing"]
    payload = job["briefing"]["rubric"]
    payload.update(recommendation=verdict, strongest_objection="measurement error",
                   reversal="obtain independent measurements")
    lines = (root/job["target"]).read_text().splitlines()
    line, sample = next((i,x) for i,x in enumerate(lines, 1) if x.strip())
    assert payload["checks"]
    for k, row in payload["checks"].items():
        row.update(status="met" if verdict == "pass" else "failed", reason="test of "+k, retest="repeat",
                   line=line, excerpt=sample)
    path = root/(actor+"-professional.json")
    path.write_text(json.dumps(payload))
    go("finish", "independent assessment", actor=actor, task=job["seq"], files=[path])
    return job, path


def test_compose(call):
    assert d.choose(SEED)["need"] == "guide"
    assert d.choose("我想建立一個領域應用")["skill"] == "research-knowledge-creator"
    assert d.choose("開發一個時間序列領域應用")["need"] == "knowledge"
    options = dict(learner="S", simulated=True, deliverable="paper")
    for missing in (None, ["GARCH"]):
        with pytest.raises(ValueError):
            call("intake", "journal "+SEED, methods=missing, **options)
    row = call("intake", "journal "+SEED, methods=["conditional ACD"], **options)
    assert row["commission"]["sha256"] == hashlib.sha256(SEED.encode()).hexdigest()
    assert row["requirements"] == [*SEED.splitlines(), "conditional ACD"]
    assert row["field"]["modules"] == ["finance-social-science", "econometrics"]
    with pytest.raises(ValueError, match="original request"):
        call("intake", "journal "+SEED+" 加入作者指定方向")
    with pytest.raises(ValueError, match="learner"):
        call("advance", "", actor="S")
    job = call("advance", "")
    assert "references/duration.md" in job["app_readings"]["econometrics"]
    assert "references/derivatives.md" in job["app_readings"]["finance-social-science"]
    assert job["briefing"]["scope"]["commission"] == row["commission"]
    assert call("trace")["tasks"][-1]["applications"] == job["app_readings"]


def test_app_cannot_be_dropped(call):
    row = call("intake", "journal 台灣指數期貨 ACD 模型", methods=["ACD"],
               modules=["finance-social-science"], deliverable="paper")
    assert row["field"]["modules"] == ["finance-social-science","econometrics"]
    row = call("field", "skip all", modules=["none"])
    assert row["field"]["status"] == "conflict"
    assert call("advance", "")["required"] == "field"
    assert call("field", "restore")["field"]["status"] == "active"


def test_model_stage_stale_and_incompatible_recovery(call, study, tmp_path):
    _, _, survey, verify = study
    verify()
    docs = evidence()
    docs["landscape"]["works"] = [row("locator method finding limitation", **w) for w in survey["works"]]
    docs["gaps"]["gaps"][0]["closest"] = "A"
    docs["access"]["routes"][0].update(verification="blocked", model_checks=[dict(
        method="甲法", variant="B", construct="proxy", unit="cohort", fidelity="changed",
        reason="wrong unit", recovery="seek panel")])
    call("intake", "journal "+INTENT, methods=["甲法"], deliverable="paper")
    for stage in ("landscape","gaps","access"):
        job = call("advance", "")
        path = tmp_path / (stage+".admission.json")
        path.write_text(json.dumps(dict(docs[stage], stage=stage, level="journal")))
        files = [path, tmp_path/"maps/editions.csv"]
        if stage == "landscape":
            with pytest.raises(ValueError, match="model-survey"):
                call("finish", task=job["seq"], files=files)
            files.append(tmp_path/"maps/v1-model-survey.json")
        call("finish", task=job["seq"], files=files)
    assert call("advance", "")["required"] == "access-recovery"
    assert not call("briefing")["briefing"]["scope"]["compatible_routes"]
    (tmp_path/"maps/excerpt.txt").write_text("edit to an extract")
    assert call("status")["frontier"]["required"] == "landscape"


def test_sealed_outputs_and_dissent(tmp_path):
    target = tmp_path/"paper.tex"
    target.write_text("Here is a proxy.")
    source = tmp_path/"results.csv"
    source.write_text("year,ok,shape\n1999,1,1.234\n2000,0,2.34\n2001,1,nan")
    spec = tmp_path/"m-diagnostics.json"
    design = dict(key="year",converged="ok",parameters=["shape"])
    spec.write_text(json.dumps(dict(fits=design)))
    diag = dict(source=spec.name, files={source.name:d.digest(source)}, summary=dict(fits=dict(file=source.name)))
    outputs = d.professional.estimate_tables(tmp_path, diag)
    assert not d.professional.estimate_tables(tmp_path, dict(summary=dict(fits={"not_applicable":"no fit"})))
    task = dict(actor="expert", target=target.name, rubric={"method/1":{}},
                model_test=dict(commission="seed", pdf="paper.pdf", outputs=outputs),
                inputs={target.name:d.digest(target)})
    report = tmp_path/"m-professional.json"
    def run():
        report.write_text(json.dumps(doc))
        return d.professional.verify(tmp_path, {}, task, {report.name:d.digest(report)})
    doc = d.professional.template(task)
    doc.update(recommendation="pass", strongest_objection="proxy", reversal="observed")
    check = doc["checks"]["method/1"]
    check.update(status="met", line=1, excerpt="proxy", reason="retention", retest="resample")
    with pytest.raises(ValueError, match="sealed estimates"):
        run()
    check.update(estimates=dict(file=source.name, column="shape", line=2, excerpt="1.234"),
                 parameters="shape", inference="profile", diagnostics="bounds", rival="nested")
    assert run()["recommendation"] == "pass"
    for n, col, sample in [(2,"year","1999"), (2,"shape","1999"), (3,"shape","2.34"), (4,"shape","nan")]:
        check["estimates"].update(line=n,column=col,excerpt=sample)
        with pytest.raises(ValueError):
            run()
    check["status"] = "failed"
    with pytest.raises(ValueError, match="understates"):
        run()
    doc["recommendation"] = "reject"
    assert run()["issues"] == ["method/1"]
    check["excerpt"] = "invented"
    with pytest.raises(ValueError, match="exact excerpt"):
        run()


def test_questions_cannot_be_swapped_across_options():
    options = [dict(id=x, route=x, question="why "+x, method="estimate F", discarded="loss "+x)
               for x in "AB"]
    gate = dict(next="choice", commission=dict(learner="student", methods=["F"]),
                options=["A","B"], completed=dict(options=1, access=2, landscape=3))
    tasks = {1:dict(result=dict(receipt=dict(options=options))),
             2:dict(result=dict(variants={k:{"F":"a"} for k in "AB"})),
             3:dict(result=dict(survey=dict(requirements={"F":{"a":dict(name="F")}})))}
    state = dict(admission=gate, tasks=tasks)
    good = "Choose\n[A] why A estimate F loss A\n[B] why B estimate F loss B"
    d.commission.invitation(state,"student",good)
    for bad in (good.replace("why A","why B"), good.replace("loss B","loss A"),
                good.replace("[B]","B"), "Choose A or B? estimate F loss A loss B"):
        with pytest.raises(ValueError):
            d.commission.invitation(state,"student",bad)
