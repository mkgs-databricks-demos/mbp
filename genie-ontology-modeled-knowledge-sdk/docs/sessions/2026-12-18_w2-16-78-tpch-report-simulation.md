# Session 78 (wave 2-16): TPC-H Report Simulation Rerun

Job run 178094543742064, task w2-16_session, continuation 0. Mode `edit` with `allow_execute`. Branch `mg-genie-ontology-build-2-plan` checked read-only.

## What was done

* Read plan build-2/78, the build-1 personas, ground truth and results, and session 77's status (space `01f1e8a428241105b01bbc2f4e355e30`, deployed in this build run). Did not read `examples/tpch/docs/tuning/**` or agent instructions.
* Ran the 4 unchanged ground-truth files (40 statements) read-only on warehouse `24087b85239cacac` via the Statement Execution API, 17:20:49Z-17:21:30Z: 40/40 SUCCEEDED. md5 recorded per file.
* Ran each report as one multi-turn Genie conversation (17:21:48Z-~17:34Z): 40/40 messages COMPLETED with a query result.
* Graded each turn automatically (every ground-truth value within 1e-4 relative, labels matched) and then by hand: 36 exact, 4 reviewed by hand (exec 2 and procurement 9 use a long row layout, exec 7 and 8 label quarters `1997-Qn`), all correct.

## Result

**40 / 40 = 100.0%** vs build 1 83.75% (+16.25). Per report: exec 75.0 -> 100, regional 80.0 -> 100, procurement 90.0 -> 100, fulfillment 90.0 -> 100. Send as-is: 4 of 4 (build 1: 0 of 4). All 6 build-1 failure themes are gone, including the 4 dimension-coverage gaps (order year on fulfillment, supplier region on profit, customer-level revenue, quarter label), the France carry-over and the return-rate basis drift.

## Caveats and decisions

* These reports are no longer a true holdout, because build-1 themes fed the build-2 backlog (for example session 66). 100% shows the gaps are closed but is not an unbiased accuracy estimate. Session 77's benchmark v2 (91.3% holdout) is the better general measure.
* Exec 4: the ground truth `pct_change` is 0.0201 (percent), and Genie matches it. Build-1 report text quoted "2.01%". The build-1 grade was not re-examined because the build-1 files are unchanged.
* This was a single run, and Genie is not deterministic.

## Files created

* `examples/tpch/docs/evaluation/build2/report_simulation_results.md`
* `examples/tpch/docs/evaluation/build2/reports/{exec_quarterly_review,regional_sales_europe,procurement_supplier_profit,fulfillment_quality}.md`

## Checks

* `report_simulation_v2`: pass. 4 reports were run in this build run and graded per turn against the unchanged ground truth, with the build-1 comparison.

## Requests

* Owner (normal): for build 3, add a fresh set of personas, reports and ground truth to restore a report-level holdout. Also consider repeated runs per report to measure variance.
