# L300-02 — Journal, heartbeat, frame and decision entry schemas

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L200-03](L200-03_state-files.md); [L200-01](L200-01_monitor-job-and-tick.md) 3.3; [L200-04](L200-04_level5-policy-and-decision-helpers.md) 3.2
**Status:** Draft. Implemented by `src/notebooks/monitor_journal.py` and `owner_decisions.py`. All timestamps ISO 8601 UTC with `Z`.

## 1. Tick journal (`<status_dir>/monitor/journal.json`)

```json
{
  "schema": 1,
  "monitor": {"level": 4, "level5_mode": "shadow", "max_repairs": 3, "started_at": "...", "started_by": "<user>",
              "build_job_id": "<id>", "build_root": "<path>", "instance_suffix": "<s>", "build": "<label>"},
  "start_checks": {"at": "...", "identity": "...", "effective_level": 4, "skill_source": "mcp:<fqn>",
                   "skill_matches_repo": true, "git_folder_read": "ok", "ledger_read": "ok",
                   "routes": {"genie_one": "ok", "slack": "ok|failed: <error>|none"}},
  "cursor": {"sig": "<sha256>", "run_id": "<id>", "repair_count": 0, "branch_head": "<sha>", "last_post_at": "...",
             "last_owner_message_at": "...", "last_item_id": "..."},
  "actions": [{"id": "a-0001", "at": "...", "tick_run_id": "<id>", "kind": "repair|fresh_run|commit_push|run_job|setup_run|spike_start|spike_cleanup|second_build_start|escalate|post|answer|record_decision|label",
               "args": {}, "result": "ok|refused: <check>|error: <msg>", "frame_id": null, "decision_id": null,
               "commit_sha": null, "reason": "..."}],
  "escalations": [{"id": "e-0001", "opened_at": "...", "run_id": "<id>", "wave": "3", "stop": "<guardrail 9 condition>",
                   "options": [{"id": "1", "summary": "...", "recommended": true}],
                   "shadow_row_id": null, "channels": {"repo": "<path>", "slack": "<ts>", "failure": "<tick run>", "genie_one": "<item>"},
                   "reminded_at": null, "answered_at": null, "answer": null, "answered_by": null, "via": null, "closed_at": null}],
  "budget_used": {"repairs": 0, "fresh_runs": 0, "spikes": 0, "kinds": {"choose_restart_point": 0}},
  "genie_one": {"conversation_id": "...", "title": "..."},
  "spikes": [{"id": "s-0001", "form": "sandbox|instance", "frame_id": "...", "ids": ["..."], "started_at": "...",
              "timeout_at": "...", "state": "running|done|timed_out|cleaned", "evidence": "monitor/spikes/s-0001/"}],
  "pending_commits": [{"path": "...", "since": "...", "reason": "active run"}],
  "final_report": {"run_id": "<id>", "at": "...", "verdict": "BUILD_PASSED"}
}
```

Rules: `actions`, `escalations`, `spikes` append-only (state changes are new fields on the same object only for `answered_*`, `closed_at`, `reminded_at`, `state`); ids monotonic; roll-over above 500 actions to `journal.<n>.json` with `continued_from`.

## 2. Heartbeat (`<status_dir>/monitor/last_check.json`)

`{"at", "tick_run_id", "reason", "sig", "branch_head", "needs_agent", "pause", "changes_count", "changes": [], "notes": []}` (overwritten each tick; `changes` is the readable list, at most 50, added 2026-12-29 after MC1 finding F2; in observe mode also `would_run_agent` and `cursor`).

**Signature inputs** (L200-01 3.3 rule 4), hashed with SHA-256 over a canonical JSON array: `[run_id, repair_count, sorted([task_key, life_cycle_state, result_state, attempt_number] per task attempt), ledger.updated_at, branch_head]`. The attempt number was added when the rules were built (2026-12-29, `tick_state.py`): a retry of a task is a change. The cursor also keeps `task_states` and `run_life` so a tick can list what changed. `branch_head` is the 40-character remote head SHA of the build branch, or `"unknown"` when `ls-remote` fails (recorded in `notes`; an unknown head never wakes the agent by itself).

## 3. Decision frame (`<status_dir>/monitor/frames/<frame_id>.json`)

```json
{"frame_id": "f-<tick_run_id>-<n>", "at": "...", "verdict": "allow|shadow|escalate", "kind": "choose_restart_point",
 "proposal_sha": "<sha256 of the proposal>", "proposal": {"kind": "...", "stop": {}, "options": [], "chosen": "1", "evidence": []},
 "checks": [{"name": "guard.protected", "ok": true}, {"name": "classifier.ai_decide", "ok": true, "choice": "choose_restart_point", "confidence": 0.93},
            {"name": "restart_point", "ok": true, "detail": {}}],
 "reasons": [], "reversible": true, "undo": "repair from w4_sync instead", "policy_line": "kinds.choose_restart_point (shadow, 1 of 5 used)",
 "allowed_action": {"action": "repair", "args": {"from": "w3_sync"}}}
```

C14 refuses when the requested action or args differ from `allowed_action`, or when `proposal_sha` does not match.

## 4. Owner decision entry (`<plans_dir>/owner_decisions.json`, array)

| Field | Type | When |
|---|---|---|
| `id` | `od-<n>` | always |
| `at`, `build`, `wave`, `session_id` | | always (`session_id` may be null for build-level) |
| `decision` | `pass_deferred` \| `waive_gate_line` \| `waive_check` \| `level5` | always |
| `gate_line` / `check` | string | waive kinds |
| `reason` | string | always |
| `decided_by` | `owner` \| `monitor_level5` | always |
| `quote`, `via` | string | owner decisions recorded by C14 |
| `request_id`, `expires_build` | | optional |
| `policy_kind`, `options[]`, `taken`, `reversible`, `undo`, `policy_line`, `frame_id`, `spike` | | `decision: level5` |
| `supersedes` | `od-<n>` | corrections |

## 5. Tests

`tests/test_monitor_journal.py`, `tests/test_owner_decisions.py`, `tests/test_frames.py`: shapes, append-only, roll-over, frame and action matching, supersedes chains.
