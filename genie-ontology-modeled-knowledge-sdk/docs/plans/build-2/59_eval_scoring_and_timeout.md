# Session 59: Score Evaluation Runs on Result Rows, Timeout from Question Count (B36)

## Scope
`benchmark.py`: when an evaluation result has no `sql_execution_result` rows, re-run generated and expected SQL (row cap) and score from rows, recording the basis; evaluation timeout sized from the question count; unit mismatches as their own failure class in the tuning report. Mocked tests only.

## Context
* [REQUESTS B36](REQUESTS.md#b36-score-evaluation-runs-on-result-rows).
* `run_eval` already defaults `timeout_s=7200`; `_run_expected_sql` exists for the fallback path.
* Rule: timeout = max(30 min, 60 s x questions). No plan or skill passes a smaller literal.

## Tasks
1. `score_from_rows(generated_rows, expected_rows)` and the rerun path in result parsing; `basis` field `eval | rerun | none` on each scored question.
2. `eval_timeout_s(n_questions)`; `run_eval` uses it when no timeout is given.
3. Tuning report: `unit_mismatch` failure class.
4. `skills/ontology-tuning/SKILL.md`, plans 11 and 12: use `eval_timeout_s`, show the basis.
5. Tests: an eval result without rows is scored by rerun (fake warehouse); timeout for 10 and 498 questions.

## Acceptance Criteria
- [ ] B36 acceptance criteria as mocked tests; grep finds no `timeout_s=` literal below 1800 in `templates/run/**` or `skills/**` (gate check `eval_timeout`).

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`, `skills/ontology-tuning/**`, `templates/run/plans/11_benchmark_baseline.md`, `templates/run/plans/12_tuning_iteration.md`, `tests/test_benchmark.py`, `tests/fixtures/benchmark/**`

## Dependencies
- Session 46 (lint).
