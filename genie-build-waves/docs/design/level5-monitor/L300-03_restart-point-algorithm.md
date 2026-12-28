# L300-03 — Restart-point algorithm (item 40)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L200-04](L200-04_level5-policy-and-decision-helpers.md) 3.3 (`choose_restart_point`); backlog item 40
**Status:** Implemented 2026-12-28 in `src/notebooks/restart_point.py` (`choose_restart_point`, `manifest_diff_hits`, `restart_plan`), tests in `tests/test_restart_point.py`. Not yet exercised on a live build.

## 1. Problem

After a fix, a repair must restart from the **earliest wave whose inputs the fix changed**, so every result that depended on the changed files is rebuilt (bakehouse3 shadow rows 1 and 4: `w3_sync` and `w5_sync`, not `w4_sync` and `w6_sync`). A repair from `w<W>_sync` with `rerun_dependent_tasks` re-runs wave `W` and every later wave (each wave depends on the previous gate), so the algorithm only has to find `W`. When it cannot tell which waves a change affects, it returns `unknown` and the decision escalates.

## 2. Inputs

* `manifest` (parsed `waves.json`) and `manifest_path`;
* `changed`: paths (relative to `build_root`) changed between the failed run's synced head and the fix head (`git diff --name-only <base>..<head>`), and for the manifest the before and after JSON;
* `failed_wave`: the earliest wave that failed or did not pass in the run being repaired;
* `status_dir`, `sessions_dir`, `plans_dir`, `context_files`, `test_roots` from the manifest.

## 3. Rules (each changed path gets one or more rule hits)

| # | Path | Affected |
|---|---|---|
| R1 | Under `status_dir` or `sessions_dir` | nothing (ignored) |
| R2 | Owned by session S (`is_owned(path, S)`: `owned_paths` minus `exclude_paths`) | S |
| R3 | `<plans_dir>/<S.plan_file>` | S |
| R4 | A test under `test_roots` whose subject (`subject_of_test`) is owned by S | S |
| R5 | In `context_files` | every session of every runnable wave |
| R6 | The manifest | per manifest diff, section 4 |
| R7 | Source of a `runtime_targets` entry (its bundle files under `bundle_root`) | every session listing that target |
| R8 | Owned by a session of an **archived** wave | `unknown` (archived waves cannot be re-run) |
| R9 | Anything else (no rule above matched) | `unknown` |

## 4. Manifest diff (R6)

| Change | Affected |
|---|---|
| A session's `scope`, `owned_paths`, `exclude_paths`, `mode`, `authorizations`, `runtime_targets`, `context_notes`, `plan_file`, `timeout_minutes` | that session |
| A wave's `gate`, `runtime_gate`, `required_checks`, `validate_bundles`, `manual_prereqs`, `preconditions` | that wave (its first session, for the min) |
| A `runtime_targets` entry | every session listing it |
| `defaults.authorizations`, `protected_resources`, `blackout_windows` | every runnable session |
| Waves or sessions added, removed or reordered; `workflow`, `status_dir`, `plans_dir`, `branch` | `unknown` (needs setup and an owner decision) |
| `description`, `build`, `name`, archived waves' text | nothing |

## 5. Propagation and result

```
affected = union of rule hits (sessions)
repeat: add every session whose depends_on contains an affected session   # transitive
if any hit is unknown: return {status: "unknown", unknown: [paths and reasons]}
W_aff = min(wave index of affected sessions)       # in runnable wave order
W = min(W_aff, index(failed_wave))                 # never later than the failure
return {status: "ok", wave: waves[W].wave_id,
        task_key: f"w{wave_id}_sync" if sync_enabled else f"w{wave_id}_sessions",
        affected: [{session, wave, rules}], skipped_waves: waves before W, failed_wave}
```

If `affected` is empty and nothing is unknown (only R1 paths), the result is the failed wave (a plain repair).

## 5a. Restart plan: repair or fresh run (added 2026-12-28)

A repair re-runs only **failed** `for_each` iterations, so "repair from `w<W>_sync`" re-runs a session only if its iteration failed. Two cases need a fresh run instead:

* a **passed** session is affected by the fix (the bakehouse3 shape: the fix is in a wave 3 file while wave 4 failed; wave 3's passed sessions must run again);
* the session's final status came from a **continuation pass** (spike S1: `w<W>_find_incomplete` sees a final status and Excludes `w<W>_continue`, so the session is not re-run).

`restart_plan(manifest, point, session_runs, build_run_id, task_keys, session_jobs)` returns:

* `repair` (`task_key` `w<W>_sync`, or `w<W>_sessions` without sync, `rerun_dependent_tasks`) when every session that must run again failed its iteration in the first pass, or belongs to a wave after the failure that never ran;
* `fresh_run` otherwise: `only` = every task of wave `W` and later plus `build_verdict`; job parameters `skip_passed_from_run` = the failed run (unaffected passed sessions are reused) and **`rerun_sessions`** = the sessions that must run again (affected sessions plus every session of wave `W` or later whose status is not `pass`); the inline runner always gets a fresh run;
* `escalate` when the point is `unknown`.

`rerun_sessions` is a new build and session job parameter (default empty); `reuse_check` never reuses a session listed in it (`reuse_decision(..., forced=True)`).

## 6. Known limit

Undeclared read-dependencies (a later session reads a file it does not own, with no `depends_on`) are invisible here. Mitigations: the planner rule that readers declare `depends_on`; and because `W` is the **earliest** affected wave and the repair re-runs every later wave, an undeclared reader in a later wave is still re-run. Only a reader in an **earlier** wave than every writer could be missed, which wave order already forbids.

## 7. Tests (`tests/test_restart_point.py`)

* bakehouse3 shape: failure in wave 4, fix in a file owned by a wave 3 session: `w3_sync`;
* fix only in the failed wave's files: the failed wave;
* plan file of a wave 2 session: `w2_sync`;
* `context_files` change: the first runnable wave;
* transitive `depends_on` (a wave 2 change, a wave 3 session depending on it): still wave 2;
* manifest scope change of a wave 5 session with failure in wave 4: wave 4;
* manifest wave reorder: `unknown`;
* unowned changed file: `unknown`;
* archived wave file: `unknown`;
* sync disabled: `w<W>_sessions`.
