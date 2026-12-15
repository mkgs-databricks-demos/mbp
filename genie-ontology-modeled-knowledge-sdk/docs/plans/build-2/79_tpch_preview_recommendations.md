# Session 79: TPC-H Preview Recommendations (dogfood B27)

## Scope
Follow run kit plan 19 on TPC-H: consolidate `examples/tpch/docs/previews/` into `RECOMMENDATIONS.md` and `README.md`, write `examples/tpch/docs/recommendations/local_mv_backlog.md`, and list one owner request per human item in the session summary.

## Context
* `templates/run/plans/19_preview_recommendations.md` (session 72). Read-only on everything outside the owned paths.

## Tasks
1. Consolidate; every feature dropped from `apply` to `suggest` names its probe result and what to enable.
2. Backlog file (empty table with the header if no local metric views).

## Acceptance Criteria
- [ ] Gate check `preview_report`: every file in `examples/tpch/docs/previews/` is referenced from `RECOMMENDATIONS.md`.

## Owned Paths
- `examples/tpch/docs/previews/README.md`, `examples/tpch/docs/previews/RECOMMENDATIONS.md`, `examples/tpch/docs/recommendations/**`

## Dependencies
- Sessions 72, 77.
