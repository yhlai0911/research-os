"""Project the private, append-only dispatch journal into a receiver's working view."""
import re

from mission import digest, resolve


def receipt(task):
    return dict(task=task["seq"], actor=task["actor"], skill=task["skill"],
                status=task["status"])


def checks(step, field):
    """Hand the receiver the relevant tools, not a presumption that the data exist."""
    need = step.get("need")
    actions = []
    for use, spec, tool, instruction in (
        (step.get("limited_replan"), "research-assistant/references/lifecycle.md",
         "research-workspace-contract/scripts/atomic_claim.py",
         "Inspect the restricted use only. Preserve every test and review limit. Reissue and recheck the plan."),
        (step.get("bootstrap"), "research-assistant/references/lifecycle.md",
         "research-workspace-contract/scripts/init_research_workspace.py",
         "Inspect dry run, apply additive changes under the grant, attach the actual --check JSON."),
        (step.get("lifecycle") and need in ("execute", "method", "challenge"),
         "research-5-run/references/empirical.md", "research-5-run/scripts/check_empirical.py",
         "For paper packages seal the diagnostics. Resolve live flags separately before use."),
        (step.get("article_step") == "outlet", "research-writing/references/journal-cycle.md",
         "journal-fit/scripts/compare.py", "Record real outlet examples and policy. Freeze the section plan."),
        (step.get("article_step") in ("draft", "chapters") or step.get("chapter_review"),
         "research-writing/references/journal-cycle.md", "research-writing/scripts/journal_cycle.py",
         "Draft first. Request one independent finding per section. Bind the reading and actual revisions."),
        (step.get("editor_for"), "research-review/references/editor.md", "research-review/scripts/editor_verdict.py",
         "Read independently before opening precedent. Return the evidence and your own advisory verdict."),
    ):
        if use:
            actions.append(dict(when="For this assignment", read=spec, tool=tool, return_test=instruction))
    if need in ("survey", "gap", "anchoring", "method", "paper", "citations", "review"):
        actions.append(dict(
            when="When relying on research literature",
            read="literature-landscape/references/editions.md",
            tool="literature-landscape/scripts/editions.py",
            return_test="Bind pivotal claims to passages in actual editions. During survey try lawful "
                        "alternatives before selecting a topic. Recheck at citation audit. Retain limits."))
    if step.get("professional_for"):
        actions.append(dict(when="Independent application review",
            read="research-review/references/professional.md", tool="research-assistant/scripts/professional.py",
            return_test="Complete briefing.rubric against the fixed commission and frozen versions."))
    if step.get("named_methods") and need in ("survey", "data", "anchoring", "method", "review"):
        actions.append(dict(when="Named methods",
            read="literature-landscape/references/model-survey.md",
            tool="literature-landscape/scripts/model_survey.py",
            return_test="Attach *-model-survey.json for each survey. Carry construct, unit, support "
                        "and chosen model variant through eligible routes and the actual design."))
    if need in ("data", "pilot", "execute", "challenge", "packages", "review"):
        actions.append(dict(
            when="Only for daily open/high/low/close series",
            read="data-feasibility/references/market-data.md",
            tool="data-feasibility/scripts/audit_market.py",
            return_test="Check duplicate bars separately from other fields, calendar and comparable "
                        "independent prices. Link flags to the sample. Refit without exposed observations "
                        "and disclose reversals. Keep checks and residual limits with sealed outputs."))
    return actions


def target(state):
    """Only the exact live target and current reviews can have a final readback."""
    step = state["frontier"]
    tasks = state["tasks"]
    if step.get("revision_required") or state["waiting"] or state["pending"]:
        return None
    if step["required"] == "read-findings":
        draft = state["manuscript"]
        writer = tasks[draft["task"]]
        main = draft["pdf"]
        reports = {finding["report"] for finding in draft["checks"].values()}
        readers = [t for t in tasks.values() if t.get("checking") == draft["task"]
                   and t["status"] == "finish" and t["seq"] not in state["stale"]
                   and t["result"]["finding"]["report"] in reports]
        if len(readers) != 2 or {t["need"] for t in readers} != {"review", "citations"}:
            return None
        files = {r: t["result"]["files"][r] for t in readers
                 for r in [t["result"]["finding"]["report"]]}
        if state.get("editor"):
            editor = state["editor"]
            readers.append(tasks[editor["task"]])
            files[editor["report"]] = editor["report_sha256"]
    elif step["required"] == "read-proposal":
        panel = tasks[step["task"]]
        main = panel["target"]
        readers = [panel]
        writer = next(t for t in reversed(list(tasks.values()))
                      if t["seq"] in panel["depends"] and t["need"] in ("plan", "proposal")
                      and t["result"]["source"] == main)
        files = panel["result"]["files"].copy()
    else:
        return None
    if expert := state.get("professional"):
        readers.append(tasks[expert["task"]])
        files[expert["report"]] = expert["report_sha256"]
    files[main] = writer["result"]["files"][main]
    link = dict(task=writer["seq"], actor=writer["actor"], target=main,
                readers=[t["seq"] for t in readers], evidence=files,
                intake=state["admission"]["intake"])
    if step.get("editorial_advice"):
        link["editorial_advice"] = step["editorial_advice"]
    if expert:
        link["professional"] = expert
    return link


def record(state, event, files, root, db):
    link = target(state)
    if not link or (event["actor"], event.get("task")) != (link["actor"], link["task"]):
        raise ValueError("read the current findings first; use the current writer and writer task")
    if len(files) != 1:
        raise ValueError("attach one new readback note")
    path = resolve(root, files[0])
    name = str(path.relative_to(root))
    if path.samefile(db) or path.suffix.lower() not in (".md", ".txt"):
        raise ValueError("use a separate local Markdown or text note")
    for task in state["tasks"].values():
        for other in task.get("result", {}).get("files", {}):
            if (root / other).is_file() and path.samefile(root / other):
                raise ValueError("do not reuse a reviewed artifact")
    text = path.read_text("utf-8")
    if any(sha not in text for sha in link["evidence"].values()):
        raise ValueError("missing target or review hashes in readback note")
    narrative = re.sub(r"[0-9a-f]{64}", "", text)
    if expert := link.get("professional"):
        for item in ["professional=" + expert["recommendation"], *expert["issues"]]:
            if not re.search(r"(?<![\w-])" + re.escape(item) + r"(?![\w-])", text, re.ASCII):
                raise ValueError("address the specialist verdict and each live finding: " + item)
            narrative = narrative.replace(item, "")
    if advice := link.get("editorial_advice"):
        # Acknowledge the recommendation and its limits. The researcher may disagree.
        items = {advice["recommendation"], *advice["open_items"]}
        for item in sorted(items, key=len, reverse=True):
            token = r"(?<![\w-])" + re.escape(item) + r"(?![\w-])"
            if not re.search(token, text, re.ASCII):
                raise ValueError(f"address the editorial recommendation and each open item: {item}")
            narrative = re.sub(token, "", narrative, flags=re.ASCII)
    if not re.search(r"[^\W\d_]", narrative) or not re.search(
            r"[^\W\d_]", event["text"]):
        raise ValueError("describe the actual limits of this version")
    return dict(event, binding=link, note=name, note_sha256=digest(path))


def project(events, state, root):
    """History survives retries. A prior check is no longer current after a material change."""
    tasks = state["tasks"]
    intake = state["admission"].get("intake", 0)
    focus = [t for i, t in tasks.items() if i > intake]
    latest = max((t for t in focus if t["status"] == "finish" and t["seq"] not in state["stale"]),
                 key=lambda t: t["result"]["seq"], default=None)
    link = target(state)
    ack = next((e for e in reversed(events) if e["op"] == "readback" and e["seq"] > intake), None)
    current = bool(link and ack and link == ack["binding"])
    if current:
        try:
            current = (digest(resolve(root, ack["note"])) == ack["note_sha256"]
                       and not any(e["op"] in ("remember", "reply", "open", "replace", "field")
                                   for e in events[ack["seq"]:]))
        except (OSError, ValueError):
            current = False
    if current:
        state["frontier"].update(required="readback-recorded", receipt=ack["seq"])
    summary = dict(
        active=[dict(receipt(t), handoff=t["handoff"]) for t in focus if t["status"] == "pending"],
        waiting=state["waiting"],
        failures=[dict(receipt(t), reason=t["result"]["text"]) for t in focus if t["status"] == "fail"],
        retired=[t["seq"] for t in focus if t["status"] == "replace"],
        stale=[i for i in state["stale"] if i > intake],
        readback="current" if current else "recheck" if ack else "due" if link else "not-ready",
        academic_approval=False, native_selection_verified=False, submission_authorized=False)
    if latest:
        output = latest["result"]
        summary["last_delivery"] = dict(receipt(latest), result=output["text"],
                                        evidence=output["files"])
    if state.get("editor"):
        summary["editor"] = state["editor"]
    if state.get("professional"):
        summary["professional"] = state["professional"]
    if state["admission"].get("commission"):
        summary["commission"] = state["admission"]["commission"]
    if link:
        summary["binding"] = link
    if ack:
        summary["last_readback"] = {k: ack[k] for k in ("seq", "note", "note_sha256", "text")}
    if current:
        summary["last_readback"]["verified_against_files"] = True
    return summary
