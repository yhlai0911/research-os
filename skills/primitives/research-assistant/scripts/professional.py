"""Issue one cross-application review on the frozen source before general panels.

Criteria, specialists and references belong to user-installable applications.
The core checks attribution and evidence. The judgement belongs to the reader.
"""
import csv
import hashlib
import math
import json
from pathlib import Path

import admission
import commission
import field_fit
import lifecycle
from mission import digest, resolve


def fingerprint(contents):
    return {name: {p: hashlib.sha256(body.encode()).hexdigest() for p, body in docs.items()}
            for name, docs in contents.items()}


def readings(context, *, hashes):
    docs = {}
    for name, app in context.get("applications", {}).items():
        base = Path(app["folder"]).resolve()
        paths = ["SKILL.md", *(x["guide"] for x in app["specialists"])]
        for rel in ("references/knowledge.md", "assets/report-template.md"):
            if (base / rel).is_file():
                paths.append(rel)
        docs[name] = {p: resolve(base, p).read_bytes().decode("utf-8") for p in paths}
    return fingerprint(docs) if hashes else docs


def independent(state, actor):
    seen = {t["actor"] for t in state["tasks"].values()}
    seen.update(d["actor"] for d in state["decisions"])
    for task in state["tasks"].values():
        result = task.get("result", {})
        seen.update(result.get("panel", {}).get("reviewers", []))
        seen.update(result.get("depth", {}).get("journal", {}).get("chapter_reviewers", []))
    if lifecycle.role_key(actor) in {"self", "author", *map(lifecycle.role_key, seen)}:
        raise ValueError("assign a fresh independent specialist")


def current(tasks, key, stale):
    return next((t for t in reversed(tasks.values()) if t.get("professional_for") == key
                 and t["status"] == "finish" and t["seq"] not in stale), None)


def issue(state, writer, inspect, pdf=None):
    gate = state["admission"]
    origin = gate.get("commission")
    if not origin:
        return
    key = writer["seq"]
    tasks = state["tasks"]
    if reader := current(tasks, key, state["stale"]):
        state["professional"] = dict(task=reader["seq"], **reader["result"]["professional"])
        return
    apps = field_fit.requirements(state["field"], text=selected_text(state))
    rubric = {}
    for name, app in apps.items():
        for track in [app, *app["specialists"]]:
            for item in track["criteria"]:
                rubric[name + "/" + item["id"]] = item
    for i, _ in enumerate(origin["methods"], 1):
        rubric[f"method/{i}"] = dict(
            requirement="Test the original named model against the actual estimand, specification, "
                        "parameters, uncertainty, rival, diagnostics and support. Identify substitution.",
            retest="Reconstruct from sealed numerical results or identify missing evidence. "
                   "For proposals test the planned identifying variation and feasibility.")
    if not rubric:
        return
    source = writer["result"]["depth"]["source"] if pdf else writer["result"]["source"]
    sealed = {}
    for k in writer["depends"]:
        run = tasks[k]["result"].get("execution", {})
        if run.get("eligible"):
            sealed.update(run.get("model_outputs", {}))
    return inspect("review", "discipline-review", depends=[key], files=[source] + ([pdf] if pdf else []),
                   professional_for=key, target=source, reviewer_required=True, rubric=rubric,
                   model_test=dict(commission=origin["sha256"], selection=commission.binding(state),
                                   outputs=sealed, pdf=pdf))


def selected_text(state, choice=None):
    gate = state["admission"]
    if choice or gate.get("choice"):
        row = commission.menu(state)[choice or gate["choice"]]
        return "\n".join(row[k] for k in ("question", "method", "target"))
    return ""


def template(task):
    return dict(reviewer=task["actor"], target=task["target"], source_sha256=task["inputs"][task["target"]],
                commission=task["model_test"]["commission"], strongest_objection="", reversal="",
                recommendation="", checks={k: dict(status="", line=None, excerpt="", reason="", retest="")
                                           for k in task["rubric"]})


def locate(row, path, key):
    n, excerpt = row.get("line"), row.get("excerpt")
    lines = path.read_text("utf-8").splitlines()
    if (type(n) is not int or not 1 <= n <= len(lines) or not isinstance(excerpt, str)
            or not excerpt.strip() or excerpt not in lines[n-1]):
        raise ValueError("give an exact excerpt on the stated line for " + key)


def estimate_tables(root, diagnostics):
    """Restrict method evidence to checked fit outputs from the actual run."""
    fits = diagnostics["summary"].get("fits", {})
    if not (name := fits.get("file")):
        return {}
    design = resolve(root, diagnostics["source"])
    spec = json.loads(design.read_text("utf-8"), object_pairs_hook=admission.distinct_fields)["fits"]
    columns = spec.get("parameters")
    reserved = {spec["key"], spec.get("converged")}
    with resolve(root, name).open(encoding="utf-8-sig", newline="") as stream:
        fields = next(csv.reader(stream))
    if (not isinstance(columns, list) or not columns or
            any(not isinstance(c, str) or c not in fields or c in reserved for c in columns)
            or len(set(columns)) != len(columns)):
        raise ValueError("declare fits.parameters with the fitted parameter column names for the named model")
    return {name: dict(sha256=diagnostics["files"][name], parameters=columns, converged=spec.get("converged"))}


def check_estimate(root, sealed, pair, key):
    name = pair.get("file") if isinstance(pair, dict) else None
    if not isinstance(name, str) or name not in sealed or digest(resolve(root, name)) != sealed[name]["sha256"]:
        raise ValueError("cite actual sealed estimates or report model evidence as failed")
    column = pair.get("column")
    if column not in sealed[name]["parameters"]:
        raise ValueError("cite a declared parameter column")
    source = resolve(root, name)
    locate(pair, source, key)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        for row in rows:
            if rows.line_num != pair["line"]:
                continue
            success = sealed[name]["converged"]
            if success and row[success].strip().lower() not in ("1", "true"):
                raise ValueError("nonconverged row cannot establish the model")
            value = row[column].strip()
            if value and value in pair["excerpt"] and math.isfinite(float(value)):
                return
    raise ValueError("cite a finite fitted parameter on its exact row")


def verify(root, state, task, files):
    paths = [p for p in files if p.endswith("-professional.json")]
    if len(paths) != 1:
        raise ValueError("attach one independent *-professional.json")
    path = paths[0]
    doc = json.loads(resolve(root, path).read_text("utf-8"), object_pairs_hook=admission.distinct_fields)
    if not isinstance(doc, dict):
        raise ValueError("invalid specialist report")
    expected = template(task)
    for key in ("reviewer", "target", "source_sha256", "commission"):
        if doc.get(key) != expected[key]:
            raise ValueError("mismatched professional review " + key)
    admission.require(doc, "strongest_objection reversal recommendation")
    checks = doc.get("checks")
    if not isinstance(checks, dict) or set(checks) != set(task["rubric"]):
        raise ValueError("address every activated criterion")
    issues, applicable, reasons = [], set(), set()
    failed = False
    for key, row in checks.items():
        admission.require(row, "status reason retest excerpt")
        status = row["status"]
        if status not in ("met", "limited", "failed", "not-applicable"):
            raise ValueError("report the disposition of " + key)
        locate(row, resolve(root, task["target"]), key)
        if status != "not-applicable":
            applicable.add(key.split("/")[0])
        if status in ("limited", "failed"):
            issues.append(key)
            failed |= status == "failed"
        if key.startswith("method/"):
            if status == "not-applicable":
                raise ValueError("requested model is mandatory")
            if status != "failed" and task["model_test"]["pdf"]:
                pair = row.get("estimates", {})
                check_estimate(root, task["model_test"]["outputs"], pair, key)
                admission.require(row, "parameters inference diagnostics rival")
        reasons.add(lifecycle.role_key(row["reason"]))
    if len(reasons) != len(checks) or applicable != {k.split("/")[0] for k in checks}:
        raise ValueError("give distinct findings and assess each active application")
    rec = doc["recommendation"]
    if rec not in ("pass", "minor-revision", "major-revision", "reject", "insufficient-evidence"):
        raise ValueError("invalid specialist recommendation")
    if failed and rec in ("pass", "minor-revision") or issues and rec == "pass":
        raise ValueError("specialist recommendation understates reported defects")
    if rec != "pass" and not issues:
        issues.append("professional/recommendation")
    return dict(reviewer=task["actor"], report=path, report_sha256=files[path], recommendation=rec,
                issues=issues, strongest_objection=doc["strongest_objection"], reversal=doc["reversal"],
                academic_approval=False)
