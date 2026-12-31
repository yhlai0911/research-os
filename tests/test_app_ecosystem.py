"""Application API v1 acceptance checks for source, portable and installed skills."""
import hashlib
import json
import runpy
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills/primitives"
FIELD = "research-assistant/scripts/field_fit.py"
CONTRACT = "research-workspace-contract/scripts/application_contract.py"
EXAMPLE = ROOT / "examples/applications/transport-planning"
TRANSIT = Path("skills/orchestrators/research-transport-planning")
TOPIC = "台灣 conditional ACD 模型實證研究\n《期貨與選擇權學刊》"


def run(script, *args, ok=True):
    result = subprocess.run([sys.executable, ROOT / "scripts" / script, *args],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == (0 if ok else 2), (result.stdout, result.stderr)
    return result.stdout if ok else result.stderr + result.stdout


def apps(*args, ok=True):
    output = run("applications.py", *args, ok=ok)
    return json.loads(output) if ok else output


@pytest.mark.parametrize("kind", ["knowledge", "data", "writing", "review"])
def test_extension_install_and_bind(tmp_path, kind):
    skill = shutil.copytree(EXAMPLE / TRANSIT, tmp_path / TRANSIT.name)
    manifest = skill / "references/application.json"
    manifest.write_text(json.dumps(dict(json.loads(manifest.read_text()), kind=kind)))
    app = tmp_path / "app"
    apps("pack", skill, app)
    target = tmp_path / "skills"
    run("install_skills.py", "--target", target)
    run("install_skills.py", "--target", target, "--profile", "transport-planning", "--app-dir", app)
    api = runpy.run_path(str(target / FIELD))
    field = api["bind"](tmp_path, "GTFS", strict=True)
    assert field["status"] == "active", field
    assert api["requirements"](field, "review")["transport-planning"]["kind"] == kind


def test_unnamed_draft(tmp_path):
    recall = runpy.run_path(str(SKILLS / "research-knowledge-creator/scripts/recall.py"))["recall"]
    assert recall(tmp_path, "更多論文")["action"] == "new"
    for i in range(2):
        p = tmp_path / ".research-creator" / str(i)
        p.mkdir(parents=True)
        (p / "settings.json").write_text(json.dumps(dict(title=str(i), version="1.0.0",
                                                       cues=["期距"], include=["研究"])))
        assert recall(tmp_path, "期距")["action"] == ("draft" if not i else "ask")
        assert recall(tmp_path, "這些也加進去", True)["action"] == "ask"


def test_private_versions(tmp_path):
    lib = runpy.run_path(str(SKILLS / "research-knowledge-creator/scripts/library.py"))
    config = dict(id="ecm", cues=["ECM"], title="Error correction",
                  include=["Rank checks"], version="0.1.0")
    paper = tmp_path / "one.md"
    paper.write_text("Cointegration test for ECM.")
    add = lib["intake"]
    assert add(tmp_path, config, [paper])["count"] == 1
    assert add(tmp_path, config, [paper])["count"] == 1
    assert lib["recall"](tmp_path, "ECMO")["action"] == "ask"
    paper.write_text("Updated test for ECM.")
    config["version"] = "0.2.0"
    assert add(tmp_path, config, [paper])["batch"]["changed_path"]
    assert lib["recall"](tmp_path, "ECM")["options"][0]["version"] == "0.2.0"
    first = tmp_path / ".research-creator/ecm/revision-000001.json"
    first.write_text(first.read_text() + " ")
    with pytest.raises(ValueError, match="ancestry"):
        lib["history"](tmp_path, "ecm")


def test_example_grouping(tmp_path):
    compare = runpy.run_path(str(SKILLS / "research-knowledge-creator/scripts/compare_examples.py"))["compare"]
    p = tmp_path / "sample.md"
    p.write_text("研究方法與資料來源")
    result = compare([p, p])
    assert len(result["documents"]) == 1 and result["candidates"] and not result["verified"]
    assert len(compare([p], result)["batch"]["duplicates"]) == 1
    p.write_text("修訂研究方法")
    revised = compare([p], result)
    assert len(revised["documents"]) == 2 and len(result["documents"]) == 1
    assert len(revised["batch"]["changed_path"]) == 1


def test_generic_core_composes_domain_and_method(tmp_path):
    api = runpy.run_path(str(SKILLS / FIELD))
    def bind(topic, modules=None):
        return api["bind"](tmp_path, topic, modules, strict=True)
    assert apps("index")["index"] == "current"
    field = bind(TOPIC)
    assert field["modules"] == ["finance-social-science", "econometrics"]
    assert field["specialists"] == {"finance-social-science": ["derivatives"],
                                    "econometrics": ["duration"]}
    assert bind(TOPIC, ["none"])["status"] == "conflict"
    assert bind(TOPIC, ["finance-social-science"])["modules"] == field["modules"]
    assert bind("ACD")["modules"] == ["econometrics"]
    for term in ("ECM-VAR", "VECM", "VAR-ECM", "向量誤差修正"):
        assert bind(term)["specialists"]["econometrics"] == ["time-series"]
    assert bind("MACD")["status"] == "core"
    assert bind("一般統計")["specialists"] == {"econometrics": ["statistics"]}
    assert api["missing_for"](bind("教育心理"), "時間序列分析") == ["econometrics"]
    assert api["missing_for"](field, "ACD") == []
    assert api["missing_for"](bind("教育心理"), "台股") == []
    mixed = bind("教育心理 時間序列")
    assert mixed["modules"] == ["education-psychology", "econometrics"]
    assert mixed["specialists"]["econometrics"] == ["time-series"]
    active = api["requirements"](field, "method")
    for app in active.values():
        assert app["sources"] and app["conventions"]
        assert all("design" in rule["stages"] for rule in app["criteria"])
        assert (Path(app["folder"]) / app["specialists"][0]["guide"]).is_file()


def test_portable_scaffold_fails_closed(tmp_path):
    skill = tmp_path / "research-health-policy"
    skill.mkdir()
    (skill / "SKILL.md").write_text("# Existing skill")
    run(SKILLS / CONTRACT, "scaffold", skill, "--kind", "method", "--cue", "衛生政策")
    assert (skill / "SKILL.md").read_text() == "# Existing skill"
    spec = json.loads((skill / "references/application.json").read_text())
    assert (spec["kind"], spec["id"]) == ("method", "health-policy")
    assert "overwrite" in apps("scaffold", skill, "--kind", "domain", "--cue", "衛生政策", ok=False)
    assert "unfinished" in apps("pack", skill, tmp_path / "out", ok=False)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(("key", "value"), [
    ("api", 2), ("requires_core", "0.0.0"), ("requires_skills", ["missing-skill"]),
    ("id", "research-assistant"), ("kind", "arbitrary"), ("cues", ["GTFS", "gtfs"]),
    ("sources", [{"name": "x", "url": "file:///tmp/secret", "use": "test"}]),
])
def test_incompatible_or_incomplete_app_cannot_install(tmp_path, key, value):
    source = shutil.copytree(EXAMPLE, tmp_path / "app")
    spec = source / TRANSIT / "references/application.json"
    spec.write_text(json.dumps({**json.loads(spec.read_text()), key: value}))
    assert "APPLICATION ERROR" in apps("validate", source, ok=False)
    target = tmp_path / "skills"
    run("install_skills.py", "--profile", "transport-planning", "--app-dir", source,
        "--target", target, ok=False)
    assert not target.exists()


def test_unsafe_skill_and_archive_paths(tmp_path):
    source = shutil.copytree(EXAMPLE, tmp_path / "app")
    (source / TRANSIT / "outside").symlink_to(ROOT / "skills/catalog.yaml")
    assert "symlink" in apps("validate", source, ok=False)
    archive = tmp_path / "danger.zip"
    with zipfile.ZipFile(archive, "w") as package:
        package.writestr("skills/orchestrators/research-evil/../../../escape", "write")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert "invalid archive path" in apps("unpack", archive, tmp_path / "out",
                                          "--sha256", digest, ok=False)
    assert not (tmp_path / "out").exists() and not (tmp_path / "escape").exists()


def test_malformed_specialist_or_ambiguous_catalog(tmp_path):
    source = shutil.copytree(EXAMPLE, tmp_path / "app")
    checks = source / TRANSIT / "assets/professional-checks.json"
    data = json.loads(checks.read_text())
    data["specialists"].append(dict(id="case", guide="../SKILL.md",
                                    cues=["case"], criteria=data["criteria"]))
    checks.write_text(json.dumps(data))
    assert "guide path" in apps("validate", source, ok=False)
    catalog = source / "catalog.yaml"
    catalog.write_text(catalog.read_text() + "\nprofile: transport-planning\n")
    assert "duplicate key" in apps("validate", source, ok=False)
    assert "shadow" in run("install_skills.py", "--target", tmp_path / "local",
                           "--profile", "econometrics", "--app-dir", source, ok=False)


@pytest.mark.parametrize("harness", ["codex", "claude-code"])
def test_local_install_exchange_and_interop(tmp_path, harness):
    skill = shutil.copytree(EXAMPLE / TRANSIT, tmp_path / TRANSIT.name)
    marker = tmp_path / "executed"
    (skill / "scripts").mkdir(exist_ok=True)
    (skill / "scripts/never.py").write_text(f"open({str(marker)!r}, 'w').close()")
    bundle, package, local = tmp_path / "bundle", tmp_path / "shared.zip", tmp_path / "local"
    apps("pack", skill, bundle)
    digest = apps("archive", bundle, package)["sha256"]
    assert "checksum" in apps("unpack", package, local, "--sha256", "0" * 64, ok=False)
    apps("unpack", package, local, "--sha256", digest)
    assert apps("validate", local)["kind"] == "domain"
    target = tmp_path / "project/.agents/skills"
    base = ["--target", target, "--harness", harness]
    run("install_skills.py", *base)
    api = runpy.run_path(str(target / FIELD))
    def bind(topic):
        return api["bind"](tmp_path, topic, strict=True)
    assert bind(TOPIC)["missing"] == ["finance-social-science", "econometrics"]
    assert api["missing_for"](bind("模糊題目"), "ACD") == ["econometrics"]
    run("install_skills.py", *base, "--profile", "econometrics")
    external = [*base, "--profile", "transport-planning", "--app-dir", local]
    run("install_skills.py", *external, "--dry-run")
    assert not (target / TRANSIT.name).exists()
    run("install_skills.py", *external)
    run("verify_install.py", *external)
    assert apps("discover", "GTFS", "--target", target)["transport-planning"]["installed"]
    assert "transport-planning" not in apps("discover", "GTFS")
    field = bind("GTFS 時間序列")
    assert field["status"] == "active", field
    assert field["modules"] == ["transport-planning", "econometrics"]
    active = api["requirements"](field, "review")
    assert active["transport-planning"]["criteria"][0]["id"] == "TRANSIT-001"
    assert not marker.exists()
    (target / TRANSIT.name / "scripts/never.py").write_text("# altered")
    assert api["refresh"](tmp_path, field)["status"] == "changed"
    assert bind("GTFS")["status"] == "invalid"
    run("verify_install.py", *external, ok=False)
