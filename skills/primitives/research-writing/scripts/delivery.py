"""Controller-side delivery receipts. Never infer understanding from a hash."""
from pathlib import Path
import hashlib
import json
import os


def issue(root, payload, seq):
    """Call only from the trusted output broker after delivering a whole result."""
    if not payload or not isinstance(seq, int) or seq < 1:
        raise ValueError("empty or unsequenced delivery")
    tag = hashlib.sha256(payload).hexdigest()
    dest = Path(root)/tag
    if not dest.exists():
        with dest.open("x") as f:
            json.dump({"seq": seq, "sha": tag, "bytes": len(payload)}, f)
    return tag


def require(text):
    root = os.environ.get("RESEARCH_RECEIPTS")
    if not root:
        raise ValueError("external delivery broker required")
    data = text.encode()
    tag = hashlib.sha256(data).hexdigest()
    path = Path(root)/tag
    if path.is_symlink() or not path.is_file():
        raise ValueError("RETURN: broker must deliver the complete unfiltered assignment or prefix first")
    proof = json.loads(path.read_text())
    if proof["bytes"] != len(data) or proof["sha"] != tag or proof["seq"] < 1:
        raise ValueError("invalid receipt")
    return proof


def packet(stage, docs, apps):
    return "STAGE "+stage+"\n"+"".join(k+"\n"+v+"\n" for k,v in {**docs,**apps}.items())


def prefix(key, question, past, original, review):
    return "\n\n".join([*past, original, review, "NEXT "+key+" "+question])+"\n"
