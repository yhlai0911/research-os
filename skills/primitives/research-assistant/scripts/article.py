"""Commission the outlet comparison and an independent chapter reading before assembly."""
from pathlib import Path
import json

from admission import distinct_fields
from mission import resolve, digest


def matching(jobs, name, deps):
    return next((t for t in reversed(jobs) if t.get("article_step") == name
                 and set(deps) <= set(t["depends"]) and t["status"] != "fail"), None)


def plan(jobs, defense, stale, inspect, stop):
    task = matching(jobs, "outlet", [defense])
    if task is None or task["status"] == "replace":
        return inspect("venue", "journal-comparison", depends=[defense], article_step="outlet")
    if task["seq"] in stale:
        return stop("reconcile-version", task=task["seq"])
    return task


def chapters(step, jobs, venue, stale, inspect, stop):
    deps = [*step["depends"], venue["seq"]]
    draft = matching([t for t in jobs if t.get("revision_draft") == step.get("revision_of")],
                     "draft", deps)
    if not draft or draft["status"] == "replace":
        previous = step.get("revision_of")
        return inspect("write", "revise-chapters" if previous else "chapter-draft",
                       depends=deps, files=step["files"], revision_draft=previous,
                       editorial_advice=step.get("editorial_advice"),
                       unresolved=step.get("unresolved", []), owner=step.get("owner"),
                       article_step="draft", comparison=venue["result"]["comparison"])
    if draft["seq"] in stale:
        return stop("reconcile-version", task=draft["seq"])
    deps.append(draft["seq"])
    critic = matching([t for t in jobs if t.get("chapter_writer") == draft["seq"]], "chapters", deps)
    if not critic or critic["status"] == "replace":
        return inspect("review", "chapter-review", depends=deps, files=draft["result"]["files"],
                       reviewer_required=True, article_step="chapters", chapter_writer=draft["seq"],
                       comparison=draft["result"]["comparison"], preliminary=draft["result"]["preliminary"])
    if critic["seq"] in stale:
        return stop("reconcile-version", task=critic["seq"])
    return dict(step, depends=deps+[critic["seq"]], chapter_review=critic["seq"],
                owner=draft["actor"])


def one(files, suffix):
    names = [f for f in files if f.endswith(suffix)]
    if len(names) != 1:
        raise ValueError(f"attach one {suffix}")
    return names[0]


def verify(root, task, files, tasks, helper):
    step = task["article_step"]
    if step == "outlet":
        item = one(files, "comparison.json")
        source = json.loads(resolve(root, item).read_text("utf-8"), object_pairs_hook=distinct_fields)
        fit = helper("journal-fit", "compare.py")["compare"](source)
        return dict(comparison=item, fit=fit)
    tools = helper("research-writing", "journal_cycle.py")
    if step == "draft":
        comparison = one(files, "comparison.json")
        saved = task["comparison"]
        if (comparison == saved or files[comparison] != digest(resolve(root, saved))
                or any(f.lower().endswith(".pdf") for f in files)):
            raise ValueError("copy the frozen comparison to the draft folder. Render after chapter review")
        folder = resolve(root, comparison).parent
        if task.get("revision_draft"):
            old = tasks[task["revision_draft"]]["result"]["depth"]["source"]
            if folder == resolve(root, old).parent:
                raise ValueError("start the revision in a separate folder")
        source = resolve(root, one(files, ("before.tex", "before.md", "before.txt")))
        if source.parent != folder:
            raise ValueError("keep the initial source beside comparison.json")
        store = tools["Evidence"](folder)
        chapters = store.record(Path(comparison).name)["chapters"]
        _, bodies = store.book(source.name, chapters)
        if not all(bodies.values()):
            raise ValueError("missing chapter text")
        files.update({str((folder / name).relative_to(root)): sha for name, sha in store.files.items()})
        return dict(comparison=comparison, preliminary=str(source.relative_to(root)))
    writer = tasks[task["chapter_writer"]]
    feedback = one(files, "-chapters.json")
    folder = resolve(root, task["comparison"]).parent
    if resolve(root, feedback).parent != folder:
        raise ValueError("keep the reading beside its draft")
    store = tools["Evidence"](folder)
    report = tools["read_round"](store, Path(task["comparison"]).name, Path(feedback).name)
    if (report["author"] != writer["actor"] or report["reviewer"] != task["actor"]
            or report["draft"] != Path(task["preliminary"]).name):
        raise ValueError("chapter report does not match the assignment")
    _, bodies = store.book(report["draft"], report["chapters"])
    for title, review in report["chapters"].items():
        tools["locate"](bodies[title], review["quote"])
    return dict(feedback=feedback)


def confirm(task, tasks, files, depth):
    critic = tasks[task["chapter_review"]]
    original = critic["result"]["feedback"]
    using = {str(Path(depth["source"]).parent / path) for path in depth.get("dependencies", {})}
    if original not in using or files.get(original) != critic["result"]["files"][original]:
        raise ValueError("use the commissioned chapter reading and its actual responses")
