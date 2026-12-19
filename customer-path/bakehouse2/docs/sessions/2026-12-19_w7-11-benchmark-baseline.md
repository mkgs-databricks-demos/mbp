# 2026-12-19 w7-11 Benchmark Baseline & Tuning Plan 01 (bakehouse_retail_sales) - PASS

Session 11, wave 7, mode edit (allow_execute, allow_deploy), run 557758343291315 (job 666197277893038, task `w7_session`), continuation 0.

## Skill source

The UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` returned "skill file not found"; I followed `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. The tuning skill loaded from `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` (workspace-folder fallback).

## Branch

Git folder `mbp-bakehouse2` (Repos API, read-only): `genie-build-bakehouse2` at `200aa16`, same as `wave_7_sync.json`.

## Work

* SDK 0.2.1 wheel installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.1/`.
* **Benchmark set:** 142 questions loaded (134 single-turn + 8 follow-up chains). `benchmark_version` 1.
* **Splits:** `assign_splits` → 109 tuning / 33 holdout. Split map written to `docs/tuning/splits.json`.
* **Agent file:** 134 benchmarks (non-chain questions) added to `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`. `validate_space` returned [].
* **Render:** `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check`: target schema and 3 identifiers resolve, no unresolved tokens.
* **Deploy guard (B7):** `bundle plan --target dev -o json` → dashboard `skip`, genie space `update`. `deploy_guard`: 0 problems. `deploy_guard` check: **pass**.
* **Deploy:** `bundle deploy --target dev` (owner authorization: "`bundle.deploy` on the bundle ontology-genie-agents (dev target) (plan 11: deploy the agents with their benchmark questions; tier 2)"): 0 created, 1 changed, 0 deleted, 1 unchanged. Space `01f1fbd4a723131597ab3ba313b0fddd` updated at 18:29:41Z with 134 benchmarks.
* **Baseline evaluation:** `benchmark.run_eval` (eval run `01f1fbda39d71c39b260608e44140316`, started 2026-12-19T18:30:11.643119+00:00, after build run start 17:45:28Z). 134 results, all via `rerun` row basis (warehouse `24087b85239cacac`).
* **Follow-up chains:** `run_chains` → 8 chains (24 turns), 0/8 chains correct, 0/24 turns correct at baseline.

## Baseline results

| Split | N | Correct | Accuracy |
|---|---|---|---|
| Tuning | 101 | 70 | 69.3% |
| Holdout | 33 | 24 | 72.7% |
| Cross-view (all) | 54 | 27 | 50.0% |
| Cross-view (tuning) | 45 | 23 | 51.1% |
| Cross-view (holdout) | 9 | 4 | 44.4% |

Unit mismatches: 0. Needs review: 0. SQL generated: 134/134. SQL succeeded: 134/134.

Row basis: eval 0, rerun 134, none 0 (all results scored from warehouse rerun).

Scoring definition: quoted in `iterations/00_baseline.md` per the `benchmark.score` docstring.

Follow-up chains: 0/8 correct (0/24 turns), reported apart from tuning/holdout accuracy.

## Tuning plan 01

31 tuning-split failures classified (0 holdout questions cited):

| Category | Count | First ladder step |
|---|---|---|
| Join issue | 13 | 7 (join fix) |
| Synonym gap | 12 | 2 (synonyms) |
| Filter / edge | 6 | 5 (expression/FILTER) |

No unit mismatches, no benchmark defects tagged. `defect_review_due`: false. `frozen_changes` (file vs file): [].

Asymptote: not reached (0 plans applied, 3 required).

## Checks

| Check | Result |
|---|---|
| branch check | pass |
| validate_space | pass (0 errors) |
| geniespace render --check | pass |
| bundle validate --strict --target dev (ontology-genie-agents) | pass |
| deploy_guard | pass (0 problems) |
| baseline_results | pass (eval started after build run started) |
| tuning_plan_01 | pass (31 failures classified, 0 holdout cited) |
| benchmark_frozen | pass (frozen_changes []) |

## Requests

* To owner, normal: the UC skill `genie_build_session_runner` still does not load by its UC id for the build identity.

## Files modified

* `docs/tuning/splits.json` (new)
* `docs/tuning/accuracy_history.json` (new)
* `docs/tuning/iterations/00_baseline.md` (new)
* `docs/tuning/tuning_plan_01.md` (new)
* `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json` (benchmarks added)
* Gitignored render outputs re-written: `ontology-genie-agents/.rendered/*`
* This summary and `.build-status/557758343291315/11.json`

## Assets

* `bundle:ontology-genie-agents (dev target)`: Genie space `01f1fbd4a723131597ab3ba313b0fddd` (134 benchmarks deployed).
* Eval run `01f1fbda39d71c39b260608e44140316`.
