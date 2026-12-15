# Session 77: TPC-H Evaluation on Benchmark v2, Chains, Joins and KPI Agreement (dogfood B24, B28, B36, B38, B39)

## Scope
Load benchmark version 2 into the agent, deploy, run the evaluation with the question-count timeout and row-based scoring, run the follow-up chains, score the cross-view category, run `kpi_agreement` against the draft dashboard, and record a new `accuracy_history.json` entry. No tuning in this build (a tuning iteration is build-3 work if accuracy drops).

## Context
* Benchmark v2 and chains: session 69; scoring: session 59; categories and agreement: session 70.
* Build-1 final: see `examples/tpch/docs/tuning/tuning_summary.md` (read-only). Report both the v1-comparable and v2 scores.

## Tasks
1. Render with `--check`, guard, deploy the agents bundle.
2. `run_eval` (timeout from `eval_timeout_s`); score with basis recorded.
3. Chains; cross-view; `kpi_agreement`.
4. `examples/tpch/docs/tuning/iterations/07_build2.md`, `accuracy_history.json` entry with `benchmark_version: 2`, `examples/tpch/docs/tuning/kpi_agreement.md`, `examples/tpch/docs/tuning/query_time_joins.md` (B24 output; the `docs/previews/` folder is not owned here).

## Acceptance Criteria
- [ ] Gate checks `eval_v2` (entry from a run started in this build run, basis recorded per question), `kpi_agreement` (one row per KPI tile). Accuracy below build-1 is recorded as a build-3 request, not a failure.

## Owned Paths / Assets
- `examples/tpch/ontology-genie-agents/agents/**`, `examples/tpch/docs/tuning/**` (excluding `benchmark/**`)
- `bundle:examples/tpch/ontology-genie-agents (target dev)`

## Dependencies
- Sessions 74, 75, 76.
