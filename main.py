"""Capstone entry point: python main.py "refund order A1003" --confirm"""
import argparse, json, uuid
from pathlib import Path
from runtime import Agent
from tools import TOOLS
from planner import make_planner
from audit_chain import record
from budget import BudgetExceeded

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("goal")
    ap.add_argument("--tenant", default="demo")
    ap.add_argument("--max-steps", type=int, default=12)
    ap.add_argument("--confirm", action="store_true", help="approve irreversible actions")
    ap.add_argument("--planner-version", type=int, default=2)
    a = ap.parse_args()
    run_id = str(uuid.uuid4())[:8]
    record({"event": "run_start", "run_id": run_id, "goal": a.goal})
    try:
        result = Agent(TOOLS, a.tenant, a.max_steps, a.confirm, make_planner(a.planner_version)).run(a.goal, run_id)
    except BudgetExceeded as exc:
        record({"event": "budget_stop", "run_id": run_id, "detail": str(exc)})
        raise SystemExit(f"stopped: {exc}")
    record({"event": "run_end", "run_id": run_id, "steps": result["steps"], "ok": result["ok"]})
    Path("traces").mkdir(exist_ok=True)
    Path(f"traces/{run_id}.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({k: v for k, v in result.items() if k != "trace"}, indent=2))

if __name__ == "__main__":
    main()
