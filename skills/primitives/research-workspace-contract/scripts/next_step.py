"""Report the next research action from verified decisions. Never write state or grant authority."""
import argparse
import hashlib
import json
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


def next_step(record):
    if not isinstance(record, dict):
        raise ValueError("expected an object")
    basis = {}

    def step(stage, action, prompt, **extra):
        return dict(stage=stage, action=action, prompt=prompt, basis=fingerprint(basis),
                    execution_authorized=False, **extra)

    dest = record.get("destination")
    if not dest:
        return step("destination", "ask", "你現在想寫研究計畫書，還是學術論文？")
    if dest not in DESTINATIONS:
        raise ValueError("select paper, plan or proposal")
    basis["destination"] = dest
    if not nonempty(record.get("use_or_stage")):
        return step("use_or_stage", "ask", "這份計畫書要用在哪個場合？" if dest != "paper"
                    else "你目前有研究想法、資料、分析結果，還是已經有草稿？")
    basis["use_or_stage"] = record["use_or_stage"]
    if not nonempty(record.get("interest")):
        return step("interest", "ask", "最近有哪個現象讓你想弄清楚原因？")
    basis["interest"] = record["interest"]
    basis["constraints"] = record.get("constraints", [])
    for key, prompt in (("direction", "這個方向符合你的需求嗎？"),
                        ("topic", "你想採用或調整哪一個題目？")):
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
                return step("scan", "research", "小範圍查證相近文獻和資料，再比較可行題目。")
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
        if state != "checked" or not nonempty(check.get("receipt")):
            raise ValueError("record a verified receipt, an agent task or a pending user question")
        if check.get("resolved_question") and not nonempty(check.get("answer_source")):
            raise ValueError("a resolved user question needs an answer source")
        basis[key] = check
    return step("readback", "verify", "核對實際交付檔、證據與限制，勿推定已獲投稿或送件授權。")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("record", type=Path, nargs="?")
    args = cli.parse_args()
    try:
        record = json.loads(args.record.read_text(encoding="utf8"), object_pairs_hook=unique) if args.record else {}
        result = next_step(record)
    except (ValueError, OSError, TypeError) as err:
        cli.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["action"] in ("ask", "reconcile", "repair") else 0)
