# Tuning plan 05

| Field | Value |
|---|---|
| Status | applied |
| From iteration | 4 |
| Benchmark version | 8 |
| Tuning accuracy at start | 93.9% (123/131) |
| Holdout accuracy at start | 85.4% (35/41) |

## Actionable tuning failures (non-gender)

Three wrong_answer failures remain after iteration 4. All are MV-first (ladder steps 1-7).

| ID | Question | Root cause | Proposed action | Ladder step |
|---|---|---|---|---|
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | Agent used RANK() OVER instead of LIMIT 10, despite existing Revenue comment saying LIMIT N | Strengthen Revenue comment: add explicit wording that "ten" / "five" / "top N" means LIMIT N, never RANK or DENSE_RANK | 1 (comment) |
| x-042 | By store country, how many approved suppliers are there and what did those stores sell? | Agent broke down by Product even though the Revenue comment says "what they sold" = Revenue per group | The comment was added in iteration 4 but the agent still broke by Product. Reinforce by adding a synonym "what stores sold" to Revenue, and strengthening the comment to say "never add Product unless the question names a product" | 1 (comment) + 2 (synonym) |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | Same as x-042: agent added a Product column despite the Revenue comment | Same fix as x-042 (shared comment) | 1 (comment) |

## Blocked on owner decision (do not tune against)

5 tuning questions and 1 holdout question reference Customer Gender, which is not modeled. Waiting on owner decision from session 14.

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

Chains improved from 11/24 to 13/24 turns correct. Gained: x-c04.t1, x-c04.t2 (highest revenue store, customer count). Still 1/8 chains fully correct.

First failing turn per chain for comment fixes:

| Chain | First fail | Question | Root cause | Proposed action | Ladder step |
|---|---|---|---|---|---|
| x-c01 | x-c01.t3 | And what share of that country's revenue did each of those products make up? | Follow-up context lost: agent may not carry forward the country filter from t1/t2 | Multi-turn context is outside MV-first scope; skip | - |
| x-c02 | x-c02.t2 | In the strongest of those weeks, how did the payment methods split by number of transactions? | Follow-up referencing a prior result row | Multi-turn context; skip | - |
| x-c03 | x-c03.t3 | How does that compare with the average ticket for all stores of the same size? | Comparison with a subgroup average in a follow-up | Multi-turn context; skip | - |
| x-c04 | x-c04.t3 | And how often did each of them come back on average? | Follow-up referencing customers from t2 | Multi-turn context; skip | - |
| x-c05 | x-c05.t2 | List the franchises in Japan that have no supplier record. | Requires listing franchises where Has Supplier Record = 'No' and Franchise Country = 'Japan' | Could be an MV comment fix on Franchise Name or Has Supplier Record, but cross-view join may be the blocker; investigate | 1 (comment) |
| x-c07 | x-c07.t2 | For the USA, which five states had the most buyers? | Follow-up: needs Customer State dimension with Franchise Country carried forward | Multi-turn context + possibly missing synonym; skip | - |
| x-c08 | x-c08.t1 | How do purchases split between female and male customers? | Customer Gender not modeled (blocked) | Blocked on owner decision | - |

## Notes

* Asymptote not yet reached: v8 window has 3 iterations (2, 3, 4) with deltas [5.89, 2.29] pp; both > 1.0.
* Holdout recovered to 85.4% from 82.9%, gap to best (89.1% at iteration 2) is 3.76 pp (within 2.0 pp tolerance: no).
* Non-gender actionable tuning failures: 3 (x-039, x-042, x-015). All are MV comment fixes.
* If x-042 and x-015 are fixed by the same comment change, iteration 5 could gain 2-3 questions, bringing tuning to ~96%.
