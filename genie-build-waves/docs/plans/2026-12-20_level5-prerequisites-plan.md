# Plan: the open prerequisites of level 5 (backlog item 32)

**Date:** 2026-12-20
**Status:** Approved 2026-12-20 (owner accepted the recommendation for R1-R6; see "Decisions"). In progress on `mg-genie-build-waves-level5-prereqs` (progress at 2026-12-22): step 1 done; step 8's ledger phases 5 and 6 done (the R3 tick state is item 37 phase 2); step 2 started (item 7 phase 2 done, code only, not deployed); steps 3-7 and 9 not started. Steps 4, 6 (non-graph parts) and 7 can start; steps 2 (rest), 3 and 5 stay code and tests only until the running consumer builds finish (no setup runs or redeploys).
**Backlog:** item 32 (level 5 monitor, deferred until its prerequisites ship). Level 5 itself is designed in item 37 (`2026-12-20_genie-code-monitor-plan.md`, M6). This plan only schedules and fills in the prerequisites; it does not change item 32's limits.

## Goal

Every level-4 gap that level 5 would make more costly is closed, so level 5 can be switched on (item 37, owner decision Q3) without first fixing the framework under it.

Done when, on one scratch instance, a single scripted build shows all of the following, each confirmed by Jobs API, Git and status-file reads, not by the monitor's own report:

1. a blocked session is fixed and a plain repair re-runs it in the same run, and a passed session is not re-run (item 7 / P1);
2. a fresh run forced by a setup re-patch skips the passed sessions and resumes the blocked one from its `progress.done` (item 21, D5);
3. `build_verdict` prints the build line and the ledger's budget counts every repair and fresh run (item 12 / P5);
4. an owner decision committed to Git defers a session, and a repair from `w<w>_sync` passes the wave with the session reported `deferred` (item 10);
5. a failed wave precondition stops the wave in seconds with its hint, and a repair from `w<w>_preconditions` passes once it is met (item 11);
6. a session that needs a change to a protected resource ends `blocked` with `blocked_on: request`, and a run started inside a blackout window refuses with `BLACKOUT:` (P6);
7. a freshness target written in an earlier run of the same build passes under `fresh_since: build_start` (item 14 gate part).

## Where each prerequisite stands

| Item | Needed for level 5 because | Done | Open | Where |
|---|---|---|---|---|
| 7 / P1 | Level 5 repairs on its own; a repair that re-runs nothing wastes its budget | Plan approved, spikes S0, S1, A2, S1c, S2; phase 1 (`iteration_verdict`, driver notebook); phase 2 (session and session-only job resources, 2026-12-22) | Phases 3-7: job graph, gate reads, runner and monitor docs, D5 skip-passed mode, scratch end to end | `mg-genie-build-waves-level5-prereqs` (phase 1 from `mg-genie-build-waves-failing-iterations`); `2026-12-20_failing-iterations-plan.md` |
| 21 | Level 5 re-runs sessions that may have released or published | Runner and planner rules | `prior_status` input = item 7 phase 6 (D5) | same branch |
| 12 / P5 | Level 5 must read its budget and the build state from a file, not from chat | All phases: 1 (`build_ledger.py`) and 4 (`to: "framework"` requests) on `mg-genie-build-waves-build-ledger`; 2 (`checked_at`), 3 (`build_verdict` writes the ledger), 5 (monitor: ledger step, budget, journal) and 6 (docs) on `mg-genie-build-waves-level5-prereqs`, 2026-12-21 | None | `2026-12-19_build-ledger-handoff-plan.md`; session summary `docs/sessions/2026-12-21_build-ledger.md` |
| 14 | Level 5 picks between repair and fresh run | Monitor rule, repair guide | Gate `fresh_since` (with item 1); the keep-the-run path becomes a plain repair once item 7 ships | new work (W4) |
| P6 | Level 5 must never touch resources the owner listed | None | `protected_resources`, `blackout_windows` | new work (W3) |
| 10 (not in item 32's list) | Level 5's decision log; level 5 records owner and own decisions in Git | None | All | new work (W1) |
| 11 (not in item 32's list) | `clear_owner_stop` needs machine-checked preconditions | None | All (with item 22's `requires_release`) | new work (W2) |
| 23, 28, 30 | | Done 2026-12-19 | | |

## Order

The branches are stacked: `mg-genie-build-waves-setup-checks`, `mg-genie-build-waves-build-ledger`, `mg-genie-build-waves-failing-iterations` (from the ledger branch), and this documentation branch `mg-genie-build-waves-genie-one`. None is merged. New work goes on one new branch, `mg-genie-build-waves-level5-prereqs`, cut from the failing-iterations branch, so each step sees the ones before it.

| Step | Work | Changes the job graph? | Can start | Progress (2026-12-22) |
|---|---|---|---|---|
| 1 | Ledger phases 2 and 3 (gate `checked_at`, `build_verdict` writes the ledger, `jobs_api.list_runs`) | No (notebook code only) | Now | Done 2026-12-21 |
| 2 | Item 7 phases 2-5 (session job, Run Job nested tasks, gate reads through the child run, runner `blocked_on`, monitor and repair-guide rows) | Yes | After the running consumer builds finish (plan decision Q4) | Started as code and tests only (owner, 2026-12-22): phase 2 done (`resources/build_waves_session.job.yml`, `resources/build_waves_session_only.job.yml`, setup job ids; `bundle validate --strict` OK); phases 3-5 next. Not deployed |
| 3 | Item 7 phase 6 = item 21 `prior_status` (D5 skip-passed fresh-run mode) | Session job pre-check | With step 2 | Done: pass reuse (phase 6) and non-pass prior status seed `<session_id>.prior.json` (2026-12-23) |
| 4 | W1 owner decisions file (item 10) | No (integrator, gate, validator) | Now, on the new branch | Not started |
| 5 | W2 preconditions (item 11, item 22 `requires_release`) | Yes (`w<w>_preconditions` task) | With step 2, one graph change instead of two | Not started |
| 6 | W3 `protected_resources` and `blackout_windows` (P6) | Small (blackout check in `w<w>_sync`) | Now (prompt rendering, runner, integrator); the sync part with step 2 | Not started |
| 7 | W4 gate `fresh_since` (item 14, item 1) | No | After step 1 (needs the ledger's build start) | Not started (step 1 done, so it can start) |
| 8 | Ledger phase 5 (monitor ledger step, budget from the ledger, journal) reconciled with item 37's journal (R3), and ledger phase 6 docs | No | After steps 1-7 | Ledger phases 5 and 6 done 2026-12-21 (Git journal, ledger handoffs, docs); the R3 tick state is item 37 phase 2 |
| 9 | One scratch end to end (the goal list above), then the framework suite on a clean copy and a smoke run | | Last | Not started |

Steps 2, 3 and 5 are the only ones that change the build job's task graph. They ship together, so setup re-patches instances once and running builds are not affected.

## W1. Owner decisions in Git (item 10)

* File `<plans_dir>/owner_decisions.json`, tracked, next to the monitor grants file. Entries:
  `{id, at, wave, session_id, decision: "pass_deferred" | "waive_gate_line" | "waive_check", gate_line | check, reason, decided_by: "owner" | "monitor_level5", quote, request_id, expires_build}`.
* Level 5 additions (item 32's decision log, so there is one log, not two): `policy_kind`, `options` (each with evidence file and line), `taken`, `reversible`, `undo`, `spike` (spike instance or sandboxes and their verdicts, item 37 M6). `decided_by: monitor_level5` entries are allowed only when `monitor_policy` lists the kind (R2).
* Who writes it: the owner by hand, or the monitor when the owner states the decision (quoted in `quote` and the commit message) and `authorization_policy.monitor_may_record_decisions` is true; level 5 under `monitor_policy`. Commits follow the monitor guardrails (trailers, no active run unless the next action is a repair from `w<w>_sync`, which pulls it).
* The integrator and gate apply entries for the current `build`: a deferred session counts as `pass` with `deferred: true`; a waived line or check is reported `waived`, never `pass`, in the gate file, the build verdict and the ledger (absorbs item 2's `waivers`).
* `validate_manifest` checks the shape and that every `wave` and `session_id` exists; setup prints the active decisions; expired entries are ignored with a warning.
* Tests: `tests/test_owner_decisions.py` (shape, expiry, deferral counted as pass, waived reported as waived, unknown session rejected).

## W2. Machine-checked wave preconditions (item 11, item 22)

* Manifest: optional per-wave `preconditions: [{name, check, args, hint}]`. Check kinds, first set: `uc_object_exists`, `file_exists` (gitignored files included), `json_value_matches` (file, key, `uc_object_exists` of its value), `bundle_validates` (path, target), `requires_release` (version present in the named location; item 22), `discover_domain_exists` (R5: only if the Domains API is available to the run-as identity).
* Task `w<w>_preconditions` between `w<w>_synced` and `w<w>_sessions`: never raises, writes `wave_<w>_preconditions.json`, sets a task value; a failed check excludes the wave's sessions, and `build_verdict` reports `PRECONDITION_FAILED: <name>: <hint>`.
* Monitor decision table: a failed precondition is an owner step, then a repair from `w<w>_preconditions`. Level 5's `clear_owner_stop` may clear an owner stop only when a precondition names it and passes.
* Workspace-specific values are read from the files a check names, so manifests stay neutral.
* Tests: `tests/test_preconditions.py` with each kind faked; graph-shape test in `test_waves_manifest.py`.

## W3. Protected resources and blackout windows (P6)

* Manifest `protected_resources: [{type, name_pattern, reason}]` (types `uc_object`, `volume_path`, `clean_room`, `job`, `app`, `workspace_path`) and `blackout_windows: [{start, end, tz, reason}]` plus `blackout_margin_minutes` (default 30).
* Setup renders both into every session prompt and the monitor brief; the runner skill ends `blocked` with `blocked_on: request` when the plan needs a change to a protected resource; the integrator flags any status or summary that names one in its changed objects (gate problem, not a silent pass).
* `w<w>_sync` refuses to start a wave inside a window or its margin and reports `BLACKOUT: <reason>`. The monitor (both skills) must not start, repair or spike inside a window.
* Level 5 (item 37): every action and every spike instance checks the list first; a match is an escalation, never a policy decision. Spike instances get the same list.
* `validate_manifest`: shapes, patterns compile, windows not in the past (warning).
* Tests: `tests/test_protected_resources.py` (pattern match per type, window with time zone and margin, rendered prompt text).

## W4. Gate freshness from a chosen start (item 14 gate part, item 1)

* Per target `fresh_since: run_start | wave_start | build_start | <ISO timestamp>` (default `run_start`, today's behaviour). `wave_start` is the first `w<w>_sync` start in this run; `build_start` is the first run's start from the ledger.
* Gate-text freshness ("after the run started"): the gate session is given the resolved timestamp in its prompt instead of computing "run start" itself.
* Planner rule: targets written by an earlier wave use `wave_start` or `build_start`.
* Once item 7 ships, the item 14 keep-the-run path (status `in_progress`, repair from `w<w>_sync`) is replaced by a plain repair; the repair guide row is updated in item 7 phase 5.
* Tests: gate helper tests for each mode, including a missing ledger (falls back to `run_start` with a warning).

## Journal: one design for both monitors (R3)

The ledger plan (decision O1) puts monitor lessons and actions in a Git journal, `<plans_dir>/monitor.journal.json`. Item 37 (M2) puts the Genie monitor's tick state in `<build_root>/<status_dir>/monitor/journal.json`, not in Git. They hold different things and can both exist:

* **Tick state** (cursor, last seen run and task states, pending escalations, Genie One `conversation_id`): written every tick, status folder, gitignored. Only the Genie monitor has it.
* **Lessons and actions** (O1): Git, append-only, committed under the monitor guardrails, read into the ledger's `monitor_journal`. Both Devin and the Genie monitor write it.
* **Decisions**: `owner_decisions.json` (W1), not the journal.

Ledger phase 5 implements the Git journal; item 37 phase 2 implements the tick state.

## Shadow data

Item 32 asks for at least one build of shadow decisions before level 5 goes live. The Devin builds running now record level 5 shadow entries. Before step 9, collect them into a table (escalation, what level 5 would have decided, what the owner decided) in `docs/monitor/level5-shadow-review.md`. Disagreements become rules in `monitor_policy` or kinds it must not list.

## Spikes

* **P-S1:** a Run Job nested task with a `w<w>_preconditions` task before it in the same wave (graph accepted by `jobs reset`, a repair from `w<w>_preconditions` re-runs the sessions it excluded).
* **P-S2:** `discover_domain_exists` as the run-as identity (decides R5).
* **P-S3:** blackout refusal in `w<w>_sync` stops the wave without failing earlier waves' results, and `build_verdict` reports it.

Item 7's spikes are already done (its plan).

## Decisions (owner, 2026-12-20: recommendation accepted for each)

| # | Decision |
|---|---|
| R1 | New branch `mg-genie-build-waves-level5-prereqs`, cut from `mg-genie-build-waves-failing-iterations`; W1-W4 built there. No merge to `main` first |
| R2 | One decision log: level 5's decisions go in `owner_decisions.json` with `decided_by: monitor_level5` |
| R3 | Tick state in the status folder (item 37 M2), lessons and actions in the Git journal (ledger O1), decisions in `owner_decisions.json` |
| R4 | `blackout_windows` built now, with `protected_resources` |
| R5 | First precondition set as listed; `discover_domain_exists` only if P-S2 passes |
| R6 | Steps 1, 4, 6 (non-graph parts) and 7 now; steps 2, 3 and 5 (job graph) after the running consumer builds finish |

## Questions for the owner (answered above)

* **R1 Branches:** cut `mg-genie-build-waves-level5-prereqs` from the failing-iterations branch and build W1-W4 there (recommended), or merge setup-checks, ledger and failing-iterations to `main` first?
* **R2 One decision log:** level 5's decisions in the same `owner_decisions.json` as the owner's, with `decided_by` (recommended), or a separate file?
* **R3 Journal:** tick state in the status folder plus lessons in the Git journal, as above (recommended)?
* **R4 Blackout windows:** build them now with `protected_resources` (recommended: small), or later?
* **R5 Precondition kinds:** the first set above; `discover_domain_exists` only if P-S2 passes?
* **R6 Timing:** steps 1, 4, 6 (non-graph parts) and 7 now; steps 2, 3, 5 after the running consumer builds (bakehouse3, and any Build 2 run) finish?

## Out of scope

* Level 5 itself (item 37 M6) and its `monitor_policy` kinds.
* P3 (clean-copy tests), P7 (side branches), item 16 (registry tests): not level 5 prerequisites.
