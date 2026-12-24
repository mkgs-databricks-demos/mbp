# L300-01 — `monitor_policy` schema

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L200-04](L200-04_level5-policy-and-decision-helpers.md) section 3.1; [L100](L100_level5-monitor.md) D6, D22, D23
**Status:** Draft. Implemented by `src/notebooks/monitor_policy.py`, called from `validate_manifest`.

## 1. Location

`waves.json` -> `authorization_policy.monitor_policy` (object, optional). Absent: level 5 off for the project (level 4 behaviour). Sibling key `authorization_policy.monitor_may_record_decisions` (boolean, default `true`, L100 D8).

## 2. Fields

| Field | Type | Default | Rule |
|---|---|---|---|
| `level5_mode` | `"shadow"` \| `"live"` | `"shadow"` | Master switch. `shadow` forces every kind to shadow |
| `kinds` | object, key = kind name | `{}` | Keys from the v1 set only (section 3); unknown key: error |
| `gate_defaults` | Gate | section 4 | Per-kind `gate` overrides it |
| `general_gate` | GeneralGate | section 4 | Framework-wide "trained in general" (L200-05 3.3) |
| `spike_budget` | integer 0-10 | `3` | Spikes (sandbox probes and spike instances) per build |
| `max_parallel_spikes` | integer 1-10 | `3` | |
| `spike_timeout_minutes` | integer 10-480 | `120` | |
| `classifier_confidence` | number 0.5-1.0 | `0.8` | `ai_decide` kind check (L200-04 3.2a) |
| `judge_model` | string `databricks:/<endpoint>` | workspace default hosted model | Evidence judge (L200-05 3.2a) |
| `builder_sandbox` | string | `gbw-monitor-<owner>` | One persistent sandbox per owner (D21) |

### Kind entry

| Field | Type | Default | Rule |
|---|---|---|---|
| `mode` | `"shadow"` \| `"live"` | `"shadow"` | Only the owner sets `live`; warning when not eligible in the latest report |
| `per_build` | integer 0-10 | section 3 | 0 disables the kind |
| `gate` | Gate | `gate_defaults` | |
| `owner_confirmed_irreversible` | boolean | `false` | Needed before an irreversible decision of this kind can be taken live |
| kind-specific | see section 3 | | |

### Gate

`{min_decisions: int >= 1 (5), option_agreement: 0-1 (0.9), evidence_pass: 0-1 (0.9), irreversible_disagreements: int >= 0 (0)}`

### GeneralGate

`{min_decisions: 20, min_projects: 3, option_agreement: 0.9, evidence_pass: 0.9, irreversible_disagreements: 0}` (D22)

## 3. Kinds (v1) and their own fields

| Kind | `per_build` default | Own fields | Validation |
|---|---|---|---|
| `choose_restart_point` | 5 | none | |
| `accept_identical_artifact` | 3 | `artifact_types` (string[], default all `runtime_targets` types) | types known |
| `plan_clarification` | 3 | none | |
| `rerender_setup` | 2 | none | |
| `run_named_job` | 5 | `jobs` (string[] job names, required, non-empty) | no name matches a protected `job`; no production target |
| `clear_owner_stop` | 3 | none | at least one W2 precondition exists, else warning |
| `design_spike` | 2 | none | `spike_budget` >= 1 |
| `second_build` | 1 | `instances` (string[] instance suffixes, required) | none equals the monitored instance's suffix; none protected |
| `listed_path_fix` | 3 | `paths` (string[] globs relative to `build_root`, required) | no glob matches a protected `workspace_path`; no glob matches `<plans_dir>/**` or the manifest |

Rejected in v1: `default_after_hours`, `accept_gate_warning` (error "not available in v1").

## 4. Validation messages (exact prefixes, for tests)

* `monitor_policy: unknown key <k>` (error)
* `monitor_policy.kinds: unknown kind <k>` / `... <k> not available in v1` (error)
* `monitor_policy.kinds.<k>.per_build: must be 0-10` (error)
* `monitor_policy.kinds.run_named_job.jobs: <name> matches protected job <pattern>` (error)
* `monitor_policy.kinds.second_build.instances: <s> is the monitored instance` (error)
* `monitor_policy.kinds.listed_path_fix.paths: <glob> covers plans or manifest` (error)
* `monitor_policy.kinds.<k>: live but not eligible in the latest report (<reasons>)` (warning)
* `monitor_policy.level5_mode is shadow: <n> live kinds run as shadow` (warning)

## 5. Example

```json
"authorization_policy": {
  "monitor_may_record_decisions": true,
  "monitor_policy": {
    "level5_mode": "shadow",
    "kinds": {
      "choose_restart_point": {"mode": "shadow"},
      "run_named_job": {"mode": "shadow", "jobs": ["<project>: register metric views"]},
      "listed_path_fix": {"mode": "shadow", "paths": ["src/**/*.py", "resources/*.yml"]},
      "second_build": {"mode": "shadow", "instances": ["-scratch-compare"]}
    }
  }
}
```

## 6. Tests

`tests/test_monitor_policy.py`: every message in section 4; defaults filled; master switch; kind-specific required fields; caps.
