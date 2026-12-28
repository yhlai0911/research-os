import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

BASE = Path(__file__).resolve().parents[1] / "skills/primitives"


def load(skill, name):
    path = BASE / skill / "scripts"
    spec = importlib.util.spec_from_file_location(name, path / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return mod


d = load("research-assistant", "dispatch")
m = load("data-feasibility", "matched_sample")
lit = load("literature-landscape", "editions")


@pytest.mark.parametrize("words,need", [
    ("想研究台灣類股輪動，不會寫論文", "guide"), ("我要寫計畫書", "guide"),
    ("請幫我定題", "scope"), ("查查 SSRN", "survey"), ("有誰做過？", "survey"),
    ("find related papers", "survey"), ("EconPapers", "survey"), ("想找工作論文", "survey"),
    ("幫我找資料", "data"), ("這個要怎麼驗證", "method"), ("重算", "execute"),
    ("寫作第二章文獻回顧", "write"), ("review my thesis", "review"),
    ("核對引用", "citations"), ("資料授權", "rights"), ("幫我送審", "challenge"),
    ("$research-help", "recommend"), ("$research-finance-social-science", "finance"),
    ("研究缺口", "gap"), ("三種設計", "anchoring"), ("交接", "handoff"),
])
def test_utterances(words, need):
    r = d.choose(words)
    assert r["need"] == need and r["action"] == "inspect"
    assert not r["authorization_granted"] and not r["executed"]


@pytest.mark.parametrize("words", ["只要翻譯論文", "不要查文獻", "幫我找資料和文獻", "午餐", "continue", "只校對", "don't run analysis"])
def test_no_implied_permission(words):
    assert d.choose(words)["action"] in {"clarify", "exclude"}


@pytest.fixture
def call(tmp_path):
    def run(op, text="reason", actor="A", **kwargs):
        with sqlite3.connect(tmp_path / "ledger") as db:
            return d.transact(db, tmp_path, op, text, actor, **kwargs)
    return run


def test_paired_and_changed(call, tmp_path):
    (tmp_path / "draft").write_text("draft")
    (tmp_path / "report").write_text("report")
    a = call("open", "前言")["seq"]
    with pytest.raises(ValueError):
        call("open", "研究")
    for actor, files in [("B", ["draft"]), ("A", []), ("A", ["ledger"]), ("A", ["missing"])]:
        with pytest.raises(ValueError):
            call("finish", actor=actor, task=a, files=files)
    call("finish", task=a, files=["draft"])
    with pytest.raises(ValueError):
        call("finish", task=a, files=["draft"])
    b = call("open", "盲評", "B", depends=[a])["seq"]
    call("finish", actor="B", task=b, files=["report"])
    assert not call("status")["pending"]
    (tmp_path / "draft").write_text("different")
    assert call("status")["stale"] == [a, b]
    call("replace", task=a)
    assert call("status")["stale"] == [b]
    with pytest.raises(ValueError):
        call("open", "幫我審稿", depends=[a])


def test_wait_fail_restart(call):
    a = call("open", "研究")["seq"]
    q = call("ask", "用途？")["seq"]
    assert call("open", "前言")["action"] == "wait"
    with pytest.raises(ValueError):
        call("reply", task=21)
    call("reply", "碩論", "Q", task=q)
    with pytest.raises(ValueError):
        call("reply", "博士論文", task=q)
    call("fail", task=a)
    b = call("open", "研究")["seq"]
    state = call("open", "繼續")
    assert state["failed"] == [a] and state["pending"] == [b]
    assert state["decisions"][0]["question"] == "用途？"


@pytest.mark.parametrize("text", ["建立本機研究工作區", "建置一個本地專案工作區", "set up a local research workspace"])
def test_local_setup(text):
    assert d.choose(text)["need"] == "setup"
    assert d.choose("先不" + text)["action"] == "clarify"


def test_route_trace_before_file_access(call):
    q = call("ask", "confirm scope")["seq"]
    assert call("open", "文獻", files=["not-yet-authorized"])["action"] == "wait"
    call("reply", "yes", "Q", task=q)
    assert call("open", "資料和文獻", files=["missing"])["action"] == "clarify"
    assert call("open", "只翻譯論文")["action"] == "exclude"
    records = call("history")
    assert [r["action"] for r in records if r["op"] == "routing"] == ["wait", "clarify", "exclude"]
    assert not call("status")["pending"]
    with pytest.raises(ValueError, match="journal task"):
        call("finish", task=223)
    assert call("open", "推導公式與週榜估計量")["need"] == "equation"
    assert d.choose("推導公式再比較計量方法")["action"] == "clarify"


@pytest.mark.parametrize("text", ["我想新增一個主題", "我想換題", "換寫另一個主題",
                                  "我想另外寫一篇論文", "改標題", "another project"])
def test_topic_prompt(text):
    r = d.choose(text)
    assert r["action"] == "ask" and len(r["options"]) == 5
    assert not r["executed"] and not r["authorization_granted"]


@pytest.mark.parametrize("mode,action", [("1", "review-title-only"), ("同一篇", "reassess-scope"),
                                         ("另開一篇", "pin-new-root"), ("４", "pin-existing-root"),
                                         ("第五個", "park-only")])
def test_topic_branch_restart(call, mode, action):
    q = call("open", "新增主題", files=["do-not-read"])
    assert call("open", "資料")["action"] == "wait"
    q = call("reply", "不知道", task=q["seq"])
    assert q["topic"]["stage"] == "scope"
    q = call("reply", mode, task=q["seq"])
    seq = q["seq"]
    assert seq in call("status")["topic_questions"]
    q = call("reply", "台灣產業輪動", task=seq)
    with pytest.raises(ValueError):
        call("reply", "stale", task=seq)
    if action in ("reassess-scope", "pin-new-root"):
        assert q["topic"]["stage"] == "reuse"
        q = call("reply", "只沿用文獻", task=q["seq"])
        assert q["topic"]["reuse"] == "literature"
    assert q["topic"]["stage"] == "confirm"
    q = call("reply", "先等等", task=q["seq"])
    assert q["action"] == "ask"
    result = call("reply", "確認", task=q["seq"])
    assert result["action"] == action
    assert not result["executed"] and not result["authorization_granted"]
    assert not result["carry_results"]
    assert not call("status")["waiting"] and not call("status")["tasks"]


def test_cancel_keeps_old_question(call):
    old = call("ask", "原題目的分期")
    q = call("open", "我想換題")
    q = call("reply", "另寫一篇", task=q["seq"])
    q = call("reply", "重選", task=q["seq"])
    assert q["topic"]["stage"] == "scope" and "scope" not in q["topic"]
    assert call("reply", "取消", task=q["seq"])["action"] == "cancel"
    assert call("status")["waiting"] == {old["seq"]: old["text"]}


def test_pipe_cut(tmp_path):
    cmd = [sys.executable, d.__file__, "--root", str(tmp_path), "--journal",
           str(tmp_path/"r.db"), "--actor", "writer"]
    p = subprocess.Popen(cmd + ["open", "想做研究"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdout.close()
    assert p.wait(timeout=10) != 0
    status = json.loads(subprocess.check_output(cmd + ["status"]))
    assert status["pending"] == [1]
    resumed = json.loads(subprocess.check_output(cmd + ["resume", "--task", "1"]))
    assert resumed["seq"] == 1 and resumed["instructions"].startswith("---")


@pytest.mark.parametrize("bad", ["basis", "date", "value", "period", "lost"])
def test_bridge(bad):
    raw = {("1","a"): ("close", "before", 1), ("2","a"): ("close", "before", 3)}
    match = {("1","a"): raw["1","a"]}
    fixed = {("1","a"): ("close","before",2)}
    assert m.check(raw, match, fixed)["changed"] == [("1","a")]
    if bad == "basis":
        fixed["1","a"] = "adjusted", "before", 2
    if bad == "date":
        fixed["9","a"] = fixed.pop(("1","a"))
    if bad == "value":
        match["1","a"] = fixed["1","a"]
    if bad == "period":
        fixed["1","a"] = "close", "after", 2
    if bad == "lost":
        raw["2","a"] = "close", "after", 3
    with pytest.raises(ValueError):
        m.check(raw, match, fixed)


def test_editions():
    j = dict(zip(lit.FIELDS, "f j journal https://example.org/j abstract anchor - abstract provisional limited".split()))
    w = dict(j, edition="w", kind="working", access="full", url="https://example.org/w",
             relation="linked", evidence="series links article", locator="p.9", claim="edition")
    assert lit.check([j, w])["f"]["support"] == ["w"]
    for change in [dict(relation="anchor"), dict(relation="candidate"), dict(access="abstract"),
                   dict(locator="-"), dict(evidence="-"), dict(edition="j"), dict(family="g")]:
        with pytest.raises(ValueError):
            lit.check([j, {**w, **change}])
