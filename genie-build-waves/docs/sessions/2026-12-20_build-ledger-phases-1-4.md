# 2026-12-20 Build ledger phases 1 and 4

**Plan:** `docs/plans/2026-12-19_build-ledger-handoff-plan.md` (backlog items 12, 26, 31 and P5).
**Branch:** `mg-genie-build-waves-build-ledger`, in a separate Git folder (`/Users/matthew.giglia@databricks.com/mbp-framework`, sparse checkout of `genie-build-waves/`), branched from the consumer build-2 branch head `07a5669` because batch A is not on `main` yet. Open the pull request after that branch merges. The `mbp` Git folder that running build instances read from was not touched.

## Problem

Build-level state (which run passed which wave, repairs and fresh runs used, what a new monitor needs) was rebuilt by hand from gate files, and framework lessons had no request target. Phases 1 and 4 are the parts that do not change any job notebook, so they can be built while a consumer build is running.

## Changes

* **Phase 1, `src/notebooks/build_ledger.py` (new):** `read_status_root` (reads every run folder, never writes), `runs_from_api` (Jobs `runs/get` payloads with `include_history`), pure `compute_ledger` (plan D2/D3: latest gate result wins per wave, `checked_at` before mtime, `stale` when the sessions differ from the manifest, archived waves ignored, `BUILD_COMPLETE` / `BUILD_INCOMPLETE`, budget = fresh runs + repairs, open sessions, uncommitted files of waves not passed, open and framework requests, branch commits, problems), `ledger_verdict_line`, `framework_requests_line`, `write_ledger` (temp file and rename). Replay amendments are in: plain-string requests become owner requests plus a problem (reported in every run, also in passed waves); a pass with an empty `commit_sha` stores `null`.
* **Phase 1, `tests/test_build_ledger.py` (new, 21 tests):** latest wins across runs, pass-then-fail, all passed, `checked_at` over mtime, stale wave, gate sessions as list, pass without commit, unreadable file, non-member runs, uncommitted files, passed waves leave nothing open, framework dedupe across runs, string requests (open and passed waves), framework request without component, no API data, missing status root, write round trip, status-root filtering, and a check that the runner and integrator skills list the same components as the module.
* **Phase 4, request schema (item 26):** runner skill step 7: `to` may be `framework` with a `component` (`planner`, `runner`, `integrator`, `monitor`, `gate`, `setup`, `docs`), always `priority: normal`, never a reason to stop `blocked`, never applied during the build; requests are always objects. Integrator skill: keeps framework requests with their component, turns plain-string requests into owner requests, framework requests never fail the gate, and the final response lists them on their own line. Planner skill: new tip "Route framework lessons" (final observations session with one framework-table row per ledger entry, gate line checks the count; until the job writes the ledger, read the gate files). README repair step 5 explains framework requests.

## Checks

* Full framework suite on a clean `/tmp` copy: **259 passed** (238 before + 21 new).
* Mutation check: making the ledger take the oldest gate result, counting the first run as a fresh run, or dropping the stale rule each made tests fail (4, 4 and 1).
* Read-only replay of the module on a real consumer build (6 runs, 20 runnable waves, 30 archived): identical to the 2026-12-19 scratch replay. `BUILD_INCOMPLETE` (2 waves never run), 5 waves `fail, pass` across runs, budget 5 fresh runs + 4 repairs = 9, the same 4 repair ids, and 2 plain-string request problems from one session. Output written to `/tmp` only.
* The gate notebook only prints `requests` and never checks `to`, so `to: "framework"` cannot fail a gate (read `wave_gate_check.ipynb`).

## Decisions

* Branch from the build-2 branch, not `main`, so batch A and the plan are included; the pull request waits for that branch.
* Nothing calls `build_ledger.py` yet. Phase 3 wires it into `build_verdict` and each `w<w>_gate_check` (replay amendment 1); phase 5 adds the monitor ledger step and journal.
* `write_ledger` uses `os.replace`; check that rename works on workspace files in phase 3 before relying on it there.

## Files modified

* `src/notebooks/build_ledger.py` (new)
* `tests/test_build_ledger.py` (new)
* `src/skills/genie-build-session-runner/SKILL.md`
* `src/skills/genie-build-wave-integrator/SKILL.md`
* `src/skills/genie-build-planner/SKILL.md`
* `README.md`
* `docs/plans/2026-12-19_build-ledger-handoff-plan.md`, `docs/plans/2026-11-15_framework-backlog.md` (status)
* `docs/sessions/2026-12-20_build-ledger-phases-1-4.md` (this file), `docs/sessions/INDEX.md`
