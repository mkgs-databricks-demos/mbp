# Owner: wave 11 `mv_first` exception - 2026-12-20

Owner session (Genie Code), at the wave 11 stop of run `557758343291315` (no run active). Decision: monitor escalation option 1.

## Problem

Wave 11 gate failed on one check, `mv_first`: iteration 4 (session 15, commit `2f523e4`) changed an agent instruction (the iteration-3 top-N instruction reworded to "LIMIT only when N is named") with no exhaustion record. `tuning_plan_04.md` planned ladder step 1 (a comment on Active Customers) for `a-008`; the session applied step 9 instead. `a-008` still fails (column alias), and holdout fell 6.1 pp (84.8% to 78.8%). The other 8 checks passed.

## Root cause

The session skipped a planned ladder step. Its own `mv_first` self-check checked change order, not that every agent change has a record. The gate caught it as designed.

## Options considered

1. Owner exception record, repair from `w11_sync` (chosen).
2. Strict: revert `2f523e4` (10 files: 3 metric view YAML files, agent file, plans 04/05, history, iteration and summary files) and a fresh run from `w11_sync`. Rejected: about 1.5 hours, the registered comments would differ from the repo until re-registration, and the session would start from the same plan and could skip step 1 again. It would not test the SDK 0.2.2 fix any better than wave 12.
3. Resume session 15 through its status file. Rejected: untested path.

## Changes

* `docs/tuning/tuning_plan_04.md`: an `Exhaustion record` for `a-008` marked `owner_exception`. It reuses the iteration-2 steps from `tuning_plan_03.md`, says step 1 was not tried in iteration 4, and names the revert in `tuning_plan_05.md`. It states it is not a precedent.
* Kept: the iteration-4 evaluation and accuracy entry, and the run start time.

## Decisions

* Monitor repairs run `557758343291315` from `w11_sync` with `rerun_dependent_tasks` (repair 3 of 16), continuing into wave 12 on SDK 0.2.2.
* Wave 12 (iteration 5) must apply the revert in `tuning_plan_05.md` first, and its follow-up chains must be judged (the first iteration on 0.2.2).
* Build-3 request: the session's `mv_first` self-check should require a complete exhaustion record for every agent change.

## Files modified

`docs/tuning/tuning_plan_04.md`, this file, `docs/sessions/INDEX.md`.
