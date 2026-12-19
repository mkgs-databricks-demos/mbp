# 2026-12-19 w9-13 Tuning Iteration 02 (MV-First) (bakehouse_retail_sales) - PASS

Session 13, wave 9, mode edit (allow_execute, allow_deploy), run 557758343291315 (job 666197277893038, task `w9_continue_session`). Two passes: continuation 0 (YAML edits, deploy, registration, eval start) and continuation 1 (eval collection, chains, history, iteration file, next plan).

## Skill source

The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` returned "skill file not found"; I followed `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. The UC id of `ontology_tuning` did not load either; I used the workspace fallback `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md`.

## Branch

`genie-build-bakehouse2` at `c2fd130` (checked read-only in pass 0).

## Work

### Metric view changes (tuning plan 02, ladder steps 1, 2, 6)

* `mv_bakehouse_retail_sales_sales`: new dimension Supplier Ingredient (step 6, via the snowflake supplier join); synonyms `calendar year`, `annual` on Transaction Year and share synonyms on the mix measures (step 2); view comment (supplier dimensions live here; top N = ORDER BY + LIMIT, no RANK), Transaction Year default comment, mix measure comments (NEVER multiply by 100; select directly; usual companion columns) (step 1).
* `mv_bakehouse_retail_sales_customer_activity`: synonyms `customer transactions`, `number of customer transactions` (step 2); view comment (sales metrics live in the sales view; top N rule) (step 1).
* `mv_bakehouse_retail_sales_supplier_coverage`: synonyms `franchise network size`, `stores in the franchise network` on Franchise Count (step 2); view comment (no sales here; take revenue, units and Store Count from the sales view) and Franchise Count vs Store Count comment (step 1).
* No agent, glossary or UC Pages change; ontology-genie-agents was not redeployed.

### Validate, deploy, register

* `mv_yaml validate`: 0 errors, 0 warnings (re-run in pass 1: same). Manifest unchanged.
* `bundle validate --strict --target dev` (ontology-metric-views): pass (re-run in pass 1: Validation OK).
* `deploy_guard`: [] (job update, schema skip).
* `bundle deploy --target dev`: 1 changed.
* `bundle run register_metric_views --target dev`: job 435492760445664, run 755888709514181 SUCCESS (20:04:44Z-20:06:52Z), smoke and cardinality tests pass.

### Evaluation

* The first eval run `01f1fbe7e16919aebf05f5484f253b9d` (20:07:56Z) ended `EVALUATION_TIMEOUT` on the Genie side. The scored run is `01f1fbeae8251476b162304d3c043e74` (created 20:29:36Z, `DONE`, 134 questions), after the registration run and after the build run started. Pass 1 collected its results with the SDK's own per-result mapping (`_eval_result`) and warehouse rerun on `24087b85239cacac`, as `run_eval` does.
* `run_chains`: 8 chains, 24 turns, 0 correct. Every expected_sql fails with `PARSE_SYNTAX_ERROR` at `$` (unrendered `${target_catalog}` tokens): benchmark infrastructure issue, owner request carried forward.

## Results

| Split | Baseline | Iter 01 | Iter 02 | Delta 01->02 |
|---|---|---|---|---|
| Tuning | 70/101 (69.3%) | 78/101 (77.2%) | 81/101 (80.2%) | +3 (+3.0pp) |
| Holdout | 24/33 (72.7%) | 28/33 (84.8%) | 27/33 (81.8%) | -1 (-3.0pp) |
| Cross-view tuning | 23/45 | 29/45 | 31/45 (68.9%) | +2 |
| Cross-view holdout | 4/9 | 6/9 | 5/9 (55.6%) | -1 |

Row basis: eval 0, rerun 134, none 0. Unit mismatches 0, needs review 0.
Fixed: b-012, b-022, x-005, x-035, x-040, x-047. Regressed: b-054, x-038, x-050. Still failing: 17.
Asymptote: not reached (2 plans applied, needs 3); last deltas [7.92, 2.97] pp; holdout gap 3.03pp (above the 2.0pp tolerance).

## Tuning plan 03

`docs/tuning/tuning_plan_03.md`, 20 failures in 4 groups:
* Two metrics from two views (9): step 9 instruction, with an exhaustion record (steps 1-8 tried or not applicable).
* Top N with RANK (5): step 9 instruction, with an exhaustion record (step 1 had no effect in iteration 02).
* Ratio answers without reporting columns (4): step 1 comments (the pattern fixed b-012); flagged to the owner as possible benchmark_defect candidates if step 1 fails.
* Supplier ingredient breakdowns (2): step 1 comment, then 5.

Session 14 applies plan 03. Agent changes need `geniespace render --check`, a deploy guard and a redeploy of ontology-genie-agents.

## Checks

| Check | Result |
|---|---|
| branch check | pass |
| mv_yaml validate | pass (0/0) |
| bundle validate --strict (ontology-metric-views) | pass |
| deploy_guard (ontology-metric-views) | pass ([]) |
| register_metric_views | pass (run 755888709514181 SUCCESS, after the YAML change) |
| iteration_02 | pass (eval 20:29:36Z, after the build run start; history entry 2 appended) |
| next_plan | pass (tuning_plan_03.md) |
| mv_first | pass (no agent change; plan 03 agent actions carry exhaustion records) |
| benchmark_frozen | pass (frozen_changes [] on two fresh loads; no benchmark file changed. A first comparison against the in-memory set showed every id because `assign_splits` sets `split` in memory; not a file change) |
| bundle validate (ontology-genie-agents) | skipped (not changed) |

## Requests

* To owner, normal: UC skills `genie_build_session_runner` and `ontology_tuning` do not load by UC id for the build identity.
* To owner, normal: follow-up chain expected_sql is not rendered (`${target_catalog}` tokens), so chains always score 0.
* To owner, normal: review b-013, b-014, b-015, b-054 expectations (denominator columns the question does not ask for) if plan 03 step 1 does not fix them.

## Files modified

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
* `docs/tuning/tuning_plan_02.md` (marked applied with outcomes)
* `docs/tuning/accuracy_history.json` (iteration 02 entry)
* `docs/tuning/iterations/02.md` (new)
* `docs/tuning/tuning_plan_03.md` (new)
* This summary and `.build-status/557758343291315/13.json`

## Assets

* `bundle:ontology-metric-views (dev target)` redeployed; 3 metric views re-registered (job 435492760445664, run 755888709514181).
* Genie eval runs `01f1fbe7e16919aebf05f5484f253b9d` (timeout) and `01f1fbeae8251476b162304d3c043e74` (scored) on space `01f1fbd4a723131597ab3ba313b0fddd`.
