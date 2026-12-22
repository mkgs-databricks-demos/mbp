# Sessions 10a / 10b / 10c: Benchmark Authoring

## Scope
Write the `{{domain_name}}` benchmark question set in three parallel sessions: 10a covers view group A (first half of `ontology-metric-views/metric_views/manifest.json` by name), 10b covers view group B (second half), 10c writes cross-view questions (two or more metric views) and the follow-up chains (`followups.yml`, at least one chain per persona report theme). Each question has `expected_sql` that ran read-only with state `SUCCEEDED`. No deploys.

## Context
* Skill: `ontology-tuning`, loaded by its Unity Catalog id from `sdk_config.json` `skills` (`<catalog>.<schema>.ontology_tuning`; B11: `readSkillFile("skills/<catalog>.<schema>.ontology_tuning/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity); if it is not in the session's skill list, read `skills/ontology-tuning/SKILL.md` from the SDK checkout and say in the summary which source you used. Follow its question tags, splits and coverage rules.
* SDK (installed wheel `{{sdk_version}}`): `genie_ontology_modeled_knowledge_sdk.benchmark` `load_questions`, `load_question_set`, `coverage(questions, mv_yaml_paths)`.
* Coverage targets for the whole set (checked by the wave gate over all three files): 100-498 questions, at least 12 per metric view, every measure and dimension tagged at least once, at least 25% cross-view.
* Coverage gaps: every measure and dimension is the target, but a gap is not a reason to block. When the benchmark is frozen (copied from another child, or at an accepted version), first retag questions whose field exists in this child's metric views under another name (tags are not frozen edits), and never add, edit or remove a frozen question here: a wave 6 session never adds questions at a new version. List every remaining coverage problem (a measure or dimension never asked, or a tag naming no field of this child) in `docs/tuning/coverage_gaps.md`, one line per problem as `benchmark.coverage` reports it; tuning closes them under the coverage rule in plan 12.
* Follow-up chains (B38): `type:followup` questions with 2-4 `turns`, each turn with tokenized `expected_sql`; tag `theme:<persona_theme>` from the persona list (`docs/evaluation/personas.md` when present, else the personas in `docs/research/**`). Chains are scored per turn and per chain, outside the gate and outside the coverage totals.
* Every question starts at benchmark version 1 (no `benchmark_version` key needed).
* Cross-view questions (B24) are scored inside the gate and also separately (`Summary.cross_view`); include the questions of `docs/previews/query_time_joins.md` when it exists.
* KPI tiles (B28): when the run has a dashboard, tag the question that matches each KPI (counter) tile `tile:<widget name>`, so `benchmark.kpi_agreement` can compare the tile value with the agent's answer (target 95% agreement).
* Routing (B32 item 9): when `docs/previews/subagents.md` plans a router, 10c also writes `docs/tuning/benchmark/routing.yml`: questions with `expected_subagents` that need exactly one subagent, two subagents, and negative ones (`expected_subagents: []`). They are asked of the parent in Agent mode and stay outside the gate and the coverage totals; check them with `benchmark.routing_coverage`.
* Inputs: metric view YAML, `docs/semantics/**`, `docs/research/**`, `docs/data_profiles/**`. Never read agent instructions.

## Tasks
1. Read the manifest and pick your views (10a / 10b) or the join paths between views (10c).
2. Write questions in your file (`docs/tuning/benchmark/group_a.yml`, `group_b.yml` or `cross_view.yml`), each with an id unique across the three files (prefix `a-`, `b-`, `x-`), tags and `expected_sql` over the metric views.
3. Run every `expected_sql` read-only on the warehouse and list each id with its statement state in your notes file.
4. 10c only: write `docs/tuning/benchmark/followups.yml` with at least one chain per persona report theme, turns that depend on earlier turns (a wider scope after a filtered turn, a slice after a total), and run every turn's `expected_sql` read-only; list each turn id (`<chain>.t<n>`) with its state in `followups_notes.md`.
4b. 10c only, when a router is planned: write `routing.yml` (single, multi and negative questions) and record `benchmark.routing_coverage(qs, subagent_names)` in `routing_notes.md`.
5. Run `benchmark.coverage` on your own file and record the result in the notes file (the gate checks the combined set).
6. 10c only: after retagging, run `benchmark.coverage` over the combined set and write `docs/tuning/coverage_gaps.md` with every remaining problem (empty list when there is none); the gate re-checks it against the combined set.

## Acceptance Criteria
- [ ] Every question, and every follow-up turn, has `expected_sql` that ran `SUCCEEDED`.
- [ ] 10c: `followups.yml` has at least one chain per persona report theme.
- [ ] 10a / 10b: at least 12 questions per view in the group, every measure and dimension tagged or listed in `docs/tuning/coverage_gaps.md`. 10c: enough cross-view questions for 25% of the combined set, and `coverage_gaps.md` lists every remaining coverage problem.
- [ ] With a dashboard: every KPI tile has one question tagged `tile:<widget name>`. With a router: `routing_coverage` returns no problems.

## Owned Paths
- 10a: `docs/tuning/benchmark/group_a.yml`, `docs/tuning/benchmark/group_a_notes.md`
- 10b: `docs/tuning/benchmark/group_b.yml`, `docs/tuning/benchmark/group_b_notes.md`
- 10c: `docs/tuning/coverage_gaps.md`, `docs/tuning/benchmark/cross_view.yml`, `docs/tuning/benchmark/cross_view_notes.md`, `docs/tuning/benchmark/followups.yml`, `docs/tuning/benchmark/followups_notes.md`, `docs/tuning/benchmark/routing.yml`, `docs/tuning/benchmark/routing_notes.md`

## Dependencies
- Session 09: deployed agents. Sessions 05/06: registered metric views.
