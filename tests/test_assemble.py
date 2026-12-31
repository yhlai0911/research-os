"""Turn an approved plan into a local application without leaking the interview."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "skills/primitives"
ENTRY = Path("research-knowledge-creator/scripts")
APP = "research-city-transit"


@pytest.fixture
def inputs():
    answers = dict(scope="Confidential interview note", include="GTFS case number 445",
                   exclude="Passenger counts from private ticket records", kind="domain",
                   convention="依服務日與時區呈現運行資料。", stop="未標示服務日。",
                   source="https://gtfs.org/documentation/schedule/reference/",
                   retest="抽取一班跨日班次，重建發車時間。", rights="private")
    stages = dict(idea="界定可達範圍", literature="比較班表時間和實際時間", topic="說明轉乘成本",
                  data="查驗班表日期", design="預先訂定旅程上限", analysis="核對跨日班次",
                  writing="揭露缺漏站點", review="重算旅程")
    plan = dict(id="city-transit", title='公共運輸 "可達性" 研究', version="1.0.0", cues=["GTFS", "班表"],
                knowledge=dict(concepts=["服務日可能跨越日曆日。"], literature=["區分班表與真實營運。"],
                               data=["取得可重建的版本。"], method=["依各站服務時段重建路徑。"],
                               reporting=["標示站點單位。"], template=["資料版本", "旅程設計", "結果及限制"],
                               exceptions=["節假日須檢查異動。"]),
                stages={k: dict(test=v, stop=answers["stop"] if k == "analysis" else "無法" + v)
                        for k, v in stages.items()},
                criteria=[dict(id="CITY-1", stages=["analysis", "review"], requirement="重建一條跨日路徑。",
                               retest=answers["retest"])],
                sources=[dict(name="GTFS Schedule", url=answers["source"], use="核對服務日定義。")])
    return answers, plan


@pytest.mark.parametrize("flat", [False, True])
def test_generated_app_checked_and_packaged(tmp_path, inputs, flat):
    base = BASE
    answers, plan = inputs
    if flat:
        base = tmp_path / "flat"
        for skill in ("research-knowledge-creator", "research-workspace-contract"):
            shutil.copytree(BASE / skill, base / skill)
        answers.update(rights="share", terms="Attribute the original author. CC BY 4.0")
        answers["kind"] = "method"
    module = runpy.run_path(str(base / ENTRY / "assemble.py"))
    creator = runpy.run_path(str(base / ENTRY / "creator.py"))
    destination = tmp_path / "new path" / APP
    assert module["build"](destination, answers, plan) == destination
    checked = creator["check"](destination, answers, ["班表設計", "核對 GTFS"], ["比較票價"])
    assert checked["use"] == answers["rights"] and not checked["publication_authorized"]
    text = "\n".join(p.read_text() for p in destination.rglob("*") if p.is_file())
    assert all(answers[key] not in text for key in ("scope", "include", "exclude"))
    assert "TODO:" not in text
    assert answers.get("terms", "Authorized private use only") in text
    assert plan["knowledge"]["exceptions"][0] in (destination / "references/knowledge.md").read_text()
    report = (destination / "assets/report-template.md").read_text()
    assert "資料版本" in report and "CITY-1" in report and answers["retest"] in report
    policy = yaml.safe_load((destination / "agents/openai.yaml").read_text())
    assert policy["interface"]["display_name"] == plan["title"]
    result = subprocess.run([sys.executable, ROOT / "scripts/applications.py", "pack", destination,
                             tmp_path / "package"], text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["kind"] == answers["kind"]
    with pytest.raises(FileExistsError):
        module["build"](destination, answers, plan)


@pytest.mark.parametrize("bad", ["unknown", "mismatch", "missing", "html", "url", "version",
                                 "name", "cue", "empty", "private", "placeholder", "credentials"])
def test_incomplete_or_unsafe_build_leaves_no_files(tmp_path, inputs, bad):
    answers, plan = inputs
    if bad == "unknown":
        answers["rights"] = "unknown"
    elif bad == "mismatch":
        plan["criteria"][0]["stages"] = ["design"]
    elif bad == "missing":
        plan["stages"].pop("idea")
    elif bad == "html":
        plan["knowledge"]["reporting"] = ["<img src=x>"]
    elif bad == "url":
        answers["source"] = plan["sources"][0]["url"] = "https://user:pass@example.org"
    elif bad == "version":
        plan["version"] = "1"
    elif bad == "name":
        plan["id"] = "../escape"
    elif bad == "cue":
        plan["cues"].append("private")
    elif bad == "empty":
        plan["knowledge"]["literature"] = []
    elif bad == "placeholder":
        plan["knowledge"]["method"] = ["TODO"]
    elif bad == "credentials":
        plan["knowledge"]["concepts"] = ["Read https://user:pass@example.org before writing."]
    else:
        plan["private_notes"] = answers
    build = runpy.run_path(str(BASE / ENTRY / "assemble.py"))["build"]
    with pytest.raises(ValueError):
        build(tmp_path / "draft" / APP, answers, plan)
    assert not list(tmp_path.iterdir())
