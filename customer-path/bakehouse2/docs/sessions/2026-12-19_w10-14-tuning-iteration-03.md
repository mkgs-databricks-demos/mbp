# 2026-12-19 w10-14 Tuning Iteration 03 (MV-First) (bakehouse_retail_sales) - PASS

Session 14, wave 10, mode edit (allow_execute, allow_deploy), run 557758343291315 (job 666197277893038, task `w10_session`). Single pass (continuation 0).

## Skill source

The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` returned "skill file not found"; I followed `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. The UC id of `ontology_tuning` did not load either; I used the workspace fallback `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md`.

## Branch

`genie-build-bakehouse2` (checked read-only at session start).

## Work

### Metric view changes (tuning plan 03, ladder step 1)

* `mv_bakehouse_retail_sales_sales`: Supplier Ingredient comment updated with filter guidance ("filter Has Supplier Record = 'Yes' to exclude stores with no supplier on file"); Payment Method Mix (Value) comment adds "and Gross Sales Revenue All Payment Methods" as usual companion; Product Sales Mix (Revenue) adds "and Gross Sales Revenue All Products"; Product Sales Mix (Units) adds "and Units Sold and Units Sold All Products".
* `mv_bakehouse_retail_sales_supplier_coverage`: Supplier Coverage comment adds "Usually reported next to Franchise Count".

### Agent changes (tuning plan 03, ladder step 9)

* Two text instructions added to `bakehouse_retail_sales_agent`:
  1. Cross-view CTE join pattern: "When a question asks for metrics that live in different metric views, compute each in its own CTE … then join the CTEs on that dimension and return every metric."
  2. Top-N ORDER BY + LIMIT: "For 'top N', 'which N' or 'the most' questions, ORDER BY the measure DESC and LIMIT N; do not use RANK, DENSE_RANK or other window functions."
  Both have exhaustion records (steps 1-8) in tuning_plan_03.md.

### Validate, deploy, register

* `mv_yaml validate`: 0 errors, 0 warnings.
* `bundle validate --strict --target dev` (ontology-metric-views): Validation OK.
* `bundle validate --strict --target dev` (ontology-genie-agents): Validation OK.
* `deploy_guard` (ontology-metric-views): [] (job update, schema skip).
* `deploy_guard` (ontology-genie-agents): [] (genie_spaces update, dashboard skip).
* `bundle deploy --target dev` (ontology-metric-views): 0 changed (source-linked).
* `bundle deploy --target dev` (ontology-genie-agents): 1 changed (genie_spaces.bakehouse_retail_sales_agent updated).
* `bundle run register_metric_views --target dev`: job 435492760445664, run 184794977965524 SUCCESS (21:25:52Z-21:28:06Z), smoke and cardinality tests pass.

### Evaluation

* Eval run `01f1fbf32a9b17a6b2ed79e54ea83ac2` (started 21:28:43Z, DONE 21:57:42Z, 134 questions) on space `01f1fbd4a723131597ab3ba313b0fddd`, warehouse `24087b85239cacac`. Row basis: eval 0, rerun 134, none 0. Unit mismatches 0, needs review 0.
* `run_chains`: 8 chains, 24 turns, 0 correct. Expected_sql tokens still not rendered (`PARSE_SYNTAX_ERROR` at `$`): benchmark infrastructure issue, owner request carried forward.

## Results

| Split | Baseline | Iter 01 | Iter 02 | Iter 03 | Delta 02->03 |
|---|---|---|---|---|---|
| Tuning | 70/101 (69.3%) | 78/101 (77.2%) | 81/101 (80.2%) | 89/101 (88.1%) | +8 (+7.9pp) |
| Holdout | 24/33 (72.7%) | 28/33 (84.8%) | 27/33 (81.8%) | 28/33 (84.8%) | +1 (+3.0pp) |
| Cross-view tuning | 23/45 | 29/45 | 31/45 (68.9%) | 38/45 (84.4%) | +7 |
| Cross-view holdout | 4/9 | 6/9 | 5/9 (55.6%) | 6/9 (66.7%) | +1 |

Fixed (13): x-016, x-025, x-042, x-015, x-014, x-038 (cross-view join), x-008, x-039, b-023, x-048 (top-N), b-013 (ratio comment), x-020, x-046 (supplier ingredient).
Regressed (5): b-024, x-004, x-018 (new regressions from CTE-join instruction), x-040, x-047 (re-regressed; were fixed in iter 02).
Still failing (from plan 03 targets): a-008, b-014, b-015, b-054, x-037, x-050, x-054.

Asymptote: not reached (3 plans applied; window [2.97, 7.92] pp, each must be < 1.0; holdout gap 0.0pp).

## Tuning plan 04

`docs/tuning/tuning_plan_04.md`, 12 failures in 4 groups:
* Cross-view regressions from CTE-join instruction (5): step 1 comment refinement; b-024, x-004, x-018, x-040, x-047.
* Still-failing cross-view from plan 03 (3): step 1, then 5; x-037, x-050, x-054.
* Still-failing top-N (1): step 1; a-008.
* Ratio reporting columns still failing (3): step 1 refinement, then benchmark_defect review; b-014, b-015, b-054.

Session 15 (or the next tuning session) applies plan 04.

## Checks

| Check | Result |
|---|---|
| branch check | pass |
| mv_yaml validate | pass (0/0) |
| bundle validate --strict (ontology-metric-views) | pass |
| bundle validate --strict (ontology-genie-agents) | pass |
| deploy_guard (ontology-metric-views) | pass ([]) |
| deploy_guard (ontology-genie-agents) | pass ([]) |
| register_metric_views | pass (run 184794977965524 SUCCESS, after the YAML change) |
| iteration_03 | pass (eval 21:28:43Z-21:57:42Z, after build run start; history entry 3 appended) |
| next_plan | pass (tuning_plan_04.md, 12 failures in 4 groups; asymptote not reached) |
| mv_first | pass (5 step-1 comments applied before 2 step-9 agent instructions; both instructions have exhaustion records) |
| benchmark_frozen | pass (frozen_changes []) |

## Requests

* To owner, normal: UC skills `genie_build_session_runner` and `ontology_tuning` do not load by UC id for the build identity (carried forward from session 13).
* To owner, normal: follow-up chain expected_sql is not rendered (`${target_catalog}` tokens), so chains always score 0 (carried forward).
* To owner, normal: review b-014, b-015, b-054 expectations (denominator columns the question does not ask for) if plan 04 step 1 does not fix them.
* To owner, normal: 5 regressions (b-024, x-004, x-018, x-040, x-047) introduced by the CTE-join instruction; net gain is strongly positive (+8), but plan 04 should address them before the next iteration.

## Files modified

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
* `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`
* `docs/tuning/tuning_plan_03.md` (marked applied with outcomes)
* `docs/tuning/accuracy_history.json` (iteration 03 entry)
* `docs/tuning/iterations/03.md` (new)
* `docs/tuning/tuning_plan_04.md` (new)
* This summary and `.build-status/557758343291315/14.json`

## Assets

* `bundle:ontology-metric-views (dev target)` deployed (source-linked, 0 resource changes); 3 metric views re-registered (job 435492760445664, run 184794977965524).
* `bundle:ontology-genie-agents (dev target)` deployed; genie_spaces.bakehouse_retail_sales_agent updated (2 new instructions).
* Genie eval run `01f1fbf32a9b17a6b2ed79e54ea83ac2` on space `01f1fbd4a723131597ab3ba313b0fddd`.
