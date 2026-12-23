# Tuning plan 06

| Field | Value |
|---|---|
| Status | applied |
| From iteration | 5 |
| Benchmark version | 8 |
| Tuning accuracy at start | 92.4% (121/131) |
| Holdout accuracy at start | 85.4% (35/41) |

## Actionable tuning failures (non-gender)

After iteration 5, the Revenue comment edit fixed x-042 but caused 3 regressions (b-044, b-060, x-040). Net: -2 questions. x-039 and x-015 remain. All are MV-first (ladder steps 1-7).

| ID | Question | Root cause | Proposed action | Ladder step |
|---|---|---|---|---|
| x-040 | How much did customers from each country spend at stores grouped by where the store's supplier is based? | Regression: agent now filters out NULL Supplier Continent (IS NOT NULL), contradicting the existing comment that says keep the null group when grouping by supplier base | Revert the part of the Revenue comment that says "keep only the grouping the question names" — it overrides the Supplier Continent null-keep rule. Instead, strengthen Supplier Continent comment further: "never add IS NOT NULL or WHERE ... IS NOT NULL when grouping by Supplier Continent" | 1 (comment) | **applied, GOOD** |
| b-044 | How many franchises does each vendor supply? | Regression: agent used Supplied Franchise Count (1 per supplier) instead of the expected franchise-to-supplier grouping. "vendor" = supplier synonym may have been overshadowed by the stronger comment wording | Check if supplier_coverage view has a synonym "vendor" for Supplier Name; add if missing. Added null-filter comment to Supplier Name for vendor-count queries | 1 (comment) | **applied, GOOD** |
| b-060 | For each day, show sales, the previous day's sales and the daily percentage change. | Regression (unit_mismatch): agent multiplied Revenue Growth (Day over Day) by 100, despite existing comment that the format already displays it as a percentage | The DoD comment was strengthened in iteration 3 but the agent still multiplied. Reinforce: add "output the raw decimal; never multiply by 100" to Revenue Growth comment | 1 (comment) | **applied, GOOD** |
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | Still failing: agent used RANK instead of LIMIT 10. The Revenue comment now says LIMIT N but the agent ignored it | Exhaustion record: steps 1 (comment, iterations 4+5) tried twice. Next: step 9 (agent instruction) if steps 2-8 exhausted. NOT APPLIED: exhaustion record incomplete (only step 1 tried) | 9 (agent instruction) | **not applied** |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | Still failing: agent still adds a Product column despite comment. x-042 (same root cause) is now fixed but x-015 is not — the multi-measure shape ("how many franchises... how many sold... what did they sell") may be the trigger | Exhaustion record: steps 1 (comment, iterations 4+5) tried twice. The comment that fixed x-042 did not fix x-015; the difference is multi-measure context. Next: step 9 (agent instruction). NOT APPLIED: exhaustion record incomplete | 9 (agent instruction) | **not applied** |

## Regressions to revert

The Revenue comment wording "keep only the grouping the question names and never add Product" may be too aggressive — it caused x-040 (null filter) and possibly b-044 (synonym). Consider narrowing it to "never add Product to the grouping" only, removing "keep only the grouping the question names".

## Blocked on owner decision (do not tune against)

5 tuning + 1 holdout questions reference Customer Gender. Waiting on owner decision from session 14.

| ID | Question |
|---|---|
| a-007 | Show customer revenue and revenue per customer by gender. |
| a-017 | What was the purchase frequency of female customers in Australia? |
| a-025 | Compare purchase frequency for male versus female customers in each country. |
| x-032 | How did customer spend split by gender at stores in Japan? |
| x-051 | Which suppliers serve stores where female customers spent the most? |

## Benchmark defects (not tuned against)

| ID | Question | Defect |
|---|---|---|
| a-031 | (tagged benchmark_defect in iteration 3) | metadata only |

## Chains

Chains dropped from 13/24 to 10/24 turns correct (1/8 chains). Lost turns: likely downstream of the Revenue comment wording affecting follow-ups.

## Exhaustion records

| question_id | category | tried |
|---|---|---|
| x-039 | Synonym gap / edge | [{"step": 1, "iteration": 4, "result": "still failing: RANK instead of LIMIT"}, {"step": 1, "iteration": 5, "result": "still failing: RANK despite explicit LIMIT N comment"}] |
| x-015 | Ambiguity | [{"step": 1, "iteration": 4, "result": "still failing: Product column added"}, {"step": 1, "iteration": 5, "result": "still failing despite strengthened comment; x-042 (same root cause) now fixed but x-015 persists in multi-measure context"}] |

## Notes

* Asymptote not yet reached: v8 window deltas [2.29, -1.53] pp; first still > 1.0.
* Holdout stayed at 85.4% (35/41), same as iteration 4; gap to best (89.1% at iteration 2) is 3.76 pp.
* Net regression: -2 tuning questions (1 fixed, 3 regressed). The comment was too broad.
* Plan 06 is the last iteration (session 17 = iteration 6). Priority: revert the regression, then apply x-039 and x-015 agent instructions.
