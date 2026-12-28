"""Evidence order for a new direction. A receipt proves provenance, never merit."""
import json
import re
import unicodedata

import contrast

STEPS = {
    "landscape": "survey", "gaps": "gap", "access": "data", "options": "anchoring",
    "screen": "review", "choice": None, "question": "scope", "focused": "survey",
    "comparison": "method", "brief": "commission", "challenge": "precommit",
    "defense": "review",
}
SUPPORT = {"guide", "setup", "contract", "status", "handoff", "rights", "fact",
           "citations", "terms", "conflict", "mechanism", "measurement", "equation",
           "inference", "failure", "value", "pilot", "map", "loop", "choice", "recommend"}
LEVELS = {"course", "master", "doctoral", "journal", "proposal", "other"}


def need_intake(text):
    return (re.search(r"新手|從零|不會寫|沒寫過|沒(?:有)?經驗|不知道怎麼|沒題目|"
                      r"beginner|never written|no topic|from scratch", text, re.I)
            and re.search(r"論文|計[畫劃]書|thesis|dissertation|proposal", text, re.I))


def progress(events, tasks, stale):
    start = next((e for e in reversed(events) if e.get("op") == "intake"), None)
    if not start:
        return {}
    if any(e.get("action") == "reassess-scope" for e in events[start["seq"]:]):
        return dict(next="intake", need=None, intake=start["seq"], completed={}, approved=False)
    state = dict(level=start["level"], direction=start["text"], intake=start["seq"],
                 completed={}, options=[], choice=None, next="landscape", approved=False)
    for e in events[start["seq"]:]:
        step = state["next"]
        if step == "choice" and e["op"] == "select":
            state.update(choice=e["text"], next="question", selection=e["seq"])
        if e["op"] != "finish":
            continue
        task = tasks[e["task"]]
        if task.get("stage") != step or task.get("intake") != start["seq"]:
            continue
        if task["seq"] in stale or task["status"] == "replace":
            state["revise"] = step
            continue
        receipt = e["receipt"]
        if step in ("screen", "defense") and receipt.get("verdict") == "revise":
            state["revise"] = receipt["return_to"]
            state["reason"] = receipt["reason"]
            for key in list(STEPS)[list(STEPS).index(state["revise"]):]:
                state["completed"].pop(key, None)
            state["next"] = state["revise"]
            if list(STEPS).index(state["next"]) <= list(STEPS).index("screen"):
                state.update(choice=None, options=[])
            continue
        state.pop("revise", None)
        state.pop("reason", None)
        state["completed"][step] = task["seq"]
        if step == "screen":
            state["options"] = receipt["eligible"]
        state["next"] = (list(STEPS) + ["ready"])[list(STEPS).index(step)+1]
    state["need"] = STEPS.get(state["next"])
    return state


def explicit_choice(text, option, options):
    """Recognize an affirmative selection. Ambiguity stays a conversation."""
    answer = unicodedata.normalize("NFKC", text).strip().casefold()
    if option.casefold() in ("continue", "yes", "ok"):
        return False
    code = re.escape(option.casefold())
    match = re.fullmatch(
        rf"(?:(?:我(?:要)?選(?:擇)?|我決定選|i (?:choose|pick|select))\s*(?:方案\s*)?)?"
        rf"{code}(?:\s*方案)?(?:[。.,!]\s*(.*))?", answer, flags=re.S)
    if not match:
        return False
    reason = match[1]
    if not reason:
        return True
    if not re.match(r"因為|理由|我(?:比較)?(?:好奇|想知道|想了解|想看)|because\b", reason):
        return False
    if re.search(r"先不|暫|等一下|等等|如果|但是|但我|不確定|更改|改選|取消|還是選|[?]"
                 r"|\b(?:if|but|cancel|instead|maybe|wait)\b", reason):
        return False
    return not any(re.search(r"(?<![a-z0-9])" + re.escape(k.casefold()) +
                             r"(?![a-z0-9])", reason) for k in options)


def check_choice(events, state, reply, option):
    if state["next"] != "choice" or option not in state["options"]:
        raise ValueError("choose a reviewed option")
    screen = state["completed"]["screen"]
    record = next(e for e in events if e["op"] == "finish" and e["task"] == screen)
    if state["level"] in ("master", "doctoral", "journal", "proposal"):
        if "contrast_test" not in record["receipt"]:
            raise ValueError("reopen intake: legacy screen lacked a measurement contrast")
    responses = {e["seq"]: e for e in events if e["op"] == "reply" and "topic" not in e}
    if reply not in responses or responses[reply]["task"] <= next(
            e["seq"] for e in events if e["op"] == "finish" and e["task"] == screen):
        raise ValueError("ask after review and cite the answer")
    if not explicit_choice(responses[reply]["text"], option, state["options"]):
        raise ValueError("confirm the exact option ID before selection")


def require(row, keys):
    if not isinstance(row, dict) or any(not isinstance(row.get(k), str)
            or row[k].strip().lower() in ("", "-", "?", "tbd", "todo", "n/a") for k in keys.split()):
        raise ValueError("supply substantive text for " + keys)


def records(doc, name, fields, minimum=1):
    rows = doc.get(name)
    if not isinstance(rows, list) or len(rows) < minimum:
        raise ValueError("missing evidence in " + name)
    for row in rows:
        require(row, fields)
    return rows


def unique(rows, field):
    values = {re.sub(r"\W+", "", r[field].casefold()) for r in rows}
    if "" in values or len(values) != len(rows):
        raise ValueError("duplicate or empty " + field)


def verify(path, stage, state, tasks):
    doc = json.loads(path.read_text(encoding="utf-8"))
    require(doc, "stage level")
    if doc["stage"] != stage or doc["level"] != state["level"]:
        raise ValueError("wrong stage or level")
    def prior(key):
        return tasks[state["completed"][key]]["result"]["receipt"]
    if state["choice"] and doc.get("choice") != state["choice"]:
        raise ValueError("carry the actual choice")
    if stage in ("landscape", "focused"):
        require(doc, "synthesis disagreement limits stopping")
        rows = records(doc, "searches", "source query date result", 2)
        if len({r["source"].casefold() for r in rows}) < 2:
            raise ValueError("triangulate search channels")
        rows = records(doc, "works", "family url access locator method finding limitation", 2)
        unique(rows, "family")
        unique(rows, "url")
        if any(r["access"] not in ("full", "abstract") for r in rows):
            raise ValueError("bibliographic records cannot support findings")
        if stage == "focused":
            require(doc, "delta")
    elif stage == "gaps":
        rows = records(doc, "gaps", "id closest known unknown stakes killer")
        unique(rows, "id")
        families = {r["family"] for r in prior("landscape")["works"]}
        if any(r["closest"] not in families for r in rows):
            raise ValueError("cite a surveyed family")
    elif stage == "access":
        rows = records(doc, "routes", "id source probe coverage rights bias fallback")
        unique(rows, "id")
    elif stage == "options":
        rows = records(doc, "options",
                       "id title question target gap route theory method rival risk cost explanation", 2)
        if any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,15}", r["id"]) for r in rows):
            raise ValueError("use short option codes such as A, B or C")
        for k in ("id", "question", "target"):
            unique(rows, k)
        for key, source, field in (("gap", "gaps", "gaps"), ("route", "access", "routes")):
            if any(r[key] not in {a["id"] for a in prior(source)[field]} for r in rows):
                raise ValueError("unknown " + key)
        require(doc, "contrast")
    elif stage in ("screen", "defense"):
        require(doc, "reason verdict")
        rows = records(doc, "reviews", "id contribution level_fit inference alternative weakness disposition")
        unique(rows, "id")
        expected = {r["id"] for r in prior("options")["options"]} if stage == "screen" else {state["choice"]}
        if {r["id"] for r in rows} != expected or any(
                r["disposition"] not in ("offer", "return") for r in rows):
            raise ValueError("judge every target")
        eligible = [r["id"] for r in rows if r["disposition"] == "offer"]
        if doc["verdict"] == "revise":
            key = doc.get("return_to")
            if key not in state["completed"] or key == "screen":
                raise ValueError("name the earlier stage to redo")
        elif doc["verdict"] != "recommend" or doc.get("recommendation") not in eligible:
            raise ValueError("no supported recommendation")
        if stage == "screen" and state["level"] in ("master", "doctoral", "journal", "proposal"):
            contrast.validate(prior("options"), prior("landscape"), doc)
        return dict(doc, eligible=eligible)
    elif stage == "question":
        require(doc, "question limits decision")
    elif stage == "comparison":
        rows = records(doc, "methods", "name target assumptions diagnostics rival failure", 2)
        unique(rows, "name")
        require(doc, "selected reason baseline sensitivity")
        if doc["selected"] not in {r["name"] for r in rows}:
            raise ValueError("justify one of the compared methods")
    elif stage == "brief":
        require(doc, "question contribution design limits")
        if doc["design"] != prior("comparison")["selected"]:
            raise ValueError("method changed, reopen comparison")
    elif stage == "challenge":
        require(doc, "counterevidence stopping repair")
    return doc
