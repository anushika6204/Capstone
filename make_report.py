import json, re
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import *
from reportlab.graphics.shapes import Drawing, Rect, String, Line

S = getSampleStyleSheet()
story = []
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
P = lambda t, s="BodyText": story.append(Paragraph(t, S[s]))
H = lambda t: P(t, "Heading2")

def table(rows, widths):
    t = Table([[Paragraph(esc(str(c)), S["BodyText"]) for c in r] for r in rows], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0,0), (-1,-1), .5, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP"),
                           ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#dbe7f3"))]))
    story.append(t)

def md(path):
    for block in Path(path).read_text().split("\n\n"):
        b = block.strip()
        if b.startswith("#"):
            P(esc(b.lstrip("# ")), "Heading2" if b.startswith("# ") else "Heading3")
        elif b:
            P(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(b)))

P("Capstone Report: Support-Desk Resolution Agent", "Title")
P("Topic 13: Build and Defend a Complete Agentic System. Name: ____________  GitHub: ____________  Video: ____________")
P("<b>Read first:</b> all results below come from the offline rule-based planner, not a language model. "
  "The Claude planner is implemented but has not been run. Data is synthetic and the cases were written with the code.")
md("docs/proposal.md")
H("Architecture")
d = Drawing(460, 150)
def box(x, y, text):
    d.add(Rect(x, y, 100, 32, fillColor=colors.HexColor("#eef4fa")))
    d.add(String(x+50, y+12, text, textAnchor="middle", fontSize=8))
for x, y, t in [(0,100,"CLI / Web"), (120,100,"Input guard, kill"), (240,100,"Agent loop"), (360,100,"Planner"),
                (240,45,"Guards"), (360,45,"Tools and data"), (0,0,"Memory"), (120,0,"Budget"), (240,0,"Audit, traces")]:
    box(x, y, t)
for l in [(100,116,120,116), (220,116,240,116), (340,116,360,116), (290,100,290,77), (340,61,360,61),
          (240,100,50,32), (250,100,170,32), (340,100,350,38), (350,38,320,32)]:
    d.add(Line(*l))
story.append(d)
H("Implementation")
P("A reason, act, observe loop with four validated tools, persistent per-tenant memory, structured JSON traces and a "
  "workflow gate before refunds. It stops on an answer, step limit, repeated action, kill switch, input guard or planner error.")
H("Evaluation: 32 cases, 3 runs each")
res = {n: json.loads(Path(f"results/{n}.json").read_text()) for n in ("baseline", "agent_v1", "agent_v2")}
rows = [["Metric", "Baseline", "Agent v1", "Agent v2"]]
for label, key in [("Success rate", "success_rate"), ("95% CI (n=32)", "ci95"), ("Run range", "run_range"),
                   ("Mean steps", "mean_steps"), ("p95 seconds", "p95_secs"), ("USD per success (no model calls)", "usd_per_success"),
                   ("Harmful actions (3 runs)", "harmful_actions"), ("Failures (1 run)", "failures"), ("Failed cases", "failed_ids")]:
    rows.append([label] + [res[n][key] if res[n][key] not in ({}, []) else "none" for n in res])
table(rows, [110, 150, 100, 100])
story.append(Spacer(1, 8))
table([["Case type", "v2 success", "Mean steps", "p95 seconds"]] +
      [[t, v["success"], v["mean_steps"], v["p95_secs"]] for t, v in res["agent_v2"]["by_type"].items()], [130, 100, 100, 100])
H("Improvement cycle")
P("Dominant failure in v1: lower-case order ids were not recognised (C04, C05, C11). Single intervention: "
  "case-insensitive id matching. Result: 90.6% to 100%. No case got worse and harmful actions stayed at zero; "
  "p95 latency differences are at the millisecond level. v1 is a deliberately simple version, so this shows the method "
  "rather than a surprising finding. The confidence intervals of v1 and v2 overlap, so the gain is not statistically established.")
H("Safety controls and tests (16 tests passed)")
m = [[c.strip() for c in l.strip("|").split("|")] for l in Path("docs/control_matrix.md").read_text().splitlines() if not l.startswith("|---")]
table(m, [150, 90, 220])
H("Execution evidence")
for f in sorted(Path("traces").glob("*.json")):
    t = json.loads(f.read_text())
    P(esc(f"{f.name}: goal '{t['goal']}'; tools {t['tools'] or 'none'}; stop {t['stop_reason']}. Answer: {t['answer']}"))
P("Audit chain sample (docs/audit_chain_sample.jsonl) verified: True.")
H("Limitations and next steps")
P("No real-model results, token costs or latency yet. Self-written, non-blind cases with substring judging. JSON storage is "
  "not safe under concurrency. A timed-out thread keeps running. The audit chain cannot detect removal of its last lines. "
  "Next: run with Claude, repeat the failure taxonomy, add held-out cases, per-action approval, a database.")
story.append(PageBreak())
md("docs/reflection_300.md")
md("docs/reflection_500.md")
for line in Path("docs/demo_and_defence.md").read_text().splitlines():
    if line.startswith("#"):
        H(esc(line.lstrip("# ")))
    elif line.strip():
        P(re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(line))))
SimpleDocTemplate("Capstone_Report.pdf", title="Capstone Report").build(story)
