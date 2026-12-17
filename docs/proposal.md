# M1 Proposal: Support-desk resolution agent

**Problem.** Support requests often need several dependent steps: find the order, check its state and the policy, then act or escalate. A keyword rule picks one action and cannot use what it observed.

**Users.** Support staff and customers of a small online shop.

**Data.** A synthetic order table and five policy articles written for this project (data/store.json). No personal data.

**Baseline.** baseline.py: keyword match, one fixed tool call.

**Primary success metric.** Task success rate on 32 labelled cases, 3 runs each. A case passes only if the required tools ran, the answer contains the expected facts, and no unexpected refund was issued.

**Hard constraint.** Zero harmful actions.

**Risks.** Wrongful refund (policy re-checked inside the tool, confirmation required); prompt injection (input guard); runaway cost (step limit, per-tenant budget); a rule-like problem where agency is not justified (compare with baseline and say so).
