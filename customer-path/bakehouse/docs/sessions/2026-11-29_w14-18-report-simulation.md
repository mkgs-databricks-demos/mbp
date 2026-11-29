# Session 18 — Independent Report Simulation (wave 14)

* Build run 409860738864401 (job 138308594859344), task `w14_session`, continuation 0. Date 2026-11-29.
* Mode `edit` + `allow_execute`. Owned paths `docs/evaluation/**`. Branch checked read-only: Git folder `/Users/matthew.giglia@databricks.com/mbp-bakehouse` on `genie-build-bakehouse` (Repos API GET). No Git commands, no deploys, read-only SQL only.
* UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not resolve; the workspace fallback `genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was followed.

## Independence statement

No file under `docs/tuning/` and no Genie Agent instructions (agent `.geniespace.json` files, rendered agents or the space's serialized instructions) were read in this session. The session 17 summary was also not read, because it describes tuning and instruction changes; only its status file (`.build-status/409860738864401/17.json`) was read for the deployed space id. Inputs used: `PROJECT_MEMORY.md`, `sdk_config.json`, `docs/inputs_report.md`, `docs/plans/INDEX.md`, plan `13_report_simulation.md`, `docs/research/02_kpi_definitions.md`, `docs/data_profiles/data_model_summary.md`, `docs/data_profiles/sales_transactions.md`, `docs/deployment/deployment_results.md`, and the source tables `samples.bakehouse.*`.

## What was done

1. Wrote 4 report personas, 10 turns each, in `docs/evaluation/personas.md` (Regional Operations Director, Product Category Manager, Finance and Payments Analyst, Customer and Supply Insights Analyst). A draft r4 turn 8 ("which ingredient is supplied to the most franchises") was replaced before any file was written because every ingredient ties at 1 franchise.
2. Wrote ground truth over the source tables: one file per report in `docs/evaluation/ground_truth/` with one labelled statement per turn (40 statements). Files written 2026-11-29T04:55:09Z.
3. Ran every statement parsed from the saved files on warehouse `24087b85239cacac` (Statement Execution API) 04:55:34-04:56:10Z: 40/40 `SUCCEEDED`. Parsed SQL was asserted identical to the drafted SQL.
4. Ran each report as one Genie conversation on space `01f1eaeeac87195fa93d5b083cc91e84` (04:56:31-04:58:54Z): r1 `01f1ebb13e5a1c6496da7ef883077e5e`, r2 `01f1ebb1414814a583a29e75419a50a1`, r3 `01f1ebb144431b9b84f792d3bd8ad7b3`, r4 `01f1ebb1473f152781291ddbab1319fb`. All 40 messages `COMPLETED`.
5. Graded each turn automatically (value matching with tolerance) and reviewed all mismatches by hand against Genie's SQL and text. Wrote `docs/evaluation/report_simulation_results.md`.

## Results

| report | score |
|---|---|
| r1 Regional Operations | 10/10 (100%) |
| r2 Product Category | 10/10 (100%) |
| r3 Finance and Payments | 8/10 (80%) |
| r4 Customer and Supply | 8/10 (80%) |
| overall | 36/40 (90.0%) |

Target 80% met, so no backlog item is needed for the score. Misses: r3-t08 (row-level `quantity > 20`, no query), r3-t10 (used transaction-count `Payment Method Mix` for a gross-sales share), r4-t05 (customers with > 15 transactions, no query), r4-t09 (share computed inside a filtered set: 100% instead of 44.4%). Details and suggested fixes are in the results file Findings.

## Decisions

* Ground truth is one SQL file per report (each turn a labelled statement) rather than one file per turn; the manifest scope does not require per-turn files, and the gate checks file write time against the report run.
* Grading accepts fractions for percentages (0.1744 = 17.44%) and unrounded values within 0.5%.

## Files

* `docs/evaluation/personas.md`
* `docs/evaluation/ground_truth/r1_regional_operations.sql`, `r2_product_category.sql`, `r3_finance_payments.sql`, `r4_customer_supply.sql`
* `docs/evaluation/report_simulation_results.md`

## Checks

* `report_simulation`: pass — 4 reports, 10 turns each, one conversation per report, per-turn grades, per-report and overall scores.
* `ground_truth`: pass — every file written (04:55:09Z) before its report started (04:56:31Z or later); 40/40 statements `SUCCEEDED`.

## Requests

None required. Findings 1-3 in the results file are candidate metric-view improvements for a future tuning pass (owner decision).
