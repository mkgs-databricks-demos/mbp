---
name: ontology-tuning
description: Genie Ontology Modeled Knowledge SDK tuning stage (wave 8). Load when a pipeline-run session must author the exhaustive benchmark set in docs/tuning/benchmark/, check coverage, run Genie benchmark evaluation runs on a tuning/holdout split, triage tuning-split failures, apply MV-first tuning plans (docs/tuning/tuning_plan_<kk>.md) until the benchmark.asymptote stop rule, write tuning_summary.md, or plan the independent report simulation. Not for general Genie space or metric view questions.
---

# Ontology Genie Agent Tuning

Measure how well the deployed Genie Agents of a Genie Ontology run answer business questions, then improve them with the smallest, most general fixes until accuracy stops improving. This skill holds only the SDK tuning rules; the numbers live in the SDK `benchmark` module and the reasoning in `docs/design/tuning-protocol.md`. Templates: [references/templates.md](references/templates.md). Final evaluation method: [references/report-simulation.md](references/report-simulation.md).

**Precedence.** For metric view YAML syntax load the platform `metric-views` skill; for Genie space file and API details, the SDK `geniespace` module and `ontology-agent-curation`. When both load, this skill wins on *what* to change and *when*; the platform skill wins on syntax. See `skills/README.md`.

## Protocol constants

Never hard-code these; read them from `genie_ontology_modeled_knowledge_sdk.benchmark`. Build-1 values, given once:

| Constant | Build-1 value | Meaning |
|---|---|---|
| `MIN_QUESTIONS` / `MAX_QUESTIONS` | 100 / 498 | questions per agent |
| `MAX_SPACE_BENCHMARKS` | 500 | Genie's benchmark limit per agent |
| `MIN_PER_VIEW` | 12 | questions per metric view |
| `MIN_CROSS_VIEW_SHARE` | 0.25 | share of questions tagged with two or more views |
| `HOLDOUT_SHARE` | 0.2 | deterministic holdout share |
| `MIN_FIX_ITERATIONS` | 3 | tuning plans that must be applied |
| `ASYMPTOTE_DELTA_PP` / `ASYMPTOTE_WINDOW` | 1.0 / 2 | stop when each of the last `ASYMPTOTE_WINDOW` iterations gained less than this (percentage points) |
| `HOLDOUT_TOLERANCE_PP` | 2.0 | latest holdout accuracy within this of its best |
| `MAX_FIX_ITERATIONS` | 6 | `asymptote` reports `exhausted` after this many plans |
| `QUESTION_TYPES` | `simple`, `breakdown`, `time`, `filter`, `ratio`, `synonym`, `edge`, `cross_view`, `followup` | every single-turn type (`SINGLE_TURN_TYPES`) is used; `followup` marks a chain |
| `MIN_CHAIN_TURNS` / `MAX_CHAIN_TURNS` | 2 / 4 | turns per follow-up chain |
| `DEFECT_REVIEW_SHARE` | 0.05 | tagged defects above this share of the tuning split make a version review due |
| `EVAL_TIMEOUT_MIN_S` / `EVAL_TIMEOUT_PER_QUESTION_S` | 1800 / 60 | `eval_timeout_s(n)` = max of the two (30 minutes, 60 s per question) |
| `RERUN_ROW_CAP` | 10000 | rows per statement when a result without rows is re-run |

If the module values differ from this table, the module wins: update this table and say so in your summary. `ACCURACY_GATE` (`Summary.passes_gate`) is reported, not used to stop tuning.

## Rules

* **MV-first.** Fix Unity Catalog semantics (metric views, glossary, UC Pages) first, the agent last. An agent text instruction or example SQL is allowed only after an exhaustion record shows every applicable metric view and glossary step was tried for that failure (fix ladder below). Never add an instruction that restates metric view metadata; never add example SQL for a single-view, single-measure question.
* **Holdout is blind.** Tuning reads holdout results as numbers only (`Summary.holdout`, `accuracy_history.json`). Never open holdout question text, expected SQL or failures, and never triage them. `benchmark.write_iteration_md` already lists only tuning-split failures; do not work around it.
* **The benchmark is frozen after the baseline.** Do not edit a question's text, expectations, split or turns, and do not add or remove questions, during tuning: a changed benchmark invalidates the accuracy curve. `benchmark.frozen_changes(before, after)` must return `[]` at the end of a tuning session. A question you believe is wrong gets only the tag `benchmark_defect: <reason>` (tagging is not an edit) and is **never tuned against**: `write_iteration_md(..., questions=qs)` lists it under "Suspected benchmark defects", not under tuning failures. Corrections go into a new benchmark version (section 2b), never into the current one.
* **Stop at the asymptote, not at a count.** No fixed iteration limit and no accuracy gate ends tuning; `benchmark.asymptote` does.
* **Unattended sessions:** no Git commands, no file deletion; write only the paths your session owns; re-register or redeploy only when your session is approved to, otherwise record the redeploy as a request. Committed questions and SQL use the `${target_catalog}.${target_schema}` tokens, never workspace identifiers.

## 1. Inputs

| Input | Use it for |
|---|---|
| `docs/deployment/` (or the agents bundle `bundle summary`) | the deployed Genie space id of each agent |
| `docs/research/*.md` KPI definitions, `docs/semantics/*.md` | the questions and their business meaning |
| `ontology-metric-views/metric_views/**/*.yml` | measures, dimensions, synonyms, comments, filters (coverage targets) |
| `ontology-genie-agents/agents/*.geniespace.json` | sample questions (to avoid), instructions, example SQL, benchmarks |
| `docs/data_profiles/data_model_summary.md` | verified join cardinalities, for join triage |

## 2. Author the benchmark set

One folder per agent: `docs/tuning/benchmark/` (or `docs/tuning/benchmark/<agent>/` for several agents). **One YAML file per view group** (`<group>.yml`, ids prefixed by the file, e.g. `sales_001`) **plus one cross-view file** (`cross_view.yml`). Size between `MIN_QUESTIONS` and `MAX_QUESTIONS`.

Each question: `{id, question, expected_sql, expected_answer?, tags, split?}`. Tag schema (parsed by `benchmark.Question`):

| Tag | Rule |
|---|---|
| `type:<t>` | exactly one, from `QUESTION_TYPES` |
| `view:<mv>` | every metric view the answer needs (file stem of the YAML); two or more for `cross_view` |
| `measure:<m>` or `measure:<mv>.<m>` | every measure used (qualify when two views share a name) |
| `dimension:<d>` or `dimension:<mv>.<d>` | every dimension used, including filters and groupings |
| free labels | anything else (`persona:finance`, `kpi:<term>`) |

* **Expected SQL:** tokenized `MEASURE()` over the metric views. Render the tokens and run each statement read-only; it must reach `SUCCEEDED` before the question is committed. Record the date checked in the file header.
* **Wording:** different from the agent's `sample_questions` and from the measure `display_name`s for `synonym` questions; ask like a business user would.
* `split:` only to pin a question; otherwise `benchmark.assign_splits` decides from the id.

### 2a. Follow-up chains (`followups.yml`)

Report builders ask in conversations, so the benchmark also holds **follow-up chains**: one file `docs/tuning/benchmark/followups.yml` with **at least one chain per persona report theme** (`docs/evaluation/personas.md`, or the research personas before the first report simulation). A chain is a question tagged `type:followup` (plus `theme:<persona_theme>`, `view:` tags) whose `question` is a short title and whose `turns` (2-4) each carry `question` and tokenized `expected_sql` (no expectation on the chain itself):

```yaml
- id: f_regional_01
  question: Nation filter must not carry into a region-wide turn
  tags: [type:followup, theme:regional_sales_europe, view:mv_revenue]
  turns:
    - question: What was revenue from customers in France in 1996?
      expected_sql: SELECT ... WHERE `Customer Nation` = 'FRANCE' ...
    - question: And for all European customers?
      expected_sql: SELECT ... WHERE `Customer Region` = 'EUROPE' ...
```

* Write turns the way a person continues ("and by quarter?", "now all European customers"), so a turn depends on the earlier ones. Reproduce known failure themes: filter carry-over into a wider scope, basis drift between turns, a slice asked after a total.
* Every turn's rendered `expected_sql` runs read-only with state `SUCCEEDED`, recorded in `followups_notes.md`.
* Chains are their **own category, outside the gate**: `coverage` counts them apart (not in the question total, per-view minimum or type mix; every turn needs `expected_sql`), `to_space_benchmarks`, `run_eval` and `run_benchmark` skip them, and `score` never includes them.
* Triage chain failures **MV-first** with the ladder like any other failure (filter carry-over: step 1 dimension comment, then 8; basis drift: steps 1 and 3, then 8). An agent instruction for a chain needs the exhaustion record.

### 2b. Benchmark versions

A question records the version it last changed in: `benchmark_version: <n>` with `version_reason: <why>` (required above 1). `benchmark.benchmark_version(qs)` is the set's version. A new version is made only by the **owner** (or a session whose authorizations carry an explicit owner request naming the questions): correct the accepted questions, set their `benchmark_version` to the new number with a reason, and run coverage and every changed `expected_sql` again. Raise the request when `benchmark.defect_review_due(qs)` is true (tagged defects above `DEFECT_REVIEW_SHARE` of the tuning split): write it in the iteration file and the session's `requests`, with the tagged ids and reasons. Never correct a question without that request.

## 3. Coverage check (before any evaluation)

```
gos-benchmark coverage docs/tuning/benchmark ontology-metric-views/metric_views
# same as: python -m genie_ontology_modeled_knowledge_sdk.benchmark coverage <questions_dir> <metric_views_dir> [--json]
```

Exit 0 is required. Exit 1 lists the problems (too few or too many questions, a view below `MIN_PER_VIEW`, an untagged measure or dimension, cross-view share below `MIN_CROSS_VIEW_SHARE`, an unused type, a missing `type:` tag or `expected_sql`, unknown names): add or fix questions, then re-run. Never evaluate on a set that fails coverage.

## 4. Evaluate

```python
from genie_ontology_modeled_knowledge_sdk import benchmark, geniespace

qs = benchmark.load_question_set("docs/tuning/benchmark")
splits = benchmark.assign_splits(qs)  # HOLDOUT_SHARE by default
section = benchmark.to_space_benchmarks(qs)  # into build_space(..., benchmarks=section)
# render + deploy the agents bundle (approved sessions only), then:
# Genie benchmark evaluation run, both splits. timeout_s defaults to
# benchmark.eval_timeout_s(len(qs)); never pass a smaller literal.
# warehouse_id lets results without rows be re-scored from the warehouse.
# execution_mode defaults to "chat" (benchmark.DEFAULT_EXECUTION_MODE, the API's only mode): tune and gate in one mode.
run = benchmark.run_eval(space_id, ws, questions=qs, warehouse_id=warehouse_id)
summary = benchmark.score(run.results, splits)
entry = benchmark.history_entry(
    k, label, summary, eval_run_id=run.eval_run_id, changes=changes, execution_mode=run.execution_mode
)
history = benchmark.append_history("docs/tuning/accuracy_history.json", entry)
benchmark.write_iteration_md(
    f"docs/tuning/iterations/{kk}.md",
    entry,
    state=benchmark.asymptote(history),
    results=run.results,
    plan_applied=plan_path,
    next_plan=next_plan_path,
)
```

* **Follow-up chains** are not space benchmarks; ask them with `chains = benchmark.run_chains(space_id, qs, ws, warehouse_id=warehouse_id, params="docs/registration/resolved_target.json")` (turn 1 starts a conversation, later turns are messages in it). `params` resolves the `${target_catalog}` / `${target_schema}` tokens in each turn's `expected_sql` (committed chains stay tokenized); without it a tokenized set raises before any turn is asked (SDK 0.2.2; on 0.2.1 the tokens reached the warehouse and every turn scored 0). Pass `followup=benchmark.score_chains(chains)` and `benchmark_version=benchmark.benchmark_version(qs)` to `history_entry`, `questions=qs, chains=chains` to `write_iteration_md`. The follow-up block is reported per chain and per turn, never in the tuning or holdout accuracy.
* All questions, holdout included, are loaded into the agent's benchmarks (benchmarks do not feed answers), so one evaluation run scores both splits.
* **Run mode:** Genie benchmarks run in Chat, Agent or Flash mode, but the eval-runs API runs Chat only (it refuses Agent and Flash, "not yet supported"), so builds tune and gate in Chat. All three modes read the same agent context, so never tune them separately. An owner can run Agent and Flash from the UI as a comparison (questions that pass in one mode and fail in another point to context that one mode compensates for, ladder step 1 first). Every history entry records `execution_mode`.
* **Fallback:** if the eval-runs API is refused or unavailable, use `benchmark.run_benchmark(space_id, qs, ws, warehouse_id=..., params="docs/registration/resolved_target.json")` (bounded concurrency, 429/5xx backoff) and say so in the iteration file. Pass `warehouse_id` so `expected_sql` is evaluated, and `params` so its tokens are resolved.
* **Timeout:** leave `timeout_s` unset (`benchmark.eval_timeout_s` of the question count) or pass `benchmark.eval_timeout_s(n)`. A literal below 1800 is never allowed in a plan, notebook or skill (a test checks this).
* **Row basis:** every result has `basis` = `eval` (rows from the evaluation result), `rerun` (the result had no rows, so the generated and expected SQL were re-run on `warehouse_id`, capped at `RERUN_ROW_CAP`) or `none` (nothing compared). Show `Summary.rows_basis` (the `Row basis` line of `write_results_md`) in `iterations/<kk>.md`; a high `none` count means `unit_mismatch` could not be detected, so pass `warehouse_id`.
* Accuracy is `benchmark.score`'s definition; quote the "Scoring definition" section of the `benchmark.py` docstring in `iterations/00_baseline.md` instead of restating it. `unit_mismatch` and `needs_review` are misses; `write_iteration_md` counts every miss by `benchmark.failure_class` (`unit_mismatch`, `needs_review`, `no_sql`, `sql_failed`, `wrong_answer`) and lists unit mismatches in their own section: they point to `format` or grading problems rather than semantics.

## 4b. Cross-view, KPI agreement and routing categories (B24, B28, B32)

**Cross-view (B24).** Questions tagged `type:cross_view` or with two or more `view:` tags are scored inside the gate and **also separately**: `Summary.cross_view` (`all`, `tuning`, `holdout`), the "Cross-view accuracy" row of `write_results_md`, `history_entry(...)["cross_view"]` and two rows of `iterations/<kk>.md`. Report it in every iteration; a cross-view failure is triaged like any other (join issue first: ladder step 7), and the query-time join examples in `docs/previews/query_time_joins.md` are the agent-layer fix only after the exhaustion record.

**KPI agreement (B28).** When the run has a dashboard (plan 62), compare every KPI tile with the SDK's own agent, against the **draft dev dashboard** (D5):

```python
mismatches = benchmark.kpi_agreement(
    "ontology-dashboards/<name>.lvdash.json",
    space_id,
    ws,
    warehouse_id=warehouse_id,
    questions=qs,
    params=resolved_target,
    dashboard_genie_space_id=dashboard_genie_id,  # refused if passed as the agent (D6)
    backlog_path="docs/recommendations/local_mv_backlog.md",
)
rate = benchmark.kpi_agreement_rate(len(benchmark.kpi_tiles(path, resolved_target)), mismatches)
```

* A KPI tile is a `counter` widget; its question is the benchmark question tagged `tile:<widget name>`. The generated companion dashboard has one counter per metric view, `kpi_<view>` (first measure, ungrouped dataset `ds_<view>_kpi`); write one tagged question per counter. `rate` is `None` when the dashboard has no counter tiles: record "not tested", never 100%. The tile's dataset query runs read-only on the warehouse; the question is asked of the SDK's agent, **never** the dashboard's auto-created Genie space (D6).
* Each `Mismatch` carries both values (`dashboard_value`, `agent_value`), or an `error`. Local `dash_` measures are checked too; their mismatch links to its `local_mv_backlog.md` row (`backlog_row`).
* Target: `rate >= KPI_AGREEMENT_TARGET` (0.95). Every mismatch is a **tuning input**: triage it MV-first like a tuning-split failure (usually a measure definition, `FILTER` or `format`, steps 4-6); a mismatch on a local `dash_` measure is fixed by promoting it per its backlog row, not by an agent instruction. List the mismatches and the rate in `iterations/<kk>.md`.

**Routing (B32 item 9).** Only for a domain with a sub-agent router (`docs/previews/subagents.md`). Routing questions carry `expected_subagents` (`[one]` single, `[two or more]` multi, `[]` negative: no subagent should answer) and live in their own file (`docs/tuning/benchmark/routing.yml`), outside the gated question set, `coverage` and `to_space_benchmarks`.

```python
rs = benchmark.run_routing(router_space_id, routing_qs, ws, subagents={name: space_id, ...}, warehouse_id=warehouse_id)
routing = benchmark.score_routing(rs)
entry = benchmark.history_entry(k, label, summary, routing=routing)
benchmark.write_iteration_md(path, entry, results=run.results, routing=rs)
```

* Routing runs on the **parent in Agent mode** (`ROUTING_MODE`); Chat mode ignores subagents, so `run_routing(mode="chat")` is refused.
* **Routing failures are tracked apart from SQL failures**: `routing_failures` (`ROUTING_FAILURES`: `not_observed`, `missed_subagent`, `extra_subagent`, `routed_negative`) versus `sql_failures` (`FAILURE_CLASSES`, only for correctly routed questions). `not_observed` means the response did not show which subagent answered; it is not a miss, but report its count.
* **Routing tuning order** (`ROUTING_TUNING_ORDER`): metric views first (subdomain comments, synonyms), then subagent titles, descriptions and guidance (router file), then the parent's instructions last.

## 5. Triage tuning-split failures

Only failures in the tuning split. Classify each with exactly one category:

| Category | Symptom | Typical first ladder step |
|---|---|---|
| Missing measure | no measure computes what was asked; the agent improvises SQL or answers in text | 6 |
| Synonym gap | the agent picks the wrong measure or dimension, or cannot find the term | 2, 3 |
| Join issue | wrong totals (fan-out), missing rows, or the agent joins two views itself | 7 |
| Ambiguity | the term has two valid business meanings; the agent picks the other | 1, then 6 (split into two measures), 8 |
| Filter / edge | a business-rule `FILTER` is missing, or nulls / zero denominators are mishandled | 5 |
| Unit / format | failure class `unit_mismatch` (ratio vs percentage) or wrong number format | 4 |
| Benchmark defect | the expectation itself is wrong | none: tag the question `benchmark_defect: <reason>`, never tune for it; corrections only in a new version (2b) |

## 6. The fix ladder

| Step | Layer | Change |
|---|---|---|
| 1 | metric view | `comment` on the measure, dimension or view |
| 2 | metric view | `synonyms` |
| 3 | metric view | `display_name` |
| 4 | metric view | `format` |
| 5 | metric view | measure/dimension expression or `FILTER` |
| 6 | metric view | new measure or dimension (right grain) |
| 7 | metric view | join fix per `verified_cardinality`, or move a measure to the right-grain view |
| 8 | glossary | glossary term file + draft UC Page |
| 9 | agent | one text instruction |
| 10 | agent | one example SQL, multi-step questions only |

Steps 9 and 10 need an **exhaustion record** for the failure, written in the tuning plan before the agent change:

```json
{"question_id": "sales_042", "category": "Ambiguity",
 "tried": [{"step": 1, "iteration": 1, "result": "still failing"},
           {"step": 6, "iteration": 2, "result": "still failing"},
           {"step": 8, "iteration": 2, "result": "not applicable: no glossary term"}]}
```

Every step 1-8 that applies is tried in an earlier iteration; a step that does not apply says why. No record, no agent change.

## 7. Tuning plans and the iteration loop

* The baseline (iteration 0) writes `docs/tuning/iterations/00_baseline.md`, the first history entry (`label: baseline`) and `docs/tuning/tuning_plan_01.md`.
* Iteration `k` applies `tuning_plan_<kk>.md`: mark each action `applied` or `reverted` with a one-line outcome, validate (`gos-validate-mv` on the metric views folder exits 0), re-register / redeploy what changed, re-evaluate, `append_history`, write `iterations/<kk>.md` (per split, per view, per type, delta, fixed / regressed / still failing tuning questions, `benchmark_defect` list), run `benchmark.asymptote`, and write `tuning_plan_<kk+1>.md` from fresh triage unless the rule is reached.
* A plan groups actions **by metric view**, each with ladder step, question ids, expected effect, status (`planned` / `applied` / `reverted`) and outcome (template in references).
* An action that broke previously passing questions is reverted in the next plan unless the net gain is positive and explained.
* At least `MIN_FIX_ITERATIONS` plans are applied in full, whatever the curve shows.

## 8. Stop rule

`benchmark.asymptote(history)` returns `{reached, reason, fix_iterations, last_deltas_pp, holdout_gap_pp, exhausted, benchmark_version, window_restarted}`. Only entries of the latest `benchmark_version` enter the window and the holdout best, so a new benchmark version **restarts the window** (it needs `ASYMPTOTE_WINDOW + 1` evaluations on the new version); plans applied count over all versions. The summary names the score on the original and on the corrected version; the final evaluation is always on the latest version. It is reached when at least `MIN_FIX_ITERATIONS` plans were applied, the tuning-split accuracy gained less than `ASYMPTOTE_DELTA_PP` in each of the last `ASYMPTOTE_WINDOW` iterations (or is 100%), and the latest holdout accuracy is within `HOLDOUT_TOLERANCE_PP` of its best.

* **Conditional iterations** (after the required plans): first run `asymptote`. If `reached`, write `iterations/<kk>.md` with `converged at iteration <j>` and the `asymptote` output, change nothing else, and finish.
* If `exhausted` (not reached after `MAX_FIX_ITERATIONS` plans), say so plainly in `tuning_summary.md`; the owner decides whether to add iterations or to accept the curve by committing `docs/tuning/owner_acceptance.md` (date, the accepted `asymptote` output, why). Never write that file yourself.
* A falling holdout while the tuning split rises is overfitting: revert the latest agent-layer changes first.

## 9. Summary

The last iteration writes `docs/tuning/tuning_summary.md` (template in references): accuracy curve for both splits, every change by ladder step and iteration, remaining failures with category and exhausted steps, and the count of instructions and example SQL with the reason each was needed.

## 10. Final evaluation: independent report simulation

After tuning, a **separate session** that never read `docs/tuning/**` or the agent's instructions, example SQL or benchmarks evaluates the agent the way report builders use it: personas, multi-turn conversations, ground truth pre-registered on the **source tables** (not the metric views). Method, rubric and outputs: [references/report-simulation.md](references/report-simulation.md). The tuning session does not run it.

### 10a. Triage report-simulation failures, MV fixes first (B37)

The report simulation is independent, so its failures are new evidence the benchmark could not give (in build 1, 5 of 6 failure themes were metric view coverage gaps). A later tuning or synthesis session reads `docs/evaluation/report_simulation_results.md` (never the ground truth SQL as a template) and triages every `wrong`, `partial` and `no_answer` turn in the **same MV-first order** as the fix ladder:

| Report symptom | Category | First fix (ladder step) |
|---|---|---|
| Refusal or fallback because a slice is missing ("by order year", "by supplier region", "top customers" answered per nation) | Missing dimension | 6: add the dimension to the KPI's view through a verified join, and add the slice to the persona slice list if it was missing |
| Quarter or month shown as a date or timestamp | Missing label | 6: add the `yyyy-Qn` / `yyyy-MM` label dimension (`mv_yaml` MV008) |
| Basis drifts between turns (quantity vs lines, header vs line) | Ambiguity | 1 and 3: basis first in the comment, basis in the name or `display_name`; 8: pin the default basis in the glossary |
| Answer from the wrong view (a return rate computed from the revenue view) | Missing dimension or synonym gap | 6 or 2 on the right view first; only then a cross-view comment |
| Filter carried over from an earlier turn where the question names a wider scope | Follow-up scoping | 1 (dimension comment: the wider filter replaces the narrower one), 8 (glossary); 9 only with an exhaustion record |
| Numbers differ for the same basis and filters | Wrong measure | 5 |

Record one row per failing turn in the tuning plan (`report turn`, theme, category, ladder step, metric view), apply the metric view fixes, validate (`gos-validate-mv` exits 0 with no MV008 warning), and write benchmark questions that reproduce each theme (tagged `source:report_simulation`) so the next tuning loop measures them. Agent instructions (steps 9-10) need the exhaustion record as for any other failure. The report simulation is then re-run by a new independent session; never re-grade the old reports.

## Output checklist

- [ ] `docs/tuning/benchmark/`: one file per view group plus `cross_view.yml`, tagged per the schema, every `expected_sql` ran `SUCCEEDED`; `gos-benchmark coverage` exits 0.
- [ ] Questions loaded into the agent's benchmarks; evaluation via `benchmark.run_eval` (or the recorded `run_benchmark` fallback); both splits scored.
- [ ] `accuracy_history.json` has the baseline and one entry per applied plan; `iterations/<kk>.md` per run.
- [ ] `followups.yml`: at least one chain per persona report theme, every turn's `expected_sql` ran `SUCCEEDED`; follow-up results reported apart from the gate.
- [ ] `benchmark.frozen_changes` is `[]` for every tuning session; suspected defects tagged `benchmark_defect`, not edited; a version review requested when `defect_review_due`.
- [ ] Only tuning-split failures triaged; holdout read as numbers only.
- [ ] Every agent change (steps 9-10) has an exhaustion record.
- [ ] At least `MIN_FIX_ITERATIONS` plans applied; tuning stopped by `benchmark.asymptote` (or `exhausted` stated).
- [ ] `tuning_summary.md` written.
- [ ] When a report simulation exists: every failing turn triaged MV-first (section 10a), its metric view fixes applied before any agent change, and a reproducing benchmark question per theme.
