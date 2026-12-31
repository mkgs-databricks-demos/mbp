# 2026-12-20 Setup checks: items 33 and 34

**Branch:** `mg-genie-build-waves-setup-checks`, from `mg-genie-build-waves-failing-iterations` (separate Git folder `/Users/matthew.giglia@databricks.com/mbp-framework`). The `mbp` folder was not touched: the bakehouse2 child build (run 557758343291315, RUNNING) reads the framework from it.

## Monitor hand-off brief for wave 2-18: not needed now

Build 2 has had no run since 22979942582369. Waves 2-18 and 2-19 wait on an owner prerequisite (the bakehouse2 child verdict and `customer_path_root` in `.local/build-2.json`, `PROJECT_MEMORY.md`), not on a monitor; the child has its own monitor session. A brief written now would be stale when the child finishes; write it then (or let the build ledger, plan phases 2-3, produce it).

## Item 34 filed: published UC skills that Genie Code cannot load

Every bakehouse2 session reports "skill file not found" for the runner skill in `hls_fde_dev.dev_matthew_giglia_ontology_sdk` and follows the workspace copy. Tests the same day: the UC API shows the skills exist and are finalized; interactive `readSkillFile` as the same user fails for the child's runner skill and for the unique `ontology_tuning` skill in that schema, and loads the `..._build_waves` runner copy and a skill in another schema. Cause confirmed afterwards: API-published skills show as Disabled under Customizations > Skills. The owner enabled `ontology-domain-research`; `readSkillFile` then loaded it by fqn and by bundle name, while the still-disabled `ontology_tuning` stayed "not found". No enable API found; the job-task context was not tested separately. Proposed fix in the backlog section.

## Item 33 confirmed and built, with build-2 observation 16's setup check

* `monitor_grants.py`: `folder_acl_key`, `folder_access_held`, `folder_grant_body`, `folder_grant_command`.
* `gitignore_check.py` (new): applies `.gitignore` rules (anchoring, negation, `**`, classes, ignored parent folders, deeper files last) to the status folder; `status_dir_check` returns the rule or an action.
* `setup_build_waves_job`: the "Grant monitor read access" cell (now "... and check the Git folder") grants `CAN_READ` on the Git folder when `monitor_principal` is set and no read level is held, or records the command; in git / hybrid workflows checks the status folder. Summary keys `monitor_git_folder`, `status_dir_ignored`. Added to that cell because adding a new cell through the editor did not persist.
* Monitor skill section 0: new step 8 (export the manifest; no run or repair when it fails); escalation route is now step 9 (backlog item 30 text updated).
* README: setup grant and gitignore check.
* `tests/test_setup_checks.py` (new, 36 tests, including a permissions response recorded on the bakehouse2 folder).

## Checks

* Full suite on a clean copy: 317 passed (281 + 36).
* Read-only on real folders with the new helpers: bakehouse2 (monitor `CAN_READ`, status folder ignored by `customer-path/bakehouse2/.gitignore`), build-2 build folder (monitor `CAN_READ`, ignored by the SDK `.gitignore`), `mbp` (no monitor entry, ignored).
* Setup cells parse. Setup itself was not run, so the PATCH path is untested.

## Found, not fixed

The "Generate task graph" cell reassigns `monitor_grants` to the monitor grants file, so the setup summary's `monitor_grants` shows that file, not the UC grant results. The new results use their own variable.

Fixed later the same day (commit `225c824`): the grants file is now `monitor_grants_file`; see `2026-12-20_item-34-spn-run-as-setup-fixes.md`.

## Files modified

* `src/notebooks/monitor_grants.py`, `src/notebooks/gitignore_check.py` (new), `src/notebooks/setup_build_waves_job.ipynb`
* `src/skills/genie-build-monitor/SKILL.md`, `README.md`
* `tests/test_setup_checks.py` (new)
* `docs/plans/2026-11-15_framework-backlog.md` (items 30, 33, 34, decision state)
* `docs/sessions/2026-12-20_setup-checks-items-33-34.md` (this file), `docs/sessions/INDEX.md`
