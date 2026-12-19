# 2026-12-19 w8-12 Tuning Iteration 01 (MV-First) (bakehouse_retail_sales) - PASS

Session 12, wave 8, mode edit (allow_execute, allow_deploy), run 557758343291315 (job 666197277893038, task `w8_session`), continuation 0.

## Skill source

The UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` returned "skill file not found"; I followed `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. The tuning skill loaded from `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` (workspace-folder fallback).

## Branch

Git folder `mbp-bakehouse2` (Repos API, read-only): `genie-build-bakehouse2`, same as `wave_7_sync.json`.

## Work

* SDK 0.2.1 wheel installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.1/`.
* **Tuning plan 01 applied** — 31 tuning-split failures across 3 categories (join issue 13, synonym gap 12, filter/edge 6).

### Metric view changes (ladder steps 1, 2, 5, 6, 7)

**mv_bakehouse_retail_sales_sales:**
* Step 7 (join): snowflake join `franchise -> supplier` via `sales_franchises.supplierID = sales_suppliers.supplierID` (LEFT OUTER; 21/48 franchises have no supplier record).
* Step 7 (dimensions): `Supplier Size`, `Supplier Continent`, `Has Supplier Record` — all via snowflake join path `franchise.supplier.*`.
* Step 6 (measures): `Unique Customers` (COUNT DISTINCT customerID), `Transactions per Customer`, `Units per Customer` — customer activity measures accessible from the sales view.
* Step 2 (synonyms): `quarter`, `quarter start date`, `quarterly` on `Transaction Quarter`; `quarter label` on `Transaction Quarter Label`.
* Step 1 (comments): exact filter values on `Franchise Country` ("= 'US'; never ILIKE '%US%' which also matches Australia"), `Franchise Size` ("= 'XL'; never ILIKE '%XL%' which also matches XXL"), mix measures ("do not multiply by 100").

**mv_bakehouse_retail_sales_customer_activity:**
* Step 7 (join): `source.franchiseID = franchise.franchiseID` to `sales_franchises` (orphan_rate 0.0).
* Step 7 (dimensions): `Franchise Name`, `Franchise City`, `Franchise Country`, `Franchise Size` — store attributes at transaction grain.
* Step 2 (synonyms): `quarter`, `quarter start date`, `quarterly` on `Transaction Quarter`; `visits per customer`, `average visits per customer` on `Purchase Frequency`.
* Step 1 (comments): exact values on `Customer Country`, `Franchise Country`, `Franchise Size`.

### Validation

* `mv_yaml validate`: 0 errors, 0 warnings.
* `manifest build`: manifest unchanged (3 entries).
* `bundle validate --strict --target dev` (ontology-metric-views): pass.
* Deploy guard (`setup_project.deploy_guard`): 0 problems (job update, schema skip).

### Deploy and registration

* `bundle deploy --target dev` (ontology-metric-views): 0 created, 1 changed, 0 deleted, 2 unchanged. Deployed 19:14:45Z.
* `bundle run register_metric_views --target dev`: run 88538170308219, SUCCESS at 19:17:12Z. 3 MVs registered, 3/3 smoke test, 3/3 cardinality test.
* No agent changes this iteration → no ontology-genie-agents redeploy needed.

### Evaluation

* `benchmark.run_eval` (eval run `01f1fbe0e23a13b5b9e7d1f113c19b6a`, started 2026-12-19T19:17:51+00:00, after build run start 17:45:28Z and after MV registration 19:17:12Z). 134 results, all via `rerun` row basis (warehouse `24087b85239cacac`).
* Follow-up chains: `run_chains` → 8 chains (24 turns), 0/8 chains correct, 0/24 turns correct (unchanged from baseline; all chains fail because expected_sql uses unresolved `${target_catalog}` tokens — benchmark infrastructure issue, not agent).

## Iteration 01 results

| Split | Baseline | Iter 01 | Delta |
|---|---|---|---|
| Tuning | 70/101 (69.3%) | 78/101 (77.2%) | +8 (+7.9pp) |
| Holdout | 24/33 (72.7%) | 28/33 (84.8%) | +4 (+12.1pp) |
| Cross-view (all) | 27/54 (50.0%) | 35/54 (64.8%) | +8 (+14.8pp) |
| Cross-view (tuning) | 23/45 (51.1%) | 29/45 (64.4%) | +6 (+13.3pp) |
| Cross-view (holdout) | 4/9 (44.4%) | 6/9 (66.7%) | +2 (+22.2pp) |

Unit mismatches: 0. Needs review: 0. SQL generated: 134/134. SQL succeeded: 134/134.
Row basis: eval 0, rerun 134, none 0 (all results scored from warehouse rerun).

### Remaining tuning failures (23)

| Category | Count | First ladder step |
|---|---|---|
| Cross-view: new join result mismatch | 8 | 1, 5 |
| RANK instead of LIMIT | 5 | 1 (comment) |
| Cross-view: still one view | 3 | 2 (synonyms) |
| Mix multiply by 100 | 2 | 1, 4 |
| Column mismatch | 2 | 2, 1 |
| Dimension choice | 1 | 2 |
| Cross-view: explicit join | 2 | 1 |

No benchmark defects tagged. `defect_review_due`: false. `frozen_changes` (file vs file): [].
Asymptote: not reached (1 plan applied, 3 required).

## Tuning plan 02

Written to `docs/tuning/tuning_plan_02.md`. Key actions for iteration 02:
* Strengthen mix measure comments ("NEVER multiply by 100").
* Add synonym `calendar year` on `Transaction Year`.
* Add `Supplier Ingredient` dimension to sales view (snowflake join path) for x-020, x-046.
* Add synonym `customer transactions` on `Customer Transaction Count`.
* Investigate RANK vs LIMIT pattern across 5 questions.

## Checks

| Check | Result |
|---|---|
| branch check | pass |
| mv_yaml validate | pass (0 errors, 0 warnings) |
| bundle validate --strict --target dev (ontology-metric-views) | pass |
| deploy_guard (ontology-metric-views) | pass (0 problems) |
| register_metric_views | pass (run 88538170308219 SUCCESS) |
| iteration_01 | pass (eval started after build run started) |
| next_plan | pass (tuning_plan_02.md written) |
| mv_first | pass (all changes are ladder steps 1-7, no agent changes) |
| benchmark_frozen | pass (frozen_changes []) |

## Requests

* To owner, normal: the UC skill `genie_build_session_runner` still does not load by its UC id for the build identity.
* To owner, normal: follow-up chain expected_sql uses `${target_catalog}.${target_schema}` tokens which are not resolved at evaluation time, so all chains score 0 (benchmark infrastructure issue).

## Files modified

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml` (edited: snowflake join, dims, measures, synonyms, comments)
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml` (edited: franchise join, dims, synonyms, comments)
* `docs/tuning/tuning_plan_01.md` (marked applied)
* `docs/tuning/accuracy_history.json` (iteration 01 entry appended)
* `docs/tuning/iterations/01.md` (new)
* `docs/tuning/tuning_plan_02.md` (new)
* This summary and `.build-status/557758343291315/12.json`

## Assets

* `bundle:ontology-metric-views (dev target)`: 3 metric views re-registered (run 88538170308219).
* Eval run `01f1fbe0e23a13b5b9e7d1f113c19b6a`.
