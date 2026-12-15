# Session 49 (wave 2-2): Remove taskValues.set from register_single_mv (B30)

Build run `1052560486948722`, branch `mg-genie-ontology-build-2-plan`, mode `edit` (allow_execute, no deploy). Plan: [build-2/49](../plans/build-2/49_register_single_mv_task_values.md). Request: [REQUESTS B30](../plans/build-2/REQUESTS.md#b30-remove-taskvaluesset-from-register_single_mv-supersedes-pr-19).

## Problem and root cause

`register_single_mv` is the inner task of the `register_each_mv` `for_each_task`. Its exit cell called `dbutils.jobs.taskValues.set(key="summary", value=summary)` before `dbutils.notebook.exit(...)`. In workspaces where task values inside a `for_each` iteration are not available (Beta), every iteration failed after the metric view was already created (reported in PR #19).

## Changes

1. Removed the `taskValues.set` line from the exit cell of `templates/ontology-metric-views/notebooks/register_single_mv.ipynb` and `examples/tpch/ontology-metric-views/notebooks/register_single_mv.ipynb`. `git diff` shows exactly one deleted source line per notebook; cell metadata, titles and the `summary` dict are unchanged. The output stays `dbutils.notebook.exit(json.dumps(summary))`.
2. `tests/test_template_mv_bundle.py`: new `test_register_single_mv_sets_no_task_values`, parametrized over both notebooks (ids `template`, `tpch`): code cells contain no `taskValues.set(` and do contain `notebook.exit(`.
3. Left unchanged (per plan): the `taskValues.set` calls in `generate_manifest`, `smoke_test`, `cardinality_test` (outside the loop).

## Checks

| Check | Result |
|---|---|
| New test on the new notebooks (/tmp copy) | pass, 2/2 (file: 29 passed) |
| New test on the old notebooks (`git show HEAD:` into the /tmp copy) | fails as expected, 2/2 (`assert 'taskValues.set(' not in ...`) |
| Full `pytest -q` (/tmp copy) | 523 passed, 2 skipped, 1 failed: `test_sdk_services.py::test_installed_sdk_meets_floor` (session compute has databricks-sdk 0.122.0 < floor 0.171.0; environment only, unrelated to this session; the gate installs its own environment) |
| `ruff check` + `ruff format --check` on the 3 owned files | pass |
| `bundle validate --strict -t dev` (`templates/ontology-metric-views`) | pass |

## CHANGELOG line (for the release session 80)

`- Fixed: register_single_mv (template and TPC-H example) no longer calls dbutils.jobs.taskValues.set inside the register_each_mv for_each iteration, which failed every iteration in workspaces without task values in for_each; the result is still returned with dbutils.notebook.exit. Reported and first fixed in PR #19 by @nulledBrad (B30).`

## PR #19 closing note (for the owner)

> Thanks @nulledBrad for finding and fixing this. Build 1 (PR #21) rewrote both `register_single_mv` notebooks, so this branch no longer merges cleanly. The same fix (removing `dbutils.jobs.taskValues.set` from the `for_each` inner task, template and TPC-H example) landed in build 2 as B30, with a test that pins it, and is credited to you in the CHANGELOG. Closing as superseded.

## Files modified

* `templates/ontology-metric-views/notebooks/register_single_mv.ipynb`
* `examples/tpch/ontology-metric-views/notebooks/register_single_mv.ipynb`
* `tests/test_template_mv_bundle.py`

## Requests

* Owner: close PR #19 with the note above (manual GitHub step).
* Session 80: add the CHANGELOG line above.

Notes: `examples/tpch/*/databricks.yml` and `docs/runbooks/` show as modified/untracked in the working tree; they are not this session's (session 54 owns the TPC-H bundle names and bind runbook).
