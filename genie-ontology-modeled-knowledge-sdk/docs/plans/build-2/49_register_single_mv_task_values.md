# Session 49: Remove taskValues.set from register_single_mv (B30)

## Scope
Neither `register_single_mv` notebook (template and TPC-H) calls `dbutils.jobs.taskValues.set`; the iteration's output stays `dbutils.notebook.exit(json.dumps(summary))`; a parametrized test pins it.

## Context
* [REQUESTS B30](REQUESTS.md#b30-remove-taskvaluesset-from-register_single_mv-supersedes-pr-19); supersedes PR #19 (external contributor `nulledBrad`).
* Leave the other `taskValues.set` calls (`generate_manifest`, `smoke_test`, `cardinality_test`): they run outside the loop.
* Version bump and CHANGELOG entry are done by the release session (80); record the CHANGELOG line in your summary.

## Tasks
1. Remove the line from `templates/ontology-metric-views/notebooks/register_single_mv.ipynb` and `examples/tpch/ontology-metric-views/notebooks/register_single_mv.ipynb`; keep cell metadata.
2. `tests/test_template_mv_bundle.py`: `test_register_single_mv_sets_no_task_values`, parametrized over both notebooks: code cells contain no `taskValues.set(` and do contain `notebook.exit(`. Show it fails on the old notebooks (git show of HEAD into a temp fixture).
3. Summary: the CHANGELOG line crediting PR #19 and its author, and the PR #19 closing note for the owner.

## Acceptance Criteria
- [ ] The new test passes for both notebooks and failed on the old content.
- [ ] `bundle validate --strict -t dev` passes for `templates/ontology-metric-views` (gate `validate_bundles`).

## Owned Paths
- `templates/ontology-metric-views/notebooks/register_single_mv.ipynb`, `examples/tpch/ontology-metric-views/notebooks/register_single_mv.ipynb`, `tests/test_template_mv_bundle.py`

## Dependencies
- Session 46 (lint covers notebooks).
