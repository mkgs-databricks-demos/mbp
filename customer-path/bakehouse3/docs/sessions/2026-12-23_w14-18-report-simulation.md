# Session 18 — Wave 14: Report Simulation (2026-12-23)

* **Session:** 18, wave 14, run 780404945425020
* **Plan:** `docs/plans/plans/13_report_simulation.md` (mode: edit, allow_execute: true)
* **Status:** pass

## Summary

Ran the independent report simulation against the SDK's own Genie agent (`01f1fd09fe151831b3c5692dc3371949`, Chat mode). Four persona-based reports (Executive, Field Consultant, Finance/Ops/Franchisee, Marketing) with 9 turns each = 36 total turns, all graded against pre-registered ground-truth SQL over the `samples.bakehouse.*` source tables.

**Overall score: 36/36 (100.0%).** All four reports scored 100%. KPI agreement: 100.0% (3/3 tiles, target 95%).

No `docs/tuning/**` file and no agent instructions were read.

## What was done

1. **Personas** (`docs/evaluation/personas.md`): 4 personas (executive, field consultant, finance/ops/franchisee, marketing) with 9 turns each. Each uses a time grain (2024-Q2 or 2024-05), a geography slice (franchise or customer country/city), and a party slice (franchise size, product, payment method, gender). Each includes a KPI follow-up that changes basis. Cross-view turns are marked.

2. **Ground-truth SQL** (4 files under `docs/evaluation/ground_truth/`): Written before any Genie conversation (timestamps 08:42:55Z to 08:44:05Z). All 36 statements ran SUCCEEDED on warehouse `24087b85239cacac` over `samples.bakehouse.*` only.

3. **Genie conversations** (4, run in parallel 08:45:36Z to 08:48:24Z): Each report asked as one conversation. Conversations:
   * A (Executive): `01f1fead39011ad9a74296bd55f4134f`
   * B (Field Consultant): `01f1fead3906193cb4c348517c67f782`
   * C (Finance/Ops): `01f1fead3907188692481621ba6785f3`
   * D (Marketing): `01f1fead3907191eba8b0a7be14d28a3`

4. **KPI agreement** (`docs/evaluation/kpi_questions.yml`): 3 questions for 3 KPI tiles on dashboard `01f1fd0deb251ffa99619cd986bcca00`. Rate: 100.0% (0 mismatches). Run via `benchmark.kpi_agreement` from SDK 0.2.3.

5. **Results** (`docs/evaluation/report_simulation_results.md`): Per-turn grades, KPI agreement section, failure themes table (empty), and assumptions.

## Grading notes

* **Fraction vs percentage**: The agent's metric views express shares as fractions (0.317) while the ground-truth SQL computes them as percentages (31.7%). These are treated as matching after scaling (turns A4, B5, C1, C2, D4).
* **Extra identifying columns**: The agent sometimes returns franchise_id and name alongside the asked metric. These are ignored during grading; only the semantic value columns are compared.
* **D6 tie avoidance**: Changed from "top 5" to "top 4" to avoid a tie at position 5 (franchises 3000014 and 3000000 both have 72 unique customers).

## Files created

| File | Description |
| --- | --- |
| `docs/evaluation/personas.md` | 4 personas, 36 turns |
| `docs/evaluation/ground_truth/report_A_executive.sql` | 9 ground-truth statements |
| `docs/evaluation/ground_truth/report_B_field_consultant.sql` | 9 ground-truth statements |
| `docs/evaluation/ground_truth/report_C_finance_ops_franchisee.sql` | 9 ground-truth statements |
| `docs/evaluation/ground_truth/report_D_marketing.sql` | 9 ground-truth statements |
| `docs/evaluation/kpi_questions.yml` | 3 KPI agreement questions |
| `docs/evaluation/report_simulation_results.md` | Full results with per-turn grades |
| `docs/sessions/2026-12-23_w14-18-report-simulation.md` | This summary |

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| report_simulation | pass | 36/36 turns pass (100.0%) across 4 reports of 9 turns each |
| ground_truth | pass | 36/36 statements SUCCEEDED; files written before conversations (08:42-08:44 < 08:45) |
| kpi_agreement | pass | 100.0% (3/3 tiles match, target 95%, 0 mismatches) |
