# Support-desk resolution agent (Topic 13 capstone)

Python 3.12. The agent needs only the standard library; tests and the report use requirements.txt.

## Setup
    python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Run each task
    python baseline.py                      # Task 1: baseline score
    python main.py "refund order A1003" --confirm        # Task 2
    python evaluate_capstone.py             # Task 3: baseline, agent v1, agent v2
    python -m pytest -q                     # Task 4: control tests
    python server.py                        # Stretch: http://127.0.0.1:8000 and /health
    python make_report.py                   # rebuild the PDF report

## Real model
Without a key, an **offline rule-based planner** runs. It is not an LLM. To use Claude, set
ANTHROPIC_API_KEY, PRICE_IN_PER_MTOK and PRICE_OUT_PER_MTOK (current list prices), and optionally
AGENT_MODEL. This path has not been run yet. Never commit keys.

## Architecture
```mermaid
flowchart LR
  U[User / CLI / Web] --> I[Input guard + kill switch] --> L[Agent loop: runtime.py]
  L <--> P[Planner: offline or Claude]
  L --> G[Guards: scope, args, confirm, timeout] --> T[Tools] --> D[(Orders + policy KB)]
  L <--> M[(Memory)]
  L --> A[(Audit chain + traces)]
  L --> B[Tenant budget]
  L --> C[Citation check] --> U
```
Topics: loop, tools and memory from the agent topics; guards, budget and audit from the enterprise
control topics (11, 12). Check the exact topic numbers against your course notes.

## Limits
Synthetic data; self-written cases; substring judging; single-process JSON storage; no web login;
`--confirm` approves the whole run, not one action.

Proposal, control matrix, reflections and demo script are in docs/. Traces are in traces/.
