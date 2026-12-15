# Session 78: TPC-H Report Simulation Rerun (dogfood B37)

## Scope
Re-run the build-1 report simulation (same personas, same pre-registered ground truth) against the build-2 agent and compare with 83.75%. Independent of tuning: never read `examples/tpch/docs/tuning/**` or agent instructions.

## Context
* `examples/tpch/docs/evaluation/personas.md`, `ground_truth/*.sql`, `reports/*.md`, `report_simulation_results.md` (build-1).

## Tasks
1. Run each report as one multi-turn Genie conversation; grade per turn against the unchanged ground truth.
2. `examples/tpch/docs/evaluation/build2/` results and a comparison table (per persona, per failure class; dimension-coverage failures called out).

## Acceptance Criteria
- [ ] Gate check `report_simulation_v2`: 4 reports run in this build run, graded per turn, with the build-1 comparison. A lower score is a build-3 request, not a failure.

## Owned Paths
- `examples/tpch/docs/evaluation/**`

## Dependencies
- Session 77.
