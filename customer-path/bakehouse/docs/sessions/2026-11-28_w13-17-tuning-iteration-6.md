# 2026-11-28 - Wave 13, Session 17: Tuning Iteration 6 (Conditional) & Tuning Summary

* Build run: 409860738864401 (job 138308594859344, task `w13_session`), continuation 0.
* Mode: `edit` + `allow_execute` + `allow_deploy`. Workflow `hybrid`, branch `genie-build-bakehouse` (checked read-only via Repos API GET /api/2.0/repos/2688468594655273: branch `genie-build-bakehouse`, head 6295fb84b205; no Git commands).
* Status: **fail**. All scope work is done (iteration 6 applied and evaluated, tuning_summary.md written), but plan 12's acceptance criterion for session 17, `benchmark.asymptote` reached=true, failed: the stop rule is `exhausted` after 6 plans. The runner rule is that `pass` needs every check to pass. The owner decides whether to append iterations; nothing in this session needs fixing.

## Context

* Skills: the UC skill id for the session runner did not resolve through `readSkillFile`; used the workspace fallback `mbp-bakehouse/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. The ontology-tuning UC id did not resolve either; used `mbp/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` and its `references/templates.md`.
* Read: `waves.json` (wave 13, session 17), plan 12, session 16 summary and status, `tuning_plan_06.md`, `iterations/05.md`, `accuracy_history.json`, tuning plans 01-05 (action rows). No `hi_genie/` folder was used.
* SDK wheel 0.1.1 installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/.internal/` in this session's serverless env only. Module constants match the skill table (MIN_FIX_ITERATIONS 3, ASYMPTOTE_DELTA_PP 1.0, ASYMPTOTE_WINDOW 2, HOLDOUT_TOLERANCE_PP 2.0, MAX_FIX_ITERATIONS 6).

## What was done

1. **Asymptote first.** Over the 6-entry history: `reached=False` (5 plans, deltas [1.37, -1.37] pp, holdout gap 2.44 pp). Full iteration required.
2. **Applied tuning_plan_06** (both ladder step 1): S16 (`Franchise Name` comment in mv_bakehouse_sales: never a tie-break; order by the measure then Franchise ID) and C11 (`Supplier Ingredient` comment in mv_bakehouse_supplier_coverage: values are lowercase). No agent change (R1 kept).
3. **Validate and register.** `mv_yaml validate` exit 0 (3 files, before deploy and at the end); `manifest.build_manifest` equals committed `manifest.json`. `bundle validate --strict --target dev` OK; `bundle deploy --target dev` (0 changed, source-linked). `register_metric_views` (job 859595802942054) run 603057752537246 via jobs run-now: SUCCESS 11:48:50-11:51:08Z, all 4 tasks SUCCESS (generate_manifest, register_each_mv, smoke_test, cardinality_test). Both comments present in `SHOW CREATE TABLE`.
4. **Agents.** `ontology-genie-agents` `bundle validate --strict --target dev` OK. Not redeployed (no agent change).
5. **Re-evaluate.** `benchmark.run_eval(..., questions=qs)` in a background thread: eval run `01f1eb2222531e67a0911aed0bf5a2a7`, started 2026-11-28T11:52:06Z (~36 min). Tuning 135/146 (92.5%, +1.37 pp), holdout 36/41 (87.8%, unchanged, numbers only). 186/187 SQL succeeded, 0 errors, 0 `unit_mismatch`, 0 `needs_review`. Fixed: x-047 (S16), b-044 (C11), x-016 (variance). Regressed: b-045. Appended iteration 6 to `accuracy_history.json` (7 entries).
6. **Asymptote after:** `reached=False`, `exhausted=True` (6 plans; deltas [-1.37, +1.37] pp; holdout gap 2.44 pp). No tuning_plan_07 written (N = 6).
7. **Wrote** `iterations/06.md` (from `write_iteration_md`, plus asymptote note, delta, movement, b-045 triage, defects, method), marked `tuning_plan_06.md` applied with outcomes, and wrote `tuning_summary.md` (curve, changes by step, agent-layer changes, remaining failures, defects).

## Problems found

* **Exhausted, not converged.** Tuning swings between 133 and 135 of 146 from run to run, which keeps the delta at 1.37 pp. Holdout is 36/41, one question below its best (37). 10 of the 11 remaining tuning failures are benchmark_defect candidates.
* **b-045** (Filter / edge): Genie applies the plan 05 C10 rule and drops the zero `Unknown` supplier-size row that the expectation keeps; values otherwise match. It passed in iteration 5. Owner call (benchmark defect vs narrowing C10).
* SDK: `Result.split` is now set on all 187 results and agrees with `splits.json` (session 16's request may be resolved).

## Checks

| check | result |
|---|---|
| branch is `genie-build-bakehouse` | pass |
| asymptote checked first (not reached) | pass |
| `mv_yaml validate ontology-metric-views/metric_views` | pass (exit 0) |
| manifest unchanged | pass |
| `bundle validate --strict --target dev` (ontology-metric-views) | pass |
| `bundle deploy --target dev` (ontology-metric-views) | pass |
| `register_metric_views` run 603057752537246 SUCCESS after the YAML change | pass |
| comments in UC (2/2) | pass |
| `bundle validate --strict --target dev` (ontology-genie-agents) | pass |
| iteration_06 | pass (full iteration, eval after build run start) |
| asymptote (reached=true) | **fail** (exhausted after 6 plans) |
| tuning_summary | pass |
| mv_first | pass (no agent change in plan 06; agent changes G1/G1r/R1 covered by the x-004 record in plan 03) |
| holdout blindness (0 holdout ids in 06.md) | pass |

## Requests / notes

* Owner: the stop rule is `exhausted`. Decide whether to append iterations; recommend reviewing benchmark_defect candidates (a-045, a-046, a-061, b-010, b-039, b-042, x-018, x-035, x-048, x-055; plus b-045, x-016) first, since a frozen-benchmark fix will move the curve more than further tuning.

## Files

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_sales.yml` (S16)
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_supplier_coverage.yml` (C11)
* `docs/tuning/tuning_plan_06.md` (marked applied, outcomes)
* `docs/tuning/accuracy_history.json` (iteration 6 appended)
* `docs/tuning/iterations/06.md` (new)
* `docs/tuning/tuning_summary.md` (new)
