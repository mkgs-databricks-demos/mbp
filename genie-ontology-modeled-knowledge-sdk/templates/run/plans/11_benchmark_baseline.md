# Session 11: Benchmark Baseline & Tuning Plan 01

## Scope
Assign tuning and holdout splits, add the benchmarks to the agent files, render and deploy `ontology-genie-agents` to `{{bundle_target}}`, run the baseline evaluation, and write `docs/tuning/accuracy_history.json` and `docs/tuning/tuning_plan_01.md`. This is the only session in its wave, because it deploys. Baseline accuracy is recorded, not gated.

## Context
* Skill: `ontology-tuning` by its Unity Catalog id `<catalog>.<schema>.ontology_tuning` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_tuning/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity). If the id is not in this session's skill list, read `skills/ontology-tuning/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* SDK (installed wheel `{{sdk_version}}`): `benchmark.load_question_set`, `assign_splits`, `to_space_benchmarks`, `run_eval` (fallback `run_benchmark`), `run_chains`, `score`, `score_chains`, `benchmark_version`, `history_entry`, `write_iteration_md`; `geniespace render <src> <dst> --params docs/registration/resolved_target.json --check` and `validate_space`.
* Evaluation timeout: leave `run_eval`'s `timeout_s` unset or pass `benchmark.eval_timeout_s(len(questions))` (at least 30 minutes, 60 s per question). Never pass a smaller literal. Pass `warehouse_id` (from `resolved_target.json`) so results without rows are re-scored from the warehouse.
* Run mode: `run_eval` runs in Chat mode (`execution_mode` default `chat`; the eval-runs API refuses Agent and Flash); tune and gate in that mode and pass `execution_mode=run.execution_mode` to `history_entry`. Never mix modes in one accuracy curve.
* Approvals: `bundle.deploy` of `ontology-genie-agents` (`{{bundle_target}}`) is in the session's `authorizations`. Deploy nothing else.
* Deploy guard (B7): before the `bundle deploy`, run `bundle plan --target {{bundle_target}} -o json` in `ontology-genie-agents/` and pass the output to `genie_ontology_modeled_knowledge_sdk.setup_project.deploy_guard(plan, project_resources)` (`project_resources`: the bundle's own `resources.<type>.<key>` from `bundle validate --target {{bundle_target}} -o json`). A non-empty result (a delete, recreate or rename of a resource this project did not create) means: do not deploy, stop with `status: "blocked"`, list the problems in `blocking`, add a high-priority owner request. Record a `deploy_guard` check in the status file.
* Frozen benchmark (B39): the question files under `docs/tuning/benchmark/` are input here. Never edit a question's text, expectations or turns, and never add or remove questions (the split map goes to `docs/tuning/splits.json`). A suspected defect is only tagged `benchmark_defect: <reason>`.
* Owner request point for benchmark corrections (B39): when `benchmark.defect_review_due(questions)` is true after the baseline, add a `requests` entry to the owner (tagged ids and reasons) asking for a new benchmark version. Only the owner, or a later session whose authorizations name the accepted questions, writes the corrected version (`benchmark_version` + `version_reason` per question). `accuracy_history.json` keeps both versions and the `benchmark.asymptote` window restarts on the new version.
* Never cite a holdout question in a tuning plan.

## Tasks
1. Load `docs/tuning/benchmark/*.yml`, assign splits, write the split map to `docs/tuning/splits.json`.
2. Add the tuning-split benchmarks to each agent file; render with `--check`; `validate_space` every file.
3. From `ontology-genie-agents/`: `bundle validate --strict`, `bundle plan --target {{bundle_target}} -o json` and `setup_project.deploy_guard` (Context; stop on any problem), then `bundle deploy --target {{bundle_target}}`.
4. Run the baseline over both splits, and the follow-up chains with `run_chains(..., warehouse_id=..., params="docs/registration/resolved_target.json")` (one conversation per chain; `params` resolves the tokens in each turn's `expected_sql`, and a fallback `run_benchmark` takes the same `params`); append a `baseline` entry (tuning and holdout accuracy, start time, `benchmark_version`, `followup` from `score_chains`) to `accuracy_history.json`. The follow-up category is reported apart and never changes the tuning or holdout accuracy. Write `iterations/00_baseline.md` with `write_iteration_md` and the `Row basis` counts (`Summary.rows_basis`: `eval`, `rerun`, `none`).
5. Write `tuning_plan_01.md`: every failed tuning-split question with one category and a ladder step (metric view first, UC semantics next, agent instructions last). Unit mismatches (`failure_class` `unit_mismatch`) are their own group: category Unit / format, ladder step 4. Failing tuning-split follow-up turns are triaged MV-first like any other failure. A question whose expectation looks wrong is tagged `benchmark_defect: <reason>` (never edited, never tuned against).

## Acceptance Criteria
- [ ] Baseline entry from an evaluation that started after this build run started.
- [ ] `tuning_plan_01.md` classifies every failed tuning-split question and cites no holdout question.
- [ ] `iterations/00_baseline.md` shows the row basis counts, the unit mismatches and the follow-up chains (per chain and per turn) separately.
- [ ] `benchmark.frozen_changes` over `docs/tuning/benchmark` is `[]` for this session; when `defect_review_due` is true, the owner request for a new benchmark version is in `requests`.

## Owned Paths
- `docs/tuning/**`, `ontology-genie-agents/agents/**`

## Dependencies
- Sessions 10a, 10b, 10c: question set. Session 06: `docs/registration/resolved_target.json`.
