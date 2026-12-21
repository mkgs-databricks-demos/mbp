# Group B benchmark notes (session 10b, wave 6)

Date: 2026-12-21. Views: mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage.
File: docs/tuning/benchmark/group_b.yml (73 questions, b-001..b-073, benchmark_version 7).

Skill source: the UC skill genie_build_session_runner did not load, so the workspace fallback SKILL.md was followed. The UC ontology_tuning skill did not load either, so the SDK-checkout copy (genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md) was used.

## What changed

* b-001..b-057 (version 6, inherited): question text and expected_sql were not changed. The measure and dimension tags were renamed to this project's metric view names. The old names were bakehouse2 names, for example `Gross Sales Revenue` -> `Revenue`, `Store Count` -> `Selling Franchise Count`, `Sales per Store` -> `Franchise Sales per Location`, `Supplier Record Match Rate` -> `Supplier Record Coverage Rate`, `Supplier Coverage` -> `Supplied Franchise Count` + `Supplier Count`, and `Approved Supplier Count/Share` -> `Supplier Count` plus dimension `Supplier Approved`. `benchmark.frozen_changes` does not count tags as edits.
* b-055 asks about per-customer averages. No per-customer measure exists in the sales view, so it is tagged with `Transaction Count` and `Units Sold`. This may be a missing-measure signal for tuning.
* The sales view has no `Has Supplier Record` or `Supplier Size` dimension. For b-056 and b-057 those tags became `note:` labels.
* b-058..b-073 (version 7) are new. They cover the 9 time-window measures (month, quarter and day, with prior periods and growth) and the dimensions no question used before: Transaction Hour, Day of Week, Franchise District, Customer Country, Customer Continent, Supplier Name and Supplier Approved (sales view), and Franchise City, Supplier ID and Supplier City (supplier coverage view). Their SQL uses tokenized MEASURE() over the metric views.
* The data covers only 2024-05-01..2024-05-17, which is one month and one quarter. Month-over-month and quarter-over-quarter growth (b-058, b-059) are therefore NULL in the expected result.

## expected_sql statement states

Every statement was run read-only through the Statement Execution API on warehouse 24087b85239cacac, with tokens rendered to hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology, on 2026-12-21. 73 of 73 SUCCEEDED.

| id | state |
| --- | --- |
| b-001 | SUCCEEDED |
| b-002 | SUCCEEDED |
| b-003 | SUCCEEDED |
| b-004 | SUCCEEDED |
| b-005 | SUCCEEDED |
| b-006 | SUCCEEDED |
| b-007 | SUCCEEDED |
| b-008 | SUCCEEDED |
| b-009 | SUCCEEDED |
| b-010 | SUCCEEDED |
| b-011 | SUCCEEDED |
| b-012 | SUCCEEDED |
| b-013 | SUCCEEDED |
| b-014 | SUCCEEDED |
| b-015 | SUCCEEDED |
| b-016 | SUCCEEDED |
| b-017 | SUCCEEDED |
| b-018 | SUCCEEDED |
| b-019 | SUCCEEDED |
| b-020 | SUCCEEDED |
| b-021 | SUCCEEDED |
| b-022 | SUCCEEDED |
| b-023 | SUCCEEDED |
| b-024 | SUCCEEDED |
| b-025 | SUCCEEDED |
| b-026 | SUCCEEDED |
| b-027 | SUCCEEDED |
| b-028 | SUCCEEDED |
| b-029 | SUCCEEDED |
| b-030 | SUCCEEDED |
| b-031 | SUCCEEDED |
| b-032 | SUCCEEDED |
| b-033 | SUCCEEDED |
| b-034 | SUCCEEDED |
| b-035 | SUCCEEDED |
| b-036 | SUCCEEDED |
| b-037 | SUCCEEDED |
| b-038 | SUCCEEDED |
| b-039 | SUCCEEDED |
| b-040 | SUCCEEDED |
| b-041 | SUCCEEDED |
| b-042 | SUCCEEDED |
| b-043 | SUCCEEDED |
| b-044 | SUCCEEDED |
| b-045 | SUCCEEDED |
| b-046 | SUCCEEDED |
| b-047 | SUCCEEDED |
| b-048 | SUCCEEDED |
| b-049 | SUCCEEDED |
| b-050 | SUCCEEDED |
| b-051 | SUCCEEDED |
| b-052 | SUCCEEDED |
| b-053 | SUCCEEDED |
| b-054 | SUCCEEDED |
| b-055 | SUCCEEDED |
| b-056 | SUCCEEDED |
| b-057 | SUCCEEDED |
| b-058 | SUCCEEDED |
| b-059 | SUCCEEDED |
| b-060 | SUCCEEDED |
| b-061 | SUCCEEDED |
| b-062 | SUCCEEDED |
| b-063 | SUCCEEDED |
| b-064 | SUCCEEDED |
| b-065 | SUCCEEDED |
| b-066 | SUCCEEDED |
| b-067 | SUCCEEDED |
| b-068 | SUCCEEDED |
| b-069 | SUCCEEDED |
| b-070 | SUCCEEDED |
| b-071 | SUCCEEDED |
| b-072 | SUCCEEDED |
| b-073 | SUCCEEDED |

## benchmark.coverage (SDK 0.2.3) on group_b.yml

Arguments: questions from load_questions(group_b.yml), and the two group B metric view YAMLs.

* total 73. per_view: mv_bakehouse_retail_sales_sales 49, mv_bakehouse_retail_sales_supplier_coverage 24. Both views have at least 12 questions.
* Every measure (25 sales + 4 supplier coverage) and every dimension has at least one question. No unknown measure or dimension tags remain.
* type_mix: breakdown 21, filter 10, ratio 10, time 10, simple 8, synonym 8, edge 6.
* KPI tiles: b-001 `tile:kpi_bakehouse_retail_sales_sales` and b-035 `tile:kpi_bakehouse_retail_sales_supplier_coverage`.
* frozen_changes(before, after) returns []. Version 6 questions are unchanged, and the new questions are at version 7.
* Problems that apply to the whole benchmark, not this file: 73 < 100 questions, cross-view share 0% (< 25%), and the cross_view type is unused. Group B is single-view by scope. Totals and cross-view questions come from group_a.yml + cross_view.yml + followups.yml at the wave 6 gate.
