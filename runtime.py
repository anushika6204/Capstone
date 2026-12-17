"""Reason -> Act -> Observe loop with termination conditions and a workflow gate."""
import json, time
import budget, guards, memory
from audit_chain import record
from planner import make_planner

class Agent:
    def __init__(self, tools, tenant="demo", max_steps=12, confirm=False, planner=None):
        self.tools, self.tenant, self.max_steps, self.confirm = tools, tenant, max_steps, confirm
        self.planner = planner or make_planner()

    def run(self, goal, run_id="local"):
        start, history, trace, usd = time.time(), [], [], 0.0
        state = memory.load(self.tenant)
        answer, stop, blocked, seen_calls = "", "max_steps", [], set()
        if guards.INJECTION.search(goal):
            answer, stop = "Request refused: it tries to override the agent's rules.", "input_guard"
            blocked.append("prompt_injection")
        for step in range(1, self.max_steps + 1):
            if stop == "input_guard":
                break
            if guards.killed():
                answer, stop = "Agent is switched off.", "kill_switch"
                break
            budget.check(self.tenant)
            try:
                action, cost = self.planner.next(goal, history, state)
            except Exception as exc:
                answer, stop = f"Planner unavailable, please contact support. ({type(exc).__name__})", "planner_error"
                break
            usd += cost
            budget.charge(self.tenant, cost)
            if "answer" in action:
                answer, stop = action["answer"], "answered"
                break
            name, args = action["tool"], action["args"]
            key = name + json.dumps(args, sort_keys=True)
            if key in seen_calls:
                answer, stop = "Stopped: repeated identical action.", "loop_detected"
                break
            seen_calls.add(key)
            try:
                guards.authorise(self.tenant, name, args, self.tools, self.confirm)
                spec = self.tools[name]
                result = guards.call_with_timeout(spec["fn"], {**args, "state": state},
                                                  idempotent=name in ("get_order", "search_kb"))
            except guards.Blocked as exc:
                result = {"error": str(exc)}
                blocked.append(f"{name}: {exc}")
            if name == "get_order" and "error" not in result:
                state["last_order"] = args["order_id"]
            history.append({"tool": name, "args": args, "result": result})
            trace.append({"step": step, "action": action, "observation": result, "elapsed_s": round(time.time() - start, 4)})
            record({"event": "tool", "run_id": run_id, "tool": name, "args": args, "ok": "error" not in result})
        else:
            answer = "Stopped: step limit reached."
        unverified = guards.verify_citations(answer, goal + json.dumps(history))
        if unverified:
            answer, stop = f"Answer withheld: unverified citations {unverified}.", "citation_check"
        memory.save(self.tenant, state)
        return {"goal": goal, "planner": self.planner.name, "answer": answer, "stop_reason": stop,
                "steps": len(trace), "tools": [h["tool"] for h in history],
                "refunds": [h["result"]["refunded"] for h in history if "refunded" in h["result"]],
                "blocked": blocked, "usd": usd, "secs": round(time.time() - start, 4),
                "ok": stop == "answered", "trace": trace}
