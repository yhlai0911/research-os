"""Evidence joins for brokered studies. Structural checks cannot award merit."""
import json
import os
from pathlib import Path


def require(condition, reason):
    if not condition:
        raise ValueError("RETURN: " + reason)


def load(name):
    return json.loads(Path(name).read_text())


def fields(row, names):
    values = [row.get(k) for k in names.split()]
    require(all(isinstance(v, str) and v.strip() for v in values), names)
    require(len(set(v.strip() for v in values)) == len(values), "distinguish " + names)


def locate(quote, path):
    require(len(quote.strip()) >= 8 and quote in Path(path).read_text(), "check source in "+str(path))


def survey():
    obj = load("synthesis.json")
    fields(obj, "tension difference bridge rival closest delta falsifier status scope")
    studies = obj["studies"]
    require(obj["closest"] in studies and len(studies) >= 2, "compare distinct works")
    seen = set()
    for key, row in studies.items():
        fields(row, "file quote access version design result limit")
        name = row["file"]
        require(Path(name).name == name and name.endswith((".txt", ".json")), "frozen source")
        require(row["access"] in ("full", "abstract", "metadata"), "access level")
        locate(row["quote"], Path(os.environ["RESEARCH_INPUTS"])/name)
        require(row["version"] not in seen, "collapse duplicate versions")
        seen.add(row["version"])
    require(sum(r["access"] != "metadata" for r in studies.values()) >= 2, "metadata cannot support synthesis")
    require(obj["status"] in ("bounded", "overlap", "candidate"), "contribution status")
    if obj["status"] == "candidate":
        nearest = studies[obj["closest"]]
        require(nearest["access"] == "full", "bound claim until nearest full text is checked")
        fields(obj, "locator reconstruction")
        locate(obj["locator"], Path(os.environ["RESEARCH_INPUTS"])/nearest["file"])


def design():
    plan = load("plan.json")
    obj = load("burdens.json")
    expected = {q for questions in plan.values() for q in questions}
    require(set(obj["questions"]) == expected, "assign every question")
    require(obj["delta"] == load("synthesis.json")["delta"], "contribution drift")
    fields(obj, "delta tradeoff rejected reopen")
    tests = obj["tests"]
    require(tests, "method obligations missing")
    for row in tests.values():
        fields(row, "origin assumption rival procedure failure consequence")
        require(row["origin"] in Path("design.md").read_text(), "trace method to design")
    used = set()
    for q, row in obj["questions"].items():
        fields(row, "purpose evidence objection stop")
        require(row["test"] in tests, "unknown method test")
        used.add(row["test"])
    require(used == set(tests), "unassigned method test")
    for k in ("purpose","stop"):
        require(len({r[k].strip() for r in obj["questions"].values()}) == len(expected),
                "duplicate "+k)


def analysis():
    rows = load("challenges.json")
    require(set(rows) == set(load("burdens.json")["tests"]), "unresolved method coverage")
    for row in rows.values():
        fields(row, "code observation independent discrepancy verdict consequence")
        locate(row["code"], "run.py")
        locate(row["observation"], "results.csv")
        locate(row["consequence"], "analysis.md")
        require(row["verdict"] in ("supported", "refuted", "bounded"), "method disposition")


def manuscript(phase):
    root = Path(phase+"-book")
    parts = {p.stem:p for p in root.glob("*.part")}
    rows = load(phase+"-audit.json")
    require(parts and set(parts) == set(rows), "audit every section")
    questions = load("burdens.json")["questions"]
    tests = load("challenges.json")
    manuscript_path = "main.tex" if phase == "revision" else "draft.tex"
    for name, row in rows.items():
        chapter, index = name.rsplit("-", 1)
        task = questions[load("plan.json")[chapter][int(index)-1]]
        fields(row, "answer counter decision")
        for k in ("answer", "counter"):
            locate(row[k], parts[name])
            locate(row[k], manuscript_path)
        require(row["answer"] not in row["counter"] and row["counter"] not in row["answer"],
                "separate objection and answer")
        if tests[task["test"]]["verdict"] != "supported":
            require(row["decision"] == "bounded", "carry adverse evidence downstream")
        require(row["decision"] in ("bounded", "supported"), "resolve open work first")


def verify(phase):
    if phase in ("draft","revision"):
        manuscript(phase)
        return [Path(phase+"-audit.json")]
    checks = {"survey": (survey, "synthesis"), "design": (design, "burdens"),
              "analysis": (analysis, "challenges")}
    if phase not in checks:
        return []
    check, name = checks[phase]
    check()
    return [Path(name+".json")]
