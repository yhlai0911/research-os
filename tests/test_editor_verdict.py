"""A complete or unfavorable opinion stays distinct from permission to submit."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pymupdf
import pytest

from test_continuity import d


def test_blind_directory_is_relative_and_does_not_list_other_files(tmp_path):
    assert d.lifecycle.blind_directory(tmp_path) == "."
    config = tmp_path / ".research/config.yaml"
    config.parent.mkdir()
    config.write_text("canonical:\n  reviews: private/round 2\n")
    folder = tmp_path / "private/round 2"
    folder.mkdir(parents=True)
    (folder / "old-verdict.md").write_text("Prior decision")
    assert d.lifecycle.blind_directory(tmp_path) == "private/round 2"


@pytest.mark.parametrize("folder", ["..", "outside-link", "missing", "null", "[]", "''"])
def test_blind_directory_never_suggests_invalid_destinations(tmp_path, folder):
    config = tmp_path / ".research/config.yaml"
    config.parent.mkdir()
    config.write_text(f"canonical:\n  reviews: {folder}\n")
    (tmp_path / "outside-link").symlink_to(tmp_path.parent, target_is_directory=True)
    with pytest.raises(ValueError, match="reviews directory"):
        d.lifecycle.blind_directory(tmp_path)


SKILL = Path(__file__).resolve().parents[1] / "skills/primitives/research-review"
TOOL = SKILL / "scripts/editor_verdict.py"
editor = runpy.run_path(str(TOOL))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


@pytest.fixture
def opinion(tmp_path):
    evidence = {}
    args = dict(actor="E", question="Can waiting explain the difference?",
                excluded=["A", "P", "C"], evidence=evidence, concerns=["D1"])
    blind = "v2-editor-blind.json"
    criteria = json.loads((SKILL / "assets/editor-blind.json").read_text())
    criteria.update(actor="E", question=args["question"], contribution_test="nearest competitor",
                    design_test="equal observation windows", rejection_test="data leakage")
    save(tmp_path / blind, criteria)
    stamp = editor["blind"](tmp_path, blind, actor="E", question=args["question"],
                             excluded=args["excluded"])
    args["blind_sha256"] = stamp["blind_sha256"]
    with pymupdf.open() as doc:
        for line in ("study objectives", "outcome data"):
            doc.new_page().insert_text((100, 100), line)
        doc.save(tmp_path / "main.pdf")
    pdf_sha = editor["digest"]((tmp_path / "main.pdf").read_bytes())
    (tmp_path / "main.tex").write_text("study objectives\noutcome data")
    for n, suffix in enumerate(editor["REPORTS"]):
        name = "v2" + suffix
        label = "PDF SHA-256: " if n == 0 else "main.pdf SHA-256 "
        data = f"Status: complete\n{label}{pdf_sha}\n# Reader {n}\n".encode()
        (tmp_path / name).write_bytes(data)
        evidence[name] = editor["digest"](data)
    row = editor["prepare"](tmp_path, "main.tex", "main.pdf", blind, evidence=evidence,
                            concerns=args["concerns"])
    for i, (key, axis) in enumerate(row["axes"].items()):
        axis.update(page=1 + i % 2, quote="study objectives" if not i % 2 else "outcome data",
                    challenge=f"test {key}", finding=f"remaining risk {key}",
                    consequence="qualify scope", state="limited")
    row["concerns"]["D1"].update(axis="design", source="v2-research-review.md",
                                 finding="window too short", state="open", retest="extend sample")
    row.update(journal="target", closest_study="closest author and table",
               recommendation="major-revision", rationale="selection issue",
               next_step="check balance")
    return args, row


def submit(tmp_path, opinion):
    args, row = opinion
    save(tmp_path / "v2-editor.json", row)
    return editor["check"](tmp_path, "main.tex", "main.pdf", "v2-editor.json", **args)


def test_editor_report_is_advisory(tmp_path, opinion):
    args, row = opinion
    result = submit(tmp_path, opinion)
    assert result["recommendation"] == "major-revision"
    assert result["open_items"] == ["D1"]
    assert result["advisory_only"]
    for name in ("academic_approval", "submission_authorized", "identity_authenticated",
                 "merit_verified"):
        assert result[name] is False
    for recommendation in editor["OPTIONS"]:
        row["recommendation"] = recommendation
        other = submit(tmp_path, opinion)
        assert other["recommendation"] == recommendation
        assert other["open_items"] == ["D1"] and not other["submission_authorized"]
        assert other["recommendation_conflict"] is (recommendation == "consider-submission")
    save(tmp_path / "inputs.json", args)
    cmd = [sys.executable, str(TOOL), "--root", str(tmp_path), "--main", "main.tex",
           "--pdf", "main.pdf", "--inputs", "inputs.json"]
    check = subprocess.check_output(cmd + ["check", "--report", "v2-editor.json"])
    assert json.loads(check) == other
    form = subprocess.check_output(cmd + ["prepare", "--blind", row["blind"]])
    template = json.loads(form)
    assert template["evidence"] == args["evidence"]
    assert template["recommendation"] == ""
    assert set(template["concerns"]) == {"D1"}
    assert all(not a["finding"] for a in template["axes"].values())


@pytest.mark.parametrize("actor", ["A", " p ", "Ｃ", "Self"])
def test_editor_must_be_new(tmp_path, opinion, actor):
    args, row = opinion
    record = tmp_path / row["blind"]
    save(record, {**json.loads(record.read_text()), "actor": actor})
    with pytest.raises(ValueError, match="fresh editor"):
        editor["blind"](tmp_path, row["blind"], actor=actor, question=args["question"],
                        excluded=args["excluded"])


@pytest.mark.parametrize(("field", "message"), [
    ("question", "original question"), ("blind_sha256", "frozen blind"),
    ("actor", "fresh editor")
])
def test_editor_does_not_rebind_identity(tmp_path, opinion, field, message):
    opinion[0][field] = "other"
    with pytest.raises(ValueError, match=message):
        submit(tmp_path, opinion)


@pytest.mark.parametrize(("name", "message"), [
    ("main.pdf", "manuscript"), ("main.tex", "manuscript"),
    ("v2-editor-blind.json", "frozen blind"), ("v2-citation-audit.md", "stale"),
    ("v2-research-review.md", "stale")
])
def test_editor_rehashes_each_input(tmp_path, opinion, name, message):
    with (tmp_path / name).open("ab") as f:
        f.write(b"\n")
    with pytest.raises(ValueError, match=message):
        submit(tmp_path, opinion)


def test_wrong_version_of_citation_report(tmp_path, opinion):
    args, row = opinion
    path = tmp_path / "v2-citation-audit.md"
    data = ("Status: complete\nPDF: " + "a"*64 + "\nBase PDF: " + row["pdf_sha256"]).encode()
    path.write_bytes(data)
    args["evidence"][path.name] = editor["digest"](data)
    with pytest.raises(ValueError, match="PDF digest"):
        submit(tmp_path, opinion)


def test_editor_needs_both_reviews(tmp_path, opinion):
    del opinion[0]["evidence"]["v2-research-review.md"]
    with pytest.raises(ValueError, match="both current"):
        submit(tmp_path, opinion)


@pytest.mark.parametrize(("change", "message"), [
    (lambda x: x["axes"].pop("venue"), "six editorial axes"),
    (lambda x: x["axes"]["depth"].update(page=2), "PDF page"),
    (lambda x: x["axes"]["depth"].update(page=True), "PDF page"),
    (lambda x: x["axes"]["evidence"].update(quote="unseen"), "PDF page"),
    (lambda x: x["axes"]["design"].update(finding=x["axes"]["depth"]["finding"]), "distinct"),
    (lambda x: x["axes"]["rejection"].update(challenge=""), "challenge"),
    (lambda x: x["concerns"].clear(), "carried concern"),
    (lambda x: x["concerns"]["D1"].update(source="unbound.md"), "frozen evidence"),
    (lambda x: x["concerns"]["D1"].update(retest="TODO"), "retest"),
    (lambda x: x.update(evidence={}), "exact assigned"),
    (lambda x: x.update(recommendation="accepted"), "recommendation"),
    (lambda x: x.update(blind="../v2-editor-blind.json"), "in-project"),
])
def test_editor_readback_cannot_skip_checks(tmp_path, opinion, change, message):
    change(opinion[1])
    with pytest.raises(ValueError, match=message):
        submit(tmp_path, opinion)


def test_duplicate_fields_and_unblinded_template(tmp_path, opinion):
    args, row = opinion
    path = tmp_path / row["blind"]
    saved = path.read_text()
    path.write_text('{"actor":"E",' + saved[1:])
    with pytest.raises(ValueError, match="duplicate"):
        submit(tmp_path, opinion)
    save(path, {**json.loads(saved), "prejudged": "accept"})
    with pytest.raises(ValueError, match="three distinct"):
        submit(tmp_path, opinion)


def test_render_preserves_contrary_findings_and_rechecks_pdf(tmp_path, opinion):
    args, row = opinion
    row.update(recommendation="consider-submission", rationale="Reader [example](link) <script>")
    result = submit(tmp_path, opinion)
    save(tmp_path / "inputs.json", {"editorial": args})
    cmd = [sys.executable, str(TOOL), "render", "--root", str(tmp_path), "--main", "main.tex",
           "--pdf", "main.pdf", "--inputs", "inputs.json", "--report", "v2-editor.json"]
    text = subprocess.check_output(cmd).decode()
    assert "可考慮送審" in text and "需複核" in text and "待處理" in text
    assert "[example]" not in text and "<script>" not in text
    for item in [args["question"], *[x["finding"] for x in row["axes"].values()],
                 row["concerns"]["D1"]["retest"], result["report_sha256"]]:
        assert item in text
    (tmp_path / "main.pdf").write_bytes(b"%PDF- superseded")
    invalid = subprocess.run(cmd, capture_output=True)
    assert invalid.returncode == 2 and not invalid.stdout


def test_extractor_fallback_and_missing_extractor(tmp_path, opinion, monkeypatch):
    monkeypatch.setitem(sys.modules, "pymupdf", None)
    def extract(command, *, input, **opts):
        assert command[0] == "pdftotext" and input.startswith(b"%PDF-")
        return subprocess.CompletedProcess(command, 0, b"study objectives\foutcome data\f")
    monkeypatch.setattr(subprocess, "run", extract)
    assert submit(tmp_path, opinion)["recommendation"] == "major-revision"

    def missing(*args, **kwargs):
        raise FileNotFoundError
    monkeypatch.setattr(subprocess, "run", missing)
    with pytest.raises(ValueError, match="pymupdf or pdftotext"):
        submit(tmp_path, opinion)


@pytest.fixture
def reviewed(tmp_path, opinion, monkeypatch):
    """Use real frozen reports. Isolate the post-review transitions from package planning."""
    args, form = opinion
    form["recommendation"] = "reject"
    decision = submit(tmp_path, opinion)
    tasks = {}

    def task(seq, actor, **attrs):
        tasks[seq] = dict(seq=seq, actor=actor, status="finish", depends=[], **attrs)

    task(1, "guide", result=dict(receipt=dict(question="Are comparable hours observed?")))
    task(2, "chair", result=dict(panel=dict(reviewers=["Panel 2"])))
    depth = dict(source="main.tex", open=False, ledger="depth.json",
                 journal=dict(outlet="example journal", warnings=[], unresolved=[],
                              chapter_reviewers=["R0"]))
    task(3, "W", result=dict(depth=depth, files={"main.pdf": form["pdf_sha256"], "depth.json": "d"*64}))
    checks = {}
    for i, (name, digest) in enumerate(args["evidence"].items()):
        need = ("review", "citations")[i]
        finding = dict(report=name, status="complete", verdict="pass")
        checks[need] = finding
        task(4+i, ("P", "C")[i], checking=3, need=need, result=dict(finding=finding, files={name: digest}))
    task(7, "E", editor_for=3, result=dict(editor=decision))
    draft = dict(task=3, action="read-findings", pdf="main.pdf", checks=checks, next=None, open_issues=[])
    gate = dict(next="ready", lifecycle=3, deliverable="paper", level="journal", intake=0,
                completed=dict(question=1, defense=2), direction=args["question"], need=None)
    monkeypatch.setattr(d.continuation.article, "plan", lambda *args: {})
    monkeypatch.setattr(d.continuation, "empirical", lambda *args: d.continuation.inspect("paper"))
    monkeypatch.setattr(d.continuation.article, "chapters", lambda step, *args: step)
    return dict(tasks=tasks, admission=gate, manuscript=draft, stale=[], pending=[], waiting=[], field={},
                decisions=[dict(actor="Student")], briefing={"secret": "prior reviewer opinion"},
                blind=dict(seq=6, actor="E", valid=True, path=form["blind"], blind_sha256=args["blind_sha256"]))


@pytest.mark.parametrize("failure", ["fail", "replace", "stale"])
def test_new_blind_after_retired_editor(reviewed, failure):
    s = reviewed
    if failure == "stale":
        s["stale"] = [7]
    else:
        s["tasks"][7]["status"] = failure
    s["frontier"] = d.continuation.frontier(s)
    assert s["frontier"]["required"] == "editor-blind" and s["frontier"]["supersedes"] == 7
    for role in ("Ｅ", "panel2", "student", "W", "R0", "P", "C"):
        with pytest.raises(ValueError, match="fresh editor"):
            d.lifecycle.preflight(s, role)
    prompt = d.lifecycle.preflight(s, "E2")
    assert prompt["confirmed_question"] == "Are comparable hours observed?"
    assert prompt["journal"] == "example journal" and prompt["level"] == "journal"
    s["blind"].update(seq=9, actor="E2")
    pending = d.continuation.frontier(s)
    assert pending["owner"] == "E2" and pending["required"] == "editorial-assessment"
    context = d.continuation.task_briefing(pending, s)
    assert context["pdf"] == "main.pdf" and context["question"] == prompt["question"]
    assert not {"evidence", "editorial", "secret", "handoff", "excluded"} & set(context)
    assert d.continuation.task_briefing({}, s) == s["briefing"]


def test_rejection_visible_but_advisory_in_readback_and_revision(tmp_path, reviewed):
    s = reviewed
    step = s["frontier"] = d.continuation.frontier(s)
    assert step["revision_advised"] and not step["revision_required"]
    assert step["open_issues"] == ["D1"] and step["required"] == "read-findings"
    binding = d.handoff_state.target(s)
    assert binding["editorial_advice"]["recommendation"] == "reject"
    change = d.lifecycle.revise(s["tasks"], s["manuscript"], [])
    assert change["editorial_advice"] == binding["editorial_advice"]
    assert 7 in change["depends"] and "v2-editor.json" in change["files"]
    db = tmp_path / "db"
    db.touch()
    note = tmp_path / "read.md"
    event = dict(actor="W", task=3, text="Acknowledge the limited scope")
    hashes = "\n".join(binding["evidence"].values())
    for comment in ("Claim too broad", "reject D10 is out of scope", "reject D1"):
        note.write_text(comment + "\n" + hashes)
        with pytest.raises(ValueError):
            d.handoff_state.record(s, event, [note.name], tmp_path, db)
    note.write_text("reject，D1 的樣本期間太短。仍保留原稿討論。\n" + hashes)
    record = d.handoff_state.record(s, event, [note.name], tmp_path, db)
    assert record["binding"] == binding and not step["academic_approval"]


def test_revision_before_second_editor_preserves_open_items(reviewed):
    s = reviewed
    first = d.lifecycle.revise(s["tasks"], s["manuscript"], [])
    writer = s["tasks"][8] = dict(s["tasks"][3], seq=8, **{
        k: first[k] for k in ("editorial_advice", "depends")})
    next_version = dict(s["manuscript"], task=8, checks={}, pdf="revised.pdf")
    change = d.lifecycle.revise(s["tasks"], next_version, [])
    assert change["editorial_advice"]["open_items"] == ["D1"]
    assert "v2-editor.json" in change["files"] and 7 in change["depends"]
    assert change["owner"] == writer["actor"]


@pytest.mark.parametrize("need", ["review", "citations"])
def test_reader_detects_wrong_pdf_before_editor_assignment(tmp_path, opinion, need):
    name = "v2" + d.manuscript.CHECKS[need]
    current = opinion[1]["pdf_sha256"]
    path = tmp_path / name
    path.write_text(f"Status: complete\nPDF: {'0'*64}\nBase PDF: {current}")
    with pytest.raises(ValueError, match="exact PDF hash"):
        d.manuscript.finding(tmp_path, dict(checking=4, need=need, lifecycle=3),
                             {name: d.digest(path)}, dict(task=4, pdf_sha256=current))
