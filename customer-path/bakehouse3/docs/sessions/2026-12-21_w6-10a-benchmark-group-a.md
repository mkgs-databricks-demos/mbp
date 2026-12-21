# Session 10a (wave 6): Benchmark Questions, View Group A

Build run `392865100863850`, branch `genie-build-bakehouse3` (checked read-only), mode `edit`. Status: **blocked** (owner benchmark-version decision needed).

## Context used

* Session runner: the UC skill id did not load; used the user skill `genie-build-session-runner`.
* ontology-tuning skill: the UC id did not load; read `mbp-bakehouse3/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` (SDK checkout fallback).
* SDK 0.2.3 installed from the `sdk_wheels` volume. The SDK checkout in the Git folder builds 0.1.2, so it was not used.
* View group A = `mv_bakehouse_retail_sales_customer_activity` (first half of a 3-view manifest).

## Findings

1. `docs/tuning/benchmark/group_a.yml` already held 28 questions at `benchmark_version: 6` (owner decision 2026-12-20: expected SQL against `samples.bakehouse` source tables, shared across children). The benchmark is frozen (B39), so question text, expected SQL and splits were not changed.
2. All 28 `expected_sql` statements ran read-only and reached `SUCCEEDED`.
3. The version 6 tags were written for another child's view names. Coverage reported unknown names: measure `Customer Transaction Count` and dimensions `Customer Gender`, `Transaction Week`, `Franchise Size`.
4. Even after the tag fixes, group A never asks about measures `Repeat Customers` and `Repeat Customer Rate` or dimensions `Transaction ID`, `Customer ID`, `Customer Continent` and `Transaction Year`. Plan 10's acceptance criterion "every measure and dimension tagged" therefore fails. Closing it needs new questions, which is a benchmark version change only the owner can accept.
5. Data: all 300 active customers are repeat customers in the data window, so Repeat Customer Rate is 1.0 everywhere.

## Changes

* `docs/tuning/benchmark/group_a.yml`: tags only (`frozen_changes` = `[]`). `Customer Transaction Count` -> `Customer Transactions` (a-003, a-018, a-022; same expression). Unmodeled dimensions -> free labels `unmodeled:customer_gender` (a-007, a-017, a-025), `unmodeled:transaction_week` (a-011), `unmodeled:franchise_size` (a-027).
* `docs/tuning/benchmark/group_a_notes.md`: statement state per id, tag corrections, coverage result, and 5 proposed questions (a-029..a-033) whose SQL ran SUCCEEDED, for the owner to accept as a new benchmark version.

## Checks

* expected_sql runs: 28/28 SUCCEEDED (pass).
* frozen_changes(before, after) = [] (pass).
* Coverage on group A: >= 12 questions for the view (pass); no unknown names after the fix (pass); every measure and dimension tagged (fail: 2 measures, 4 dimensions).
* Whole-set coverage (informational, gate scope): 139 questions loaded; the other files (group_b, cross_view) also carry unknown names from another child's views (e.g. `Gross Sales Revenue`), so `benchmark_coverage` will fail at the gate unless 10b/10c or the owner fix them.

## Not verified

* Tag `tile:kpi_bakehouse_retail_sales_customer_activity` on a-001 (carried over from version 6) was not checked against this run's dashboard widget names.

## Requests

* Owner (P-benchmark-review / B39): decide whether to accept a-029..a-033 (or equivalents) as benchmark version 7 so group A covers every measure and dimension of this run's customer_activity view, and whether the `unmodeled:*` questions stay (as `benchmark_defect` candidates) or the view adds those dimensions.
