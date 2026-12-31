import json
from pathlib import Path
import runpy
import pytest

check = runpy.run_path(str(Path(__file__).parents[1] /
    "skills/primitives/research-writing/scripts/obligations.py"))["verify"]


def save(name, obj):
    Path(name+".json").write_text(json.dumps(obj))


def test_research_chain(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("RESEARCH_INPUTS", str(tmp_path))
    studies = {}
    for work in ["one","two"]:
        file = work+".txt"
        Path(file).write_text("source from "+work)
        studies[work] = dict(file=file,quote="source from "+work,access="abstract",
                             version=work,design="method",result="finding",limit="sample")
    obj = dict(studies=studies,tension="why",difference="where",bridge="how",
               rival="other",closest="one",delta="increment",falsifier="overlap test",
               status="candidate",scope="case")
    save("synthesis", obj)
    with pytest.raises(ValueError, match="nearest"):
        check("survey")
    obj["status"]="bounded"
    save("synthesis",obj)
    check("survey")
    save("plan",dict(method=["why"]))
    Path("design.md").write_text("definition")
    save("burdens",dict(delta="increment",tradeoff="cost",rejected="old",reopen="new",
        questions={"why":dict(purpose="identify",evidence="data",objection="bias",stop="retest",test="T")},
        tests={"T":dict(origin="definition",assumption="timing",rival="trend",procedure="align",
                        failure="sign",consequence="narrow")}))
    check("design")
    save("challenges",{})
    with pytest.raises(ValueError,match="coverage"):
        check("analysis")
    for f in ["run.py","results.csv","analysis.md"]:
        Path(f).write_text("code line,observation,consequence")
    save("challenges",{"T":dict(code="code line",observation="observation",independent="alternative",
         discrepancy="mismatch",verdict="refuted",consequence="consequence")})
    check("analysis")
    Path("draft-book").mkdir()
    for f in ["draft-book/method-1.part","draft.tex"]:
        Path(f).write_text("the answer and the counter")
    row=dict(answer="the answer",counter="the counter",decision="supported")
    save("draft-audit",{"method-1":row})
    with pytest.raises(ValueError,match="adverse"):
        check("draft")
    row["decision"]="bounded"
    save("draft-audit",{"method-1":row})
    check("draft")
