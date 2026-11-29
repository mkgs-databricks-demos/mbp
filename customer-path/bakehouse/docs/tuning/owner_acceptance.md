# Owner acceptance of the tuning curve

* **Date:** 2026-11-28 (UTC)
* **Owner:** Matthew Giglia (decision given in Genie Code; file written by Genie Code on the owner's instruction)
* **Build run:** `409860738864401`, wave 13 (session 17, tuning iteration 6)
* **Decision:** accept the tuning result as final; do not append tuning iterations.

## Accepted `benchmark.asymptote` output

```json
{"reached": false, "reason": "tuning accuracy still improving: last 2 deltas [-1.3699, 1.3699] pp (each must be < 1.0); 6 tuning plans applied without reaching the asymptote", "fix_iterations": 6, "last_deltas_pp": [-1.3699, 1.3699], "holdout_gap_pp": 2.439, "exhausted": true}
```

## Curve (from `accuracy_history.json`)

| Iteration | Tuning (146) | Holdout (41) | Eval run |
|---|---|---|---|
| 0 (baseline) | 117 (80.1%) | 33 (80.5%) | `01f1eaf3c4a8155bbf2f167f93d93a39` |
| 1 | 131 (89.7%) | 35 (85.4%) | `01f1eafb99ba1a47ac5f2814b651116f` |
| 2 | 134 (91.8%) | 35 (85.4%) | `01f1eb035de91aad886e10d893b5fefc` |
| 3 | 133 (91.1%) | 37 (90.2%) | `01f1eb0b1b1913d6b9212913ea668510` |
| 4 | 135 (92.5%) | 34 (82.9%) | `01f1eb12ed5416b4899a1792a7e7a3c6` |
| 5 | 133 (91.1%) | 36 (87.8%) | `01f1eb1ac8b81eafb4ed2a621d77348a` |
| 6 | 135 (92.5%) | 36 (87.8%) | `01f1eb2222531e67a0911aed0bf5a2a7` |

## Why

* The tuning split is flat at about 92% (133-135 of 146 since iteration 2); the last two deltas are one question each way (1.37 pp on 146 questions).
* The holdout gap to its best is one question (36 vs 37 of 41 = 2.44 pp, tolerance 2.0 pp).
* Both splits improved substantially from the baseline (tuning +12.3 pp, holdout +7.3 pp).
* This build is the P1-6 second-domain customer-path check for build 1 of the Genie Ontology Modeled Knowledge SDK; its goal is to prove the published path end to end, not to reach an accuracy bar. More iterations would move results within one question of noise.
