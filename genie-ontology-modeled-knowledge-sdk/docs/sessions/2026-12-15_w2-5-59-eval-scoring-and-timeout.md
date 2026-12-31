# Session 59 (wave 2-5): Score Evaluation Runs on Result Rows, Timeout from Question Count (B36)

Run `605072441871957`, mode `edit`, branch `mg-genie-ontology-build-2-plan`. Mocked tests only; no Git commands, no deploys.

## Problem

Build 1: Genie evaluation-run result details came back without `sql_execution_result` rows, so `unit_mismatch` was always 0 and a 0-1 ratio returned as a percentage looked like a wrong answer. The full-benchmark poll also needed more than 40 minutes, and the limit came from the caller (REQUESTS B36).

## Changes

`src/genie_ontology_modeled_knowledge_sdk/benchmark.py`
* `Result.basis` (`eval | rerun | none`, `BASES`) and `Summary.rows_basis` (count per basis).
* `score_from_rows(generated_rows, expected_rows) -> (matches, unit_mismatch)`.
* `run_eval(..., timeout_s=None, warehouse_id=None, row_cap=RERUN_ROW_CAP)`. When the actual or expected response has no rows and `warehouse_id` is given, it re-runs the generated SQL and the expected SQL (the expected response's SQL, or else an untokenized `expected_sql`) through `statement_execution.execute_statement(row_limit=row_cap)`, with `basis = rerun`. A failed rerun, or a side that reaches the cap, is not compared (`basis = none`, the reason goes on `Result.error`). Generated SQL whose evaluation state is a failure is not re-run.
* Verdict rule: a `GOOD` or `BAD` assessment stays the verdict, and the rows set `unit_mismatch` on a miss. For results Genie could not grade (`NEEDS_REVIEW` or no assessment), the rows decide `matches_expected` and clear `needs_review`.
* `eval_timeout_s(n) = max(EVAL_TIMEOUT_MIN_S=1800, EVAL_TIMEOUT_PER_QUESTION_S=60 * n)`. `run_eval` uses it when no timeout is given. `n` is the question ids if given, else the questions, else the run's `num_questions`. If none of these is known it uses `DEFAULT_EVAL_TIMEOUT_S` (7200, the old default).
* `run_benchmark` (fallback) sets `basis = eval` whenever it compares rows.
* `failure_class(result)` gives each miss one class from `FAILURE_CLASSES` (`unit_mismatch`, `needs_review`, `no_sql`, `sql_failed`, `wrong_answer`). `write_iteration_md` adds a failure-class count table, `Class` and `Basis` columns, and a separate `## Unit mismatches` section (tuning split only, so holdout stays blind). `write_results_md` adds a `Row basis` summary row and a `Basis` column.
* The module docstring covers the basis, the failure classes, row rescoring and the timeout rule.

`skills/ontology-tuning/SKILL.md`: constants table rows for the timeout and the row cap. The section 4 example now calls `run_eval(space_id, ws, questions=qs, warehouse_id=warehouse_id)`. New timeout and row-basis bullets, failure classes in the triage text, and Unit / format triage names the `unit_mismatch` class.

`templates/run/plans/11_benchmark_baseline.md` and `12_tuning_iteration.md`: use `run_eval` (fallback `run_benchmark`). Leave `timeout_s` unset or pass `eval_timeout_s(len(questions))`, never a smaller literal, and pass `warehouse_id`. Iteration files show the row basis and list unit mismatches separately (ladder step 4). Plan 11 gets a new acceptance line for this.

`tests/test_benchmark.py` (+10 tests) and the new fixture `tests/fixtures/benchmark/eval_results/no_rows.json`:
* An evaluation result with no rows and a x100 ratio answer is scored `unit_mismatch` after the rerun, with `basis = rerun` (B36 AC 1). A NEEDS_REVIEW result is graded by its rows. Every warehouse call passes `row_limit`.
* Evaluation rows give `basis = eval`. With no warehouse there is no rerun and `basis = none`.
* A failed rerun or the row cap leaves `basis = none`, and the BAD verdict stands.
* `score_from_rows` cases.
* `eval_timeout_s` for 0, 10, 30, 233 and 498 questions (233 gives 13980 s, at least 233 x 60; B36 AC 2). `run_eval` sizes its default timeout from the ids or the questions.
* Repo scan: no `timeout_s=<n>` literal below 1800 in `templates/run/**` or `skills/**` (gate check `eval_timeout`).
* `write_iteration_md` lists unit mismatches as their own class (B36 AC 3), and `write_results_md` has the `Basis` column.

## Decisions

* Rows grade only the results Genie could not grade. They never overturn a GOOD or BAD verdict, which can come from a reviewer.
* The rerun uses the expected response's rendered SQL first, because the question's `expected_sql` is tokenized (`${target_catalog}`). Tokenized SQL is never run.
* Truncated rows are not compared, to avoid false misses at the cap.

## Checks (in a /tmp copy of build_root)

| Check | Result |
|---|---|
| `pytest tests/test_benchmark.py` | pass (65) |
| `pytest` (whole suite) | 608 passed, 3 skipped, 1 failed: `test_sdk_services.py::test_installed_sdk_meets_floor` (this serverless environment has databricks-sdk 0.122.0, below the 0.171.0 floor; not this session's code) |
| `ruff check` / `ruff format --check` on benchmark.py and test_benchmark.py | pass |
| `ruff check .` / `mypy src` whole tree | fail only in session 57's in-progress files (`config.py` E501 and union-attr, `previews.py` E501 and UP017, `skills_publish.py` `catalog.Skill` from the old SDK); none in this session's files |
| grep `timeout_s=` literals in templates/run, skills | none |

## Requests

None. Later sessions B38 and B39 (`benchmark.py`) should build on `Result.basis`, `score_from_rows` and `failure_class`.
