# 2026-12-15: Build-2 waves.json and session plans

## Request
Include build-1 observation row 15, then wire the build-2 `waves.json` and the session plans.

## Changes
* `docs/plans/build-2/REQUESTS.md`: new **B41** `values_from_eda` on glossary terms (build-1 obs 15, build-0 obs 4): optional `pages.Term` field, EDA values section under Data usage, skill text in domain-research and deep-eda. Added to the table and to sequencing step 2c.
* `docs/plans/waves.json`: 19 build-1 waves marked `archived` (30 archived in total); top-level `branch` set to `mg-genie-ontology-build-2-plan`; description and `context_files` (build-2 INDEX/REQUESTS, build-1 observations, L200-M, the five research docs) updated; build-2 waves `2-0`..`2-19` appended, sessions `46`-`83`.
* `docs/plans/build-2/INDEX.md` (wave map, owner prerequisites P2-1..P2-5, owner items outside the manifest, shared-file owners per wave, cross-session contracts) and 38 plan files `46_*.md`..`83_*.md`.

## Decisions
* Wave placement: REQUESTS step order, except that requests with files disjoint from everything before them run earlier (B3-B7, B11-B13, B15, B34, B40, B41 in wave 2-2). The release (B1) runs in 2-17, before the customer path, so the child build uses 0.2.0.
* The B17 spike has two deploy waves (2-1, 2-3) because attaching a subagent is a UI step (owner prerequisite P2-3).
* B13 rename: the session edits the names and writes a bind runbook; the owner binds (P2-4); session 56 deploys only if `bundle plan` shows 0 creates and 0 deletes.
* Out of the manifest: B8 (owner decision); B9, B10 and the gate-only mode of B16 (genie-build-waves, outside `build_root`).
* The run kit `waves.json` and `INDEX.md` have one owner (session 71); run kit plans are owned by feature sessions, and session 72 owns them all in 2-11.
* The TPC-H dogfood runs evaluation without tuning; a lower accuracy becomes a build-3 request.
* Benchmark corrections accepted in plan 69: x032 and x062 only.

## Validation
* `validate_manifest`: 0 errors, 0 warnings. `validate_authorizations`: 0 errors, 0 warnings. `job_task_count` 181 (limit 1000). All plan files referenced by build-2 sessions exist. Deploying waves have one session. A pairwise check of owned paths within each build-2 wave found no overlaps.
* `unowned_test_warnings`: 7 warnings at first. Fixed by narrowing `ci/**` to `ci/github/**` (sessions 47 and 50) and adding pinned tests to sessions 50, 66, 73, 75 and 80. One warning is accepted: lint-only session 46 owns the sources of 11 tests; its scope forbids changes to pinned behavior.

## Files
`docs/plans/waves.json`, `docs/plans/build-2/REQUESTS.md`, `docs/plans/build-2/INDEX.md`, `docs/plans/build-2/46_*.md`..`83_*.md`, `docs/sessions/INDEX.md`, this file.
