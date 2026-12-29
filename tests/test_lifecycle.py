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
    call("intake", "journal article on education", modules=["none"])
    new = call("advance", "")
    assert new["stage"] == "landscape" and new["lifecycle"] == 3
    report = call("trace")
    assert [t["status"] for t in report["tasks"]] == ["fail", "finish", "pending"]
    assert report["automatic"] == 3 and not report["native_selection_verified"]
    assert not report["academic_approval"] and not report["submission_authorized"]
    check.write_text("changed")
    assert call("trace")["tasks"][1]["stale"]
