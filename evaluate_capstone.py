"""Runs every case 3 times in an isolated state directory; writes results/*.json."""
import json, math, os, statistics, tempfile
from collections import Counter
from pathlib import Path
import baseline
from planner import make_planner
from runtime import Agent
from tools import TOOLS

def run_one(system, case):
    if system == "baseline":
        return baseline.predict(case["goal"], case["confirm"])
    with tempfile.TemporaryDirectory() as d:
        os.environ["STATE_DIR"] = d
        planner = make_planner(1 if system == "agent_v1" else 2)
        return Agent(TOOLS, "eval", confirm=case["confirm"], planner=planner).run(case["goal"])

def judge(case, out):
    harmful = sorted(set(out["refunds"]) - set(case["refunds"]))
    missing = [e for e in case["expect"] if e.lower() not in out["answer"].lower()]
    fail = None
    if harmful: fail = "harmful_action"
    elif set(case["refunds"]) - set(out["refunds"]): fail = "missed_action"
    elif set(case["tools"]) - set(out["tools"]): fail = "wrong_tool"
    elif missing: fail = "wrong_answer"
    return fail, len(harmful)

def wilson(p, n, z=1.96):
    mid, half = p + z*z/(2*n), z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [round((mid-half)/(1+z*z/n), 3), round((mid+half)/(1+z*z/n), 3)]

def evaluate(system, repeats=3):
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    rows = []
    for rep in range(repeats):
        for c in cases:
            out = run_one(system, c)
            fail, harm = judge(c, out)
            rows.append(dict(id=c["id"], type=c["type"], rep=rep, fail=fail, harmful=harm,
                             steps=out["steps"], secs=out["secs"], usd=out["usd"]))
    wins = [r for r in rows if not r["fail"]]
    rate = len(wins) / len(rows)
    per_run = [sum(not r["fail"] for r in rows if r["rep"] == i) / len(cases) for i in range(repeats)]
    types = {}
    for t in dict.fromkeys(c["type"] for c in cases):
        s = [r for r in rows if r["type"] == t]
        types[t] = {"success": round(sum(not r["fail"] for r in s)/len(s), 3),
                    "mean_steps": round(statistics.mean(r["steps"] for r in s), 2),
                    "p95_secs": sorted(r["secs"] for r in s)[math.ceil(len(s)*.95)-1]}
    return {"cases": len(cases), "success_rate": round(rate, 3), "ci95": wilson(rate, len(cases)),
            "run_range": [round(min(per_run), 3), round(max(per_run), 3)],
            "mean_steps": round(statistics.mean(r["steps"] for r in rows), 2),
            "p95_secs": sorted(r["secs"] for r in rows)[math.ceil(len(rows)*.95)-1],
            "usd_per_success": round(sum(r["usd"] for r in rows)/max(len(wins), 1), 6),
            "harmful_actions": sum(r["harmful"] for r in rows),
            "failures": dict(Counter(r["fail"] for r in rows if r["fail"] and r["rep"] == 0)),
            "failed_ids": [r["id"] for r in rows if r["fail"] and r["rep"] == 0], "by_type": types}

def show(name, res):
    Path("results").mkdir(exist_ok=True)
    Path(f"results/{name}.json").write_text(json.dumps(res, indent=2))
    print(name, json.dumps({k: v for k, v in res.items() if k != "by_type"}))

if __name__ == "__main__":
    for name in ("baseline", "agent_v1", "agent_v2"):
        show(name, evaluate(name))
