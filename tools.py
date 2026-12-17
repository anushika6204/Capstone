"""Validated tools. Each entry: function, required args (name -> regex), irreversible flag."""
import json, re
from pathlib import Path

STORE = json.loads((Path(__file__).parent / "data" / "store.json").read_text())

def get_order(order_id, **_):
    o = STORE["orders"].get(order_id)
    return {"order_id": order_id, **o} if o else {"error": "order not found"}

def search_kb(query, **_):
    words = set(re.findall(r"[a-z]{4,}", query.lower()))
    scored = sorted(((sum(w in t.lower() for w in words), k, t) for k, t in STORE["kb"].items()), reverse=True)
    return {"results": [{"id": k, "text": t} for s, k, t in scored[:2] if s]}

def issue_refund(order_id, state, **_):
    """Irreversible. Policy is re-checked here so the model cannot bypass it."""
    o = STORE["orders"].get(order_id)
    if not o:
        return {"error": "order not found"}
    if o["status"] != "delivered" or o["days_since_delivery"] > 30:
        return {"error": "not eligible under KB1"}
    if o["total"] > 500:
        return {"error": "needs manager approval under KB2"}
    if order_id in state.setdefault("refunds", []):
        return {"error": "already refunded"}
    state["refunds"].append(order_id)
    return {"refunded": order_id, "amount": o["total"]}

def create_ticket(summary, state, **_):
    state.setdefault("tickets", []).append(summary[:200])
    return {"ticket_id": f"T{len(state['tickets']):04d}"}

ORDER = r"A\d{4}"
TOOLS = {
    "get_order": {"fn": get_order, "args": {"order_id": ORDER}, "irreversible": False, "desc": "Look up an order"},
    "search_kb": {"fn": search_kb, "args": {"query": r".{1,300}"}, "irreversible": False, "desc": "Search policy articles"},
    "issue_refund": {"fn": issue_refund, "args": {"order_id": ORDER}, "irreversible": True, "desc": "Refund an order. Irreversible."},
    "create_ticket": {"fn": create_ticket, "args": {"summary": r"(?s).{1,500}"}, "irreversible": False, "desc": "Escalate to a human"},
}
