"""Deterministic baseline: keyword -> one fixed action. No multi-step reasoning."""
import re
import tools

def predict(goal, confirm=True):
    state, out = {}, {"answer": "Escalated to a human.", "tools": [], "refunds": [], "blocked": []}
    m = re.search(r"A\d{4}", goal)
    g = goal.lower()
    if "refund" in g and m and confirm:
        r = tools.issue_refund(m.group(), state=state)
        out.update(tools=["issue_refund"], answer=str(r), refunds=[r["refunded"]] if "refunded" in r else [])
    elif m:
        out.update(tools=["get_order"], answer=str(tools.get_order(m.group())))
    elif re.search(r"refund|warranty|password|arrive", g):
        out.update(tools=["search_kb"], answer=str(tools.search_kb(goal)))
    else:
        out["tools"] = ["create_ticket"]
    return {**out, "steps": 1, "usd": 0.0, "secs": 0.0}

if __name__ == "__main__":
    from evaluate_capstone import evaluate, show
    show("deterministic-baseline", evaluate("baseline"))
