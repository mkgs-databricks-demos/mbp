# Plan: protected resources, blackout windows and monitor read access (P6, backlog item 33)

**Date:** 2026-12-22
**Status:** Approved 2026-12-22: the owner accepted the proposed answer to Q1-Q6 and asked to keep every resource type in Q5 (none removed). Phase 1 in progress.
**Branch:** `mg-genie-build-waves-level5-prereqs` (same branch as item 7 phases 1-7).
**Backlog:** P6 in `docs/plans/2026-12-13_build-efficiency-proposals.md` (confirmed adopt 2026-12-15); item 33 in `docs/plans/2026-11-15_framework-backlog.md` (proposed adopt; "Yes" before a new level 4 project).
**Unblocks:** the last open prerequisite of backlog item 32 (level 5 monitor, shadow mode first). Item 33 is needed for any level 4 build, including the shadow-mode build.

## Goal

1. Constraints like "never touch these rooms, volumes and tables" and "nothing may run Monday 08:00-10:30 ET" are manifest data, not prose in one plan and each monitor brief. Every session sees them, the gate checks them, and the monitor refuses to act inside a window.
2. A monitor principal can read the build Git folder (manifest, plans, `.build-status/`) as soon as setup finishes, and the monitor proves it before it starts a run.

Done when, on a scratch instance with `monitor_principal` set:

* setup grants the monitor `CAN_READ` on the build Git folder (or prints the exact command when it cannot), and a monitor start check as that principal exports the manifest;
* a session whose plan asks it to change a protected resource ends `blocked` with `blocked_on: request` and names the resource, and the gate reports it;
* a run started inside a blackout window stops at `w<w>_sync` with `BLACKOUT: <reason>`, and a repair after the window passes the wave.

## Current state (read 2026-12-22)

* `setup_build_waves_job` cell "Grant monitor read access" grants USE CATALOG, USE SCHEMA and READ VOLUME on the monitor skill only (`monitor_grants.monitor_grant_plan`). Never raises; a failed grant prints `grant_command(...)`. Nothing is granted on the Git folder.
* `build_waves.job.yml` gives `monitor_principal` `monitor_job_level` on the build job; `monitor_var_problems` checks the vars at deploy.
* Session approvals reach each session through the `authorizations` genie_task parameter (`authorizations.py`), which `thin_prompt` puts first in the prompt so it counts as owner text. That is the channel P6 uses.
* `validate_manifest` (waves_manifest.py) returns errors and warnings; setup's "Validate manifest" cell adds plan-text warnings (`plan_deploy_warnings`) and unowned-test warnings.
* Each wave starts with `w<w>_sync` (notebook `sync_branch`, `branch_sync.py`), then `w<w>_synced` (If/else). It is the first task of every wave and the natural place for a blackout check.
* Runner `blocked_on` values exist since item 7 phase 5: `manual_prereq`, `unowned_path`, `request`. `request` keeps the iteration SUCCESS (no auto re-run), which is the right outcome for "needs a protected resource changed".

## Design

### D1. Item 33: setup grants the monitor read access on the build Git folder

* New pure helpers in `monitor_grants.py`:
  * `git_folder_of(path, get_status)`: walk up from `build_root` until `workspace get-status` returns `directory_info.is_git_folder: true` (checked 2026-12-22: a Git folder root reports `object_type: DIRECTORY`, not `REPO`, and its `object_id` is the id `permissions/repos/<id>` takes); return its path and id (`build_root` can be a subfolder of the Git folder, as in the scratch instances).
  * `repo_read_plan(repo_id, principal)` and `repo_read_held(acl, principal)`: `CAN_READ` or higher (`CAN_RUN`, `CAN_EDIT`, `CAN_MANAGE`) counts as held, directly or through a group the ACL lists. ACL entries can be inherited from a parent directory (`inherited: true`); they count too.
  * `repo_grant_command(repo_id, principal)`: the `databricks permissions update repos <id> --json '{"access_control_list":[{"service_principal_name":"<app id>","permission_level":"CAN_READ"}]}'` command an owner can run.
* Setup cell "Grant monitor read access" gets a second step after the skill grants: read the repo ACL (`GET /api/2.0/permissions/repos/<id>`); if the principal lacks read, `PATCH` (adds an entry, never `PUT`, so other entries stay); record in `monitor_grants` as `granted`, `already_held` or `failed` with the command. Still never raises.
* Setup cannot act as the monitor, so it cannot prove the monitor can read. It reports the ACL entry. The proof is the monitor's own start check (D2).

### D2. Item 33: the monitor proves read access before acting

* Monitor skill section 0 (start checks): export `<build_root>/<manifest_path>` (not `get-status`, which passes without access) and list `<build_root>/<status_dir>/`. Either failing is a stop condition before any run or repair, and the first message says which grant is missing and gives the D1 command.
* Requirements doc and README "Monitor" usage list the Git folder grant next to `monitor_job_level`.

### D3. P6: manifest fields

```json
"protected_resources": [
  {"type": "uc_object", "name_pattern": "hls_fde.demo_*.*", "reason": "customer demo Monday"},
  {"type": "clean_room", "name_pattern": "demo-room-*", "reason": "pre-staged rooms"}
],
"blackout_windows": [
  {"start": "2027-01-04T08:00", "end": "2027-01-04T10:30", "tz": "America/New_York", "reason": "customer demo"}
],
"blackout_margin_minutes": 30
```

* `type`: `uc_object`, `volume_path`, `clean_room`, `job`, `pipeline`, `app`, `workspace_path`, `serving_endpoint`. `name_pattern`: shell glob (`fnmatch`, case-insensitive for UC names).
* `validate_manifest` errors: wrong shapes, unknown `type`, empty pattern, `end <= start`, unknown `tz`. Warnings: a window entirely in the past; a pattern that matches one of the session's own `owned_paths` (for `workspace_path`) or a `runtime_targets` name, which means a session owns something the build says is protected.
* `manifest-schema.md` rows for the three fields.

### D4. P6: sessions and integrator see the list

* `authorizations.py` renders a "Protected resources (owner rule, do not change)" block after the session's approvals, inside the `authorizations` parameter: one line per entry with type, pattern and reason. No new prompt parameter, so automations and `RUNNER_PARAMS` do not change.
* An approval cannot override a protected entry: when a session's authorization names a target that matches a protected pattern, setup reports an error (owner must remove one of the two).
* Runner skill: before changing any resource, compare it with the protected list; a needed change ends the session `blocked` with `blocked_on: request` and `requests: [{to: "owner", path: <resource>, change, why}]`. Reading a protected resource is allowed.
* Integrator skill: list any session summary or status that names a protected resource in its changes, in the wave summary.

### D5. P6: deterministic gate check

* `gate_helpers.protected_hits(status, entries)`: match the session status file's changed-objects and file lists (exact field names to confirm against the runner status example in phase 3) against the patterns. Pure, tested.
* `wave_gate_check` adds a `protected_resources` line per wave: `pass` when no hits; per Q2, a hit is a gate failure (proposed) or a warning. The build ledger records the hits under the wave.
* Limit: this sees only what a session reports. A session that changes a protected resource and does not report it is not caught. Real enforcement would be UC grants or permissions, which the framework must not change (level 5 limits). Stated in the README.

### D6. P6: blackout windows

* `gate_helpers.active_blackout(windows, now, margin_minutes)` returns the window that contains `now` or starts within the margin, else None. Pure, tested with fixed times and DST dates.
* `sync_branch` notebook checks before the pull: inside a window it raises `BLACKOUT: <reason> until <end local> (<tz>)`, so the wave fails before any session starts, and the run can be repaired from `w<w>_sync` after the window. Per Q3 the alternative is to wait.
* `build_verdict` lists `BLACKOUT` as the cause of a failed wave, with `rerun_by: repair` after the window ends.
* Monitor skill guardrail: do not start, repair or re-run inside a window or within the margin before it; schedule the next check after the window ends. A blackout is not a failure and does not count against `max_repairs` (Q4).
* Setup itself is not blocked (it changes jobs, not project resources); setup prints the next window.

## Work breakdown

| Phase | Work | Check |
|---|---|---|
| 1 | D1: `monitor_grants.py` repo helpers + setup cell step; tests in `tests/test_monitor_grants.py` | Tests pass; scratch setup with `monitor_principal` = hls_fde_admin shows `CAN_READ` on the scratch Git folder via `GET /api/2.0/permissions/repos/<id>` |
| 2 | D2: monitor skill section 0 read check, requirements doc, README | Read-only: run the export as hls_fde_admin through a `runs/submit` run_as probe (no secret), before and after the grant |
| 3 | D3: `validate_manifest` fields and warnings, `manifest-schema.md`; confirm runner status field names for D5 | Tests for each error and warning |
| 4 | D4: `authorizations.py` block and approval-vs-protected error, runner and integrator skill text | Tests: rendered block, conflict error; `test_skill_frontmatter.py` still passes |
| 5 | D5: `protected_hits`, gate line, ledger field | Tests with real status-file examples |
| 6 | D6: `active_blackout`, `sync_branch` check, verdict cause, monitor guardrail | Tests incl. DST; `bundle validate --strict` |
| 7 | Scratch end-to-end on a new instance `-p6-e2e` (the `-fi-e2e` instance was destroyed 2026-12-22): 2 sessions, one plan asks to change a protected scratch table; a window covering "now"; then the window moved to the past | Expected: setup grants Git folder read; run 1 fails `w1_sync` with `BLACKOUT`; repair after the window edit (pushed) passes sync; the protected-table session ends `blocked` / `request` and the gate reports the hit; the other session passes |
| 8 | Docs: README, backlog P6 and item 33 rows, item 32 prerequisites, session summary, commit | 340+ tests pass, `bundle validate --strict` OK |

Phases 1-2 (item 33) are independent of 3-6 and can be committed first.

### Progress

* **Phase 1 code done 2026-12-22.** `monitor_grants.py`: `workspace_api_path`, `git_folder_of`, `repo_read_held`, `repo_grant_body`, `repo_grant_command`; setup cell "Grant monitor read access" adds `monitor_grants.git_folder` (`granted` / `already_held` / `failed` + command). 345 tests pass (5 new), `bundle validate --strict` OK. Read-only live check: `git_folder_of` on `mbp-framework/genie-build-waves` returns the Git folder `/Users/matthew.giglia@databricks.com/mbp-framework` (159535215546971); a non-Git path returns None; hls_fde_admin's SCIM groups (`admins`, ...) make `repo_read_held` return the inherited `CAN_MANAGE`.
* **Consequence for phase 7:** hls_fde_admin is in `admins`, so setup reports `already_held` and the PATCH path is not exercised. The live grant check in phase 7 needs a monitor service principal outside `admins` (owner to name one or approve creating a scratch SPN), or the PATCH path stays covered by unit tests only. Live grant check still open.
* **Scratch monitor SPN created 2026-12-22 (owner request):** `scratch-gbw-p6e2e-monitor`, application id `42d764aa-dc1b-472a-9417-bd0d997d4bb3`, SCIM id `77905192972274`. No groups (not in `admins`), default entitlements only (`workspace-access`, `databricks-sql-access`), no OAuth secret. Checked: `repo_read_held` on `mbp-framework` returns "" for it and `monitor_var_problems` passes, so phase 7 setup should take the PATCH (`granted`) path. Phase 7 uses it as `monitor_principal` instead of hls_fde_admin; the D2 export check as this SPN runs through a one-time run with `run_as` set to it (if the owner lacks the Service principal User role on it, grant that first). Delete it after phase 7 (owner).
* **Phase 2 done 2026-12-22 (docs and skill only).** Monitor skill section 0 step 10 (not renumbered: other docs cite step 9 for the ledger): export `<build_root>/<manifest_path>` and list `<status_dir>` as the monitor identity before step 9; report `Git folder read: OK|FAILED`; on failure start nothing at any level and escalate with "rerun setup" (recommended) or the printed `permissions update repos` command. Requirements doc: grants row now names the Git folder and setup's grant; acceptance check 9 added. README: step 3, "What setup grants", the wire-up prompt and the helpers row. 345 tests pass, `bundle validate --strict` OK.
* **Live check as the SPN moved to phase 7.** Running anything as `scratch-gbw-p6e2e-monitor` needs a source it can read, and it can read nothing yet (no groups). Phase 7 setup grants it `CAN_READ` on the scratch Git folder, so the same one-time `run_as` run proves both cases there: export fails before setup, succeeds after. No grant was made for phase 2.
* **Phase 3 done 2026-12-22.** New pure module `src/notebooks/protection.py` (`validate_protection`, `pattern_matches`, `parse_local`, `margin_minutes`), called from `validate_manifest`. D5 and D6 helpers will go in this module instead of `gate_helpers.py`, to keep P6 logic in one place. Errors: field shapes, unknown type, empty or space-padded pattern, empty reason, times not `YYYY-MM-DDTHH:MM[:SS]` without offset, invalid dates, unknown tz, end <= start, negative or non-integer margin. Warnings: unknown keys, duplicates, match-everything patterns, ended windows, margin without windows, runnable-wave `owned_paths` matching a protected `workspace_path`, and `runtime_targets` names matching a protected entry of the same kind. Default margin 30 minutes. `docs/manifest-schema.md`: three top-level rows and a Protected Resources and Blackout Windows section. Runner status fields for D5 confirmed in the runner skill's example: `files_changed`, `assets_changed`, `attempts[].files_changed`, `blocked_actions[].target`. 12 new tests (357 total) pass, `bundle validate --strict` OK.
* **Phase 4 done 2026-12-22.** `protection.py`: `protected_entries`, `target_hits` (runtime_target by type and name or id, `bundle:` never, else every pattern), `render_protected`. `authorizations.py`: `render_authorizations` appends the protected sentence after the approvals (also after `NONE_TEXT`), still one line; `protected_approval_errors` (tier 1 and 2 approvals of runnable sessions, deduplicated) added to `validate_authorizations`; `filter_monitor_grants` drops tier 3 grants on protected targets. Runner skill: "Protected resources are never changed" rule (blocked, `blocked_on: request`, `requests` to owner with `why: "protected: <reason>"`, priority high). Integrator skill: `Protected:` line in the final response (cap 7 lines with it). Schema doc updated. Setup has no size check on for_each inputs; the protected sentence is about 120 characters plus one item per entry, per session. 6 new tests (363 total) pass, `bundle validate --strict` OK.
* **Phase 5 done 2026-12-22.** `protection.py`: `CHANGE_FIELDS`, `protected_hits(status, entries)` (strings or objects with path/name/target/full_name in `files_changed`, `assets_changed`, `attempts[].files_changed`; one hit per name and entry, first field wins), `protected_hit_problem`. `wave_gate_check`: static step 6 adds one problem per hit (fails the wave whatever the session status) and prints a `protected_resources:` line; the result file gets `protected_resources: {entries, hits}` when the manifest has entries. `build_ledger.compute_ledger`: wave entry gets `protected_hits` only when there are hits. Gate markdown and schema doc updated. 4 new tests (367 total) pass, gate code cells parse, `bundle validate --strict` OK. Not run in a job yet (phase 7).
* **Phase 6 done 2026-12-22.** `protection.py`: `active_blackout(windows, now, margin)` (UTC comparison, so DST is right; phases `inside` / `margin`; `clear_utc` follows windows chained within the margin), `blackout_message` (`BLACKOUT: <reason> until <time> (<tz>); repair from w<w>_sync after it`), `is_blackout`, `blackouts_path`, `add_blackout_event`, `blackout_repairs`. Placed in `protection.py`, not `gate_helpers.py`, next to the window validation. `sync_branch` checks before the pull: on a hit it skips the pull, writes the failed sync result with a `blackout` object and appends to `wave_<w>_blackouts.json`, which survives repairs (the sync result does not). `build_verdict` (`gate_helpers`): such a wave gets `blackout: true`, `rerun_by: repair`, no `rerun_sessions`, and its own message line. Q4: `build_ledger` reads the blackouts file and leaves each repair that follows a blackout event out of `budget.total`, shown as `budget.blackout_repairs` (only when non-zero). Monitor SKILL guardrail 11 plus a decision-table row; manifest-schema, repair guide and build_verdict notes updated. 7 new tests (DST spring/fall, margin, chaining, verdict, ledger), 374 pass; `bundle validate --strict` OK. Not run in a job yet (phase 7).
* **Phase 7 done 2026-12-22.** Scratch instance `-p6-e2e` (Git folder `scratch/p6-e2e-build`, branch `mg-genie-sbx-p6-e2e`, schema `hls_fde_dev.scratch_gbw_p6e2e`, monitor = scratch SPN `scratch-gbw-p6e2e-monitor`). Item 33: a `run_as` probe as the SPN (`/Shared/scratch-gbw-p6e2e/monitor_read_probe`, run 112780288624665) could not export the manifest before setup (`ResourceDoesNotExist`; the Git folder ACL held only the owner and `admins`). Setup granted `CAN_READ` on the Git folder (`permissions/repos` lists the SPN), and the same probe (run 185699807458230) exported the manifest. A later setup run reports `git_folder.status: already_held`. P6 blackout: run 253185355872896 started inside the window. `w1_sync` wrote `SYNC_FAILED: BLACKOUT: ... until 2026-12-22T12:00 (America/New_York); repair from w1_sync after it`, the sessions were `EXCLUDED`, and `build_verdict` gave wave 1 `blackout: true`, `rerun_by: repair` with the repair line; `wave_1_blackouts.json` has one `inside` event. The sync *task* succeeds and its result fails (the `w1_synced` condition stops the wave), as for other sync failures. After a pushed commit moved the window to the past (cfbfff3), repair 807021223843518 from `w1_sync` passed sync. Session 01 `pass`. Session 02 `blocked` with an owner request naming `protected_demo` (`why: protected: ...`), and it did not run the `COMMENT` (the table comment is still `original`). The gate fails on 02 and lists the request; `protected_resources` is `{entries: 1, hits: []}`, since nothing protected was changed. Ledger `budget`: `repairs 1, blackout_repairs 1, total 0` (Q4). Found and fixed: (1) setup's summary reported `monitor_grants: null` because the task-graph cell reused the name for the monitor grants file (renamed `monitor_grants_file`; `tests/test_setup_summary_names.py` fails on the old notebook); (2) setup hit the 200 Genie automation limit, and the SDK retried the `ResourceExhausted` create for 5 minutes, so the run only showed a `TimeoutError`. At the owner's request, 12 old scratch automations (ids from old setup run outputs; they are tree-parented and missing from the user list) were deleted; making setup fail fast with a clear message is left for phase 8. 376 pass; `bundle validate --strict` OK.
* **Phase 8 done 2026-12-22 (docs).** README section "Protected resources and blackout windows", `BLACKOUT` repair row and guardrail bullet; backlog rows 33 and P1-P8, item 32 prerequisites (only item 21's `prior_status` input left in the list, plus merge to `main`, consumer redeploys and a level 4 shadow build); session summary `docs/sessions/2026-12-22_protected-resources-monitor-read.md` and INDEX. Setup now creates automations with a 30 s retry client and raises `AUTOMATION_QUOTA: ...` at the Genie automation limit (`automation_quota.py`, 4 tests; unit-tested only). Two findings: (1) `sync_branch` reads the window from the build folder's manifest before pulling, so a window must be moved by pushing from the build Git folder (README and schema say so; no code change); (2) Databricks CLI v1.33.0 warns on the job permission entry when `monitor_principal` is empty, so `bundle validate --strict` fails without a monitor (also at 19e7c8c; passes with `--var monitor_principal=<app id>`; plain validate and deploy ignore the entry); needs a follow-up framework change. 380 pass.

## Owner decisions (2026-12-22)

The owner accepted every proposed answer below. Q5: keep all eight types listed in D3, remove none.

* **Q1. Item 33 grant: automatic or command only?** Proposed: setup grants `CAN_READ` itself (PATCH adds one entry) and prints the command only when it cannot. Alternative: setup only checks and prints the command, never changes the folder ACL.
* **Q2. Gate result for a protected-resource hit.** Proposed: the gate fails the wave (the owner must look). Alternative: warning only.
* **Q3. Blackout behaviour at `w<w>_sync`.** Proposed: fail fast with `BLACKOUT` and repair after the window. Alternative: wait inside the sync task until the window ends (holds compute and can hit the task timeout).
* **Q4. Budget.** Proposed: a repair after a blackout does not count against `max_repairs`.
* **Q5. Resource types.** Proposed list in D3; add or remove types?
* **Q6. Scratch instance.** Proposed: new instance `-p6-e2e` with a scratch Git folder and remote branch `mg-genie-sbx-p6-e2e`, monitor principal hls_fde_admin (grant only, never run setup as it), skills schema `hls_fde_dev.scratch_gbw_p6e2e`; deleted after the test (owner runs `bundle destroy` and the branch delete).

## Out of scope

* Enforcing protection with grants or permissions (the framework never changes them; level 5 limits).
* Level 5 `owner_policy`, decision log and shadow mode (backlog item 32, after this).
* Item 21 `prior_status` input for non-pass prior status (small, separate).
