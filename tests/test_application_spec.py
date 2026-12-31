"""Keep the portable v1 JSON Schema aligned with shipped bundles and the core."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import applications  # noqa: E402

REFERENCES = ROOT / "skills/primitives/research-workspace-contract/references"
SCHEMA = json.loads((REFERENCES / "application-v1.schema.json").read_text(encoding="utf-8"))
DEFS = SCHEMA["$defs"]
BUNDLES = sorted(path.parent for base in ("profiles", "examples/applications")
                 for path in (ROOT / base).glob("*/catalog.yaml"))
DOCUMENTS = {
    "catalog": "catalog.yaml",
    "application": "references/application.json",
    "discipline": "references/discipline.json",
    "professionalChecks": "assets/professional-checks.json",
}


def documents(bundle):
    catalog = applications.installer.load_yaml_strict(bundle / DOCUMENTS["catalog"])
    skill = bundle / "skills/orchestrators" / catalog["skills"][0]["name"]
    return {name: catalog if name == "catalog" else applications.API["read"](skill / path)
            for name, path in DOCUMENTS.items()}


def test_contract_names_and_stage_vocabulary():
    assert {path.parent.name for path in BUNDLES} >= {"profiles", "applications"}
    assert {ref["$ref"] for ref in SCHEMA["oneOf"]} == {"#/$defs/" + key for key in DOCUMENTS}
    assert {key: DEFS[key]["title"] for key in DOCUMENTS} == DOCUMENTS
    framework = applications.API["read"](REFERENCES / "study-framework.json")
    stages = DEFS["stage"]["enum"]
    assert set(stages) == set(framework["stages"])
    checks = DEFS["discipline"]["properties"]["checks"]
    assert checks["minProperties"] == len(stages)
    assert checks["propertyNames"] == {"$ref": "#/$defs/stage"}
    for name, pattern in (("appId", "NAME"), ("checkId", "ID")):
        assert DEFS[name]["pattern"] == "^" + applications.API[pattern].pattern + "$"


@pytest.mark.parametrize("bundle", BUNDLES, ids=lambda path: path.name)
def test_shipped_bundle_matches_public_contract(bundle):
    bundled = bundle.name if bundle.parent.name == "profiles" else None
    result = applications.validate_bundle(bundle, bundled)
    for name, doc in documents(bundle).items():
        assert set(DEFS[name]["required"]) <= doc.keys()
        if name in ("application", "catalog"):
            assert doc["version"] == result["version"]
            assert re.fullmatch(DEFS["version"]["pattern"], doc["version"])


def test_draft_2020_12_validation():
    """Run with uv run --with jsonschema pytest tests/test_application_spec.py."""
    validator = pytest.importorskip("jsonschema").Draft202012Validator
    validator.check_schema(SCHEMA)
    combined = validator(SCHEMA)
    for bundle in BUNDLES:
        for name, doc in documents(bundle).items():
            specific = validator({"$defs": DEFS, "$ref": "#/$defs/" + name})
            combined.validate(doc)
            specific.validate(doc)
            for required in DEFS[name]["required"]:
                assert not specific.is_valid({key: val for key, val in doc.items() if key != required})

    docs = documents(ROOT / "examples/applications/transport-planning")
    checks = docs["discipline"]["checks"].copy()
    checks["extra"] = checks.pop("design")
    entry = docs["catalog"]["skills"][0]
    rule = docs["professionalChecks"]["criteria"][0]
    for broken in (
        dict(docs["application"], version="01.0.0"),
        dict(docs["application"], cues=[" ", "GTFS"]),
        dict(docs["application"], sources=[dict(name="x", url="file:///x", use="x")]),
        dict(docs["catalog"], skills=[entry, entry]),
        dict(docs["catalog"], skills=[dict(entry, invocation="model")]),
        dict(docs["discipline"], checks=checks),
        dict(docs["discipline"], tracks={}),
        dict(docs["professionalChecks"], criteria=[dict(rule, stages=["review", "review"])]),
        dict(docs["professionalChecks"], specialists=[dict(
            id="transit", cues=["GTFS"], guide="references/../other.md", criteria=[rule])]),
    ):
        assert not combined.is_valid(broken)
