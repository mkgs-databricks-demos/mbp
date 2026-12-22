# Session 10a (wave 6, re-validation): Benchmark Questions, View Group A

Build run `781914527918389`, branch `genie-build-bakehouse3` at `580e062a7e28` (checked read-only through the Repos API), mode `edit`, continuation 0. Status: **pass** (already completed in build run `126033531509731`; re-validated).

## Context used

* Session runner: the UC skill id did not load, so this session used the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.
* ontology-tuning skill: the UC id did not load. No questions or tags were written this run, so the earlier runs' application of that skill (SDK checkout copy) was reused.
* SDK 0.2.3, installed from `sdk_wheels/releases/0.2.3`.
* Owner decision `docs/tuning/benchmark_review.md` (2026-12-21): coverage is a tuning target, not a wave 6 blocker; remaining gaps go to `docs/tuning/coverage_gaps.md` (owned by 10c).
* Previous wave 6 gate (run `126033531509731`) failed only because 10c was blocked and `coverage_gaps.md` was missing; 10a passed.

## Work

1. View group A is `mv_bakehouse_retail_sales_customer_activity` (manifest of 3 views, names[:n//2] = names[:1]).
2. Reran all 28 `expected_sql` statements read-only (every statement checked to start with SELECT/WITH) on warehouse `24087b85239cacac`: 28/28 SUCCEEDED, row counts identical to the previous run. New statement ids are in `group_a_notes.md`.
3. `benchmark.coverage` on group A + the customer_activity YAML: 28 questions on the view (>= 12), no unknown tags. Open view problems: measures Repeat Customers, Repeat Customer Rate; dimensions Transaction ID, Customer ID, Customer Continent, Transaction Year. File-only set-level problems (< 100, cross-view share, `cross_view` type) are expected.
4. Combined set (group_a + group_b + cross_view = 155 questions): only the same two group A lines remain; no unknown tags anywhere.
5. KPI tile: a-001 `tile:kpi_bakehouse_retail_sales_customer_activity` matches the counter widget in `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` (value field `active_customers`).
6. No question added, edited or removed (frozen benchmark).

## Files modified

* `docs/tuning/benchmark/group_a_notes.md`: run id/date, new statement ids, combined-set count (155), skill source note.

## Requests

* 10c: `docs/tuning/coverage_gaps.md` still does not exist at the time of this check. It must list the two group A lines verbatim:
  * `metric view mv_bakehouse_retail_sales_customer_activity: measures never asked about: Repeat Customers, Repeat Customer Rate`
  * `metric view mv_bakehouse_retail_sales_customer_activity: dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year`
