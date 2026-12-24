# Customer Path Run Report: SDK 0.2.x (P2-5)

Written by session 81 (build-2 wave 2-18, build run `858914245062436`, 2026-12-24) from the child builds' verdicts, session summaries and the [intervention log](run_plan.md#intervention-log) (read-only). Same structure as the build-1 [run report](run_report.md). Code fixes are build-3 requests in [docs/plans/build-3/REQUESTS.md](../plans/build-3/REQUESTS.md).

P2-5 runs the customer path twice on `samples.bakehouse` with the published 0.2.x SDK, once per preview setting, and compares both children on one shared frozen benchmark. The file name keeps the plan's `0.2.0`; neither child ran only on 0.2.0 (see [SDK versions](#sdk-versions)).

## Children

| | Previews off (baseline) | Previews on |
|---|---|---|
| `.local/build-2.json` key | `customer_path_baseline_root` (**missing**, owner action [C18](../plans/build-3/REQUESTS.md#c18-record-both-customer-path-roots)) | `customer_path_root` |
| Root | `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse2/customer-path/bakehouse2` | `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse3/customer-path/bakehouse3` |
| Git folder, branch | repo `159535215544795`, `genie-build-bakehouse2` | repo `159535215548363`, `genie-build-bakehouse3` |
| Build job, passing run | `666197277893038`, run `557758343291315` | `570254609566374`, run `780404945425020` |
| Target schema | `hls_fde_dev.bakehouse2_ontology` | `hls_fde_dev.bakehouse3_ontology` |
| Pages domain | `03bc5dd2-aefe-4081-acc3-570eb6e6c78b` | `d3e01d7d-3bd8-4049-80f2-a4f9a1ffc8c3` |
| Preview settings | all `off` | `mv_relationships`, `query_time_joins`, `wikis`, `pages_publish` apply; `domain_creation` requested apply, effective suggest; `subagents_mode`, `local_mv_mode` suggest |

## Verdict

**Previews off (`bakehouse2`): passed, with owner interventions.** `.build-status/557758343291315/build_verdict.json`: `BUILD_PASSED: 12 wave gate(s) passed (6 disabled wave(s) skipped: 0, 1, 2, 3, 4, 4b)`. Waves 0-4b passed in earlier runs of the same build (run `872999132933741` failed at wave 5 on the dashboard wiring, row 18). Three owner stops needed SDK patches (0.2.1 dashboard generator, 0.2.2 chain params) or an owner exception (`mv_first`, row 19). The tuning curve reached the asymptote at iteration 6 within the budget.

**Previews on (`bakehouse3`): passed, with more owner interventions and one preview lost.** `.build-status/780404945425020/build_verdict.json`: `BUILD_PASSED: 4 wave gate(s) passed (14 disabled wave(s) skipped: 0, 1, 2, 3, 4, 4b, 5, 6, 7, 8, 9, 10, 11, 12)`. Waves 0-12 passed in earlier runs: eight failed or repaired runs and owner commits `ae81ddc`, `92de975`, `deca687`, `f37b4c4`, `5f03afc` (rows 23-37). The asymptote was not reached within 6 plans; the owner accepted the curve after a seventh, owner-planned iteration (`docs/tuning/owner_acceptance.md`, 2026-12-23).

Per preview (from `bakehouse3` `docs/previews/RECOMMENDATIONS.md`, session 19):

| Preview | Effective | Outcome |
|---|---|---|
| `mv_relationships` | apply | 2 relationships present at the end; only after a manual DDL probe (row 25, [C3](../plans/build-3/REQUESTS.md#c3-wave-0-runs-the-mv_relationships-ddl-probe)) and a deploy-flag workaround (row 26) |
| `query_time_joins` | apply | Examples in the agent (DBSQL 2026.49) |
| `wikis` | apply | **Lost**: the 3 metric view wikis were dropped by tuning re-registrations (row 38, [C5](../plans/build-3/REQUESTS.md#c5-metric-view-wikis-survive-re-registration)); 4 source-table wikis skipped (no MANAGE on `samples`) |
| `pages_publish` | apply | 24 pages PUBLISHED; certification left to a curator (R6) |
| `domain_creation` | suggest (requested apply) | No probe exists (row 40, [C4](../plans/build-3/REQUESTS.md#c4-domain-creation-probe-and-domain-lifecycle-notes)) |
| `subagents_mode` | suggest | Single agent, no router; nothing to attach |
| `local_mv_mode` | suggest | 0 local metric views, 0 backlog rows |

**Overall.** The customer path works on 0.2.x in both settings, but not hands-off: every failed gate in either child traced to a run-kit template or SDK defect, not to the data. Most of them are fixed in 0.2.1-0.2.5; build 3 should prove that with one clean run on one pinned version ([C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version), [C2](../plans/build-3/REQUESTS.md#c2-one-sdk-version-per-child-build)). Turning previews on did not lower accuracy on the shared benchmark (next section); it added owner work at setup and wave 4-6 and lost the wikis output.

## SDK versions

| Child | Scaffolded | Waves built on | Tuning and final evaluation | Shared benchmark score |
|---|---|---|---|---|
| `bakehouse2` | 0.2.0 | 0.2.0, then 0.2.1 (wave 4 on, row 17) and 0.2.2 (wave 5 on, row 19); `sdk_config.json` `sdk_version` 0.2.2 | 0.2.2 (iterations 0-6) | version 6 rescore by the owner after 0.2.3 was released (row 22) |
| `bakehouse3` | 0.2.3 (manifest and templates pinned) | 0.2.3 | iterations 0-5 on 0.2.3, iterations 6-7 (session 17) on 0.2.5 from the SDK checkout (row 39, observation 42) | 0.2.5 (`tuning_summary.md`) |

Neither child is a pure 0.2.0 build. The owner checked that `config.resolve_modes` gives the same preview modes on 0.2.3 and 0.2.5.

## Accuracy on the shared benchmark

Shared benchmark: **version 6**, 139 single-turn questions plus 8 follow-up chains (24 turns), expected SQL rewritten against `samples.bakehouse` (163/163 statements row-equal to version 5; [sdk-0.2.3 session](../sessions/2026-12-20_sdk-0.2.3-run-mode.md)). `bakehouse3` uses version 6 frozen (31 questions retagged to its fields; tags are not edits) and adds versions 7 and 8 (41 more questions). Execution mode: **Chat** for every number below (the eval-runs API runs Chat only; observation 19).

| Metric (version 6, Chat) | `bakehouse2`, previews off | `bakehouse3`, previews on |
|---|---|---|
| Source | owner rescore of the final agent (after tuning iteration 6), eval run `01f1fcb7354413f69cf1e31bb28e6c9f` | like-for-like number in `docs/tuning/tuning_summary.md`, tuning iteration 7 |
| All 139 single-turn | **131/139 (94.2%)** | **133/139 (95.7%)** |
| Tuning split | 102/106 (96.2%) | 102/104 (98.1%) |
| Holdout split | 29/33 (87.9%) | 31/35 (88.6%) |
| Cross-view | 50/54 (92.6%) | not reported on version 6 alone; 50/53 (94.3%) on the version 8 set (tuning 43/45, holdout 7/8) |
| Chains | 3/8 chains (37.5%), 15/24 turns (62.5%), tuning iteration 6, SDK 0.2.2 | 1/8 chains (12.5%), 13/24 turns (54.2%), iteration 7 |

Read with care:

* Only the **all-139** row compares the same questions the same way. The splits differ (106/33 against 104/35), so split rows are close but not identical sets ([C10](../plans/build-3/REQUESTS.md#c10-copied-benchmarks-source-table-ground-truth-field-rename-map-shared-split)). The 2-question gap (131 vs 133) is inside the Chat rerun noise of about 3 questions seen on `bakehouse2` (122/134 against 125/134).
* `bakehouse2`'s chain score predates the version 6 rewrite and was not rescored; the chain comparison is indicative only. `bakehouse3`'s failing gender chain `x-c08` explains part of its gap.
* `bakehouse2` in the UI: Agent and Flash scored 139/139 on version 6. `bakehouse3` has no Agent or Flash run.
* Each child's own full benchmark: `bakehouse2` 94.1% tuning (95/101), 90.9% holdout (30/33) on its native set at iteration 6 (baseline 69.3%/72.7%); `bakehouse3` 96.9% tuning (127/131), 90.2% holdout (37/41) on version 8 at iteration 7 (baseline 58.8%/70.7% on version 7). These are different question sets and are not comparable.

## Tuning curve and asymptote

| Child | Iterations | Asymptote | Changes | Remaining tuning failures |
|---|---|---|---|---|
| `bakehouse2` | 6 fix iterations | reached at iteration 6 | 33 applied, 1 reverted; 30 metric view, 3 agent (top-N instruction reverted in iteration 5, `mv_first` owner exception) | 8: 5 benchmark defects (b-054, x-054, a-008, b-014, x-036), 3 wrong (b-012, b-020, b-015) |
| `bakehouse3` | 6 fix iterations + 1 owner-planned (Customer Gender dimension) | not reached (exhausted, holdout gap 3.76 pp at iteration 6); owner accepted after iteration 7 | metric view layer only; 0 agent text instructions, 2 example SQLs from the initial build | 4: a-031 (benchmark defect), x-039 (RANK vs LIMIT 10), x-015 (extra Product column), a-035 (regression) |

The previews-on child changed the field set during synthesis (sales measures: 5 shared of 19 and 25), which is why the frozen benchmark needed retagging and coverage additions (rows 31-35) and why only the version 6 like-for-like number is fair. Its two remaining wrong answers need agent instructions, which the build rules exclude ([C13](../plans/build-3/REQUESTS.md#c13-mv_first-self-check-and-the-agent-layer-residue)).

## Report simulation

| Child | Turns | Cross-view turns | KPI agreement |
|---|---|---|---|
| `bakehouse2` | 29/32 (90.6%), 4 personas | 3/3 | 3/3 (100%) |
| `bakehouse3` | 36/36 (100.0%), 4 personas | marked per persona | 3/3 (100%) |

Different personas and ground truth per child, so this is a check per child, not a comparison.

## Intervention log, closed

Every intervention links a documented prerequisite or a build-3 request. Full rows: [run_plan.md](run_plan.md#intervention-log) rows 16-41.

| Row | Child | Cause | Closed by |
|---|---|---|---|
| 16 | `bakehouse2` | Monitor lacked `CAN_READ` on the child Git folder | Step 12a (prerequisite); [C14](../plans/build-3/REQUESTS.md#c14-setup-prerequisites-for-the-child-git-folder) |
| 17 | `bakehouse2` | 0.2.0 dashboard generator defect | Fixed in 0.2.1; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 18 | `bakehouse2` | No session wires the dashboard into the agents bundle (observations 15, 16) | Fixed in 0.2.4; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 19 | `bakehouse2` | Chains ran tokenized SQL; `mv_first` skipped (observations 17, 18) | Chains fixed in 0.2.2; [C13](../plans/build-3/REQUESTS.md#c13-mv_first-self-check-and-the-agent-layer-residue) |
| 20 | `bakehouse2` | Discover domain limits; setup defects | [C4](../plans/build-3/REQUESTS.md#c4-domain-creation-probe-and-domain-lifecycle-notes), [C15](../plans/build-3/REQUESTS.md#c15-setup-and-skills-defects-found-by-the-owner) |
| 21 | `bakehouse2` | Benchmark defects found only after the baseline (observations 20-24) | [C11](../plans/build-3/REQUESTS.md#c11-benchmark-authoring-checks-before-the-baseline), [C12](../plans/build-3/REQUESTS.md#c12-local-keys-and-hierarchies-in-eda-and-metric-view-design) |
| 22 | `bakehouse2` | Mode not recorded; ground truth on the child's own views (observations 19, 25) | Fixed in 0.2.3; [C10](../plans/build-3/REQUESTS.md#c10-copied-benchmarks-source-table-ground-truth-field-rename-map-shared-split) |
| 23 | `bakehouse3` | Monitor `CAN_READ` again | Step 12a; [C14](../plans/build-3/REQUESTS.md#c14-setup-prerequisites-for-the-child-git-folder) |
| 24 | `bakehouse3` | Owner file in the Git folder during a run | [C14](../plans/build-3/REQUESTS.md#c14-setup-prerequisites-for-the-child-git-folder) |
| 25 | `bakehouse3` | DDL probe never runs; nested joins; owned paths (observations 26-28) | [C3](../plans/build-3/REQUESTS.md#c3-wave-0-runs-the-mv_relationships-ddl-probe); others fixed in 0.2.4/0.2.5 |
| 26 | `bakehouse3` | Deploy flag only in plan 06 (observation 29) | Fixed in 0.2.4; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 27 | `bakehouse3` | Dashboard wiring recurred on 0.2.3 (observation 30) | Fixed in 0.2.4; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 28 | `bakehouse3` | Required check reported `skipped` (observation 31) | Template fixed in 0.2.4; [C16](../plans/build-3/REQUESTS.md#c16-genie-build-waves-integrator-push-and-required-check-results) |
| 29 | `bakehouse3` | No-op deploy cannot be fresh (observation 32) | Fixed in 0.2.4; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 30 | `bakehouse3` | UC skills not loaded by id; CLI interactive-only | [C15](../plans/build-3/REQUESTS.md#c15-setup-and-skills-defects-found-by-the-owner) |
| 31 | `bakehouse3` | Frozen benchmark tags name the other child's fields (observation 33) | Owner decision B39; [C10](../plans/build-3/REQUESTS.md#c10-copied-benchmarks-source-table-ground-truth-field-rename-map-shared-split) |
| 32 | `bakehouse3` | `coverage_gaps.md` not owned | Fixed in 0.2.4; [C1](../plans/build-3/REQUESTS.md#c1-customer-path-regression-run-on-one-pinned-sdk-version) |
| 33 | `bakehouse3` | Integrator push refused (observation 34) | [C16](../plans/build-3/REQUESTS.md#c16-genie-build-waves-integrator-push-and-required-check-results) (genie-build-waves item 34) |
| 34 | `bakehouse3` | Plan rows left `planned` (observation 37) | [C7](../plans/build-3/REQUESTS.md#c7-tuning-plan-rows-record-each-actions-outcome-as-it-is-applied) |
| 35 | `bakehouse3` | Coverage questions without splits (observations 35, 38) | [C8](../plans/build-3/REQUESTS.md#c8-evaluation-fails-on-benchmark-ids-missing-from-splitsjson) |
| 36 | `bakehouse3` | Asymptote not reached; SUCCESS session cannot be re-run (observation 40) | Owner acceptance (prerequisite, row 15); [C17](../plans/build-3/REQUESTS.md#c17-genie-build-waves-re-run-a-finished-session-with-owner-notes) |
| 37 | `bakehouse3` | `unmodeled:` tags not retagged (observation 41) | [C9](../plans/build-3/REQUESTS.md#c9-retag-unmodeled-questions-when-a-plan-adds-the-field) |
| 38 | `bakehouse3` | Wikis dropped by re-registration (observation 39) | [C5](../plans/build-3/REQUESTS.md#c5-metric-view-wikis-survive-re-registration) |
| 39 | `bakehouse3` | Mixed SDK versions (observation 42) | [C2](../plans/build-3/REQUESTS.md#c2-one-sdk-version-per-child-build) |
| 40 | `bakehouse3` | Preview owner items R1-R6; `resolve_modes` input shape | [C4](../plans/build-3/REQUESTS.md#c4-domain-creation-probe-and-domain-lifecycle-notes), [C5](../plans/build-3/REQUESTS.md#c5-metric-view-wikis-survive-re-registration), [C6](../plans/build-3/REQUESTS.md#c6-resolve_modes-accepts-the-whole-capabilities-object) |
| 41 | both | `customer_path_baseline_root` missing from `.local/build-2.json` | [C18](../plans/build-3/REQUESTS.md#c18-record-both-customer-path-roots) (owner) |

## Owner actions

1. Add `customer_path_baseline_root` = `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse2/customer-path/bakehouse2` to `.local/build-2.json` (P2-5 done_when; session 81 cannot edit `.local/`).
2. Decide the build-3 requests C1-C18.
3. `bakehouse3` open items R1-R6 (domain probe, domain decision, re-apply and publish wikis, source-table wikis, page certification).
