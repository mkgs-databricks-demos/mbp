# Session 10a (wave 6, rerun): Benchmark Questions, View Group A

Build run `126033531509731`, branch `genie-build-bakehouse3` at `5f03afc66091` (checked read-only through the Repos API), mode `edit`. Status: **pass**.

## Context used

* Session runner: the UC skill id did not load, so this session used the user skill `genie-build-session-runner`.
* ontology-tuning skill: the UC id did not load, so this session read `genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` from the SDK checkout.
* SDK 0.2.3, installed from `sdk_wheels/releases/0.2.3`.
* Owner decision `docs/tuning/benchmark_review.md` (2026-12-21): version 7 accepted (b-058..b-073 from 10b). Coverage is a tuning target, not a wave 6 blocker; remaining gaps go to `docs/tuning/coverage_gaps.md` (owned by 10c).
* Previous run `392865100863850` was blocked on that decision. Its uncommitted tag fixes in `group_a.yml` were still in place and were kept.

## Work

1. View group A is `mv_bakehouse_retail_sales_customer_activity` (manifest of 3 views, names[:1]).
2. Reran all 28 `expected_sql` statements read-only on warehouse `24087b85239cacac`: 28/28 SUCCEEDED. The new statement ids are in `group_a_notes.md`.
3. Ran `benchmark.coverage` on group A + the customer_activity YAML: 28 questions on the view (>= 12) and no unknown names. The open problems are measures Repeat Customers and Repeat Customer Rate, and dimensions Transaction ID, Customer ID, Customer Continent and Transaction Year. The remaining file-only problems (under 100 questions, cross-view share, `cross_view` type) are set-level and expected.
4. Combined set (163 questions): the same two group A lines remain. The unknown tags in `cross_view.yml` are owned by 10c.
5. KPI tile: a-001 `tile:kpi_bakehouse_retail_sales_customer_activity` matches the counter widget in the companion dashboard, which shows `active_customers`.
6. No question was added, edited or removed (frozen v6). The proposals a-029..a-033 are now labelled as tuning candidates in the notes.

## Files modified

* `docs/tuning/benchmark/group_a_notes.md`: new statement ids, KPI tile check, coverage gaps under the owner decision, candidate questions relabelled.
* `docs/tuning/benchmark/group_a.yml`: tag fixes from run 392865100863850, still uncommitted (inherited; no change this run).

## Requests

* 10c: put the two group A lines above in `docs/tuning/coverage_gaps.md`, copied verbatim from `benchmark.coverage`.
