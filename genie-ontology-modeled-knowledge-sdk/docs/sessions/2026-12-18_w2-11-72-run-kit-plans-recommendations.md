# Session 72 (wave 2-11): run kit plans and recommendations

Run 605072441871957, branch `mg-genie-ontology-build-2-plan`, mode `edit`. Plan: `docs/plans/build-2/72_run_kit_plans_and_recommendations.md`.

## Problems and root causes
* Deploying run kit plans did not run `setup_project.deploy_guard` (B7) before `bundle deploy`, so a shared bundle state could still delete or rename another project's resources.
* Most plans loaded skills by workspace path (`skills/<folder>/SKILL.md`), not by the Unity Catalog id (B11).
* Plan 11 tagged `benchmark_defect` but had no owner request point for a corrected benchmark version (B39). Plan 12 already had one.
* Plan 19 and the local metric view backlog template did not exist (B27).
* The README said the guided notebook does not write `pages_domain_id` or `skills`. That is outdated since session 51. It also did not say that the owner must commit the scaffold before the first build (B40 item 2), and it did not describe the preview modes.

## Changes
* Deploy guard (B7): plans 06, 09, 11, 12 and 20 run `bundle plan --target {{bundle_target}} -o json` and `setup_project.deploy_guard(plan, project_resources)` before each deploy. A problem ends the session `blocked` with an owner request and a `deploy_guard` check. Plan 20 is included because the manifest now gives session 20 `bundle.deploy`. Plans 13 and 19 state that they do not deploy.
* Skill id text (B11): plans 02, 03, 04, 05, 08, 08b, 08c, 10, 11, 12 and 20 name the id `<catalog>.<schema>.<snake_id>` and the `readSkillFile("skills/<id>/SKILL.md")` call. They refer to the `check_prereqs` `skill_load` check, fall back to the SDK checkout, and require the summary to say which source was used.
* B39: plan 11 now has the frozen-benchmark rule, the owner request point (`defect_review_due`) and a `frozen_changes` acceptance criterion.
* B27: new `templates/run/plans/19_preview_recommendations.md` and `templates/run/recommendations/local_mv_backlog.md`. The columns match `dashboard.write_local_mv_notes` and add why dashboard-only, promotion target and owner request. Dataset and measure prefixes (`local_`, `dash_`) and the mode rules were checked against `dashboard.py` and `config.resolve_modes`. Plan 08b points to the backlog.
* README: corrected the outdated notebook text and added the owner scaffold commit step (`scaffold_committed`). The guard is now in step 3. Step 4 covers `skill_load` and `bundle_state`, and there is a new Preview features section.
* PROJECT_MEMORY template: the Layout table lists `docs/previews/` and `docs/recommendations/`. The owner prerequisites cover the scaffold commit, `skill_load` and the deploy guard. There is a new `## Preview features` section.

## Decisions
* Where the manifest and plan text disagreed, the manifest won. Session 20 deploys per `waves.json`, so plan 20 got the guard. Its feature Scope text still says "deployment is session 09"; I did not rewrite it and raised a request instead.
* No feature-session content was rewritten. Only B7, B11, B39, B27 and B40 text was added.

## Files modified
`templates/run/plans/` 02, 03, 04, 05, 06, 08, 08b, 08c, 09, 10, 11, 12, 13, 20, plus the new 19; `templates/run/README.md`; `templates/run/PROJECT_MEMORY.md`; the new `templates/run/recommendations/local_mv_backlog.md`.

## Checks
* run_kit_plans (static): all 18 `plan_file` references in `templates/run/waves.json` exist. `setup_project.deploy_guard` is named in 06, 09, 11, 12 and 20. No unknown `{{tokens}}`, no Git write commands and no import-path text in the plans, README, PROJECT_MEMORY or backlog: pass.
* pytest `tests/test_run_kit.py` (from `/tmp/gos-gate-2-11`, genie-build-waves found, not skipped): 27 passed, 1 failed. `test_tuning_and_report_waves` expects the last wave to be "Independent Report Simulation", but `waves.json` (session 71, edited in parallel) now ends with "Cross-domain Router". `test_scaffolded_kit_validates` passed. A first run on an earlier copy also warned that session 09 had no `jobs.run_now`. That warning did not come back on a fresh copy. It was probably a mid-edit snapshot of `waves.json`, but this was not confirmed.
* Full pytest: 936 passed, 1 failed (the same test), 3 skipped (not inspected).
* ruff check: pass. ruff format --check: pass. mypy src: pass.

## Requests
* To 71: put "Independent Report Simulation" back as the last wave in `templates/run/waves.json`, or update `tests/test_run_kit.py::test_tuning_and_report_waves`.
* To 71: plan 20 Scope says files only and deployment in session 09, but the manifest gives session 20 `bundle.deploy`. Align one of them.
* To 71: the `run_kit_plans` guard check should cover the deploying plans 06, 09, 11, 12 (sessions 12-17) and 20.
* To owner: `scaffold.py` `_RUN_TO_PLANS` does not copy `templates/run/recommendations/`. Add it, or rely on plan 19 creating the backlog from its documented columns.
