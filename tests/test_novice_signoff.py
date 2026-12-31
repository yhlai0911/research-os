"""Exercise the named decision boundary on a real journal with synthetic menus."""
import pytest

from test_admission import evidence
from test_continuity import call, d  # noqa: F401
from test_guided_recovery import study  # noqa: F401


@pytest.fixture
def screen(call, study):
    _, step, _ = study
    call("intake", "journal 台灣產業輪動", deliverable="paper")
    docs = evidence()
    for row in docs["screen"]["reviews"]:
        row["venue"] = "local journal remit"
    for k in ("landscape", "gaps", "access", "options", "screen"):
        step(k, docs[k], level="journal")
    return call("status")["admission"]["completed"]["screen"]


def test_unrelated_answers_cannot_become_research_consent(call, screen):
    for actor in ("A", "student"):
        q = call("ask", "要參考附錄哪一頁？")
        r = call("reply", "A", actor=actor, task=q["seq"])
        with pytest.raises(ValueError, match="learner"):
            call("select", "A", task=r["seq"])
    q = call("ask", "請選擇 A 或 B。")
    r = call("reply", "我選 A。什麼是時間差？", actor="student", task=q["seq"])
    assert call("advance", "")["required"] == "choice"
    with pytest.raises(ValueError, match="learner"):
        call("select", "A", task=r["seq"], answer="兩個事件的時間間隔。")


def test_prompt_requires_current_screen_and_distinct_named_recipient(call, screen):
    for learner in (None, "Ａ", " author ", "READER", " "):
        with pytest.raises(ValueError, match="learner"):
            call("ask", "請選擇 A 或 B。", task=screen, learner=learner)
    with pytest.raises(ValueError, match="screen"):
        call("ask", "請選擇 A 或 B。", task=screen+1, learner="student")
    for text in ("請選 A。", "附件 A 跟 B 下載成功了嗎？", "Choose AB or B.",
                 "期貨與選擇權學刊附錄 A 和 B 在哪？", "Choose a date for B."):
        with pytest.raises(ValueError, match="eligible"):
            call("ask", text, task=screen, learner="student")
    assert not call("status")["waiting"]


def test_named_consent_persists_across_handoffs_and_repairs(call, screen, study):
    _, step, _ = study
    q = call("ask", "請選擇 A 或 B，或提出疑問。", task=screen, learner="student")
    for actor in ("A", "reader", "other"):
        with pytest.raises(ValueError, match="named learner"):
            call("reply", "A", actor=actor, task=q["seq"])
    r = call("reply", "我選 Ａ。什麼是時間差？", actor="student", task=q["seq"])
    with pytest.raises(ValueError, match="questioner"):
        call("select", "A", task=r["seq"], actor="student")
    assert call("select", "A", task=r["seq"])["required"] == "explain"
    call("select", "A", task=r["seq"], answer="兩次事件發生的時間間隔。")
    for i in range(6):
        call("remember", f"later note {i}")
    data = call("briefing")["briefing"]["selection_evidence"]
    assert data == r["choice_evidence"]
    assert data["screen"] == screen and data["options"] == ["A", "B"]
    for key, event in (("question", q), ("reply", r)):
        assert len(data[key]["sha256"]) == 64
        for field in ("seq", "actor", "text"):
            assert data[key][field] == event[field]
    step("question", level="journal")
    step("focused", dict(evidence()["focused"], gap_status="answered"), level="journal")
    assert "selection_evidence" not in call("briefing")["briefing"]
    assert r in call("history")


def test_replay_rechecks_question_answer_and_selected_option(call, screen, tmp_path):
    q = call("ask", "Choose A or B.", task=screen, learner="student")
    r = call("reply", "A", task=q["seq"], actor="student")
    s = call("select", "A", task=r["seq"])
    for event, replacement in ((q, "Pick A or B."), (r, "I choose A."), (s, "B")):
        history = call("history")
        history[event["seq"]-1]["text"] = replacement
        with pytest.raises(ValueError, match="changed|recorded"):
            d.project(history, tmp_path)


def test_v2_and_standalone_questions_are_unchanged(call, study):
    q = call("ask", "已經有資料了嗎？")
    call("reply", "尚未找到", task=q["seq"])
    go, _, _ = study
    go("choice")
    q = call("ask", "A or B?")
    r = call("reply", "A", task=q["seq"])
    call("select", "A", task=r["seq"])
    assert call("status")["admission"]["choice"] == "A"
