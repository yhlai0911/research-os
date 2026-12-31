"""Evidence order for a new direction. A receipt proves provenance, never merit."""
import hashlib
import json
import re
import unicodedata

import contrast
import claim_scope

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
ADVANCED = {"master", "doctoral", "journal", "proposal"}
LEVEL_TEST = {"master": "replication", "doctoral": "originality",
              "journal": "venue", "proposal": "feasibility"}


def need_intake(text):
    if (re.search(r"實證研究|empirical study", text, re.I)
            and re.search(r"《[^》]+》|target journal|期刊投稿", text, re.I)):
        return True
    return (re.search(r"新手|從零|不會寫|沒寫過|沒(?:有)?經驗|不知道怎麼|沒(?:有)?題目|"
                      r"第一次寫|只(?:有|知道).{0,8}方向|還沒定題|題目還沒定|從哪裡開始|"
                      r"beginner|never written|no topic|from scratch|first (?:thesis|dissertation|proposal)", text, re.I)
            and re.search(r"論文|計[畫劃]書|期刊|學刊|實證研究|thesis|dissertation|proposal|journal paper", text, re.I))


def check_requirements(text, lifecycle, requirements):
    """Retain the excerpts explicitly marked as fixed by the intake actor."""
    if requirements is None or requirements == []:
        return []
    if lifecycle < 3 or not isinstance(requirements, list):
        raise ValueError("use --require only on a lifecycle 3 intake")
    parts = text.split(maxsplit=1)
    fixed = []
    for excerpt in requirements:
        excerpt = excerpt.strip() if isinstance(excerpt, str) else ""
        if not excerpt or len(parts) != 2 or excerpt not in parts[1]:
            raise ValueError("each requirement must be a literal excerpt of the confirmed direction")
        if excerpt in fixed:
            raise ValueError("duplicate requirement")
        fixed.append(excerpt)
    return fixed


def progress(events, tasks, stale):
    start = next((e for e in reversed(events) if e.get("op") == "intake"), None)
    if not start:
        return {}
    if any(e.get("action") == "reassess-scope" for e in events[start["seq"]:]):
        return dict(next="intake", need=None, intake=start["seq"], completed={}, approved=False)
    state = dict(level=start["level"], direction=start["text"], intake=start["seq"],
                 protocol=start.get("protocol", 1),
                 lifecycle=start.get("lifecycle", 0),
                 deliverable=start.get("deliverable"),
                 completed={}, options=[], choice=None, next="landscape", approved=False)
    if start.get("commission"):
        state["commission"] = start["commission"]
    if start.get("requirements"):
        version = 4 if "commission" in state else state["lifecycle"]
        state["requirements"] = check_requirements(start["text"], version, start["requirements"])
    for e in events[start["seq"]:]:
        step = state["next"]
        if step == "choice" and e["op"] == "select":
            if state["lifecycle"] >= 3:
                state["selection_evidence"] = decision(events[:e["seq"]-1], state, e["task"], e["actor"])
                reviewed = tasks[state["completed"]["screen"]]["result"]["receipt"]["reviews"]
                action = choice_action(state["selection_evidence"]["reply"]["text"], e["text"],
                                       [r["id"] for r in reviewed])
                if (e["text"] not in state["options"] or not action
                        or (action == "explain") != bool(e.get("explanation"))):
                    raise ValueError("selection does not match recorded learner choice")
            state.update(choice=e["text"], next="question", selection=e["seq"],
                         selection_reply=e.get("task"))
        if e["op"] != "finish":
            continue
        task = tasks[e["task"]]
        if task.get("stage") != step or task.get("intake") != start["seq"]:
            continue
        if task["seq"] in stale or task["status"] == "replace":
            state["revise"] = step
            continue
        receipt = e["receipt"]
        repair = e.get("repair")
        if not repair and step in ("screen", "defense") and receipt.get("verdict") == "revise":
            repair = receipt
        if repair:
            state["revise"] = repair["return_to"]
            state["reason"] = repair["reason"]
            for key in list(STEPS)[list(STEPS).index(state["revise"]):]:
                state["completed"].pop(key, None)
            state["next"] = state["revise"]
            if list(STEPS).index(state["next"]) <= list(STEPS).index("screen"):
                state.update(choice=None, options=[])
                state.pop("selection", None)
                state.pop("selection_reply", None)
                state.pop("selection_evidence", None)
            continue
        state.pop("revise", None)
        state.pop("reason", None)
        state["completed"][step] = task["seq"]
        if step == "screen":
            state["options"] = receipt["eligible"]
        state["next"] = (list(STEPS) + ["ready"])[list(STEPS).index(step)+1]
    state["need"] = STEPS.get(state["next"])
    if state["next"] == "choice":
        after = tasks[state["completed"]["screen"]]["result"]["seq"]
        reply = next((e for e in reversed(events[after:]) if e["op"] == "reply"
                      and "topic" not in e), None)
        if reply and reply["task"] > after and (state["lifecycle"] < 3 or "choice_evidence" in reply):
            reviewed = tasks[state["completed"]["screen"]]["result"]["receipt"]["reviews"]
            for option in state["options"]:
                if learner_question(reply["text"], option, [r["id"] for r in reviewed]):
                    state["pending_choice"] = dict(option=option, reply=reply["seq"],
                                                   question=reply["text"])
    return state


# Fold only the decision vocabulary. Keep the journal's original spelling intact.
CHOICE_VARIANTS = str.maketrans("选择决题个换为变别还过确没暂说虑于话释义读么请吗问犹弃错项计较会这销废误继续进执当",
                                "選擇決題個換為變別還過確沒暫說慮於話釋義讀麼請嗎問猶棄錯項計較會這銷廢誤繼續進執當")

# A stop or correction anywhere in the reply overrides even a clear first sentence.
WITHDRAWAL = re.compile(
    r"取消|撤[回銷消]|收回|作廢|不算|放棄|反悔|算了|忽略|當我沒說|不用了"
    r"|[選按打說填弄]錯|錯了|誤[選按]|先別|別(?:再)?(?:做|繼續|進行|執行)|暫|等等|等一下"
    r"|先停|停(?:下|一停|住|手)|停止(?:執行|進行|[。,.!]|$)|(?:^|[。,.!]|請|給我|立即|立刻)\s*停(?:止|[。,.!]|$)"
    r"|\b(?:withdraw|revoke|cancel|rescind|retract|undo|disregard|ignore|scratch that|forget (?:it|that)"
    r"|take (?:it|that) back|never ?mind|mistake|accidentally|by accident|wrong (?:choice|option|one)"
    r"|typo|wait|stop|halt|pause|hold (?:on|off|it|up)|on hold)\b")

# Look for changes to the decision, not changes in the phenomenon being studied.
RECONSIDER = re.compile(
    r"改(?:成|做|為|變主意|口)|(?:改|換)(?:成)?(?:一?個)?(?:主?題|方向|方案|研究|別|另|其他)"
    r"|(?:我|再|改|重|另|不|才|想|要|或)選|選(?:擇)?(?:另|別|其他)|想換|或(?:是|者|另|其他|別)"
    r"|猶豫|再想|先不|不(?:要|想|是|行|做|[,!。])"
    r"|不.{0,4}確定|沒.{0,3}(?:想好|想清楚|決定)|不一定|不過|可是|但是|但我|還是|再(?:做)?決定|再說"
    r"|保留|前提|取決於|考慮|除非|只要|要是|的話|才(?:會|要|做|行|可以)"
    r"|\b(?:(?:chang(?:e[ds]?|ing)|switch(?:ing)?) (?:my |the )?(?:mind|topics?|choice|decision|to)"
    r"|(?:another|different|other) (?:topic|option|direction)|choose|pick|select|instead"
    r"|unsure|reconsider|maybe|unless|but|never|no|depends? on|decide later|only if|provided that"
    r"|as long as|on second thought|(?:not|don['’]t)(?! care about))\b")
QUESTION = re.compile(
    r"\?|嗎|呢|請(?:問|解釋|說明)|什麼意思|是什麼|什麼是|怎麼|如何"
    r"|^\s*(?:what|how|which|why|can|could|would|should|is|are|do|does|please (?:explain|define))\b")
MEANING = re.compile(
    r"是指|什麼意思|什麼是|是什麼|看出什麼|解釋|說明|(?:怎麼|如何)(?:計?算|衡量|定義|理解|解讀|比較|看出)"
    r"|\b(?:what (?:is|are)|what (?:does|do) .+ mean|explain|define"
    r"|how (?:is|are|do|does) .*(?:measur|calculat|defin|interpret|compar|work)\w*)\b")


def mentions_option(rest, options):
    """Check all reviewed codes, including alternatives returned for revision."""
    # Ignore a lowercase English article within prose, but keep "option a" and "a is ...".
    rest = re.sub(r"(?<=[a-z] )(?<!\boption )(?<!\bor )(?<!\band )a(?= (?!is\b|was\b)[a-z])", "", rest)
    return any(re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", rest, re.I)
               for k in options)


def choice_action(text, option, options):
    """Classify the same complete reply for both selection and explanation."""
    answer = unicodedata.normalize("NFKC", text).strip().translate(CHOICE_VARIANTS)
    if option not in options or option.casefold() in ("continue", "yes", "ok", "no"):
        return None
    match = re.fullmatch(
        r"((?:我(?:要|想|決定)?選(?:擇)?(?:這一?[輪轮次]的?|本[輪轮次]的?)?|i (?:choose|pick|select)\b)"
        r"\s*(?:(?:方案|option\b)\s*)?)?"
        + re.escape(option) + r"(?:\s*方案)?(?:([。.,!])\s*(.*))?", answer, re.S | re.I)
    if not match:
        return None
    declaration, separator, rest = match.groups()
    if not rest:
        return "select"
    if mentions_option(rest, options):
        return None
    rest = rest.casefold()
    # A complete decision sentence can precede an example or a reason in any order.
    independent = declaration and separator != ","
    if not independent and not re.match(r"因為|理由|我(?:比較)?(?:好奇|想知道|想了解|想看)|because\b", rest):
        return None
    # A research question about an outcome and a delegated measurement choice
    # need not revoke an explicit decision. Never mask denial, a new option,
    # reconsideration of the topic itself or a request to stop.
    if not re.search(r"\w", rest) or WITHDRAWAL.search(rest):
        return None
    if independent:
        # An embedded research outcome is not a question about which option to pick.
        # Normalize only the outcome phrase, leaving any withdrawal or condition visible.
        if re.search(r"我(?:比較)?想(?:知道|了解)", rest):
            rest = re.sub(r"((?:各自|分別)?)(?:怎麼|如何)(變化|變動|變|反應|演變|發展)"
                          r"(?:,才會讓)?(?=[,。!]|$|[^。!?]{1,25}。)", r"\1\2", rest)
        # A reason for the already identified option is not a second vote.
        # Keep the rest intact so a condition, a new option or a withdrawal wins.
        rest = re.sub(r"(^|[。.!]\s*)我選(?:擇)?這(?:一)?(?:題|個方案)是因為(?=\s*\w)",
                      r"\1理由是", rest)
        rest = re.sub(r"(我(?:比較)?想知道[^。!?\n]{1,75}?)是不是(?=(?:也|會|更|比較|較|容易|可能))",
                      r"\1是否", rest)
        rest = re.sub(r"(?:請你|請)?幫我選(?:擇)?(?=(?:有根據的|合理的?|合適的?|一個)?"
                      r"(?:門檻|標準|量尺|指標|基準|衡量方式|定義)(?:[,。!?\s]|$))", "協助決定", rest)
    if RECONSIDER.search(rest):
        return None
    action = "select"
    for sentence in re.split(r"(?<=[。.!?])|\n", rest):
        if QUESTION.search(sentence) or re.search(r"用白話(?:解釋|說明)|解釋一下|說明一下", sentence):
            if (not independent or not MEANING.search(sentence)
                    or re.search(r"選項|方案|我的選擇|\b(?:choice|option|decision|topic)\b", sentence)):
                return None
            action = "explain"
        elif re.search(r"如果|假如|若|(?<!wonder )\bif\b", sentence):
            return None
    return action


def learner_question(text, option, options):
    return choice_action(text, option, options) == "explain"


def explicit_choice(text, option, options):
    return choice_action(text, option, options) == "select"


def identity(actor):
    """Compare declared actors. These local labels cannot verify a person's identity."""
    return unicodedata.normalize("NFKC", actor).strip().casefold()


def reference(event):
    row = {key: event[key] for key in ("seq", "task", "actor", "op", "text", "root", "utc")}
    body = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return dict(seq=event["seq"], actor=event["actor"], text=event["text"],
                sha256=hashlib.sha256(body.encode()).hexdigest())


def bind_choice(events, state, question, learner):
    """Only an addressed invitation about this screened menu can authorize selection."""
    current = state.get("lifecycle", 0) >= 3 and state.get("next") == "choice"
    if learner is None:
        if current and question.get("task") == state["completed"]["screen"]:
            raise ValueError("address this choice question with --learner")
        return {}
    if not current or question.get("task") != state["completed"]["screen"]:
        raise ValueError("ask after review with --task <current screen open seq> --learner <actor>")
    require({"learner": learner}, "learner")
    team = {identity(e["actor"]) for e in events[state["intake"]-1:] if e["op"] in ("open", "intake")}
    if identity(learner) in team | {identity(question["actor"])}:
        raise ValueError("use a learner distinct from the team and questioner")
    prompt = unicodedata.normalize("NFKC", question["text"]).translate(CHOICE_VARIANTS)
    # A venue name containing 選擇權 or an indefinite English article is not an invitation or ID.
    invitation = re.search(r"選(?!擇[權权]|項)|挑|哪(?:一)?(?:個|題|項)|\b(?:choose|pick|select|prefer|which)\b",
                           prompt, re.I)
    ids = set(re.findall(r"[A-Za-z0-9_-]+", prompt))
    if not invitation or not ids.issuperset(state["options"]):
        raise ValueError("invite a choice listing all eligible option IDs")
    binding = dict(intake=state["intake"], screen=question["task"], learner=learner,
                   options=state["options"], question=reference(question))
    if state.get("requirements"):
        screen = next(e["receipt"] for e in events if e["op"] == "finish" and e["task"] == question["task"])
        excluded = {row["id"] for row in screen["reviews"]} - set(state["options"])
        if ids & excluded:
            raise ValueError("keep ineligible IDs out of the choice invitation")
        binding["requirements"] = state["requirements"]
    return dict(choice_prompt=binding)


def verify_reply(events, state, reply):
    question = events[reply["task"]-1]
    prompt = question.get("choice_prompt")
    if not prompt:
        return {}
    if identity(reply["actor"]) != identity(prompt["learner"]):
        raise ValueError("only the named learner can reply to this choice question")
    # Let a learner close a pending question after evidence changed, without consent.
    if state.get("next") != "choice" or state["completed"]["screen"] != prompt["screen"]:
        return {}
    current = bind_choice(events, state, question, prompt["learner"])
    if question["op"] != "ask" or current.get("choice_prompt") != prompt:
        raise ValueError("changed choice question or screen")
    return dict(choice_evidence=dict(prompt, reply=reference(reply)))


def decision(events, state, seq, actor):
    reply = next((e for e in reversed(events) if e["op"] == "reply" and "topic" not in e), None)
    if not reply or reply["seq"] != seq or "choice_evidence" not in reply:
        raise ValueError("use the latest reply to the screened choice question addressed with --learner")
    question = events[reply["task"]-1]
    if not actor or identity(actor) != identity(question["actor"]):
        raise ValueError("the original questioner must record the learner's choice")
    evidence = verify_reply(events, state, reply).get("choice_evidence")
    if not evidence or evidence != reply["choice_evidence"]:
        raise ValueError("changed learner response or choice question")
    return evidence


def check_choice(events, state, reply, option, answer=None, actor=None):
    if state["next"] != "choice" or option not in state["options"]:
        raise ValueError("choose a reviewed option")
    screen = state["completed"]["screen"]
    record = next(e for e in events if e["op"] == "finish" and e["task"] == screen)
    if state["level"] in ADVANCED:
        if "contrast_test" not in record["receipt"]:
            raise ValueError("reopen intake: legacy screen lacked a measurement contrast")
    responses = {e["seq"]: e for e in events if e["op"] == "reply" and "topic" not in e}
    if reply not in responses or reply != max(responses) or responses[reply]["task"] <= next(
            e["seq"] for e in events if e["op"] == "finish" and e["task"] == screen):
        raise ValueError("use the latest answer to a question asked after review")
    if state.get("lifecycle", 0) >= 3:
        decision(events, state, reply, actor)
    pending = state.get("pending_choice", {})
    if pending.get("reply") == reply and pending.get("option") == option:
        if not answer:
            return pending
        require({"explanation": answer}, "explanation")
        if answer.strip().casefold() in {option.casefold(), "ok", "done", "已說明", "已解釋"}:
            raise ValueError("record the actual explanation")
        return
    reviewed = [r["id"] for r in record["receipt"]["reviews"]]
    if answer is not None or not explicit_choice(responses[reply]["text"], option, reviewed):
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


def distinct_fields(pairs):
    doc = {}
    for key, value in pairs:
        if key in doc:
            raise ValueError("duplicate receipt field: " + key)
        doc[key] = value
    return doc


def scope_issues(rows, requirements, stage):
    """Both readers assess each excerpt independently, including for rejected options."""
    issues = []
    for row in rows:
        checks = records(row, "requirements", "requirement status reason")
        if len(checks) != len(requirements) or {c["requirement"] for c in checks} != set(requirements):
            raise ValueError("assess every confirmed requirement exactly once for " + row["id"])
        for check in checks:
            if check["status"] not in ("addressed", "incompatible", "uncertain"):
                raise ValueError("classify each requirement as addressed, incompatible or uncertain")
            if check["status"] != "addressed":
                issues.append(dict(check, stage=stage, id=row["id"]))
    return issues


def verify(path, stage, state, tasks):
    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct_fields)
    require(doc, "stage level")
    if doc["stage"] != stage or doc["level"] != state["level"]:
        raise ValueError("wrong stage or level")
    def prior(key):
        return tasks[state["completed"][key]]["result"]["receipt"]
    rigorous = state.get("protocol", 1) >= 2 and state["level"] in ADVANCED
    if rigorous and state.get("deliverable") and stage in ("comparison", "brief", "challenge", "defense"):
        claim_scope.verify(doc, stage, prior, state["choice"])
    if state["choice"] and doc.get("choice") != state["choice"]:
        raise ValueError("carry the actual choice")
    if stage in ("landscape", "focused"):
        require(doc, "synthesis disagreement limits stopping")
        rows = records(doc, "searches", "source query date result", 2)
        if len({r["source"].strip().casefold() for r in rows}) < 2:
            raise ValueError("triangulate search channels")
        rows = records(doc, "works", "family url access locator method finding limitation", 2)
        unique(rows, "family")
        unique(rows, "url")
        if any(r["access"] not in ("full", "abstract") for r in rows):
            raise ValueError("bibliographic records cannot support findings")
        if stage == "focused":
            require(doc, "delta")
            if rigorous:
                selected = next(r for r in prior("options")["options"] if r["id"] == state["choice"])
                gap = next(g for g in prior("gaps")["gaps"] if g["id"] == selected["gap"])
                if gap["closest"] not in {r["family"] for r in rows}:
                    raise ValueError("revisit the selected gap's closest family")
                require(doc, "gap_status counter_family counterevidence")
                if doc["gap_status"] not in ("survives", "answered", "uncertain"):
                    raise ValueError("record whether the gap survived")
                if doc["counter_family"] not in {r["family"] for r in rows}:
                    raise ValueError("locate the counterevidence in the focused reading")
    elif stage == "gaps":
        rows = records(doc, "gaps", "id closest known unknown stakes killer")
        unique(rows, "id")
        families = {r["family"] for r in prior("landscape")["works"]}
        if any(r["closest"] not in families for r in rows):
            raise ValueError("cite a surveyed family")
    elif stage == "access":
        rows = records(doc, "routes", "id source probe coverage rights bias fallback")
        unique(rows, "id")
        if rigorous:
            for r in rows:
                require(r, "verification selection unchecked")
                if r["verification"] not in ("verified", "partial", "blocked"):
                    raise ValueError("classify evidence verification")
                if r["verification"] == "partial":
                    require(r, "stress_test")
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
        if state.get("requirements"):
            scope_issues(rows, state["requirements"], stage)
        if rigorous:
            contrast.classify(rows)
            for option in rows:
                require(option, "observable discarded")
    elif stage in ("screen", "defense"):
        require(doc, "reason verdict")
        rows = records(doc, "reviews", "id contribution level_fit inference alternative weakness disposition")
        unique(rows, "id")
        expected = {r["id"] for r in prior("options")["options"]} if stage == "screen" else {state["choice"]}
        if {r["id"] for r in rows} != expected or any(
                r["disposition"] not in ("offer", "return") for r in rows):
            raise ValueError("judge every target")
        if stage == "screen" and state.get("requirements"):
            fixed = state["requirements"]
            issues = (scope_issues(prior("options")["options"], fixed, "options")
                      + scope_issues(rows, fixed, stage))
            doc["scope_issues"] = issues
            blocked = {issue["id"] for issue in issues}
            # Preserve submitted reviews. Apply contrast and feasibility checks to the real offers.
            rows = [dict(r, disposition="return") if r["id"] in blocked else r for r in rows]
        eligible = [r["id"] for r in rows if r["disposition"] == "offer"]
        if doc["verdict"] == "revise":
            key = doc.get("return_to")
            if key not in state["completed"] or key == "screen":
                raise ValueError("name the earlier stage to redo")
        elif stage == "screen" and state.get("requirements") and not eligible and doc["verdict"] == "recommend":
            # No endorsement is possible. Keep the failed screen for the return to research.
            return dict(doc, eligible=[])
        elif doc["verdict"] != "recommend" or doc.get("recommendation") not in eligible:
            raise ValueError("no supported recommendation")
        if stage == "screen" and state["level"] in ADVANCED:
            contrast.validate(prior("options"), prior("landscape"), dict(doc, reviews=rows))
        if rigorous and doc["verdict"] == "recommend":
            routes = {r["id"]: r for r in prior("access")["routes"]}
            proposals = {o["id"]: o for o in prior("options")["options"]}
            for review in rows:
                if review["disposition"] == "offer":
                    route = routes[proposals[review["id"]]["route"]]
                    if route["verification"] == "blocked":
                        raise ValueError("do not offer a blocked evidence route")
                    if route["verification"] == "partial":
                        require(review, "evidence_limit")
                    require(review, "evidence retest " + LEVEL_TEST[state["level"]])
            if stage == "defense":
                require(doc, "design scope_limit")
                if doc["design"] != prior("brief")["design"]:
                    raise ValueError("review the actual commissioned method")
                if prior("focused")["gap_status"] == "uncertain":
                    require(doc, "provisional_scope")
        return dict(doc, eligible=eligible)
    elif stage == "question":
        require(doc, "question limits decision")
    elif stage == "comparison":
        rows = records(doc, "methods", "name target assumptions diagnostics rival failure", 2)
        unique(rows, "name")
        require(doc, "selected reason baseline sensitivity")
        if doc["selected"] not in {r["name"] for r in rows}:
            raise ValueError("justify one of the compared methods")
        if rigorous:
            families = {r["family"]: r for r in prior("focused")["works"]}
            for method in rows:
                require(method, "family locator adaptation")
                source = families.get(method["family"])
                if not source:
                    raise ValueError("link each method to a focused reading")
                if source["access"] == "abstract":
                    require(method, "abstract_limit")
            if len({tuple(m[k].strip().casefold() for k in
                          ("target", "assumptions", "diagnostics", "failure")) for m in rows}) < 2:
                raise ValueError("method comparison differs only in labels")
    elif stage == "brief":
        require(doc, "question contribution design limits")
        if doc["design"] != prior("comparison")["selected"]:
            raise ValueError("method changed, reopen comparison")
    elif stage == "challenge":
        require(doc, "counterevidence stopping repair")
    return doc


def repair_for(stage, doc, state):
    """Keep the receipt intact, return to evidence before offering a false choice."""
    if stage == "screen" and state.get("requirements") and not doc["eligible"]:
        details = [f"{i['id']} ({i['stage']}) {i['requirement']} — {i['status']}: {i['reason']}"
                   for i in doc["scope_issues"]]
        return dict(return_to=doc["return_to"] if doc["verdict"] == "revise" else "options",
                    reason="\n".join(["No eligible offer. Retain the confirmed requirements.",
                                      doc["reason"], *details]))
    if state.get("protocol", 1) < 2 or state["level"] not in ADVANCED:
        return None
    if stage == "options" and contrast.shared_proxy(doc["options"]):
        return dict(return_to="landscape", reason="Common measurement anchor. "
                    "Search outside the shared transformation or document a fixed narrow scope.")
    if stage == "focused" and doc["gap_status"] == "answered":
        return dict(return_to="gaps", reason=doc["counterevidence"])
    return None
