"""Route one utterance. Commit before delivery. No shell execution or academic grades."""
import argparse
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from mission import HERE, RULES, digest, resolve, route
from topic_flow import CUE, begin, respond
import admission
import commission
import professional
import scholarship
import continuation
import field_fit
import handoff_state
import manuscript
import lifecycle

# Ordered, explainable bilingual cues. A named user-only skill still needs a direct call.
CUES = {
    "knowledge": r"(?:建立|做|創建|開發|設計|封裝|分享|更新).{0,16}領域應用|(?:build|create|share|develop|update) (?:a |my |an )?(?:domain|method|research knowledge) app",
    "equation": "推導方程|推導公式|derive.*equation",
    "anchoring": (r"(?:三|3)(?:種|個|條|套)(?:不同的?)?(?:研究)?(?:設計|方案|路線|題目)"
                  r"|候選方案|候選題目|比較選題方案|topic alternatives|three (?:research )?designs"),
    "loop": "反覆失敗|重複卡關|repeated failure",
    "venue": "期刊適配|選刊|journal fit",
    "synthesize": "彙整簡報|合併研究簡報|synthesize brief",
    "terms": "概念界定|界定名詞|define terms",
    "choice": "釐清取捨|clarify tradeoff",
    "conflict": "版本衝突|兩份.*不一致|conflicting versions",
    "handoff": "交接|保存進度|handoff|save progress",
    "setup": r"初始化|(?:建立|建置|開設|新增)(?:一個)?(?:本機|本地|本地端)?(?:研究|專案)?工作區|initiali[sz]e|set up (?:a |the )?(?:local )?(?:research )?workspace",
    "contract": "工作區契約|workspace contract",
    "challenge": "正式審查|送審|organize review",
    "review": "選題評估|學位評估|審稿|審查|審一次|盲評|複審|口試委員|peer review|review (my|this)|referee",
    "citations": "查核引文|核對引用|引用查核|citation audit|verify citations",
    "survey": "文獻|相關論文|工作論文|前人|誰做過|找論文|ssrn|econpapers|repec|working paper|literature|prior work|related papers",
    "data": "資料|數據|行情|股價|哪裡抓|data(set)?s?\\b|prices",
    "inference": "識別策略|內生性|因果推論|identification|endogeneity",
    "method": "怎麼驗證|方法|模型|計量|granger|method|model",
    "scope": "立題|選題|定題|沒題目|縮小範圍|研究問題|narrow.*topic|choose a topic|research question",
    "commission": "研究簡報|研究委託|research brief",
    "precommit": "事前反證|預先承諾|precommit",
    "packages": "工作包|拆分任務|work packages",
    "execute": "執行分析|跑實證|重算|run analysis|execute package",
    "pilot": "先試|試跑|pilot",
    "measurement": "操作定義|衡量|operationali[sz]",
    "mechanism": "理論機制|mechanism",
    "failure": "否證|證偽|falsif",
    "gap": "研究缺口|文獻缺口|research gap|literature gap",
    "value": "研究貢獻|contribution",
    "rights": "重現性|資料授權|研究倫理|reproducib|ethics",
    "fact": "查證|核實|verify a claim",
    "render": "輸出.*pdf|排出.*閱讀版|render",
    "write": "章節|改寫|寫作|前言|結論|撰寫第|draft a chapter|revise|introduction",
    "paper": "組裝論文|整合全文|assemble.*paper",
    "plan": "組裝計畫|整合計劃|assemble.*plan",
    "proposal": "組裝申請|assemble.*proposal",
    "guide": "研究|論文|計[劃畫]|類股|新手|從頭|不會寫|thesis|research|proposal|dissertation|paper",
}
RESUME = re.compile(r"^(接著做|繼續|恢復進度|resume|continue)[！。!. ]*$", re.I)


def choose(text):
    if re.search(r"^(?:只要?|請只|just |only )?(?:校對|潤稿|翻譯|排版|proofread|translate|format)", text, re.I):
        return {"action": "exclude"}
    direct = re.match(r"^\$([\w-]+)(?:\s|$)", text)
    if direct:
        matches = [k for k, v in RULES.items() if v["skill"] == direct[1]]
    else:
        if CUE.search(text) and not re.search(CUES["knowledge"], text, re.I):
            return begin(text)
        matches = [k for k, pattern in CUES.items() if re.search(pattern, text, re.I)]
        if re.search(r"不要|不用|別再|不想|暫時不|先不|請勿|無須|do not|don't|not now|暫停",
                     lifecycle.setup_words(text), re.I):
            return {"action": "clarify", "candidates": matches}
        # "Revise in response to a review" names the input, not a new reviewer.
        if "knowledge" in matches:
            matches = ["knowledge"]
        elif lifecycle.REVISION.search(text.replace("修訂稿", "")):
            if lifecycle.REREVIEW.search(text):
                return {"action": "clarify", "candidates": ["paper", "review"]}
            matches = ["paper"]
        elif admission.need_intake(text):
            matches = ["guide"]
        # Do not read the middle of 估計量 (estimator) as a request for econometrics.
        if "equation" in matches and "method" in matches and not re.search(
                CUES["method"], text.replace("估計量", ""), re.I):
            matches.remove("method")
        # A gap audit names both the action and object. Keep distinct tasks ambiguous.
        remainder = re.sub(r"(?:審查|稽核|核對)?(?:研究|文獻)缺口|(?:review )?literature gaps?",
                           "", text, flags=re.I)
        if "gap" in matches:
            for key in ("survey", "review"):
                if key in matches and not re.search(CUES[key], remainder, re.I):
                    matches.remove(key)
        if "scope" in matches and ("review" in matches or "anchoring" in matches):
            matches.remove("scope")
        if "challenge" in matches and "review" in matches and not re.search(
                CUES["review"], text.replace("正式審查", ""), re.I):
            matches.remove("review")
        # A generic noun alone should not obscure a specific bounded request.
        if "data" in matches and "rights" in matches and "資料授權" in text:
            matches.remove("data")
        if "synthesize" in matches and "commission" in matches:
            matches.remove("commission")
        if "survey" in matches and "write" in matches and "文獻回顧" in text:
            matches.remove("survey")
        if len(set(matches) - {"guide"}) > 1:
            return {"action": "clarify", "candidates": matches}
    if not matches:
        return {"action": "clarify"}
    mode = "explicit" if direct else "guided"
    r = route(matches[0], mode, True)
    return dict(r, mode=mode, candidates=matches)


def instruction(skill):
    candidates = [HERE.parent / skill]
    if HERE.parent.name == "primitives":
        candidates.append(HERE.parent.parent / "orchestrators" / skill)
    for folder in candidates:
        path = folder / "SKILL.md"
        if path.is_file():
            return path
    raise ValueError("missing installed skill: " + skill)


def project(events, root):
    if any(e.get("root") != str(root) for e in events):
        raise ValueError("journal belongs to a different project")
    if any(e.get("seq") != i for i, e in enumerate(events, 1)):
        raise ValueError("journal sequence gap; recover the original history before continuing")
    tasks, answers, decisions, stale = {}, {}, [], []
    field = {}
    for e in events:
        op, i = e["op"], e["seq"]
        if op in ("intake", "field") or op == "select" and "field" in e:
            field = e.get("field", {})
        if op == "open":
            tasks[i] = dict(e, status="pending")
        elif op == "ask":
            answers[i] = e.get("question", e["text"])
        elif op in ("reply", "remember"):
            if op == "reply":
                e = dict(e, answered_question=answers.pop(e["task"]))
                if e.get("action") == "ask":
                    answers[i] = e["question"]
                    continue
                if "topic" not in e:
                    e["question"] = e["answered_question"]
            decisions.append(e)
        elif op == "replace":
            tasks[e["task"]].update(status=op, replacement=e)
        elif op in ("finish", "fail"):
            tasks[e["task"]].update(status=op, result=e)
    if field:
        field = field_fit.refresh(root, field)
    for i, task in tasks.items():
        if task["status"] == "replace":
            stale.append(i)
            continue
        if task["status"] == "fail":
            continue
        files = dict(task["inputs"])
        if task["status"] == "finish":
            files.update(task["result"]["files"])
            files.update(task["result"].get("survey", {}).get("evidence", {}))
        try:
            changed = digest(instruction(task["skill"])) != task["instruction"]
            changed |= any(digest(resolve(root, f)) != sha for f, sha in files.items())
            if task.get("package") and task["status"] == "finish" and not changed:
                result = task["result"]
                changed |= continuation.execution(root, task, result["files"]) != result["execution"]
            if task.get("assesses") and task.get("result", {}).get("assessment", {}).get("retained_support"):
                # Never infer new exceptions from extra fields ignored by an older journal.
                for prior in (tasks[task["assesses"]], task):
                    saved = prior["result"]
                    checked = continuation.verify_delivery(root, prior, saved["files"], tasks, None)
                    changed |= any(saved[k] != v for k, v in checked.items())
        except (OSError, ValueError, KeyError, TypeError):
            changed = True
        if changed or set(task["depends"]) & set(stale):
            stale.append(i)
    topics = {e["seq"]: dict(question=e["question"], options=e["options"], stage=e["topic"]["stage"])
              for e in events if e["seq"] in answers and e.get("action") == "ask"}
    gate = admission.progress(events, tasks, stale)
    if gate:
        gate["skill"] = RULES[gate["need"]]["skill"] if gate["need"] else None
        gate["reviewer_required"] = gate["next"] in ("screen", "defense")
    state = dict(tasks=tasks, waiting=answers, topic_questions=topics, decisions=decisions,
                admission=gate, field=field,
                manuscript=manuscript.progress(gate, tasks, stale),
                stale=[i for i in stale if tasks[i]["status"] != "replace"],
                pending=[i for i, t in tasks.items() if t["status"] == "pending"],
                failed=[i for i, t in tasks.items() if t["status"] == "fail"],
                academic_approval=False, native_selection_verified=False)
    state["blind"] = lifecycle.current_blind(events, state["manuscript"], root)
    state["requested_revision"] = any(e["op"] == "revision-request" and
                                      e["task"] == state["manuscript"].get("task") for e in events)
    state["frontier"] = continuation.frontier(state)
    state["checkpoint"] = handoff_state.project(events, state, root)
    state["briefing"] = continuation.briefing(state)
    return state


def commit_event(db, event):
    db.execute("INSERT INTO journal VALUES (?, ?)", (event["seq"], json.dumps(event, ensure_ascii=False)))
    db.commit()
    return event


def transact(db, root, op, text="", actor="", task=0, files=(), depends=(),
             modules=None, deliverable=None, answer=None, new=False, learner=None, requirements=None,
             methods=None, simulated=False):
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute("CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        events = [json.loads(r[0]) for r in db.execute("SELECT body FROM journal ORDER BY id")]
        s = project(events, root)
        if learner is not None and op not in ("start", "intake", "ask"):
            raise ValueError("--learner is for start, intake and an explicit choice question")
        if methods and op != "intake" or simulated and op not in ("start", "intake"):
            raise ValueError("record --method at intake, --simulated at first registration")
        if requirements and op != "intake":
            raise ValueError("record --require excerpts at intake")
        tasks = s["tasks"]
        step = s["frontier"]
        if (modules and op not in ("intake", "field") or answer is not None and op != "select"
                or new and op != "start"
                or deliverable and (op not in ("start", "intake") or deliverable not in continuation.DELIVERABLES)):
            raise ValueError("use --module on intake/field, --deliverable on intake, --answer on select")
        text = text.strip()
        # A frozen editor has not received the manuscript-only assignment yet.
        # Never route their recovery request through the author's memory view.
        if (step.get("required") == "editorial-assessment" and step.get("owner")
                and lifecycle.role_key(actor) == lifecycle.role_key(step["owner"])
                and (op in {"briefing", "checkpoint", "status", "history", "trace"}
                     or op == "open" and RESUME.fullmatch(text))):
            return dict(action="advance", required="editorial-assessment",
                        instruction="Run advance now. Read only the assigned manuscript and source.")
        if op == "resume":
            # Validate against the full replay, before choosing what to show the reader.
            t = tasks.get(task)
            if (not t or t["status"] != "pending" or actor != t["actor"] or s["waiting"] or task in s["stale"]
                    or t.get("field_context") and s["field"].get("status") != "active"):
                raise ValueError("cannot resume: inspect status")
            return dict(t, briefing=continuation.task_briefing(t, s))
        if op in ("status", "briefing", "checkpoint") or (op == "open" and RESUME.fullmatch(text)):
            view = continuation.reader_view(s, events, actor)
            if op == "briefing":
                return dict(frontier=view["frontier"], briefing=view["briefing"])
            if op == "checkpoint":
                return dict(frontier=view["frontier"], briefing=view["briefing"], checkpoint=view["checkpoint"])
            return view
        if op == "history":
            return events
        if op == "trace":
            return lifecycle.trace(s)
        if op == "prompt":
            return dict(lifecycle.preflight(s, actor), output_dir=lifecycle.blind_directory(root))
        if op == "blind":
            text = "freeze independent editorial criteria"
        if op == "advance":
            if text:
                raise ValueError("advance takes no prompt; use open for new input")
            text = "continue confirmed work"
        actor = actor.strip()
        if not actor or not text:
            raise ValueError("supply actor and text, reason or source")
        e = dict(seq=len(events)+1, root=str(root), actor=actor, text=text, op=op,
                 utc=datetime.now(timezone.utc).isoformat())
        if task:
            e["task"] = task
        gate = s["admission"]
        origin = gate.get("commission") or (commission.initial(events) or {}).get("commission") or {}
        if (origin.get("learner") and admission.identity(actor) == admission.identity(origin["learner"])
                and op != "reply"):
            raise ValueError("learner may answer questions but cannot perform research team tasks")
        if op == "start":
            if lifecycle.declined(text):
                return dict(action="wait", required="confirm-new", executed=False, authorization_granted=False)
            stop = lifecycle.bootstrap(root, db_file(db), new, deliverable, events)
            if stop:
                return dict(action="wait", required=stop, executed=False, authorization_granted=False)
            e.update(op="open", automatic=True, bootstrap=True, destination=deliverable,
                     commission=commission.issued(text, actor, learner, simulated),
                     lifecycle=4, intake_required=True)
            op, r = "open", dict(route("setup", "guided", True), mode="guided")
        if op == "blind":
            brief = lifecycle.preflight(s, actor)
            if len(files) != 1 or task and task != brief["task"]:
                raise ValueError("attach one blind precommitment for the current manuscript")
            tools = continuation.helper("research-review", "editor_verdict.py")
            saved = tools["blind"](root, files[0], actor=actor, excluded=lifecycle.excluded(s),
                                   question=brief["question"])
            return commit_event(db, dict(e, task=brief["task"], path=files[0],
                                         blind_sha256=saved["blind_sha256"]))
        if op == "readback":
            if depends:
                raise ValueError("readback dependencies come from checkpoint")
            entry = handoff_state.record(s, e, files, root, db_file(db))
            for previous in (r for r in events if r["op"] == "readback"):
                old = root / previous["note"]
                if (previous["note_sha256"] == entry["note_sha256"] or previous["note"] == entry["note"]
                        or old.is_file() and old.samefile(root / entry["note"])):
                    raise ValueError("use a fresh readback note")
            return commit_event(db, entry)
        if op in ("intake", "field", "select"):
            if s["waiting"] or s["pending"]:
                raise ValueError("resolve open questions and tasks first")
            if op == "intake":
                level = text.split()[0]
                if level not in admission.LEVELS:
                    raise ValueError("supply level and confirmed direction")
                setup = lifecycle.setup_task(tasks)
                if setup and (setup["status"] != "finish" or setup["seq"] in s["stale"]):
                    raise ValueError("resolve project initialization first")
                deliverable = deliverable or (setup or {}).get("destination") or (
                    gate.get("deliverable") if origin else None)
                text, fixed, original = commission.intake(events, text, actor, level, deliverable,
                                                           requirements, methods, learner, simulated)
                if original:
                    e.update(text=text, commission=original)
                field = field_fit.bind(root, text, modules, destination=deliverable, strict=bool(original))
                version = 4 if ((deliverable == "paper" and (setup or level == "journal"))
                                or original and (original["learner"] or original["methods"])) else 0
                if not original:
                    fixed = admission.check_requirements(text, version, requirements)
                return commit_event(db, dict(e, level=level, protocol=2, field=field, lifecycle=version,
                                             requirements=fixed, deliverable=deliverable))
            if not gate:
                raise ValueError("no active intake")
            if op == "field":
                if gate["next"] == "question" and s["field"].get("status") == "missing":
                    if modules and modules != s["field"]["modules"]:
                        raise ValueError("restore the applications of the reviewed choice")
                    restored = field_fit.bind(root, gate["direction"], s["field"]["modules"],
                                              destination=gate["deliverable"], strict=True)
                    return commit_event(db, dict(e, field=restored))
                if gate["next"] != "landscape" or any(
                        t.get("intake") == gate["intake"] and t["status"] == "finish"
                        for t in tasks.values()):
                    raise ValueError("open a fresh intake before changing a reviewed field")
                if not modules and s["field"].get("reason") == "explicit":
                    modules = s["field"]["modules"] or ["none"]
                field = field_fit.bind(root, gate["direction"], modules,
                                       destination=gate.get("deliverable"), strict=bool(origin))
                return commit_event(db, dict(e, field=field))
            if step["required"] == "field":
                return commit_event(db, dict(e, op="routing", **step))
            pending = admission.check_choice(events, gate, task, text, answer, actor=actor)
            if pending:
                return commit_event(db, dict(e, op="routing", **step))
            if answer:
                e["explanation"] = answer
            if origin and (needed := field_fit.missing_for(s["field"], professional.selected_text(s, text))):
                e["field"] = field_fit.bind(root, gate["direction"], [*s["field"]["modules"], *needed],
                                            destination=gate["deliverable"], strict=True)
            return commit_event(db, e)
        if op in ("open", "advance"):
            if op == "open" and not e.get("bootstrap"):
                r = choose(text)
                if r["action"] == "ask" and not s["topic_questions"]:
                    return commit_event(db, dict(e, op="ask", **r))
            if s["waiting"]:
                return commit_event(db, dict(e, op="routing", **step))
            if op == "advance":
                if step["action"] != "inspect":
                    return commit_event(db, dict(e, op="routing", **step))
                r = dict(route(step["need"], "guided", True), mode="guided")
                e.update(op="open", automatic=True, text=step["required"])
                if step.get("bootstrap"):
                    e.update(bootstrap=True, destination=step["destination"], lifecycle=4, intake_required=True)
                    if origin:
                        e["commission"] = origin
                op = "open"
            if r["action"] != "inspect":
                return commit_event(db, dict(e, op="routing", intake_required=bool(
                    not gate and r["action"] == "clarify" and admission.need_intake(text)), **r))
            if not gate and (admission.need_intake(text) or
                             any(row.get("intake_required") for row in events)):
                if r["need"] not in ("setup", "contract", "status", "handoff"):
                    return commit_event(db, dict(e, op="routing", action="intake", intake_required=True))
                e["intake_required"] = True
            if gate:
                need = r["need"]
                if (s["field"] and s["field"]["status"] not in ("core", "active")
                        and need not in admission.SUPPORT):
                    return commit_event(db, dict(e, op="routing", action="wait", required="field",
                                                 field=s["field"]))
                if step["required"] == "access-recovery":
                    return commit_event(db, dict(e, op="routing", **step))
                if s["field"].get("status") == "active":
                    e["field_context"] = field_fit.handoff(s["field"], need)
                    if origin:
                        e["field_context"]["applications"] = field_fit.requirements(
                            s["field"], need, text=professional.selected_text(s))
                        e["app_readings"] = professional.readings(e["field_context"], hashes=True)
                if origin.get("methods"):
                    e["named_methods"] = origin["methods"]
                if step.get("professional_for") and step["need"] != need:
                    return commit_event(db, {**e, **step, "op": "routing", "action": "wait"})
                if (s.get("professional") and need in ("review", "citations", "challenge")
                        and lifecycle.role_key(s["professional"]["reviewer"]) == lifecycle.role_key(actor)):
                    raise ValueError("separate the specialist from the general panel")
                if step.get("need") == need:
                    if step.get("owner") and actor != step["owner"]:
                        raise ValueError("hand back to the assigned actor: " + step["owner"])
                    files = [*files, *step["files"]]
                    depends = [*depends, *step["depends"]]
                    for key in ("repair_for", "assesses", "issues", "revision_of", "unresolved",
                                "editor_for", "editorial", "article_step", "chapter_writer", "comparison",
                                "chapter_review", "preliminary", "editorial_advice", "revision_draft",
                                "professional_for", "rubric", "target", "model_test"):
                        if key in step:
                            e[key] = step[key]
                    if e.get("professional_for"):
                        professional.independent(s, actor)
                    if e.get("article_step") == "chapters" and (
                            tasks[e["chapter_writer"]]["actor"].casefold() == actor.casefold()):
                        raise ValueError("choose a non-author chapter reader")
                    if e.get("repair_for") or e.get("article_step"):
                        e.update(guided_delivery=True)
                if gate.get("lifecycle"):
                    e["lifecycle"] = gate["lifecycle"]
                    if need in manuscript.CHECKS and gate["next"] == "ready" and step.get("need") != need:
                        return commit_event(db, {**e, **step, "op": "routing", "action": "wait"})
                if gate.get("deliverable") and gate["next"] == "ready":
                    if need in continuation.MANAGED:
                        repair = need == "packages" and step["required"] in (
                            "repair-packages", "repair-execution", "unsupported-dependency", "repair-results")
                        rewrite = (need == gate["deliverable"] and step["required"] in
                                   ("read-findings", "read-proposal", "readback-recorded",
                                    "reconcile-version", "develop-chapter"))
                        if rewrite and need == "paper" and not s["manuscript"].get("pdf"):
                            rewrite = False
                        if step.get("need") != need and not repair and not rewrite:
                            return commit_event(db, {**e, **step, "op": "routing", "action": "wait"})
                        if rewrite and need == "paper":
                            draft = s["manuscript"]
                            if gate.get("lifecycle") and gate["level"] == "journal":
                                if files or depends:
                                    raise ValueError("revision inputs are selected from current findings")
                                return commit_event(db, dict(e, op="revision-request", task=draft["task"],
                                                             action="advance", executed=False))
                            depends = [*depends, *tasks[draft["task"]]["depends"]]
                            if gate.get("lifecycle") and draft.get("pdf"):
                                change = lifecycle.revise(tasks, draft, s["stale"])
                                depends = [*depends, *change["depends"]]
                                files = [*files, *change["files"]]
                                e.update(revision_of=change["revision_of"], unresolved=change["unresolved"])
                                if "editorial_advice" in change:
                                    e["editorial_advice"] = change["editorial_advice"]
                        e.update(guided_delivery=True)
                        for key in ("target", "package", "limitations", "limited_replan"):
                            if step.get("need") == need and key in step:
                                e[key] = step[key]
                stage = gate["next"]
                chain = list(gate["completed"].values())
                depends = list(dict.fromkeys([*depends, *chain]))
                if stage == "intake" and r["need"] not in ("guide", "setup", "contract", "status", "handoff"):
                    return commit_event(db, dict(e, op="routing", action="intake", intake_required=True))
                if stage != "ready" and r["need"] not in admission.SUPPORT:
                    if r["need"] != gate["need"] or any(
                            tasks[k].get("stage") == stage for k in s["pending"]):
                        return commit_event(db, dict(e, op="routing", action="wait",
                                                     required=stage, need=gate["need"]))
                    if stage in ("screen", "defense") and any(
                            tasks[k]["actor"].strip().casefold() == actor.casefold()
                            and tasks[k]["need"] != "review" for k in chain):
                        raise ValueError("use a separate reviewer")
                    e.update(stage=stage, intake=gate["intake"])
        if op in ("open", "finish"):
            hashes = {}
            for name in files:
                path = resolve(root, name)
                if not path.stat().st_size or path.samefile(db_file(db)):
                    raise ValueError("empty or self-referential evidence")
                hashes[str(path.relative_to(root))] = digest(path)
        if op == "open":
            draft = s["manuscript"]
            if (not e.get("editor_for") and not e.get("professional_for")
                    and draft.get("pdf") in hashes and r["need"] in manuscript.CHECKS
                    and hashes[draft["pdf"]] == draft["pdf_sha256"]):
                if draft["action"] == "develop-chapter":
                    return commit_event(db, dict(e, op="routing", action="wait",
                                                 required="develop-chapter", repairs=draft["repairs"]))
                manuscript.check_reader(tasks, draft["task"], actor, gate["completed"]["defense"])
                if gate.get("lifecycle") and any(
                        t.get("checking") == draft["task"] and t["need"] != r["need"]
                        and t["actor"].casefold() == actor.casefold() for t in tasks.values()):
                    raise ValueError("assign separate readers for text and citations")
                e["checking"] = draft["task"]
                depends = list(dict.fromkeys([*depends, draft["task"]]))
            for dep in depends:
                if dep not in tasks:
                    raise ValueError("unknown dependency: use journal seq from open, not a screen number")
                if tasks[dep]["status"] != "finish" or dep in s["stale"]:
                    raise ValueError("unfinished or changed prerequisite")
            prior = [i for i in s["pending"] if tasks[i]["actor"] == actor]
            if prior:
                raise ValueError(f"resume open task first: {prior}")
            path = instruction(r["skill"])
            # Reading the installed text is distinct from invocation by a native host.
            text_sha = digest(path)
            if policy := scholarship.contract(dict(e, need=r["need"])):
                e["scholarship"] = policy
            e.update(skill=r["skill"], mode=r["mode"], need=r["need"], inputs=hashes,
                     instruction=text_sha, depends=list(depends), handoff=r["return"],
                     trigger="new-project" if e.get("bootstrap") else
                     "frontier" if e.get("automatic") else "utterance",
                     native_selection_verified=False)
        elif op == "ask":
            commission.invitation(s, learner, text)
            e.update(admission.bind_choice(events, gate, e, learner))
        elif op == "reply":
            if task not in s["waiting"]:
                raise ValueError("no such unanswered question")
            e.update(admission.verify_reply(events, gate, e))
            if task in s["topic_questions"]:
                e.update(respond(events[task-1]["topic"], text))
        elif op in ("finish", "fail", "replace"):
            if task not in tasks:
                raise ValueError("unknown journal task: use the seq from open, not a screen or message number")
            t = tasks[task]
            if t["actor"] != actor or t["status"] != ("finish" if op == "replace" else "pending"):
                raise ValueError("wrong owner or state")
            if op == "finish":
                if t.get("field_context") and s["field"].get("status") != "active":
                    raise ValueError("field changed, reconcile before continuing")
                if not hashes or task in s["stale"] or s["waiting"]:
                    raise ValueError("need current evidence and resolved questions")
                if set(hashes) & set(t["inputs"]):
                    raise ValueError("use distinct, versioned outputs")
                if t.get("bootstrap"):
                    setup = continuation.helper("research-workspace-contract", "init_research_workspace.py")
                    checked, code = setup["receipt"](root, False, True)
                    if code or not any(name.endswith(".json") and
                                       json.loads(resolve(root, name).read_text("utf-8")) == checked
                                       for name in hashes):
                        raise ValueError("attach the actual successful workspace --check receipt")
                if t.get("stage"):
                    if t["stage"] != gate["next"] or t["intake"] != gate["intake"]:
                        raise ValueError("admission changed, close obsolete task as failed")
                    receipts = [f for f in hashes if f.endswith(".admission.json")]
                    if len(receipts) != 1:
                        raise ValueError("attach one versioned *.admission.json")
                    if gate.get("protocol", 1) >= 2 and len(hashes) < 2:
                        raise ValueError("attach the substantive work alongside its receipt")
                    e["receipt"] = admission.verify(resolve(root, receipts[0]), t["stage"], gate, tasks)
                    commission.validate_stage(root, s, e, hashes, continuation.helper)
                    repair = admission.repair_for(t["stage"], e["receipt"], gate)
                    if repair:
                        e["repair"] = repair
                if t.get("professional_for"):
                    e["professional"] = professional.verify(root, s, t, hashes)
                if t.get("checking"):
                    e["finding"] = manuscript.finding(root, t, hashes, s["manuscript"])
                if t.get("editor_for"):
                    tools = continuation.helper("research-review", "editor_verdict.py")
                    e["editor"] = lifecycle.check_editor(root, t, hashes, s, tools)
                if t.get("guided_delivery"):
                    e.update(continuation.verify_delivery(root, t, hashes, tasks, gate["level"]))
                if t.get("checking") and t["need"] == "review" and gate.get("deliverable") == "paper":
                    depth = tasks[t["checking"]]["result"]["depth"]
                    if e["finding"]["target_sha256"] != depth["target_sha256"]:
                        raise ValueError("review the manuscript source used for the chapter map")
                if assessment := scholarship.verify(root, t, hashes, e.get("depth")):
                    if any(row["decision"] == "return" for row in assessment.values()):
                        if t.get("professional_for") and e["professional"].get("recommendation") not in (
                                "major-revision", "reject", "insufficient-evidence"):
                            raise ValueError("professional return requires a substantive revision or worse")
                        if t.get("stage") == "defense" and not e.get("repair"):
                            raise ValueError("use the defense repair disposition for a return")
                    e["scholarship"] = assessment
                e.update(files=hashes, interface="followthrough")
        elif op not in ("remember", "ask"):
            raise ValueError("unknown operation")
        result = commit_event(db, e)
        if op == "open" and s["briefing"]:
            return dict(result, briefing=continuation.task_briefing(e, s))
        return result
    finally:
        db.rollback()


def db_file(db):
    return Path(db.execute("PRAGMA database_list").fetchone()[2])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("op", choices="preview start open advance prompt blind trace status briefing checkpoint readback history intake field select ask reply remember finish fail replace resume".split())
    p.add_argument("--new", action="store_true", help="only with start for an authorized new empty project")
    p.add_argument("--deliverable", choices=continuation.DELIVERABLES)
    p.add_argument("--module", action="append")
    p.add_argument("--answer")
    p.add_argument("--learner")
    p.add_argument("--simulated", action="store_true", help="preserve the novice's exact seed")
    p.add_argument("--method", action="append", help="exact named method from the original request")
    p.add_argument("--require", action="append", help="exact fixed scope excerpt at intake, repeatable")
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--root", type=Path)
    p.add_argument("--journal", type=Path)
    p.add_argument("--actor", default="")
    p.add_argument("--task", type=int, default=0)
    p.add_argument("--file", action="append", default=[])
    p.add_argument("--depends", type=int, action="append", default=[])
    a = p.parse_args()
    if a.op == "preview":
        return choose(a.text.strip())
    if not a.root or not a.root.is_dir() or not a.journal:
        p.error("provide an authorized project root and private journal")
    if a.op not in ("start", "open", "ask", "remember", "intake") and not a.journal.is_file():
        p.error("missing journal: verify the project and private DB path; only for a new project "
                "use open, intake, ask or remember to start one")
    if a.journal.is_symlink():
        p.error("journal cannot be a symlink")
    if a.op == "start" and not a.journal.exists():
        wait = lifecycle.bootstrap(a.root.resolve(), a.journal.resolve(), a.new, a.deliverable, [])
        if wait or lifecycle.declined(a.text):
            return dict(action="wait", required=wait or "confirm-new", executed=False, authorization_granted=False)
    with sqlite3.connect(a.journal, timeout=20) as db:
        result = transact(db, a.root.resolve(), a.op, a.text, a.actor, a.task, a.file, a.depends,
                          a.module, a.deliverable, a.answer, a.new, a.learner, a.require, a.method, a.simulated)
    if isinstance(result, dict) and result.get("op") == "open":
        path = instruction(result["skill"])
        if digest(path) != result["instruction"]:
            p.error("instructions changed")
        if result.get("app_readings") and not result.get("editor_for"):
            contents = professional.readings(result["field_context"], hashes=False)
            if professional.fingerprint(contents) != result["app_readings"]:
                p.error("application instructions changed")
            result = dict(result, application_instructions=contents)
        if result.get("editor_for"):
            result = {k: v for k, v in result.items()
                      if k not in ("editorial", "inputs", "field_context", "app_readings")}
        return dict(result, instructions=path.read_text(encoding="utf-8"),
                    applicable_checks=handoff_state.checks(result, result.get("field_context", {})))
    return result


if __name__ == "__main__":
    os.umask(0o077)
    try:
        print(json.dumps(main(), ensure_ascii=False), flush=True)
    except (KeyError, ValueError, OSError, sqlite3.Error) as ex:
        sys.exit(str(ex))
