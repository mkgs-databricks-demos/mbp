# Report simulation results: TPC-H Supply Chain Agent (build 2 rerun)

Build 2, wave 2-16, session 78, job run 178094543742064, run 2026-12-18 (UTC). Agent: space `01f1e8a428241105b01bbc2f4e355e30` (`[dev matthew_giglia] TPC-H Supply Chain Agent`, as deployed by session 77), warehouse `24087b85239cacac`. Personas, briefs and rubric: [../personas.md](../personas.md) (unchanged). Ground truth: [../ground_truth/](../ground_truth/) (unchanged). Build-1 results: [../report_simulation_results.md](../report_simulation_results.md). Reports as Genie produced them in this run: [reports/](reports/).

Independence: as in build 1, nothing under `examples/tpch/docs/tuning/` and no agent instructions, example SQL or benchmarks were read. The turn wording was taken verbatim from the `-- turn N:` comments.

**Overall score: 40 / 40 = 100.0%** (build 1: 33.5 / 40 = 83.75%; +16.25 points).

## Method

1. Each ground-truth file was loaded byte for byte (md5 below) and every statement ran read-only on the space's warehouse through the Statement Execution API, before any Genie message was sent: **40/40 SUCCEEDED**.
2. Each report was asked as one multi-turn Genie conversation (turn 1 starts it, turns 2-10 follow up in the same conversation). Every message reached `COMPLETED` with a query attachment and a result.
3. Automatic grade: every ground-truth value (numbers within 1e-4 relative tolerance, labels case-insensitive) must appear in Genie's statement result. 36 turns matched exactly with the same row count; 2 matched with a different row layout (exec 2, procurement 9: one row per year or scope instead of one wide row); 2 flagged only the quarter label (exec 7, 8: `1997-Q1..Q4` instead of `1..4`).
4. Manual review of those 4 turns: values, grain and filters equal ground truth; graded correct (same treatment build 1 gave exec 2). A second, row-aligned check (each ground-truth row must match one Genie row) failed only on exec 2, 7 and 8, for the same layout and label reasons.

| Report | Ground-truth md5 | GT ran (UTC) | Genie conversation | Started (UTC) | GT SUCCEEDED |
|---|---|---|---|---|---|
| exec_quarterly_review | `4a8813aa35d07df61ddb9bac68a2c59f` | 17:20:49-17:20:59 | `01f1fb07818b14019a7f35931223d211` | 17:21:48 | 10/10 |
| regional_sales_europe | `7a4f5e3aa923cbc6e5eba21b70f42445` | 17:20:59-17:21:11 | `01f1fb07f107188b9b8c59f40dc3031f` | 17:24:55 | 10/10 |
| procurement_supplier_profit | `b251ceab9ec9adaf288ad293c2bba5a1` | 17:21:11-17:21:22 | `01f1fb085d8714829d6c0544a3b645d1` | 17:27:57 | 10/10 |
| fulfillment_quality | `2572b3c32538f64037e78fc3e054a158` | 17:21:22-17:21:30 | `01f1fb08c82d1458a2b9f137c0c4c6f5` | 17:30:56 | 10/10 |

Ground-truth statement ids (turn: id):

* exec_quarterly_review: 1 `01f1fb07-5e61-1372-a979-332c4b3eab13`, 2 `01f1fb07-5f26-1764-be63-ad0af83e8b8f`, 3 `01f1fb07-5fbc-1f9c-bcdc-147a8af9b81f`, 4 `01f1fb07-6091-1b16-a330-045c2fc3dd28`, 5 `01f1fb07-615a-1be9-bf3c-2ed514d5420b`, 6 `01f1fb07-61c3-1290-8c7c-43986d4968a3`, 7 `01f1fb07-6269-12a7-ad9d-d3b3493c5e42`, 8 `01f1fb07-62f3-1be7-a13f-e339df5a7415`, 9 `01f1fb07-6387-141a-81fc-ae5a506c3f50`, 10 `01f1fb07-6421-1ad2-ac9b-8a00ee28ee3b`
* regional_sales_europe: 1 `01f1fb07-64a6-1978-9eee-8999ed811e4a`, 2 `01f1fb07-6554-1b67-bacb-39e269c92412`, 3 `01f1fb07-65ee-1c03-8455-2faa7c765162`, 4 `01f1fb07-669d-1592-ae21-33879d570dfe`, 5 `01f1fb07-6770-1014-b813-b8103e9cfd1d`, 6 `01f1fb07-684d-1c73-a387-cbaa136ac116`, 7 `01f1fb07-68c4-1f98-a7aa-2dcc5ccfd479`, 8 `01f1fb07-697f-1a5d-b445-ee1aeda5305e`, 9 `01f1fb07-6a1e-1fea-8e8c-b2931cc80a69`, 10 `01f1fb07-6ac7-1669-a527-4e87161a43f5`
* procurement_supplier_profit: 1 `01f1fb07-6b6a-1bdf-b87e-8dbcddc6a952`, 2 `01f1fb07-6c4c-1cdc-8a9f-2a05bb5c922b`, 3 `01f1fb07-6d35-1445-b440-7fd0b0330cb8`, 4 `01f1fb07-6e38-141d-9d98-681da84490b3`, 5 `01f1fb07-6f0d-1878-b8b9-dd9df1ae00ea`, 6 `01f1fb07-6f73-104c-b660-e7875f65d8b7`, 7 `01f1fb07-7011-1519-8581-da351a909433`, 8 `01f1fb07-7089-1e92-b7de-ada7c3586464`, 9 `01f1fb07-70ea-1f58-8542-a57263e4fbe1`, 10 `01f1fb07-7168-123e-8463-c227fc7d6ca4`
* fulfillment_quality: 1 `01f1fb07-722e-1546-81c5-4aae08ca77f9`, 2 `01f1fb07-7291-1903-a6f1-221ff9d861b8`, 3 `01f1fb07-7308-16e0-b3c4-677688fc2371`, 4 `01f1fb07-7376-12cf-8f03-06149a2ce8a4`, 5 `01f1fb07-73ff-1b4f-a094-b36eb3c4c338`, 6 `01f1fb07-745d-1dda-97c8-e2c5aa821721`, 7 `01f1fb07-74b9-1d54-969d-519c8701dce2`, 8 `01f1fb07-7583-1f48-9b2f-6f0f6124a7fc`, 9 `01f1fb07-761b-107e-b03f-cbdaac42f919`, 10 `01f1fb07-769f-1599-9d81-fada6c070b2a`

## Per-turn grades (build 2, with build-1 grade where it differed)

| Turn | exec_quarterly_review | regional_sales_europe | procurement_supplier_profit | fulfillment_quality |
|---|---|---|---|---|
| 1 | correct | correct | correct | correct |
| 2 | correct | correct | correct (b1: no_answer) | correct |
| 3 | correct | correct | correct | correct |
| 4 | correct | correct | correct | correct |
| 5 | correct | correct | correct | correct |
| 6 | correct | correct | correct | correct |
| 7 | correct | correct (b1: wrong) | correct | correct |
| 8 | correct (b1: partial) | correct (b1: wrong) | correct | correct (b1: wrong) |
| 9 | correct (b1: no_answer) | correct | correct | correct |
| 10 | correct (b1: no_answer) | correct | correct | correct |

All 18 pre-registered dependent follow-up turns (personas.md) were correct, and regional 8 no longer carries the France filter from turns 3-5.

## Comparison with build 1

| Report | Build-1 score | Build-2 score | Change | Build-1 send as-is | Build-2 send as-is |
|---|---|---|---|---|---|
| exec_quarterly_review | 75.0% | 100.0% | +25.0 | no | yes |
| regional_sales_europe | 80.0% | 100.0% | +20.0 | no | yes |
| procurement_supplier_profit | 90.0% | 100.0% | +10.0 | no | yes |
| fulfillment_quality | 90.0% | 100.0% | +10.0 | no | yes |
| **Overall** | **83.75%** | **100.0%** | **+16.25** | **0 of 4** | **4 of 4** |

| Grade | Build 1 | Build 2 |
|---|---|---|
| correct | 33 | 40 |
| partial | 1 | 0 |
| wrong | 3 | 0 |
| no_answer | 3 | 0 |

## Build-1 failure themes, rechecked

| # | Build-1 theme (class) | Turns | Build-2 result | Evidence (metric view used, per Genie SQL) |
|---|---|---|---|---|
| 1 | Dimension coverage: fulfillment view had no order year | exec 9, 10 | fixed | answered from `mv_tpch_supply_chain_fulfillment`; values match the order-year ground truth |
| 2 | Dimension coverage: profit view had no supplier region | procurement 2 | fixed | answered from `mv_tpch_supply_chain_profit`; 5 supplier-region values match ground truth |
| 3 | Dimension coverage: no customer-level revenue dimension | regional 7 | fixed | `mv_tpch_supply_chain_revenue` with `Customer Key`, `Customer Name`, `Customer Nation` |
| 4 | Follow-up scoping: France filter leaked into a Europe question | regional 8 | fixed | `mv_tpch_supply_chain_returns`, `Customer Region` = Europe |
| 5 | Basis drift: return rate switched to line-count basis | fulfillment 8 | fixed | turns 6-8 all on `mv_tpch_supply_chain_returns` (turn 8: `MEASURE(Return Rate)`), values match the quantity-basis ground truth |
| 6 | Dimension coverage / presentation: quarter shown as a timestamp | exec 8 | fixed | `Order Quarter Label` (`1997-Q3`) |

No new failure class appeared. Dimension-coverage failures (themes 1, 2, 3, 6) accounted for 4.5 of build 1's 6.5 lost points (exec 9, 10: 2; procurement 2: 1; regional 7: 1; exec 8: 0.5); all four are answered in build 2.

## Caveats

* These four reports are no longer a pure holdout: build 1 recorded their failure themes as backlog inputs, and build-2 work (e.g. session 66, report-driven dimension coverage) targeted those gaps. 100% here shows the gaps closed; it is not an unbiased accuracy estimate. Session 77's benchmark v2 (tuning 93.2%, holdout 91.3%) is the better general measure. A fresh set of reports and personas for build 3 would restore a holdout.
* Exec 4: ground truth `pct_change` is 0.020100 (the SQL multiplies by 100, so Africa grew about 0.02%); Genie's result and text (`0.020100%`) match it. The build-1 report text quoted "2.01%" for the same turn; that build-1 grade was not re-examined here.
* Single run per report; Genie output is not deterministic, so a rerun can differ.
