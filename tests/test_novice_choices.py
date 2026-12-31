"""Exercise the choice boundary with synthetic reviewed menus and real journal calls."""
import pytest

from test_admission import evidence
from test_continuity import call, d  # noqa: F401
from test_guided_recovery import study  # noqa: F401


@pytest.mark.parametrize("reply,expected", [
    ("我選這一輪的 A。", "select"),
    ("我選 A。我理解是每天都可以檢查。我選這題是因為能看到準確度。", "select"),
    ("我選 A。我選擇這個方案是因為可以驗證負結果。", "select"),
    ("我选 A。我选这题是因为有比较的基准。", "select"),
    ("我選 A。我選這題是因為還沒看 B。", None),
    ("我選 A。我選這題是因為有資料。但我想換題。", None),
    ("我選 A。我選這題是因為有資料。取消。", None),
    ("我選 A。我選這題是因為有資料才會做。", None),
    ("我選 A。如果我選這題是因為好做呢？", None),
    ("我選本輪的Ａ。我想知道換老師以後，學生是不是也比較容易缺課。請你幫我選有根據的標準，也用白話解釋一下。", "explain"),
    ("我選這次的 A。請你幫我選合適的指標。", "select"),
    ("我選這次的 A。請你幫我選合適的指標。先停。", None),
    ("我選本輪 A。我想知道是不是應該改選其他方向。", None),
    ("我選這一輪的 A。請你再幫我選一個題目。", None),
    ("我選上輪的 A。", None),
    ("我選這一輪的 A。上次是 B。", None),
    ("我選這一輪的 A。其實我不是要這個。", None)
])
def test_current_round_and_delegated_measurement(reply, expected):
    assert d.admission.choice_action(reply, "A", ["A", "B"]) == expected


ROTATION = ("我選 X。甲不漲了，換乙開始漲，這就是我想的接棒。"
            "我比較好奇 ChatGPT 出來以後，這樣輪流漲的情況有沒有變得更常見。"
            "漲多少我倒是沒那麼在意。")


@pytest.fixture
def menu(call, study):
    go, step, _ = study
    go("options")
    docs = evidence()
    for option, review, code in zip(docs["options"]["options"], docs["screen"]["reviews"], "XY"):
        option["id"] = review["id"] = code
    docs["screen"]["recommendation"] = "X"
    step("options", docs["options"])
    step("screen", docs["screen"])

    def reply(text):
        question = call("ask", "X or Y, or neither?")
        return call("reply", text, actor="student", task=question["seq"])["seq"]
    return reply


@pytest.mark.parametrize("message", [
    ROTATION,
    "我選 X。甲停止上漲，乙開始漲，這就是我的意思。",
    "我選擇方案Ｘ。\n學生換了老師之後，原本常缺席的學生會不會開始出席，這點最吸引我。",
    "我选 X。课程改变后，我好奇缺席率有没有下降。",
    "I pick option X. Students change schools midyear. I'm curious whether attendance improves.",
    "I choose X. I wonder if attendance improved. I don't care about the cost.",
])
def test_description_before_reason_keeps_original_words(call, menu, message):
    seq = menu(message)
    assert call("advance", "")["required"] == "choice"
    with pytest.raises(ValueError):
        call("select", "Y", task=seq)
    assert call("select", "X", task=seq)["op"] == "select"
    state = call("status")
    assert state["admission"]["selection_reply"] == seq
    assert state["briefing"]["learner_reply"] == message
    assert not state["frontier"]["authorization_granted"]
    assert not state["frontier"]["executed"]
    assert call("advance", "")["stage"] == "question"


@pytest.mark.parametrize("message,explanation", [
    (ROTATION + "這裡說的「換手率」是什麼意思？", "若成交十股、流通百股，換手率為一成，不能推論誰領先。"),
    ("我選 X。換了老師後，缺席率要怎麼算？", "十堂課缺一堂是百分之十，無法單憑比例解釋缺席原因。"),
    ("我選 X。請問這裡的中位數是什麼意思", "一、二、六的中位數是二，代表排序的中心，無法反映全距。"),
    ("I choose X. The groups change every year. What does the median mean?",
     "The middle of 1, 2 and 6 is 2. The group in the middle can change across years."),
])
def test_request_for_meaning_pauses_and_resumes_original_choice(call, menu, message, explanation):
    seq = menu(message)
    pending = call("advance", "")
    assert pending["required"] == "explain" and pending["question"] == message
    assert pending["reply"] == seq and not pending["authorization_granted"]
    assert call("select", "X", task=seq)["required"] == "explain"
    assert call("status")["admission"]["choice"] is None
    assert call("select", "X", task=seq, answer=explanation)["explanation"] == explanation
    assert call("briefing")["briefing"]["learner_reply"] == message
    assert call("advance", "")["stage"] == "question"


@pytest.mark.parametrize("message", [
    "X 好像可以", "這就是我想研究的。我比較喜歡 X。", "我選 X 嗎？", "X 或 Y", "我選 X。或是 Y？",
    "我選 X。因為我原本想做。現在想換題。", "我選 X。甲不漲了，換乙漲。但我還不確定。",
    "我選 X。因為資料少，先不要做。", "我選 X。因為容易。改成別的方向好了。",
    "我選 X。我想知道這樣可以嗎", "我選 X。如果資料拿得到才做。", "我選 X。除非老師反對。",
    "我選 X。你怎麼看？", "我選 X。老師同意才做。", "我选 X。如果可以才选。", "我选 X。我想换题。",
    "我選 X。這題真的適合我嗎？換手率是什麼？", "我選 X。換個題目會怎麼樣？",
    "I choose X. Because it sounds good. I've changed my mind.",
    "I pick X. I will decide later.", "I pick X. Only if the data is available.",
    "I choose X. How do I change my choice?", "I choose X. What if I pick another topic?",
    "I choose X. I'm not sure. What does the median mean?",
    "I choose X. Is that right? What does the median mean?",
    "I choose X. What is the best option?", "I choose X. How do I know this is right?",
    "I choose X. I don't think this will work.", "I choose X. I prefer a different topic.",
    "我選 X。先停一下。", "我選 X。撤銷剛才的決定。", "我選 X。按錯，請忽略。",
    "我选 X。选错了。", "我选 X。别继续。", "我选 X。请撤销。", "我选 X。作废。",
    "我选 X。当我没说。", "我选 X。请停止。", "我選 X。停。",
    "I choose X. Hold off for now.", "I choose X. I picked the wrong one.",
    "I choose X. Please undo that.", "I choose X. I take that back.", "I choose X. Never mind.",
])
def test_no_implied_decisions(message):
    assert not d.admission.explicit_choice(message, "X", ["X", "Y"])
    assert not d.admission.learner_question(message, "X", ["X", "Y"])


@pytest.mark.parametrize("message", [
    "我選 X。先別做。", "我選 X。選錯，作廢。", "I choose X. Please disregard that.",
    "我選 X。先別做。中位數是什麼意思？", "我选 X。什么是中位数？选错，作废。",
    "I choose X. What does the median mean? Please ignore my last answer.",
])
def test_withdrawal_blocks_selection_even_with_explanation(call, menu, message):
    seq = menu(message)
    for answer in (None, "中位數表示排序後的中心值。"):
        with pytest.raises(ValueError):
            call("select", "X", task=seq, answer=answer)
    assert call("advance", "")["required"] == "choice"
    assert call("status")["admission"]["choice"] is None
    assert not any(event["op"] == "select" for event in call("history"))


def test_later_doubt_invalidates_explanation(call, menu):
    first = menu("我選 X。中位數是什麼意思？")
    assert call("advance", "")["required"] == "explain"
    latest = menu("我選 X。因為本來很喜歡，現在又不確定了。")
    for seq in (first, latest):
        with pytest.raises(ValueError):
            call("select", "X", task=seq, answer="中位數表示排序後的中心值。")
    with pytest.raises(ValueError):
        call("select", "X", task=latest)
    assert call("advance", "")["required"] == "choice"
    assert not any(event["op"] == "select" for event in call("history"))


def test_article_and_returned_code_have_different_meanings(call, study):
    go, step, _ = study
    go("screen")
    screen = evidence()["screen"]
    screen["reviews"][0]["disposition"] = "return"
    screen.update(single_survivor="One offer, with the option to reopen.", recommendation="B")
    step("screen", screen)
    for message in ("I choose B. Because A is also promising.", "I choose B. Option a is better.",
                    "I choose B. I think a is better."):
        q = call("ask", "B or reopen?")
        r = call("reply", message, actor="student", task=q["seq"])
        with pytest.raises(ValueError):
            call("select", "B", task=r["seq"])
    q = call("ask", "B or reopen?")
    message = "I choose B. Classes resumed after a holiday. I want to measure absences."
    r = call("reply", message, actor="student", task=q["seq"])
    assert call("select", "B", task=r["seq"])["op"] == "select"
    assert call("briefing")["briefing"]["learner_reply"] == message
