"""Build public search leads or validate manually inspected edition records. No crawling."""
import argparse
import csv
import json
from urllib.parse import quote_plus, urlsplit

FIELDS = "family edition kind url access relation evidence locator claim caveat".split()


def leads(query):
    q = quote_plus(query)
    return {
        "SSRN": "https://papers.ssrn.com/sol3/DisplayAbstractSearch.cfm",
        "EconPapers": "https://econpapers.repec.org/scripts/search.pf?ft=" + q,
        "IDEAS": "https://ideas.repec.org/cgi-bin/htsearch?q=" + q,
        "NBER": "https://www.nber.org/search?page=1&perPage=50&q=" + q,
        "OpenAlex": "https://api.openalex.org/works?search=" + q,
        "Crossref": "https://api.crossref.org/works?query.bibliographic=" + q,
        "manual_query": query,
        "hits_verified": False,
    }


def check(rows):
    groups, seen, urls = {}, set(), set()
    for row in rows:
        if set(row) != set(FIELDS) or any(not v or not v.strip() or v.strip() != v for v in row.values()):
            raise ValueError("fill all fields, use - for unavailable detail")
        group, edition, kind, url, access, link, evidence, locator, claim, caveat = (row[k] for k in FIELDS)
        if "-" in (group, edition, caveat) or edition in seen or url in urls:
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
        seen.add(edition)
        urls.add(url)
        groups.setdefault(group, []).append(row)
    if not groups or any(sum(r["relation"] == "anchor" for r in g) != 1 for g in groups.values()):
        raise ValueError("need one anchor per family")
    return {g: dict(support=[r["edition"] for r in rows if r["claim"] == "edition"],
                    provisional=[r["edition"] for r in rows if r["claim"] == "provisional"],
                    unresolved=[r["edition"] for r in rows if r["relation"] == "candidate"],
                    identity_verified=False) for g, rows in groups.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--query")
    choice.add_argument("--register")
    a = p.parse_args()
    try:
        if a.register:
            with open(a.register, newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != FIELDS:
                    raise ValueError("expected " + ",".join(FIELDS))
                print(json.dumps(check(reader), ensure_ascii=False))
        else:
            print(json.dumps(leads(a.query), ensure_ascii=False))
    except (OSError, ValueError) as exc:
        p.error(str(exc))
