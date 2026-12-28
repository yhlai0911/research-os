import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills/primitives"
COVER = SKILLS / "literature-landscape/scripts/check_coverage.py"
PANEL = SKILLS / "research-review/scripts/check_review.py"
COMPARE = SKILLS / "research-workspace-contract/scripts/build_comparison_packet.py"


def call(script, *args, code=0):
    p = subprocess.run([sys.executable, script, *args], text=True, capture_output=True, timeout=10)
    assert p.returncode == code, p.stdout + p.stderr
    if code != 2:
        return json.loads(p.stdout)


def save(path, row):
    path.write_text(json.dumps(row), encoding="utf-8")
    return path


def test_closure_requires_all_seeds_and_resets_after_news(tmp_path):
    data = dict(scope="American beliefs", initial_query="fear", seeds=["W1","W2"], passes=[])
    path = tmp_path / "passes.json"
    def run(code=0):
        return call(COVER, save(path,data), code=code)
    clean = dict(date="2025-02-01", source="index", query="risk", locator="log:4",
                 status="checked", screened=4, new=[])
    checks = [dict(clean,kind=k,seed=seed) for k in ["forward","backward"] for seed in data["seeds"]]
    data["passes"] = checks.copy()
    assert run(3)["additional_passes"] == [["reformulated",""]]
    last = dict(clean,kind="reformulated")
    data["passes"].append(last)
    assert run()["bounded_saturation"]
    data["passes"].append(dict(last,new=["attention"]))
    assert len(run(3)["additional_passes"]) == 5
    data["passes"].extend(checks+[last,dict(checks[0],status="blocked",reason="429")])
    assert not run(3)["bounded_saturation"]
    data["passes"].append(checks[0])
    assert run()["access_gaps"]
    data["passes"].append(dict(last,query=" FEAR "))
    run(2)


def test_tex_inputs_and_bound_reviews(tmp_path):
    a,b = tmp_path/"v1",tmp_path/"v2"
    a.mkdir()
    b.mkdir()
    src = r"""\section*{文獻 \textbf{A}} \citep[p.1]{keyA,keyB}
\section{發現}\label{sec:res}
\begin{equation}a=1\end{equation}
\begin{table}\input{rows}\\[5pt]\end{table}
% \section{fake}
\section{發現} $$ x=1 $$"""
    old,new = a/"main.tex",b/"main.tex"
    old.write_text(src)
    new.write_text(src.replace("1","2").replace("keyB","keyC"))
    (a/"rows.tex").write_text("claim-X 1")
    (b/"rows.tex").write_text("claim-X 3")
    packet = tmp_path/"delta.json"
    args = ["--base",old,"--target",new,"--include","rows.tex","--output",packet]
    diff = call(COMPARE,*args)
    assert "section 發現#2" in diff["changed_sections"]
    assert len(diff["changed_equations"]) == 2
    assert set(diff["changed_citations"]) == {"keyA","keyB","keyC"}
    assert any("rows.tex" in k for k in diff["changed_tables"])
    assert "claim-X" in diff["changed_claim_ids"]
    assert diff == call(COMPARE,*args)
    new.write_text(src)
    assert call(COMPARE,*args)["status"] == "changed"
    review = tmp_path/"r.json"
    row = {"reviewer":"reader","target_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),
           "packet_sha256":hashlib.sha256(packet.read_bytes()).hexdigest(),"axes":{}}
    def run(code=0):
        return call(PANEL,"--target",new,"--author","Writer","--packet",packet,
                    save(review,row),code=code)
    for axis in ["theory","evidence","measurement","contribution","identification","execution"]:
        row["axes"][axis] = dict(verdict="pass",locator="Table 1",evidence="checked sample")
    assert run()["verdict"] == "pass"
    row["reviewer"] = "writer "
    run(2)
    row["reviewer"] = "reader"
    row["axes"]["execution"].update(verdict="major-revision",id="X1",owner="writer",retest="rebuild")
    assert run(3)["verdict"] == "major-revision"
    del row["axes"]["theory"]
    assert run(3)["missing"] == ["theory"]
    (b/"rows.tex").write_text("mutated")
    run(2)


@pytest.mark.parametrize("track", ["time-series","asset-pricing","investor-behavior"])
def test_finance_topic_routes(track):
    name = "finance-social-science"
    out = call(COMPARE.parent/"compose_study.py","--module",name+":"+track,"--destination","paper")
    assert out["disciplines"][name]["track"] == track
