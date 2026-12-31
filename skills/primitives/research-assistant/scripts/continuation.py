"""One next handoff for the AI and the workspace. No execution or release authority."""
import json
import runpy
import lifecycle
import commission
import professional
import article
from functools import lru_cache
from pathlib import Path

from admission import distinct_fields, require
from mission import HERE, RULES, digest, resolve

DELIVERABLES = ("paper", "plan", "proposal")
MANAGED = {"packages", "execute", "challenge", *DELIVERABLES}


@lru_cache
def helper(skill, script):
    path = HERE.parent / skill / "scripts" / script
    if not path.is_file() and HERE.parent.name == "primitives":
        path = HERE.parent.parent / "orchestrators" / skill / "scripts" / script
    return runpy.run_path(str(path))


def plan(root, files):
    tools = helper("research-workspace-contract", "atomic_claim.py")
    items = tools["preflight_plan"]([resolve(root, f) for f in files])
    if not items:
        raise ValueError("attach the ready index and versioned packages together")
    for item in items:
        for key in ("source", "index"):
            item[key] = str(Path(item[key]).relative_to(root))
    return items


def execution(root, task, files):
    item = task["package"]
    source = resolve(root, item["source"])
    claim = item["claim_id"]
    seal = source.parent / ".receipts" / (claim + ".json")
    if str(seal.relative_to(root)) not in files:
        raise ValueError("attach the matching sealed receipt")
    data = helper("research-workspace-contract", "atomic_claim.py")["verified_execution"](
        source, claim, item["source_sha256"])
    target = Path(data["execution_receipt"]).resolve()
    name = str(target.relative_to(root))
    if name not in files:
        raise ValueError("attach the verified execution receipt")
    record = json.loads(target.read_text("utf-8"), object_pairs_hook=distinct_fields)
    if record["owner"].strip().casefold() != task["actor"].casefold():
        raise ValueError("execution owner differs from journal actor")
    if task.get("lifecycle") and data["eligible"]:
        data["diagnostics"] = helper("research-5-run", "check_empirical.py")["check"](root, target)
        if task.get("named_methods"):
            data["model_outputs"] = professional.estimate_tables(root, data["diagnostics"])
    return dict(data, execution_receipt=name)


def check_observation(root, target, records):
    """Require evidence from the sealed results, beyond a quote from the receipt."""
    receipt = json.loads(target.read_text("utf-8"), object_pairs_hook=distinct_fields)
    for path in records:
        axes = json.loads(path.read_text("utf-8"), object_pairs_hook=distinct_fields)["axes"]
        if "evidence" not in axes:
            continue
        axis = axes["evidence"]
        observation = axis.get("observation")
        require(observation, "output_sha256 excerpt implication")
        outcomes = receipt["checks"] + receipt.get("hypotheses", [])
        if not any(axis["quote"].strip() in r["evidence"] for r in outcomes):
            raise ValueError("quote a check or hypothesis finding on the evidence axis")
        for output in receipt["outputs"]:
            if output["sha256"] != observation["output_sha256"]:
                continue
            artifact = resolve(root, output["path"])
            if artifact.suffix.lower() not in (".csv", ".tsv", ".md", ".txt", ".json", ".log", ".tex"):
                continue
            n = observation.get("line")
            if type(n) is int and n > 0 and digest(artifact) == output["sha256"]:
                with artifact.open(encoding="utf-8") as stream:
                    line = next((v for i, v in enumerate(stream, 1) if i == n), "")
                if observation["excerpt"].strip() in line:
                    return
        raise ValueError("locate the evidence observation in a sealed text output")
    raise ValueError("result review needs the evidence axis")


def evidence_review(root, task, files, tasks):
    checks = [f for f in files if f.endswith(("-check.json", ".check.json"))]
    if len(checks) != 1:
        raise ValueError("attach one checked result panel")
    panel = json.loads(resolve(root, checks[0]).read_text("utf-8"), object_pairs_hook=distinct_fields)
    try:
        sources = {axis["record_sha256"] for axis in panel["axes"].values()}
        records = [resolve(root, f) for f in files if files[f] in sources]
        if not records or {files[str(p.relative_to(root))] for p in records} != sources:
            raise ValueError("attach the original result review records")
        authors = {tasks[i]["actor"].strip().casefold() for i in task["depends"]
                   if tasks[i]["need"] in ("execute", "plan", "proposal", "write")}
        target = resolve(root, task["target"])
        verified = helper("research-review", "check_review.py")["check"](
            target, sorted(authors)[0], records, require_evidence=True)
        if any(tasks[i]["need"] == "execute" for i in task["depends"]):
            check_observation(root, target, records)
    except (KeyError, TypeError, AttributeError, IndexError) as err:
        raise ValueError("malformed result review") from err
    if verified != panel or authors.intersection(verified["reviewers"]):
        raise ValueError("review differs from original evidence or overlaps an author")
    return verified


def chapter_map(root, files, level, author=None):
    """Locate development in the actual source. Freeze even the included bodies."""
    ledgers = [f for f in files if f.endswith(("-depth.json", ".depth.json"))]
    if len(ledgers) != 1:
        raise ValueError("attach one versioned *-depth.json chapter ledger")
    ledger = resolve(root, ledgers[0])
    meta = json.loads(ledger.read_text("utf-8"), object_pairs_hook=distinct_fields)
    sources = [p for p, sha in files.items()
               if p.lower().endswith((".tex", ".md", ".txt")) and sha == meta.get("target_sha256")]
    if len(sources) != 1:
        raise ValueError("attach the chapter ledger's exact manuscript source")
    source = resolve(root, sources[0])
    tools = helper("research-writing", "check_depth.py")
    goal = {"master": "master", "doctoral": "doctoral", "journal": "article"}.get(level)
    if author and level == "journal":
        data = tools["check"](source, ledger, "journal", author=author)
        for relative, expected in data.get("dependencies", {}).items():
            bound = (source.parent / relative).relative_to(root)
            path = resolve(root, bound)
            if not path.is_relative_to(source.parent) or digest(path) != expected:
                raise ValueError("journal evidence changed")
            files[str(path.relative_to(root))] = expected
    else:
        data = tools["check"](source, ledger, goal)
    for path in tools["body_files"](source):
        files[str(path.relative_to(root))] = digest(path)
    return dict(data, source=sources[0], ledger=ledgers[0])


def verify_delivery(root, task, files, tasks, level):
    """Check the artifact owned by the current skill, including manual rework."""
    need = task["need"]
    if task.get("article_step"):
        return article.verify(root, task, files, tasks, helper)
    if need == "packages":
        packages = plan(root, files)
        if context := task.get("limited_replan"):
            lifecycle.verify_replan(root, packages, tasks[context["plan"]]["result"]["packages"], context)
        return dict(packages=packages)
    if need == "execute":
        return dict(execution=execution(root, task, files))
    if task.get("repair_for"):
        check = helper("research-5-run", "check_empirical.py")
        data = tasks[task["repair_for"]]["result"]["execution"]["diagnostics"]
        return dict(repair=check["repair"](root, data, files, actor=task["actor"]))
    if need == "challenge":
        panel = evidence_review(root, task, files, tasks)
        if task.get("assesses"):
            repair = tasks[task["assesses"]]
            if task["actor"].casefold() == repair["actor"].casefold():
                raise ValueError("repair needs an independent reviewer")
            check = helper("research-5-run", "check_empirical.py")
            run = tasks[repair["repair_for"]]
            plans = [tasks[i]["result"]["packages"] for i in run["depends"]
                     if tasks[i]["need"] == "packages" and run["package"] in tasks[i]["result"]["packages"]]
            paths = []
            if len(plans) == 1 and plans[0][0].get("index"):
                paths = [plans[0][0]["index"], *(p["source"] for p in plans[0])]
            assessment = check["review"](root, repair["result"]["repair"], files, [task["actor"]],
                                         plan_paths=paths)
            return dict(assessment=assessment, panel=panel)
        return dict(panel=panel)
    if need in ("plan", "proposal"):
        sources = [p for p in files if p.lower().endswith((".tex", ".md", ".txt"))]
        if len(sources) != 1:
            raise ValueError("attach a single reviewable plan or proposal source")
        return dict(source=sources[0])
    if need != "paper":
        raise ValueError("unrecognized delivery")
    pdfs = [p for p in files if p.lower().endswith(".pdf")]
    if len(pdfs) != 1 or not resolve(root, pdfs[0]).read_bytes().startswith(b"%PDF-"):
        raise ValueError("attach one rendered manuscript PDF")
    depth = chapter_map(root, files, level, task["actor"] if task.get("lifecycle") else None)
    if task.get("chapter_review"):
        article.confirm(task, tasks, files, depth)
    if set(files) & set(task["inputs"]):
        raise ValueError("use distinct, versioned chapter outputs")
    return dict(depth=depth)


def reader_briefing(task, state):
    """Give independent readers versioned inputs without importing teammates' assessments."""
    gate, tasks = state["admission"], state["tasks"]
    if task.get("seq") in state["stale"] or gate.get("next") != "ready":
        return dict(view="independent-review", instructions="Reconcile the assignment before resuming.")
    specialist = task.get("professional_for")
    draft = state["manuscript"]
    writer = tasks[specialist or draft["task"]]
    result = writer["result"]
    question = commission.prior(state, "question")["receipt"]["question"]
    context = dict(view="independent-review", commission=gate["commission"], level=gate["level"],
                   intake=gate["intake"], lifecycle=gate["lifecycle"],
                   deliverable=gate["deliverable"], requirements=gate.get("requirements", []),
                   confirmed_question=question, choice=gate["choice"], selection=gate["selection"],
                   sources=gate["completed"], model=commission.binding(state),
                   instructions="Read the assigned evidence independently before consulting other opinions. "
                                "Disclose any prior exposure.")
    if specialist:
        context["instructions"] += " Follow research-review/references/professional.md before grading."
        if "inputs" in task:
            context["rubric"] = professional.template(task)
    if draft:
        source = result["depth"]["source"]
        target = dict(task=writer["seq"], source=source, target_sha256=result["files"][source],
                      pdf=draft["pdf"], pdf_sha256=draft["pdf_sha256"])
        if not specialist:
            target["author"] = writer["actor"]  # check_review.py --author
            if task["need"] == "review" and draft.get("last_check_sha256"):
                target.update({k: draft[k] for k in ("last_check_path", "last_check_sha256",
                              "last_check_pdf", "last_check_pdf_sha256", "last_check_target_sha256",
                              "last_check_stale", "open_issues")})
            if base := writer.get("revision_of"):
                target["revision_of"] = base
                target["previous_source"] = tasks[base]["result"]["depth"]["source"]
                previous = next((t for t in reversed(tasks.values()) if t.get("checking") == base
                                 and t["need"] == task["need"] and not lifecycle.retired(t, state["stale"])), None)
                if previous:
                    target["previous_task"] = previous["seq"]
                    target["previous_files"] = previous["result"]["files"]
        context["manuscript"] = target
        context["execution_receipts"] = {i: tasks[i]["result"]["execution"]["execution_receipt"]
                                         for i in writer["depends"] if "execution" in tasks[i]["result"]}
    return context


def reader_view(state, events, actor):
    """Limit recovery output for newcomers at a review handoff and for its pending reader."""
    step = state["frontier"]
    if not actor.strip():
        return state
    key = lifecycle.role_key(actor)
    pending = [state["tasks"][i] for i in state["pending"]]
    readers = [t for t in pending if t.get("lifecycle") == 4 and (t.get("checking") or t.get("professional_for"))]
    own = next((t for t in readers if lifecycle.role_key(t["actor"]) == key), None)
    if not own:
        invited = (state["admission"].get("lifecycle") == 4
                   and step["required"] in ("discipline-review", "review", "citations"))
        if not (invited or readers) or any(e["op"] != "routing" and lifecycle.role_key(e["actor"]) == key
                                           for e in events):
            return state
    if readers and not own:
        brief = dict(view="independent-review", instructions="Wait for your own reading assignment.")
    else:
        brief = reader_briefing(own or step, state)
    # A pending question, a failure summary and the last delivery may each include a verdict.
    frontier = {k: step[k] for k in ("action", "required", "need", "skill", "reviewer_required",
                "professional_for", "target", "rubric", "model_test",
                "depends", "files", "pending", "executed", "authorization_granted", "academic_approval",
                "submission_authorized") if k in step}
    checkpoint = {k: state["checkpoint"][k] for k in ("readback", "stale", "academic_approval",
                  "native_selection_verified", "submission_authorized")}
    checkpoint.update(waiting=list(state["waiting"]), active=[t for t in state["checkpoint"]["active"]
                      if own and t["task"] == own["seq"]])
    return dict(frontier=frontier, briefing=brief, checkpoint=checkpoint,
                tasks={own["seq"]: own} if own else {}, manuscript=brief.get("manuscript", {}),
                pending=state["pending"], waiting=list(state["waiting"]), stale=state["stale"],
                academic_approval=False, native_selection_verified=False)


def task_briefing(task, state):
    """Keep prior assessments and findings out of independent reading assignments."""
    if task.get("lifecycle") == 4 and (task.get("checking") or task.get("professional_for")):
        return reader_briefing(task, state)
    if task.get("professional_for"):
        return dict(commission=state["admission"]["commission"], rubric=professional.template(task),
                    instructions="Evaluate the original request against the source and sealed results. "
                                 "See research-review/references/professional.md before grading.")
    if not task.get("editor_for"):
        return state["briefing"]
    assignment = task["editorial"]
    return dict(lifecycle.editorial_context(state), main=assignment["main"], pdf=assignment["pdf"],
                blind=assignment["blind"],
                instructions="Read the manuscript and form a provisional judgement before consulting "
                             "prior reviews, author responses or the evidence index.")


def briefing(state):
    """Rebuild the receiving AI's working context from current evidence, never a second ledger."""
    gate = state["admission"]
    if not gate or gate["next"] == "intake":
        return {}
    current = {k: state["tasks"][i]["result"]["receipt"] for k, i in gate["completed"].items()}
    memory = {k: gate.get(k) for k in ("intake", "level", "deliverable", "direction", "choice")}
    if gate.get("commission"):
        memory["scope"] = commission.resume(state)
        memory["applications"] = state["field"].get("application_sha256", {})
        memory["professional"] = state.get("professional")
    memory.update(sources=gate["completed"], modules=state["field"].get("modules", []),
                  field_status=state["field"].get("status", "unbound"),
                  open_issues=state["manuscript"].get("open_issues", []))
    if gate.get("selection"):
        if gate.get("selection_evidence"):
            memory["selection_evidence"] = gate["selection_evidence"]
        memory["selection"] = gate["selection"]
        memory["learner_reply"] = next((r["text"] for r in state["decisions"]
                                        if r["seq"] == gate.get("selection_reply")), None)
        option = next(r for r in current["options"]["options"] if r["id"] == gate["choice"])
        memory["selected_question"] = option["question"]
        memory["gap"] = next(g for g in current["gaps"]["gaps"] if g["id"] == option["gap"])
        memory["evidence_route"] = next(r for r in current["access"]["routes"] if r["id"] == option["route"])
    for stage, keys in (("question", ("question", "limits")), ("focused", ("gap_status", "counterevidence")),
                        ("comparison", ("selected", "claim")), ("defense", ("scope_limit", "provisional_scope"))):
        if stage in current:
            memory[stage] = {k: current[stage][k] for k in keys if k in current[stage]}
    if "revise" in gate:
        memory["revisit"] = dict(stage=gate["revise"], reason=gate.get("reason", "changed evidence"))
    # Include references to intervening answers and corrections, never import decisions from another topic.
    memory["conversation"] = [r["seq"] for r in state["decisions"] if r["seq"] > gate["intake"]]
    memory["recent_decisions"] = [{k: r[k] for k in ("seq", "actor", "question", "text") if k in r}
                                  for r in state["decisions"] if r["seq"] in memory["conversation"][-4:]]
    memory["next"] = state["frontier"]["required"]
    memory["handoff"] = state["checkpoint"]
    if gate.get("lifecycle"):
        memory["lifecycle"] = gate["lifecycle"]
        memory["requirements"] = gate.get("requirements", [])
        memory["evidence_history"] = lifecycle.transfers(state["tasks"], gate, state["stale"])
        memory["decision_record"] = [{k: d.get(k) for k in ("seq", "actor", "question", "text")}
                                     for d in state["decisions"] if d["seq"] > gate["intake"]]
        memory["editor"] = state.get("editor")
    if state["manuscript"]:
        memory["manuscript"] = {k: v for k, v in state["manuscript"].items()
                                if k in ("task", "pdf", "pdf_sha256", "action", "checks", "repairs")}
    return memory


def inspect(need, required=None, *, depends=(), files=(), **details):
    return dict(action="inspect", required=required or need, need=need,
                skill=RULES[need]["skill"], depends=list(depends), files=list(files), **details)


def stop(required, **details):
    return dict(action="wait", required=required, **details)


def frontier(state):
    step = _next(state)
    if expert := state.get("professional"):
        if step.get("action") == "inspect" and expert["task"] not in step["depends"]:
            step["depends"].append(expert["task"])
        if step["required"] in ("read-findings", "read-proposal"):
            step["professional"] = expert
            step["open_issues"] = sorted(set(step["open_issues"]) | set(expert["issues"]))
            step["revision_advised"] = bool(step.get("revision_advised") or expert["issues"])
    return dict(step, executed=False, authorization_granted=False,
                academic_approval=False, submission_authorized=False)


def _next(state):
    gate = state["admission"]
    if state["waiting"]:
        return stop("reply", waiting=state["waiting"], topic_questions=state["topic_questions"])
    obsolete = [i for i in state["pending"] if i in state["stale"]
                or state["tasks"][i].get("field_context") and state["field"].get("status") != "active"]
    if obsolete:
        return stop("reconcile-pending", pending=obsolete,
                    owners={str(i): state["tasks"][i]["actor"] for i in obsolete})
    if state["pending"]:
        return stop("resume", pending=state["pending"])
    setup = lifecycle.setup_task(state["tasks"])
    if setup and not gate and lifecycle.retired(setup, state["stale"]):
        return inspect("setup", "recover-setup", bootstrap=True, destination=setup["destination"])
    if not gate or gate["next"] == "intake":
        return stop("intake", pending=state["pending"])
    field = state["field"]
    if field and field["status"] not in ("active", "core"):
        return stop("field", field=field)
    if gate.get("pending_choice"):
        return stop("explain", **gate["pending_choice"])
    if (gate["next"] == "options" and gate.get("commission", {}).get("methods")
            and not commission.prior(state, "access").get("variants")):
        return stop("access-recovery", task=gate["completed"]["access"],
                    reason="No compatible measured outcome. Reopen access or the survey. "
                           "Do not substitute another model or invent consent.")
    if gate["need"]:
        return inspect(gate["need"], gate["next"], reviewer_required=gate["reviewer_required"],
                       depends=gate["completed"].values())
    if gate["next"] != "ready":
        return stop(gate["next"])
    goal = gate.get("deliverable")
    tasks, stale = state["tasks"], state["stale"]
    defense = gate["completed"]["defense"]
    jobs = [t for t in tasks.values() if defense in t["depends"] and t.get("guided_delivery")]
    if goal in ("plan", "proposal"):
        drafts = [t for t in jobs if t["need"] == goal]
        if not drafts:
            return inspect(goal, depends=[defense])
        last = drafts[-1]
        if last["status"] != "finish" or last["seq"] in stale:
            return stop("reconcile-version", task=last["seq"])
        seq = last["seq"]
        target = last["result"]["source"]
        if step := professional.issue(state, last, inspect):
            return step
        panels = [t for t in jobs if t["need"] == "challenge" and seq in t["depends"]]
        if not panels:
            return inspect("challenge", "proposal-review", depends=[seq], files=[target],
                           target=target, reviewer_required=True)
        panel = panels[-1]
        if panel["status"] != "finish" or panel["seq"] in stale:
            return stop("reconcile-version", task=panel["seq"])
        verdict = panel["result"]["panel"]
        return stop("read-proposal", task=panel["seq"], open_issues=verdict["issues"],
                    revision_required=verdict["verdict"] != "pass")
    draft = state["manuscript"]
    if goal == "paper":
        journal = gate.get("lifecycle") and gate["level"] == "journal"
        if journal:
            venue = article.plan(jobs, defense, stale, inspect, stop)
            if "action" in venue:
                return venue
        step = empirical(tasks, jobs, defense, stale)
        if journal and step["required"] == "paper":
            step = article.chapters(step, jobs, venue, stale, inspect, stop)
        if step["required"] != "paper" or not draft:
            return step
        if not set(step["depends"]).issubset(tasks[draft["task"]]["depends"]):
            return step
        depth = tasks[draft["task"]]["result"]["depth"]
        if journal and state.get("requested_revision") and draft.get("pdf") and not draft["next"]:
            step = inspect("paper", "revise-paper", revision_required=True,
                           **lifecycle.revise(tasks, draft, stale))
            return article.chapters(step, jobs, venue, stale, inspect, stop)
        if depth["open"] and draft["action"] != "reconcile-version":
            return stop("develop-chapter", revision_required=True, task=draft["task"],
                        repairs=depth["repairs"], source=depth["source"])
    if not draft:
        return stop("ready")
    if goal == "paper" and draft.get("pdf") and draft["action"] != "reconcile-version":
        if step := professional.issue(state, tasks[draft["task"]], inspect, draft["pdf"]):
            return step
    if draft["next"]:
        return inspect(draft["next"], depends=[draft["task"]], files=[draft["pdf"]],
                       reviewer_required=True)
    problems = [k for k, v in draft["checks"].items()
                if v["status"] != "complete" or v.get("verdict") != "pass"]
    if gate.get("lifecycle") and draft["action"] == "read-findings":
        if problems or draft["open_issues"]:
            # Do not automatically rewrite a rejection, missing evidence or a third failed round.
            if (lifecycle.can_revise(draft["checks"])
                    and sum(t.get("revision_of") is not None for t in jobs) < 2):
                step = inspect("paper", "revise-paper", revision_required=True, check_findings=problems,
                               **lifecycle.revise(tasks, draft, stale))
                if gate["level"] == "journal":
                    return article.chapters(step, jobs, venue, stale, inspect, stop)
                return step
        elif gate["level"] == "journal":
            step = lifecycle.editorial(state, inspect, stop)
            if step:
                return step
    result = stop(draft["action"], open_issues=draft["open_issues"], check_findings=problems,
                  revision_required=bool(problems or draft["open_issues"] or draft["action"] != "read-findings"))
    if state.get("editor"):
        advice = lifecycle.advice(state["editor"])
        result.update(editorial_advice=advice, revision_advised=advice["revision_advised"],
                      open_issues=sorted(set(draft["open_issues"]) | set(advice["open_items"])))
    return result


def empirical(tasks, jobs, defense, stale):
    plans = [t for t in jobs if t["need"] == "packages"]
    if not plans:
        return inspect("packages", depends=[defense])
    current = plans[-1]
    seq = current["seq"]
    if seq in stale or current["status"] != "finish":
        return stop("repair-packages", task=seq)
    items = current["result"]["packages"]
    children = [t for t in jobs if seq in t["depends"]]
    runs = {}
    remedied = {}
    for p in items:
        key = p["package_id"]
        limitations = {}
        for dep in p["blocked_by"]:
            needed = p["requires_support"].get(dep, [])
            outcomes = runs[dep]["result"]["execution"]["hypothesis_outcomes"]
            review = tasks[remedied[dep]] if dep in remedied else None
            assessment = review["result"]["assessment"] if review else None
            allowed = set(needed)
            if assessment is not None and assessment["restricted"]:
                retained = [r for r in assessment.get("retained_support", [])
                            if r["claim_id"] == p["claim_id"] and r["source_sha256"] == p["source_sha256"]]
                allowed = {r["hypothesis"] for r in retained}
                repair = tasks[review["assesses"]]["result"]["repair"]
                limitations[dep] = dict(review=review["seq"], repair=repair["source"], claims=repair["decisions"],
                                        findings=assessment.get("decisions", []), retained_support=retained)
            missing = [h for h in needed if outcomes.get(h) != "supported" or h not in allowed]
            if missing:
                if (dep in limitations and not assessment.get("retained_support")
                        and all(outcomes.get(h) == "supported" for h in needed)):
                    step = lifecycle.limited_replan(current, runs[dep], tasks, remedied[dep], key, inspect)
                    if step:
                        return step
                return stop("unsupported-dependency", package=key, dependency=dep, hypotheses=missing)
        attempts = [t for t in children if t.get("package") == p]
        if not attempts:
            parents = [runs[k] for k in p["blocked_by"]]
            return inspect("execute", package=p, **({"limitations": limitations} if limitations else {}),
                           depends=[seq, *(t["seq"] for t in parents), *remedied.values()],
                           files=[p["source"], *(t["result"]["execution"]["execution_receipt"]
                                                   for t in parents)])
        last = attempts[-1]
        if last["seq"] in stale or last["status"] != "finish" or not last["result"]["execution"]["eligible"]:
            return stop("repair-execution", task=last["seq"], package=key)
        runs[key] = last
        action, resolved = lifecycle.empirical_step(last, tasks, children, stale, inspect, stop)
        if action:
            return action
        if resolved:
            remedied[key] = resolved
    # Independent terminal branches each need their own review. Include upstream evidence.
    upstream = {k for p in items for k in p["blocked_by"]}
    deps = [seq, *(t["seq"] for t in runs.values()), *remedied.values()]
    receipts = [t["result"]["execution"]["execution_receipt"] for t in runs.values()]
    reviews = []
    for key, run in runs.items():
        if key in upstream or key in remedied:
            continue
        target = run["result"]["execution"]["execution_receipt"]
        panels = [t for t in children if t.get("target") == target]
        if not panels:
            return inspect("challenge", "result-review", depends=deps, files=receipts,
                           target=target, reviewer_required=True)
        panel = panels[-1]
        if (panel["seq"] in stale or panel["status"] != "finish"
                or panel["result"]["panel"]["verdict"] != "pass"):
            return stop("repair-results", task=panel["seq"], target=target)
        reviews.append(panel["seq"])
    return inspect("paper", depends=deps + reviews, files=receipts)
