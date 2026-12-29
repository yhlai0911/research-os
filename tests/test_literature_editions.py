"""Synthetic edition changes, limited access and lost substantive questions."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest


LIT = Path(__file__).resolve().parents[1] / "skills/primitives/literature-landscape"


def run(*args, code=0):
    result = subprocess.run([sys.executable, LIT / "scripts/editions.py", *args],
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == code, result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    if code != 2:
        return json.loads(result.stdout)


@pytest.fixture
def study(tmp_path):
    journal = dict(family="attendance", edition="J-2024", kind="journal",
                   url="https://example.org/j", access="abstract", relation="anchor",
                   evidence="publisher record", locator="abstract", claim="provisional",
                   caveat="subgroup not mentioned")
    working = dict(journal, edition="WP-5-2021", kind="working", url="https://example.org/wp5",
                   access="full", relation="linked", evidence="author links final version",
                   locator="p.7, Table 3A | Appendix 1", claim="edition",
                   caveat="journal subgroup estimate unknown")
    need = dict(family="attendance", question="Subgroup contrast at week three?",
                target="limitations ¶2", cited="WP-5-2021", basis="table")
    reading = dict(edition="WP-5-2021", url=working["url"], checked_at="2025-06-22",
                   part="table", locator="p.7, Table 3A", table="Table 3A", row="rural",
                   column="unadjusted", finding="two days, interval includes zero",
                   contrast="enrolled vs attending at week three", challenge="adjusted row reverses",
                   consequence="describe unadjusted gap only", decision="retain")
    attempt = dict(family="attendance", source="author site", date="2025-06-22",
                   query="attendance series", locator=working["url"], result=working["edition"])
    document = dict(mode="audit", project="cohort-study", scope="attendance", version="draft-1",
                    needs={"A": need},
                    readings={"A": reading}, alternatives=[attempt])
    register = tmp_path / "editions.csv"
    claims = tmp_path / "claims.json"
    fields = (LIT / "assets/editions.csv").read_text().strip().split(",")

    def inspect(code=0, *args):
        with register.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows([journal, working])
        claims.write_text(json.dumps(document), encoding="utf-8")
        return run("--register", register, "--claims", claims, *args, code=code)

    return document, need, reading, journal, working, inspect


def test_readable_working_paper_separate_from_inaccessible_final(study):
    doc, need, reading, journal, working, inspect = study
    report = inspect()
    assert report["ready_for_readback"] == ["A"]
    assert report["trace"]["A"]["caveat"] == working["caveat"]
    assert report["trace"]["A"]["row"] == "rural"
    assert not any(report[k] for k in ("identity_verified", "coverage_verified", "entailment_verified"))
    need["cited"] = journal["edition"]
    assert inspect(3)["open"]["A"] == ["citation-edition-mismatch"]
    del need["cited"]
    assert inspect(3)["open"]["A"] == ["missing-citation"]
    doc["mode"] = "survey"
    assert inspect()["trace"]["A"]["cited"] is None
    reading["url"] = journal["url"]
    inspect(2)


def test_row_column_and_exact_locator_are_version_specific(study):
    doc, need, reading, journal, working, inspect = study
    reading["table"] = "Table 3"
    assert inspect(3)["open"]["A"] == ["unlocated-table"]
    need["cited_locator"] = "p.22, Table 4"
    assert "citation-locator-mismatch" in inspect(3)["open"]["A"]
    reading["locator"] = need["cited_locator"]
    assert set(inspect(3)["open"]["A"]) == {"locator-not-in-edition", "unlocated-table"}
    reading["column"] = "<model>"
    inspect(2)


@pytest.mark.parametrize("part", ["blocked", "metadata", "abstract"])
def test_limited_access_preserves_original_inference(study, part):
    doc, need, reading, journal, working, inspect = study
    need["cited"] = journal["edition"]
    journal["access"] = part
    reading.clear()
    reading.update(edition=journal["edition"], url=journal["url"], part=part,
                   checked_at="2025-06-22", decision="withhold",
                   consequence="remove subgroup claim and seek the supplement")
    if part == "abstract":
        reading.update(locator="abstract", finding="reports the whole cohort")
    else:
        journal.update(claim="none", locator="-")
    report = inspect(3)
    assert report["ready_for_readback"] == []
    assert set(report["open"]["A"]) == {"missing-table", "withhold"}
    doc["alternatives"].clear()
    assert "seek-alternate-edition" in inspect(3)["open"]["A"]


def test_full_file_or_title_cannot_replace_the_passage(study):
    doc, need, reading, journal, working, inspect = study
    need["basis"] = "passage"
    reading.update(part="abstract", locator="摘要", decision="retain")
    working["locator"] = "摘要"
    assert "missing-passage" in inspect(3)["open"]["A"]
    reading["part"] = "passage"
    assert "non-body-locator" in inspect(3)["open"]["A"]
    reading.update(edition=journal["edition"], url=journal["url"], locator="abstract")
    assert "no-edition-support" in inspect(3)["open"]["A"]
    working.update(relation="candidate", claim="none")
    reading.update(edition=working["edition"], url=working["url"])
    assert "unconfirmed-identity" in inspect(3)["open"]["A"]


def test_unpaginated_witness_without_a_spurious_table_requirement(study):
    doc, need, reading, journal, working, inspect = study
    doc.update(mode="survey", scope="Critical reading", alternatives=[])
    journal.update(kind="other", edition="A-1912", access="full", evidence="catalogue and shelfmark",
                   locator="卷上，葉二背，第五行", claim="edition", caveat="later copy")
    need.update(question="Does the copy include an attribution?", basis="passage", cited="A-1912")
    reading.clear()
    reading.update(edition="A-1912", url=journal["url"], part="passage", checked_at="2025-06-22",
                   locator=journal["locator"], finding="marginal signature", contrast="hand vs print",
                   challenge="different ink", decision="retain", consequence="attribute to copy only")
    assert inspect()["ready_for_readback"] == ["A"]


def test_prior_question_survives_title_only_rewrite_and_deletion(study, tmp_path):
    doc, need, reading, journal, working, inspect = study
    previous = tmp_path / "prior.json"
    previous.write_text(json.dumps(doc))
    need["question"] = "What was the title?"
    assert inspect(3, "--previous", previous)["open"] == {"A": ["changed-question"]}
    doc["needs"] = {"B": need}
    doc["readings"] = {}
    assert inspect(3, "--previous", previous)["open"] == {
        "A": ["omitted-question"], "B": ["missing-reading"]}
    previous.write_text('{"needs": {}, "needs": {}}')
    inspect(2, "--previous", previous)


@pytest.mark.parametrize("field", ["project", "scope"])
def test_previous_inventory_must_cover_same_project_and_scope(study, tmp_path, field):
    doc, need, reading, journal, working, inspect = study
    prior = tmp_path / "prior.json"
    prior.write_text(json.dumps(doc))
    assert inspect(0, "--previous", prior)["ready_for_readback"] == ["A"]
    doc[field] = "other project"
    inspect(2, "--previous", prior)
    del doc[field]
    inspect(2, "--previous", prior)


def test_prior_reading_does_not_clear_new_sentence_edition_or_cell(study, tmp_path):
    doc, need, reading, journal, working, inspect = study
    prior = tmp_path / "prior.json"
    prior.write_text(json.dumps(doc))
    need["target"] = "The association is significant and remains positive after adjustment"
    assert inspect(3, "--previous", prior)["open"] == {"A": ["changed-target"]}
    doc["version"] = "draft-2"
    journal.update(access="full", claim="edition", locator=reading["locator"])
    need["cited"] = journal["edition"]
    reading.update(edition=journal["edition"], url=journal["url"], column="adjusted")
    report = inspect(3, "--previous", prior)
    assert set(report["open"]["A"]) == {
        "changed-target", "changed-version", "changed-citation", "changed-source"}
    assert report["ready_for_readback"] == []
    prior.write_text(json.dumps(doc))
    reading.update(column="another model")
    assert inspect(3, "--previous", prior)["open"]["A"] == ["changed-source"]
    prior.write_text(json.dumps(doc))
    doc["version"] = "draft-3"
    assert inspect(3, "--previous", prior)["open"]["A"] == ["changed-version"]


@pytest.mark.parametrize("locator", [
    "p. 1, Abstract", "Abstract, ¶2", "PDF p.3 – TITLE PAGE", "§ Metadata, field 3",
    "第１頁，中文摘要第2段", "英文摘要（頁 ii）", "p. 1, ＡＢＳＴＲＡＣＴ", "首頁，題名",
])
def test_paginated_front_matter_does_not_establish_body_passage(study, locator):
    doc, need, reading, journal, working, inspect = study
    need["basis"] = "passage"
    working["locator"] = locator
    reading.update(part="passage", locator=locator)
    assert "non-body-locator" in inspect(3)["open"]["A"]


def test_search_queries_are_only_leads():
    query = "教育 & 回憶"
    leads = run("--query", query)
    assert "%26" in leads["EconPapers"] and not leads["hits_verified"]
    assert any("ndltd.ncl.edu.tw" in term and query in term for term in leads["repository_queries"])
    run("--query", " ", code=2)


def test_optional_private_extract_is_local_current_and_unambiguous(study, tmp_path):
    doc, need, reading, journal, working, inspect = study
    source = tmp_path / "table.txt"
    source.write_text("rural: two days\ncity: three days")
    extract = dict(file=source.name, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                   anchor="rural: two days")
    reading["extract"] = extract
    report = inspect()
    assert report["extracts_checked"] == ["A"]
    assert extract["anchor"] not in json.dumps(report)
    extract.update(anchor="days")
    inspect(2)
    extract.update(anchor="rural: two days", file="../table.txt")
    inspect(2)
    extract.update(file=source.name)
    source.write_text("rural: two days\ncity: four days")
    inspect(2)
