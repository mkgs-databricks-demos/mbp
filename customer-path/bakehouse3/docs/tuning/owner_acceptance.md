# Owner acceptance of the tuning curve

| Field | Value |
|---|---|
| Date | 2026-12-23 |
| Decided by | the owner (Matt Giglia) |
| Benchmark version | 8 (180 questions: 139 tuning, 41 holdout) |
| Last iteration | 7 (`tuning_plan_07.md`, owner-planned, `benchmark_review.md` decision 8) |
| SDK | 0.2.5 |

## Accepted `benchmark.asymptote` output

`{"reached": false, "reason": "tuning accuracy still improving: last 2 deltas [0.7634, 3.8168] pp (each must be < 1.0); 7 tuning plans applied without reaching the asymptote", "fix_iterations": 7, "last_deltas_pp": [0.7634, 3.8168], "holdout_gap_pp": 0.0, "exhausted": true, "benchmark_version": 8, "window_restarted": true}`

## Final accuracy (iteration 7)

| Measure | Score |
|---|---|
| Tuning | 96.9% (127/131) |
| Holdout | 90.2% (37/41), best of all iterations; holdout gap 0.0 pp |
| Cross-view, tuning / holdout | 95.6% (43/45) / 87.5% (7/8) |
| Version 6 like-for-like (comparison with `bakehouse2`) | 95.7% (133/139) |
| Follow-up chains (outside the gate) | 1/8 chains, 13/24 turns |

## Why the curve is accepted

1. The +3.82 pp delta that blocks the asymptote is a single owner-approved schema change (Customer Gender), not continuing tuning progress. It fixed the six questions that were blocked since wave 1 pending the gender decision. Without it, the iteration 5 to 6 delta was +0.76 pp.
2. The holdout reached its best score with no gap to the tuning split. The earlier 89.1% holdout at iteration 2 was n=46 before the split was rebalanced (observation 38); on the fixed 41 questions, 90.2% is the best result.
3. The remaining tuning failures are not fixable within the build rules:
    * `x-039` (RANK instead of LIMIT 10) and `x-015` (adds a Product column) have resisted metric view comments since iteration 4. The next step would be an agent instruction, which the build excludes (fix ambiguity in the semantic layer and benchmark only).
    * `a-035` regressed in iteration 7, which changed only a dimension the question does not use. It is treated as evaluation variance.
    * `a-031` is a benchmark defect.
4. More iterations would mostly measure run-to-run variance, at about one hour of session time each.

## Not covered by this acceptance

* Follow-up chains (1/8) are below the single-turn scores. This includes the gender chain `x-c08`, which fails both turns although the single-turn gender questions pass. They stay a known weakness for the `bakehouse2` comparison and the build verdict.
* The 4 holdout failures are not reviewed (the holdout stays blind).
* The `x-039` and `x-015` failures are open for a later decision on agent instructions, outside this build.
