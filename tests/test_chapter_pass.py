import json
import runpy
from pathlib import Path
import pytest

base = Path(__file__).parents[1]/"skills/primitives"
book = runpy.run_path(str(base/"research-writing/scripts/chapters.py"))
run = book["run"]


def test_replay_and_revision(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    draft = Path("draft")
    with pytest.raises(ValueError):
        run(draft,"finish")
    prior = {}
    for name in book["ORDER"]:
        run(draft,"open")
        txt = "\\section{"+name+"}\nA correct claim here.\nA serious alternative follows."
        (draft/(name+".tex")).write_text(txt)
        note = dict(claim="A correct claim",answer="A serious alternative",challenge="rival",
                    check="re-estimated",links=prior)
        note_path = draft/(name+".json")
        if prior:
            note_path.write_text(json.dumps(dict(note, links={})))
            with pytest.raises(ValueError, match="earlier"):
                run(draft,"finish")
        note_path.write_text(json.dumps(note))
        run(draft,"finish")
        prior[name]=["A correct claim","bounded"]
    manuscript = Path("draft.tex")
    manuscript.write_text("summary only")
    with pytest.raises(ValueError,match="assembled"):
        run(draft,"verify",target=manuscript)
    manuscript.write_text(run(draft,"verify"))
    run(draft,"verify",target=manuscript)
    Path("review.md").write_text("require new evidence")
    rev=Path("second")
    run(rev,"open",base=draft)
    assert json.loads((rev/"introduction.open").read_text())["review"] == "require new evidence"
    (draft/"introduction.tex").write_text((draft/"introduction.tex").read_text()+"new text")
    with pytest.raises(ValueError,match="stale"):
        run(rev,"open",base=draft)


def test_case():
    fn=runpy.run_path(str(base/"research-knowledge-creator/scripts/studio.py"))["practicum"]
    with pytest.raises(ValueError,match="complete"):
        fn({}, [])
    data={k:k for k in "scope inputs procedure example counterexample diagnosis repair transfer report retest".split()}
    data["evidence"]=[dict(url="source",location="p1",support="valid",limit="only here")]
    with pytest.raises(ValueError,match="approved"):
        fn(data,[{"url":"other"}])
    assert len(fn(data,[{"url":"source"}])) == 11
