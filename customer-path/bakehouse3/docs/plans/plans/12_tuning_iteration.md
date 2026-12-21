# Sessions 12-17: Tuning Iteration N (MV-First)

## Scope
One tuning iteration per session: session 12 = iteration 1 ... session 17 = iteration 6. Iterations 1-3 are mandatory. Iterations 4-6 are conditional: when `benchmark.asymptote` over `docs/tuning/accuracy_history.json` already returns `reached=true`, write `docs/tuning/iterations/0N.md` with 'converged at iteration <j>' and the asymptote output, change nothing else, and end `pass`. Session 17 also writes `docs/tuning/tuning_summary.md`. Each session is alone in its wave, because it deploys.

## Context
* Skill: `ontology-tuning` by its Unity Catalog id `<catalog>.<schema>.ontology_tuning` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_tuning/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity). If the id is not in this session's skill list, read `skills/ontology-tuning/SKILL.md` in the SDK checkout, and say in the summary which source you used. Its ladder and asymptote rule are authoritative.
* Ladder: metric view YAML (comments, synonyms, measures, joins) first, then UC semantics (glossary terms, Pages), agent instructions and example SQL last. A change to agent instructions needs an exhaustion record (every earlier ladder step tried for that failure) in the tuning plan.
* SDK (installed wheel `0.2.3`): `python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate`, `manifest.build_manifest`, `benchmark.run_eval` (fallback `benchmark.run_benchmark`), `benchmark.write_iteration_md`, `benchmark.asymptote`; `geniespace render --params docs/registration/resolved_target.json --check`.
* Evaluation timeout: leave `run_eval`'s `timeout_s` unset or pass `benchmark.eval_timeout_s(len(questions))`; never a smaller literal. Pass `warehouse_id` so results without rows are re-scored (`basis: rerun`).
* Run mode: keep `run_eval`'s default `execution_mode` (`chat`, as in plan 11) and pass `execution_mode=run.execution_mode` to `history_entry`.
* Approvals (session `authorizations`): `bundle.deploy` of `ontology-metric-views` and `ontology-genie-agents` on `dev`, `jobs.run_now` of `register_metric_views`, `workspace.write` on the project's DRAFT glossary pages. Nothing else.
* Deploy guard (B7): before every `bundle deploy` (either bundle), run `bundle plan --target dev -o json` in that bundle's folder and pass the output to `genie_ontology_modeled_knowledge_sdk.setup_project.deploy_guard(plan, project_resources)` (`project_resources`: that bundle's own `resources.<type>.<key>` from `bundle validate --target dev -o json`). A non-empty result (a delete, recreate or rename of a resource this project did not create) means: do not deploy, stop with `status: "blocked"`, list the problems in `blocking`, add a high-priority owner request. Record a `deploy_guard` check per deploy in the status file.
* Accuracy targets are recorded, not gated; the asymptote and coverage are the required checks.
* Frozen benchmark (B39): never edit a question's text, expectations, split or turns, and never add or remove questions; `benchmark.frozen_changes(before, after)` over `docs/tuning/benchmark` must be `[]` at the end of the session (a non-empty list fails the session). A suspected defect is only tagged `benchmark_defect: <reason>` and is never tuned against.
* Owner request point: when `benchmark.defect_review_due(questions)` is true, add a `requests` entry to the owner (tagged ids, reasons) asking for a new benchmark version. Only the owner, or a later session whose authorizations name the accepted questions, writes the corrected version (`benchmark_version` + `version_reason` per question). The window of `benchmark.asymptote` restarts on the new version; report the score on the original and on the corrected version, and run the final evaluation on the latest version.

## Tasks
1. Read `tuning_plan_0N.md` (N = this iteration). For iterations 4-6, check the asymptote first (see Scope).
2. Apply each action in ladder order. YAML changes: validate, rebuild `manifest.json`, `bundle plan -o json` + `setup_project.deploy_guard`, `bundle deploy` `ontology-metric-views`, then `bundle run register_metric_views --target dev`. Pass `--var enable_mv_relationships=<true|false>` to that plan and deploy exactly as plan 06 step 1 does (`true` only when `docs/previews/capabilities.json` `modes.mv_relationships` is `apply` and `relationships/*.yml` exists): a deploy without it resets the job default and the registration run drops the relationships. After the run, check that `information_schema.table_constraints` still lists every relationship in `relationships/*.yml`. Pages changes: upsert with `domain_id` and `status=DRAFT` (unless `sdk_config.json` `pages_status`). Agent changes: render with `--check`, `bundle plan -o json` + `setup_project.deploy_guard`, `bundle deploy` `ontology-genie-agents`.
3. Mark the plan applied with an outcome per action; re-evaluate both splits and the follow-up chains (`run_chains` with `warehouse_id` and `params="docs/registration/resolved_target.json"`, as in plan 11); append to `accuracy_history.json` with `benchmark_version` and `followup` (`score_chains`).
4. Write `iterations/0N.md` with `write_iteration_md(..., questions=qs, chains=chains)` (failure classes, unit mismatches, suspected benchmark defects and follow-up chains each in their own section) plus the `Row basis` counts, and `tuning_plan_0(N+1).md` (skip the next plan when the asymptote is reached or N = 6). Unit mismatches go to ladder step 4 (`format`, comment) before any other step.
5. Session 17 only: write `tuning_summary.md` (accuracy curve for tuning and holdout per iteration, every change by ladder step, every remaining failure with category and exhausted steps).

## Acceptance Criteria
- [ ] A new `accuracy_history.json` entry from an evaluation after this build run started, or a 'converged' record.
- [ ] If any metric view YAML changed, `register_metric_views` has a `SUCCESS` run after the change.
- [ ] `benchmark.frozen_changes` over the benchmark folder is `[]` for this session.
- [ ] Session 17: `benchmark.asymptote` returns `reached=true` with at least 3 completed fix iterations, or (when it is not reached after iteration 6) the owner has committed `docs/tuning/owner_acceptance.md` accepting the curve. Session 17 never writes that file; without it the session ends `fail` and the owner decides whether to append iterations or accept.

## Owned Paths
- `docs/tuning/**`, `docs/semantics/**`, `docs/pages/**`, `ontology-metric-views/metric_views/**`, `ontology-genie-agents/agents/**`

## Dependencies
- Session 11 (iteration 1) or the previous iteration session.
