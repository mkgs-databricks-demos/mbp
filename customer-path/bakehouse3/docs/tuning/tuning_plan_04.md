# Tuning Plan 04

**Date:** 2026-12-22
**After iteration 3:** tuning 91.6% (120/131), holdout 82.9% (34/41) (eval run 01f1fe5752e31a28aca7b34c5240c99e)
**Cross-view tuning:** 86.7% (39/45)
**Benchmark version:** 8
**Follow-up chains:** 12.5% chains (1/8), 45.8% turns (11/24)
**Asymptote:** not reached (version 8 window has 2 iterations; the stop rule needs 3). Holdout gap 6.2 pp.
**Status:** planned

## Benchmark defects (not tuned against)

| ID | Reason |
|---|---|
| a-031 | Session 14: the rate matches (1.0); the expected SQL requires 2 columns the question does not ask for |
| b-069, b-070 | Owner review 2026-12-21: arbitrary pick among ties |

## Actions

### Regressions in iteration 3 (passed in iteration 2)

Check each one against the iteration 3 comments first. Revert a comment only if the net effect is negative (iteration 3 fixed 10 questions).

| ID | Question | Ladder step | Status | Outcome |
|---|---|---|---|---|
| b-014 | What percentage of revenue comes from each product? | 4: format/comment: the agent returned 100 * MEASURE(Product Mix Share (Revenue)); add the 'do not multiply by 100' comment used for DoD growth | planned | |
| x-028 | Show weekly revenue for stores that have a supplier record. | 1: comment: the agent added Franchise ID/Name to the grouping; diagnose against the expected SQL | planned | |
| x-040 | How much did customers from each country spend at stores grouped by where the store's supplier is based? | 1: comment: the agent filtered Supplier Continent IS NOT NULL; check whether the new Supplier Continent wording caused it and narrow it to Supplier Count only | planned | |
| x-042 | By store country, how many approved suppliers are there and what did those stores sell? | 1: comment: 'what did those stores sell' was read as a product breakdown (same pattern as x-015) | planned | |

### Carried from tuning_plan_03.md

| ID | Question | Ladder step | Status | Outcome |
|---|---|---|---|---|
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | 1: comment on Revenue / Selling Franchise Count ('what they sold' = Revenue by country, not a product breakdown); if that fails, review as a possible ambiguity under benchmark_review.md | planned | |
| a-007 | Show customer revenue and revenue per customer by gender. | 6: Customer Gender dimension, blocked on the owner decision (docs/research/05_domain_subdomain_proposal.md) | blocked | |
| a-017 | What was the purchase frequency of female customers in Australia? | 6: same | blocked | |
| a-025 | Compare purchase frequency for male versus female customers in each country. | 6: same | blocked | |
| x-032 | How did customer spend split by gender at stores in Japan? | 6: same | blocked | |
| x-051 | Which suppliers serve stores where female customers spent the most? | 6: same | blocked | |

### Follow-up chains

Chains are still at 1/8. Look at the failing turns in docs/tuning/iterations/03.md and try comment-level fixes for the first failing turn of each chain.

## Summary

| Category | Count |
|---|---|
| Regressions (comment / format) | 4 |
| Cross-view ambiguity (x-015) | 1 |
| Blocked on owner decision (Customer Gender) | 5 |
| Benchmark defect | 3 (not tuned against) |

Coverage gaps: none (benchmark.coverage problems []). No new benchmark questions are planned.
