"""Verify empirical diagnostics, subsequent evidence and independent readback.

Standard library only. Never execute a researcher's estimator or write to its inputs.
All paths are relative to --root or absolute paths under it.
"""
import argparse
import csv
import hashlib
import json
import math
import runpy
from collections import Counter
from pathlib import Path

OWNER = "methodology-designer"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def text(value, field):
    require(isinstance(value, str) and value.strip() and not value.strip().startswith("<"),
            f"provide {field}")
    return value.strip()


def obj(value, what):
    require(isinstance(value, dict), f"expected {what} object")
    return value


def items(value, what):
    require(isinstance(value, list), f"expected {what} list")
    return value


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"duplicate field {key}")
        out[key] = value
    return out


def number(value, field):
    try:
        x = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"expected numeric {field}") from exc
    require(not isinstance(value, bool) and math.isfinite(x), f"nonfinite or invalid {field}")
    return x


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def local(root, name):
    path = (root / text(name, "file path")).resolve()
    require(path.is_relative_to(root) and path.is_file(), f"missing or external file: {name}")
    return str(path.relative_to(root))


def record(path):
    return obj(json.loads(path.read_text("utf-8-sig"), object_pairs_hook=unique), path.name)


def inputs(root, files, suffix):
    verified = {}
    for name, value in files.items():
        key = local(root, name)
        require(key not in verified and value == sha(root / key), f"duplicate or changed: {name}")
        verified[key] = value
    names = [n for n in verified if n.endswith(suffix)]
    require(len(names) == 1, f"attach one *{suffix}")
    name = names[0]
    data = record(root / name)
    evidence = {p: h for p, h in verified.items() if p != name}
    return name, data, evidence


def locator(root, files, evidence):
    row = obj(evidence, "evidence")
    name = local(root, row.get("file"))
    require(name in files, f"attach evidence {name} separately")
    n = row.get("line")
    require(type(n) is int and n > 0, "expected positive evidence line")
    quote = text(row.get("excerpt"), "evidence excerpt")
    with (root / name).open(encoding="utf-8-sig") as stream:
        line = next((s for i, s in enumerate(stream, 1) if i == n), "")
    require(quote in line, f"evidence missing from {name} line {n}")
    return name


def table(root, files, spec):
    name = local(root, spec.get("file"))
    require(name in files, f"missing sealed CSV {name}")
    key = text(spec.get("key"), "row identifier column")
    with (root / name).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        require(key in fields and all(fields) and len(set(fields)) == len(fields),
                f"invalid header or missing key in {name}")
        seen = set()
        try:
            for row in reader:
                require(None not in row and None not in row.values(), f"ragged row in {name}")
                label = text(row[key], key)
                require(label not in seen, f"duplicate key {label} in {name}")
                seen.add(label)
                yield label, row
        except csv.Error as exc:
            raise ValueError(f"invalid CSV {name}") from exc
        require(seen, f"empty table {name}")


def flag(value, field):
    v = text(value, field).casefold()
    require(v in ("1", "0", "true", "false"), f"invalid Boolean in {field}")
    return v in ("1", "true")


def fitted(root, files, spec, report):
    obj(spec, "fits")
    if spec.get("file") is None:
        return {"not_applicable": text(spec.get("reason"), "no fitted model rationale")}
    success = spec.get("converged")
    if success is None:
        text(spec.get("convergence_exemption"), "no optimizer rationale")
    else:
        text(success, "convergence column")
    bounds = items(spec.get("bounds"), "bounds")
    if not bounds:
        text(spec.get("bounds_exemption"), "no parameter limits rationale")
    checks = []
    for b in bounds:
        obj(b, "bound")
        cols = [text(v, "column") for v in items(b.get("columns"), "parameter columns")]
        require(cols and len(cols) == len(set(cols)), "provide distinct parameter columns")
        lo = number(b["min"], "min") if "min" in b else None
        hi = number(b["max"], "max") if "max" in b else None
        tol = number(b.get("atol", 1e-8), "absolute tolerance")
        require(tol >= 0 and (lo is not None or hi is not None) and
                (None in (lo, hi) or lo < hi), "invalid parameter limits")
        checks.append(dict(columns=cols, lower=lo, upper=hi, atol=tol, hits=0))
    failures = n = 0
    for key, row in table(root, files, spec):
        n += 1
        if success is not None and not flag(row.get(success), success):
            failures += 1
            continue
        for b in checks:
            total = number(sum(number(row.get(c), c) for c in b["columns"]), "parameter sum")
            if ((b["lower"] is not None and total <= b["lower"] + b["atol"]) or
                    (b["upper"] is not None and total >= b["upper"] - b["atol"])):
                b["hits"] += 1
                b.setdefault("example", dict(key=key, total=total))
    if failures:
        report("convergence", f"{failures}/{n} fits failed to converge")
    for i, b in enumerate(checks, 1):
        if b["hits"]:
            report(f"boundary-{i}", f"{'+'.join(b['columns'])}: {b['hits']}/{n-failures} "
                   f"converged fits touch or exceed a declared bound")
    return dict(file=local(root, spec["file"]), n=n, failed=failures, bounds=checks)


def observations(root, files, spec, report):
    obj(spec, "observations")
    event, effect, cluster = (spec.get(k) for k in ("event", "effect", "cluster"))
    for key in ("event", "effect", "cluster"):
        if spec.get(key) is None:
            text(spec.get(key + "_exemption"), f"why {key} does not apply")
        else:
            text(spec[key], key + " column")
    for k in ["min_n"] + (["min_events"] if event else []):
        require(type(spec.get(k)) is int and spec[k] > 0, f"declare positive integer {k}")
    if cluster:
        cap = number(spec.get("max_share"), "maximum group share")
        require(0 < cap < 1, "max_share must be inside (0,1)")
    groups = Counter()
    deltas = []
    n = hits = 0
    for key, row in table(root, files, spec):
        n += 1
        occurs = event is None or flag(row.get(event), event)
        if occurs:
            hits += 1
        if cluster:
            groups[text(row.get(cluster), "group key")] += int(occurs)
        if effect:
            deltas.append((key, number(row.get(effect), effect)))
    result = dict(file=local(root, spec["file"]), n=n)
    if n < spec["min_n"]:
        report("sample", f"{n} observations below {spec['min_n']}")
    if event:
        result.update(events=hits)
        if hits < spec["min_events"]:
            report("events", f"{hits} events below {spec['min_events']}")
        if hits == n:
            report("no-contrast", "No non-events for event/non-event comparison")
    if cluster and hits:
        key, count = groups.most_common(1)[0]
        result.update(max_group=key, max_share=count / hits)
        if count / hits >= cap:
            report("concentration", f"group {key}: {count}/{hits} reaches share {cap}")
    if effect:
        require(n > 1, "a paired influence check needs at least two rows")
        try:
            total = math.fsum(d for _, d in deltas)
        except OverflowError as exc:
            raise ValueError("paired effect total overflow") from exc
        # No refit. Test only the direction of the mean realized difference.
        switches = [k for k, d in deltas if (total > 0 and total-d <= 0)
                    or (total < 0 and total-d >= 0) or (total == 0 and d != 0)]
        result.update(mean=total/n, switches=len(switches), examples=switches[:3])
        if switches:
            report("influence", f"omitting a single score changes sign or reaches/leaves "
                   f"zero at {len(switches)} keys, including {switches[0]}")
    return result


def check(root, receipt):
    """Recompute from receipt outputs. The dispatcher separately verifies the atomic seal."""
    root = Path(root).resolve()
    receipt_name = local(root, str(receipt))
    receipt = record(root / receipt_name)
    require(receipt.get("status") == "complete" and receipt.get("domain_verdict") == "continue",
            "a failed gate must return to the workpackage")
    files = {}
    for entry in items(receipt.get("outputs"), "outputs"):
        path = local(root, obj(entry, "output").get("path"))
        require(path != receipt_name and path not in files, "duplicate or circular output")
        files[path] = entry.get("sha256")
    name, spec, evidence = inputs(root, files, "-diagnostics.json")
    claim = text(receipt.get("claim_id"), "claim")
    require(claim == spec.get("claim_id"), "wrong diagnosis claim")
    author = text(receipt.get("owner"), "author")
    kind = spec.get("kind")
    issues = []

    def report(code, finding):
        issues.append(dict(id=f"{claim}:{code}", owner=OWNER, finding=finding))

    text(spec.get("rationale"), "procedure and source of screening choices")
    used = {name}
    if kind == "estimation":
        summary = dict(fits=fitted(root, evidence, spec.get("fits"), report),
                       observations=observations(root, evidence, spec.get("observations"), report))
        used.update(row["file"] for row in summary.values() if "file" in row)
    else:
        require(kind == "non-estimation" and "fits" not in spec and "observations" not in spec,
                "select estimation or a documented non-estimation")
        summary = dict(basis=locator(root, evidence, spec.get("basis")))
        used.add(summary["basis"])
    for i, issue in enumerate(items(spec.get("concerns", []), "concerns"), 1):
        used.add(locator(root, evidence, obj(issue, "concern").get("evidence")))
        report(f"concern-{i}", text(issue.get("finding"), "unresolved concern"))
    return dict(kind=kind, claim_id=spec["claim_id"], author=author, owner=OWNER,
                receipt_sha256=sha(root / receipt_name), source=name, issues=issues,
                files={p: files[p] for p in sorted(used)},
                summary=summary, merit_verified=False)


def match_issues(rows, expected):
    pending = {issue["id"] for issue in expected}
    require(pending, "no open issues")
    for item in items(rows, "decisions"):
        key = text(obj(item, "decision").get("id"), "issue ID")
        require(key in pending, f"unknown or repeated issue {key}")
        pending.remove(key)
        yield key, item
    require(not pending, f"unaddressed issues: {sorted(pending)}")


def fresh(root, previous, files):
    for name, digest in previous.items():
        require(sha(root / local(root, name)) == digest, f"stale evidence {name}")
    require(not set(previous).intersection(files), "use versioned response files")
    return {p: h for p, h in files.items() if h not in previous.values()}


def repair(root, diagnostics, files, actor=None):
    """Require one response per measured issue. Keep later work distinct from the original."""
    root = Path(root).resolve()
    name, response, evidence = inputs(root, files, "-repair.json")
    evidence = fresh(root, diagnostics["files"], evidence)
    owner = text(response.get("owner"), "repair owner")
    require(actor is None or owner.casefold() == actor.strip().casefold(), "repair owner mismatch")
    require(response.get("receipt_sha256") == diagnostics["receipt_sha256"], "wrong execution")
    require(response.get("preserve_primary") is True, "keep the primary result and checks")
    decisions, used = [], {name}
    for key, row in match_issues(response.get("decisions"), diagnostics["issues"]):
        action = row.get("action")
        require(action in ("recheck", "limit", "withdraw"), f"unknown response to {key}")
        if action == "recheck":
            require(row.get("post_hoc") is True, "label added checks post hoc")
            text(row.get("procedure"), "new procedure or command")
            text(row.get("comparison"), "changed versus primary estimate or observation")
        else:
            text(row.get("reason"), "why further analysis cannot support the original inference")
        if key.endswith(":convergence"):
            require(action != "limit", "withdraw failed estimates or recheck convergence")
        used.add(locator(root, evidence, row.get("evidence")))
        decisions.append(dict(id=key, action=action, claim=text(row.get("claim"), "remaining claim")))
    return dict(owner=owner, author=diagnostics["author"], decisions=decisions, source=name,
                receipt_sha256=diagnostics["receipt_sha256"], digest=sha(root / name),
                files={p: sha(root / p) for p in sorted(used)}, requires_review=True)


def retained_support(root, paths, repair_result, decisions, rows, evidence, used):
    """A limitation can preserve an existing premise only for its exact frozen use."""
    limits = {d["id"] for d in decisions if d["decision"] == "accept-limit"}
    require(limits and not any(d["decision"] == "revise" for d in decisions)
            and not any(d["action"] == "withdraw" for d in repair_result["decisions"])
            and not any(k.endswith(":convergence") for k in limits),
            "retained support needs accepted limits without withdrawal or unresolved convergence")
    require(paths, "attach the frozen index and ready packages for retained support")
    base = Path(__file__).resolve().parents[2]
    if base.name == "orchestrators":
        base = base.parent / "primitives"
    tools = runpy.run_path(str(base / "research-workspace-contract/scripts/atomic_claim.py"))
    paths = [root / local(root, str(p)) for p in paths]
    packages = tools["preflight_plan"](paths)
    require(packages and packages[0]["index"] == str(paths[0]), "wrong frozen index")
    claim = decisions[0]["id"].partition(":")[0]
    upstream = next((p for p in packages if p["claim_id"] == claim), None)
    require(upstream, "missing original attempt in frozen plan")
    run = tools["verified_execution"](Path(upstream["source"]), upstream["claim_id"], upstream["source_sha256"])
    receipt = root / local(root, run["execution_receipt"])
    require(run["eligible"] and sha(receipt) == repair_result["receipt_sha256"], "wrong sealed execution")
    original = {r["sha256"] for r in record(receipt)["outputs"]} | {repair_result["receipt_sha256"]}
    original.update(sha(p) for p in paths)
    require(not original.intersection(repair_result["files"].values())
            and not any(evidence.get(p) in original for p in used),
            "use fresh repair and review evidence")
    evidence = {p: h for p, h in evidence.items() if h not in original}
    available = {(p["claim_id"], p["source_sha256"], h) for p in packages
                 for h in p["requires_support"].get(upstream["package_id"], [])
                 if run["hypothesis_outcomes"].get(h) == "supported"}
    result = []
    for row in rows:
        obj(row, "retained support")
        key = tuple(text(row.get(k), k) for k in ("claim_id", "source_sha256", "hypothesis"))
        require(key in available, "unknown, unsupported or repeated frozen use")
        available.remove(key)
        reasons = obj(row.get("limits"), "limits")
        require(reasons.keys() == limits, "explain every accepted limit for this use")
        name = locator(root, evidence, row.get("evidence"))
        used.add(name)
        result.append(dict(claim_id=key[0], source_sha256=key[1], hypothesis=key[2],
                           scope=text(row.get("scope"), "scope"),
                           limits={k: text(v, "effect of limitation") for k, v in reasons.items()},
                           evidence=dict(row["evidence"], file=name)))
    return result


def review(root, repair_result, files, reviewers, *, plan_paths=()):
    """Verify an independent reader's issue-level disposition, including negative findings."""
    root = Path(root).resolve()
    name, panel, evidence = inputs(root, files, "-repair-review.json")
    evidence = fresh(root, repair_result["files"], evidence)
    person = text(panel.get("reviewer"), "independent reviewer")
    require(person.casefold() in {r.strip().casefold() for r in reviewers} and
            person.casefold() not in {repair_result[k].casefold() for k in ("author", "owner")},
            "repair review requires an independent reviewer on the current panel")
    require(panel.get("repair_sha256") == repair_result["digest"], "wrong repair digest")
    by_id = {d["id"]: d["action"] for d in repair_result["decisions"]}
    used, pending, decisions = {name}, [], []
    for key, row in match_issues(panel.get("decisions"), repair_result["decisions"]):
        decision = row.get("decision")
        require(decision in ("accept-check", "accept-limit", "revise"), "invalid issue decision")
        if decision == "accept-check":
            require(by_id[key] == "recheck", "a limitation cannot be upgraded to a verified result")
        used.add(locator(root, evidence, row.get("evidence")))
        decisions.append(dict(id=key, decision=decision,
                              finding=text(row.get("finding"), "independent finding")))
        if decision == "revise":
            pending.append(key)
    extra = {}
    if rows := items(panel.get("retained_support", []), "retained support"):
        extra["retained_support"] = retained_support(root, plan_paths, repair_result, decisions,
                                                     rows, evidence, used)
    return dict(verdict="revise" if pending else "pass", reviewer=person, open=pending, **extra,
                decisions=decisions, restricted=any(d["decision"] == "accept-limit" for d in decisions),
                files={p: sha(root / p) for p in sorted(used)}, merit_verified=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--repair", type=Path)
    p.add_argument("--actor")
    p.add_argument("--review", type=Path)
    p.add_argument("--reviewer")
    p.add_argument("--index", type=Path)
    p.add_argument("--source", type=Path, action="append", default=[])
    args = p.parse_args()
    root = args.root.resolve()
    if bool(args.repair) != bool(args.actor) or bool(args.review) != bool(args.reviewer):
        p.error("pair --repair with --actor, and --review with --reviewer")
    if args.review and not args.repair:
        p.error("review needs the repair files")
    if bool(args.index) != bool(args.source) or args.index and not args.review:
        p.error("supply --index and all --source paths together for a review")

    def attachments(source):
        path = root / local(root, str(source))
        manifest = record(path)
        linked = [obj(obj(row, "decision").get("evidence"), "evidence").get("file")
                  for row in items(manifest.get("decisions"), "decisions")]
        if source == args.review:
            linked.extend(obj(obj(row, "retained support").get("evidence"), "evidence").get("file")
                          for row in items(manifest.get("retained_support", []), "retained support"))
        names = [local(root, n) for n in [str(path), *linked]]
        return {n: sha(root / n) for n in names}

    try:
        out = check(root, args.receipt)
        if args.repair:
            out = repair(root, out, attachments(args.repair), args.actor)
        if args.review:
            paths = [args.index, *args.source] if args.index else []
            out = review(root, out, attachments(args.review), [args.reviewer], plan_paths=paths)
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
