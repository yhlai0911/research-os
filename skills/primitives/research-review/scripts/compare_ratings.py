"""Compare frozen forms within each reader and pair. No acceptance threshold."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from score_review import read, summarize, template


def name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("use nonempty codes and reader IDs")
    return value.strip().casefold()


def bound(root, spec):
    path = (root / spec["path"]).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("file outside packet or missing")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
        raise ValueError("file changed since freeze")
    return path


def compare(manifest):
    root = manifest.resolve().parent
    cfg = read(manifest)
    kind = cfg["kind"]
    if kind not in ("plan", "paper"):
        raise ValueError("compare like genres")
    pairs, outcomes, codes, sources = [], {}, set(), set()
    if not isinstance(cfg["pairs"], list) or not cfg["pairs"]:
        raise ValueError("provide paired assignments")
    for pair in cfg["pairs"]:
        sides = []
        for label in ("baseline", "candidate"):
            spec = pair[label]
            code = name(spec["code"])
            if code in codes:
                raise ValueError("do not reuse a draft code")
            codes.add(code)
            source = bound(root, spec)
            if source in sources:
                raise ValueError("do not submit the same file twice")
            sources.add(source)
            expected = template(kind, source, 3)
            readers = {}
            if not isinstance(spec["forms"], list) or not spec["forms"]:
                raise ValueError("missing readers")
            for form in spec["forms"]:
                reader = name(form["reader"])
                if reader in readers:
                    raise ValueError("duplicate reader")
                path = bound(root, form)
                if path in sources:
                    raise ValueError("reused form")
                sources.add(path)
                ratings = read(path)
                report = summarize(ratings, expected)
                readers[reader] = report["levels"]
            sides.append(readers)
        left, right = sides
        if left.keys() != right.keys():
            raise ValueError("reader assignments must match within pair")
        changes = {}
        for reader in left:
            changes[reader] = {}
            for key in expected["ratings"]:
                a, b = left[reader].get(key), right[reader].get(key)
                if a is None or b is None:
                    result = "unrated"
                elif a == b:
                    result = "equal"
                else:
                    result = "higher" if b > a else "lower"
                outcomes.setdefault(key, Counter())[result] += 1
                changes[reader][key] = dict(baseline=a, candidate=b, comparison=result)
        pairs.append(dict(baseline=pair["baseline"]["code"], candidate=pair["candidate"]["code"],
                          readers=changes))
    return dict(kind=kind, pairs=pairs, by_criterion=outcomes,
                advisory_only=True, blinding_verified=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    try:
        result = compare(cli.parse_args().manifest)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        cli.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
