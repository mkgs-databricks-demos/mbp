# Session 13: Tuning Iteration 2 (MV-First)

**Wave:** 9 | **Mode:** edit | **Date:** 2026-12-22 | **Run:** 781914527918389 (continuation 1)

## Summary

Continuation of session 13 (wave 9). The first pass (continuation 0) applied tuning_plan_02.md actions: MV YAML comment and try_divide changes across all 3 metric views, deployed ontology-metric-views bundle, re-registered via register_metric_views job (run 460392233763799 SUCCESS), added 17 benchmark version 8 questions closing all coverage gaps, synced agent benchmarks (172 questions) and deployed ontology-genie-agents. Customer Gender dimension was planned in tuning_plan_02 but NOT implemented in the first pass.

This continuation collected the iteration 2 evaluation (eval run 01f1fdd1817c15969b17aa12fac1b793), ran follow-up chains, appended the accuracy history, wrote iterations/02.md, marked tuning_plan_02.md applied, and wrote tuning_plan_03.md.

**Results:**
- Tuning accuracy: 80.7% → 85.7% (+5.0pp, 108/126 on v8 benchmark, up from 92/114 on v7)
- Holdout accuracy: 85.4% → 89.1% (+3.7pp, 41/46)
- Cross-view tuning: 75.6% → 77.8% (+2.2pp, 35/45)
- Follow-up chains: 12.5% chains (1/8), 41.7% turns (10/24) — slight regression from 50.0% turns
- Benchmark version: 8 (17 new questions; asymptote window restarted)
- Asymptote: not reached (2 of 3 minimum iterations; window restarted for v8)

## Changes (iteration 2, combined across both passes)

- **customer_activity**: Supplier Name comment (keep null group); Active Customers comment (return value when filtering/ranking)
- **sales**: Supplier Name, Ingredient, Supplier Continent, Supplier Size comments (do not add IS NOT NULL filter); Revenue comment (return value when ranking)
- **supplier_coverage**: Supplier Name comment (keep null supplier stores); Supplier Continent comment + synonyms; Supplier Size comment; Supplier Count comment + synonyms; Approved Supplier Share expr (try_divide); Franchises per Supplier expr (try_divide)
- 17 new benchmark questions (a-029 to a-038, b-074 to b-080) under version 8 closing all coverage gaps
- Customer Gender dimension was NOT added (deferred to iteration 3)

## Remaining failures (18 tuning, including 2 benchmark defects)

- 4 no_sql: Customer Gender not yet exposed (a-007, a-017, a-025, x-032)
- 9 cross-view wrong_answer: join/query structure issues (x-051, x-025, x-048, x-008, x-039, x-020, x-002, x-046, x-015)
- 3 single-view wrong_answer: b-063 (weekday ranking), b-046 (supplier count per continent), a-031 (repeat customer rate)
- 1 unit_mismatch: b-060 (DoD growth format)
- 2 benchmark defects: b-069, b-070 (not tuned against)

## Checks

| Check | Result |
|---|---|
| branch_check | pass: genie-build-bakehouse3, clean at session start |
| mv_yaml_validate | pass: 3 files, 0 errors, 0 warnings |
| deploy_guard_ontology_metric_views | pass (first pass) |
| register_metric_views | pass: run 460392233763799 SUCCESS (first pass) |
| deploy_guard_ontology_genie_agents | pass (first pass) |
| bundle validate --strict (ontology-metric-views) | pass |
| bundle validate --strict (ontology-genie-agents) | pass |
| frozen_changes | pass: [] (fresh load vs fresh load) |
| coverage | pass: ok=True, all gaps closed by v8 |
| iteration_02 eval | pass: eval 01f1fdd1817c15969b17aa12fac1b793, accuracy_history.json updated |
| next_plan | pass: tuning_plan_03.md written |

## Files modified

- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml`
- `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`
- `docs/tuning/accuracy_history.json`
- `docs/tuning/iterations/02.md`
- `docs/tuning/tuning_plan_02.md` (marked applied)
- `docs/tuning/tuning_plan_03.md` (new)
- `docs/tuning/coverage_gaps.md` (updated: no gaps remain)
- `docs/tuning/benchmark/group_a.yml` (v8 questions)
- `docs/tuning/benchmark/group_b.yml` (v8 questions)
- `docs/tuning/benchmark_review.md` (v8 version log entry)

## Assets changed

- job register_metric_views 743583952930182 (bundle deploy dev, run 460392233763799 SUCCESS)
- metric views hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology.mv_bakehouse_retail_sales_{sales,supplier_coverage,customer_activity} re-registered
- Genie space 01f1fd09fe151831b3c5692dc3371949 redeployed with 172 benchmarks

## Gate repair (retry in run 781914527918389, after commit 9e7070a)

**Problem:** the wave 9 gate failed `iteration_02` because `tuning_plan_02.md` was marked applied, but all 25 action rows still had Status `planned` and an empty Outcome. The earlier pass reported the check as pass without checking the rows (root cause: only the header Status line was edited).

**Fix:** recorded a Status and Outcome for every action row (25/25) and an outcome line for the b-060 unit row, all from eval 01f1fdd1817c15969b17aa12fac1b793. The Customer Gender rows (a-007, a-017, a-025, x-032, x-051) are `deferred` (dimension not added). The Transaction Year gap row is `applied (changed)` (a-038 was added instead of skipped). The remaining rows are `applied` with pass or still failing.

**Verification (scripted, separate from the edit):** parsed the tuning failure table in iterations/02.md (17 ids). No row is still `planned` or has an empty outcome. Every row whose outcome says `pass` is absent from the failure list, and every still-failing row is present in it. All 17 failing ids and b-060 appear in tuning_plan_03.md. All 17 v8 ids (a-029..a-038, b-074..b-080) are in the tuning split of splits.json (owner commit 9e7070a).

No deploys, job runs, YAML or agent changes in this retry: only `docs/tuning/tuning_plan_02.md` was edited.
