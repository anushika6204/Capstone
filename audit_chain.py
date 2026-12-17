import hashlib, json, os, time
from pathlib import Path

def path():
    return Path(os.getenv("STATE_DIR", "state")) / "audit.jsonl"

def _hash(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

def record(event):
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = p.read_text().splitlines() if p.exists() else []
    prev = json.loads(lines[-1])["hash"] if lines else "0" * 64
    body = {**event, "ts": time.time(), "prev": prev}
    with p.open("a") as f:
        f.write(json.dumps({**body, "hash": _hash(body)}) + "\n")

def verify(p=None):
    prev = "0" * 64
    for line in Path(p or path()).read_text().splitlines():
        row = json.loads(line)
        h = row.pop("hash")
        if row["prev"] != prev or _hash(row) != h:
            return False
        prev = h
    return True
