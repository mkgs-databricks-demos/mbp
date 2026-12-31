# Session 77 (wave 2-15): TPC-H evaluation on benchmark v2

Run 766096338990328, branch mg-genie-ontology-build-2-plan, continuation 0. Status: **blocked** (eval run still RUNNING when the session budget ran out).

## Done (verified)

* Agent file `examples/tpch/ontology-genie-agents/agents/tpch_supply_chain_agent.geniespace.json`: benchmarks replaced with `bm.to_space_benchmarks` of the v2 set (233 -> 251 single-turn questions; 18 added, 0 removed, some answers updated). Verified in Python: file text equals `gs.space_to_json` target, 251 unique ids, other top-level sections unchanged, `gs.validate_space` OK.
* `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check`: rc 0, target schema and 7 identifiers resolve; rendered file has 251 benchmarks and no tokens left.
* `bundle validate --strict --target dev`: Validation OK.
* `bundle plan --target dev`: update `genie_spaces.tpch_supply_chain_agent`, 1 unchanged (dashboard `skip`); `spj.deploy_guard` -> [].
* `bundle deploy --target dev` (authorized): 1 changed, 0 created, 0 deleted. Space update_time 2026-12-18T09:33:57Z (after deploy start 09:33:44Z); deployed space holds 251 benchmarks.
* Resolved targets: Genie space `01f1e8a428241105b01bbc2f4e355e30`, dashboard `01f1fac0c6f51e4f900f8209a00e8564`, catalog `hls_fde_dev`, schema `dev_matthew_giglia_ontology`.
* Eval run `01f1fac6340f11698c0ebbf3b01dafe2` created 2026-12-18T09:34:20Z (after this build run started). Last observed 11:57:10Z: RUNNING, 185/251 done, 168 correct, 0 needs review. These are in-progress counts, not scores.

## Not done

* Scoring with basis, cross_view, chains (c001-c004), kpi_agreement, and the docs `iterations/07_build2.md`, `accuracy_history.json` v2 entry, `kpi_agreement.md`, `query_time_joins.md`. Gate checks `eval_v2` and `kpi_agreement` are not met.

## Findings

* `bm.eval_timeout_s(251)` = 15060 s (about 4.2 h) and the observed pace is about 1 question per minute, so a full v2 eval does not fit a single session. Request: plan for eval wall time across sessions (collect results from an existing `eval_run_id`).
* KPI tiles: `bm.kpi_tiles` returns 0 for the TPC-H dashboard because all 14 widgets are `bar` (none is `counter`), and no benchmark question is tagged `tile:`. `kpi_agreement.md` needs a decision on what counts as a KPI tile (request; benchmark/** is not owned by this session).
* The first `run_eval` call blocked the executor past the tool timeout; the session REPL later lost compute and a stale partial import of the SDK had to be purged from `sys.modules`.

## Resume (continuation 1)

Do not start a new eval. Poll `GET /api/2.0/genie/spaces/01f1e8a428241105b01bbc2f4e355e30/eval-runs/01f1fac6340f11698c0ebbf3b01dafe2` until DONE, then page `.../results` and map each item with the same logic as `bm.run_eval` (results loop, `_eval_result` with `warehouse_id`), then `bm.score`, `bm.run_chains`/`score_chains`, `bm.kpi_agreement`, and write the four tuning docs. Compare with build-1 (tuning 99.0% 189/191, holdout 97.6% 41/42); a lower score is a build-3 request, not a failure.
