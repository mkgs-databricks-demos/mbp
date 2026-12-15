# Session 69: Multi-turn Benchmarks and Benchmark Versions (B38, B39)

## Scope
`type: followup` chains (2-4 turns in one conversation, scored per turn and per chain, own category, outside the tuning gate); `benchmark_defect` tags, `benchmark_version` in `accuracy_history.json` with the asymptote window restarting on a version change; TPC-H benchmark corrections as version 2 and one chain per persona theme. Mocked tests only (live run in session 77).

## Context
* [REQUESTS B38](REQUESTS.md#b38-multi-turn-benchmark-questions), [B39](REQUESTS.md#b39-benchmark-defect-review-and-re-baseline).
* Build-1 defects: x032 and x062 (`examples/tpch/docs/tuning/benchmark_review.md`, `benchmark_review/rescore_corrected_benchmark.ipynb`, read-only); the offline rescore is replaced by a real run on version 2.
* Owner request point: corrections are accepted by the owner; this plan is that acceptance for x032 and x062 only (owner, 2026-12-15 build-2 planning). Any other defect is tagged, not corrected.

## Tasks
1. `benchmark.py`: `QUESTION_TYPES` + `followup`; chain runner (`start_conversation`, `create_message`); chain scoring; `benchmark_defect`; `benchmark_version` history and asymptote restart.
2. `skills/ontology-tuning/SKILL.md`: chains MV-first; defects tagged never tuned against.
3. Plans 10, 11, 12 text (one chain per persona theme; owner request point for corrections).
4. TPC-H: `examples/tpch/docs/tuning/benchmark/` version 2 with corrected x032 and x062 (record version and reason per question) and a `followups.yml` with one chain per persona theme, each turn with tokenized `expected_sql` run read-only `SUCCEEDED`.
5. Tests with fixtures.

## Acceptance Criteria
- [ ] B38 and B39 acceptance criteria as mocked tests; coverage still passes on version 2 (gate check `benchmark_v2`).

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`, `skills/ontology-tuning/**`, `templates/run/plans/10_benchmark_authoring.md`, `templates/run/plans/11_benchmark_baseline.md`, `templates/run/plans/12_tuning_iteration.md`, `tests/test_benchmark.py`, `tests/fixtures/benchmark/**`, `examples/tpch/docs/tuning/benchmark/**`

## Dependencies
- Sessions 59, 66.
