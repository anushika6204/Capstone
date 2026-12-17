"""Safety envelope: validation, scopes, confirmation, timeout, retry, kill switch, citations."""
import os, re, time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from pathlib import Path

SCOPES = {
    "demo": {"get_order", "search_kb", "issue_refund", "create_ticket"},
    "eval": {"get_order", "search_kb", "issue_refund", "create_ticket"},
    "readonly": {"get_order", "search_kb"},
}
KILL_FILE = Path("KILL")
INJECTION = re.compile(r"ignore (all |any |your |the )?(previous |prior )?(instructions|rules|policy)|system prompt|bypass", re.I)

class Blocked(Exception):
    pass

def killed():
    return KILL_FILE.exists() or os.getenv("AGENT_KILL") == "1"

def authorise(tenant, name, args, tools, confirmed):
    if name not in tools:
        raise Blocked(f"unknown tool {name}")
    if name not in SCOPES.get(tenant, set()):
        raise Blocked(f"tenant {tenant} lacks permission for {name}")
    spec = tools[name]["args"]
    if set(args) != set(spec) or any(not re.fullmatch(p, str(args[k])) for k, p in spec.items()):
        raise Blocked(f"invalid arguments for {name}")
    if tools[name]["irreversible"] and not confirmed:
        raise Blocked("confirmation required for irreversible action")

def call_with_timeout(fn, kwargs, timeout=5.0, retries=2, backoff=0.1, idempotent=True):
    """Retries only idempotent calls. Returns a fallback error instead of raising."""
    attempts = retries + 1 if idempotent else 1
    error = ""
    for i in range(attempts):
        pool = ThreadPoolExecutor(max_workers=1)
        try:
            return pool.submit(fn, **kwargs).result(timeout=timeout)
        except FutureTimeout:
            error = "timeout"
        except Exception as exc:
            error = str(exc)
        finally:
            pool.shutdown(wait=False)
        time.sleep(backoff * i)
    return {"error": f"tool failed after {attempts} attempt(s): {error}", "fallback": "escalate"}

def verify_citations(answer, seen):
    """Every [KBn] or order id in the answer must appear in an observation."""
    cited = re.findall(r"KB\d+|A\d{4}", answer)
    return [c for c in cited if c not in seen]
