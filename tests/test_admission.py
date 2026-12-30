"""Fictional structured smoke test. These strings are not scholarly evidence."""
import json
import pytest
from test_continuity import call, d  # noqa: F401


def row(keys, **extra):
    return {**{k: "example "+k for k in keys.split()}, **extra}


def review(ids):
    return dict(reviews=[row("contribution level_fit inference alternative weakness evidence retest replication",
                             id=k, disposition="offer", lens="description" if k=="A" else "prediction",
                             basis="membership" if k=="A" else "magnitude", anchor="a", locator="p.5")
                         for k in ids], contrast_test="case", lost_information="magnitude",
                alternative_search="prediction", reason="test reason", verdict="recommend", recommendation="A")


def evidence():
    survey = row("synthesis disagreement limits stopping",
                 searches=[row("query date result", source=k) for k in "ab"],
                 works=[row("locator method finding limitation", family=k, access="full",
                            url="https://example.org/"+k) for k in "ab"])
    return {
        "landscape": survey,
        "gaps": dict(gaps=[row("known unknown stakes killer", id="g", closest="a")]),
        "access": dict(routes=[row("source probe coverage rights bias fallback selection unchecked",
                                   verification="verified", id="r")]),
        "options": row("contrast", options=[row("title theory method rival risk cost explanation observable discarded",
                       basis="membership" if k=="A" else "magnitude", lens="description" if k=="A" else "prediction",
                       question="q"+k, target=k, gap="g", route="r", id=k) for k in "AB"]),
        "screen": review("AB"),
        "question": row("question limits decision"),
        "focused": dict(survey, delta="update", gap_status="survives",
                        counter_family="b", counterevidence="contrary result"),
        "comparison": row("reason baseline sensitivity", selected="x",
                          methods=[row("assumptions diagnostics rival failure locator adaptation",
                                       name=k, target="estimand "+k, family="a")
                                   for k in "xy"]),
        "brief": row("question contribution limits", design="x"),
        "challenge": row("counterevidence stopping repair"),
        "defense": dict(review("A"), design="x", scope_limit="only this period"),
    }


@pytest.mark.parametrize("text", ["我是新手，不會寫碩士論文", "財金碩士，完全沒寫過論文，從哪裡開始？"])
def test_beginner(call, text):
    q = call("open", text)
    assert q["intake_required"]
    assert call("open", "定題", actor="B")["action"] == "intake"


@pytest.mark.parametrize("prompt", ["定題", "研究缺口", "研究委託", "候選題目", "跑實證",
                                    "$research-1-grill", "整合全文", "選題評估", "方法", "寫作"])
def test_no_early_choice(call, prompt):
    call("intake", "master topic")
    assert call("open", prompt)["required"] == "landscape"
    pending = call("open", "查文獻")
    assert pending["stage"] == "landscape"
    assert call("open", prompt, actor="other")["required"] == "landscape"
    with pytest.raises(ValueError):
        call("intake", "course reset")


@pytest.mark.parametrize("text,need", [
    ("比較三種研究設計", "anchoring"),
    ("避免第一個設計的錨定，從同一方向獨立產生三條研究路線", "anchoring"),
    ("Compare three research designs", "anchoring"),
    ("審查文獻缺口，分別以台灣與國際最接近替代研究反駁三個主張", "gap"),
    ("review literature gaps", "gap"),
])
def test_field_prompts(text, need):
    assert d.choose(text)["need"] == need


@pytest.mark.parametrize("words", ["Ａ", "我選 A。我比較好奇原本漲得比別人多的類股，隔天還能不能繼續領先，想看看 AI 熱起來前後這件事有沒有變。",
                                   "我選擇方案Ａ。", "I choose A, because it sounds relevant."])
def test_natural_selection(words):
    assert d.admission.explicit_choice(words, "A", ["A", "B"])


@pytest.mark.parametrize("words", ["先選A", "繼續", "我選 B", "我選A或B", "A?", "我選A，但我不確定",
                                   "我選A。因為想比較B", "我選 A。因為想了解，但我改選別的",
                                   "I choose A, because maybe", "不是 A", "AI", "我選A。等等"])
def test_no_accidental_selection(words):
    assert not d.admission.explicit_choice(words, "A", ["A", "B"])


def test_novice_choice_and_embedded_research_question():
    choose = d.admission.explicit_choice
    for phrase in ("我想選 A。我想知道近月和次月各自怎麼變，才會讓價差縮小。請帶我用這個問題繼續寫。",
                   "我選 A。我想了解價差縮小時，近月和次月的價格各自怎麼變。"):
        assert choose(phrase, "A", ["A", "B"])
        assert not choose(phrase + "但我不確定。", "A", ["A","B"])
    assert not choose("我想選 A 或 B。", "A", ["A","B"])
    assert not choose("我想選 A，可以嗎？", "A", ["A","B"])


def test_combined_gap_request():
    assert d.choose("先找文獻，再審查文獻缺口")["action"] == "clarify"


def test_direction_change(call):
    call("intake", "master old")
    q = call("open", "我想換題")
    for text in ["2", "現在想探討不同問題", "1", "確認"]:
        q = call("reply", text, task=q["seq"])
    assert call("open", "查文獻")["action"] == "intake"
    call("intake", "master new")
    assert call("status")["admission"]["next"] == "landscape"


def test_order(call, tmp_path):
    call("intake", "master topic")
    def run(stage, doc=None):
        assert call("status")["admission"]["next"] == stage
        need = d.admission.STEPS[stage]
        prompt = "$"+d.RULES[need]["skill"]
        who = "A"
        if need == "review":
            with pytest.raises(ValueError):
                call("open", prompt)
            who = "R"
        t = call("open", prompt, actor=who)
        f = tmp_path/(str(t["seq"])+".admission.json")
        f.write_text(json.dumps(dict(doc or evidence()[stage], choice="A", stage=stage, level="master")))
        artifact = tmp_path/(str(t["seq"])+".md")
        artifact.write_text("synthetic " + stage)
        try:
            call("finish", actor=who, files=[f.name, artifact.name], task=t["seq"])
        except ValueError:
            call("fail", actor=who, task=t["seq"])
            raise
        return f
    bad = evidence()["landscape"]
    bad["works"][0]["family"] = "b"
    with pytest.raises(ValueError):
        run("landscape", bad)
    f = run("landscape")
    bad = evidence()["gaps"]
    bad["gaps"][0]["closest"] = "missing"
    with pytest.raises(ValueError):
        run("gaps", bad)
    run("gaps")
    run("access")
    bad = evidence()["options"]
    bad["options"][0]["target"] = "B"
    with pytest.raises(ValueError):
        run("options", bad)
    run("options")
    same = review("AB")
    same["reviews"][1]["basis"] = "membership"
    with pytest.raises(ValueError, match="measurement disagreement"):
        run("screen", same)
    unlinked = review("AB")
    unlinked["reviews"][1]["anchor"] = "absent"
    with pytest.raises(ValueError, match="nearest surveyed"):
        run("screen", unlinked)
    run("screen", dict(review("AB"), verdict="revise", return_to="options"))
    run("options")
    run("screen")
    assert call("open", "定題")["required"] == "choice"
    for answer in ("continue", "A"):
        q = call("ask", "A or B?")
        r = call("reply", answer, actor="user", task=q["seq"])
        if answer != "A":
            with pytest.raises(ValueError):
                call("select", "A", task=r["seq"])
    call("select", "A", task=r["seq"])
    for k in ("question", "focused", "comparison", "brief", "challenge"):
        run(k)
    assert call("open", "跑實證")["required"] == "defense"
    run("defense", dict(review("A"), verdict="revise", return_to="comparison"))
    for k in ("comparison", "brief", "challenge", "defense"):
        run(k)
    assert call("status")["admission"]["next"] == "ready"
    assert call("open", "跑實證")["need"] == "execute"
    f.write_text("edited")
    assert call("status")["admission"]["next"] == "landscape"
    assert call("open", "整合全文", actor="B")["required"] == "landscape"
