# Session w10-14: Tuning iteration 3 (MV-first)

Run 781914527918389, wave 10, session 14, branch genie-build-bakehouse3, SDK wheel 0.2.3. The session-runner skill and the ontology-tuning skill did not load by their UC ids, so I followed the workspace fallback SKILL.md files.

## Results

| Metric | Iteration 2 | Iteration 3 |
|---|---|---|
| Tuning | 85.7% (108/126) | 91.6% (120/131) |
| Holdout | 89.1% (41/46) | 82.9% (34/41) |
| Cross-view tuning | 77.8% (35/45) | 86.7% (39/45) |
| Follow-up chains / turns | 1/8, 10/24 | 1/8, 11/24 |

Eval run 01f1fe5752e31a28aca7b34c5240c99e (chat mode, warehouse 24087b85239cacac) started 2026-12-22T22:30:43Z, after the build run started. The scores use the current docs/tuning/splits.json, which gives 131 tuning and 41 holdout single-turn questions. Iteration 2 reported 126 and 46, so the two iterations are not scored on the same denominators. I read the holdout as numbers only. Asymptote not reached: the version 8 window has 2 iterations and the stop rule needs 3.

## Problems and root causes

* b-063, x-008, x-039, x-048: the agent used RANK, which either kept only rank 1 or returned extra tied rows. Fix: comments on Day of Week, Revenue, Active Customers (sales) and Active Customers (customer_activity).
* x-002, x-020, x-046: these regressed in iteration 2. Cause: the Supplier Ingredient comment told the agent to keep the null group. Fix: leave out the null group for breakdowns by ingredient.
* b-046: the only extra row was a null continent with 0 suppliers, so it was not a benchmark defect. Fix: Supplier Count and Supplier Continent comments.
* x-025: the agent also grouped by Supplier Name. Fix: Franchises per Supplier comment.
* b-060: the agent multiplied a percentage-formatted fraction by 100. Fix: stronger comment.
* a-031: the returned rate (1.0) equals the expected rate, but the expected SQL also requires 2 columns the question does not ask for. Tagged benchmark_defect (metadata only; frozen_changes is []).

## Decisions

* Customer Gender was not added. The YAML header and docs/research/05_domain_subdomain_proposal.md both record the owner decision on gender segmentation as pending, and no approval is recorded. a-007, a-017, a-025, x-032 and x-051 stay blocked, and I raised an owner request.
* Agents unchanged: to_space_benchmarks output equals the agent file benchmarks, so there was no agents redeploy.
* New failures this iteration (b-014, x-028, x-040, x-042) are carried to tuning_plan_04.md. Net effect: 10 fixed, 4 new failures.

## Deploy and checks

* ontology-metric-views: bundle plan, then deploy_guard returned [], then deploy --var enable_mv_relationships=true (mv_relationships is apply and relationships/bakehouse_retail_sales.yml exists). register_metric_views run 385151105859122 succeeded (3 registered, smoke 3/3, cardinality 3/3, relationships 2 verified). information_schema.table_constraints still lists 2 RELATIONSHIP constraints.
* mv_yaml validate: exit 0. bundle validate --strict: OK for both bundles.
* tuning_plan_03.md: a scripted check finds no row left planned or empty. iterations/03.md is written with the Row basis counts. tuning_plan_04.md is written. Coverage problems: [].

## Files modified

* ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_{sales,customer_activity,supplier_coverage}.yml
* docs/tuning/benchmark/group_a.yml (a-031 benchmark_defect tag)
* docs/tuning/tuning_plan_03.md, docs/tuning/tuning_plan_04.md, docs/tuning/iterations/03.md, docs/tuning/accuracy_history.json
