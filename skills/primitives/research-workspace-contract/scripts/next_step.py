"""Report the next research action from verified decisions. Never write state or grant authority."""
import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

DESTINATIONS = {"plan", "proposal", "paper"}
COMMON = ("literature", "evidence", "design")
ACTIONS = {
    "literature": "追查最近研究、反例和無法核對的主張。",
    "evidence": "核實材料來源、使用權、涵蓋範圍與缺口。",
    "design": "讓每個問題對應到方法、替代解釋、失敗判準及倫理條件。",
    "feasibility": "交代取數、分工、里程碑、風險備案與不同結果的解讀。",
    "call": "核對徵件條件、活動和經費依據、附件及未確認的承諾。",
    "analysis": "查驗執行授權及工作包，重現實證或原典分析並保留反證。",
    "writing": "根據已確認的研究材料撰寫可直接閱讀的各節正文。",
    "review": "逐節核對論證與證據，對同一版本審閱並重驗修訂。",
}


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate {k}")
        result[k] = v
    return result


def nonempty(text):
    return isinstance(text, str) and bool(text.strip()) and not text.strip().startswith("<")


def fingerprint(record):
    raw = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def next_step(record, root=None):
    if not isinstance(record, dict):
        raise ValueError("expected an object")
    basis = {}

    def step(stage, action, prompt, **extra):
        return dict(stage=stage, action=action, prompt=prompt, basis=fingerprint(basis),
                    execution_authorized=False, academic_approval=False, **extra)

    dest = record.get("destination")
    if not dest:
        return step("destination", "ask", "你現在想寫研究計畫書，還是學術論文？")
    if dest not in DESTINATIONS:
        raise ValueError("select paper, plan or proposal")
    basis["destination"] = dest
    if dest == "paper":
        goal = record.get("paper_goal")
        if not goal:
            return step("paper_goal", "ask",
                        "這篇主要是交課堂作業、做畢業專題、寫碩博士論文，還是準備投稿？還不確定也可以。")
        if goal not in ("note", "capstone", "master", "doctoral", "article", "undecided"):
            raise ValueError("unknown paper goal")
        if not nonempty(record.get("goal_source")):
            raise ValueError("record the user's stated use, uncertainty or delegation")
        basis.update(paper_goal=goal, goal_source=record["goal_source"])
    if not nonempty(record.get("use_or_stage")):
        return step("use_or_stage", "ask", "這份計畫書要用在哪個場合？" if dest != "paper"
                    else "你目前有研究想法、資料、分析結果，還是已經有草稿？")
    basis["use_or_stage"] = record["use_or_stage"]
    if not nonempty(record.get("interest")):
        return step("interest", "ask", "最近有哪個現象讓你想弄清楚原因？")
    basis["interest"] = record["interest"]
    basis["constraints"] = record.get("constraints", [])
    for field in ("module", "module_sha256", "maturity", "delivery", "decision_ids"):
        if field in record:
            basis[field] = record[field]
    for key, prompt in (("direction", "這個方向符合你的需求嗎？"),
                        ("topic", "你想採用或調整哪一個題目？")):
        if key == "topic" and "admission" in record:
            admission = record["admission"]
            if not isinstance(admission, dict):
                raise ValueError("expected an admission snapshot")
            stage = admission.get("next", "landscape")
            if stage == "choice":
                return step("topic", "ask", "要選擇哪一案，還是回頭重找？",
                            options=admission.get("options", []))
            if stage != "ready":
                return step(stage, "inspect", "接續目前的開題關卡，先核對研究紀錄與退修理由。",
                            need=admission.get("need"), reason=admission.get("reason"))
            if not admission.get("choice"):
                return step("topic", "reconcile", "找不到有效的選擇，請核對原始回答。")
            if admission.get("protocol") == 2:
                basis["admission"] = admission
                if (dest == "paper" and goal in ("master", "doctoral")
                        and goal != admission.get("level")):
                    return step("direction", "reconcile", "學位要求已改變，重核開題與評閱層級。")
                if not isinstance(record.get("topic"), dict) or record["topic"].get("option") != admission["choice"]:
                    return step("topic", "reconcile", "把選題記錄的 option 與最新選擇核對。")
        decision = record.get(key)
        if not decision:
            return step(key, "ask", prompt)
        if not isinstance(decision, dict) or decision.get("by") not in ("user", "delegated"):
            raise ValueError(f"{key} requires a user choice or explicit delegation")
        if not all(nonempty(decision.get(k)) for k in ("choice", "source")):
            raise ValueError("record the actual choice and supporting message")
        if decision.get("basis") != fingerprint(basis):
            return step(key, "reconcile", "核對最新要求與舊選擇是否仍相容，再沿用或詢問。")
        basis[key] = decision
        if key == "direction":
            scan = record.get("scan")
            if not scan:
                return step("scan", "research", "調查相近研究與反例，驗證缺口及資料，再獨立評估不同方案。")
            if not isinstance(scan, dict) or not all(nonempty(scan.get(k)) for k in ("literature", "data")):
                raise ValueError("record both literature and evidence feasibility")
            if scan.get("basis") != fingerprint(basis):
                return step("scan", "research", "方向已改變，重查文獻與取材可行性。")
            basis["scan"] = scan
    path = COMMON + (("analysis",) if dest == "paper" else ("feasibility",))
    if dest == "proposal":
        path += ("call",)
    path += ("writing", "review")
    checks = record.get("checks", {})
    if not isinstance(checks, dict) or not set(checks) <= ACTIONS.keys():
        raise ValueError("unknown checkpoint")
    for key in path:
        if root is not None and key == "analysis" and dest == "paper" and goal in ("master", "doctoral"):
            review = checks["design"]
            if review.get("verdict") != "pass" or not nonempty(review.get("question_challenge")):
                return step("design", "reconcile", "核對原始問題及設計審查，不以作者自評代替。")
        if key == "evidence" and "dataset_sha256" in record:
            basis["dataset_sha256"] = record["dataset_sha256"]
        if key == "design" and "method_sha256" in record:
            basis["method_sha256"] = record["method_sha256"]
        check = checks.get(key)
        if check is None:
            return step(key, "verify", ACTIONS[key])
        if not isinstance(check, dict):
            raise ValueError("malformed checkpoint")
        if check.get("basis") != fingerprint(basis):
            return step(key, "reconcile", "依據已變更，重新核對這一關，保留仍有效的工作。")
        state = check.get("status")
        if state == "waiting":
            if not all(nonempty(check.get(k)) for k in ("question", "why", "resume")):
                raise ValueError("pending user input needs question, why and resume")
            return step(key, "ask", check["question"], why=check["why"], resume=check["resume"])
        if state == "repair" and nonempty(check.get("task")):
            return step(key, "repair", check["task"])
        if check.get("verdict") in ("reject", "blocked", "major-revision", "minor-revision",
                                     "kill", "repair", "pilot-required", "not-identified"):
            return step(key, "reconcile", "保留原判定，查明未結事項和重驗條件。現有草稿仍可提供。",
                        verdict=check["verdict"])
        if root is not None:
            receipt = check.get("receipt")
            if not nonempty(receipt):
                raise ValueError("missing receipt path")
            path_on_disk = (root / receipt).resolve()
            if (not path_on_disk.is_relative_to(root.resolve()) or not path_on_disk.is_file()
                    or hashlib.sha256(path_on_disk.read_bytes()).hexdigest() != check.get("receipt_sha256")):
                return step(key, "reconcile", "回條不存在、未綁定或已變更。先回讀實際版本。")
            if key == "review" or (key == "design" and dest == "paper" and goal in ("master", "doctoral")):
                panel = json.loads(path_on_disk.read_text(encoding="utf8"), object_pairs_hook=unique)
                if (not isinstance(panel, dict) or panel.get("verdict") != "pass"
                        or panel.get("quotes_checked") is not True or panel.get("missing") != []
                        or not panel.get("reviewers") or not panel.get("target_sha256")
                        or set(panel.get("axes", {})) != {"contribution", "theory", "identification",
                                                         "measurement", "evidence", "execution"}
                        or any(not isinstance(axis, dict) or axis.get("verdict") != "pass"
                               or axis.get("reviewer") not in panel["reviewers"]
                               for axis in panel["axes"].values())
                        or panel.get("unreconciled") != [] or panel.get("issues") != []
                        or panel.get("target_sha256") != check.get("target_sha256")
                        or (key == "review" and dest == "paper" and goal != "note" and
                            (not panel.get("pdf_sha256") or panel["pdf_sha256"] != check.get("pdf_sha256")))):
                    return step(key, "reconcile", "回讀六軸內容審查、未解問題及其實際對應的版本。")
        active = state == "developing" and key == "writing" and dest == "paper" and goal != "note"
        if (state != "checked" and not active) or not nonempty(check.get("receipt")):
            raise ValueError("record a verified receipt, an agent task or a pending user question")
        if check.get("resolved_question") and not nonempty(check.get("answer_source")):
            raise ValueError("a resolved user question needs an answer source")
        if key == "writing" and dest == "paper" and goal != "note":
            depth = check.get("depth")
            if not isinstance(depth, dict) or depth.get("goal") != goal:
                return step(key, "repair", "按交稿用途核對逐章紀錄，先補最影響結論的一節。")
            if not all(isinstance(depth.get(k), str) and len(depth[k]) == 64
                       and all(c in "0123456789abcdef" for c in depth[k])
                       for k in ("target_sha256", "ledger_sha256")):
                raise ValueError("expected manuscript and depth ledger hashes")
            if depth.get("open") != [] or depth.get("coverage") != "mapped":
                tasks = depth.get("repairs")
                if (not isinstance(tasks, list) or not tasks or
                        not all(isinstance(t, dict) and all(nonempty(t.get(k))
                                for k in ("function", "owner", "action")) for t in tasks)
                        or [t["function"] for t in tasks] != depth.get("open")):
                    raise ValueError("expected the current ordered chapter repairs")
                task = next((t for t in tasks if "blocked" not in t.get("gaps", [])), None)
                if task is None:
                    return step(key, "blocked", "保留已寫好的章節，列出仍缺的材料和可行替代方案。",
                                gaps=depth["open"])
                token = fingerprint([basis, depth["target_sha256"], depth["ledger_sha256"], task])
                if check.get("last_attempt") == token:
                    return step(key, "reconcile", "正文和證據都沒有變化。查明卡點，改用其他取證途徑或縮小主張。",
                                function=task["function"], attempt=token)
                return step(key, "repair", task["action"], function=task["function"],
                            owner=task["owner"], gaps=depth["open"], attempt=token)
            if active:
                return step(key, "verify", "回讀各章與實際證據，核對範圍後保存逐章寫作紀錄。")
        if key == "review" and dest == "paper" and goal != "note":
            depth = basis["writing"]["depth"]
            if any(check.get(k) != depth[k] for k in ("target_sha256", "ledger_sha256")):
                return step(key, "reconcile", "確認審查讀的是同一份正文和逐章紀錄。")
            if not nonempty(check.get("synthesis")):
                return step(key, "repair", "逐章查完後，回讀全文，說明最弱推論和結論是否一致。")
        basis[key] = check
    return step("readback", "verify", "核對實際交付檔、證據與限制，勿推定已獲投稿或送件授權。")


def from_journal(root, journal):
    """Read the same projection used by advance, without creating or changing a journal."""
    if not root or not root.is_dir() or journal.is_symlink() or not journal.is_file():
        raise ValueError("provide the project --root and an existing private --journal")
    root = root.resolve()
    scripts = Path(__file__).absolute().parents[2] / "research-assistant" / "scripts"
    sys.path.insert(0, str(scripts))
    try:
        from dispatch import project
    finally:
        sys.path.pop(0)
    db = sqlite3.connect(journal.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        events = [json.loads(r[0], object_pairs_hook=unique)
                  for r in db.execute("SELECT body FROM journal ORDER BY id")]
    finally:
        db.close()
    if any(e["root"] != str(root) for e in events):
        raise ValueError("journal belongs to a different project")
    return project(events, root)["frontier"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("record", type=Path, nargs="?")
    cli.add_argument("--journal", type=Path, help="Show the live handoff instead of a snapshot")
    cli.add_argument("--root", type=Path, help="Verify project-local receipts and evidence review")
    args = cli.parse_args()
    try:
        if args.journal:
            if args.record:
                cli.error("select one source: a snapshot or --journal")
            result = from_journal(args.root, args.journal)
        else:
            record = json.loads(args.record.read_text(encoding="utf8"), object_pairs_hook=unique) if args.record else {}
            result = next_step(record, args.root)
    except (ValueError, OSError, TypeError, KeyError, sqlite3.Error) as err:
        cli.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["action"] in ("ask", "reconcile", "repair", "blocked", "wait") else 0)
