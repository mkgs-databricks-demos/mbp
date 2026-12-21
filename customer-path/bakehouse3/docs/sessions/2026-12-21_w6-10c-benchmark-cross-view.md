# Session 10c (wave 6): Benchmark Questions, Cross-View

Date: 2026-12-21. Job 570254609566374, run 392865100863850, task w6_session. Branch genie-build-bakehouse3 at ada8442e40a6 (checked with the Repos API). Mode edit (allow_execute), continuation 0. Status: **blocked** (owner decision needed on the frozen benchmark tags).

Skill sources: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so I followed the workspace fallback SKILL.md. The `ontology_tuning` UC skill did not load either. I worked from plan 10 and the SDK `benchmark` module (wheel 0.2.3, installed from `sdk_wheels/releases/0.2.3/`).

## What I found

`cross_view.yml` (54 questions) and `followups.yml` (8 chains) were already in place at benchmark_version 6, a frozen owner benchmark (owner decision 2026-12-20). Their expected SQL runs against `samples.bakehouse` source tables. B39 says sessions never edit frozen questions, so I did not change either file. The notes files these files point to (`cross_view_notes.md`, `followups_notes.md`) were missing.

## What I did

1. Loaded both files with `benchmark.load_questions`. Ran all 78 statements (54 questions plus 24 follow-up turns) read-only on warehouse `24087b85239cacac`. Before running, I checked that each statement is SELECT/WITH with no DML/DDL keywords. **78/78 SUCCEEDED**, and none returned 0 rows.
2. Wrote `cross_view_notes.md` and `followups_notes.md` with each id or turn id, its state, row count and statement id.
3. Ran `benchmark.coverage` on my own file and on the combined set (group_a + group_b + cross_view).
4. Checked KPI tiles with `benchmark.kpi_tiles` on the companion dashboard, and checked whether routing applies.

## Checks

| Check | Result |
| --- | --- |
| branch | pass |
| expected_sql_runs (10c files) | pass: 54/54 questions and 24/24 turns SUCCEEDED |
| followup themes | pass: network_sales, store_performance, supplier_coverage, customer_reach each have 2 chains |
| routing_benchmark | pass: not triggered, no router (no docs/previews/subagents.md, per session 08c) |
| kpi_agreement | pass: 3 counter tiles, each with exactly 1 `tile:` question in the combined set |
| benchmark_coverage (combined) | **fail**: 139 questions, 38.1% cross-view and per-view counts 49/86/58 are all within target, but `problems` is not empty |

Why coverage fails: the frozen v6 tags name another child's metric view fields (for example `Gross Sales Revenue` and `Store Count`, where this child's sales view has `Revenue`). As a result there are 94 unknown measure tags and 12 unknown dimension tags across the three files. Many real measures and dimensions show as never asked, for example sales `Revenue`, the mix-share and growth measures, `Repeat Customer Rate` and `Supplier Record Coverage Rate`. The full list is in `cross_view_notes.md`. Most of the uncovered fields are single-view fields (groups A and B), not cross-view fields.

## Decision

I did not retag or add questions. Either one changes the frozen benchmark, and B39 accepts a version change only with an owner decision. No owner authorization covers it in this run.

## Files modified

* `docs/tuning/benchmark/cross_view_notes.md` (new)
* `docs/tuning/benchmark/followups_notes.md` (new)

`cross_view.yml` and `followups.yml` were not changed. `routing.yml` and `routing_notes.md` were not written (no router).

## Requests

* Owner (high): decide how the frozen benchmark v6 should meet `benchmark_coverage` for bakehouse3. Options: (a) a new benchmark_version that retags the questions to this child's metric view field names and adds questions for the uncovered measures and dimensions, or (b) record in `docs/tuning/benchmark_review.md` that coverage tags are not gated for a source-SQL benchmark. Sessions 10a and 10b have the same tag drift in their files.
