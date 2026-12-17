"""Per-tenant spend cap, persisted."""
import json, os
from pathlib import Path

LIMIT_USD = float(os.getenv("TENANT_BUDGET_USD", "1.0"))

class BudgetExceeded(Exception):
    pass

def _file():
    d = Path(os.getenv("STATE_DIR", "state"))
    d.mkdir(parents=True, exist_ok=True)
    return d / "budget.json"

def spent(tenant):
    f = _file()
    return json.loads(f.read_text()).get(tenant, 0.0) if f.exists() else 0.0

def check(tenant):
    if spent(tenant) >= LIMIT_USD:
        raise BudgetExceeded(f"tenant {tenant} reached ${LIMIT_USD}")

def charge(tenant, usd):
    f = _file()
    data = json.loads(f.read_text()) if f.exists() else {}
    data[tenant] = data.get(tenant, 0.0) + usd
    f.write_text(json.dumps(data))
