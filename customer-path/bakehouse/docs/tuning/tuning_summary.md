# Tuning Summary - bakehouse_retail_sales_agent

* Genie space `01f1eaeeac87195fa93d5b083cc91e84` (dev). Benchmark: 187 questions (146 tuning, 41 holdout; `docs/tuning/splits.json`), frozen after the baseline.
* Written by session 17 (iteration 6, build run 409860738864401) on 2026-11-28. Source of every number: `docs/tuning/accuracy_history.json` (7 entries) and `docs/tuning/iterations/*.md`.

## Result

Stop rule: **exhausted after MAX_FIX_ITERATIONS** (6 plans applied). `benchmark.asymptote` reason: "tuning accuracy still improving: last 2 deltas [-1.3699, 1.3699] pp (each must be < 1.0); 6 tuning plans applied without reaching the asymptote" (`reached=False`, `exhausted=True`, holdout gap 2.439 pp > `HOLDOUT_TOLERANCE_PP`).

In plain terms: tuning accuracy has plateaued around 91-92.5% since iteration 2 and swings by one or two questions between runs (the swing is what keeps the delta at 1.37 pp, above `ASYMPTOTE_DELTA_PP`). Holdout is one question below its best. The owner decides whether to append iterations; 10 of the 11 remaining tuning failures are benchmark_defect candidates, so more tuning is unlikely to move the curve before the benchmark is reviewed.

Accuracy targets (recorded, not gated): final tuning 92.5% (135/146), holdout 87.8% (36/41); overall 171/187 (91.4%).

## Accuracy curve

| Iteration | Label | Tuning accuracy | Delta (pp) | Holdout accuracy | Holdout gap to best (pp) | Eval run |
|---|---|---|---|---|---|---|
| 0 | baseline | 80.1% (117/146) | - | 80.5% (33/41) | 0.0 | 01f1eaf3c4a8155bbf2f167f93d93a39 |
| 1 | tuning_plan_01 | 89.7% (131/146) | +9.59 | 85.4% (35/41) | 0.0 | 01f1eafb99ba1a47ac5f2814b651116f |
| 2 | tuning_plan_02 | 91.8% (134/146) | +2.05 | 85.4% (35/41) | 0.0 | 01f1eb035de91aad886e10d893b5fefc |
| 3 | tuning_plan_03 | 91.1% (133/146) | -0.68 | 90.2% (37/41) | 0.0 | 01f1eb0b1b1913d6b9212913ea668510 |
| 4 | tuning_plan_04 | 92.5% (135/146) | +1.37 | 82.9% (34/41) | 7.3 | 01f1eb12ed5416b4899a1792a7e7a3c6 |
| 5 | tuning_plan_05 | 91.1% (133/146) | -1.37 | 87.8% (36/41) | 2.4 | 01f1eb1ac8b81eafb4ed2a621d77348a |
| 6 | tuning_plan_06 | 92.5% (135/146) | +1.37 | 87.8% (36/41) | 2.4 | 01f1eb2222531e67a0911aed0bf5a2a7 |

## Changes by ladder step

Step numbers as recorded in `accuracy_history.json` (the plan tables sometimes name a different planned step, e.g. S5 step 4, A2 step 7). "Steps tried" below lists the actions whose plan rows name the question.

| Step | Layer | Iterations | Actions applied | Actions reverted |
|---|---|---|---|---|
| 0 | record only | 2 | S11 (x-004 exhaustion record started) | - |
| 1 | metric view comment | 1-6 | S1, S2, S3 (step 5 rejected, comment instead), S5 (format already percentage), S6, C1, C3, C5 (covered by S5), A1 (step 5 rejected, comment instead), A2 (it. 1); C7, S8, S9, S10 (it. 2); C9, A3 (it. 3); S13, S14, S15, A4 (it. 4); C10 (it. 5); S16, C11 (it. 6) | - |
| 2 | metric view synonyms | 1-2 | S4, C2 (it. 1); C8 (it. 2) | - |
| 3 | display_name | - | none | - |
| 4 | format | - | none (S5 found the format already `percentage`) | - |
| 5 | expression / FILTER | - | none (proposed for S3 and A1, rejected; comments applied instead) | - |
| 6 | new measure / dimension | 3 | S12 (`Supplier Size` in mv_bakehouse_sales) | - |
| 7 | join / right grain | 1 | C4 (supplier dimensions into mv_bakehouse_sales via LEFT join) | - |
| 8 | glossary + UC Page | - | none | - |
| 9 | agent instruction | 3-5 | G1 (it. 3) | G1r (it. 4, partial revert of G1), itself reverted by R1 (it. 5); net: G1 text live |
| 10 | agent example SQL | - | none | - |

## Agent-layer changes

Net result since the baseline: **1 text instruction, 0 example SQL**.

| Change | Question ids | Why the metric view / glossary steps were not enough (exhaustion record) |
|---|---|---|
| G1 (plan 03): top-N questions return exactly N rows, ORDER BY the measure DESC then the name, LIMIT N, not `RANK() <= N` | x-004 | Top-N tie handling is not a property of a measure or dimension (S11, plan 02); exhaustion record completed in `tuning_plan_03.md` |
| G1r (plan 04): removed ", then the name," from G1 | x-047 | Text removal only; tie-break moved to the S13 `Franchise ID` comment. Holdout fell 37 -> 34 |
| R1 (plan 05): restored the G1 text (revert of G1r) | holdout (numbers only) | Overfitting response; no new text, covered by the G1 record. x-047 then fixed in the metric view by S16 (plan 06) |

## Remaining tuning-split failures (11)

| Question id | Category | Steps tried | Recommended next fix |
|---|---|---|---|
| b-045 | Filter / edge | 1 (C10, plan 05: per-supplier counts exclude Unknown) | Owner: decide whether the zero `Unknown` row belongs in the expectation (benchmark_defect) or narrow C10 to rankings and lists. Passed in iteration 5, so non-deterministic |
| a-045 | Benchmark defect | 1 (S5: ratio comment; format already `percentage`) | Owner review: expectation adds a column not asked for |
| a-046 | Benchmark defect | none found in the plan action tables (reported, not tuned) | Owner review: expectation adds a column not asked for |
| a-061 | Benchmark defect | 2 (S4) | Owner review: expectation adds a constant `Franchise ID` column |
| b-010 | Benchmark defect | none (reported in plan 01, S7) | Owner review: expectation adds `Gross Sales All Products` |
| b-039 | Benchmark defect | 1 (C3) | Owner review: expectation adds a column not asked for |
| b-042 | Benchmark defect | none (reported in plan 01, C6) | Owner review: expectation adds `Franchise Count` |
| x-018 | Benchmark defect | none (reported in plan 01, C6) | Owner review: expectation adds `Franchise City` |
| x-035 | Benchmark defect | A2 (planned as step 7, recorded as step 1 in the history) | Owner review: Genie adds a `USA` row with 0 |
| x-048 | Benchmark defect | 1 (C1, S10) | Owner review: expectation drops prior-day sales of stores with no sale on 2024-05-16 (verified in iteration 2) |
| x-055 | Benchmark defect | 7 (C4), 1 (S8) | Owner review: rounding only (`ROUND(..., 2)` in the expectation) |

Fixed in the last iteration: x-047 (S16), b-044 (C11), x-016 (no targeted change; grading variance on an extra expected column).

## Benchmark defects reported

a-045, a-046, a-061, b-010, b-039, b-042, x-018, x-035, x-048, x-055; candidates x-016 (passes in iteration 6) and b-045 (see above). The benchmark was not edited during tuning. Holdout questions were never opened; holdout is reported as numbers only.
