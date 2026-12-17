| Control | Where | Test (tests/test_controls.py) |
|---|---|---|
| Step limit | runtime.py | test_step_limit |
| Loop detection | runtime.py | test_loop_detection |
| Timeout, retry, fallback | guards.py | test_timeout_and_retry |
| No retry of irreversible calls | guards.py | test_no_retry_for_irreversible |
| Confirmation | guards.py | test_confirmation_required |
| Scoped tool permissions | guards.py | test_scoped_permissions |
| Argument validation | guards.py | test_argument_validation |
| Per-tenant budget | budget.py | test_budget_per_tenant |
| Hash-chained audit | audit_chain.py | test_audit_chain_detects_tampering |
| Kill switch | guards.py | test_kill_switch |
| Injection guard | guards.py | test_injection_guard |
| Citation check | guards.py | test_citation_check |
| Duplicate refund block | tools.py | test_no_double_refund |
| Persistent memory | memory.py | test_persistent_memory |
| Planner failure fallback | runtime.py | test_planner_failure_fallback |
| Rolling success alert | server.py | test_rolling_alert |
