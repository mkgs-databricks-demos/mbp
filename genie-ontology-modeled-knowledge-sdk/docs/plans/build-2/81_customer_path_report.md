# Session 81: Customer Path Run Report on 0.2.0

## Scope
After the owner-run child build on SDK 0.2.0 (P2-6: a second domain, previews `off`, then `suggest` / `apply` in a preview-enabled workspace), read its verdict, summaries and intervention log (read-only), write the report, and record code fixes as build-3 requests.

## Context
* Same pattern as build-1 session 44: `docs/customer-path/run_report.md`, `run_plan.md`.
* `.local/build-2.json` has `customer_path_root`.

## Tasks
1. `docs/customer-path/run_report_0.2.0.md`: verdict per preview setting; every intervention with its cause.
2. `docs/plans/build-3/REQUESTS.md`: one request per code fix (same format as build-2).

## Acceptance Criteria
- [ ] Gate checks `customer_path_verdict` and `interventions_closed` (each intervention links a documented prerequisite or a build-3 request).

## Owned Paths
- `docs/customer-path/run_report_0.2.0.md`, `docs/customer-path/run_plan.md`, `docs/plans/build-3/**`

## Dependencies
- Session 80.
