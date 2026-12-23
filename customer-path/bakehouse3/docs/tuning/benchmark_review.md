# Benchmark Review (owner decision, B39)

**Date:** 2026-12-21
**Decided by:** the owner (Matt Giglia)
**Accepted benchmark version:** 7
**Amended:** 2026-12-22 by the owner (decision 4 split, version, field and identifier rules; decision 6 reporting; observation 35)
**Amended:** 2026-12-23 by the owner (decision 8 Customer Gender and iteration 7)

## Decision

1. **Version 6 is unchanged.** The 147 version 6 questions (copied from the `bakehouse2` child) keep their question text, expected SQL, expected answers, splits and turns. Session 10b retagged 31 of them to this child's metric view fields; tags are not edits (`benchmark.frozen_changes` over the version 6 set and the session 10b result is `[]`).
2. **Version 7 adds 16 questions** (`b-058` to `b-073`, session 10b, `group_b.yml`) for fields this child's metric views have and version 6 never asked. Version 7 is accepted.
3. **Six version 7 questions are tagged `benchmark_defect`** and are not tuned against: `b-058`, `b-059` (no prior month or quarter in the 17-day source window), `b-069`, `b-070`, `b-071` (top-ten answers are arbitrary picks among ties), `b-072` (asks for a split, but only one value exists). Each question's `benchmark_defect` holds the reason.
4. **Coverage is a tuning target, not a wave 6 blocker.** This child's metric views differ from `bakehouse2`'s (previews-on synthesis renamed, added and dropped fields), so a frozen benchmark from another child cannot cover them at wave 6. Remaining gaps are listed in `docs/tuning/coverage_gaps.md` and closed during tuning:
   * A tuning plan may add questions only for gaps listed in `coverage_gaps.md`, each under the next `benchmark_version` with a `version_reason` naming the gap. No existing question is edited or removed.
   * Every added id goes in the tuning split: the same session adds it to `docs/tuning/splits.json` as `tuning` and sets `benchmark_version` there to the new version. Holdout ids never change.
   * At most one new benchmark version per tuning iteration, and none in iteration 6 (session 17).
   * A tuning plan that adds a measure or dimension to a metric view names, in the same or the next plan, the coverage question or the metric view change that covers it.
   * Identifier dimensions (a key such as a transaction or customer id that no natural question asks for) close by a metric view change recorded in the tuning plan (remove the dimension, or cover it with a count measure), not by an unnatural question.
   * Each accepted addition is recorded below (version, ids, gaps closed). This file is the owner decision the frozen-benchmark gate checks; a version change not covered by this rule still needs a new owner entry.
   * The final tuning iteration must leave `coverage_gaps.md` empty (`benchmark.coverage` returns no problems).
5. **Accuracy and the asymptote are per version.** Every `accuracy_history.json` entry records its `benchmark_version`; `benchmark.asymptote` only windows entries of the latest version, so a version bump restarts the window and may need more iterations.
6. **Like-for-like comparison with `bakehouse2`.** The tuning summary reports accuracy twice: on the full current set, and on the version 6 questions whose tags all resolve to this child's fields (the like-for-like number for P2-5). It also reports the questions added for coverage gaps during tuning (version 8 onward) separately from the score on the questions that existed before tuning, because the tuning sessions wrote them for fields they added.
7. **Version 8 splits (owner correction, 2026-12-22).** Session 13 added version 8 without split entries. The owner added the 17 version 8 ids to `splits.json` as `tuning` (holdout unchanged at 41) and set its `benchmark_version` to 8. Iterations 1 and 2 results in `accuracy_history.json` stay as recorded.
8. **Customer Gender approved; one owner-planned iteration 7 (2026-12-23).** The owner approved customer gender as an aggregate segmentation dimension and added `Customer Gender` to `mv_bakehouse_retail_sales_customer_activity` (owner change). The existing questions `a-007`, `a-017`, `a-025`, `x-032`, `x-051` (tuning) and `x-023` (holdout) cover it; no question is added or edited and the benchmark stays at version 8. `docs/tuning/tuning_plan_07.md` is an owner-planned iteration 7 run in the wave 13 repair after iteration 6: register the metric views, re-evaluate both splits and the follow-up chains, append iteration 7 to `accuracy_history.json`, write `iterations/07.md`, and update `tuning_summary.md`. Iteration 7 exceeds `MAX_FIX_ITERATIONS`, so the `asymptote` check passes only with an owner-committed `docs/tuning/owner_acceptance.md`, written after iteration 7 from its results. Retag (owner, 2026-12-23, after iteration 7): the six questions carried `unmodeled:customer_gender`, so `benchmark.coverage` reported Customer Gender as never asked and the wave 13 `coverage_closed` check failed. Tags are not edits (decision 1): the six questions were retagged to the `Customer Gender` dimension, with no change to any question, expected SQL or split, and the benchmark stays at version 8. `benchmark.frozen_changes` before and after is `[]` and `benchmark.coverage` returns no problems.

## Version log

| Version | Added by | Questions | Gaps closed | Defects |
|---|---|---|---|---|
| 6 | copied from `bakehouse2` (frozen) | 147 | n/a | none |
| 7 | session 10b (wave 6) | `b-058` to `b-073` (16) | sales time comparison, hour, weekday, district, customer country and continent, supplier name and approval; supplier_coverage franchise city, supplier city, supplier id | `b-058`, `b-059`, `b-069`, `b-070`, `b-071`, `b-072` |
| 8 | session 13 (wave 9, iteration 2) | `a-029` to `a-038` (10, `group_a.yml`), `b-074` to `b-080` (7, `group_b.yml`) | every gap in `coverage_gaps.md` after iteration 1: customer_activity Repeat Customers, Repeat Customer Rate, Transaction ID, Customer ID, Customer Continent, Franchise Size, Has Supplier Record, Supplier Name, Transaction Week, Transaction Year; sales Active Customers, Revenue per Customer, Units per Customer, Purchase Frequency, Customer State, Supplier Size, Has Supplier Record; supplier_coverage Approved Supplier Count, Approved Supplier Share, Franchises per Supplier | none |
