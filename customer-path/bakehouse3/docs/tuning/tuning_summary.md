# Tuning summary — bakehouse_retail_sales

| Field | Value |
|---|---|
| Domain | bakehouse_retail_sales |
| Metric views | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_supplier_coverage |
| Genie space | 01f1fd09fe151831b3c5692dc3371949 |
| Benchmark version | 8 (180 questions: 139 tuning, 41 holdout) |
| Tuning iterations | 7 (plans 01–07) |
| Final tuning accuracy | 96.9% (127/131) |
| Final holdout accuracy | 90.2% (37/41) |
| Peak tuning accuracy | 96.9% (127/131, iteration 7) |
| Peak holdout accuracy | 90.2% (37/41, iteration 7) |
| Cross-view tuning | 95.6% (43/45) |
| Cross-view holdout | 87.5% (7/8) |
| Chains | 12.5% (1/8 chains, 13/24 turns) |
| Asymptote | exhausted after 7 plans; tuning delta 3.82 pp > 1.0 (improving); holdout gap 0.0 pp (new best) |
| Agent text instructions | 0 |
| Agent example SQLs | 2 (cross-view join patterns) |
| SDK version | 0.2.5 |

## Accuracy curve

| Iteration | Label | BV | Tuning | Tuning n | Holdout | Holdout n | CV tuning | CV holdout |
|---|---|---|---|---|---|---|---|---|
| 0 | baseline | 7 | 58.8% | 67/114 | 70.7% | 29/41 | 46.7% | — |
| 1 | tuning_plan_01 | 7 | 80.7% | 92/114 | 85.4% | 35/41 | 75.6% | — |
| 2 | tuning_plan_02 | 8 | 85.7% | 108/126 | 89.1% | 41/46 | 77.8% | — |
| 3 | tuning_plan_03 | 8 | 91.6% | 120/131 | 82.9% | 34/41 | 86.7% | — |
| 4 | tuning_plan_04 | 8 | 93.9% | 123/131 | 85.4% | 35/41 | 88.9% | — |
| 5 | tuning_plan_05 | 8 | 92.4% | 121/131 | 85.4% | 35/41 | 88.9% | — |
| 6 | tuning_plan_06 | 8 | 93.1% | 122/131 | 85.4% | 35/41 | 91.1% | 75.0% |
| 7 | tuning_plan_07 | 8 | 96.9% | 127/131 | 90.2% | 37/41 | 95.6% | 87.5% |

Note: Holdout n changed from 41 to 46 at v8 (iteration 2) due to new questions, then back to 41 after split rebalancing. Iteration 7 (Customer Gender) is an owner-planned plan that exceeded MAX_FIX_ITERATIONS.

## Changes by ladder step

All changes were metric-view layer (steps 1–6). No agent text instructions were added. Two example SQLs (cross-view join patterns) were added during the initial agent build, not during tuning.

### Step 1: comments

| Iteration | View | Detail |
|---|---|---|
| 1 | sales | Exact equality guidance on Franchise Country/Size; keep null group on Supplier Continent; fraction-not-percentage on mix shares |
| 2 | customer_activity | Supplier Name: keep null group |
| 2 | customer_activity | Active Customers: return value when filtering/ranking stores |
| 2 | sales | Supplier Name, Ingredient, Supplier Continent, Supplier Size: do not add IS NOT NULL filter |
| 2 | sales | Revenue: return value when ranking stores/cities/products |
| 2 | supplier_coverage | Supplier Name: keep null supplier stores |
| 2 | supplier_coverage | Supplier Continent: group Supplier Count by it |
| 2 | supplier_coverage | Supplier Size: keep null group |
| 2 | supplier_coverage | Supplier Count comment + synonyms |
| 2 | supplier_coverage | Approved Supplier Share: try_divide for safe division |
| 2 | supplier_coverage | Franchises per Supplier: try_divide for safe division |
| 3 | sales | Day of Week: return every weekday ordered, not only the top one |
| 3 | sales | Supplier Ingredient: leave out null group for per-ingredient breakdowns |
| 3 | sales | Revenue: top N = LIMIT N, not RANK ties |
| 3 | sales | Active Customers: store with most buyers = LIMIT 1 |
| 3 | sales | Revenue Growth (Day over Day): format already percentage, do not * 100 |
| 3 | customer_activity | Active Customers: per-group store maximum, one row per group |
| 3 | supplier_coverage | Supplier Continent and Supplier Count: leave out null group when counting suppliers |
| 3 | supplier_coverage | Franchises per Supplier: group by Franchise Country only |
| 4 | sales | Product Mix Share (Revenue): do not multiply by 100 |
| 4 | sales | Supplier Continent: keep null group when grouping by supplier base |
| 4 | sales | Has Supplier Record: do not add Franchise ID/Name |
| 4 | sales | Revenue: "what did they sell" = Revenue per group, not Product breakdown |
| 5 | sales | Revenue: 'ten'/'five'/'top N' always means LIMIT N; 'what they sold' keeps only the named grouping |
| 6 | sales | Revenue: reverted "keep only the grouping the question names" (too broad, caused regressions); narrowed to "never add Product" |
| 6 | sales | Supplier Continent: added explicit "Never add Supplier Continent IS NOT NULL" |
| 6 | sales | Revenue Growth (Day over Day): "output the raw decimal; never multiply by 100" |
| 6 | supplier_coverage | Supplier Name: null-filter note for vendor query with Supplied Franchise Count |

### Step 6: new measure or dimension (iteration 7)

| Iteration | View | Detail |
|---|---|---|
| 7 | customer_activity | Customer Gender dimension (`customer.gender`, comment with 'female'/'male' values, synonyms gender/sex); owner change per decision 8 |

### Step 2: synonyms

| Iteration | View | Detail |
|---|---|---|
| 1 | sales | DoD growth, Payment Mix Share (Revenue), Product Mix Share (Units) |
| 2 | supplier_coverage | Supplier Continent: supplier region, where the supplier is based |
| 5 | sales | Revenue: 'what stores sold' |

### Step 3: display_name

No display_name changes were made.

### Step 4: format

No format changes were made.

### Step 5: measure/dimension expression

| Iteration | View | Detail |
|---|---|---|
| 1 | sales | Transaction Week/Month/Quarter expr changed to TIMESTAMP (DATE_TRUNC without CAST) |

### Step 6: new measure or dimension

| Iteration | View | Detail |
|---|---|---|
| 1 | sales | Added Supplier Size, Has Supplier Record, Customer State dimensions; Active Customers, Revenue per Customer, Units per Customer, Purchase Frequency measures |
| 1 | supplier_coverage | Added Approved Supplier Count, Approved Supplier Share, Franchises per Supplier |
| 1 | customer_activity | Added franchise→supplier nested join, Transaction Week, Franchise Size, Has Supplier Record, Supplier Name dims; Purchase Frequency synonyms |

### Step 7: join fix

No join fixes were made.

### Step 8: glossary

No glossary term files were created during tuning.

### Steps 9–10: agent instruction / example SQL

No agent instructions or example SQLs were added during tuning. The 2 example SQLs were part of the initial agent build (cross-view join patterns for Franchise ID). x-039 and x-015 have exhaustion records for step 1 only (iterations 4–6); steps 2–8 were not all exhausted, so step 9 was not applied.

## Remaining failures

4 tuning-split failures remain after iteration 7 (131 − 127 = 4).

| ID | Question | Category | Exhausted steps | Note |
|---|---|---|---|---|
| a-031 | What share of our buyers made more than one purchase? | benchmark_defect | — | Tagged benchmark_defect in iteration 3 |
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | RANK_vs_LIMIT | step 1 (iters 4,5,6) | Agent uses RANK instead of LIMIT 10 despite explicit comment |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | multi_measure_product | step 1 (iters 4,5,6) | Agent adds Product column in multi-measure context |
| a-035 | How many different shoppers bought at stores served by each supplier? | regression | — | GOOD in iter 6, regressed in iter 7 |

Fixed by iteration 7: a-007, a-017, a-025, x-032, x-051 (all Customer Gender), b-024, b-025 (both previously failing; now GOOD).

4 holdout-split failures remain (41 − 37 = 4). Holdout questions are blind; failures are not listed.

## Accuracy per benchmark version

| BV | Iterations | Tuning range | Holdout range |
|---|---|---|---|
| 7 | 0–1 | 58.8%–80.7% | 70.7%–85.4% |
| 8 | 2–6 | 85.7%–93.9% | 82.9%–89.1% |

Benchmark version 8 added 17 coverage-gap questions (a-029 to a-038, b-074 to b-080) and rebalanced splits.

## Like-for-like accuracy on version 6 questions

There are 147 version 6 questions: 139 single-turn questions and 8 follow-up chains (`x-c01` to `x-c08`, scored separately under followup). All 139 single-turn version 6 questions have tags that all resolve to this child's metric view fields (recomputed 2026-12-23 from eval run 01f1fe714faf1fbc83c9f394cd3f28fa against the current metric view YAML). Their accuracy at iteration 6:

* **v6 like-for-like at iteration 6: 89.9% (125/139)** (tuning 96/104, holdout 29/35)
* **v6 like-for-like at iteration 7: 95.7% (133/139)** (tuning 102/104, holdout 31/35)

Iteration 7 fixed 6 v6 questions (a-007, a-017, a-025, x-032, x-051 from Customer Gender, plus b-024); b-025 also fixed but is v7. a-035 regressed (v8). The 8 remaining misses: `x-015`, `x-039`, `a-031` (tuning, benchmark_defect), and 5 holdout questions (not listed; holdout is blind).

## Questions added for coverage gaps (v8 onward)

Benchmark version 8 added 17 questions to close coverage gaps during tuning: `a-029` to `a-038` (10) and `b-074` to `b-080` (7), all in the tuning split. They scored **94.1% (16/17)** at iteration 6; the miss is `a-031` (tagged `benchmark_defect`). The 16 version 7 questions (`b-058` to `b-073`, wave 6, before tuning) scored 16/16 at iteration 6 and are part of the pre-tuning set, not the coverage additions.

## Asymptote and stop rule

After iteration 7:

```json
{"reached": false, "reason": "tuning accuracy still improving: last 2 deltas [0.7634, 3.8168] pp (each must be < 1.0); 7 tuning plans applied without reaching the asymptote", "fix_iterations": 7, "last_deltas_pp": [0.7634, 3.8168], "holdout_gap_pp": 0.0, "exhausted": true, "benchmark_version": 8, "window_restarted": true}
```

Iteration 7 (Customer Gender) added +3.82 pp on the tuning split (5 gender questions fixed, plus b-024 and b-025 also recovered); the holdout rose +4.88 pp to 90.2% (37/41), a new best (gap = 0.0 pp). The tuning accuracy is still improving (the 3.82 pp delta exceeds the 1.0 pp asymptote threshold), so the asymptote is not reached. It is exhausted (7 > MAX_FIX_ITERATIONS = 6). No `owner_acceptance.md` exists; the owner decides whether to accept the curve or authorize further iterations after reading iteration 7.
