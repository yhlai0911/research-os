import json
from pathlib import Path
import runpy
import pytest

base = Path(__file__).resolve().parents[1] / "skills/primitives"
f = runpy.run_path(str(base/"research-writing/scripts/folio.py"))
profile = runpy.run_path(str(base/"journal-fit/scripts/peers.py"))["profile"]


def test_input_drift(tmp_path, monkeypatch):
    data = tmp_path/"data"
    data.mkdir()
    (data/"prices").write_text("one")
    manifest = tmp_path/"manifest"
    manifest.write_text(json.dumps(f["inventory"](data)))
    monkeypatch.setenv("RESEARCH_INPUTS", str(data))
    monkeypatch.setenv("RESEARCH_MATCHED", str(manifest))
    f["lock"]()
    (data/"extra").touch()
    with pytest.raises(ValueError):
        f["lock"]()


def test_unanswered(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("review.md").write_text("## R1 Data\n## R2 Method")
    Path("main.tex").write_text("actual revised passage")
    row = "## R1 open\n> actual revised passage\nTest: not observable\n"
    Path("response.md").write_text(row)
    with pytest.raises(ValueError):
        f["check_review"]()
    Path("response.md").write_text(row+row.replace("R1","R2"))
    assert f["check_review"]() == ["R1","R2"]


def test_peers(tmp_path):
    r = dict(title="article", url="https://example.org", access="abstract",
             target=True, pages=[55,88])
    assert profile([r],tmp_path)["median_pages"] == 34
    r["anchors"] = [[2,"discussion"]]
    with pytest.raises(ValueError):
        profile([r],tmp_path)
    (tmp_path/"article").write_text("intro\fdiscussion")
    r.update(access="full",text="article")
    assert profile([r],tmp_path)["examples"]
    r["anchors"][0][0] = 1
    with pytest.raises(ValueError):
        profile([r],tmp_path)


def test_one_shot(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("plan.json").write_text(json.dumps({s:["all"] for s in f["ORDER"]}))
    with pytest.raises(ValueError):
        f["plan"]()
