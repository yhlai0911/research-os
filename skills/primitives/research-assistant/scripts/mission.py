"""Select a bounded task and inspect receipts. No native dispatch or automatic grades."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).absolute().parents[1]
with (HERE / "assets/signals.tsv").open(encoding="utf-8") as stream:
    RULES = {row["need"]: row for row in csv.DictReader(stream, delimiter="\t")}
WORKFLOWS = {r["name"] for r in json.loads(
    (HERE / "assets/workflow-routes.json").read_text(encoding="utf-8"))["workflows"]}


def route(need, mode, available, excluded=False):
    """Need is a classification from the original request and inspected state."""
    rule = RULES[need]
    name = rule["skill"]
    if excluded:
        action = "exclude"
    elif rule["selection"] == "user" and not (
            mode == "explicit" or mode == "guided" and name in WORKFLOWS):
        action = "explicit-only"
    elif not available:
        action = "prerequisite"
    else:
        action = "inspect"
    return dict(rule, action=action, executed=False, authorization_granted=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"missing or out-of-project evidence: {name}")
    return path


def audit(root, records):
    """Re-read recorded local evidence. An acknowledgement is not authentication."""
    root = root.resolve()
    seen, waiting, stale, pending, receipts = set(), {}, [], [], {}
    for row in records:
        task = row["id"]
        if not isinstance(task, str) or not task.strip() or task in seen:
            raise ValueError("missing or repeated task identity")
        seen.add(task)
        state = row["state"]
        if state not in ("selected", "attempted", "executed", "verified", "excluded", "waiting", "failed"):
            raise ValueError("unknown state")
        for k in ("why", "actor", "input", "handoff"):
            if not isinstance(row[k], str) or not row[k].strip():
                raise ValueError("missing " + k)
        if row["mode"] not in ("guided", "explicit", "implicit"):
            raise ValueError("bad selection mode")
        result = route(row["need"], row["mode"], True)
        if result["skill"] != row["skill"] or (result["action"] != "inspect" and state != "excluded"):
            raise ValueError("out of route")
        if state == "waiting":
            waiting[task] = row["handoff"]
        elif state in ("executed", "verified"):
            if row["interface"] not in ("native", "followthrough"):
                raise ValueError("name actual interface")
            for k in ("operation", "instruction_sha256", "output", "output_sha256"):
                if not isinstance(row[k], str) or not row[k].strip():
                    raise ValueError("missing execution evidence: " + k)
            if row["interface"] == "native" and not row.get("native_receipt"):
                raise ValueError("missing host receipt")
            files = {row["output"]: row["output_sha256"]}
            if row["interface"] == "native":
                files[row["native_receipt"]] = row["native_sha256"]
            if state == "verified":
                for k in ("reviewer", "finding", "acceptance", "acceptance_sha256"):
                    if not isinstance(row[k], str) or not row[k].strip():
                        raise ValueError("missing verification evidence")
                if row["acceptance"] == row["output"]:
                    raise ValueError("need a separate readback")
                files[row["acceptance"]] = row["acceptance_sha256"]
            for name, sha in files.items():
                if digest(resolve(root, name)) != sha:
                    stale.append([task, name])
            skill = HERE.parent / row["skill"] / "SKILL.md"
            if not skill.exists() and HERE.parent.name == "primitives":
                skill = HERE.parent.parent / "orchestrators" / row["skill"] / "SKILL.md"
            if not skill.exists() or digest(skill) != row["instruction_sha256"]:
                stale.append([task, "instructions"])
            receipts[task] = state
        elif state != "excluded":
            pending.append(task)
        if row.get("answers"):
            if row["answers"] not in waiting or not row.get("answer_source"):
                raise ValueError("unbound reply")
            del waiting[row["answers"]]
    return dict(events=len(seen), receipts=receipts, pending=pending, waiting=waiting,
                changed=stale, next="reconcile" if stale else "ask" if waiting else
                "inspect" if pending or not receipts else "readback",
                academic_approval=False, native_selection_verified=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--need", choices=RULES)
    group.add_argument("--audit", type=Path)
    cli.add_argument("--root", type=Path)
    cli.add_argument("--mode", choices=["guided", "implicit", "explicit"], default="implicit")
    cli.add_argument("--missing", action="store_true")
    cli.add_argument("--excluded", action="store_true")
    args = cli.parse_args()
    try:
        if args.audit:
            if args.root is None:
                cli.error("--audit requires an authorized --root")
            result = audit(args.root, [json.loads(line) for line in
                                       args.audit.read_text(encoding="utf-8").splitlines()])
        else:
            result = route(args.need, args.mode, not args.missing, args.excluded)
    except (KeyError, ValueError, TypeError, OSError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    success = result.get("next") == "readback" if args.audit else result["action"] == "inspect"
    raise SystemExit(0 if success else 3)
