"""Stretch: web front end, /health, rolling-window success alert. Local use only (no login)."""
import html, json, logging, os, uuid
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from runtime import Agent
from tools import TOOLS
import guards

WINDOW, THRESHOLD = deque(maxlen=20), float(os.getenv("ALERT_THRESHOLD", "0.8"))

def observe(ok):
    WINDOW.append(bool(ok))
    rate = sum(WINDOW) / len(WINDOW)
    alert = len(WINDOW) >= 5 and rate < THRESHOLD
    if alert:
        logging.warning("ALERT: success rate %.2f below %.2f", rate, THRESHOLD)
    return {"success_rate": round(rate, 2), "window": len(WINDOW), "alert": alert}

class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="text/html"):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def page(self, out=""):
        self.send("<h1>Support agent</h1><form method=post><input name=goal size=60>"
                  "<button>Run</button></form><pre>" + html.escape(out) + "</pre>")

    def do_GET(self):
        if self.path == "/health":
            rate = sum(WINDOW) / len(WINDOW) if WINDOW else 1.0
            self.send(json.dumps({"status": "killed" if guards.killed() else "up", "success_rate": rate,
                                  "alert": len(WINDOW) >= 5 and rate < THRESHOLD}), "application/json")
        else:
            self.page()

    def do_POST(self):
        data = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        # The web UI is read-only: no irreversible actions without an operator.
        out = Agent(TOOLS, "readonly").run(data.get("goal", [""])[0][:500], str(uuid.uuid4())[:8])
        observe(out["ok"])
        self.page(out["answer"])

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
