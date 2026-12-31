"""Build public search leads or validate manually inspected edition records. No crawling."""
import argparse
import csv
import json
import re
import runpy
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus, urlsplit

# Also called through runpy by the installed assistant. Never resolve a helper
# from a research project's working directory.
_trace = runpy.run_path(str(Path(__file__).resolve().with_name("check_trace.py")))

FIELDS = "family edition kind url access relation evidence locator claim caveat".split()
FRONT_MATTER = re.compile(
    r"(?<![a-z])(?:abstract|title|metadata)(?![a-z])|摘\s*要|題\s*名|標\s*題", re.I)


def leads(query):
    if not query.strip():
        raise ValueError("supply public search terms")
    q = quote_plus(query)
    return {
        "SSRN": "https://papers.ssrn.com/sol3/DisplayAbstractSearch.cfm",
        "EconPapers": "https://econpapers.repec.org/scripts/search.pf?ft=" + q,
        "IDEAS": "https://ideas.repec.org/cgi-bin/htsearch?q=" + q,
        "NBER": "https://www.nber.org/search?page=1&perPage=50&q=" + q,
        "OpenAlex": "https://api.openalex.org/works?search=" + q,
        "Crossref": "https://api.crossref.org/works?query.bibliographic=" + q,
        "Taiwan theses (NDLTD)": "https://ndltd.ncl.edu.tw/",
        "repository_queries": [
            f'"{query}" author manuscript',
            f'"{query}" working paper',
            f'"{query}" site:ssrn.com',
            f'"{query}" site:edu.tw',
            f'"{query}" site:ndltd.ncl.edu.tw',
        ],
        "manual_query": query,
        "hits_verified": False,
    }


def check(rows):
    groups, seen, urls = {}, set(), set()
    for row in rows:
        if set(row) != set(FIELDS) or any(not v or not v.strip() or v.strip() != v for v in row.values()):
            raise ValueError("fill all fields, use - for unavailable detail")
        group, edition, kind, url, access, link, evidence, locator, claim, caveat = (row[k] for k in FIELDS)
        if "-" in (group, edition, caveat) or edition.casefold() in seen or url in urls:
            raise ValueError("need unique edition, URL, family and limitation")
        if urlsplit(url).scheme not in ("http", "https") or not urlsplit(url).hostname:
            raise ValueError("need a public locator")
        if kind not in ("journal", "working", "accepted", "preprint", "thesis", "other"):
            raise ValueError("bad edition kind")
        if link not in ("anchor", "linked", "candidate", "rejected") or access not in ("metadata", "abstract", "full", "blocked"):
            raise ValueError("unknown relation or access")
        if link == "linked" and evidence == "-":
            raise ValueError("supply version link or comparison")
        if claim not in ("none", "provisional", "edition"):
            raise ValueError("unknown claim scope")
        if claim != "none" and (access not in ("abstract", "full") or link in ("candidate", "rejected") or locator == "-"):
            raise ValueError("unread, unlinked or unlocated evidence")
        if claim == "edition" and access != "full":
            raise ValueError("need full text for edition-specific support")
        seen.add(edition.casefold())
        urls.add(url)
        groups.setdefault(group, []).append(row)
    if not groups or any(sum(r["relation"] == "anchor" for r in g) != 1 for g in groups.values()):
        raise ValueError("need one anchor per family")
    return {g: dict(support=[r["edition"] for r in rows if r["claim"] == "edition"],
                    provisional=[r["edition"] for r in rows if r["claim"] == "provisional"],
                    unresolved=[r["edition"] for r in rows if r["relation"] == "candidate"],
                    identity_verified=False) for g, rows in groups.items()}


def require(row, *fields):
    for key in fields:
        value = row[key]
        if (not isinstance(value, str) or value.strip().casefold() in
                {"", "-", "?", "tbd", "todo", "n/a"} or value.strip().startswith("<")):
            raise ValueError(f"fill {key}")


def inventory(record):
    require(record, "scope")
    if record["mode"] not in ("survey", "audit"):
        raise ValueError("choose survey or audit")
    needs = record["needs"]
    if not isinstance(needs, dict) or not needs:
        raise ValueError("list the substantive claims to investigate")
    for key, need in needs.items():
        require({"id": key}, "id")
        require(need, "family", "question", "target")
        if need["basis"] not in ("table", "passage"):
            raise ValueError("identify the required evidence as table or passage")
    return needs


def prior_changes(record, previous):
    """Surface changes that require a new reading, even when IDs are unchanged."""
    old_needs = inventory(previous)
    for doc in (previous, record):
        require(doc, "project", "version")
    if any(previous[k] != record[k] for k in ("project", "scope")):
        raise ValueError("--previous must cover the same project and scope")
    old_readings = previous["readings"]
    if not isinstance(old_readings, dict) or old_readings.keys() - old_needs.keys():
        raise ValueError("invalid previous readings")
    gaps = {}
    for key, old in old_needs.items():
        if key not in record["needs"]:
            gaps[key] = ["omitted-question"]
            continue
        need = record["needs"][key]
        changes = []
        if any(old[k] != need[k] for k in ("family", "basis", "question")):
            changes.append("changed-question")
        if old["target"] != need["target"]:
            changes.append("changed-target")
        if previous["version"] != record["version"] or previous["mode"] != record["mode"]:
            changes.append("changed-version")
        if any(old.get(k) != need.get(k) for k in ("cited", "cited_locator")):
            changes.append("changed-citation")
        if key in old_readings and key in record["readings"]:
            prior, current = old_readings[key], record["readings"][key]
            if not isinstance(prior, dict) or not isinstance(current, dict):
                raise ValueError(f"{key}: invalid reading")
            fields = ("edition", "url", "part", "locator", "table", "row", "column",
                      "extract", "finding", "contrast", "challenge", "consequence", "decision")
            if any(prior.get(k) != current.get(k) for k in fields):
                changes.append("changed-source")
        if changes:
            gaps[key] = changes
    return gaps


def inspect_claims(rows, record, previous=None, *, root=None):
    """Bind the requested inference, consulted source and in-text citation."""
    rows = list(rows)
    families = check(rows)
    editions = {row["edition"]: row for row in rows}
    needs = inventory(record)
    readings = record["readings"]
    if not isinstance(readings, dict) or readings.keys() - needs.keys():
        raise ValueError("readings must refer to the current claim inventory")
    if not isinstance(record["alternatives"], list):
        raise ValueError("record actual alternate searches as a list")
    followed = set()
    for attempt in record["alternatives"]:
        require(attempt, "family", "source", "date", "query", "locator", "result")
        date.fromisoformat(attempt["date"])
        if attempt["family"] not in families:
            raise ValueError("alternate search for unknown family")
        followed.add(attempt["family"])

    gaps = prior_changes(record, previous) if previous is not None else {}
    trace, extracts = {}, []

    for key, need in needs.items():
        family = need["family"]
        if family not in families:
            raise ValueError(f"{key}: unknown family")
        problems = gaps.get(key, [])
        if key not in readings:
            gaps[key] = problems + ["missing-reading"]
            continue
        reading = readings[key]
        require(reading, "edition", "url", "checked_at", "consequence")
        date.fromisoformat(reading["checked_at"])
        edition = reading["edition"]
        source = editions[edition]
        if source["family"] != family or source["url"] != reading["url"]:
            raise ValueError(f"{key}: wrong family or stale edition URL")
        part = reading["part"]
        if part not in ("table", "passage", "abstract", "metadata", "blocked"):
            raise ValueError(f"{key}: unknown source part")
        if "extract" in reading:
            if root is None or part in ("blocked", "metadata"):
                raise ValueError(f"{key}: need an inspected text and local record")
            _trace["check_extract"](root, reading["extract"])
            extracts.append(key)
        cited = need.get("cited")
        if record["mode"] == "audit" and not cited:
            problems.append("missing-citation")
        elif cited and cited != edition:
            problems.append("citation-edition-mismatch")
        if source["relation"] not in ("anchor", "linked") or source["evidence"] == "-":
            problems.append("unconfirmed-identity")
        if part != need["basis"]:
            problems.append("missing-" + need["basis"])
        if part in ("table", "passage", "abstract"):
            require(reading, "locator", "finding")
            if reading["locator"] not in source["locator"].split(" | "):
                problems.append("locator-not-in-edition")
            if "cited_locator" in need and need["cited_locator"] != reading["locator"]:
                problems.append("citation-locator-mismatch")
        if part in ("table", "passage"):
            require(reading, "contrast", "challenge")
            if source["access"] != "full" or source["claim"] != "edition":
                problems.append("no-edition-support")
            if FRONT_MATTER.search(unicodedata.normalize("NFKC", reading["locator"])):
                problems.append("non-body-locator")
            if part == "table":
                require(reading, "table", "row", "column")
                table = re.escape(reading["table"])
                if not re.search(rf"(?<![A-Za-z0-9]){table}(?![A-Za-z0-9])", reading["locator"]):
                    problems.append("unlocated-table")
        elif part == "abstract" and source["claim"] == "none":
            problems.append("no-abstract-support")
        if reading["decision"] not in ("retain", "revise", "withhold"):
            raise ValueError(f"{key}: unknown decision")
        if reading["decision"] != "retain":
            problems.append(reading["decision"])
        if (part in ("abstract", "metadata", "blocked")
                or "no-edition-support" in problems or "non-body-locator" in problems):
            if family not in followed:
                problems.append("seek-alternate-edition")
        if problems:
            gaps[key] = problems
        trace[key] = dict(family=family, edition=edition, cited=cited, part=part,
                          access=source["access"], url=source["url"], checked_at=reading["checked_at"],
                          caveat=source["caveat"], consequence=reading["consequence"])
        if part in ("table", "passage", "abstract"):
            trace[key]["locator"] = reading["locator"]
        if part == "table":
            trace[key].update(row=reading["row"], column=reading["column"])

    return dict(trace=trace, open=gaps, extracts_checked=extracts,
                ready_for_readback=sorted(needs.keys() - gaps.keys()),
                identity_verified=False, entailment_verified=False, coverage_verified=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--query")
    choice.add_argument("--register", type=Path)
    p.add_argument("--claims", type=Path, help="claim inventory and reading notes for this register")
    p.add_argument("--previous", type=Path, help="earlier inventory for the same project and scope")
    a = p.parse_args()
    if (a.claims and not a.register) or (a.previous and not a.claims):
        p.error("use --claims with --register, --previous with --claims")
    try:
        if a.register:
            with open(a.register, newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != FIELDS:
                    raise ValueError("expected " + ",".join(FIELDS))
                rows = list(reader)
            if a.claims:
                def load(path):
                    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_trace["distinct"])

                report = inspect_claims(rows, load(a.claims), load(a.previous) if a.previous else None,
                                        root=a.claims.resolve().parent)
            else:
                report = check(rows)
        else:
            report = leads(a.query)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, csv.Error) as exc:
        p.error(str(exc))
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(3 if a.claims and report["open"] else 0)
