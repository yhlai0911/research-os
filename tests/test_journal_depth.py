"""Installed human/AI handoff contracts. Content here exercises structure, never grades."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).parents[1] / "skills/primitives"
FIT = ROOT / "journal-fit/scripts/compare.py"
DEPTH = ROOT / "research-writing/scripts/check_depth.py"
READ = DEPTH.with_name("journal_cycle.py")
check = runpy.run_path(str(DEPTH))["check"]


def save(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def call(root, script, *args, code=0):
    proc = subprocess.run([sys.executable, script, *args], cwd=root, text=True, capture_output=True)
    assert proc.returncode == code, proc.stderr
    return json.loads(proc.stdout) if code == 0 else proc.stderr


def comparison():
    fields = dict(accessed="2025-04-25", locator="catalog item 1")
    return dict(
        outlet="fixture", purpose="original request line 4",
        selection="two archived records, excluding letters", limits="older editions only",
        policy=dict(fields, source="publisher catalog", access="archive", length="words",
                    layout="print front matter has its own pages"),
        comparables=[dict(fields, source="id-"+str(i), title="entry "+str(i),
                          comparison="first table before exposition", consequence="introduce units",
                          access=access, pages=[a, b])
                     for i, (access, a, b) in enumerate([("full", 1, 6), ("metadata", 7, 16)])],
        chapters={c: dict(question=c+"?", evidence="records "+c, scope="explain assumptions")
                  for c in ("Introduction", "Discussion")})


def project(root, *, rounds=1, decision="revise", markdown=False):
    return list(book(root, rounds=rounds, decision=decision, markdown=markdown))[-1]


def book(root, *, rounds=1, decision="revise", markdown=False, installed=None, revision=""):
    """Let dispatch commission each artifact before the next actor writes it."""
    depth = installed/"research-writing/scripts/check_depth.py" if installed else DEPTH
    reader = depth.with_name("journal_cycle.py")
    fit = "comparison.json" if installed else "fit.json"
    plan = call(root, depth, "--plan", "journal")
    plan["goal_source"] = "request line 4"
    groups = comparison()["chapters"]
    save(root/fit, comparison())
    suffix = ".md" if markdown else ".tex"
    main = root/("main"+suffix)
    text = ""
    for title, keys in zip(groups, (list(plan["sections"])[:6], list(plan["sections"])[6:])):
        text += (f"## {title}" if markdown else r"\section{" + title + "}") + "\n"
        text += f"Initial claim about {title}.\n\n"
        if revision:
            text += f"{revision} for {title}.\n\n"
        for k in keys:
            item = plan["sections"][k]
            item.update(chapter=title, status="complete", anchor=f"Argument on {k}.",
                        development=f"Therefore examine {k}.", evidence="record §3", assessment="bounded",
                        objection="alternative account", response="inspect record §4")
            text += item["anchor"] + "\n\n" + item["development"] + "\n\n"
    if not markdown:
        text = "\\begin{document}\n" + text + "\\end{document}"
    reviews = []
    marker = "Initial"
    for i in range(rounds):
        draft = f"before{suffix}" if installed and not i else f"before{i}{suffix}"
        (root/draft).write_text(text, encoding="utf-8")
        yield [root/fit, root/draft]
        row = call(root, reader, "prepare", fit, draft,
                   "--author", "Writer", "--reviewer", f"R{i}")
        for title, reading in row["chapters"].items():
            reading.update(quote=f"{marker} claim about {title}.", objection="scope of "+title,
                           test="verify exhibit §2", decision=decision)
        reviews.append(f"r{i}-chapters.json" if installed else f"read{i}.json")
        save(root/reviews[-1], row)
        yield [root/reviews[-1]]
        text = text.replace(marker, f"Step{i}")
        marker = f"Step{i}"
    main.write_text(text, encoding="utf-8")
    spec = call(root, reader, "reply", fit, *reviews)
    for i, row in enumerate(spec["rounds"]):
        for title, response in row["responses"].items():
            response.update(passage=f"Step{i} claim about {title}.",
                            scope_review="case selection explained, no out-of-town evidence",
                            evidence="record 17, pp. 3–4", reply="bound claim to this period")
    plan.update(journal=spec, target_sha256=digest(main))
    path = root/"notes-depth.json"
    save(path, plan)
    yield main, path, plan


@pytest.mark.parametrize("markdown", [False, True])
def test_reader_and_writer_replay(tmp_path, markdown):
    main, path, book = project(tmp_path, rounds=2, markdown=markdown)
    r = call(tmp_path, DEPTH, main, path, "--goal", "journal", "--author", "Writer")
    assert check(main, path, "journal", "Writer") == r
    assert r["open"] == [] and len(r["locations"]) == 12
    assert not r["merit_verified"]
    assert set(r["dependencies"]) == {"fit.json", "read0.json", "read1.json",
                                       "before0"+main.suffix, "before1"+main.suffix}
    j = r["journal"]
    assert j["chapter_reviewers"] == ["R0", "R1"]
    assert len(j["chapter_reviews"]) == 4
    assert j["printed_pages"] == {"low": 6, "high": 10, "n": 2, "median": 8}
    assert j["fit"] == "partial" and j["warnings"]
    assert not j["sources_verified"] and not j["reviewer_identity_verified"]
    assert not j["submission_authorized"]
    assert j["body_indicators"]["Introduction"]["latin_words"] > 0
    with pytest.raises(ValueError, match="task owner"):
        check(main, path, "journal", "Other")
    del book["journal"]
    save(path, book)
    assert "journal" in check(main, path)["open"]


def test_article_cannot_substitute_for_journal_or_override_degree(tmp_path):
    main, path, data = project(tmp_path)
    old = call(tmp_path, DEPTH, "--plan", "article")
    old.update(target_sha256=digest(main), goal_source="decision",
               sections={k: data["sections"][k] for k in old["sections"]})
    save(path, old)
    assert not check(main, path, "article")["open"]
    assert {"goal", "audience", "originality", "journal"} <= set(check(main, path, "journal")["open"])


@pytest.mark.parametrize("file", ["before0.tex", "read0.json", "fit.json"])
def test_source_changes_invalidate_prior_chapter_work(tmp_path, file):
    main, path, book = project(tmp_path)
    old = tmp_path/file
    old.write_text(old.read_text()+"\n")
    with pytest.raises(ValueError, match="stale"):
        check(main, path, "journal")
    if file == "fit.json":
        book["journal"]["comparison_sha256"] = digest(old)
        save(path, book)
        with pytest.raises(ValueError, match="stale chapter reading"):
            check(main, path, "journal")


def test_reader_names_paths_and_material_changes(tmp_path):
    main, path, book = project(tmp_path)
    error = call(tmp_path, READ, "prepare", "fit.json", "before0.tex",
                 "--author", "A", "--reviewer", " a ", code=2)
    assert "separate" in error
    (tmp_path/"alias").symlink_to(tmp_path/"read0.json")
    for name in ("alias", "../read0.json", str(tmp_path/"read0.json")):
        call(tmp_path, READ, "reply", "fit.json", name, code=2)
    responses = book["journal"]["rounds"][0]["responses"]
    responses["Discussion"]["passage"] = "Step0 claim about Introduction."
    save(path, book)
    with pytest.raises(ValueError, match="passage"):
        check(main, path)
    responses["Discussion"]["passage"] = "Argument on audience."
    save(path, book)
    with pytest.raises(ValueError, match="revised"):
        check(main, path)
    del responses["Introduction"]
    save(path, book)
    with pytest.raises(ValueError, match="every chapter"):
        check(main, path)


def test_unresolved_reading_remains_open(tmp_path):
    main, path, book = project(tmp_path, decision="unresolved")
    r = check(main, path)
    assert set(r["open"]) == {"chapter:Introduction", "chapter:Discussion"}
    assert r["coverage"] == "partial"
    book["sections"]["question"]["chapter"] = "Discussion"
    save(path, book)
    with pytest.raises(ValueError, match="chapter differs"):
        check(main, path)


def test_access_limits_and_invalid_comparators(tmp_path):
    data = comparison()
    path = tmp_path/"fit.json"
    data["comparables"][0]["pages"] = [5, 3]
    save(path, data)
    assert "printed pages" in call(tmp_path, FIT, path, code=2)
    data["comparables"][0].update(pages=None, source="id-1")
    save(path, data)
    assert "duplicate" in call(tmp_path, FIT, path, code=2)
    data["comparables"] = []
    data["policy"]["access"] = "unavailable"
    save(path, data)
    result = call(tmp_path, FIT, path)
    assert result["fit"] == "blocked" and result["printed_pages"] is None


def test_new_guided_handoff_pins_readings_and_install_replays_it(tmp_path):
    from test_continuity import d

    version = tmp_path / "papers/v2"
    version.mkdir(parents=True)
    main, path, _ = project(version)
    files = {str(f.relative_to(tmp_path)): digest(f) for f in (main, path)}
    result = d.continuation.chapter_map(tmp_path, files, "journal", author="Writer")
    assert result["coverage"] == "mapped" and result["journal"]["chapter_reviewers"] == ["R0"]
    for name in ("before0.tex", "fit.json", "read0.json"):
        assert files["papers/v2/"+name] == digest(version/name)
    installed = tmp_path/".agents/skills"
    proc = subprocess.run([sys.executable, ROOT.parents[1]/"scripts/install_skills.py",
                           "--target", installed], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    replay = call(tmp_path, installed/"research-writing/scripts/check_depth.py",
                  main, path, "--goal", "journal", "--author", "Writer")
    assert replay["journal"] == result["journal"]
    assert replay["dependencies"] == result["dependencies"]
