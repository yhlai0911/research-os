"""Immutable user terms, surveyed model identity and informed selection.

No domain, venue, empirical series or default model lives here. A named method
is an exact user excerpt. The app catalogue contributes expertise, not consent.
"""
import hashlib
import re

from admission import identity, check_requirements

# Ask the receiver to name an obvious model rather than guessing its expansion.
NAMED = re.compile(r"(?<![A-Za-z0-9])([A-Za-z][A-Za-z0-9.-]{1,25})\s*(?:模型|[Mm]odel\b)")
GENERIC = {"the", "a", "any", "some", "my", "new", "his", "her", "statistical", "this", "empirical",
           "alternative", "appropriate", "best", "predictive", "economic", "an", "different", "our"}


def initial(events):
    return next((e for e in events if e.get("bootstrap") and e.get("op") == "open"), None)


def issued(text, actor, learner=None, simulated=False):
    if learner is not None and (not learner.strip() or identity(actor) == identity(learner)):
        raise ValueError("name a learner distinct from the assistant")
    if simulated and not learner:
        raise ValueError("simulated work needs an explicit learner")
    return dict(original=text, sha256=hashlib.sha256(text.encode()).hexdigest(),
                learner=learner, simulated=bool(simulated))


def intake(events, text, actor, level, destination, requirements, methods, learner, simulated):
    """Start v4 on new full studies. Preserve historic projections as recorded."""
    first = initial(events)
    previous = next((e for e in reversed(events) if e["op"] == "intake" and e.get("commission")), {})
    old = previous.get("commission") or (first or {}).get("commission")
    parts = text.split(maxsplit=1)
    if len(parts) == 1 and not old:
        raise ValueError("supply level and confirmed direction")
    if not old and not (destination or methods or learner or simulated):
        return text, requirements, None
    if old:
        if len(parts) > 1 and parts[1] != old["original"]:
            raise ValueError("original request differs. Use intake LEVEL alone. Keep proposals in options. "
                             "Use a separate project for a different commission.")
        if (learner and learner != old["learner"]) or (simulated and not old["simulated"]):
            raise ValueError("cannot replace the learner or change the origin of this project")
        if (first and first.get("destination") != destination or previous and
                (previous["level"] != level or previous["deliverable"] != destination)):
            raise ValueError("do not silently change the commissioned product or level")
        origin = dict(old)
        text = level + " " + old["original"]
    else:
        origin = issued(parts[1], actor, learner, simulated)
    if origin["learner"] and identity(actor) == identity(origin["learner"]):
        raise ValueError("the learner cannot register a study for the assistant")
    original = origin["original"]
    requested = check_requirements(text, 4, methods)
    locked = list(dict.fromkeys([*origin.get("methods", []), *requested]))
    for token in NAMED.findall(original):
        if token.casefold() not in GENERIC and (token.isupper() or any(ch.isdigit() for ch in token)):
            if not any(re.search(r"(?<![A-Za-z0-9])"+re.escape(token)+r"(?![A-Za-z0-9])", x) for x in locked):
                raise ValueError("record the requested model with --method using an exact excerpt: " + token)
    fixed = check_requirements(text, 4, requirements)
    # In a simulation the provided seed, including its outlet, is fixed. The
    # simulated persona has no authority to add new interests or relax it.
    if origin["simulated"]:
        fixed += [s.strip() for s in original.splitlines() if s.strip()]
    fixed = list(dict.fromkeys([*origin.get("fixed", []), *fixed, *locked]))
    origin.update(methods=locked, fixed=fixed)
    return text, fixed, origin


def prior(state, stage):
    return state["tasks"][state["admission"]["completed"][stage]]["result"]


def mapped(state, option):
    entry = prior(state, "access")["variants"].get(option["route"])
    if not entry:
        raise ValueError("option cannot use an unverified model route")
    specs = prior(state, "landscape")["survey"]["requirements"]
    return {m: dict(specs[m][key], variant=key) for m, key in entry.items()}


def menu(state):
    return {row["id"]: row for row in prior(state, "options")["receipt"]["options"]}


def binding(state):
    gate = state["admission"]
    if not gate.get("commission", {}).get("methods") or not gate.get("choice"):
        return {}
    row = menu(state)[gate["choice"]]
    return dict(option=row["id"], question=row["question"], model=row["method"],
                limits=row["discarded"], route=row["route"], variants=mapped(state, row))


def invitation(state, learner, text):
    gate = state["admission"]
    source = gate.get("commission")
    if not source or gate.get("next") != "choice" or not learner:
        return
    if source["learner"] and learner != source["learner"]:
        raise ValueError("address the original learner")
    if source["methods"]:
        blocks = re.split(r"(?m)^[ \t]*\[([a-zA-Z][a-zA-Z0-9_-]{0,15})\][ \t]*", text)
        if sorted(blocks[1::2]) != sorted(gate["options"]):
            raise ValueError("give each eligible option its own block starting with [ID] on a new line")
        by_id = dict(zip(blocks[1::2], blocks[2::2]))
        for key in gate["options"]:
            option = menu(state)[key]
            block = by_id[key]
            if any(option[k] not in block for k in ("question", "method", "discarded")):
                raise ValueError(f"show the exact question, method and lost information in block [{key}]")
            for spec in mapped(state, option).values():
                if spec["name"] not in block:
                    raise ValueError(f"name the reviewed model variant for {key}: {spec['name']}")


def validate_stage(root, state, event, files, helper):
    gate = state["admission"]
    original = gate.get("commission") or {}
    stage = gate["next"]
    if not original.get("methods"):
        return
    receipt = event["receipt"]
    tools = helper("literature-landscape", "model_survey.py")
    if stage in ("landscape","focused"):
        reports = [p for p in files if p.endswith("-model-survey.json")]
        if len(reports) != 1:
            raise ValueError("attach one *-model-survey.json following literature-landscape/references/model-survey.md")
        verified = tools["validate"](root, root/reports[0], original["methods"],
                                     intent=original["original"], survey=receipt)
        if stage == "focused":
            original_report = prior(state, "landscape")["survey"]
            if verified["evidence"][reports[0]] in original_report["evidence"].values():
                raise ValueError("record a new model survey after focusing on the chosen question")
            for m, definition in binding(state)["variants"].items():
                if verified["requirements"][m].get(definition["variant"]) != {
                        k:v for k,v in definition.items() if k != "variant"}:
                    raise ValueError("revisit the selected variant unchanged or reopen the literature and choice")
        # Immutable links to upstream evidence, not a self-attested pass flag.
        event["survey"] = verified
    elif stage == "access":
        event["variants"] = tools["check_routes"](receipt, prior(state, "landscape")["survey"])
    elif stage == "options":
        for row in receipt["options"]:
            if row["route"] in prior(state, "access")["variants"]:
                for spec in mapped(state, row).values():
                    if spec["name"] not in row["method"]:
                        raise ValueError("each feasible option's method must include the surveyed variant name")
    elif stage == "screen":
        for key in receipt["eligible"]:
            mapped(state, menu(state)[key])
    elif stage in ("question","brief"):
        if receipt["question"] != binding(state)["question"]:
            raise ValueError("carry the learner's selected question unchanged or reopen the choice")
    elif stage == "comparison" and receipt["selected"] != binding(state)["model"]:
        raise ValueError("use the model chosen by the learner or reopen the choice")


def resume(state):
    gate = state["admission"]
    if not gate.get("commission"):
        return {}
    result = dict(commission=gate["commission"], selection=binding(state))
    for stage in ("landscape","focused"):
        if stage in gate["completed"] and (report := prior(state, stage).get("survey")):
            result[stage] = {k:report[k] for k in ("methods","guidance","unresolved","requirements")}
    if "access" in gate["completed"]:
        result["compatible_routes"] = prior(state, "access").get("variants")
    return result
