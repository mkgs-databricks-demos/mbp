# Session summary: build ledger and monitor hand-off (2026-12-19 to 2026-12-21)

**Plan:** `docs/plans/2026-12-19_build-ledger-handoff-plan.md` (backlog items 12, 26, 31 and P5).
**Branches:** `mg-genie-build-waves-build-ledger` (phases 1 and 4, summary `docs/sessions/2026-12-20_build-ledger-phases-1-4.md`), then `mg-genie-build-waves-level5-prereqs` (phases 2, 3, 5 and 6).
**Tests:** 296 passed (`python -m pytest -q` in a copy of the framework folder).

## What changed

* **Phases 1-2, ledger module.** `src/notebooks/build_ledger.py` recomputes one derived view of the build from every run folder under `<status_dir>` plus Jobs API run history: verdict, waves not passed, member runs, repair and fresh-run budget, latest session states, uncommitted files, open and framework requests. Pure functions are tested in `tests/test_build_ledger.py`.
* **Phase 3, job wiring.** Every `w<wave>_gate` and `build_verdict` rewrite `<status_dir>/build_ledger.json` (warnings only; never change a gate or verdict). The verdict prints `BUILD_COMPLETE` / `BUILD_INCOMPLETE` and `FRAMEWORK_REQUESTS` lines.
* **Phase 4, framework requests.** Runner and integrator skills accept `to: "framework"` requests with a `component`; the ledger deduplicates them and counts the runs that raised them; the planner routes framework lessons that way.
* **Phase 5, monitor.** The monitor skill reads the ledger before deciding (section 0 step 9), checks it is fresh against live Jobs and status files, takes the build-wide `max_repairs` budget from it, and at level 4 appends lessons and actions to `<plans_dir>/monitor.journal.json` (section 10), which the ledger copies into `monitor_journal`.
* **Fixes found while validating.** `build_verdict` reads session status files and advises a fresh run (with `rerun_sessions`) for blocked or failed sessions instead of an ineffective repair; `build_verdict` has `max_retries: 0` and `disable_auto_optimization: true`; repair guide and monitor have a "Cancelled runs" rule (a cancel does not stop a running Genie Code task); the monitor's budget fallback reads repairs with `databricks jobs get-run <run_id> --include-history`; ledger refresh runs (`only` = `["build_verdict"]`) do not count against `max_repairs` and are limited to one per stale ledger.
* **Phase 6, docs.** README "Build ledger" section; `docs/manifest-schema.md` `status_dir` and `plans_dir` rows (ledger file, monitor journal); backlog items 12, 26, 31 and P5 marked done.

## Validation

1. Read-only replay on a finished consumer build (2026-12-19): results and amendments in the plan's "Replay results" section.
2. Scratch instance `-ledger-test` (build job `1052851126757513`): runs A (`776978311859800`) with repair `338856072316018`, B, C, D, a verdict-only refresh `614902003753498` and a forced-fail run `430525725558155`; hand recompute matched the ledger (budget 4 fresh + 1 repair = 5).
3. Monitor dry read (level 1, read-only): the section 0 ledger block matched live files and `runs/get` history; staleness was detected against a replayed older snapshot, not observed live.

## Open

* A live stale-ledger case and a live monitor journal append have not been exercised.
* An owner request stays open in the ledger after its cause is removed outside the session, until a later run of that session stops raising it.
* Scratch jobs, folders and the `-ledger-test` bundle are left for the owner to delete.
