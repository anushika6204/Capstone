"""Persistent per-tenant memory: refunds, tickets, last order discussed."""
import json, os
from pathlib import Path

def _file(tenant):
    d = Path(os.getenv("STATE_DIR", "state"))
    d.mkdir(parents=True, exist_ok=True)
    return d / f"memory_{tenant}.json"

def load(tenant):
    f = _file(tenant)
    return json.loads(f.read_text()) if f.exists() else {}

def save(tenant, state):
    _file(tenant).write_text(json.dumps(state))
