# L200-04 — Level 5 policy and decision helpers

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.3 (kind classification check, 2026-12-24)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 3, 7, 8 and 9 (components C9, C10)
**Status:** Draft. Nothing built. Schemas in L300-01 (`monitor_policy`) and the restart-point algorithm in L300-03 follow this document.

## 1. Overview

This workstream turns item 32's policy into code:

* **C9 `monitor_policy`:** the manifest block that lists the decision kinds, their mode (shadow or live), their limits and their go-live gate;
* **C10 decision helpers:** deterministic checks, one per kind, that decide whether a proposed level 5 decision is allowed, must be recorded as shadow only, or must escalate;
* **C14 the guarded executor** (`scripts/monitor_act.py`; added to the L100 inventory 2026-12-23) through which every acting step at every level passes, so the limits are enforced in code and not only in the skill (L100 principle 1).

The agent (L200-02) classifies the stop condition and proposes options. The helpers decide whether it may act. The executor refuses anything the helpers did not allow.

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| W1 owner decisions (`owner_decisions.json`) | Where every decision is recorded | Built 2026-12-28 (applied by gate and integrator); C14 recording open |
| W2 wave preconditions | `clear_owner_stop` needs a machine-checked precondition | Built 2026-12-28 (backlog item 11 progress); live check open |
| W4 gate `fresh_since` | `accept_identical_artifact` needs a gate valid under current inputs | Built 2026-12-28 (per-target `fresh_since`; the gate records the basis); live check open |
| P6 protection (`protection.py`) | Protected resources and blackout windows | Done |
| Gate helpers (`content_diff`, `normalise_genie_space`, `genie_freshness`) | Equivalence evidence for item 41 | Exist (`gate_helpers.py`) |
| `waves_manifest` (`runnable_waves`, `owned_paths`, `depends_on`) | Restart point (item 40) | Exists |
| L200-05 evaluation | Eligibility per kind | Parallel workstream |
| L200-07 spikes | `design_spike`, `second_build` execution | Parallel workstream |

## 3. Design

### 3.1 `monitor_policy` (summary; full schema in L300-01)

In the manifest under `authorization_policy.monitor_policy`:

```json
"monitor_policy": {
  "level5_mode": "shadow",
  "kinds": {
    "choose_restart_point":      {"mode": "shadow", "per_build": 5},
    "accept_identical_artifact": {"mode": "shadow", "per_build": 3},
    "plan_clarification":        {"mode": "shadow", "per_build": 3},
    "rerender_setup":            {"mode": "shadow", "per_build": 2},
    "run_named_job":             {"mode": "shadow", "per_build": 5, "jobs": ["<job name>"]},
    "clear_owner_stop":          {"mode": "shadow", "per_build": 3},
    "design_spike":              {"mode": "shadow", "per_build": 2},
    "second_build":              {"mode": "shadow", "per_build": 1, "instances": ["-<scratch suffix>"]},
    "listed_path_fix":           {"mode": "shadow", "per_build": 3, "paths": ["<glob>"]}
  },
  "gate_defaults": {"min_decisions": 5, "option_agreement": 0.9, "evidence_pass": 0.9, "irreversible_disagreements": 0},
  "spike_budget": 3,
  "max_parallel_spikes": 3,
  "spike_timeout_minutes": 120
}
```

* **The `per_build` numbers above are the v1 defaults (owner decision Q3, 2026-12-23):** restart point 5, identical artifact 3, plan clarification 3, rerender setup 2, named job 5, clear owner stop 3, design spike 2, second build 1, listed-path fix 3; `spike_budget` 3, `max_parallel_spikes` 3, `spike_timeout_minutes` 120. A project may lower or raise them in its manifest; validation caps each at 10.
* A kind not listed escalates. `level5_mode: shadow` forces every kind to shadow whatever its own mode (a master switch).
* `mode: live` is set only by the owner (L100 principle 6). Validation warns when a kind is `live` and the latest eligibility report (L200-05) does not show it eligible.
* Validation (new `src/notebooks/monitor_policy.py`, called from `validate_manifest`): unknown kind or key is an error; `default_after_hours` is rejected in v1; a listed job, path or scratch instance that matches a protected resource is an error; a `second_build` instance equal to the monitored instance's suffix is an error; `per_build` and gate numbers are range-checked.

### 3.2 Decision pipeline

```
stop condition (from the agent)
  -> guard: protected resource or blackout?          -> escalate
  -> kind listed?                                     -> else escalate
  -> per-build limit left (ledger)?                   -> else escalate
  -> kind helper (3.3): allowed | escalate(reason)
  -> mode: shadow -> record shadow decision, escalate as level 4
           live   -> one option: act through monitor_act
                     several: design_spike (L200-07), then act on the single winner
  -> record in owner_decisions.json (L200-03), notify (L200-06)
```

Implemented as `src/notebooks/level5.py` with one entry point the agent calls through a script (`scripts/level5_check.py --kind K --proposal file.json`):

* input: the agent's proposal `{kind, stop, options[], chosen, evidence[]}` plus manifest, ledger and journal paths;
* output: a **decision frame** `{verdict: allow | shadow | escalate, reasons[], kind, reversible, undo, policy_line, checks[]}` written to the status folder and returned as JSON;
* the frame's id is what `monitor_act.py` needs to act (3.4).

### 3.2a Kind classification check (owner decision Q4, 2026-12-24)

The agent classifies the stop condition into a kind; a wrong classification is the main way a narrowing rule could be skipped. `level5_check` therefore asks `ai_decide` (GA) one `choice` question over the listed kinds plus `none`, with the stop condition and evidence as state. The proposal's kind must equal `ai_decide`'s choice with confidence of at least 0.8 (per-policy `classifier_confidence`); otherwise the frame is `escalate` with both answers quoted. The check is recorded in the frame and the labelled set, so the go-live evaluation also measures classification. See Q4.

### 3.3 Kind helpers

| Kind | Helper checks (all must pass, else escalate) | Evidence recorded |
|---|---|---|
| `choose_restart_point` (item 40) | `restart_point(manifest, fix_range)` returns one wave (L300-03); the proposal's repair root equals `w<that wave>_sync`; impact is not `unknown` | changed files, affected sessions per rule, chosen wave, waves skipped |
| `accept_identical_artifact` (item 41) | Equivalence: `content_diff(source, deployed)` empty after normalisation (or a named comparison for the artifact type); the gate entry for the artifact has `checked_at` after the last change to its inputs (W4 `fresh_since`); no open rule, settings or execution question in the session status | source and deployed hashes, diff (empty), gate `checked_at`, inputs' last change |
| `plan_clarification` (item 42) | Diff limited to plan text and manifest `scope` or `context_notes`; no change to `owned_paths`, `exclude_paths`, waves, sessions, `authorizations`, `runtime_targets`; the proposal declares `requires_settings_change` (true or false); when true, an exact matching authorization exists in the session's tier 1-3 approvals; the settings detector (keys from `runtime_targets` and known settings such as metric view relationships) finds no settings reference the proposal did not declare | diff, declared flag, matching authorization or detector hits |
| `rerender_setup` | Branch head clean; the manifest and skills changes since the last setup run are committed; setup run with job defaults only | commits since the last setup, setup run id |
| `run_named_job` | Job name in `kinds.run_named_job.jobs`; not protected; not a production target; run with its default parameters | job id, run id |
| `clear_owner_stop` | A W2 precondition names the stop and passes now | precondition name, check output |
| `design_spike` | Budget left; options 2..`max_parallel_spikes`; every option has a pass check; no protected resource in any option | spike manifest or sandbox ids, per-option verdicts |
| `second_build` | Instance in `kinds.second_build.instances`; not the monitored instance; not production | instance, run id, verdict |
| `listed_path_fix` | Every changed file matches `kinds.listed_path_fix.paths`; none protected; no test assertion removed without a replacement (item 28 classes); push to the build branch only, fast-forward | diff stat, test-edit classes |

Irreversible handling: a helper marks a decision irreversible when its undo cannot be expressed (for example a `run_named_job` whose job writes outside the build); such a decision escalates unless the kind's entry has `owner_confirmed_irreversible: true` (L100 8).

### 3.4 Guarded executor (C14)

**Built 2026-12-29 (levels 1-4):** `src/notebooks/monitor_act.py` (`Act`: `report` once per tick with the tick marker, `escalate` (opens an escalation whose failure channel is the tick, so `tick_report` emails it), `answer`, `lesson`, `repair` (finished run only, the run's own job parameters and latest repair id, budget, blackout, target job), `fresh_run` (no active run, budget), `end_tick` (advances the cursor, records the final report)); `monitor_journal.py` (atomic, append-only journal). Every refusal is recorded with the failed check. Level 5 is refused until frames exist. `tests/test_monitor_act.py`.

**How it runs (spike S11, 2026-12-28):** a child process started by the Genie Code agent (for example `python -m ...` or the `databricks` CLI) does not inherit the task's login, and the CLI refuses non-interactive use in that compute. So C14 runs **in the agent's own Python session** (imported and called, using the session's SDK client), or as a **notebook task after the agent task** that reads the agent's intent. Both launched Genie Code runs cleanly in S11 (the agent's `run_now`: `run_by` the Genie Code agent, `auth/runtime`; the notebook's: `run_by` the owner). With the notebook-task form, every intent carries the monitor run id and an action id, the task acts only on an intent from its own run, and it marks the intent consumed after acting (S11's test notebook acted on a stale intent and started an extra run).

`scripts/monitor_act.py <action> --frame <id> ...` (a module with a `python -m` entry point, so it can also ship as a small SDK command line tool; L100 D10) is the only route for monitor acting steps at levels 4 and 5:

* actions: `repair --from <task_key>`, `fresh_run [--skip-passed-from <run>]`, `commit_push --paths ...`, `run_job --name ...`, `setup_run`, `spike_start`, `second_build_start`, `escalate`;
* it re-runs the guard (protection, blackout, never list, budget) and, at level 5, checks that the frame allows exactly this action with exactly these arguments;
* it writes the journal action entry and the `owner_decisions.json` entry, so a step cannot happen without its record.

The skill tells the agent to use it; the prompt names it; the classifier sees a named script with named arguments, which is the kind of action auto-approve allows (research F2). **Every level uses it (owner decision Q1):** levels 1-4 act through it without a frame (the guard and the record still apply); level 5 needs a frame.

### 3.5 Shadow mode

Identical pipeline with `verdict: shadow`: the frame and the proposal are recorded as a shadow row in the labelled set (L200-03 section 3.6) and the tick journal, not in `owner_decisions.json`, and the agent escalates as at level 4. When the owner answers, L200-05 labels the row (same option or not).

## 4. Non-functional requirements

* Helpers are pure functions over files and API payloads; no model calls; each runs in seconds.
* Every refusal names the failed check, so the escalation says why level 5 did not act.
* No helper writes outside the status folder; only `monitor_act.py` writes decisions and acts.

## 5. Testing

* `tests/test_monitor_policy.py`: schema, defaults, master switch, protected overlaps, rejected kinds.
* `tests/test_level5.py`: guard order; per-kind allow and escalate cases; irreversible handling; shadow frames.
* `tests/test_restart_point.py` (L300-03): the bakehouse3 case (fix affects wave 3, choose `w3_sync`, not `w4_sync`), a manifest-only change, an unowned changed file (unknown impact), a plan-file change, transitive `depends_on`.
* `tests/test_monitor_act.py`: refuses without a frame, with a mismatched frame, inside a blackout, on a protected target, over budget.
* **Settings detector (owner decision Q2):** seeded from the manifest's `runtime_targets` keys plus a known-settings list (metric view relationships and joins, Genie space settings, warehouse and serving settings), stored in `src/notebooks/settings_catalog.json` and extended from shadow rows; `tests/test_settings_detector.py` covers the bakehouse3 plan 07 `mv_relationships` case.
* **Replay:** the bakehouse3 shadow rows (when published with GOMK SDK Build 2) as fixtures: each row's stop condition through the pipeline must give the owner's decision or escalate, never a different action.

## 6. Deployment

* New modules ship with the framework; the policy is per project in its manifest. A manifest without `monitor_policy` gets level 4 behaviour.
* Setup prints the effective policy (kinds, modes, limits) and the latest eligibility report.

## 7. Open questions

Decided 2026-12-23 (owner):

1. **Q1:** `monitor_act.py` is component C14, used at every level.
2. **Q2:** settings detector seeded from `runtime_targets` plus a known-settings list, extended from shadow rows.
3. **Q3:** per-build limits set now (section 3.1).

4. **Q4 (2026-12-24):** `ai_decide` checks the agent's kind classification (section 3.2a); confidence threshold 0.8 by default (`classifier_confidence`).

None open.
