# genie-build-waves framework backlog

**Status:** open backlog, not scheduled. Each item has a proposed decision (adopt / defer / drop) for the owner to confirm.
**Date:** 2026-11-15 (items first reported 2026-10-31 by a consumer project's fourth build; see `docs/sessions/2026-11-15_framework-backlog.md` for the source)
**Scope:** framework changes found by running real builds. Each item is independent; pick and order them.

State on `main` is as of the date above.

## Summary

| # | Item | State on `main` | Proposed | Before a new level 4 project? |
|---|---|---|---|---|
| 1 | Freshness is measured from the run start | Planner rule done 2026-11-15; gate change open | Adopt | Done (planner) |
| 2 | Tracked gate waivers and gate preconditions | Planner guidance done 2026-11-15; `waivers` block open | Adopt (planner guidance now, `waivers` block later) | Done (planner) |
| 3 | Owner-interactive steps | Planner list done 2026-11-15; `owner_steps` field open | Adopt (planner list now, `owner_steps` field later) | Done (planner) |
| 4 | Sessions cannot edit dashboard objects | Open | Adopt (planner guidance) | Only if the project has dashboards |
| 5 | One request schema and routing to later sessions | Schema and grouping done 2026-11-15; warn/fail option open | Adopt | Done (schema) |
| 6 | Non-standard session status values | Partly | Adopt (small) | Optional |
| 7 | Failed or blocked sessions end SUCCESS | Documented; design note; monitor handles it with fresh runs (2026-11-25) | **Adopt** (raised 2026-11-25 after a consumer build: biggest remaining monitor-autonomy gap). Amended 2026-12-15 by [P1](2026-12-13_build-efficiency-proposals.md#p1-blocked-on-an-unowned-file-must-be-re-runnable-by-a-repair): `blocked_on: unowned_path` must also fail the iteration; interim skip-passed fresh-run mode | No, but next framework build |
| 8 | Error patterns that match the redaction placeholder | Open | Adopt (planner note) | Only if telemetry gates are used |
| 9 | Tooling versions (CLI, Node) | Partly | Defer | Only for JS projects |
| 10 | Owner decisions recorded in Git (added 2026-11-25) | Open | Adopt (design) | No |
| 11 | Machine-checked wave preconditions (added 2026-11-25) | Open | Adopt (design) | No |
| 12 | No build-level verdict across runs (added 2026-11-25) | Open | Adopt; build together with [P5](2026-12-13_build-efficiency-proposals.md#p5-monitor-hand-off-file) (monitor hand-off file = this ledger plus uncommitted files and repair budget) | No |
| 13 | Repair guide still says a repair reruns a failed session (added 2026-11-25) | Open | Adopt (small, docs) | Yes: it contradicts the monitor skill |
| 14 | A fresh run discards finished, freshness-checked evidence (added 2026-12-18) | Open | Adopt (monitor rule now; gate `fresh_since` with item 1) | Yes: the monitor rule |
| 15 | Long external work outlives a session (added 2026-12-18) | Open | Adopt (runner and planner rules now; poll task later) | Only if the project runs long evals or jobs |
| 16 | Tests that list registered items block the session that adds one (added 2026-12-18) | Open | Adopt (extends P2) | No |
| 17 | Owner commits during a run race the integrator (added 2026-12-18) | Open | Adopt (design) | No |
| 18 | Authorizations drift between the manifest and the job (added 2026-12-18) | Open | Adopt (warning) | No |
| 19 | Gate checks that pass on empty or not-yet-registered evidence (added 2026-12-18) | Open | Adopt (planner rules) | Yes (planner docs, small) |
| 20 | Monitor cannot read its UC skill, silently (added 2026-12-18) | Open | Adopt (extends P4) | Yes (small) |
| 21 | Re-runs repeat one-time side effects (added 2026-12-19) | Open | Adopt (planner and runner rules now; prior-status input with P1) | Yes, if sessions publish or release |
| P1-P8 | Build efficiency proposals from Clean Rooms SDK Build 2 (added 2026-12-15) | P2, P4, P8 done 2026-12-15 (branch `mg-genie-build-waves-efficiency-p2-p4-p8`); P1, P3, P5, P6 open; P7 deferred | Decided: see [2026-12-13_build-efficiency-proposals.md](2026-12-13_build-efficiency-proposals.md#decisions-2026-12-15) | P3 recommended before the next build in a shared folder |

## 1. Freshness is measured from the run start

`src/notebooks/wave_gate_check.ipynb` compares app deployments, job runs, pipeline updates and table commits with the build run's start (`check_app`, `check_job`, `check_pipeline`, `check_table`, all take `run_start`). A fresh run started with `only` (README "Fresh runs") fails every `require_fresh_deployment` target that was deployed or written in the earlier run and not again in the fresh one, even when the data is minutes old. Repairing the original run passes.

This matters more now that the level 4 monitor starts fresh runs (monitor skill section 8 step 4). A fresh run from the failed wave re-runs that wave's sessions, so targets they redeploy are fresh. Targets deployed by an earlier wave, or written only by an outside schedule, are not.

Proposed:

* **Now (planner):** a runtime target with `require_fresh_deployment: true` must be deployed or written by a session in the same wave. Otherwise set `require_fresh_deployment: false` and check something else (row counts, columns, a recent timestamp column).
* **Later (gate):** measure freshness from the wave start (first `w<wave>_sync` or `w<wave>_sessions` task start in this run), or add a per-target `fresh_since` (`run_start` | `wave_start` | ISO timestamp). Document the repair-the-original rule in the README until then.

## 2. Gates that depend on outside conditions

Some gate lines cannot be met for reasons outside the code: data that only exists under a business condition (for example no rows because nothing happened today), a span emitted only on one branch of the logic, a job that has never succeeded. The only way through today is hand-editing a status file under `.build-status/<run>/` (not in Git) and noting it in the manifest. A level 4 monitor cannot do that (manifest and plan edits are stop conditions), so every such line becomes an escalation.

Proposed:

* **Now (planner):** write the precondition into the gate line ("if X, then Y; otherwise evidence Z") and a fallback evidence path in the plan. Never gate on a job with no known-good run.
* **Later:** a manifest `waivers` block (`wave`, `gate_line` or target, `waived_by`, `reason`, `request_id`, `expires`) that the gate applies and reports as `waived`, not `pass`, in the gate file and the build verdict.

## 3. Owner-interactive steps

Unattended Genie Code tasks are refused for some operations: creating an app and some app updates (`Invalid delegation claim`), `bundle run` of jobs that change grants, account group changes, `bundle destroy`, file and folder deletes. Each costs a repair cycle when a session discovers it at run time. The planner skill's "Owner-only steps" tip covers only destroy and deletes.

Proposed:

* **Now (planner):** list the known-refused operations; plan them as `manual_prereqs` (before the wave) or as owner steps with exact commands and a verification, never as session work.
* **Later:** a session field such as `owner_steps: [{when: before|after, commands: [...], verify: ...}]` that setup renders into the plan header and the integrator checks for evidence before failing the session.

## 4. Sessions cannot edit dashboard objects

A `.lvdash.json` stored as a dashboard workspace object cannot be edited as a file, and a Lakeview API write replaces the whole definition.

Proposed (planner): dashboard edits are owner steps, or one dedicated session with an approved API path. The integrator notes requests that target a dashboard object.

Evidence (2026-12-18, consumer build 2): a session that generates a dashboard could not write the rendered `.lvdash.json` into its Git folder: `dashboards_write` rejects token SQL (`${...}`), file tools cannot edit the object, and a Lakeview `PATCH` does not change the Git file. The owner imported the file with the workspace import API (format `AUTO`), which reads back byte for byte, twice in that build. Proposed addition: either a session authorization for a workspace import of a named `.lvdash.json` path, or an integrator step that imports rendered dashboard files listed in a session's status.

## 5. One request schema and routing to later sessions

The runner skill's status example uses `{path, change, why}` for `requests`; the integrator skill's gate file uses `{from, path, change}`. Sessions also wrote other shapes (`{to, path, ask}`, `{to, what}`, `{to, text}`). A request addressed to a later session reaches it only if a person edits that session's plan, which a level 4 monitor may not do.

Proposed:

* **Now:** one schema in both skills: `{from, to, path, change, why, priority}`.
* **Later:** the integrator lists open requests per target session in the wave summary, and warns (or fails, by manifest option) when a request names a later session whose plan or `context_notes` does not mention it. Requests against files no session may edit (for example the project memory file) are listed separately for the owner.

## 6. Non-standard session status values

Sessions sometimes write `done` or `completed`. Only `pass`, `fail`, `blocked` and `error` are final (`session_outcome` in `session_status.py`); anything else counts as incomplete, so a continuation pass re-runs the session, and if it is still not final the gate reports it as `error`. That is safe but costs a session run.

Proposed: the runner skill states the allowed values explicitly next to its status example; optionally the integrator names the fix ("use `pass`") when it sees `done` or `completed`.

## 7. Failed or blocked sessions end SUCCESS

A session that writes `fail` or `blocked` still ends its `for_each` iteration SUCCESS, so repairing `w<wave>_sessions` re-runs nothing. README "Why not repair?" documents it, the level 4 monitor starts a fresh run instead (monitor skill section 8 step 4), and `2026-11-15_failing-session-iterations-design.md` describes how to make such iterations fail.

Proposed (updated 2026-11-25): **adopt**, as the next framework change after the current consumer build finishes. Evidence from that build: a gitignored overrides file was fixed by the owner, the owner asked for a repair from `w<w>_sessions`, and the monitor had to stop and ask because that repair would rerun nothing; the fix cost a round trip with the owner even though the cause was gone. The 2026-11-25 monitor rules (fresh run for owner fixes outside Git, goal over mechanism) work around it; making a `blocked` / `fail` iteration end FAILED would let a plain repair rerun the session and remove the repair-versus-fresh-run distinction for people and monitors.

Before building, decide from the design note:

* **How the iteration fails.** The Genie Code task itself cannot set its own outcome, so either a small per-iteration check task (for_each inner task becomes runner + check) or `find_incomplete` treats `blocked` / `fail` as incomplete and routes them to the continuation pass.
* **Cascade.** A failed iteration must still let the integrator and gate run (`run_if` on the integrator, or the If/else pattern already used after the gate) so the wave reports why it failed.
* **Budget.** Repairs that now rerun sessions count against the monitor's `max_repairs` exactly like fresh runs do.
* **Test it** with a scratch instance (a second genie-build-waves instance on a test manifest), since the job graph changes.

## 8. Error patterns that match the redaction placeholder

A project's telemetry error pattern such as `api_token=[A-Za-z0-9]{8,}` also matches the redacted form `api_token=REDACTED`, so every redacted line is a false positive. `DEFAULT_IGNORE_PATTERNS` in the gate notebook does not have the problem (it only ignores app shutdown noise).

Proposed (planner and examples): use a negative lookahead, for example `api_token=(?!REDACTED)[A-Za-z0-9]{8,}`, or add the placeholder to `ignore_patterns`.

## 9. Tooling versions

An integrator once ran a Databricks CLI older than the bundle's fields required (`workspace.sync_mode` needs v1.23.0), and downloading a newer CLI was blocked. On serverless, `npm` and `npx` were broken symlinks; a working route was `pip install nodejs-wheel-binaries` plus `npm-cli.js`. The smoke job's `capability_probe` checks CLI access, not its version.

Proposed: defer. When picked up, add the CLI version (and, for JS projects, a working Node route) to `capability_probe`, and a planner note on toolchain setup.

## 10. Owner decisions recorded in Git

An owner decision that changes a wave's outcome (defer a blocked session, accept a gate line, waive a check) is applied today by hand-editing `.build-status/<run>/<session>.json` in the workspace. An external monitor never writes workspace files (guardrail 2), so every such decision needs a person or an agent with workspace access, and the change is invisible in Git history. In a 2026-11-25 consumer build, deferring a UC Pages session (no Discover domain) needed a workspace edit by another agent before the monitor could repair.

Proposed:

* A tracked file, by default `<plans_dir>/owner_decisions.json`, next to the monitor grants file: entries `{wave, session_id, decision: "pass_deferred" | "waive_gate_line" | "waive_check", gate_line or check, reason, decided_by, request_id, expires_build}`.
* The monitor may commit an entry only when the owner states the decision in their reply (quoted in the commit message), never on its own; an `authorization_policy` switch (`monitor_may_record_decisions`) turns this on.
* The integrator and gate apply entries for the current build: a deferred session counts as `pass` with `deferred: true`; a waived line is reported as `waived`, not `pass`, in the gate file and the build verdict (folds in item 2's `waivers` block).
* `validate_manifest` checks the file's shape; setup prints the active decisions.
* With this, the monitor repairs from `w<w>_sync` (the sync pulls the decision) instead of waiting for a workspace edit.

## 11. Machine-checked wave preconditions

`manual_prereqs` are prose. When one is not met, the wave's sessions discover it at run time, after 5-10 minutes per session, and end `blocked`. In the 2026-11-25 consumer build two waves stopped that way: no Discover domain for a UC Pages session, and an agents bundle's overrides file naming a schema that did not exist (it was created by an earlier wave under another name).

Proposed:

* An optional per-wave `preconditions` list of machine checks, each `{name, check, hint}`, where `check` is one of a small set: `uc_object_exists` (catalog / schema / table / volume name), `discover_domain_exists` (name or id), `file_exists` (relative to `build_root`, gitignored files included), `json_value_matches` (file, key, `uc_object_exists` of its value), `bundle_validates` (bundle path, target).
* A `w<w>_preconditions` notebook task between `w<w>_synced` and `w<w>_sessions` (like the sync task: never raises, writes `wave_<w>_preconditions.json`, sets a task value). A failed check excludes the wave's sessions and `build_verdict` reports `PRECONDITION_FAILED: <name>: <hint>` within seconds.
* The monitor's decision table gets a row: a failed precondition is an owner step (escalate with the hint), or, when the owner then fixes it, a repair from `w<w>_preconditions` (no session ran, so a repair is enough).
* Values that must not be committed (catalog names, schema names) are read from the files the check names, so manifests stay workspace-neutral.

## 12. No build-level verdict across runs

`build_verdict` judges only the waves in its own run. A build that needs a fresh run reports, at the end, something like `BUILD_PASSED: 3 wave gate(s) passed (8 disabled wave(s) skipped: 0-0 ... 0-7)`: it is true for that run, but nothing states that the build as a whole passed, or which run passed which wave. In a 2026-11-25 consumer build the 11 waves passed across three runs and one repair, and the monitor had to assemble the build-level answer from each run's gate files by hand.

Proposed:

* A build ledger in Git or the status root (for example `<status_dir>/build_<build>.json`), keyed by manifest `build`: for each runnable wave, the latest gate result, the run and repair that produced it, the wave commit, and the time. Each `w<w>_gate_check` (or `build_verdict`) updates it; a wave's newer result replaces the older one.
* `build_verdict` reports two lines: the run verdict (today's) and a build verdict over the ledger: `BUILD_COMPLETE` when every runnable wave of the build has a latest `pass`, otherwise `BUILD_INCOMPLETE: waves <ids> not passed` (with the run that last tried each).
* Waves marked `archived` are excluded; a manifest change that adds or renumbers waves resets their entries.
* The monitor's final report and the PR description quote the build verdict, not a single run's.
* Edge cases to decide: a wave that passed in an earlier run but whose later rerun failed (latest wins, so the build is incomplete); ledger location in `workspace` mode; concurrent repairs (one run at a time already).

Evidence (2026-12-18, consumer build 2): the build had five runs by wave 2-15. The monitor skill treats `max_repairs` as a total, but each fresh run starts with an empty repair history in the job, so the remaining budget lived only in the monitor's chat and the owner's messages, and was stated per run more than once. Proposed addition: the ledger (with P5) counts repairs **and** fresh runs per build, and the monitor reads its remaining budget from it.

## 13. Repair guide still says a repair reruns a failed session

`docs/prompts/repair-failed-wave.md`, "Which tasks to rerun", row "A session (code, plan, or manifest fixed)", says to repair with `rerun_tasks` `w<w>_sessions`, `w<w>_integrate`, `w<w>_gate`. A session's `for_each` iteration ends SUCCESS even when its status is `blocked` or `fail` (item 7), and a repair keeps SUCCESS iterations, so that repair reruns no session: the integrator and gate re-read the same status and the wave fails again, using a repair. The monitor skill (section 5 note, section 8 step 4, section 4 owner-fix row) already says to start a fresh run from `w<w>_sync` instead; following the repair guide, an owner gave exactly this instruction in a 2026-11-25 consumer build and the monitor had to stop and ask.

Proposed (docs only; adopt now, before item 7 changes the behavior):

* Split the row: "A session that ended `fail` / `blocked` and must run again" -> start a **fresh run** with `only` = that wave's tasks from `w<w>_sync`, every later wave's tasks and `build_verdict` (link the "Fresh runs" section; counts like a repair for a monitor); "A session that ended `error` or timed out (its iteration failed)" -> the existing repair from `w<w>_sessions`.
* Add the owner-decision case: a status file set to `pass` by the owner (no session needs to run again) -> repair from `w<w>_integrate`.
* Point to the monitor skill's "Goal over mechanism" rule so owners describe the outcome they want.
* When item 7 ships (failed iterations fail), switch the first row back to a plain repair and update the monitor skill in the same change.

## 14. A fresh run discards finished, freshness-checked evidence

Item 13 tells the monitor to start a fresh run when a session ended `blocked` or `fail`, and item 1 notes that freshness is measured from the run start. In a 2026-12-18 consumer build the two collided. A wave's gate required an evaluation "started after the build run started" (a gate-text check, not a `require_fresh_deployment` target). The session was blocked after its 251-question Genie evaluation outlived the session. The evaluation then finished, the owner pushed a fix for the other cause, and the monitor followed item 13 and started a fresh run. The finished evaluation no longer counted, and the session started a new one (about 2.5 hours). A repair from `w<w>_sync` would have kept it, but a repair does not re-run a blocked session (item 7). So neither documented path fits: a repair re-runs nothing, and a fresh run throws away the evidence.

Proposed:

* **Now (monitor skill and repair guide):** before a fresh run, check whether the failed wave holds finished evidence that a freshness rule ties to this run (gate text with "after the run started", `require_fresh_deployment` targets written in this run). If it does, prefer keeping the run: the owner sets the blocked session's status to `in_progress` (with `progress.next`) and repairs from `w<w>_sync`, so the repaired `w<w>_find_incomplete` lists the session and `w<w>_continue` resumes it in the same run (see item 15). This path follows from the task graph and has not been tested yet; try it on a scratch instance first. Name the evidence and the trade-off in the escalation.
* **Later (gate):** apply item 1's `fresh_since` (`run_start` | `wave_start` | build start from the item 12 ledger) to gate-text freshness too, with the gate session given the value instead of computing "run start" itself.
* Becomes simple once item 7 / P1 ship: a repair then re-runs blocked sessions in the same run.

Second instance (2026-12-18, same build, wave 2-17): a session published a release, then was blocked on unowned version pins. The monitor's fresh run re-ran the session, which rebuilt and re-released the same version; the release check refused the rebuild. See item 21.

## 15. Long external work outlives a session

A session that starts long external work (a Genie evaluation of 251 questions at about one per minute, a long job run, a pipeline full refresh) can run out of session time while the work is still running. In the 2026-12-18 build the session wrote `blocked`, and its `progress.next` said "poll the same eval run, then score". `blocked` is in `FINAL_STATUSES` (`session_status.py`), and the continuation pass (`find_incomplete_sessions`) resumes only non-final statuses, so the resume plan the session wrote was never used.

Proposed:

* **Runner skill (now):** when the session is waiting on external work it started (it holds a run or eval id) and is near its budget, write `in_progress` with `progress.next` naming the id and the remaining steps. Never write `blocked` for this: `blocked` means a person must act. The continuation pass then resumes it in the same run, and freshness (item 14) is kept.
* **Planner skill (now):** estimate external durations in the plan (for example eval questions x observed seconds per question, from the last build's `accuracy_history`). When the estimate exceeds about half the session budget, split the work: one session starts it and records the id, and a later session or wave collects and scores it.
* **Later (job):** an optional non-LLM poll task per session (`wait_for: {kind: genie_eval | job_run | pipeline_update, id_from: status.progress.wait_id, timeout_s}`) between `w<w>_sessions` and the continuation pass, so waiting costs no session time.

Confirmed (2026-12-18): in the next run the same session, at its budget, wrote `in_progress` with `progress.next` naming the eval run. `w<w>_continue` resumed it, polled the eval to `DONE`, scored it, and the wave passed. The runner rule needs no job change; only the runner skill text is missing.

## 16. Tests that list registered items block the session that adds one

P2's warning (done) matches tests to owned source **by name**. It does not catch tests that list or count registered items, which was the most common blocker in the 2026-12-18 build: four sessions were blocked by such a test owned by another session. One added a seventh skill, but a skills-publish test expected six; one added two run-kit plans, but a test requires every plan to be referenced by a manifest a later session owns; and one added a config block, but an example-config test pinned the old file. Each cost a failed gate, an owner or monitor commit, and a repair or a new run.

Proposed:

* Planner skill: list the project's **registry tests** in the manifest (`registry_tests: [{path, lists: "skills/*/SKILL.md" | "plans/**/*.md" | <glob>}]`). A session whose `owned_paths` can add a file matching `lists` must own that test, or its plan names the test change as a request for the owning session.
* `validate_manifest` (warning, like P2): for each registry test, warn when a session can add a matching file and neither owns the test nor has a recorded request for it.
* Optional: P2's `shared_test_paths` covers registry tests by default, with the integrator reporting the edit.

Fifth instance (2026-12-18): the release session bumped the package version, but two older version pins (a bundle template default and a config test) belonged to other sessions. The release passed every other check and was blocked; the monitor bumped the pins in a commit. A version pin is a registry-test case: `registry_tests` should accept `pins: <version source>` as well as `lists: <glob>`.

## 17. Owner commits during a run race the integrator

The integrator never pulls, so an owner push during a run is safe only in the gap after `w<w>_integrate` pushes and before the next wave's `w<w>_sync` starts (one gate's length, often under a minute). A push outside the gap makes the integrator's push fail, or is missed until the next sync. In the 2026-12-18 build the owner made three such mid-run commits (a plan revision and two parts of a cross-session request), and two landed with seconds to spare.

Proposed (pick one):

* **Owner hold:** `w<w>_sync` waits, up to a bounded timeout, while an owner-hold marker exists (`<status_dir>/<run_id>/owner_hold`, or a job parameter the monitor can set), and reports the wait. The owner creates the marker, commits, and removes it.
* **Integrator rebase:** the integrator fetches and rebases onto the remote before it pushes, failing only on a real conflict (reported with the paths).
* Either way, document the safe window in the README until it ships, and relate it to P6 (`blackout_windows`).

## 18. Authorizations drift between the manifest and the job

Session scope and gate text are read from `waves.json` at run time, but `authorizations` are rendered into the job's `for_each` task inputs at setup. In the 2026-12-18 build the owner revised a session's deploy reason in the manifest between runs. The session read the new scope, but its prompt kept the old authorization text until the next setup run, and nothing reported the difference.

Proposed:

* `find_incomplete_sessions` (or the wave gate check) renders each session's authorizations from the current manifest, compares them with the task inputs of this run, and warns: `session <id>: authorizations differ from the job (re-run setup)`. Fail instead when an authorization was **added** in the manifest but is missing from the job (the session would be refused).
* Document in the manifest schema which fields need a setup re-run (task graph, authorizations, inputs) and which are read at run time (scope, gate text, context).

## 19. Gate checks that pass on empty or not-yet-registered evidence

Two gate-design gaps in the 2026-12-18 build:

* A wave's gate ran `EXPLAIN` on dashboard datasets against the **registered** metric views, but a session in the same wave changed the view definitions and re-registration was planned five waves later. The gate failed until the owner registered the views by hand.
* A gate required "one row per KPI tile". The dashboard generator produced no tile of the kind the reader counts, so zero rows met the check, and the agreement rate over zero tiles was 1.0. Three sessions had each built one part (generator, reader, tagged questions), and none tested the feature end to end.

Proposed (planner skill and gate guidance):

* A check on registered or deployed state comes after the session that registers or deploys it, or that wave registers first, or the check reads the committed definitions instead.
* "One row per X" also states the expected count or requires at least one X. A rate or ratio over zero items is reported as "not tested", never as a pass.
* When a feature spans sessions, one session owns an end-to-end acceptance test on the example data, and its gate names that test.

## 20. Monitor cannot read its UC skill, silently

In the 2026-12-15 consumer build the level-4 monitor could not read the monitor skill published to Unity Catalog, and it followed the repository copy instead. The run went on, but the owner could not tell which skill version the monitor was following, and the cause (the OAuth secret's scopes or the service principal's UC grants) is still unconfirmed.

Proposed (extends P4's start checks):

* Section 0 of the monitor skill also reads the published skill (and its version or commit) at start, and reports in the first message which copy is in effect: `UC skill <name>@<version>`, or `repository copy at <commit>: UC read failed with <error>`.
* The requirements doc lists the exact scopes and grants the monitor's principal needs to read UC skills, and the setup or credential check verifies them.

## 21. Re-runs repeat one-time side effects

A fresh run (item 13) or a re-run session starts again from the plan, and the runner skill has no input for what an earlier run of the same session already did. In the 2026-12-18 build a release session published version 0.2.0, then ended `blocked` on two unowned version pins (item 16). The fresh run re-ran the session from the start: it redeployed, which rebuilt the wheel with new zip timestamps (the build was not byte-reproducible), and ran the release job again. The job's "a published version is never changed" check compares whole-file sha256, so it refused the identical-content rebuild, and the wave failed a second time. An earlier session in the same build improvised the missing step and read the earlier run's status by hand ("prior run read").

Proposed:

* **Runner skill (now):** before any side effect (publish, release, register, deploy, start an eval), check whether the target already holds the result, and record each completed side effect in `progress.done` with its evidence (path, version, sha, run id).
* **Planner skill (now):** plans for publish or release steps say how a repeat is detected ("already published with identical content") and require such guards to compare content, not bytes, unless the build is proven byte-reproducible (fixed `SOURCE_DATE_EPOCH`, pinned build backend).
* **Job (with P1's interim mode):** a fresh run passes each re-running session the prior run's status file (`prior_status` input, for example from `skip_passed_from_run=<run_id>`), so `blocked` sessions resume from `progress.done` instead of from scratch, and passed sessions are skipped.

## Done when

The owner has confirmed adopt / defer / drop for each item, with a branch or plan for the adopted ones.
