# Build-3 Requests

Status: **proposed, not decided** (written by session 81, build-2 wave 2-18, build run `858914245062436`, 2026-12-24). The owner decides each request before build-3 planning. Source: the P2-5 customer path on SDK 0.2.x, two children on `samples.bakehouse`: `bakehouse2` (previews off, baseline) and `bakehouse3` (previews on). See the [run report](../../customer-path/run_report_0.2.0.md) and the [intervention log](../../customer-path/run_plan.md#intervention-log) (rows 16-41). Each request names the intervention-log rows (`row N`) and [build-2 observations](../../build-2-observations.md) rows (`obs N`) it closes. Same format as [build-2 requests](../build-2/REQUESTS.md): problem, evidence, change, files, acceptance criteria. Run, job and eval ids for the evidence are in the child projects' session notes and in the run report.

IDs start at C1. Requests marked **(genie-build-waves)** change the framework, not this SDK; they are listed here so the customer path has one list, and each names its genie-build-waves backlog item when one exists. Observations already fixed in 0.2.1-0.2.5 get no request of their own: C1 is the run that proves those fixes together.

| # | Request | Closes | Size |
|---|---|---|---|
| C1 | [Customer-path regression run on one pinned SDK version](#c1-customer-path-regression-run-on-one-pinned-sdk-version) | rows 17, 18, 22, 24, 25, 26, 27, 28, 29, 31, 32, 35; obs 15, 16, 17, 19, 27-33, 35, 36 (verifies the shipped fixes) | M |
| C2 | [One SDK version per child build](#c2-one-sdk-version-per-child-build) | row 39; obs 42 | M |
| C3 | [Wave 0 runs the `mv_relationships` DDL probe](#c3-wave-0-runs-the-mv_relationships-ddl-probe) | row 25; obs 26 | S-M |
| C4 | [Domain creation probe and domain lifecycle notes](#c4-domain-creation-probe-and-domain-lifecycle-notes) | rows 20, 40 (R1, R2) | S-M |
| C5 | [Metric view wikis survive re-registration](#c5-metric-view-wikis-survive-re-registration) | rows 38, 40 (R3, R4); obs 39 | M |
| C6 | [`resolve_modes` accepts the whole capabilities object](#c6-resolve_modes-accepts-the-whole-capabilities-object) | row 40 (session 19 note) | S |
| C7 | [Tuning plan rows record each action's outcome as it is applied](#c7-tuning-plan-rows-record-each-actions-outcome-as-it-is-applied) | row 34; obs 37 | S |
| C8 | [Evaluation fails on benchmark ids missing from `splits.json`](#c8-evaluation-fails-on-benchmark-ids-missing-from-splitsjson) | row 35; obs 38 | S |
| C9 | [Retag `unmodeled:` questions when a plan adds the field](#c9-retag-unmodeled-questions-when-a-plan-adds-the-field) | row 37; obs 41 | S |
| C10 | [Copied benchmarks: source-table ground truth, field-rename map, shared split](#c10-copied-benchmarks-source-table-ground-truth-field-rename-map-shared-split) | rows 22, 31; obs 25, 33 (open part) | L |
| C11 | [Benchmark authoring checks before the baseline](#c11-benchmark-authoring-checks-before-the-baseline) | row 21; obs 20-23 | M |
| C12 | [Local keys and hierarchies in EDA and metric view design](#c12-local-keys-and-hierarchies-in-eda-and-metric-view-design) | row 21; obs 24 | M |
| C13 | [`mv_first` self-check and the agent-layer residue](#c13-mv_first-self-check-and-the-agent-layer-residue) | row 19; obs 18; open failures x-039, x-015 | S-M |
| C14 | [Setup prerequisites for the child Git folder](#c14-setup-prerequisites-for-the-child-git-folder) | rows 16, 23, 24; obs 16 (open part) | S-M |
| C15 | [Setup and skills defects found by the owner](#c15-setup-and-skills-defects-found-by-the-owner) | rows 20, 30 | S-M |
| C16 | [**(genie-build-waves)** Integrator push and required-check results](#c16-genie-build-waves-integrator-push-and-required-check-results) | rows 28, 33; obs 31 (framework part), 34 | M |
| C17 | [**(genie-build-waves)** Re-run a finished session with owner notes](#c17-genie-build-waves-re-run-a-finished-session-with-owner-notes) | rows 36, 37; obs 40 | M |
| C18 | [Record both customer-path roots](#c18-record-both-customer-path-roots) | row 41 (P2-5 done_when) | S |

## C1. Customer-path regression run on one pinned SDK version

**Problem.** Ten owner fixes from the customer path shipped in 0.2.1-0.2.5 (dashboard generator, dashboard wiring and sync exclude, chain params, execution mode, nested-join page map, owned paths, deploy flag, skipped required checks, no-op deploy freshness, coverage-in-tuning). No child build has run start to finish on a version that contains all of them: `bakehouse2` ran 0.2.0 -> 0.2.2 and `bakehouse3` 0.2.3 with a 0.2.5 tail.

**Evidence.** Rows 17-19 and 22 (`bakehouse2`), rows 24-32 and 35 (`bakehouse3`, five failed runs before wave 6 passed); obs 15, 16, 17, 19, 27-33, 35, 36 marked fixed in [release_0.2.4.md](../../distribution/release_0.2.4.md) and [release_0.2.5.md](../../distribution/release_0.2.5.md).

**Change.** Make a third customer-path child (or rescaffold `bakehouse3`) on the build-3 release, pinned to one version (C2), previews on, frozen benchmark from C10. Run it without owner edits; log every deviation in the intervention log.

**Files.** `docs/customer-path/run_plan.md` (new child section), `.local/build-3.json`, child project only.

**Acceptance criteria.** Waves 0-16 pass in one build run (repairs allowed only for platform flakes, each logged); no intervention repeats rows 17, 18, 24-32; the verdict names one SDK version.

## C2. One SDK version per child build

**Problem.** `bakehouse3` pinned 0.2.3, but session 17 (tuning iterations 6 and 7) ran 0.2.5 from the SDK checkout. No gate compares the SDK version a session imports with the child's pin, so the accepted tuning curve came from a different version than the views and agents.

**Evidence.** Row 39; obs 42; `bakehouse3` `docs/previews/RECOMMENDATIONS.md` SDK version note; `tuning_summary.md` says 0.2.5 while `sdk_config.json` says 0.2.3.

**Change.** Record the SDK version in the child manifest at scaffold time; every session (also owner-run ones) installs the pinned wheel and writes `sdk_version` into its status file; the integrator records it; each wave gate fails on a mismatch unless an owner re-pin decision file exists (like a benchmark version bump).

**Files.** `templates/run/waves.json`, `templates/run/plans/*.md` (setup lines), `setup_project.py` (pin), run-kit tests; genie-build-waves gate reads the field.

**Acceptance criteria.** A run-kit test fails a gate whose session status reports another SDK version; a re-pin with a decision file passes.

## C3. Wave 0 runs the `mv_relationships` DDL probe

**Problem.** `previews.check_previews` probes relationships only with `allow_ddl=True`, and no run-kit plan calls it that way, so `mv_relationships = "apply"` always resolves to `suggest` in a build.

**Evidence.** Row 25 (`bakehouse3` run `491469137478902`, wave 4 failed after session 06 registered 0 relationships); obs 26 (open). A manual probe returned `enabled` and moved the mode to `apply`.

**Change.** As obs 26 proposes: plan 01 runs `check_previews(..., allow_ddl=True)` when any preview requests `apply`, owns `docs/previews/capabilities.json`, and carries an authorization for the scratch DDL; the wave 0 gate warns when a requested `apply` resolves to `suggest` with probe `unknown`.

**Files.** `templates/run/plans/01_inputs_check.md`, `templates/run/waves.json`, `previews.py` (no change expected), run-kit tests.

**Acceptance criteria.** A scaffolded config with `mv_relationships = "apply"` gets a wave 0 plan that runs the DDL probe (test); a fresh child registers relationships in wave 3 without an owner probe.

## C4. Domain creation probe and domain lifecycle notes

**Problem.** `domain_creation` has no probe, so `apply` always falls back to `suggest`. `bakehouse2` setup hit the workspace limit of 1000 Discover domains, and `deleteDomain` returned HTTP 500 unless forced.

**Evidence.** Row 20 (`bakehouse2` owner setup), row 40 (`bakehouse3` R1, R2); `bakehouse3` `docs/previews/RECOMMENDATIONS.md` downgraded features.

**Change.** Add a read-only `domain_creation` probe (permission check, domain count against the limit) to `previews.check_previews`; document in usage step 2 that a Pages domain needs a governed tag, how to check the limit, and that deletion needs `force`.

**Files.** `previews.py`, `docs/usage.md`, `tests/test_previews.py`.

**Acceptance criteria.** The probe reports `enabled`, `disabled` or `limit_reached` with a reason; a test covers each; usage.md names the three domain facts.

## C5. Metric view wikis survive re-registration

**Problem.** Tuning re-registers metric views with `CREATE OR REPLACE VIEW`, which drops their wikis. The `wikis` preview reported `apply` while all 3 metric view wikis were gone by wave 15, and no gate noticed.

**Evidence.** Rows 38, 40; obs 39 (open); `bakehouse3` session 19: `GET /api/2.0/knowledge/tables/<view>/page` returns "No page found" for all 3 views.

**Change.** The registration job re-applies each view's wiki from `docs/previews/wikis/` after `CREATE OR REPLACE` (kept `DRAFT` unless publishing is approved), as it already does for relationships; a final check at wave 15 lists every wiki the build created and makes the preview verdict `fail` when one is missing.

**Files.** `templates/ontology-metric-views/` registration notebook and job, `wikis.py`, `templates/run/waves.json` (wave 15 check), run-kit tests.

**Acceptance criteria.** After a tuning registration run the 3 wikis still exist (integration check); a test asserts the job re-applies wikis when the mode is `apply`.

## C6. `resolve_modes` accepts the whole capabilities object

**Problem.** Passing the whole `capabilities.json` object instead of its `probes` makes `config.resolve_modes` report every probe `unknown` and silently drop every `apply` to `suggest`.

**Evidence.** Row 40 (`bakehouse3` session 19 note in `docs/previews/RECOMMENDATIONS.md`).

**Change.** Accept either shape (detect a top-level `probes` key) or raise a `ValueError` naming the expected shape.

**Files.** `config.py`, `tests/test_config.py`.

**Acceptance criteria.** Both shapes give the same modes for the `bakehouse3` capabilities fixture.

## C7. Tuning plan rows record each action's outcome as it is applied

**Problem.** Session 13 (tuning iteration 2) marked its plan applied and reported `iteration_02` pass with all 25 action rows still `planned`; the outcome rows were likely lost across a continuation.

**Evidence.** Row 34; obs 37 (open); the wave 9 gate failed the run.

**Change.** Plan 12 step 3 writes each action's outcome into its row as soon as it is applied; before reporting `iteration_0N` the session re-reads the plan and fails if any row is `planned`; the continuation prompt says the same.

**Files.** `templates/run/plans/12_tuning_iteration.md`, the ontology-tuning skill, run-kit tests.

**Acceptance criteria.** A run-kit test fails a gate for a plan marked applied with an action still `planned`.

## C8. Evaluation fails on benchmark ids missing from `splits.json`

**Problem.** Questions missing from `splits.json` get a hash split silently at evaluation, so holdout accuracy can be scored on a different holdout set (46 vs 41 in iteration 2).

**Evidence.** Row 35; obs 38 (open).

**Change.** When `splits.json` exists, evaluation and scoring helpers list (or fail on) every id missing from it; `accuracy_history.json` records the holdout count per entry; plan 12 compares holdout only between entries with the same holdout set.

**Files.** `benchmark.py` (split loading and scoring), `templates/run/plans/12_tuning_iteration.md`, `tests/test_benchmark.py`.

**Acceptance criteria.** A test with one id missing from `splits.json` raises or reports it; the history entry carries `holdout.n`.

## C9. Retag `unmodeled:` questions when a plan adds the field

**Problem.** Adding the Customer Gender dimension fixed six questions tagged `unmodeled:customer_gender`, but coverage reported the field as never asked and the session read the frozen rule as needing a new version.

**Evidence.** Row 37; obs 41 (open).

**Change.** The ontology-tuning skill and plan 12: a plan that adds a field retags its `unmodeled:<field>` questions in the same plan and runs `benchmark.coverage`; `benchmark.coverage` lists `unmodeled:` tags whose field now exists; the template `benchmark_review.md` says retagging is not a version change.

**Files.** `benchmark.py`, ontology-tuning skill, `templates/run/plans/12_tuning_iteration.md`, template `benchmark_review.md`, tests.

**Acceptance criteria.** A coverage test with an `unmodeled:` tag for an existing field lists it.

## C10. Copied benchmarks: source-table ground truth, field-rename map, shared split

**Problem.** A frozen benchmark copied between children only works if its expected SQL reads source tables (version 5 read `bakehouse2`'s own metric views) and its tags map to the new child's fields (56 tags named no `bakehouse3` field). The two children also scored the 139 shared questions on different splits (106/33 vs 104/35), so only the full-set score compares like for like.

**Evidence.** Rows 22, 31; obs 25 (build-3 spike), obs 33 (field-rename map open); [run report](../../customer-path/run_report_0.2.0.md#accuracy-on-the-shared-benchmark).

**Change.** Spike, then build: (a) benchmark authoring writes expected SQL against source tables with a metric-view-vs-source row-equality gate (obs 25); (b) a field-rename map ships with a copied benchmark and retags by default; (c) the copy keeps `splits.json` for the shared ids, and the tuning summary reports the like-for-like score per split.

**Files.** `benchmark.py`, `templates/run/plans/10_benchmark_authoring.md`, `12_tuning_iteration.md`, tuning summary template, tests.

**Acceptance criteria.** A copied benchmark loads in a child with different fields with 0 unknown tags after the map; both children report tuning, holdout and full-set like-for-like on the same ids.

## C11. Benchmark authoring checks before the baseline

**Problem.** Coverage was not enforced before the baseline, and benchmark defects (top-N ties, unrequested columns in expected SQL, single-view `cross_view` questions) were found only during tuning, where they cap accuracy.

**Evidence.** Row 21; obs 20-23 (open); `bakehouse2` 5 of 8 final failures were benchmark defects, `bakehouse3` 6 of 16 version 7 additions were tagged `benchmark_defect`; b-015 and b-025 (unrequested columns).

**Change.** Implement the obs 20-23 checks in the benchmark authoring skill and `benchmark.lint`: tie-check for top-N, expected columns equal to asked columns, `cross_view` questions touch at least two views, coverage gate before the baseline.

**Files.** `benchmark.py`, benchmark-authoring skill, `templates/run/plans/10_benchmark_authoring.md`, tests.

**Acceptance criteria.** Each defect type is caught by a test fixture; a fresh benchmark has 0 `benchmark_defect` tags at baseline.

## C12. Local keys and hierarchies in EDA and metric view design

**Problem.** Owner priority for build 3 (obs 24): EDA and metric view design miss hierarchies and keys that are only unique within a parent (for example state within country).

**Evidence.** Row 21; obs 24 (open, build-3 priority).

**Change.** As obs 24 proposes: EDA detects local keys and hierarchies; the metric view design skill qualifies such dimensions.

**Files.** EDA helpers, metric view design skill, tests.

**Acceptance criteria.** A fixture with a state-within-country key produces a qualified dimension and a hierarchy note.

## C13. `mv_first` self-check and the agent-layer residue

**Problem.** A tuning session made an agent-layer change without an exhaustion record (obs 18). In `bakehouse3` the last two wrong answers (x-039 RANK vs LIMIT, x-015 extra column) need agent instructions, which the build rules exclude, so the curve stops short.

**Evidence.** Row 19; obs 18 (open); `bakehouse3` `tuning_summary.md` open items.

**Change.** The tuning session checks its own plan for an exhaustion record before any agent-layer change; the owner decides whether build 3 allows a bounded agent-instruction step after the metric view layer is exhausted.

**Files.** ontology-tuning skill, `templates/run/plans/12_tuning_iteration.md`, run-kit tests.

**Acceptance criteria.** A test fails a plan with an agent-layer action and no exhaustion record; the owner decision is recorded.

## C14. Setup prerequisites for the child Git folder

**Problem.** In both children the monitor could not read the child Git folder until the owner granted `CAN_READ`; the scaffold writes no `.gitignore` check for `.build-status` (the 0.2.4 root `.gitignore` shipped, the `check_prereqs` check is open); an owner-created file in the Git folder during a run failed a gate.

**Evidence.** Rows 16, 23, 24; obs 16 (open part); genie-build-waves backlog item 33.

**Change.** `check_prereqs` checks the monitor's `CAN_READ` on `build_root` and that `.build-status/` is ignored (`git check-ignore`); setup grants `CAN_READ` when `monitor_principal` is set; the run plan says not to create files in the child Git folder while a run is active.

**Files.** `setup_project.py` (`check_prereqs`), genie-build-waves setup, `docs/usage.md`, tests.

**Acceptance criteria.** `check_prereqs` reports `action` for a missing grant and an unignored `.build-status/` (tests).

## C15. Setup and skills defects found by the owner

**Problem.** Found during `bakehouse2` and `bakehouse3` setup: `setup_project.DEFAULT_SKILL_IDS` omits `ontology_dashboard`; the `sdk_wheel` prerequisite reads the `.internal` wheel; child session 05 creates and drops scratch metric views in the shared SDK schema; unattended sessions could not load the API-published UC skills and used the workspace fallback (build-2 B11 recurrence).

**Evidence.** Rows 20, 30; `bakehouse2` and `bakehouse3` owner setup summaries; `bakehouse3` session 19 summary (runner skill not found by UC id).

**Change.** Add `ontology_dashboard` to the defaults; read the release wheel path; move scratch views to a scratch schema owned by the child; make the run kit prompts name the published UC skill id that exists and test it in `sdk_smoke`.

**Files.** `setup_project.py`, `skills_publish.py`, plan 05 template, `sdk_smoke` notebook, tests.

**Acceptance criteria.** Tests for the defaults and wheel path; a child session summary names the UC skill it loaded.

## C16. (genie-build-waves) Integrator push and required-check results

**Problem.** The integrator's `git push` is refused intermittently (no approval in its prompt), and a required check reported `skipped` fails a gate even when the condition is not triggered; the template side of the second is fixed in 0.2.4, the framework side is not.

**Evidence.** Rows 28, 33; obs 31, 34; genie-build-waves backlog item 34.

**Change.** Backlog item 34 (a `git.push` action for the integrator, gate warning for local-only commits); `required_check_problems` accepts a defined `not_applicable` result with a reason.

**Files.** genie-build-waves `authorizations.py`, integrator skill, gate code, tests.

**Acceptance criteria.** As in backlog item 34; a test passes a gate with `not_applicable` plus a reason and fails one with bare `skipped`.

## C17. (genie-build-waves) Re-run a finished session with owner notes

**Problem.** A repair does not re-run a session that ended SUCCESS, the job takes no owner notes, and the `only` list is easy to get wrong, so one owner instruction (the Customer Gender iteration) cost a fresh run, a manifest edit and a cancelled run.

**Evidence.** Rows 36, 37; obs 40 (open); `bakehouse3` run `781914527918389` (wave 13 failed on `asymptote`, owner acceptance missing).

**Change.** As obs 40 proposes: an `owner_notes` session field or file, a `rerun_sessions` parameter, and a helper that builds the `only` list for "waves N onward".

**Files.** genie-build-waves runner, job template, monitor skill, run kit README step 5.

**Acceptance criteria.** A repair re-runs a named SUCCESS session with an owner note and no manifest edit.

## C18. Record both customer-path roots

**Problem.** P2-5 done_when needs `customer_path_baseline_root` and `customer_path_root` in `.local/build-2.json`; only `customer_path_root` (`bakehouse3`) is set. Session 81 cannot edit `.local/`.

**Evidence.** Row 41; `.local/build-2.json` read 2026-12-24.

**Change.** Owner adds `customer_path_baseline_root` = `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse2/customer-path/bakehouse2` (passing run `557758343291315`). For build 3, the run plan template lists both keys in its last step.

**Files.** `.local/build-2.json` (owner), `docs/customer-path/run_plan.md` step 15.

**Acceptance criteria.** Both keys present and each folder has `.build-status/<run>/build_verdict.json` with `BUILD_PASSED`.
