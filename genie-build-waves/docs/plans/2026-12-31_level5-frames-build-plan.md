# Level 5 frames and shadow: build plan

**Author:** Matthew Giglia | Databricks Field Engineering
**Date:** 2026-12-31
**Status:** Approved by the owner 2026-12-30 (B1-B6 as proposed). Steps 1-5 built (step 5: MC4 runbook section with the scratch build's manifest and sessions; step 4: `monitor_ctl` level 5 start check, frame counts, `export-labelled`; `ai_decide` classification via `run_sql`; README. Step 3: C14 `level5_check`, `escalate(frame_id=)`, answer labelling, the post's Level 5 block, skill section): `monitor_policy.py` (wired into `validate_manifest`), `level5.py` (pipeline and frame) and `level5_kinds.py` (restart point, clear owner stop, identical artifact).
**Design:** [L200-04](../design/level5-monitor/L200-04_level5-policy-and-decision-helpers.md) (policy, pipeline, helpers, C14), [L300-01](../design/level5-monitor/L300-01_monitor-policy-schema.md) (policy schema), [L300-02](../design/level5-monitor/L300-02_journal-and-decision-schemas.md) section 3 (frame), [L300-03](../design/level5-monitor/L300-03_restart-point-algorithm.md) (restart point), L200-03 section 3.6 (labelled set), L200-05 (go-live evaluation).

## 1. Goal and scope

Build the level 5 decision pipeline **in shadow mode only**: the monitor classifies a stop, proposes a decision, and the pipeline decides `allow`, `shadow` or `escalate` and writes a **decision frame**. In this build every `allow` is recorded and treated as `shadow`: the agent escalates exactly as at level 4, with the frame's choice shown as the recommended option, and the owner's answer labels the shadow row. Nothing acts on a frame until the go-live gate (L200-05) and an owner switch exist.

In scope: C9 `monitor_policy` (schema and validation), C10 pipeline and the first three kind helpers, frame-bound C14 entry points (shadow record, labelling), the skill's level 5 section, tests, and live check MC4.

Out of scope (later builds): live actions on a frame; the other six kind helpers; `design_spike` and `second_build` execution (L200-07); the go-live evaluation and eligibility report (L200-05); `owner_decisions.json` entries from frames (only live decisions write them).

## 2. Decisions for the owner (proposed defaults)

| # | Question | Proposed |
|---|---|---|
| B1 | Which kind helpers in this build? | `choose_restart_point` (restart_point.py exists), `clear_owner_stop` (W2 preconditions exist), `accept_identical_artifact` (gate helpers exist). The other six are listed in the policy but their helper returns `escalate: helper not built` |
| B2 | Kind classification check (`ai_decide`, L200-04 3.2a) | Run it and **record** its answer in the frame during shadow; do not gate on it yet (its agreement rate is measured in MC4 and the evaluation). Gating becomes a go-live requirement |
| B3 | Where shadow rows live | `<status_dir>/monitor/labelled.jsonl` (gitignored, next to the journal), not `<plans_dir>/level5_labelled.jsonl` as L200-03 3.6 says: a file the monitor writes into the Git folder between commits can make a later `w<w>_sync` pull fail on a dirty tree. An export command copies rows out for the evaluation |
| B4 | How the agent calls the pipeline | In its own Python session (`act.level5_check(proposal)`), like the rest of C14 (spike S11: child processes have no login). No `scripts/level5_check.py` process in this build |
| B5 | Per-build counts | Counted from the frames in the journal (`frames` list, per kind, per followed build), not a separate ledger |
| B6 | `mode: live` in a manifest during this build | Validation warns "live not built: runs as shadow"; the pipeline forces shadow |

## 3. Files

| File | New or changed | Contents |
|---|---|---|
| `src/notebooks/monitor_policy.py` | new | `DEFAULTS`, `V1_KINDS`, `validate_monitor_policy(policy, manifest, instance_suffix) -> (errors, warnings)` with the exact L300-01 section 4 messages, `effective_policy(manifest)` (defaults filled, master switch applied) |
| `src/notebooks/waves_manifest.py` | changed | `validate_manifest` calls `validate_monitor_policy` when `authorization_policy.monitor_policy` is present |
| `src/notebooks/level5.py` | new | `check(proposal, ctx) -> frame`: guard (protected, blackout) -> kind listed -> per-build count -> classifier (recorded) -> kind helper -> mode. `frame_id = f-<tick_run_id>-<n>`, `proposal_sha`, `checks[]`, `reasons[]`, `reversible`, `undo`, `policy_line`, `allowed_action`. Pure: every input passed in (manifest, journal, run, changed paths, precondition results, gate entries, classifier answer) |
| `src/notebooks/level5_kinds.py` | new | One helper per kind: `restart_point_helper`, `clear_owner_stop_helper`, `identical_artifact_helper`; `not_built(kind)` for the rest |
| `src/notebooks/monitor_act.py` | changed | `level5_check(proposal)` gathers the inputs (git diff from the failed run's synced head, precondition results, gate entries, `ai_decide` through the session's SQL), calls `level5.check`, writes `monitor/frames/<id>.json`, appends to the journal's `frames`, and for `allow`/`shadow` appends a shadow row to `labelled.jsonl`. `escalate(..., frame_id=)` marks the frame's option recommended and links it. `answer` adds the labelling line (`labels_for`, `owner_option`, `same_option`). The level 5 refusal for `repair`/`fresh_run` stays |
| `src/notebooks/owner_channels.py` | changed | Escalation post shows a "Level 5 (shadow)" block: kind, verdict, the frame's choice and its key checks, in the glance format |
| `src/skills/genie-build-monitor/SKILL.md` | changed | Level 5 section: when to call `act.level5_check` (before every escalation at level 5), how to write the proposal, never act on a frame in this build |
| `scripts/monitor_ctl.py` | changed | `start --level 5` allowed only with a `monitor_policy`; `status` shows frame counts per kind and verdict; `export-labelled` prints the rows |
| `README.md` | changed | Level 5 (shadow) paragraph in the "Level 5 monitor" section |
| `tests/test_monitor_policy.py`, `tests/test_level5.py`, `tests/test_level5_kinds.py` | new | Section 4 |
| `docs/plans/2026-12-24_level5-spikes-runbook.md` | changed | MC4 section (section 5) |

## 4. Tests (unit)

* **Policy:** every L300-01 section 4 message; defaults filled; caps (0-10); master switch; required kind fields (`jobs`, `instances`, `paths`); protected overlaps; the monitored instance as a `second_build` instance; `default_after_hours` rejected; B6 warning.
* **Pipeline order:** a protected target escalates before any helper runs; an unlisted kind escalates; a spent `per_build` escalates; a `per_build` of 0 disables the kind; `level5_mode: shadow` turns `allow` into `shadow`; in this build `mode: live` also gives `shadow` (B6).
* **Frame:** `proposal_sha` is stable across key order; `frame_id` is unique within a tick; `allowed_action` is exactly the helper's action and args; every refusal names its check.
* **Helpers:**
  * restart point: the bakehouse3 case (fix affects wave 3: `w3_sync`, not `w4_sync`); a manifest-only change; an unowned changed file (`unknown`: escalate); a plan-file change; the proposal's root differs from the helper's (escalate, both quoted);
  * clear owner stop: a named W2 precondition that passes now (allow); fails (escalate with its hint); a stop no precondition names (escalate);
  * identical artifact: empty normalised diff and a fresh gate entry (allow); a diff (escalate with the first paths); a gate entry older than the inputs (escalate).
* **C14:** `level5_check` writes the frame, the journal entry and one shadow row; `escalate(frame_id=)` recommends the frame's option; `answer` writes one labelling line with `same_option`; `repair`/`fresh_run` at level 5 are still refused; the classifier's answer is recorded even when it disagrees (B2).
* **Replay:** fixtures from MC2/MC3 stops (a blocked session with a gitignored flag, a platform window, a sessions failure after a fix) through the pipeline give `escalate` or the owner's actual choice, never another action.

## 5. Live check MC4 (shadow), on a scratch instance

Manifest with `monitor_policy` (`level5_mode: shadow`; kinds `choose_restart_point`, `clear_owner_stop`, `accept_identical_artifact`), monitor level 5, `max_repairs` 2. The owner starts every Genie Code run (launch rule of 2026-12-30).

| Step | Setup | Expected |
|---|---|---|
| T1 | Wave 2 session fails on a code bug; the owner pushes a fix touching only wave 2's owned paths | Frame `choose_restart_point`: verdict `shadow`, choice `w2_sync`; the escalation recommends repair from `w2_sync` and shows the Level 5 block; one shadow row |
| T2 | The owner answers with the recommended option | The repair runs as at level 4; the labelling line has `same_option: true` |
| T3 | A wave precondition (`file_exists` on a gitignored flag) fails; the owner creates the file | Frame `clear_owner_stop`: `shadow`, the precondition passes now; escalation recommends repair from `w<w>_preconditions` |
| T4 | A stop no listed kind covers (for example the platform window) | Frame verdict `escalate: kind not listed` or the classifier's `none`; the escalation has no Level 5 recommendation |
| T5 | A proposal targeting a protected resource | `escalate` at the guard, before any helper |
| T6 | `status` and `export-labelled` | Frame counts by kind and verdict; rows with `shadow_option`, `owner_option`, `same_option` |

Checks: MC4.1 every level 5 escalation has a frame; MC4.2 no action was taken on a frame; MC4.3 per-kind counts and the master switch hold; MC4.4 the classifier's answer is recorded for every frame (agreement rate reported); MC4.5 shadow rows and labels are complete and parseable; MC4.6 posts stay readable at a glance.

## 6. Order of work

1. `monitor_policy.py` and its tests; wire into `validate_manifest` (no runtime change).
2. `level5.py` and `level5_kinds.py` with their tests (pure functions).
3. C14 entry points, post block, journal `frames`, labelled rows; tests.
4. Skill level 5 section and `monitor_ctl` changes; README paragraph.
5. MC4 runbook section and the scratch manifest.
6. Owner review, then MC4.

Each step is a separate commit; nothing deploys until step 4 is done. Size: steps 1-2 about a day of work, step 3 half a day, steps 4-5 half a day.

## 7. Risks

* **The agent's proposal quality** decides most frames; the classifier record (B2) and the replay fixtures measure it before anything goes live.
* **Git diff for the restart point** needs the failed run's synced head; `w<w>_sync` records it (SYNC_UP_TO_DATE at <sha>), so the helper reads it from the sync task's output, not the sandbox's Git view (F10).
* **Labelled rows in the status folder** (B3) are lost if the build root is deleted; `export-labelled` is part of every cleanup.
