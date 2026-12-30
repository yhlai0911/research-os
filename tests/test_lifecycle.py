"""Entry, recovery, provenance and action classification at the actual command boundary."""
import json
import subprocess
import sys

import pytest
from test_continuity import call, d  # noqa: F401

NEW = "我第一次寫期刊論文，想寫含模型的台灣實證研究"


@pytest.mark.parametrize("words,expected", [
    (NEW, "guide"), ("想寫一份模型實證研究，我是新手", "guide"),
    ("依兩份獨立審查意見修訂完整期刊論文", "paper"),
    ("請審查我的修訂稿", "review"), ("再找人審一次", "review")
])
def test_intent(words, expected):
    assert d.choose(words)["need"] == expected


def test_ambiguous_orders():
    assert d.choose("修訂完整論文再找人審一次")["action"] == "clarify"


@pytest.mark.parametrize("status,decision,issues,eligible", [
    ("partial", "repair", ["paper-1, ref-2"], True),
    ("complete", "repair", ["ref-2"], True),
    ("complete", "pass", ["none"], True),
    ("partial", "repair", ["none"], False),
    ("partial", "repair", [], False),
    ("partial", "repair", ["A", "B"], False),
    ("partial", "blocked", ["ref-2"], False),
    ("blocked", "repair", ["ref-2"], False),
    ("complete", "unresolved", ["ref-2"], False),
])
def test_citation_repair_needs_named_findings_and_a_panel(status, decision, issues, eligible):
    panel = dict(status="complete", verdict="minor-revision")
    audit = dict(status=status, verdict=decision, citation_issues=issues)
    assert d.lifecycle.can_revise(dict(review=panel, citations=audit)) is eligible
    assert not d.lifecycle.can_revise(dict(citations=audit))
    for key,value in (("status", "partial"), ("verdict", "reject"), ("verdict", "blocked")):
        assert not d.lifecycle.can_revise(dict(review={**panel, key:value}, citations=audit))


def test_fixed_scope_survives_new_handoffs(call):
    fixed = ["local data", "event timing"]
    with pytest.raises(ValueError, match="intake"):
        call("ask", "choose?", requirements=fixed)
    with pytest.raises(ValueError):
        call("intake", "journal local data", requirements=fixed, deliverable="paper")
    entry = call("intake", "journal study event timing using local data",
                 requirements=fixed, deliverable="paper")
    assert entry["requirements"] == fixed
    assert call("advance", "")["briefing"]["requirements"] == fixed
    assert call("checkpoint")["briefing"]["requirements"] == fixed


@pytest.mark.parametrize("request_text", [
    NEW + "。可以直接開一個新的空白專案，找合法公開的資料。先不要真的投稿。你覺得我該從哪裡開始？",
    "I have never written a journal paper. Start a new project. Don't submit the paper yet."
])
def test_local_start_preserves_publication_limit(call, request_text):
    preview = d.choose(request_text)
    assert preview.get("need") == "guide" or preview["action"] == "ask"
    assert call("start", request_text, deliverable="paper")["required"] == "confirm-new"
    task = call("start", request_text, deliverable="paper", new=True)
    assert task["text"] == request_text and task["automatic"]
    assert task["skill"] == "research-setup" and not call("trace")["submission_authorized"]


@pytest.mark.parametrize("request_text", [
    "先不要真的投稿。", "請不要開新專案。先不要投稿。", "可以開新專案嗎？先不要開。",
    "Do not start a new project. Don't publish.", "可以開新案，請勿投稿，先不要開始。"
])
def test_refusal_still_wins(call, request_text):
    assert call("start", request_text, new=True, deliverable="paper")["required"] == "confirm-new"
    assert not call("history")


def test_declined_start_does_not_create_journal(tmp_path):
    db = tmp_path / "private"
    def run(request, *flags):
        return json.loads(subprocess.check_output([sys.executable, d.__file__, "start", request,
            "--root", str(tmp_path), "--journal", str(db), "--actor", "A", *flags]))
    assert run(NEW)["required"] == "deliverable"
    assert run(NEW, "--deliverable", "paper")["required"] == "confirm-new"
    assert run("先不要開始", "--deliverable", "paper", "--new")["required"] == "confirm-new"
    (tmp_path / "existing").touch()
    assert run(NEW, "--deliverable", "paper", "--new")["required"] == "project-choice"
    assert not db.exists()


def test_start_retry_and_trace(call, tmp_path):
    first = call("start", NEW, new=True, deliverable="paper")
    assert first["skill"] == "research-setup" and first["automatic"]
    assert call("start", NEW, new=True, deliverable="paper")["required"] == "project-choice"
    call("fail", task=first["seq"])
    with pytest.raises(ValueError, match="resolve project"):
        call("intake", "journal example")
    retry = call("advance", "")
    assert retry["bootstrap"] and retry["destination"] == "paper"
    tools = d.continuation.helper("research-workspace-contract", "init_research_workspace.py")
    assert tools["receipt"](tmp_path, False, False)[1] == 0
    check = tmp_path / "checked.json"
    check.write_text("{}")
    with pytest.raises(ValueError, match="--check"):
        call("finish", task=retry["seq"], files=[check.name])
    check.write_text(json.dumps(tools["receipt"](tmp_path, False, True)[0]))
    call("finish", task=retry["seq"], files=[check.name])
    assert call("status")["frontier"]["required"] == "intake"
    with pytest.raises(ValueError, match="original request"):
        call("intake", "journal article on education", modules=["none"])
    call("intake", "journal")
    new = call("advance", "")
    assert new["stage"] == "landscape" and new["lifecycle"] == 4
    assert new["briefing"]["scope"]["commission"]["original"] == NEW
    report = call("trace")
    assert [t["status"] for t in report["tasks"]] == ["fail", "finish", "pending"]
    assert report["automatic"] == 3 and not report["native_selection_verified"]
    assert not report["academic_approval"] and not report["submission_authorized"]
    check.write_text("changed")
    assert call("trace")["tasks"][1]["stale"]
