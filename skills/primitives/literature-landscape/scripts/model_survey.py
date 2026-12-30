"""Check a named-method survey and source-route compatibility. Does not choose a model."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import runpy
import unicodedata

HERE = Path(__file__).resolve().parent
ED = runpy.run_path(str(HERE / "editions.py"))
VARIANT = "id role name claim construct unit support equation assumptions diagnostic distinction"
IDENTITY = "role name construct unit support equation assumptions".split()


def _norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _require(row, keys, context):
    for key in keys.split():
        v = row.get(key) if isinstance(row, dict) else None
        if (not isinstance(v, str) or _norm(v) in
                {"", "?", "-", "tbd", "todo", "n/a", "none", "待補", "未知", "未定", "不適用"}
                or v.strip().startswith("<")):
            raise ValueError(f"{context}: supply {key} with actual evidence or its specific limit")


def _rows(doc, key, fields, label):
    rows = doc.get(key) if isinstance(doc, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{label}: supply a non-empty {key} list")
    for i, row in enumerate(rows, 1):
        _require(row, fields, f"{label} {key}[{i}]")
    return rows


def _unique(rows, key, label):
    values = [_norm(r[key]) for r in rows]
    if len(values) != len(set(values)):
        raise ValueError(f"{label}: distinguish the {key} of each entry")


def _json(data):
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=ED["_trace"]["distinct"])


def _sources(root, path):
    hashes = {}

    def pin(p):
        file = (root / p).resolve()
        if not file.is_relative_to(root) or not file.is_file():
            raise ValueError(f"expected a project file under --root: {p}")
        data = file.read_bytes()
        hashes[file.relative_to(root).as_posix()] = hashlib.sha256(data).hexdigest()
        return data

    if not path.name.endswith("-model-survey.json"):
        raise ValueError("use a versioned *-model-survey.json")
    doc = _json(pin(path))
    _require(doc, "intent register claims guidance", "survey")
    if type(doc.get("schema_version")) is not int or doc["schema_version"] != 1:
        raise ValueError("use model survey schema_version 1")
    if any(Path(doc[k]).is_absolute() for k in ("register", "claims")):
        raise ValueError("supply project-relative register and claims paths")
    register = csv.DictReader(io.StringIO(pin(doc["register"]).decode("utf-8-sig")))
    if register.fieldnames != ED["FIELDS"]:
        raise ValueError("use the editions.csv header from literature-landscape/assets")
    editions = list(register)
    claims = _json(pin(doc["claims"]))
    _require(claims, "project scope version", "edition claims")
    if claims.get("mode") != "survey":
        raise ValueError("use survey mode in the edition claim inventory")
    base = (root / doc["claims"]).resolve().parent
    report = ED["inspect_claims"](editions, claims, root=base)
    for claim in report["extracts_checked"]:
        excerpt = claims["readings"][claim]["extract"]
        pin(base / excerpt["file"])
    return doc, hashes, claims, editions, report


def _extension(model, roles, survey):
    """A documented negative search limits the claim, not the reference method."""
    method = model["method"]
    if "extension" in roles:
        if "extension_limit" in model:
            raise ValueError(f"{method}: do not report absence alongside an extension")
        return None
    limit = model.get("extension_limit")
    _require(limit, "reason consequence", f"{method} needs an extension or a documented extension_limit")
    if survey is None:
        raise ValueError("supply --survey to verify a negative extension search")
    fields = "source query date result"
    logs = _rows(survey, "searches", fields, "admission")

    def key(row):
        return tuple(row[k] for k in fields.split())

    attempted = {key(r) for r in logs}
    searches = _rows(limit, "searches", fields, "extension_limit")
    if any(key(r) not in attempted for r in searches):
        raise ValueError(f"{method}: match the extension search to the admission log")
    return f"{method} extension unresolved: {limit['reason']} / {limit['consequence']}"


def _validate(root, path, methods, intent, survey):
    doc, hashes, claims, editions, readings = _sources(root, path)
    if intent is not None and doc["intent"] != intent:
        raise ValueError("copy the locked intent verbatim, not the proposed question")
    if not isinstance(methods, (list, tuple)) or not methods:
        raise ValueError("supply the original method labels")
    models = _rows(doc, "models", "method ambiguity original original_limit test reversal", "survey")
    _unique(models, "method", "survey")
    if len(models) != len(methods) or {r["method"] for r in models} != set(methods):
        raise ValueError("cover each locked method exactly once using its original label")
    if any(m not in doc["intent"] for m in methods):
        raise ValueError("each method must be an exact excerpt of the original intent")
    works = None
    if survey is not None:
        works = {(w["family"], w["url"]) for w in
                 _rows(survey, "works", "family url access", "admission") if w["access"] == "full"}
    trace = readings["trace"]
    anchors = {r["family"]: r["edition"] for r in editions if r["relation"] == "anchor"}
    attempted = {r["family"] for r in claims["alternatives"]}
    ready = set(readings["ready_for_readback"])
    unresolved = [f"{key}: {', '.join(reasons)}" for key, reasons in readings["open"].items()]
    requirements, sources, links = {}, {}, {}

    def body(key):
        if key not in ready:
            raise ValueError(f"{key}: cite a retained full-text passage/table from edition claims")
        item = trace[key]
        if works is not None and (item["family"], item["url"]) not in works:
            raise ValueError(f"{key}: match the full edition's family and URL in admission works")
        sources[key] = {k: item[k] for k in ("family", "edition", "url", "locator")}
        return item

    for model in models:
        method = model["method"]
        original = model["original"]
        if original not in claims["needs"]:
            raise ValueError(f"{method}: pin the original question in edition claims needs")
        family = claims["needs"][original]["family"]
        if original not in ready or trace[original]["edition"] != anchors[family]:
            if family not in attempted:
                raise ValueError(f"{original}: log an actual alternate search for the original edition")
            unresolved.append(f"{original} ({anchors[family]}): {model['original_limit']}")
        if original in ready:
            body(original)
        elif original in trace and claims["readings"][original]["decision"] == "retain":
            raise ValueError(f"{original}: withhold the unsupported original attribution")
        variants = _rows(model, "variants", VARIANT, method)
        for field in ("id", "name", "claim", "distinction"):
            _unique(variants, field, method)
        roles = [v["role"] for v in variants]
        if (roles.count("reference") != 1 or "rival" not in roles
                or set(roles) - {"reference", "extension", "rival"}):
            raise ValueError(f"{method}: use one reference, material extensions and a strongest rival")
        if limitation := _extension(model, roles, survey):
            unresolved.append(limitation)
        if any(v["claim"] == original and v["role"] != "reference" for v in variants):
            raise ValueError(f"{method}: separate the founding claim from extensions and rivals")
        if _norm(model["test"]) == _norm(model["reversal"]):
            raise ValueError(f"{method}: distinguish a separating test from an overturning result")
        requirements[method] = {}
        links[method] = dict(original=original, variants={v["id"]: v["claim"] for v in variants})
        assigned = []
        for v in variants:
            assigned.append(v["claim"])
            if len({_norm(v[k]) for k in ("equation", "assumptions", "diagnostic")}) != 3:
                raise ValueError(f"{v['id']}: separate specification, assumptions and checks")
            requirements[method][v["id"]] = {k: v[k] for k in IDENTITY}
        precedent = model.get("precedent")
        _require(precedent, "claim sample transport", f"{method} empirical precedent")
        if precedent["claim"] in {v["claim"] for v in variants}:
            raise ValueError("pin the application separately from the model definition")
        links[method]["precedent"] = precedent["claim"]
        assigned.append(precedent["claim"])
        seen = set()
        for key in assigned:
            item = body(key)
            proposition = (item["edition"], item["locator"], _norm(claims["readings"][key]["finding"]))
            if proposition in seen:
                raise ValueError(f"{key}: a renamed copy of the same finding cannot cover a new claim")
            seen.add(proposition)
    return dict(schema_version=1, intent=doc["intent"], methods=list(methods), evidence=hashes,
                guidance=doc["guidance"], unresolved=unresolved, requirements=requirements,
                sources=sources, links=links, entailment_verified=False, coverage_verified=False)


def validate(root, path, methods, *, intent=None, survey=None):
    """Verify the actual source objects, never a saved success flag."""
    try:
        return _validate(Path(root).resolve(), Path(path), methods, intent, survey)
    except (OSError, RuntimeError, TypeError, KeyError, AttributeError, csv.Error) as exc:
        raise ValueError(f"invalid model survey or edition evidence: {exc}") from exc


def check_routes(receipt, model_report):
    """Return source-compatible variants, never accept an access-driven substitution."""
    routes = _rows(receipt, "routes", "id verification", "access")
    _unique(routes, "id", "access")
    specs = model_report.get("requirements") if isinstance(model_report, dict) else None
    if not isinstance(specs, dict) or not specs:
        raise ValueError("supply the verified landscape requirements")
    attempted, compatible = set(), {}
    for route in routes:
        name = route["id"]
        if route["verification"] not in ("verified", "partial", "blocked"):
            raise ValueError(f"{name}: classify access first")
        blocked = route["verification"] == "blocked"
        checks = _rows(route, "model_checks", "method variant construct unit fidelity reason recovery", name)
        _unique(checks, "method", name)
        matched = {}
        for row in checks:
            method, key = row["method"], row["variant"]
            if method not in specs or key not in specs[method]:
                raise ValueError(f"{name}: use the surveyed method and variant ID")
            variant = specs[method][key]
            if variant["role"] == "reference":
                attempted.add(method)
            if row["fidelity"] not in ("same", "changed", "unknown"):
                raise ValueError(f"{name}: classify fidelity as same, changed or unknown")
            same = all(row[k] == variant[k] for k in ("construct", "unit"))
            if row["fidelity"] == "same" and not same:
                raise ValueError(f"{name}: observed construct or unit differs, correct fidelity")
            if not blocked and (row["fidelity"] != "same" or variant["role"] == "rival"):
                raise ValueError(f"{name}: block the incompatible route and test alternatives separately")
            matched[method] = key
        if not blocked:
            if set(matched) != set(specs):
                raise ValueError(f"{name}: cover all requested methods in a usable route")
            compatible[name] = matched
    if missing := set(specs) - attempted:
        raise ValueError(f"report the reference route even when blocked: {sorted(missing)}")
    return compatible


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path", type=Path)
    cli.add_argument("--root", type=Path, required=True)
    cli.add_argument("--method", action="append", required=True)
    cli.add_argument("--intent", required=True)
    cli.add_argument("--survey", type=Path, help="landscape or focused admission JSON (relative to root)")
    cli.add_argument("--access", type=Path, help="optional access admission JSON (relative to root)")
    args = cli.parse_args()
    try:
        root = args.root.resolve()

        def load(path):
            p = (root / path).resolve()
            if not p.is_relative_to(root):
                raise ValueError("admission file outside root")
            return _json(p.read_bytes())

        output = validate(root, args.path, args.method, intent=args.intent,
                          survey=load(args.survey) if args.survey else None)
        if args.access:
            output["compatible"] = check_routes(load(args.access), output)
    except (OSError, RuntimeError, ValueError, TypeError) as exc:
        cli.error(str(exc))
    print(json.dumps(output, ensure_ascii=False))
