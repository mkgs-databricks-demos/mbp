# Session 11: Benchmark Baseline & Tuning Plan 01 (wave 7)

**Date:** 2026-12-22
**Run ID:** 781914527918389
**Branch:** genie-build-bakehouse3 at 41fab5a
**SDK:** genie_ontology_modeled_knowledge_sdk 0.2.3 (wheel from volume)
**Skill source:** workspace fallback (ontology-tuning/SKILL.md from SDK checkout)

## Results

| Metric | Value |
|---|---|
| Tuning accuracy | 58.8% (67/114) |
| Holdout accuracy | 70.7% (29/41) |
| Overall accuracy | 61.9% (96/155) |
| Cross-view tuning | 46.7% (21/45) |
| Cross-view holdout | 62.5% (5/8) |
| Follow-up chains | 0.0% (0/8 chains), 33.3% (8/24 turns) |
| Unit mismatch | 1 |
| Needs review | 0 |
| Benchmark version | 7 |
| Execution mode | chat |

## Row basis

| Basis | Count |
|---|---|
| eval (native rows) | 0 |
| rerun (warehouse re-execution) | 150 |
| none (no rows) | 5 |

All 150 SQL-generating results were re-scored from the warehouse (warehouse_id 24087b85239cacac).

## Benchmark

163 questions (147 v6, 16 v7). 155 loaded as benchmarks (8 follow-up chains run separately).
Splits: 122 tuning, 41 holdout (HOLDOUT_SHARE 0.2, deterministic by id hash).
6 questions tagged benchmark_defect (b-058, b-059, b-069, b-070, b-071, b-072); 3 in tuning split (b-069, b-070, b-072).
defect_review_due: false (3/122 = 2.5%, below 5% threshold).
frozen_changes: [] (no benchmark files edited).

## Deploy

Bundle ontology-genie-agents deployed to dev (deployment 159535215550143 version 3).
Genie space: 01f1fd09fe151831b3c5692dc3371949 (updated with 155 benchmarks).
Dashboard: 01f1fd0deb251ffa99619cd986bcca00 (unchanged).
Deploy guard: [] (no problems).
bundle validate --strict: passed (before and after deploy).

## Evaluation

Eval run: 01f1fdbcbbfa1f639a5e08e712206190 (Chat mode, 155 questions).
Duration: ~26 minutes (started 04:04:07 UTC, all results collected).
8 follow-up chains run via run_chains with params=docs/registration/resolved_target.json.

## Tuning Plan 01

47 tuning-split failures triaged:
- Join issue: 23 (cross-view questions failing, ladder step 7)
- Synonym gap: 10 (ladder step 1-2)
- Ambiguity: 6 (ladder step 1)
- Missing measure: 4 (ladder step 6)
- Benchmark defect: 2 (not tuned)
- Filter / edge: 1 (ladder step 5)
- Unit / format: 1 (ladder step 4)

No holdout questions cited in the plan. MV-first: all planned actions are metric view layer (steps 1-7).

## Files changed

- docs/tuning/splits.json (updated from v6 to v7, 163 questions)
- docs/tuning/accuracy_history.json (created, 1 baseline entry)
- docs/tuning/iterations/00_baseline.md (created)
- docs/tuning/tuning_plan_01.md (created)
- ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json (155 benchmarks added)

## Requests

Session 10b requested (carried from earlier run): consider per-customer measures (b-055) and Supplier Size / Has Supplier Record dimensions (b-056, b-057) on the sales view during tuning. These are addressed in tuning_plan_01.md under the sales view actions.

## Checks

| Check | Result | Detail |
|---|---|---|
| branch_check | pass | genie-build-bakehouse3 at 41fab5a |
| bundle_validate_strict | pass | Validation OK before and after deploy |
| deploy_guard | pass | [] (no destructive or rename actions) |
| validate_space (source) | pass | [] |
| validate_space (rendered) | pass | [] |
| render_check | pass | rc 0, 3 identifiers resolve |
| frozen_changes | pass | [] (no benchmark files edited) |
| defect_review_due | pass | false (2.5% < 5%) |
| baseline_results | pass | accuracy_history.json has baseline entry from eval started 2026-12-22T04:04:07+00:00 |
| tuning_plan_01 | pass | classifies every failed tuning-split question, cites no holdout question |
