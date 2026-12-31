# Benchmark Mode Matrix and Cross-Validation Design (owner stop P2-5) - 2026-12-20

Owner session (Genie Code), after the child `bakehouse2` build passed. Covers the benchmark execution mode question (observation 19), the Chat / Agent / Flash comparison on the final child agent, and the build-3 cross-validation design.

## Problems

1. The tuning loop scores every iteration with Genie benchmark evaluation runs, but nothing recorded which execution mode (Chat, Agent, Flash) they used, and users ask the child agent in Agent mode.
2. The holdout (33 questions) was the only overfitting guard, and it reacted late: iteration 4 raised tuning accuracy and lost 6.1 pp of holdout.
3. All 8 follow-up chains fell in the tuning split, so chain fixes had no out-of-sample check.

## Findings

### Child build verdict

Run `557758343291315` (repair `902773649368409`, 3/16 repairs): `build_verdict` attempt `289987552571459` SUCCESS, `BUILD_PASSED: 12 wave gate(s) passed (6 disabled wave(s) skipped: 0, 1, 2, 3, 4, 4b)`. Waves 5-16 pass; waves 14-16 were checked by gate only. Final iteration 6 (SDK record): tuning 94.1% (95/101), holdout 90.9% (30/33), cross-view 92.6% (50/54), chains 3/8, turns 15/24.

### Benchmark API and modes (verified)

* `POST /api/2.0/genie/spaces/{id}/eval-runs` (Beta) refuses `execution_mode` AGENT and FLASH: `NotFound: Agent mode and Flash are not yet supported for benchmark evaluation runs`. CHAT works and is the server default. GET and list never return `execution_mode`, even for runs started in the UI. So every build-2 evaluation run, and the whole tuning curve, is Chat (confirmed in the UI).
* `benchmark_question_ids` limits a run to named benchmarks (they must already be in the agent; at most 500 per agent). Two 3-question Chat runs started one second apart both finished (`01f1fc3e915b1e73a4732006e0216559`, `01f1fc3e91f3143691d20d538e7a7817`, 3/3 each). Full-size concurrent API runs are untested; the owner's two UI runs ran at the same time without problems.
* Single questions in Agent or Flash mode work through `POST /api/2.0/genie/agents/{space_id}/responses`: body `{"input":[{"type":"message","role":"user","content":[{"type":"input_text","text":Q}]}],"execution_mode":"FLASH"|"STANDARD"}`, `Accept: text/event-stream`. A plain-string `input` returns 400. Test conversation `01f1fc434a491e67a3437caf1b28d58d` on the child space. No SDK call uses this endpoint yet.

### Mode matrix (final child agent, Genie's judge, 134 single questions)

| Run | Mode | Eval run | All | Tuning | Holdout | Cross-view |
|---|---|---|---|---|---|---|
| Iteration 6 | Chat (API) | `01f1fc2ed8ae18b285e7778d1a60b0ca` | 125/134 (93.3%) | 95/101 (94.1%) | 30/33 (90.9%) | 50/54 (92.6%) |
| Rerun | Chat (API) | `01f1fc3adf5012f2b8ec87d00ceda407` | 122/134 (91.0%) | 95/101 (94.1%) | 27/33 (81.8%) | 47/54 (87.0%) |
| Owner UI | Agent | `01f1fc41c930101b9ce35b05a8e28d6a` | 132/134 (98.5%) | 99/101 (98.0%) | 33/33 (100%) | 53/54 (98.1%) |
| Owner UI | Flash | `01f1fc4166f01b2584100bee9e46e398` | 132/134 (98.5%) | 101/101 (100%) | 31/33 (93.9%) | 52/54 (96.3%) |

The iteration 6 row matches the SDK's own record exactly. Splits come from `docs/tuning/splits.json` in the child; cross-view means `type:cross_view` or two or more `view:` tags. Chains are not part of evaluation runs and are not in the table.

The 19 questions that differ between runs (all others pass in all four):

| Question | Split | Chat | Chat rerun | Agent | Flash | Reading |
|---|---|---|---|---|---|---|
| a-008 | tuning | fail | fail | ok | ok | Chat only |
| x-034 | holdout | fail | fail | ok | ok | Chat only |
| x-045 | holdout | fail | fail | ok | ok | Chat only |
| x-054 | tuning | fail | fail | ok | ok | Chat only |
| x-052 | holdout | fail | fail | ok | fail | Chat and Flash |
| b-012 | tuning | fail | ok | ok | ok | Chat flip |
| b-015 | tuning | fail | ok | ok | ok | Chat flip |
| b-020 | tuning | fail | ok | ok | ok | Chat flip |
| b-054 | tuning | fail | ok | ok | ok | Chat flip |
| b-014 | tuning | ok | fail | ok | ok | Chat flip |
| b-025 | holdout | ok | fail | ok | ok | Chat flip |
| b-031 | holdout | ok | fail | ok | ok | Chat flip |
| b-047 | holdout | ok | fail | ok | ok | Chat flip |
| x-016 | tuning | ok | fail | ok | ok | Chat flip |
| x-029 | tuning | ok | fail | ok | ok | Chat flip |
| x-035 | tuning | ok | fail | ok | ok | Chat flip |
| a-024 | tuning | ok | ok | fail | ok | Agent only |
| x-024 | tuning | ok | ok | fail | ok | Agent only |
| x-053 | holdout | ok | ok | ok | fail | Flash only |

Reading:

* Agent and Flash score 7 more questions than the better Chat run, but none of the four "Chat only" questions is a Chat limit (see Benchmark review below): two are benchmark defects and two are correct Chat answers judged wrong.
* Chat noise: 11 questions flipped between two runs of the same agent, net 3. Single-run Chat moves of a few questions are noise; the holdout moved 3 questions (9.1 pp) between the two Chat runs with no change at all.
* `a-008`, `x-054` and `b-054` (session 17 defect candidates) are benchmark defects after all; Agent and Flash passed them by tie luck or judge leniency. Corrected in benchmark version 2 (see Benchmark review).
* Agent and Flash have one run each; their noise is not measured, and their 1-2 question differences mean nothing yet.
* Do not read the matrix as "Agent is 5 points better": after the review, most of the gap is benchmark defects and judge inconsistency. A fair mode comparison needs the version 2 benchmark and repeat runs per mode.

### Benchmark review (5 questions)

Per question, expected vs actual SQL, rows and judge reasons in all four runs:

| Question | Finding | Class | Action |
|---|---|---|---|
| a-008 | Top 5 cut through a four-way tie at 7 active customers (ranks 3-6); Chat broke the tie by state name (Hawaii), the expected rows had Oregon by chance. Agent and Flash matched by chance. | Defect: tie at the `LIMIT` cutoff | v2: top 6 (7th place is 6), state-name tie-break |
| x-054 | Nine sales tie at the 180 maximum; Chat returned exactly the expected transaction and amount but the expected SQL added an unrequested franchise id. Flash returned a different tied transaction and passed. | Defect: tied maximum, unrequested column | v2: ask for the top amount and how many sales hit it (180, 9) |
| b-054 | Answer is NULL by design (no suppliers). Chat run 1 and Flash wrote identical SQL with identical results: Chat BAD, Flash GOOD. Expected SQL adds an unrequested franchise count. | Defect: unrequested column; judge inconsistent | v2: question also asks the count (NULL, 21) |
| x-034 | All four runs wrote the same single-view query (sales view `Unique Customers`) with the same answer as expected (66471, 300); Chat BAD (`RESULT_MISSING_COLUMNS`, `INCORRECT_TABLE_OR_FIELD_USAGE`), Agent and Flash GOOD. | Judge inconsistency; cross-view tag doubtful | none yet |
| x-045 | All four found 5 of 9 stores (55.6%); Chat gave a percentage (55.56) where the expected is a fraction (0.556): `INCORRECT_METRIC_CALCULATION`. | Scale ambiguity in "share"; judge | none yet (state "as a fraction" in a later version) |

* Cross-view tags: in `x-054`, `x-034` and `x-045` every mode answered from the sales view alone (it exposes `Has Supplier Record` and `Unique Customers`), so these questions do not need two views and inflate the cross-view count. The same fields are the ones coverage reports as "never asked about" on the sales view.
* Coverage exits 1 with 3 problems (untagged sales and customer-activity fields) for both version 1 and version 2: pre-existing, most likely from metric view tuning after the benchmark froze, not from this change.

## Changes

* `cde1738`, then fix `adc5768` (pushed, unreleased, build 3): `run_eval(..., execution_mode="chat")` with `EXECUTION_MODES` and `EvalRun.execution_mode`; `history_entry(..., execution_mode=)`; plans 11 and 12, the `ontology-tuning` skill, CHANGELOG "Unreleased (build 3)", observation 19 ("fixed (unreleased, build 3)"). The default is Chat because the API refuses the others. pytest 963 passed, 5 skipped; ruff 0.17.7 clean. Version stays 0.2.2; the published UC skill differs from the repo until the next release.
* `38981cd` (pushed): [tuning-cross-validation.md](../design/tuning-cross-validation.md), build-3 design draft, not implemented.
* Child `a1c4e85` (pushed, branch `genie-build-bakehouse2`): benchmark version 2 owner correction of `a-008`, `x-054`, `b-054` (`benchmark_version: 2` with `version_reason`); changed `expected_sql` re-run (SUCCEEDED; one-extra-row check shows no tie at the cutoff); set version 2, exactly 3 questions changed. The live Genie space still has version 1 benchmarks until the next deploy, and `splits.json` still says version 1 until the next baseline rewrites it.

## Decisions

* Benchmark evaluation runs stay Chat until the API accepts Agent and Flash; Agent and Flash comparisons are an owner step from the UI on the final agent.
* Cross-validation: rotating blind fold inside the tuning split; lockbox holdout unchanged. K = 3 below 250 benchmark questions, K = 5 at 250 or more.
* Follow-up chains are not folded; they get a holdout minimum (8 chains: 2, the child's `x-c02` and `x-c01`), applied from a run's baseline only.
* The blind fold is hidden from Genie Code's benchmark analysis by construction: counts only for sessions, no UI analysis of full runs in builds, defect tagging allowed but no fixes, owner analysis marks the iteration contaminated.

## Open items

* Owner go-ahead for main waves 2-18 and 2-19 (P2-5 passed); the run report should say chain scoring starts with iteration 6 (0.2.2), and decide whether `run_report_0.2.0.md` covers 0.2.x.
* `x-034`, `x-045`: decide on a version 3 (single-view retag or rewording, "as a fraction"); review `b-014`, `x-036` and the 9 failing chain turns.
* Fix the 3 coverage problems (new questions for untagged fields) before the next baseline.
* Build 3 authoring checks: one-extra-row tie check for `LIMIT` questions, expected columns not asked for, cross-view questions answerable from one view.
* Build 3: decide whether to log a per-question Agent/Flash runner on the responses endpoint; check full-size concurrent eval runs; confirm the mode of the conversation API used by chains; a second Agent run to measure its noise.
* Session 17 loaded `ontology-tuning` through the workspace fallback, not the UC id (possible observation).

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`, `tests/test_benchmark.py`, `CHANGELOG.md`, `templates/run/plans/11_benchmark_baseline.md`, `templates/run/plans/12_tuning_iteration.md`, `skills/ontology-tuning/SKILL.md`, `docs/build-2-observations.md` (`cde1738`, `adc5768`)
* `docs/design/tuning-cross-validation.md` (`38981cd`)
* Child: `customer-path/bakehouse2/docs/tuning/benchmark/group_a.yml`, `group_b.yml`, `cross_view.yml` (`a1c4e85`)
* `docs/sessions/2026-12-20_benchmark-mode-matrix.md`, `docs/sessions/INDEX.md` (this summary)
