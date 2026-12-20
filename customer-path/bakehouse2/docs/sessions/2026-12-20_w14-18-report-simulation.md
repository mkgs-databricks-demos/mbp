# Session 18 — Wave 14: Independent Report Simulation

**Date:** 2026-12-20  
**Run ID:** 557758343291315  
**Job ID:** 666197277893038  
**Branch:** genie-build-bakehouse2  
**Mode:** edit (hybrid workflow)  
**Status:** pass  

## Summary

Ran an independent report simulation against the bakehouse_retail_sales agent. Wrote 4 report personas (32 turns total) with pre-registered ground-truth SQL, executed the ground truth on the source tables, then ran 4 parallel Genie conversations on the SDK's own agent space. Graded every turn, ran KPI agreement via `benchmark.kpi_agreement`, and compiled failure themes.

**No file under `docs/tuning/` and no agent instructions were read.**

## Results

* **Report simulation:** 29/32 turns passed (90.6%). Target 80% — recorded, not gated.
* **Cross-view turns:** 3/3 passed (100%).
* **KPI agreement:** 3/3 tiles matched (100%). Target 95% — recorded, not gated.
* **Ground truth:** 32/32 statements SUCCEEDED.

## Problems and root causes

| Turn | Problem | Root cause | Fix layer |
|---|---|---|---|
| r2-t05 | Repeat purchase rate — no result | Complex CTE metric not expressible from current metric views | metric view |
| r2-t07 | Units per customer by gender — wrong value (~15 vs ~74) | Agent likely divided by transactions instead of customers | metric view or glossary |
| r3-t06 | Australian customer revenue by product — no result | Cross-entity filter (customer country on sales view) not available | metric view or agent instructions |

## Changes (files created)

| File | Description |
|---|---|
| `docs/evaluation/personas.md` | 4 report personas, 8 turns each |
| `docs/evaluation/ground_truth/r1_franchise_country_ops.sql` | 8 GT statements for R1 |
| `docs/evaluation/ground_truth/r2_customer_insights.sql` | 8 GT statements for R2 |
| `docs/evaluation/ground_truth/r3_product_payment_mix.sql` | 8 GT statements for R3 |
| `docs/evaluation/ground_truth/r4_supplier_store_network.sql` | 8 GT statements for R4 |
| `docs/evaluation/kpi_questions.yml` | 3 KPI tile questions for benchmark.kpi_agreement |
| `docs/evaluation/report_simulation_results.md` | Full grading, scores, KPI agreement, failure themes |
| `docs/sessions/2026-12-20_w14-18-report-simulation.md` | This summary |

## Decisions

* Used INNER JOIN for supplier turns in GT; noted that the agent includes null/unknown groups for unmatched franchises (21 of 48). Named-continent values matched so graded pass with note.
* All data spans 2024-05-01 to 2024-05-17. Quarter (2024-Q2) boundaries in SQL return the same data.
* KPI tile questions asked "across all time" to match the unfiltered dashboard counter tiles.

## Assumptions

1. `docs/research/02_kpi_definitions.md` has no `## Persona slice list` section (B37). Slices derived from the KPI table and data profiles instead.

## Checks

| Check | Result | Detail |
|---|---|---|
| report_simulation | pass | 29/32 = 90.6% (target 80%) |
| ground_truth | pass | 32/32 SUCCEEDED, all pre-dated Genie runs |
| kpi_agreement | pass | 3/3 = 100% (target 95%) |

## Requests

None.
