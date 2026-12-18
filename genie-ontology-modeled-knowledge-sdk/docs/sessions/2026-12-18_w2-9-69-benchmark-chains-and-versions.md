# Session 69 (wave 2-9): Multi-turn benchmarks and benchmark versions (B38, B39)

Run 605072441871957, branch `mg-genie-ontology-build-2-plan` (HEAD 053c2ba, read-only Git), mode edit. Plan: `docs/plans/build-2/69_benchmark_chains_and_versions.md`.

## Problems

* B38: the benchmark scored single questions only; report builders ask in conversations, and the build-1 report simulation failed on follow-up behaviour (theme 4, a France filter carried into a "European customers" turn; theme 5, return-rate basis drift) that no benchmark question could see.
* B39: no benchmark version existed, so the owner-accepted corrections of x032 and x062 could not be told apart from a tuning session silently editing a frozen question, and the asymptote window mixed scores from two different question sets. Suspected defects were only prose in iteration files.
* TPC-H version 1 failed `benchmark.coverage` on the current metric views (233 questions, 7 problems): session 66 added dimensions and two measures were never asked.

## Root causes

* `benchmark.Question` had no turns, version or defect fields; `run_benchmark` asked each question in its own conversation.
* `asymptote` read every history entry regardless of the question set behind it.
* Coverage was written against build-1 metric views; session 66 dimensions arrived after the benchmark froze.

## Changes

* `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`: `followup` question type (`SINGLE_TURN_TYPES` for the rest), `Turn`, chain validation (2-4 turns, expectations on turns only); `run_chain` / `run_chains` (turn 1 starts a conversation, later turns are messages in it; a turn that cannot be sent stops the chain and the rest are misses), `ChainResult`, `score_chains` (per chain and per turn); chains skipped by `to_space_benchmarks`, `run_benchmark` and `score`, counted apart by `coverage` (every turn needs `expected_sql`). `benchmark_version` / `version_reason` per question, `benchmark_version(qs)`, `frozen_changes(before, after)`, `benchmark_defects`, `defect_review_due` (`DEFECT_REVIEW_SHARE` 5% of the tuning split). `history_entry(..., benchmark_version, followup)`; `asymptote` uses only entries of the latest version and reports `benchmark_version` and `window_restarted`. `write_iteration_md(..., questions, chains)` adds "Follow-up chains" and "Suspected benchmark defects" sections; tagged defects leave the tuning-failure list.
* `tests/test_benchmark.py` + `tests/fixtures/benchmark/followups.yml`: mocked tests for chain loading and validation, one conversation per chain, per-turn and per-chain scoring, stop on a failed turn, chains outside the gate, coverage apart, iteration file sections, asymptote restart on a new version, version history, `frozen_changes`, defects and review point.
* `skills/ontology-tuning/SKILL.md`: constants, frozen rule with `frozen_changes` and `benchmark_defect` tagging (never tuned), new sections 2a (follow-up chains, MV-first triage) and 2b (versions, owner request point), evaluation of chains, asymptote restart, checklist.
* `templates/run/plans/10_benchmark_authoring.md` (10c writes `followups.yml`, one chain per persona theme), `11_benchmark_baseline.md` (baseline runs chains, history entry with version and follow-up block), `12_tuning_iteration.md` (frozen check, owner request point, chains each iteration).
* TPC-H `examples/tpch/docs/tuning/benchmark/`: version 2. x032 and x062 carry `benchmark_version: 2` and `version_reason` (owner acceptance 2026-12-15); `version2_coverage.yml` v001-v018 (version 2, reason each) closes the 7 coverage problems; f029, f030, f031, x042, x045, x070, x078, x101 tagged `benchmark_defect` (not corrected); `followups.yml` c001-c004, one chain per persona theme, c002 reproduces theme 4 and c004 theme 5; `version2_notes.md`, `followups_notes.md`.

## Decisions

* Chains are their own category: never in the gate accuracy, the coverage totals or Genie space benchmarks (the space benchmark API is single-turn).
* A new version restarts the asymptote window; fix iterations still count across versions (`MIN_FIX_ITERATIONS` is about work done).
* Adding coverage questions is part of version 2 because version 1 cannot pass coverage on the session 66 views; only x032 and x062 are corrections. Other build-1 defects are tagged, not corrected, as the owner acceptance covers x032 and x062 only.
* Chains were written from the metric views and personas, not from the report ground-truth SQL.

## Checks

* pytest (fresh `/tmp/gos69c` copy): 916 passed, 5 skipped, 1 failed: `test_sdk_services.py::test_installed_sdk_meets_floor` (cluster has databricks-sdk 0.122.0, floor 0.171.0; environment, not this session). `tests/test_benchmark.py` 87 passed.
* lint: `ruff check .` passed; `ruff format --check .` 118 files formatted; `mypy src` 1 error in `skills_publish.py:326` (`databricks.sdk.service.catalog.Skill` missing in SDK 0.122.0; existed before this session, file not touched).
* benchmark_v2: coverage exit 0 (251 questions, 41.8% cross-view, 4 chains with 12 turns); set version 2; x032 and x062 at version 2 with reasons; 4 persona themes covered; every new or changed `expected_sql` (x032, x062, v001-v018) and every chain turn (12) ran read-only `SUCCEEDED` on warehouse 24087b85239cacac (notes files).

## Requests

* Owner: `templates/run/waves.json`: add `docs/tuning/benchmark/followups.yml` and `followups_notes.md` to session 10c owned paths, and an owner request point (benchmark version review when `defect_review_due`) between tuning iterations.
* Owner: run-kit test that fails a tuning session when `benchmark.frozen_changes` is non-empty.
* Owner: `docs/design/tuning-protocol.md`: `QUESTION_TYPES` now has 9 types including `followup`; add the version and defect rules.
* Session 77: live evaluation on version 2 (including x032 and x062) and the chain run; report the score on version 1 and version 2.

## Files

src/genie_ontology_modeled_knowledge_sdk/benchmark.py; tests/test_benchmark.py; tests/fixtures/benchmark/followups.yml; skills/ontology-tuning/SKILL.md; templates/run/plans/10_benchmark_authoring.md, 11_benchmark_baseline.md, 12_tuning_iteration.md; examples/tpch/docs/tuning/benchmark/cross_view.yml, fulfillment_procurement.yml, version2_coverage.yml, followups.yml, version2_notes.md, followups_notes.md; this file; .build-status/605072441871957/69.json.
