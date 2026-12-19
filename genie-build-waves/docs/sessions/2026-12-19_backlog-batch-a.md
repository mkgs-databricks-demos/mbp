# 2026-12-19 Backlog batch A: doc and skill rules from consumer build 2

**Branch:** `mg-genie-ontology-build-2-plan` (the Genie Ontology Modeled Knowledge SDK build-2 branch; the owner asked to stay on it). The SDK build-2 run was paused at the owner's request (after wave 2-17 failed) while these changes were made. No code, job graph or manifest changed.

## Problem

The framework backlog (`docs/plans/2026-11-15_framework-backlog.md`) had grown to 32 items. A review found a set of items that are text-only rules in the skills and docs, cost nothing to ship, and would have prevented failures seen in SDK build 2 (waves 2-12 to 2-17): a repair guide that contradicted the monitor skill, a session that wrote `blocked` while waiting on a long evaluation, a fresh run that discarded a finished evaluation and repeated a release, a gate that passed on zero KPI tiles, a monitor that weakened a test assertion and committed as the owner, and no check of whether escalations reach the owner. The backlog file itself said its state column was "on `main`", which was no longer true.

## Changes

| Item | File | Change |
|---|---|---|
| 13 | `docs/prompts/repair-failed-wave.md`, `README.md` | "Which tasks to rerun": the single session row is split into `fail`/`blocked` (fresh run from `w<w>_sync`), `error`/failed iteration (repair from `w<w>_sessions`) and owner-set `pass` (repair from `w<w>_integrate`), with the reason and a pointer to "Goal over mechanism" |
| 13 (found in review) | same | Step 5 / README converge paragraph said a repair re-runs the converge session; it does not (SUCCESS iteration). Now: repair from `w<w>_gate` for an external cause, fresh run from `w<w>_sync` when code must change |
| 14 | repair guide, README, `genie-build-monitor` section 8 step 4 | "Keep the run when it holds fresh evidence" (set status `in_progress`, repair from `w<w>_sync`, continuation resumes; marked untested) and monitor "Fresh evidence first" (escalate instead of starting the fresh run on its own) |
| 6 | `genie-build-session-runner` step 7 | Allowed `status` values listed (`pass`, `fail`, `blocked`, `error`, plus non-final `in_progress`); when to use `blocked` vs `fail` |
| 15 | runner step 4, planner SDK section | "Waiting on external work": write `in_progress` with new optional `progress.wait_id` and `progress.next`; resumed session polls the id first. No job change: `session_status.FINAL_STATUSES` already excludes `in_progress` |
| 21 | runner step 4, planner tips | "One-time side effects": check the target first, reuse instead of repeating, compare contents not bytes, record evidence in `progress.done`; planner tip "One-time side effects are guarded" |
| 23 | runner guardrail 2, Approvals, new "Which rule wins" | A named-object owner authorization overrides a general guardrail for those objects only; unnamed wording never does; platform protections always win. Planner tip "Destructive authorizations name the objects" |
| 19 | `genie-build-planner` Step 3 | Gate rules for every project: no checks that pass on nothing, registered state after registration, one end-to-end test per cross-session feature |
| 24 | planner tips | "Self-checks read only stable files" |
| 27 | planner tips | "Scope names every side effect, and only those" |
| 20 | monitor section 0 step 6 | Report which skill copy is in effect (UC vs repository at a commit, or the exact UC read error) |
| 29 | monitor guardrail 8, section 0 step 7, section 7 | Required `Build-Run`, `Monitor-Session`, and `Co-authored-by` (owner identity) trailers; commit identity reported at start; review lists monitor commits |
| 30 | monitor guardrail 10, section 0 step 8 | Escalation route reported at start with a test post; level 4 no-channel warning; one `poll` reminder at half of `max_wait_hours` |
| 28 | monitor section 6 step 2, section 7 | Test edits classified as pin update or assertion change; removing a check without a replacement is a stop condition |
| backlog | `docs/plans/2026-11-15_framework-backlog.md` | State column renamed and explained (branch state, not `main`); Decision column with confirmed vs proposed; "build together" list (2+10, 7/P1+13+14+21, 12+P5+31, 16+P2, 11+22, 26+31) and per-section "Related" lines; "Done 2026-12-19" notes per batch A item; decision state under "Done when" |

## Decisions

* The owner asked for batch A to be built, which confirms adopt for items 6, 13, 14, 15, 19, 20, 21, 23, 24, 27, 28, 29 and 30. Items 4, 8, 10, 11, 12, 16, 17, 18, 22, 25, 26, 31 (adopt) and 32 (defer) are now marked "Proposed" until the owner confirms them.
* Follow-up the same day: the owner confirmed items 23-32. Items 25, 26 and 31 are now confirmed adopt (not started) and 32 confirmed defer; items 4, 8, 10, 11, 12, 16, 17, 18 and 22 were then confirmed adopt as well, so every backlog item now has an owner decision.
* Item 20's second half (exact scopes and grants for the monitor's UC skill read) stays open: the cause in the 2026-12-15 build is still unconfirmed.
* Item 23 refers to "protected" objects without a `protected_resources` field (P6, not built): until then it means what the manifest or plan marks protected, plus production targets, permissions, grants and secrets.
* The keep-the-run path (item 14) is documented as untested and must be tried on a scratch instance before a real build relies on it.

## Effect on the paused build

* Job notebooks were not changed, so the build job's behavior is unchanged.
* Sessions and integrators read the runner/integrator skills, and the monitor reads its skill, from the published UC Skills (or the repository copy when the UC read fails). The new text reaches them only after the setup job republishes the skills. Setup also re-renders the job graph, so run it only when no repair of the paused run is needed (Step 3 of the repair guide: a re-patched job refuses repairs).

## Checks

* Framework tests on a clean `/tmp` copy (without `.databricks/`): 238 passed.
* `grep` of the four edited skills and two docs: every new rule present; no remaining "A session (code, plan, or manifest fixed)" row in the repair guide or README; `session_status.py` confirms `in_progress` is non-final and extra `progress` keys are ignored.

## Files modified

* `README.md`
* `docs/prompts/repair-failed-wave.md`
* `docs/plans/2026-11-15_framework-backlog.md`
* `src/skills/genie-build-session-runner/SKILL.md`
* `src/skills/genie-build-planner/SKILL.md`
* `src/skills/genie-build-monitor/SKILL.md`
* `docs/sessions/2026-12-19_backlog-batch-a.md` (this file), `docs/sessions/INDEX.md`
