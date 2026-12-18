# Session 77 (wave 2-15), build run 178094543742064: TPC-H evaluation on benchmark v2

Branch `mg-genie-ontology-build-2-plan` (checked read-only), continuation 0, mode edit (execute and deploy allowed). Plan `docs/plans/build-2/77_tpch_evaluation.md`, including the owner's KPI tile task from `fd1fde4`. Status: **pass** (finished in continuation 1, task run 131994748238893).

## Starting point

* The earlier run `766096338990328` left the agent file with 251 benchmark-v2 questions, uncommitted (inherited; it is listed in `files_changed`). Its eval `01f1fac6340f11698c0ebbf3b01dafe2` later finished `DONE` with 231 of 251 correct by Genie's count. It started at 09:34 UTC, before this build run (13:25:03 UTC), so it does not satisfy gate `eval_v2`. This run started a new eval.

## Done (verified)

1. `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check`: rc 0, target schema and 7 identifiers resolve. `gos-render-dashboards render dashboards --params ...`: the rendered dashboard has pages `kpi_overview`, `fulfillment`, `procurement`, `sales`, 14 datasets and 7 counter tiles. No tokens are left in either rendered file.
2. `bundle validate --strict -t dev`: OK. `bundle plan -t dev`: update `dashboards.tpch_supply_chain`, agent `skip`. `setup_project.deploy_guard` on the JSON plan: [].
3. `bundle deploy -t dev` (authorized): 0 created, 1 changed, 0 deleted, 1 unchanged. The dashboard was published at 2026-12-18T13:30:15.119Z, so the Overview page is live. Only this bundle was deployed.
4. New eval run **`01f1fae7303918a8b6008db20d45db0f`** on space `01f1e8a428241105b01bbc2f4e355e30`, created 13:30:27 UTC, after the build run started. 251 questions. At 13:47:51 UTC it was RUNNING with 14 done (about 0.8 questions per minute).
5. KPI tiles: wrote `examples/tpch/docs/tuning/kpi_tile_questions.yml`, with one question per counter tagged `tile:<widget>` (k01-k07). These go to `kpi_agreement` only. `kpi_agreement` gave 0 mismatches; `kpi_agreement_rate(7, [])` = 1.0 (target 0.95). `examples/tpch/docs/tuning/kpi_agreement.md` has one row per tile, with both values taken from a second pass using the same SQL, question and tolerance.
6. Chains c001-c004 (expected SQL with tokens substituted): 3 of 4 chains, 11 of 12 turns. The miss is c003.t3 ("Within European suppliers, which 5 part brands made the most profit?"): the agent dropped the `Order Year = 1996` context from earlier turns (filtered EUROPE only). This is a context carry-over defect and goes to build-3 tuning input. Chains are recorded apart from the gated accuracy.
7. B24: `examples/tpch/docs/tuning/query_time_joins.md` covers 5 relationships. `check_query_time_join_sql` found 0 problems, and `EXPLAIN` of all 5 rendered statements SUCCEEDED. The file equals `render_query_time_joins_md` output plus a provenance note (checked by reading it back).

## Continuation 1 (eval collection)

8. Branch re-checked: `mg-genie-ontology-build-2-plan`. No new eval was started. Polled eval `01f1fae7303918a8b6008db20d45db0f` from 14:42Z (70/251 done) until it reached `DONE` at about 16:57Z: 251 done, 233 correct by Genie's count, 1 needs review.
9. Collected all 251 results the same way `bm.run_eval` does (`_eval_result`, warehouse `24087b85239cacac`, questions from `load_question_set(examples/tpch/docs/tuning/benchmark)`). Splits come from `bm.assign_splits` with the default holdout of 0.2, because the YAML has no explicit splits. That gives 208 tuning and 47 holdout questions, including chains. Scoring basis: `rerun` 250, `none` 1 (1 result has an error).
10. `bm.score`: **tuning 93.2% (191/205), holdout 91.3% (42/46)**. Cross-view: 90.5% overall (95/105), 91.6% tuning (76/83), 86.4% holdout (19/22). Tuning failures: 14 `wrong_answer`, and 0 for no_sql, sql_failed, unit_mismatch and needs_review.
11. `accuracy_history.json`: appended iteration 7 (`build2_benchmark_v2`, `benchmark_version: 2`, started 2026-12-18T13:30:27Z, which is after the build run started). The entry has `cross_view`, `followup` (chains 3/4, turns 11/12) and a per-question `scoring_basis` map (251 entries). I wrote it once first without splits (tuning n=0), removed that entry (this session created it) and wrote it again. The file now has 7 entries. `iterations/07_build2.md` was written with `write_iteration_md`.
12. Compared with build-1 (iteration 5 in `iterations/06.md`: tuning 94.8% (181/191), holdout 97.6% (41/42)), benchmark v2 is lower: tuning -1.6 pp, holdout -6.3 pp. As the plan says, this is a build-3 request and not a failure. The two scores are not directly comparable: v2 has 251 questions against 233 in v1 and includes the cross-view category. No v1-only rescoring was done.

## Findings and requests

* Eval wall time: the pace is about 0.8 questions per minute today (about 1 per minute in the earlier run), so 251 questions take more than one 180-minute session. The plan should expect evals to span sessions (start, then collect by `eval_run_id`). The SDK `run_eval` both starts and collects; a `collect_eval(space_id, eval_run_id, ...)` helper would make this explicit (build-3 request, owner).
* `kpi_agreement` returns only mismatches, so `kpi_agreement.md` needs a second pass to show values for matching tiles. Returning per-tile values for all tiles is a build-3 request.
* Chain judging does not substitute `${target_catalog}`/`${target_schema}` in expected SQL; this session substituted them before `run_chains`. Build-3 request: render tokens in `run_chains`/`_judge`, or document it.
* Assumption: `.rendered/` (gitignored, outside `owned_paths`) was rewritten by the SDK render CLIs as the bundle build step needed for deploy, as in the earlier runs.

* Build-3 request (owner): tuning iteration on the benchmark v2 failures (14 tuning `wrong_answer`, mostly monthly/quarterly time-grain questions such as x041, f025, v010, s030, s008), the cross-view holdout (86.4%) and chain c003.t3 context carry-over.
* Build-3 request (owner): write explicit splits for benchmark v2 or persist the `assign_splits` output. Without them, `score` reports n=0 for tuning and holdout unless you pass `splits`.

## Resume (historical, done)

Do **not** start a new eval. Poll `GET /api/2.0/genie/spaces/01f1e8a428241105b01bbc2f4e355e30/eval-runs/01f1fae7303918a8b6008db20d45db0f` until DONE. Then page `.../results` and map each item the way `bm.run_eval` does (`_eval_result` with `warehouse_id` 24087b85239cacac, `questions` = the 251 single-turn questions of `load_question_set(examples/tpch/docs/tuning/benchmark)`). Then run `bm.score` (cross_view included) and `bm.history_entry(..., benchmark_version=2, followup=<chain score above>)` with `append_history`, write `iterations/07_build2.md` via `write_iteration_md`, and compare with build-1 (tuning 99.0% 189/191, holdout 97.6% 41/42). A lower score is a build-3 request, not a failure. Chain results: chains 3/4 (0.75), turns 11/12 (0.917).

## Files

* examples/tpch/ontology-genie-agents/agents/tpch_supply_chain_agent.geniespace.json (inherited from run 766096338990328, unchanged in this run)
* examples/tpch/docs/tuning/kpi_tile_questions.yml (new)
* examples/tpch/docs/tuning/kpi_agreement.md (new)
* examples/tpch/docs/tuning/query_time_joins.md (new)
* examples/tpch/docs/tuning/accuracy_history.json (iteration 7 appended)
* examples/tpch/docs/tuning/iterations/07_build2.md (new)
