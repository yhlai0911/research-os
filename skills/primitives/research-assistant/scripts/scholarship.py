"""Attach field-authored obligations to a task and verify their local evidence.
The journal, not a score or a model name, determines who may close a task.
"""
import json
from pathlib import Path
from mission import resolve

RULES = {
    "focused": "Compare an original mechanism, nearest application and contrary evidence. Locate passages, identify assumptions and state the unresolved contrast.",
    "comparison": "Map every question to inputs, operations, assumptions, alternatives, diagnostic failures and the decision each failure would change.",
    "defense": "Independently try to defeat the design. Return unsupported identification to its owner before execution.",
    "execute": "Cross-check the implemented procedure against the design and a rival. Record failed assumptions before interpreting results.",
    "draft": "Follow the whole argument from competing explanations to evidence. Present the implemented method and complete primary results before extensions.",
    "chapters": "Read the draft as a skeptical specialist. Locate missing reasoning, propose a specific repair and verify the response in the next version.",
    "professional": "Reconstruct the main inference from independent evidence. Distinguish reproducibility, validity, contribution and venue fit."
}


def contract(task):
    if task.get("editor_for"):
        return {}
    phase = ("professional" if task.get("professional_for") else
             task.get("stage") or task.get("article_step") or task.get("need"))
    if phase not in RULES:
        return {}
    checks = {}
    for name, app in task.get("field_context", {}).get("applications", {}).items():
        for row in app["criteria"]:
            if row["id"].startswith("VERIFY-"):
                checks[name + "/" + row["id"]] = dict(
                    test=row["requirement"], retest=row["retest"])
    return dict(phase=phase, guidance=RULES[phase], checks=checks)


def verify(root, task, hashes, depth=None):
    policy = task.get("scholarship", {})
    checks = policy.get("checks", {})
    if not checks:
        return {}
    reports = [k for k in hashes if k.endswith(".scholarship.json")]
    if len(reports) != 1:
        raise ValueError("attach one *.scholarship.json with evidence for " + ", ".join(checks))
    data = json.loads(resolve(root, reports[0]).read_text(encoding="utf8"))
    if not isinstance(data, dict) or set(data) != set(checks):
        raise ValueError("supply exactly the assigned check IDs: " + ", ".join(checks))
    used = set()
    for key, row in data.items():
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k].strip()
            for k in ("file", "quote", "objection", "retest", "consequence", "decision")
        ):
            raise ValueError(f"{key}: missing evidence, objection, retest or consequence")
        file = row["file"]
        if policy["phase"] == "draft" and (not depth or file != depth["source"]):
            raise ValueError(f"{key}: quote the current chapter ledger manuscript, never an earlier draft")
        if (file not in hashes or file.endswith(".scholarship.json") or
                Path(file).suffix not in {".md", ".tex", ".txt", ".csv", ".py"}):
            raise ValueError(f"{key}: cite a separate attached substantive text artifact")
        quote = row["quote"].strip()
        if len(quote) < 12 or quote not in resolve(root, file).read_text(encoding="utf8"):
            raise ValueError(f"{key}: locate an exact substantive quotation in {file}")
        if quote in used or len({row[k].strip() for k in ("objection","retest","consequence")}) < 3:
            raise ValueError(f"{key}: separate evidence and distinct reasoning required")
        used.add(quote)
        if row["decision"] not in ("supported", "limited", "return"):
            raise ValueError("decision must be supported, limited or return")
        if row["decision"] == "supported" and row.get("withdrawn"):
            raise ValueError(f"{key}: withdrawn inference requires limited or return")
        if row["decision"] == "return" and policy["phase"] not in ("defense", "chapters", "professional"):
            raise ValueError(f"{key}: return to evidence owner for redesign or retest. "
                             "Keep this version. Do not finish an unsupported task.")
        if row["decision"] != "supported" and not all(
                isinstance(row.get(k), str) and row[k].strip()
                for k in ("owner", "withdrawn", "reopen")):
            raise ValueError(f"{key}: name owner, withdrawn claim and reopening test")
    return data
