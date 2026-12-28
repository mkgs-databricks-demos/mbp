# L200-03 — State files

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.3 (owner answers Q1-Q3, 2026-12-23)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 3, 5, 7.4, 8 and 9 (components C5, C6, C7, C8; writers C3, C14)
**Status:** Draft. Nothing built. Full schemas in L300-02. Implements the level 5 prerequisites plan's W1 (owner decisions, item 10) and its journal decision R3.

## 1. Overview

Each tick is a fresh conversation (L100 principle 4), so everything the monitor knows between ticks lives in files. This document fixes **which files exist, who may write each one, when, and how**, so that the tick (L200-01), the agent (L200-02), the executor (C14, L200-04) and the evaluation harness (L200-05) never disagree about state.

| File | Component | Location | In Git | Written by | Read by |
|---|---|---|---|---|---|
| Tick journal | C5 | `<build_root>/<status_dir>/monitor/journal.json` | No (status folder, gitignored) | C14 only | C3, C4, C12, L200-05 |
| Heartbeat | (C3) | `<build_root>/<status_dir>/monitor/last_check.json` | No | C3 only | owner, `monitor_ctl status` |
| Decision frames | (C10) | `<build_root>/<status_dir>/monitor/frames/<frame_id>.json` | No | `level5_check` only | C14 |
| Git journal | C6 | `<plans_dir>/monitor.journal.json` | Yes | C14 (and Devin) | build ledger, owner |
| Build ledger | C7 | `<build_root>/<status_dir>/build_ledger.json` | No | gates and `build_verdict` (exists) | C3, C4, C10, C14 |
| Owner decisions | C8 | `<plans_dir>/owner_decisions.json` | Yes | owner by hand; C14 | integrator, gate, `build_verdict`, `validate_manifest`, C10 |
| Labelled set | (C13) | `<plans_dir>/level5_labelled.jsonl` | Yes | C14 (shadow rows), owner answers through C14, Devin import | L200-05 harness |
| Escalation files | (C12) | `<repo docs>/monitor/escalations/<run_id>-<n>.md` | Yes | C14 | owner; L200-06 |

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| Status folder git-ignored check | Tick journal, heartbeat and frames must never be committed | Exists (setup `gitignore_check.py`) |
| `build_ledger.write_ledger` pattern | Atomic writes on the workspace file system | Exists (temp file, then `os.replace`) |
| Git journal reader | `build_ledger.read_monitor_journal` | Exists (ledger plan O1) |
| Monitor guardrails for commits (trailers, no commit during an active run unless the next step is a repair from `w<w>_sync`) | Commits of C6, C8, labelled set, escalation files | Exist in `genie-build-monitor` (guardrails 4, items 29) |
| W1 integrator and gate support | Applying owner decisions | Built 2026-12-28 (`owner_decisions.py`, gate, integrator skill, setup, verdict); C14 recording and ledger display open |

## 3. Design

### 3.1 Single-writer rule

Every file has one writing component (table above). The agent (C4) never writes state directly: it calls C14 (`monitor_act.py`), which appends the action and its record in one step. `tick_check` (C3) writes only the heartbeat. This keeps every acting step and its record together (L200-04 3.4) and removes the race between a tick and a queued tick (L200-01 Q1: queue on, `max_concurrent_runs: 1`).

### 3.2 Writes

* **Status-folder files** (journal, heartbeat, frames): written atomically with the ledger's pattern (write `<file>.tmp`, then `os.replace`). Because the workspace file system's rename semantics are not documented as atomic, every reader tolerates a missing or unreadable file by treating it as "unknown" and escalating (L100 principle 5), never as "empty".
* **Append-only:** journal `actions[]`, Git journal entries, labelled-set rows and owner-decision entries are never edited or removed; corrections are new entries that reference the old one (`supersedes`).
* **Git files** (C6, C8, labelled set, escalation files): C14 commits them with the monitor trailers (`Build-Run`, `Monitor-Session`, backlog item 29) on the build branch, fast-forward only, never during an active run unless the next step is a repair from `w<w>_sync` (which pulls the commit). When a commit cannot be made yet, C14 writes the pending content to `monitor/pending/` in the status folder and the next tick that finds a gap commits it; the journal records `pending_commit`.

### 3.3 Tick journal (C5)

One JSON object per monitored build (summary; schema in L300-02):

* `monitor`: `level`, `level5_mode`, `max_repairs`, `started_at`, `started_by`, `build_job_id`, `build_root`, `instance_suffix`;
* `cursor`: `sig` (L200-01 3.3), `run_id`, `repair_count`, `last_post_at`, `last_owner_message_at`;
* `actions[]`: `{at, tick_run_id, kind, args, result, frame_id?, decision_id?, commit_sha?, reason}`;
* `escalations[]`: `{id, opened_at, stop, options[], channels{repo, slack, failure, genie_one}, answered_at?, answer?, answered_by?, via?, closed_at?}`;
* `budget_used`: repairs, fresh runs, spikes, per-kind level 5 counts (cross-checked with the ledger's budget);
* `genie_one`: `conversation_id`, `last_item_id`;
* `spikes[]`: sandbox ids and spike instances with their cleanup state;
* `final_report`: set when the followed run is terminal and the report was posted (L200-01 pause rule).

Relation to item 37 M2: same file and purpose; the writer is now C14 instead of the agent.

### 3.4 Owner decisions (C8, W1)

`<plans_dir>/owner_decisions.json`, a JSON array, tracked in Git. Entry (W1 fields plus level 5 fields; schema in L300-02):

* W1: `id`, `at`, `build`, `wave`, `session_id`, `decision` (`pass_deferred` | `waive_gate_line` | `waive_check` | `level5`), `gate_line` or `check`, `reason`, `decided_by` (`owner` | `monitor_level5`), `quote`, `request_id`, `expires_build`.
* Level 5: `policy_kind`, `options[]` (each with evidence file and line), `taken`, `reversible`, `undo`, `policy_line`, `frame_id`, `spike`.

Rules:

* **Only effective decisions are recorded here.** Shadow decisions go to the labelled set and the journal (L200-04 3.5), so the integrator and gate never apply a decision that was not taken.
* `decided_by: owner` entries are written by the owner, or by C14 when the owner stated the decision in an answer on any owner channel (Genie One thread, Slack, repo escalation file; quoted in `quote`, with `via`). This is one of the monitor's main values (owner decision Q2): `authorization_policy.monitor_may_record_decisions` defaults to **`true`**; a project sets it to `false` to require hand-written entries.
* `decided_by: monitor_level5` entries are written only by C14 with a frame whose verdict is `allow`.
* **Applied by the framework:** the integrator and gate apply entries for the current `build`; a deferred session counts as `pass` with `deferred: true`; a waived line or check is reported `waived` (never `pass`) in the gate file, the verdict and the ledger (absorbs item 2's `waivers`). A `level5` entry is applied by the action it records (C14), not by the gate.
* `validate_manifest` checks shape, that each `wave` and `session_id` exists, and warns on expired entries; setup prints active decisions.

### 3.5 Git journal (C6)

Unchanged schema (`{at, monitor_session, run_id, kind: lesson | action, text}`), still copied into the ledger's `monitor_journal`. C14 appends one `action` entry per acting step that changed the branch or the run, and the agent may add `lesson` entries through C14. Framework lessons still go as `to: "framework"` requests.

### 3.6 Labelled set (shadow rows, R3)

`<plans_dir>/level5_labelled.jsonl`, one JSON object per line, append-only:

* written by C14 when a level 5 shadow frame is recorded (`shadow_option`, frame, evidence) and again, as a new line with `labels_for`, when the owner's answer arrives (`owner_option`, `answered_by`, `same_option`);
* Devin's bakehouse3 rows are imported once, in the same shape, with `source: devin`;
* L200-05 owns the row schema and the scoring; this document only fixes the file and its writers.

### 3.7 Retention and cleanup

* Status-folder files live as long as the status folder (one per build root); `monitor_ctl stop --archive` moves `monitor/` to `monitor.<started_at>/`.
* Frames older than the followed run are kept (they back owner decisions) but not read.
* Git files are history; nothing is pruned.

## 4. Non-functional requirements

* Every file stays small: the journal under 1 MB (actions beyond 500 rolled into `monitor/journal.<n>.json`), the labelled set grows by a few rows per build.
* No secrets, tokens or personal data beyond the owner's name and quoted answers.
* Readers never fail open: unreadable state means escalate.

## 5. Testing

* `tests/test_monitor_journal.py`: schema, append-only enforcement, atomic write and recovery from a stale `.tmp`, roll-over.
* `tests/test_owner_decisions.py` (from W1): shape, expiry, deferral counted as pass, waived reported as waived, unknown session rejected, `level5` entries without a frame rejected.
* `tests/test_monitor_act_records.py`: every C14 action writes exactly one journal action and, when it applies, one decision entry or labelled row; pending commits are flushed by the next tick in a gap.
* `tests/test_build_ledger.py`: ledger shows `waived` and `deferred` from owner decisions.

## 6. Deployment

* No new resources. New modules: `src/notebooks/monitor_journal.py`, `src/notebooks/owner_decisions.py`; integrator skill and gate notebook updated for W1.
* Existing builds without the files behave as today (no decisions, no journal).

## 7. Open questions

Decided 2026-12-23 (owner):

1. **Q1:** shadow decisions stay out of `owner_decisions.json` (labelled set and journal only). This refines the level 5 prerequisites plan's R2 ("one decision log") for shadow entries: the log holds every decision that was taken.
2. **Q2:** C14 records owner decisions stated in answers, quoted; on by default (`monitor_may_record_decisions: true`).

3. **Q3:** one project-level file, `<plans_dir>/level5_labelled.jsonl`, rows tagged with `build` and `run_id` ("one file now"; revisit per-build files only if the file grows too large or a build needs its own review set).

None open.
