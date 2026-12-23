# Tuning plan 07 (owner-planned)

| Field | Value |
|---|---|
| Status | planned |
| Planned by | the owner (Matt Giglia), 2026-12-23 |
| From iteration | 6 |
| Benchmark version | 8 (unchanged; no question added or edited) |
| Tuning accuracy at start | 93.1% (122/131) |
| Holdout accuracy at start | 85.4% (35/41) |
| Owner decision | `benchmark_review.md` decision 8 |

## Why

The owner approved customer gender as an aggregate segmentation dimension (`docs/research/05_domain_subdomain_proposal.md`, `03_regulatory_context.md`). Iterations 2 to 6 deferred the Customer Gender dimension while the decision was pending; 5 tuning questions and 1 holdout question need it. This iteration runs once, after iteration 6, in the wave 13 repair session.

## Actions

| # | Action | Ladder step | Status | Outcome |
|---|---|---|---|---|
| 0 | Correct the iteration 6 `tuning_summary.md` before iteration 7: (a) version 8 added 17 questions (`a-029` to `a-038`, `b-074` to `b-080`), not 41; `b-058` to `b-073` are version 7; (b) there are 147 version 6 questions, not 163: recompute the like-for-like number and the score on coverage-added questions; (c) SDK version is 0.2.5, not 0.2.3; (d) the last two tuning deltas are -1.53 and +0.76 pp, not "within 1.0 pp each". Keep every other iteration 6 file as carried over | n/a (owner correction) | planned | |
| 1 | `Customer Gender` dimension in `mv_bakehouse_retail_sales_customer_activity` (`customer.gender`, comment with the recorded values 'female' and 'male', synonyms gender, sex). Already in the YAML as an owner change; do not edit it in this iteration | 6 (new dimension) | planned | |
| 2 | Deploy the `ontology-metric-views` bundle and re-register the metric views (register_metric_views job), as in earlier iterations | n/a | planned | |
| 3 | Re-evaluate both splits and the follow-up chains (as in plan 12 step 3); append iteration 7 to `accuracy_history.json` with `benchmark_version` 8 and `followup` | n/a | planned | |
| 4 | Write `docs/tuning/iterations/07.md`; update `tuning_summary.md` (curve, Step 6 row, remaining failures, like-for-like) | n/a | planned | |

## Questions this covers

| ID | Split | Question | Status | Outcome |
|---|---|---|---|---|
| a-007 | tuning | Show customer revenue and revenue per customer by gender. | planned | |
| a-017 | tuning | What was the purchase frequency of female customers in Australia? | planned | |
| a-025 | tuning | Compare purchase frequency for male versus female customers in each country. | planned | |
| x-032 | tuning | How did customer spend split by gender at stores in Japan? | planned | |
| x-051 | tuning | Which suppliers serve stores where female customers spent the most? | planned | |
| x-023 | holdout | (blind) | planned | holdout result only |

## Rules for this iteration

* Change only what action 1 names. No other metric view, glossary, benchmark or agent change; no agent text instructions or example SQL.
* Keep iteration 6 results as recorded; iteration 7 is a new `accuracy_history.json` entry.
* Mark every row above with a Status and an Outcome from the iteration 7 evaluation before the session reports.
* Iteration 7 exceeds `MAX_FIX_ITERATIONS`, so `benchmark.asymptote` reports `exhausted`; report its output in the session status. The session never writes `docs/tuning/owner_acceptance.md`; the owner commits it after reading iteration 7.
