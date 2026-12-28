"""Clarify topic changes one turn at a time. Plans never authorize filesystem changes."""
import re
import unicodedata

CUE = re.compile(
    r"(?:改|換|切換|變更|修改|更換|另(?:外)?[寫開做起]|新[增開建]|調整|回到|切回|再[寫做開])"
    r".{0,16}(?:研究問題|主題|題[目名]|標題|另一篇|一篇|方向|專案|計畫案)"
    r"|換題|改題|新題目|新主題|新專案|另[寫做開]一[個篇份]|另[一個篇份]+(?:研究|論文|計[畫劃]書|專案)"
    r"|\b(?:new|another|change|switch|different|rename|return to).{0,30}"
    r"\b(?:project|topic|research question|title|thesis|paper|proposal)\b", re.I)
CHOICES = {
    "scope": [
        ("title", "只改標題", "title only"),
        ("question", "調整這篇的研究問題", "change the research question"),
        ("new", "另開一篇", "start a separate project"),
        ("switch", "切回既有專案", "resume an existing project"),
        ("idea", "先記下想法，不換題", "park an idea"),
    ],
    "reuse": [
        ("none", "全部重新開始", "start fresh"),
        ("literature", "只沿用文獻線索", "literature leads only"),
        ("data", "只沿用資料來源", "data sources only"),
        ("both", "沿用文獻線索與資料來源", "both kinds of leads"),
    ],
}
QUESTIONS = {
    "scope": ("你想怎麼處理這個題目？", "What should happen to this topic?"),
    "title": ("原研究問題不變。新標題是什麼？", "What is the new title for the same question?"),
    "question": ("這篇想改問什麼？用一句話說明即可。", "What would you like this study to ask instead?"),
    "new": ("新論文或計畫想研究什麼？只說方向也可以。", "What should the separate study explore?"),
    "switch": ("要回到哪個專案？請給名稱或位置。", "Which project should we resume? Give its name or location."),
    "idea": ("要先記下哪個想法？", "What idea should we park?"),
    "reuse": ("原專案哪些材料可以帶來重新查核？", "Which earlier leads may we recheck?"),
    "confirm": ("以上安排正確嗎？確認、重選或取消。", "Is this correct? Confirm, restart or cancel."),
}
ALIASES = {
    "只改題目": "title", "改標題": "title", "只改論文標題": "title",
    "同一篇": "question", "改研究問題": "question", "換研究問題": "question",
    "另開新專案": "new", "另寫一篇": "new", "新專案": "new", "另外寫一篇": "new",
    "舊專案": "switch", "切回舊專案": "switch", "先記下": "idea",
    "不沿用": "none", "只要文獻": "literature", "只沿用文獻": "literature",
    "只沿用資料": "data", "兩者都要": "both",
}
NEXT = {"title": "review-title-only", "question": "reassess-scope", "new": "pin-new-root",
        "switch": "pin-existing-root", "idea": "park-only"}


def prompt(state):
    stage, lang = state["stage"], state["lang"]
    options = [f"{i}. {c[lang+1]}" for i, c in enumerate(CHOICES.get(stage, []), 1)]
    question = QUESTIONS[stage][lang]
    if stage == "confirm":
        summary = []
        for k in ("scope", "reuse"):
            if k in state:
                summary.append(next(c[lang+1] for c in CHOICES[k] if c[0] == state[k]))
        question = " / ".join([*summary, state["detail"], question])
    return dict(action="ask", question=question, options=options, topic=state,
                authorization_granted=False, executed=False)


def begin(text):
    return prompt(dict(stage="scope", lang=int(not re.search(r"[\u3400-\u9fff]", text)), original=text))


def respond(previous, text):
    state = previous.copy()
    stage = state["stage"]
    answer = unicodedata.normalize("NFKC", text).casefold().strip(" .。!！")
    if answer in ("cancel", "取消", "算了", "先維持原題"):
        return dict(action="cancel", topic=state, authorization_granted=False, executed=False)
    if answer in ("restart", "重選", "重來"):
        return begin(state["original"])
    if stage in CHOICES:
        for i, (key, zh, en) in enumerate(CHOICES[stage], 1):
            names = (str(i), f"第{'一二三四五'[i-1]}個", key, zh, en)
            if answer in names or answer == unicodedata.normalize("NFKC", zh) or ALIASES.get(answer) == key:
                state[stage] = key
                state["stage"] = key if stage == "scope" else "confirm"
                return prompt(state)
        return prompt(state)
    if stage == "confirm":
        if answer not in ("確認", "確定", "對", "同意", "confirm", "yes"):
            return prompt(state)
        return dict(action=NEXT[state["scope"]], topic=state, executed=False,
                    authorization_granted=False, carry_results=False)
    if answer in ("", "隨便", "不知道", "都可以", "不確定", "not sure", "yes", "確認"):
        return prompt(state)
    state.update(detail=text, stage="reuse" if stage in ("new", "question") else "confirm")
    return prompt(state)
