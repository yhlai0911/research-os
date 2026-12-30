"""Model-first survey and access tests use synthetic editions, never live services."""
import csv
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest

LIT = Path(__file__).resolve().parents[1] / "skills/primitives/literature-landscape"
SCRIPT = LIT / "scripts/model_survey.py"
GATE = runpy.run_path(str(SCRIPT))
check = GATE["check_routes"]
INTENT = "用甲法研究，不預設場域"


def load(file):
    return json.loads(file.read_text(encoding="utf-8"))


def save(file, data):
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


@pytest.fixture
def study(tmp_path):
    maps = tmp_path / "maps"
    maps.mkdir()
    fields = (LIT / "assets/editions.csv").read_text().strip().split(",")
    claims = dict(mode="survey", project="test", scope=INTENT, version="v1",
                  needs={}, readings={}, alternatives=[])
    survey = dict(stage="landscape", works=[])
    with (maps / "editions.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for key in ("B", "E", "R", "A"):
            url = f"https://example.org/{key}"
            row = dict(family=key, edition=key+"1", kind="journal", url=url, access="full",
                       relation="anchor", evidence="edition imprint", locator="p.2, §1",
                       claim="edition", caveat="single sample")
            writer.writerow(row)
            survey["works"].append(dict(family=key, url=url, access="full"))
            claims["needs"][key] = dict(family=key, question="claim " + key,
                                        target="design contrast " + key, basis="passage")
            claims["readings"][key] = dict(edition=row["edition"], url=url, checked_at="2025-01-01",
                                           part="passage", locator=row["locator"], decision="retain",
                                           finding="limited contrast", contrast="matched cells",
                                           challenge="missing months", consequence="restrict sample")
    excerpt = maps / "excerpt.txt"
    excerpt.write_text("test extract of the comparison", encoding="utf-8")
    claims["readings"]["E"]["extract"] = dict(file=excerpt.name,
        sha256=sha256(excerpt.read_bytes()).hexdigest(), anchor="test extract")
    save(maps / "claims.json", claims)
    variants = [dict(id=k, role=role, name="model "+k, claim=k, construct="retention",
                     unit="cohort" if k == "E" else "person", support="eligible applicants",
                     equation="mapping "+k, assumptions="complete follow-up",
                     diagnostic="check attrition", distinction="scope "+k)
                for k, role in zip("BER", ["reference", "extension", "rival"])]
    model = dict(method="甲法", ambiguity="time scale not given", original="B",
                 original_limit="sampled adults only", variants=variants,
                 precedent=dict(claim="A", sample="schools", transport="selection differs"),
                 test="follow the same people", reversal="no individual contrast")
    document = dict(schema_version=1, intent=INTENT, register="maps/editions.csv",
                    claims="maps/claims.json", guidance="先比較個體和群體問題", models=[model])
    path = maps / "v1-model-survey.json"

    def verify(methods=("甲法",), intent=INTENT):
        save(path, document)
        save(maps / "claims.json", claims)
        return GATE["validate"](tmp_path, path, list(methods), intent=intent, survey=survey)

    return document, claims, survey, verify


def test_recheck_and_pins(study, tmp_path):
    doc, claims, survey, verify = study
    report = verify()
    assert not report["unresolved"] and not report["coverage_verified"]
    assert report["guidance"] == doc["guidance"]
    assert set(report["sources"]) == set("BERA")
    assert report["requirements"]["甲法"]["E"]["unit"] == "cohort"
    assert report["requirements"]["甲法"]["B"]["equation"] == "mapping B"
    assert report["links"]["甲法"]["variants"]["E"] == "E"
    assert set(report["evidence"]) == {
        "maps/editions.csv", "maps/claims.json", "maps/v1-model-survey.json", "maps/excerpt.txt"}
    assert all(h == sha256((tmp_path / f).read_bytes()).hexdigest()
               for f, h in report["evidence"].items())
    (tmp_path / "maps/excerpt.txt").write_text("replaced")
    with pytest.raises(ValueError, match="stale extract"):
        verify()


def test_original_missing_can_only_preserve_an_explicit_limit(study):
    doc, claims, _, verify = study
    model = doc["models"][0]
    model["original"] = "founder"
    claims["needs"]["founder"] = dict(claims["needs"]["B"], target="founding claim")
    with pytest.raises(ValueError, match="alternate search"):
        verify()
    claims["alternatives"] = [dict(family="B", source="university repository", date="2025-01-01",
                                   query="exact title", locator="series", result="no appendix")]
    report = verify()
    assert any("founder" in r for r in report["unresolved"])
    assert "founder" not in report["sources"]
    model["variants"][0]["claim"] = "founder"
    with pytest.raises(ValueError, match="full-text"):
        verify()


def test_no_substitution_after_lock(study):
    doc, claims, survey, verify = study
    with pytest.raises(ValueError, match="locked method"):
        verify(["乙法"])
    doc["intent"] += " extra condition"
    with pytest.raises(ValueError, match="locked intent"):
        verify()
    doc["intent"] = INTENT
    survey["works"][1]["url"] += "/another-edition"
    with pytest.raises(ValueError, match="family and URL"):
        verify()
    survey["works"][1]["url"] = claims["readings"]["E"]["url"]
    claims["readings"]["E"]["decision"] = "withhold"
    with pytest.raises(ValueError, match="full-text"):
        verify()


@pytest.mark.parametrize("field,bad", [
    ("id", "B"), ("role", "rival"), ("claim", "B"), ("name", "model B"),
    ("construct", "TBD"), ("unit", ""), ("support", "<missing>"), ("equation", "complete follow-up"),
    ("assumptions", "-"), ("diagnostic", "待補"), ("distinction", "scope R")])
def test_no_placeholder_or_cloned_variants(study, field, bad):
    doc, _, _, verify = study
    doc["models"][0]["variants"][1][field] = bad
    with pytest.raises(ValueError):
        verify()


def test_no_unchecked_empirical_precedent(study):
    doc, claims, _, verify = study
    doc["models"][0]["precedent"]["claim"] = "B"
    with pytest.raises(ValueError, match="separately"):
        verify()
    doc["models"][0]["precedent"]["claim"] = "A"
    claims["readings"]["A"]["part"] = "abstract"
    with pytest.raises(ValueError, match="full-text"):
        verify()


def test_no_invented_extension_when_search_is_inconclusive(study):
    doc, _, survey, verify = study
    row = doc["models"][0]
    extension = row["variants"].pop(1)
    with pytest.raises(ValueError, match="extension_limit"):
        verify()
    attempt = dict(source="method index", query="甲法 extensions", date="2025-03-12",
                   result="three hits describe the reference model only")
    row["extension_limit"] = dict(reason="no extension identified in screened sources",
                                  consequence="comparison restricted to the benchmark",
                                  searches=[attempt])
    survey["searches"] = [dict(attempt, query="different search")]
    with pytest.raises(ValueError, match="match the extension search"):
        verify()
    survey["searches"].append(attempt)
    report = verify()
    assert any("extension unresolved" in s for s in report["unresolved"])
    assert set(report["requirements"]["甲法"]) == {"B", "R"}
    row["variants"].append(extension)
    with pytest.raises(ValueError, match="absence alongside"):
        verify()


def test_new_id_for_same_finding_is_not_a_precedent(study):
    doc, claims, _, verify = study
    claims["needs"]["A"] = deepcopy(claims["needs"]["B"])
    claims["readings"]["A"] = deepcopy(claims["readings"]["B"])
    with pytest.raises(ValueError, match="renamed copy"):
        verify()
    claims["readings"]["A"]["finding"] = "transfer failed on another cohort"
    verify()
    doc["models"][0]["original"] = "R"
    with pytest.raises(ValueError, match="founding claim"):
        verify()


def test_edition_substitution_needs_alternative_log_and_origin_limit(study, tmp_path):
    doc, claims, _, verify = study
    file = tmp_path / "maps/editions.csv"
    with file.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    first = rows[0]
    rows.append(dict(first, access="abstract", claim="provisional", edition="J",
                     url="https://example.org/journal", locator="abstract"))
    first.update(kind="working", relation="linked", evidence="repository lists final DOI")
    with file.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(first))
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(ValueError, match="alternate search"):
        verify()
    claims["alternatives"] = [dict(family="B", source="author", date="2025-01-01",
                                   query="founding title", locator=first["url"], result="preprint")]
    doc["models"][0]["original_limit"] = "Only the working version could be inspected"
    report = verify()
    assert report["sources"]["B"]["edition"] == "B1"
    assert report["unresolved"] == ["B (J): Only the working version could be inspected"]


def test_reject_escaped_path_and_duplicate_keys(study, tmp_path):
    doc, _, _, verify = study
    verify()
    path = tmp_path / "maps/v1-model-survey.json"
    path.write_text('{"models":[],"models":[]}')
    with pytest.raises(ValueError, match="duplicate key"):
        GATE["validate"](tmp_path, path, ["甲法"])
    (tmp_path / "link").symlink_to(tmp_path.parent, target_is_directory=True)
    doc["claims"] = "link"
    with pytest.raises(ValueError, match="project file"):
        verify()


def route(key="B", status="verified", **kw):
    row = dict(method="甲法", variant=key, unit="cohort" if key == "E" else "person",
               construct="retention", fidelity="same", reason="observed person identifier",
               recovery="try a second archive")
    row.update(kw)
    return dict(id="source-"+key, verification=status, model_checks=[row])


def test_explicit_switch_and_no_auto_fallback(study):
    report = study[-1]()
    first = route("B", "blocked", unit="cohort", fidelity="changed")
    assert check({"routes": [first]}, report) == {}
    assert check({"routes": [first, route("E", "partial")]}, report) == {"source-E": {"甲法": "E"}}
    with pytest.raises(ValueError, match="reference route"):
        check({"routes": [route("E")]}, report)
    assert check({"routes": [route()]}, report) == {"source-B": {"甲法": "B"}}


@pytest.mark.parametrize("invalid", [
    route(unit="cohort"), route(construct="attendance"), route(method="另法"), route("R"),
    route("B", "partial", fidelity="unknown"), route("B", fidelity="changed"), route("new")])
def test_incompatible_routes_cannot_be_offered(study, invalid):
    with pytest.raises(ValueError):
        check({"routes": [invalid]}, study[-1]())


def test_multiple_required_methods(study):
    doc, _, _, verify = study
    model = deepcopy(doc["models"][0])
    model["method"] = "乙法"
    doc["models"].append(model)
    with pytest.raises(ValueError, match="exact excerpt"):
        verify(["乙法", "甲法"])
    doc["intent"] = "比較乙法與甲法"
    report = verify(["乙法", "甲法"], intent=doc["intent"])
    both = route()
    with pytest.raises(ValueError, match="all requested"):
        check({"routes": [both]}, report)
    both["model_checks"].extend(route(method="乙法")["model_checks"])
    assert check({"routes": [both]}, report)["source-B"] == {"甲法": "B", "乙法": "B"}


def test_installed_cli_and_unchanged_source(study, tmp_path):
    doc, _, survey, verify = study
    report = verify()
    installed = tmp_path / "skills/literature-landscape"
    shutil.copytree(LIT, installed)
    save(tmp_path/"admission.json", survey)
    save(tmp_path/"access.json", {"routes": [route()]})
    (tmp_path/"check_trace.py").write_text("raise AssertionError('no project imports')")
    result = subprocess.run([sys.executable, installed/"scripts/model_survey.py",
                             "maps/v1-model-survey.json", "--root", str(tmp_path),
                             "--intent", doc["intent"], "--method", "甲法",
                             "--survey", "admission.json", "--access", "access.json"],
                            cwd=tmp_path, capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == dict(report, compatible={"source-B": {"甲法": "B"}})
