"""A simulated researcher. Exercise the actual journal, package seals and panel checkers."""
import json
import subprocess
import sys

import pytest

from test_admission import evidence, row
from test_chapter_cycle import draft as write_thesis
from test_commission import specialist
from test_continuity import BASE, call, d  # noqa: F401
from test_guided_recovery import study  # noqa: F401
from test_package_precheck import row as index_row, write
from test_review_chain import version, review, save
from test_workpackage_gates import Package, digest


def test_read_only_projection_refuses_gaps_and_foreign_events(tmp_path):
    with pytest.raises(ValueError, match="sequence gap"):
        d.project([dict(seq=2, root=str(tmp_path))], tmp_path)
    with pytest.raises(ValueError, match="different project"):
        d.project([dict(seq=1, root=str(tmp_path.parent))], tmp_path)


def test_market_tool_survives_finance_subtrack():
    actions = d.handoff_state.checks(dict(need="challenge"),
                                     dict(modules=["finance-social-science:finance"]))
    assert any(a["tool"].endswith("/audit_market.py") for a in actions)


@pytest.mark.parametrize("decision", ["", "Disposition: pass\nOpen-issues: none\n",
                                     "Disposition: repair\nOpen-issues: C12\n"])
def test_citation_coverage_is_not_entailment(tmp_path, decision):
    path = tmp_path / "r-citation-audit.md"
    path.write_text("Status: complete\n" + decision + "a"*64 + "\n| C12 | not-entailed | p. 8 |\n")
    result = d.manuscript.finding(tmp_path, dict(need="citations", checking=1),
                                  {path.name: d.digest(path)}, dict(task=1, pdf_sha256="a"*64))
    assert result["verdict"] != "pass" and result["adverse_rows"] == ["not-entailed"]


def same_step(call, root):
    step = call("status")["frontier"]
    result = subprocess.run([sys.executable, BASE/"research-workspace-contract/scripts/next_step.py",
                             "--root", root, "--journal", root/"ledger"],
                            text=True, capture_output=True)
    assert result.returncode == (3 if step["action"] == "wait" else 0), result.stderr
    assert json.loads(result.stdout) == step
    assert not step["authorization_granted"] and not step["academic_approval"]
    return step


def admit(call, study, goal="paper"):
    _, step, _ = study
    call("intake", "master 台灣類股輪動與 AI 世代前後", deliverable=goal)
    docs = evidence()
    claim = row("unit population limit uncertainty distinguishing_test decision_rule "
                "measurement_value information_loss", lens="description", strongest_rival="y")
    for stage in ("comparison", "brief"):
        docs[stage]["claim"] = claim
    for stage in ("challenge", "defense"):
        docs[stage]["decision_rule"] = claim["decision_rule"]
    docs["defense"]["rival_assessment"] = "second method loses magnitudes"
    for key in d.admission.STEPS:
        if key == "choice":
            q = call("ask", "Which alternative?")
            r = call("reply", "我選 A。我想了解差距。只是我有點不懂，中間位置的產業是指哪一個？"
                     "如果前後排在中間的是不同產業，這樣比能看出什麼？", actor="student", task=q["seq"])
            assert call("advance", "")["required"] == "explain"
            assert call("select", "A", task=r["seq"])["required"] == "explain"
            assert not call("status")["admission"]["choice"]
            with pytest.raises(ValueError):
                call("select", "A", task=r["seq"], answer="done")
            saved = call("select", "A", task=r["seq"], answer="兩期中位數衡量分布中心，個別產業可能不同。")
            assert saved["explanation"].startswith("兩期")
        else:
            if key == "comparison":
                with pytest.raises(ValueError, match="claim scope"):
                    step(key)
            step(key, docs[key])
    assert call("status")["admission"]["next"] == "ready"


@pytest.mark.parametrize("accepted", [False, True])
def test_guidance_reaches_evidence_and_rendered_paper(call, study, tmp_path, accepted):
    admit(call, study)
    assert same_step(call, tmp_path)["skill"] == "research-4-tasks"
    assert call("open", "跑實證")["action"] == "wait"
    graph = call("advance", "")
    memory = graph["briefing"]
    assert memory["level"] == "master" and memory["deliverable"] == "paper"
    assert memory["learner_reply"].startswith("我選 A")
    assert memory["choice"] == "A" and memory["gap"]["id"] == "g"
    assert memory["comparison"]["claim"]["strongest_rival"] == "y"
    assert memory["defense"]["scope_limit"] == "only this period"
    assert "briefing" not in call("history")[-1]
    assert graph["field_context"]["modules"] == ["finance-social-science"]
    package = Package(tmp_path)
    write(package.source)
    package.sha = digest(package.source)
    index = index_row(package.source)
    claim = index.split()[-1]
    package.data.update(source_sha256=package.sha, claim_id=claim)
    with pytest.raises(ValueError):
        call("finish", task=graph["seq"], files=[package.source])
    (tmp_path/"index.md").write_text(index)
    call("finish", task=graph["seq"], files=["index.md", package.source])
    assert same_step(call, tmp_path)["package"]["claim_id"] == claim
    run = call("advance", "", actor="agent-a")
    assert run["need"] == "execute" and graph["seq"] in run["depends"]
    with pytest.raises(ValueError, match="sealed receipt"):
        call("finish", actor="agent-a", task=run["seq"], files=[package.output])
    package.run("claim", attempt=claim)
    package.run("seal", attempt=claim)
    call("finish", actor="agent-a", task=run["seq"],
         files=[package.receipt, f".receipts/{claim}.json"])
    assert same_step(call, tmp_path)["target"] == "run.json"
    panel = call("open", "正式審查實證結果")
    assert panel["need"] == "challenge" and run["seq"] in panel["depends"]
    axes = {k: dict(verdict="pass", page=1, quote=claim, locator="claim",
                    evidence=k+" finding", consequence="limited", challenge="check") for k in review.AXES}
    raw = save(tmp_path/"reader.json", dict(reviewer="reader", axes=axes, target_sha256=digest(package.receipt)))
    verified = review.check(package.receipt, "agent-a", [raw], require_evidence=True)
    path = save(tmp_path/"result-check.json", verified)
    with pytest.raises(ValueError, match="original"):
        call("finish", task=panel["seq"], files=[path])
    with pytest.raises(ValueError, match="output_sha256"):
        call("finish", task=panel["seq"], files=[raw, path])
    axes["evidence"].update(quote="4 out of 4 present", observation=dict(
        output_sha256=digest(package.output), line=1, excerpt="4 records", implication="all accounted for"))
    save(raw, dict(reviewer="reader", axes=axes, target_sha256=digest(package.receipt)))
    save(path, review.check(package.receipt, "agent-a", [raw], require_evidence=True))
    call("finish", task=panel["seq"], files=[raw, path])
    assert same_step(call, tmp_path)["skill"] == "to-paper"
    writer = call("advance", "", actor="author")
    args = version(tmp_path, 1, issues=[] if accepted else ["E"])
    with pytest.raises(ValueError, match="rendered"):
        call("finish", task=writer["seq"], actor="author", files=[args["target"]])
    with pytest.raises(ValueError, match="chapter ledger"):
        call("finish", task=writer["seq"], actor="author", files=[args["target"], args["pdf"]])
    source, book, report = write_thesis(args["target"].parent)
    synthesis = book["sections"].pop("synthesis")
    report()
    depth = source.parent/"1-depth.json"
    files = [source, args["pdf"], save(depth, book)]
    call("finish", task=writer["seq"], actor="author", files=files)
    step = same_step(call, tmp_path)
    assert step["required"] == "develop-chapter" and step["repairs"][0]["function"] == "synthesis"
    assert call("open", "審稿", actor="reader", files=[args["pdf"]])["required"] == "develop-chapter"
    writer = call("open", "整合全文", actor="author")
    book["sections"]["synthesis"] = synthesis
    files[2] = save(source.parent/"2-depth.json", book)
    call("finish", task=writer["seq"], actor="author", files=files)
    axes_path = args["records"][0]
    save(axes_path, dict(json.loads(axes_path.read_text()), target_sha256=digest(source)))
    with pytest.raises(ValueError, match="fresh"):
        call("advance", "", actor="author")
    expert, opinion = specialist(tmp_path, call)
    read = call("advance", "", actor="reader")
    assert read["checking"] == writer["seq"]
    h = digest(args["pdf"])
    report = tmp_path/"1-research-review.md"
    report.write_text("Status: complete\n"+h)
    check = save(tmp_path/"1.check.json", review.check(**args))
    call("finish", task=read["seq"], actor="reader", files=[report, check, *args["records"]])
    audit = call("advance", "", actor="auditor")
    assert audit["need"] == "citations"
    refs = tmp_path/"1-citation-audit.md"
    refs.write_text(("Status: complete\nDisposition: pass\nOpen-issues: none\n"
                     if accepted else "Status: partial\n")+h)
    call("finish", task=audit["seq"], actor="auditor", files=[refs])
    step = same_step(call, tmp_path)
    if accepted:
        binding = call("checkpoint")["checkpoint"]["binding"]
        assert set(binding["readers"]) == {audit["seq"], read["seq"], expert["seq"]}
        assert set(binding["evidence"].values()) == {h, digest(report), digest(refs), digest(opinion)}
        note = tmp_path/"read.md"
        note.write_text("limited discussion\n"+"\n".join(binding["evidence"].values()))
        with pytest.raises(ValueError, match="specialist verdict"):
            call("readback", "qualified", actor="author", task=writer["seq"], files=[note])
        note.write_text("professional=pass\n"+note.read_text())
        call("readback", "qualified", actor="author", task=writer["seq"], files=[note])
        assert same_step(call, tmp_path)["required"] == "readback-recorded"
        assert call("checkpoint")["checkpoint"]["readback"] == "current"
        refs.write_text("Status: partial\n"+h)
        assert call("checkpoint")["checkpoint"]["readback"] == "recheck"
        assert same_step(call, tmp_path)["required"] == "citations"
        return
    assert step["required"] == "read-findings" and step["revision_required"]
    assert step["open_issues"] == ["E"] and step["check_findings"] == ["review", "citations"]
    assert call("checkpoint")["checkpoint"]["readback"] == "not-ready"
    with pytest.raises(ValueError, match="current findings"):
        call("readback", "unresolved", task=writer["seq"], actor="author")
    package.input.write_text("extra observation")
    assert same_step(call, tmp_path)["required"] == "repair-execution"
    assert writer["seq"] in call("status")["stale"]


@pytest.mark.parametrize("goal", ["plan", "proposal"])
def test_no_empirical_results_for_prospective_work(call, study, tmp_path, goal):
    admit(call, study, goal)
    assert call("open", "跑實證")["required"] == goal
    t = call("advance", "")
    assert t["need"] == goal
    (tmp_path/"plan.md").write_text("prospective")
    call("finish", task=t["seq"], files=["plan.md"])
    assert same_step(call, tmp_path)["required"] == "discipline-review"
    expert, opinion = specialist(tmp_path, call, verdict="reject")
    assert same_step(call, tmp_path)["required"] == "proposal-review"
    job = call("advance", "")
    target = tmp_path/job["target"]
    axes = {k: dict(verdict="pass", page=1, quote="prospective", locator="opening",
                    evidence=k+" finding", consequence="limited", challenge="check") for k in review.AXES}
    raw = save(tmp_path/"reader.json", dict(reviewer="reader", axes=axes, target_sha256=digest(target)))
    doc = review.check(target, "A", [raw], require_evidence=True)
    call("finish", task=job["seq"], files=[raw, save(tmp_path/"plan-check.json", doc)])
    assert same_step(call, tmp_path)["required"] == "read-proposal"
    checkpoint = call("checkpoint")["checkpoint"]
    assert checkpoint["readback"] == "due"
    assert checkpoint["binding"]["task"] == t["seq"]
    note = tmp_path/"note.md"
    note.write_text("reviewed an earlier draft")
    with pytest.raises(ValueError, match="hashes"):
        call("readback", "prospective", task=t["seq"], files=[note.name])
    assert checkpoint["professional"]["recommendation"] == "reject"
    note.write_text("professional=reject " + " ".join(checkpoint["professional"]["issues"]) +
                    "\nno observed outcomes\n"+"\n".join(checkpoint["binding"]["evidence"].values()))
    with pytest.raises(ValueError, match="actual limits"):
        call("readback", "...", task=t["seq"], files=[note.name])
    with pytest.raises(ValueError, match="current writer"):
        call("readback", "prospective", task=t["seq"], actor="reader", files=[note.name])
    ack = call("readback", "prospective", task=t["seq"], files=[note.name])
    assert same_step(call, tmp_path)["receipt"] == ack["seq"]
    assert call("checkpoint")["checkpoint"]["readback"] == "current"
    assert call("advance", "")["required"] == "readback-recorded"
    alias = tmp_path / "alias.md"
    alias.hardlink_to(note)
    call("remember", "carry forward")
    with pytest.raises(ValueError):
        call("readback", "prospective", task=t["seq"], files=[alias.name])
    note.write_text("changed")
    assert call("checkpoint")["checkpoint"]["readback"] == "recheck"
    assert same_step(call, tmp_path)["required"] == "read-proposal"
    target.write_text("changed")
    assert call("checkpoint")["checkpoint"]["stale"]
    assert "binding" not in call("checkpoint")["checkpoint"]


def test_markdown_has_to_develop_the_claim_in_body(tmp_path):
    tex, book, report = write_thesis(tmp_path)
    main = tmp_path/"main.md"
    main.write_text(tex.read_text().split("\\begin{document}")[1].split("\\end{document}")[0])
    book["target_sha256"] = digest(main)
    ledger = save(tmp_path/"1-depth.json", book)
    hashes = {p.name: digest(p) for p in (ledger, main)}
    assert not d.continuation.chapter_map(tmp_path, hashes, "master")["open"]
    main.write_text("# References\n"+main.read_text())
    book["target_sha256"] = digest(main)
    save(ledger, book)
    hashes = {p.name: digest(p) for p in (ledger, main)}
    assert "framework" in d.continuation.chapter_map(tmp_path, hashes, "master")["open"]


@pytest.mark.parametrize("text", ["我選 A 嗎？", "我選 A。B 是什麼？", "我選 A。先不要，什麼時候可以換？",
                                   "我選 A。其實不太確定，可以解釋嗎？", "我選 A。不過我沒想好，什麼意思？",
                                   "我選 A。如果取消會怎麼樣？", "我選 A。還是有點不確定，怎麼選？"])
def test_no_implied_choice(text):
    assert not d.admission.learner_question(text, "A", ["A", "B"])


def test_resolve_field_and_handoff(call, tmp_path):
    call("intake", "master 教育與金融", deliverable="paper")
    assert same_step(call, tmp_path)["required"] == "field"
    assert call("open", "查文獻")["required"] == "field"
    call("field", "學生決定以教育為主", modules=["education-psychology"])
    assert same_step(call, tmp_path)["required"] == "field"
    call("field", "學生決定以教育為主，金融為輔", modules=["education-psychology", "finance-social-science"])
    t = call("advance", "")
    assert t["field_context"]["modules"] == ["education-psychology", "finance-social-science"]
    assert same_step(call, tmp_path)["pending"] == [t["seq"]]


def test_routing_keeps_separate_requests_separate():
    assert d.choose("正式審查實證結果")["skill"] == "research-6-review"
    assert d.choose("正式審查實證結果，另外幫我審稿")["action"] == "clarify"
    assert d.choose("不要正式審查實證結果")["action"] == "clarify"


def test_changed_pending_task_cannot_resume(call, tmp_path):
    call("intake", "master a topic")
    source = tmp_path/"notes"
    source.write_text("first")
    t = call("advance", "", files=[source])
    source.write_text("edited")
    step = same_step(call, tmp_path)
    assert step["required"] == "reconcile-pending"
    assert step["owners"][str(t["seq"])] == "A"
    call("fail", task=t["seq"])
    assert call("advance", "")["need"] == "survey"


def test_briefing_forgets_retired_choices_and_old_projects(call, study, tmp_path):
    admit(call, study)
    current = call("briefing")["briefing"]
    assert current["conversation"] and current["choice"] == "A"
    receipt = current["sources"]["screen"]
    (tmp_path/f"{receipt}.md").write_text("external change")
    revised = call("briefing")["briefing"]
    assert revised["choice"] is None and "comparison" not in revised
    assert revised["revisit"]["stage"] == "screen"
    with pytest.raises(ValueError, match="original request"):
        call("intake", "master different question")
    call("intake", "master", deliverable="paper")
    new = call("briefing")["briefing"]
    assert new["sources"] == {} and not new["conversation"] and new["modules"] == current["modules"]
