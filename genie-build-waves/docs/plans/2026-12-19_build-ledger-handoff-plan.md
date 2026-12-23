# Plan: build ledger, monitor hand-off and framework requests (backlog 12, P5, 26, 31)

**Date:** 2026-12-19
**Status:** Approved 2026-12-19 (owner accepted the recommendation for O1-O4). Phases 1 and 4 done 2026-12-20 on branch `mg-genie-build-waves-build-ledger` (session summary `docs/sessions/2026-12-20_build-ledger-phases-1-4.md`); phases 2, 3, 5 and 6 done 2026-12-21 on `mg-genie-build-waves-level5-prereqs` (session summary `docs/sessions/2026-12-21_build-ledger.md`); validation steps 1-3 done (step 3 read-only, stale case simulated).
**Backlog:** items 12, 26 and 31 in `docs/plans/2026-11-15_framework-backlog.md`; P5 in `docs/plans/2026-12-13_build-efficiency-proposals.md`. All four are confirmed adopt (2026-12-19).

## Goal

One derived file per build answers the questions a monitor or owner now answers by hand from gate files and chat history:

1. Did the build as a whole pass, and which run passed which wave? (item 12)
2. How many repairs and fresh runs has the build used? (item 12, P5)
3. What does a new monitor session need to take over: branch head, open sessions, uncommitted files, open requests? (P5)
4. Which lessons and requests are for the framework, not the project? (items 26, 31)

Done when a new monitor session can take over a build from the ledger plus a short brief (goal, level, budget, hard stops), and `build_verdict` prints a build-level line.

## Design

### D1. Derived, not incremental

`build_verdict` recomputes the ledger at the end of every run and repair from the files already under `<build_root>/<status_dir>/<run_id>/` for **every** run, plus the Jobs API. It never patches the previous ledger. So:

* a run that was cancelled before `build_verdict` (or a verdict that crashed) loses nothing; the next verdict recomputes it;
* manifest changes (archived, added or renumbered waves) take effect automatically, because only the current runnable waves are evaluated;
* the function is pure (files and API data in, dict out), so it is unit-tested like `session_status.py`.

The monitor never writes it (guardrail 2: no workspace writes); it reads it with `databricks workspace export`.

### D2. Location and shape

`<build_root>/<status_dir>/build_ledger.json` (next to the per-run folders, gitignored like them; same path in `workspace` mode). The current build is the manifest's runnable waves; `build` is their `build` label when all runnable waves share one, otherwise `null`.

```json
{
  "schema_version": 1,
  "build": "2",
  "generated_at": "<UTC>", "generated_by_run": "<run_id>", "repair_id": "<id or null>",
  "manifest": {"path": "...", "sha256": "...", "runnable_waves": ["2-0", "..."]},
  "branch": {"name": "...", "last_synced_commit": "<after of the newest wave_*_sync.json>", "last_wave_commit": "<sha>"},
  "verdict": "BUILD_COMPLETE | BUILD_INCOMPLETE",
  "waves": [{"wave": "2-17", "status": "pass | fail | stale | not_run", "run_id": "...", "repair_id": null,
             "checked_at": "<UTC>", "commit_sha": "...", "problems": ["verbatim, first 5"], "tried_in_runs": ["..."]}],
  "runs": [{"run_id": "...", "start_time": "...", "end_time": "...", "result": "...", "kind": "first | fresh",
             "waves": ["2-15", "2-16"], "repairs": [{"repair_id": "...", "start_time": "...", "rerun_from": ["w2-17_integrate"]}]}],
  "budget": {"fresh_runs": 2, "repairs": 1, "total": 3},
  "sessions": [{"session_id": "80", "wave": "2-17", "run_id": "...", "status": "pass", "blocking": "", "blocked_on": null,
                "progress_next": "", "wait_id": ""}],
  "uncommitted": [{"path": "...", "session_id": "...", "kind": "session_code | carryover | stray", "run_id": "..."}],
  "requests": {"open": [ /* latest status of each session, to != framework */ ], "framework": [ /* all runs, deduplicated */ ]},
  "monitor_journal": [ /* entries from <plans_dir>/monitor.journal.json at the branch head (O1) */ ],
  "problems": ["ledger-level warnings, e.g. a run whose files could not be read"]
}
```

### D3. Rules

* **Which runs belong to the build:** runs of the build job whose status folder holds a `wave_<w>_gate_result.json` or `wave_<w>_sync.json` for a current runnable wave. The earliest is `first`; later ones are `fresh`.
* **Latest wins per wave:** the newest gate result (by the new `checked_at`, else file mtime) decides, so a wave that passed and then failed in a later rerun is `fail`, and the build is incomplete.
* **Stale:** a wave whose latest gate result lists a different set of sessions than the current manifest wave is `stale`, never `pass` (a wave id reused after a manifest edit).
* **Build verdict:** `BUILD_COMPLETE` when every runnable wave's latest status is `pass`; otherwise `BUILD_INCOMPLETE: waves <ids> not passed (last tried in run <id>)`. It does **not** change the run's own result: `build_verdict` still fails the run only on this run's waves, as today.
* **Budget:** `fresh_runs` = runs after the first; `repairs` = `REPAIR` entries in each run's `repair_history`; `total` = both. It counts every repair and fresh run, whoever started it (the Jobs API does not say who started a repair). The monitor's `max_repairs` is checked against `budget.total`; the owner raises `max_repairs` in the brief when they used some themselves. Decision O2 below.
* **Uncommitted:** for waves not passed, the latest gate file's `carryover_files` and `stray_files`, plus each failing session's `files_changed` (credited to that session). Paths only, never contents.
* **Requests:** `open` = requests in the latest status file of each session of a wave not passed (and `owner` requests from passed waves that the gate recorded as unresolved); `framework` = every `to: "framework"` request in any run's status files and gate files, deduplicated by `(component, change)`, keeping the first run id and a count.

### D4. Framework requests (item 26)

* Request schema (runner step 7, integrator skill, `docs/manifest-schema.md`): `to` may also be `framework`, with a required `component` in `planner | runner | integrator | monitor | gate | setup | docs`. `path` is the framework file when known, else empty.
* A framework request never blocks a session (`priority` is always `normal`) and is never applied during the build: the framework is outside every `owned_paths`.
* The integrator lists framework requests under their own heading in its wave summary. `build_verdict` prints a count (`FRAMEWORK_REQUESTS: n`) and the ledger holds them.
* Planner rule: every build's final docs or observations session gets a framework table whose rows the gate checks against the ledger's `requests.framework` (one row per request). The owner copies those rows to the framework backlog, citing the build and run.
* Platform-limit rows also go to the item 25 reference when it exists.

### D5. Monitor hand-off and lessons (P5, item 31)

* **Monitor section 0, new step:** if `build_ledger.json` exists, read it first and report one block: build verdict, waves not passed with their last run, budget used (`budget.total` of `max_repairs`), open sessions with `progress_next` / `wait_id`, uncommitted files, open requests. Then check it against the live run state (`jobs runs list`); a run newer than `generated_by_run` means the ledger is stale, so say so and read that run's files directly.
* **Monitor budget:** read `budget.total` instead of counting from chat or memory.
* **Lessons (item 31):** a lesson that changes how the monitor decides goes into its report as a `to: "framework", component: "monitor"` item, in the escalation that prompted it and in the final report's "Lessons" list. Private notes are a cache, never the only copy.
* **Lessons across monitor sessions** need a file the next session can read. The monitor cannot write workspace files, so they go in a monitor journal committed to Git (decision O1): `<plans_dir>/monitor.journal.json`, append-only entries `{at, monitor_session, run_id, kind: "lesson | action", text}`, a second exception next to the grants file, committed under guardrails 4, 5 and 8. The ledger copies its entries into `monitor_journal`. After a journal push, the monitor's next repair of a run starts at `w<w>_sync`, never `w<w>_integrate`: the integrator never pulls, so its push would be rejected.

## Decisions (owner, 2026-12-19: recommendation accepted for each)

| # | Question | Options | Decision |
|---|---|---|---|
| O1 | Where do monitor lessons live between monitor sessions? | A: a monitor journal committed to Git (`<plans_dir>/monitor.journal.json`, append-only, a second exception next to the grants file; the ledger copies its entries). B: only in escalations and the final report; the owner's brief carries them to the next session | **A**, with one rule: after a journal push, the next repair of a run starts at `w<w>_sync`, never `w<w>_integrate`, because the integrator never pulls and its push would be rejected |
| O2 | Does the owner's own repair count against the monitor's budget? | A: yes (`budget.total`, simple, conservative). B: only monitor actions, which needs the journal (O1-A) to attribute them | **A** now; revisit B once the journal (O1-A) ships |
| O3 | Add `checked_at` to `wave_<w>_gate_result.json`? | Yes / no (mtime only) | **Yes** (phase 2): mtime changes when files are copied or restored |
| O4 | Human-readable copy? | A: JSON only. B: also `build_ledger.md` | **A**: JSON only; the monitor renders it |

## Work breakdown

Each phase is one commit with tests; the framework suite must pass on a clean copy after each.

| Phase | Change | Files | Tests / checks |
|---|---|---|---|
| 1 | `build_ledger.py`: pure `compute_ledger(manifest, status_root, runs, current_run) -> dict` and helpers (D3) | `src/notebooks/build_ledger.py` (new) | `tests/test_build_ledger.py` (new): latest wins, pass-then-fail, stale wave, archived waves ignored, unreadable files reported, budget counts, request dedupe, uncommitted credit |
| 2 (done 2026-12-21 on `mg-genie-build-waves-level5-prereqs`: `gate_helpers.utc_now_iso`, gate result `checked_at`; tests `test_utc_now_iso_is_the_ledger_checked_at_format`, `test_checked_at_beats_mtime`) | Gate writes `checked_at` (O3) | `src/notebooks/wave_gate_check.ipynb`, `gate_helpers.py` if the result is built there | existing gate tests plus a field test |
| 3 (done 2026-12-21 on `mg-genie-build-waves-level5-prereqs`: `jobs_api.list_runs`; `build_ledger.api_runs` / `refresh_ledger`; `build_verdict` and, per replay amendment 1, each `w<wave>_gate` rewrite the ledger inside a warn-only `try`; verdict adds `build` to `build_verdict.json` and the second line to the exit value. 289 tests pass. Replay with the live Jobs API on a `/tmp` copy of Build 2's status root matched the 2026-12-19 replay: 2-18 and 2-19 never run, 5 fresh runs + 4 repairs = 9. Not yet run inside a job: scratch instance, validation step 2) | `build_verdict` lists the job's runs (`jobs_api.list_runs`, new, paged), computes and writes the ledger, prints the second line and `FRAMEWORK_REQUESTS: n`; ledger errors are warnings, never a verdict change | `build_verdict.ipynb`, `jobs_api.py` | `tests/test_jobs_api.py` paging; verdict message tests |
| 4 | `to: "framework"` request schema; integrator summary heading; planner observations-table rule | runner and integrator skills, planner skill, `docs/manifest-schema.md` | `tests/test_skill_frontmatter.py`; grep check that all three skills show the same request keys |
| 5 (done 2026-12-21; monitor dry read in validation step 3) | Monitor: section 0 ledger step, budget from ledger, lessons rule, O1 journal with its guardrail exception and the sync-first repair rule; ledger reads the journal into `monitor_journal` | monitor skill, `docs/prompts/repair-failed-wave.md`, `docs/plans/2026-11-03_devin-monitor-requirements.md` | 296 tests passed, including journal refresh, malformed data and path validation; validation step 3 done |
| 6 (done 2026-12-21; `bundle validate --strict` OK, 296 tests) | Docs | `README.md` ("Build ledger" section), `docs/manifest-schema.md`, backlog file states, session summary | `bundle validate --strict` for the framework bundle |

## Validation

1. **Replay on real data (read-only, before any deploy):** run `compute_ledger` against a finished consumer build's status root and its job's run list, writing the result to `/tmp`. Compare with what the owner and monitor reported by hand: waves per run, the build verdict, repairs and fresh runs. Any difference is a bug in the rules, or a gap the plan has to name.
2. **Scratch instance:** deploy a separate instance (`instance_suffix=-ledger-test`) from the framework working copy with a three-wave smoke manifest, then: (a) a clean pass gives `BUILD_COMPLETE` with one run; (b) a forced gate failure, then a fresh run from that wave, gives `BUILD_COMPLETE` over two runs and `fresh_runs: 1`; (c) a repair adds `repairs: 1`; (d) a session with a `to: "framework"` request shows up once in the ledger even after two runs; (e) a run cancelled before its verdict is picked up by the next verdict.
3. **Monitor dry read:** a level 1 monitor session on the scratch instance reports the section 0 ledger block correctly and flags a stale ledger after a run it did not see.

## Where and when to build it

* `build_verdict.ipynb` and `wave_gate_check.ipynb` are read live from the Git folder every build instance runs from, so changing them on a branch that a running build uses changes that build mid-run. Build this in a separate Git folder of the framework repository, on its own feature branch (for example `mg-genie-build-waves-build-ledger`), and deploy the scratch instance from that folder.
* Base the branch on `main` after the current consumer build branch (which carries batch A) is merged. If work starts earlier, base it on that branch's head and open the pull request only after that branch merges.
* Phases 1 and 4 have no effect on running builds (new module, skill text that reaches builds only after a setup run) and can start any time in the separate folder.

## Replay results (2026-12-19, validation step 1)

The D3 rules were run read-only (scratch Python, output in `/tmp` only) against a consumer build's status root (6 run folders, 20 runnable waves, 30 archived) and the build job's run list (17 runs, 6 of them in this build).

* **Verdict:** `BUILD_INCOMPLETE: waves 2-18, 2-19 not passed (never run)`; waves 2-0 to 2-17 latest `pass`. Matches the owner's and monitor's state.
* **Waves per run:** each of the five waves that needed a second run (2-0, 2-4, 2-12, 2-15, 2-17) shows history `fail, pass` across two runs, with the passing run and commit. Matches the gate files read by hand.
* **Budget:** 5 fresh runs + 4 repairs = 9. A hand count in a hand-off brief the same day said 8, and the monitor's own count earlier in the build skipped the owner's first fresh run. This is the error D3 and O2 remove.
* **No unreadable files, no stale waves, no framework requests** (expected: the request type does not exist yet).

Amendments found by the replay (fold into the phases):

1. **A repair can skip `build_verdict`.** The last repair re-ran a wave through `w<w>_gate_check` but not `build_verdict`, so the run kept its original FAILED verdict (and `build_verdict.json` its old message) although the wave's gate now passes. A ledger written only by `build_verdict` would be stale after such a repair. Change: `w<w>_gate_check` also rewrites the ledger (as P5 first proposed), and the ledger records `generated_by_task`. The monitor treats a gate result newer than the ledger as "stale ledger", and the repair guide says to include `build_verdict` in every repair (phase 3, phase 5).
2. **String requests.** Two session status files hold `requests` entries that are plain strings, not objects. The ledger keeps them as `{to: "owner", change: <string>}` and adds a ledger problem; the runner and integrator skills should say requests are always objects (phase 1, phase 4).
3. **A pass without a commit.** One wave passed with `commit_sha: ""` (nothing to commit). The ledger stores `null` and does not treat it as a failure (phase 1 test).
4. **mtime ordering was right here** because repairs rewrite gate files in place; `checked_at` (O3) is still needed for copied or restored folders.

## Scratch instance results (2026-12-21, validation step 2)

Instance `-ledger-test` (build job `1052851126757513`, setup run `612771506768937`), project `scratch/spike-ledger-test`: waves 0-2, one session each. Session 01 raises one fixed `to: "framework"` request; session 02 ends `blocked` while `out/force_fail.txt` exists. The jobs run the notebooks live from the framework Git folder, so the fixes below reached the instance without a redeploy.

| Step | Run | Result |
|---|---|---|
| Forced gate failure | A `776978311859800` (switch on) | w0 pass, w1 gate fail (02 blocked), w2 excluded, `BUILD_FAILED`. Ledger `BUILD_INCOMPLETE`, not_passed w1 fail + w2 not run, budget 0/0/0, 02's owner request open |
| (c) repair | Repair `338856072316018` of A (switch removed; `w1_sessions` + dependents) | Ledger `repairs: 1`. The wave still failed: the repair kept 02's SUCCESS iteration and re-ran nothing (item 7), and the gate said so |
| (b) fresh run from the failed wave | B `1117216939049401` (`only` = w1, w2, `build_verdict`) | `BUILD_PASSED` (w0 disabled). Ledger `BUILD_COMPLETE: 3 wave(s) passed across 2 run(s)`, w0 from A, w1/w2 from B, `fresh_runs: 1`, `repairs: 1` |
| (a) / (d) clean pass, request dedupe | C `405611707415644` (full run) | `BUILD_PASSED`. One framework entry, `count: 2` (runs A and C; B did not run 01) |
| (e) cancel before the verdict | D `97620527512467`, cancelled after `w0_gate_check`; then verdict-only run `614902003753498` (`only` = `build_verdict`) | `w0_gate` already added D to the ledger (amendment 1), with no end time yet. The verdict-only run (`BUILD_WARNING`, nothing checked) rewrote it: D `CANCELED`, end time equal to the Jobs API's, budget 3 fresh + 1 repair = 4, `BUILD_COMPLETE` across 4 runs, framework `count: 3`. The verdict-only run wrote no status files, so it is not counted as a build run |

(a) as written (one clean run, one-run ledger) is covered by Run C on a build that already had runs; a one-run `BUILD_COMPLETE` was not tested separately.

**Hand check.** Recomputed without `build_ledger.py`, from the run folders and `runs/get` (`include_history`): member runs, kind, start and end time, result, waves per run, per-wave history, budget, verdict and framework count all match the final ledger.

Defects found and fixed (branch `mg-genie-build-waves-level5-prereqs`, 294 tests):

1. Framework request counted twice in one run: the wave gate file repeats its sessions' requests. Now counted once per run.
2. A running run's `end_time` of 0 became `1970-01-01T00:00:00Z`. `iso_utc(0)` now returns `None`.
3. `build_verdict.json` had no `checked_at`. Added.
4. The verdict advised "repair from wN_integrate (or wN_sessions / wN_gate)" for a blocked session, which re-runs nothing. It now reads the session status files and advises a fresh run with `only` for `blocked` / `fail` sessions (`gate_helpers.FRESH_RUN_STATUSES`; empty it when item 7 ships).

Open findings (not fixed):

* `build_verdict` has no `max_retries`, so serverless retried each deliberate `BUILD_FAILED` once (4 attempts over Run A and its repair). Fixed in `waves_manifest.make_verdict_task`: `max_retries: 0` and `disable_auto_optimization: true` (serverless auto-optimization retries even without a retry policy); reaches an instance at its next setup run. Checked live: after setup run `744920039811819`, forced-fail run `430525725558155` (w1, w2, `build_verdict`) ended with one `build_verdict` attempt, `BUILD_FAILED` with the fresh-run advice for blocked session 02 (Run A had 2 attempts, 4 with its repair).
* Wave `history` is per run, not per repair attempt: Run A's wave 1 shows one `fail` after the original attempt and the repair.
* **A cancelled Genie Code task keeps working.** Session 02 in Run D wrote `02.json` (`pass`) at 13:23:54, about 80 s after the run was cancelled and 12 s after the last ledger write. The ledger still shows D's session 02 `in_progress` until the next refresh. The ledger is right for the files it read. `docs/prompts/repair-failed-wave.md` now has a "Cancelled runs" section (wait for the sessions to stop, re-read their status files, refresh the ledger with an `only=["build_verdict"]` run); the monitor skill's decision table has a matching `CANCELED` / `TIMEDOUT` row (no repair or run until no status file has changed for 10 minutes).

## Monitor dry read results (2026-12-21, validation step 3)

Read-only, level 1, following monitor skill section 0 step 9 on `-ledger-test` (no runs started, no files written). Done by Genie Code from scratch Python, not by an external monitor session.

**Section 0 ledger block (as reported):** generated by `430525725558155` / `build_verdict` at 22:01:39Z. `BUILD_INCOMPLETE`: wave 1 `fail` (last run `430525725558155`). Budget `4 fresh + 1 repair = 5` of `max_repairs` 3. Open session `02` (wave 1, `blocked`: force_fail switch, no `progress_next` / `wait_id`). Uncommitted: none. Open requests: one owner request (remove `out/force_fail.txt`). Framework requests: one (docs, `count: 3`). Journal: empty. Problems: none.

**Cross-checks against live state:**

* Latest gate per wave from the files: w0 `pass` (D), w1 `fail` (`430525725558155`), w2 `pass` (C). Matches the ledger. `02.json` in the last run says `blocked` with the same reason.
* Repairs from `runs/get` with `include_history`: one `REPAIR` (`338856072316018` on A), none elsewhere. Fresh runs after the first matching run: B, C, D, `430525725558155` = 4. Budget matches.
* Freshness: no job run started after `generated_by_run`, and no run folder has a file newer than `generated_at`. Correctly not stale.
* Stale check: replayed the same rule against an older snapshot (generated by C at 13:02Z). It flagged runs D, `614902003753498` and `430525725558155` as both newer runs and newer files, so the monitor would read those folders directly.

Open findings:

* The stale case was simulated against an older snapshot, not observed live. A live check needs a run that starts after the ledger was written.
* `jobs list-runs` returns no `repair_history`; the budget fallback needs `runs/get` with `include_history`. Fixed: the monitor skill's fallback names `databricks jobs get-run <run_id> --include-history -o json` (checked on run A: `ORIGINAL`, `REPAIR 338856072316018`).
* Verdict-only run `614902003753498` writes no gate or sync file, so it is not a build run and not counted in the budget, although the monitor started it. Decided 2026-12-21: refresh runs (`only` = `["build_verdict"]`) do not count against `max_repairs`. They run no session, change no code and write no gate or sync file, so the ledger already excludes them and the hand count agrees. Limits instead (monitor skill section 4, new row): levels 2-4 only, no build run active, at most one per stale ledger, escalate if still stale, list each in the report.
* The owner request for `out/force_fail.txt` stays open after the file was moved to the trash: requests close only when a later run of the session stops raising them.

## Out of scope

* Item 7 / P1 (repairs re-run blocked sessions): separate plan; the ledger simply reflects whatever runs happen.
* P6 (`protected_resources`): the ledger does not enforce protections.
* Item 32 (level 5 monitor): deferred; it depends on this work.
