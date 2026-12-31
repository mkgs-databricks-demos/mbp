# 2026-12-23 Merge `mg-genie-build-waves-genie-one` into `mg-genie-build-waves-level5-prereqs`

## Goal

One PR to `main` for every framework branch. `genie-one` (tip 0f534ee) holds `setup-checks` (96253e2), which holds the ledger and failing-iterations branches; level 5 (ebb6077) branched from the same base (3fa1093) and rebuilt item 33 differently.

## Conflicts and resolutions

* **`monitor_grants.py`, `setup_build_waves_job.ipynb`:** level 5 side. Item 33 stays level 5's code (`git_folder_of`, `repo_read_held`, `repo_grant_*`, summary `monitor_grants.git_folder`); genie-one's `folder_*` helpers and `monitor_git_folder` key are dropped. genie-one's other setup changes are carried into the notebook by hand: the observation 16 status-folder `.gitignore` check in "Grant monitor read access" (summary `status_dir_ignored`), `thin_prompt` loading skills through `skill_prompt` (Skills MCP, then Files API, then workspace copy), and the smoke's `for_each_iteration_stats` counts.
* **`tests/test_setup_checks.py`:** kept the observation 16 tests and the single-cell `monitor_grants` test; removed the `folder_*` tests (item 33 is tested in `test_monitor_grants.py`).
* **Monitor skill:** removed genie-one's section 0 step 8 (Git folder read proof); level 5's step 10 covers it. Escalation route is step 8 again.
* **`2026-12-20_level5-prerequisites-plan.md`:** level 5 side (newer status).
* **README:** level 5 side for the monitor read step; genie-one's step 5 `status_dir_ignored` note and the "Build jobs run as the automation owner" and "Skills load through the Skills MCP server" bullets re-added.
* **Backlog:** both item 34s existed. genie-one's (published UC skills Genie Code cannot load, added 2026-12-20) keeps 34; level 5's integrator `git push` item (added 2026-12-21) is now **38**. Items 35-37 come from genie-one. Item 33 has one done record noting the 2026-12-20 version. Status lists combined.

Auto-merged without change: `databricks.yml` and the three job YAMLs (`run_as` variable), `deploy_instance.py`, `jobs_api.py`, `INDEX.md`, the new genie-one plans, sessions, modules and tests.

## Checks

* No conflict markers; no references to the dropped names outside history.
* Every remaining "item 34" reference means the UC skills item.
* 493 tests pass (449 before plus genie-one's); `bundle validate --strict -t dev` OK.

## Files modified

`README.md`, `docs/plans/2026-11-15_framework-backlog.md`, `src/notebooks/setup_build_waves_job.ipynb`, `src/skills/genie-build-monitor/SKILL.md`, `tests/test_setup_checks.py`, `docs/sessions/INDEX.md`, this file.
