import runpy
import json
import pytest
from pathlib import Path

p=Path(__file__).resolve().parents[1]/"skills/primitives"
d=runpy.run_path(str(p/"research-writing/scripts/delivery.py"))
b=runpy.run_path(str(p/"research-writing/scripts/develop.py"))
r=runpy.run_path(str(p/"research-review/scripts/units.py"))


def test_truncated(tmp_path,monkeypatch):
    monkeypatch.setenv("RESEARCH_RECEIPTS",str(tmp_path))
    for full in [d["packet"]("design",{"a":"full instructions"},{"b":"complete pack"}),
                 d["prefix"]("unit","why",["early text","later text"],"original","report")]:
        d["issue"](tmp_path,full[:8].encode(),1)
        with pytest.raises(ValueError):
            d["require"](full)
        d["issue"](tmp_path,full.encode(),2)
        assert d["require"](full)["seq"]==2


def test_loops(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    x=tmp_path/"x.cycles"
    text="\\subsection{Question}\nclaim here\n\nFirst limitation."
    (tmp_path/"test.txt").write_text("missing observation")
    row=dict(weakness="overreach",source="test.txt",anchor="incorrect anchor",
             test="no data",old="claim here",new="bounded by missing observations",
             remaining="needs records",decision="again")
    assert b["step"](x,"write",text,{}) is None
    with pytest.raises(ValueError):
        b["step"](x,"improve",json.dumps(row),{})
    row["anchor"]="missing observation"
    assert b["step"](x,"improve",json.dumps(row),{}) is None
    row.update(old="First limitation.",new="Different population excluded.",decision="bounded")
    body=b["step"](x,"improve",json.dumps(row),{})
    assert b["replay"](x,{})[1]==body
    (tmp_path/"x.part").write_text(body)
    with pytest.raises(ValueError):
        r["inspect"](tmp_path,{})
    assert r["inspect"](tmp_path,{"x":dict(verdict="return",quote=row["new"],
        reason="selection",test="check population")})["pending"]==["x"]
