import json
from pathlib import Path
import runpy
import zipfile
import pytest

ROOT = Path(__file__).resolve().parents[1]
LIB = runpy.run_path(str(ROOT / "skills/primitives/research-knowledge-creator/scripts/library.py"))
route = runpy.run_path(str(LIB["HERE"] / "route_examples.py"))["route"]
render = runpy.run_path(str(ROOT / "scripts/preview_card.py"))["render"]


def test_multiple_workspaces(tmp_path):
    docs = []
    for i, term in enumerate(["VECM", "latent class", "VECM and latent class", "New VECM"]):
        doc = tmp_path / f"{i}.md"
        doc.write_text(term)
        docs.append(doc)
        if i < 2:
            LIB["intake"](tmp_path, dict(title=term, cues=[term], include=[term],
                                         version="0.1.0", id=f"test-{i}"), [doc])
    rows = route(tmp_path, docs)
    assert [r["action"] for r in rows] == ["duplicate", "duplicate", "ask", "draft"]
    assert not any(r["apply"] for r in rows)
    assert route(tmp_path / "other", docs[-1:])[0]["action"] == "new"


def test_card_scope(tmp_path):
    bundle = tmp_path / "app"
    bundle.mkdir()
    spec = bundle / "catalog.yaml"
    skill = bundle / "skills/orchestrators/research-trial/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("terms")
    spec.write_text(json.dumps(dict(profile="trial", version="0.1.0")))
    archive = tmp_path / "app.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.write(spec, spec.name)
        z.write(skill, skill.relative_to(bundle))
    report = tmp_path / "review.json"
    data = dict(author="a", reviewer="b", purpose="<script>", source="paper", terms="terms",
                limits="limits", positive="yes", near_miss="no", missing="stop", retest="done",
                sha256=LIB["digest"](archive.read_bytes()), rights="private", decision="pass")
    def check():
        report.write_text(json.dumps(data))
        return LIB["card"](bundle, archive, report)
    with pytest.raises(ValueError):
        check()
    data["rights"] = "share"
    assert "<script>" not in render(check())
    data["reviewer"] = "a"
    with pytest.raises(ValueError):
        check()
    data["reviewer"] = "b"
    spec.write_text("changed")
    with pytest.raises(ValueError):
        check()
