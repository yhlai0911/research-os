"""Flat install in a fresh workspace. Synthetic records test provenance, never academic merit."""
import json
from pathlib import Path
import subprocess
import sys

import pymupdf

from test_admission import evidence, row
from test_continuity import d
from test_commission import specialist
from test_journal_depth import book, call, comparison, save as write_json
from test_package_precheck import row as index_row, write
from test_review_chain import review, save
from test_workpackage_gates import Package, digest

PANEL_ISSUE = "independent-finding-9324"
PRIVATE = ("preliminary-opinion-7791", "chapter-judgement-5227", '"independent assessment"',
           PANEL_ISSUE, "specialist-professional.json")


def independent_view(*responses):
    for response in responses:
        output = json.dumps(response)
        assert not [marker for marker in PRIVATE if marker in output]
        brief = response["briefing"]
        assert brief["view"] == "independent-review"
        assert brief["commission"]["original"] == "台灣類股輪動與 AI 世代前後"
        assert brief["confirmed_question"] and brief["sources"]["question"]
        assert "run.json" in brief["execution_receipts"].values()
        assert brief["manuscript"]["source"] == "papers/v1/main.tex"
        assert not {"handoff", "evidence_history", "decision_record", "professional"} & set(brief)


def finish(go, task, *files):
    return go("finish", "reviewed fixture", actor=task["actor"], task=task["seq"], files=files)


def admit(root, go):
    go("intake", "journal 台灣類股輪動與 AI 世代前後", deliverable="paper")
    docs = evidence()
    for stage in ("screen", "defense"):
        for entry in docs[stage]["reviews"]:
            entry.update(venue="method fits fixture audience")
    claim = row("unit population limit uncertainty distinguishing_test decision_rule "
                "measurement_value information_loss", lens="description", strongest_rival="y")
    for stage in ("comparison", "brief"):
        docs[stage]["claim"] = claim
    for stage in ("challenge", "defense"):
        docs[stage]["decision_rule"] = claim["decision_rule"]
    docs["defense"]["rival_assessment"] = "second method loses magnitudes"
    for stage in d.admission.STEPS:
        if stage == "choice":
            prompt = go("ask", "請選擇 A 或 B。", learner="student", task=screen)
            reply = go("reply", "我選 A。", actor="student", task=prompt["seq"])
            go("select", "A", task=reply["seq"])
            continue
        task = go("advance", actor="reader" if stage in ("screen", "defense") else "author")
        if stage == "screen":
            screen = task["seq"]
        assert task["automatic"] and task["stage"] == stage
        data = dict(docs[stage], level="journal", stage=stage, choice="A")
        note = root / f"{stage}.md"
        note.write_text("fixture " + stage)
        finish(go, task, save(root / f"{stage}.admission.json", data), note)
    outlet = go("advance")
    assert outlet["article_step"] == "outlet" and outlet["skill"] == "journal-fit"
    write_json(root/"comparison.json", comparison())
    finish(go, outlet, root/"comparison.json")


def empirical(root, go):
    graph = go("advance")
    package = Package(root)
    write(package.source)
    package.sha = digest(package.source)
    index = index_row(package.source)
    claim = index.split()[-1]
    package.data.update(source_sha256=package.sha, claim_id=claim)
    (root/"index.md").write_text(index)
    finish(go, graph, root/"index.md", package.source)
    run = go("advance", actor="agent-a")
    package.run("claim", attempt=claim)
    diagnostics = save(root/"coverage-diagnostics.json", dict(
        kind="non-estimation", claim_id=claim, rationale="record counts only",
        basis=dict(file="counts.txt", line=1, excerpt="4 records")))
    package.data["outputs"].append(dict(path=str(diagnostics), sha256=digest(diagnostics)))
    package.run("seal", attempt=claim)
    finish(go, run, package.receipt, root/f".receipts/{claim}.json")
    panel = go("advance", actor="reader")
    axes = {k: dict(verdict="pass", page=1, quote=claim, locator="claim",
                    evidence=k+" finding", consequence="limited", challenge="check") for k in review.AXES}
    axes["evidence"].update(quote="4 out of 4 present", observation=dict(
        output_sha256=digest(package.output), line=1, excerpt="4 records", implication="all accounted for"))
    raw = save(root/"reader.json", dict(reviewer="reader", axes=axes, target_sha256=digest(package.receipt)))
    path = save(root/"result-check.json", review.check(package.receipt, "agent-a", [raw], require_evidence=True))
    finish(go, panel, raw, path)


def assemble(root, go, installed, previous=None):
    folder = root/"papers"/("v2" if previous else "v1")
    folder.mkdir(parents=True)
    artifacts = book(folder, installed=installed, revision="Clarified scope" if previous else "")
    draft = go("advance", actor="Writer")
    assert draft["article_step"] == "draft" and draft["skill"] == "research-writing"
    if previous:
        assert draft["revision_draft"] == previous["seq"] and draft["unresolved"] == ["C1", PANEL_ISSUE]
        assert draft["automatic"] and draft["revision_draft"] in draft["depends"]
        assert "papers/v1/1-citation-audit.md" in draft["inputs"]
    finish(go, draft, *next(artifacts))
    reader = go("advance", actor="R0")
    assert reader["article_step"] == "chapters" and reader["skill"] == "research-review"
    go("finish", "chapter-judgement-5227", actor="R0", task=reader["seq"], files=next(artifacts))
    writer = go("advance", actor="Writer")
    assert writer["chapter_review"] == reader["seq"] and writer["skill"] == "to-paper"
    if previous:
        assert writer["revision_of"] == previous["seq"]
        assert writer["chapter_review"] != previous["chapter_review"]
    main, ledger, _ = next(artifacts)
    pdf = folder/"main.pdf"
    with pymupdf.open() as doc:
        doc.new_page().insert_text((35, 35), main.read_text(), fontsize=8)
        doc.save(pdf)
    kwargs = {}
    metadata = {}
    if previous:
        base = root/"papers/v1"
        reply = folder/"reply.md"
        reply.write_text(PANEL_ISSUE + ": clarify scope in both sections")
        packet = save(folder/"delta.json", dict(status="changed", base=dict(sha256=digest(base/"main.tex")),
                      target=dict(sha256=digest(main))))
        kwargs.update(previous=[base/"axes.json"], previous_check=base/"panel.check.json",
                      base=base/"main.tex", base_pdf=base/"main.pdf", response=reply, packet=packet)
        metadata.update(packet_sha256=digest(packet), response_sha256=digest(reply),
                        resolved=[dict(id=PANEL_ISSUE, locator="p1", evidence="scope in both sections")])
    finish(go, writer, main, pdf, ledger, *([reply, packet] if previous else []))
    if not previous:
        go("remember", "preliminary-opinion-7791")
        independent_view(go("status", actor="specialist"))
    expert, _ = specialist(root, go, actor="specialist2" if previous else "specialist")
    if not previous:
        independent_view(expert, go("status", actor="independent"), go("briefing", actor="independent"),
                         go("checkpoint", actor="independent"), go("open", "繼續", actor="independent"))
        assert expert["application_instructions"]
        full = json.dumps(go("status", actor="Writer"))
        assert all(marker in full for marker in PRIVATE[:3])
    panel = go("advance", actor="independent")
    assert panel["checking"] == writer["seq"]
    if previous:
        recheck = go("status", actor="independent")["manuscript"]
        assert recheck["last_check_sha256"] == digest(base/"panel.check.json")
        assert recheck["open_issues"] == [PANEL_ISSUE]
        assert "papers/v1/axes.json" in recheck["previous_files"]
        assert "papers/v1/1-citation-audit.md" not in recheck["previous_files"]
    else:
        pending = go("status", actor="independent")
        waiting = go("status", actor="auditor")
        assert waiting["frontier"]["required"] == "resume" and not waiting["tasks"]
        assert waiting["briefing"]["view"] == "independent-review"
        assert not any(marker in json.dumps(waiting) for marker in PRIVATE)
        resumed = go("resume", actor="independent", task=panel["seq"])
        independent_view(panel, pending, resumed, go("checkpoint", actor="independent"))
        assert list(pending["tasks"]) == [str(panel["seq"])]
        assert resumed["briefing"] == panel["briefing"] and resumed["instructions"] == panel["instructions"]
        assert resumed["briefing"]["manuscript"]["pdf_sha256"] == digest(pdf)
        assert resumed["briefing"]["manuscript"]["author"] == "Writer"
        assert expert["seq"] in panel["depends"]
        assert "obtain independent measurements" not in json.dumps([pending, panel, resumed])
        original = main.read_bytes()
        main.write_text("changed assignment")
        assert panel["seq"] in go("status", actor="independent")["stale"]
        assert "cannot resume" in go("resume", actor="independent", task=panel["seq"], code=1)
        main.write_bytes(original)
    axes = {k: dict(verdict="pass", page=1, quote="Step0 claim about Introduction.",
                    locator="first claim", evidence=k+" finding", consequence="limited",
                    challenge="check") for k in review.AXES}
    if not previous:
        axes["evidence"].update(verdict="minor-revision", id=PANEL_ISSUE, owner="author", retest="inspect scope")
    raw = save(folder/"axes.json", dict(reviewer="independent", axes=axes,
               target_sha256=digest(main), pdf_sha256=digest(pdf), **metadata))
    h = digest(pdf)
    report = folder/"1-research-review.md"
    report.write_text("Status: complete\n"+h)
    check = review.check(main, "Writer", [raw], require_evidence=True, pdf=pdf, **kwargs)
    finish(go, panel, report, save(folder/"panel.check.json", check), raw)
    if not previous:
        independent_view(go("status", actor="auditor"))
    audit = go("advance", actor="auditor")
    if not previous:
        independent_view(audit, go("resume", actor="auditor", task=audit["seq"]))
        assert go("status")["manuscript"]["open_issues"] == [PANEL_ISSUE]
    refs = folder/"1-citation-audit.md"
    refs.write_text(("Status: complete\nDisposition: pass\nOpen-issues: none\n" if previous else
                     f"Status: partial\nDisposition: repair\nOpen-issues: C1, {PANEL_ISSUE}\n")+h)
    finish(go, audit, refs)
    return writer


def editorial(root, go, installed):
    prompt = go("prompt", actor="E")
    criteria = json.loads((installed/"research-review/assets/editor-blind.json").read_text())
    criteria.update(actor="E", question=prompt["question"], contribution_test="nearest competitor",
                    design_test="equal observation windows", rejection_test="data leakage")
    blind = save(root/prompt["output_dir"]/"1-editor-blind.json", criteria)
    go("blind", actor="E", task=prompt["task"], files=[blind])
    for op in ("briefing", "status", "checkpoint", "trace", "history"):
        recovery = go(op, actor="E")
        assert set(recovery) == {"action", "required", "instruction"}
        assert recovery["action"] == "advance"
    task = go("advance", actor="E")
    with pymupdf.open(root/"papers/v2/main.pdf") as doc:
        assert "Step0 claim about Introduction." in doc[0].get_text()
    task = go("status")["tasks"][str(task["seq"])]
    info = task["editorial"]
    assert {"R0", "Writer", "independent", "auditor"} <= set(info["excluded"])
    save(root/"inputs.json", task)
    row = call(root, installed/"research-review/scripts/editor_verdict.py", "prepare",
               "--main", info["main"], "--pdf", info["pdf"], "--blind", blind.relative_to(root),
               "--inputs", "inputs.json")
    for key, axis in row["axes"].items():
        axis.update(page=1, quote="Step0 claim about Introduction.", challenge=f"test {key}",
                    finding=f"remaining risk {key}", consequence="qualify scope", state="limited")
    for key, concern in row["concerns"].items():
        concern.update(axis="design", source="papers/v2/comparison.json", finding=key+" caveat",
                       state="limited", retest="extend sample")
    row.update(journal="fixture", closest_study="closest author and table",
               recommendation="major-revision", rationale="selection issue", next_step="check balance")
    finish(go, task, save(root/"1-editor.json", row))


def test_installed_journal_to_editor_readback(tmp_path):
    installed = tmp_path/".agents/skills"
    installer = Path(__file__).parents[1]/"scripts/install_skills.py"
    for profile in ("core", "finance-social-science"):
        run = subprocess.run([sys.executable, installer, "--target", installed, "--profile", profile],
                             capture_output=True, text=True)
        assert run.returncode == 0, run.stdout + run.stderr
    dispatch = installed/"research-assistant/scripts/dispatch.py"

    def go(op, text="", actor="A", files=(), task=0, deliverable=None, learner=None, code=0):
        args = [op, text, "--actor", actor, "--root", ".", "--journal", "ledger", "--task", str(task)]
        if deliverable:
            args.extend(["--deliverable", deliverable])
        if learner:
            args.extend(["--learner", learner])
        for path in files:
            args.extend(["--file", str(path.relative_to(tmp_path))])
        return call(tmp_path, dispatch, *args, code=code)

    admit(tmp_path, go)
    empirical(tmp_path, go)
    original = assemble(tmp_path, go, installed)
    writer = assemble(tmp_path, go, installed, previous=original)
    editorial(tmp_path, go, installed)
    binding = go("checkpoint")["checkpoint"]["binding"]
    assert "1-editor.json" in binding["evidence"]
    note = tmp_path/"read.md"
    note.write_text("professional=pass major-revision, limited discussion\n"+"\n".join(binding["evidence"].values()))
    go("readback", "qualified", actor="Writer", task=writer["seq"], files=[note])
    assert go("checkpoint")["checkpoint"]["readback"] == "current"
    (tmp_path/"papers/v2/r0-chapters.json").write_text("{}")
    assert go("checkpoint")["checkpoint"]["readback"] != "current"
