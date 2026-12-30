"""Route bounded follow-up work. The journal is the only source of live dependencies."""
import re
import unicodedata
from pathlib import Path

from mission import digest, resolve

REVISION = re.compile(
    r"(?:(?:依|照|按|根據|回覆|針對).{0,36}(?:審|意見|評語|建議|回饋).{0,20}(?:修|改|回覆|回應)"
    r"|(?:修訂|修正|修稿|改稿|重寫|修改).{0,18}(?:審查|審稿|意見|稿件|全文|論文|期刊)"
    r"|(?:逐[點項]回覆|改稿|修稿)|(?:revise|rewrite|revision|address).{0,40}(?:review|feedback|paper|manuscript|referee))", re.I)
REREVIEW = re.compile(r"另外.{0,5}審|再.{0,5}(?:審一次|送審|審查|複審)|重新審|re-review", re.I)


def setup_words(request):
    """Separate a ban on submission from a positive local setup instruction.

    Only mask a bounded publication clause for routing. Preserve the original
    utterance in the journal. A --new grant and an empty project are still required.
    """
    text = unicodedata.normalize("NFKC", request).replace("’", "'")
    positive = re.search(r"(?:可以|請|幫我|同意|允許|直接).{0,8}(?:開|建|啟動|初始化).{0,10}(?:專案|工作區|新案)"
                         r"|(?:start|open|initialize|create)\s+(?:a\s+)?(?:new |blank )*(?:project|workspace)\b",
                         text, re.I)
    if positive:
        text = re.sub(r"(?:先)?(?:不要|不用|請勿|先不)(?:真的|實際|直接|對外|代為|幫我)*"
                      r"(?:投稿|送出|發表|公開)(?=[,。!？?、;\s]|$)"
                      r"|\b(?:do not|don't|never)\s+(?:actually\s+)?(?:submit|publish)"
                      r"(?:\s+the\s+(?:paper|manuscript))?(?:\s+(?:yet|externally))?(?=[.!?,;]|$)",
                      " ", text, flags=re.I)
    return text


def declined(request):
    return re.search(r"不要|不用|先不|請勿|暫停|別(?:再)?(?:開|建)|不(?:想|同意|允許)"
                     r"|\b(?:don't|do not)(?! know\b)|\bnever (?:start|open|create|initialize)\b|not now",
                     setup_words(request), re.I)


def bootstrap(root, db, authorized, destination, events):
    """An empty ledger is insufficient evidence of a new project."""
    if not destination:
        return "deliverable"
    own = {db, *(Path(str(db) + s) for s in ("-journal", "-wal", "-shm"))}
    if events or any(path not in own and path.name not in (".git", ".agents")
                     for path in root.iterdir()):
        return "project-choice"
    if not authorized:
        return "confirm-new"
    return None


def setup_task(tasks):
    return next((t for t in reversed(list(tasks.values())) if t.get("bootstrap")), None)


def readings(tasks, draft, stale):
    reports = {x["report"] for x in draft["checks"].values()}
    return [t for t in tasks.values() if t.get("checking") == draft["task"]
            and t["status"] == "finish" and t["seq"] not in stale
            and t["result"]["finding"]["report"] in reports]


def revise(tasks, draft, stale):
    writer = tasks[draft["task"]]
    readers = readings(tasks, draft, stale)
    dependencies = [writer["seq"], *(t["seq"] for t in readers), *writer["depends"]]
    files = [draft["pdf"], writer["result"]["depth"]["source"]]
    issues = set(draft["open_issues"])
    from professional import current
    if expert := current(tasks, writer["seq"], stale):
        dependencies.append(expert["seq"])
        advice_record = expert["result"]["professional"]
        files.append(advice_record["report"])
        issues.update(advice_record["issues"])
    for reader in readers:
        finding = reader["result"]["finding"]
        files.extend(reader["result"]["files"])
        issues.update(finding.get("issues", []))
        issues.update(i.strip() for row in finding.get("citation_issues", []) for i in row.split(",")
                      if i.strip() and i.strip() != "none")
    change = dict(revision_of=writer["seq"], unresolved=sorted(issues), owner=writer["actor"])
    latest = last_editor(tasks, writer["seq"])
    if latest and not retired(latest, stale):
        dependencies.append(latest["seq"])
        opinion = latest["result"]["editor"]
        change["editorial_advice"] = advice(opinion)
    elif not latest and writer.get("editorial_advice"):
        # A panel may request another revision before the next editorial reading.
        change["editorial_advice"] = writer["editorial_advice"]
    if "editorial_advice" in change:
        files.append(change["editorial_advice"]["report"])
    return dict(change, depends=list(dict.fromkeys(dependencies)), files=list(dict.fromkeys(files)))


def review_ready(tasks, draft, stale):
    return {t["need"] for t in readings(tasks, draft, stale)} == {"review", "citations"}


def can_revise(checks):
    """A bounded repair may remove an unverified attribution. It never makes it verified."""
    if set(checks) != {"review", "citations"}:
        return False
    panel, citations = checks["review"], checks["citations"]
    if panel.get("status") != "complete" or panel.get("verdict") not in (
            "pass", "minor-revision", "major-revision"):
        return False
    verdict = citations.get("verdict")
    if citations.get("status") == "complete" and verdict == "pass":
        return True
    if citations.get("status") not in ("complete", "partial") or verdict != "repair":
        return False
    rows = citations.get("citation_issues", [])
    return len(rows) == 1 and all(
        k.strip().casefold() not in ("", "none", "unknown", "tbd", "-", "?")
        for k in rows[0].split(","))


def retired(task, stale):
    return task["status"] != "finish" or task["seq"] in stale


def empirical_step(run, tasks, jobs, stale, inspect, stop):
    """Repair a flagged upstream run before allowing any downstream use."""
    execution = run["result"]["execution"]
    data = execution.get("diagnostics")
    if not data or not data["issues"]:
        return None, None
    key = run["seq"]
    target = execution["execution_receipt"]
    prior = None
    for item in jobs:
        if item.get("repair_for") == key:
            if retired(item, stale):
                return stop("repair-execution", task=item["seq"]), None
            prior = item
        if prior and item.get("assesses") == prior["seq"]:
            if retired(item, stale):
                return stop("repair-results", task=item["seq"]), None
            result = item["result"]
            if result["assessment"]["verdict"] == "pass" and result["panel"]["verdict"] == "pass":
                return None, item["seq"]
            return stop("repair-results", task=item["seq"], target=target), None
    chain = [key, *run["depends"]]
    if prior is None:
        return inspect("method", "empirical-repair", depends=chain, files=[target, data["source"]],
                       repair_for=key, issues=data["issues"], owner=run["actor"]), None
    return inspect("challenge", "repair-review", depends=[*chain, prior["seq"]],
                   files=[target, *prior["result"]["files"]], target=target,
                   assesses=prior["seq"], reviewer_required=True), None


def limited_replan(plan, run, tasks, review, successor, inspect):
    """Offer one bounded planning pass. A restricted result still cannot start execution."""
    if plan.get("lifecycle") != 4 or plan.get("limited_replan"):
        return None
    panel = tasks[review]
    response = tasks[panel["assesses"]]
    decisions = response["result"]["repair"]["decisions"]
    accepted = {d["id"]: d["finding"] for d in panel["result"]["assessment"]["decisions"]
                if d["decision"] == "accept-limit"}
    if not accepted or any(d["action"] == "withdraw" or d["id"].endswith(":convergence")
                           for d in decisions):
        return None
    limits = [dict(id=d["id"], claim=d["claim"], finding=accepted[d["id"]])
              for d in decisions if d["id"] in accepted]
    packages = plan["result"]["packages"]
    context = dict(plan=plan["seq"], review=review, upstream=run["package"]["package_id"],
                   downstream=successor, limits=limits,
                   instructions="Only replan within the approved question, resources and frozen tests. "
                                "Reissue the whole graph at fresh versions and paths. Include each limit ID "
                                "and remaining claim verbatim in the upstream and downstream packages. "
                                "Keep every support edge, rerun all checks and seek consent for changes.")
    return inspect("packages", "replan-limited-dependency", limited_replan=context,
                   depends=[plan["seq"], run["seq"], response["seq"], review],
                   files=list(dict.fromkeys([*(p["source"] for p in packages),
                                             *(p["index"] for p in packages),
                                             response["result"]["repair"]["source"],
                                             *panel["result"]["assessment"]["files"]])))


def verify_replan(root, replacement, old, context):
    """Do not resolve an adverse finding by silently dropping a test or reusing a receipt."""
    proposed = {p["package_id"]: p for p in replacement}
    if set(proposed) != {p["package_id"] for p in old}:
        raise ValueError("retain every package in the reviewed plan")
    for original in old:
        key = original["package_id"]
        new = proposed[key]
        if any(new[k] != original[k] for k in ("hypotheses", "requires_support", "blocked_by", "reviewer")):
            raise ValueError("retain frozen hypotheses, support edges and reviewer")
        if any(new[k] == original[k] for k in ("version", "source", "claim_id", "index")):
            raise ValueError("use fresh versions, paths and claims for a restricted replan")
        if key in (context["upstream"], context["downstream"]):
            body = resolve(root, new["source"]).read_text("utf-8-sig")
            if any(row["id"] not in body or row["claim"] not in body for row in context["limits"]):
                raise ValueError("carry each independent limit ID and remaining claim into both packages")


def last_editor(tasks, draft):
    return next((t for t in reversed(tasks.values()) if t.get("editor_for") == draft), None)


def advice(opinion):
    """Separate a recommendation to the researcher from mandatory integrity checks."""
    decision = opinion["recommendation"]
    issues = opinion["open_items"]
    return dict(recommendation=decision, open_items=issues, report=opinion["report"],
                report_sha256=opinion["report_sha256"], advisory_only=True,
                revision_advised=decision != "consider-submission" or bool(issues))


def excluded(state):
    latest = last_editor(state["tasks"], state["manuscript"]["task"])
    if latest and latest["status"] != "pending" and retired(latest, state["stale"]):
        latest = None
    roles = {t["actor"] for t in state["tasks"].values()
             if t is not latest}
    roles.update(d["actor"] for d in state["decisions"])
    for t in state["tasks"].values():
        result = t.get("result", {})
        roles.update(result.get("depth", {}).get("journal", {}).get("chapter_reviewers", []))
        roles.update(result.get("panel", {}).get("reviewers", []))
    return sorted(roles)


def question(state):
    gate = state["admission"]
    return gate.get("commission", {}).get("original", gate["direction"])


def editorial_context(state):
    """Only the original direction, refined question and intended readership."""
    gate, tasks = state["admission"], state["tasks"]
    key = state["manuscript"]["task"]
    refined = tasks[gate["completed"]["question"]]["result"]["receipt"]["question"]
    outlet = tasks[key]["result"]["depth"]["journal"]["outlet"]
    return dict(task=key, question=question(state), confirmed_question=refined,
                level=gate["level"], journal=outlet)


def role_key(name):
    return "".join(unicodedata.normalize("NFKC", name).split()).casefold()


def blind_directory(root):
    """Give the editor a write location without exposing a directory listing."""
    config = root / ".research/config.yaml"
    if not config.exists() and not config.is_symlink():
        return "."
    source = resolve(root, ".research/config.yaml")
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("Use uv run --no-project --with pyyaml python for configured projects") from exc
    try:
        doc = yaml.safe_load(source.read_text(encoding="utf-8"))
        folder = doc.get("canonical", {}).get("reviews", ".")
    except (yaml.YAMLError, AttributeError) as exc:
        raise ValueError("check canonical.reviews in project configuration") from exc
    if not isinstance(folder, str) or not folder.strip():
        raise ValueError("expected a project reviews directory")
    path = (root / folder).resolve()
    if not path.is_relative_to(root) or not path.is_dir():
        raise ValueError("missing or out-of-project reviews directory")
    return path.relative_to(root).as_posix()


def preflight(state, actor):
    step = state["frontier"]
    if step["required"] != "editor-blind" or not actor.strip():
        raise ValueError("no pending editorial precommitment")
    if role_key(actor) in {"self", "author", *map(role_key, excluded(state))}:
        raise ValueError("use a fresh editor")
    return dict(editorial_context(state), actor=actor,
                fields=["actor", "question", "contribution_test", "design_test", "rejection_test"],
                output="*-editor-blind.json",
                instructions="Set tests before reading the manuscript or reports. Create a new file in "
                             "output_dir relative to the project root. Do not list or overwrite other files.")


def editorial(state, inspect, stop):
    draft, tasks = state["manuscript"], state["tasks"]
    key = draft["task"]
    latest = last_editor(tasks, key)
    if latest and not retired(latest, state["stale"]):
        state["editor"] = dict(task=latest["seq"], **latest["result"]["editor"])
        return None
    blind = state.get("blind")
    if latest and (not blind or blind["seq"] <= latest["seq"]):
        return stop("editor-blind", reviewer_required=True, supersedes=latest["seq"])
    if not blind:
        return stop("editor-blind", reviewer_required=True)
    if not blind["valid"] or role_key(blind["actor"]) in set(map(role_key, excluded(state))):
        return stop("editor-blind", reviewer_required=True, changed=True)
    readers = readings(tasks, draft, state["stale"])
    writer = tasks[key]
    depth = writer["result"]["depth"]
    evidence = {t["result"]["finding"]["report"]: t["result"]["files"][t["result"]["finding"]["report"]]
                for t in readers}
    evidence[depth["ledger"]] = writer["result"]["files"][depth["ledger"]]
    concerns = set()
    if expert := state.get("professional"):
        evidence[expert["report"]] = expert["report_sha256"]
        concerns.update(expert["issues"])
    info = depth["journal"]
    concerns.update("chapter:" + title for title in info["unresolved"])
    concerns.update("outlet:" + warning for warning in info["warnings"])
    if prior := writer.get("editorial_advice"):
        evidence[prior["report"]] = prior["report_sha256"]
        concerns.update(prior["open_items"])
    for path, sha in writer["result"]["files"].items():
        if path.endswith(("comparison.json", "-chapters.json")):
            evidence[path] = sha
    for i in writer["depends"]:
        result = tasks[i]["result"]
        data = result.get("execution", {}).get("diagnostics")
        if data:
            concerns.update(x["id"] for x in data["issues"])
            evidence[data["source"]] = data["files"][data["source"]]
        if "assessment" in result:
            evidence.update({p:h for p,h in result["files"].items() if p.endswith("-repair-review.json")})
    bundle = dict(evidence=evidence, concerns=sorted(concerns), main=depth["source"], pdf=draft["pdf"],
                  excluded=excluded(state), actor=blind["actor"],
                  blind=blind["path"], blind_sha256=blind["blind_sha256"], question=question(state))
    return inspect("review", "editorial-assessment", depends=[key, *(t["seq"] for t in readers)],
                   files=[*evidence, depth["source"], draft["pdf"], blind["path"]], editor_for=key,
                   editorial=bundle, reviewer_required=True, owner=blind["actor"])


def check_editor(root, task, files, state, tools):
    info = task["editorial"]
    reports = [p for p in files if p.endswith("-editor.json")]
    if len(reports) != 1:
        raise ValueError("attach one independent *-editor.json")
    result = tools["check"](root, info["main"], info["pdf"], reports[0], actor=task["actor"],
                            excluded=excluded(state), question=info["question"], evidence=info["evidence"],
                            concerns=info["concerns"], blind_sha256=info["blind_sha256"])
    return dict(result, report=reports[0])


def current_blind(events, draft, root):
    if not draft:
        return None
    for item in reversed(events):
        if item["op"] == "blind" and item["task"] == draft["task"]:
            try:
                valid = digest(resolve(root, item["path"])) == item["blind_sha256"]
            except (ValueError, OSError):
                valid = False
            return dict(item, valid=valid)
    return None


def transfers(tasks, gate, stale):
    """Return references instead of copying changing material into permanent memory."""
    after = gate["intake"]
    records = []
    for i, task in tasks.items():
        if i <= after or task["status"] != "finish" or i in stale:
            continue
        result = task["result"]
        if not (task.get("guided_delivery") or task.get("checking") or task.get("editor_for")
                or task.get("professional_for")):
            continue
        row = dict(task=i, skill=task["skill"], actor=task["actor"], summary=result["text"],
                   evidence=list(result["files"]))
        if data := result.get("execution", {}).get("diagnostics"):
            row.update(issues=data["issues"], diagnostics=data["source"])
        for field in ("repair", "assessment", "editor", "professional"):
            if field in result:
                row[field] = {k:v for k,v in result[field].items() if k not in ("files", "evidence")}
        if depth := result.get("depth"):
            row.update(repairs=depth["repairs"], journal=depth.get("journal"))
        if "fit" in result:
            row["fit"] = result["fit"]
        if finding := result.get("finding"):
            row.update(report=finding["report"], issues=finding.get("issues", finding.get("citation_issues", [])))
        records.append(row)
    return records


def trace(state):
    """Observed local transitions only. Reading bytes cannot verify host skill selection."""
    rows = []
    for key, task in state["tasks"].items():
        outcome = task.get("result", {})
        rows.append(dict(task=key, actor=task["actor"], skill=task["skill"],
                         trigger=task.get("trigger", "legacy"), automatic=bool(task.get("automatic")),
                         instruction=task["instruction"], status=task["status"],
                         interface=outcome.get("interface"), stale=key in state["stale"],
                         evidence=outcome.get("files", {}), depends=task["depends"],
                         applications=task.get("app_readings", {}) if not task.get("editor_for") else {},
                         reviews=task.get("checking") or task.get("editor_for") or task.get("professional_for")
                         or task.get("chapter_writer") or task.get("assesses"),
                         native_invocation=None))
    return dict(tasks=rows, automatic=sum(t["automatic"] for t in rows),
                commission=state["admission"].get("commission"),
                applications=state["field"].get("application_sha256", {}),
                skills=sorted({t["skill"] for t in rows}), native_selection_verified=False,
                academic_approval=False, submission_authorized=False)
