# cross_view.yml notes (session 10c, wave 6)

Date checked: 2026-12-19. Rendered target: `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology` (docs/registration/resolved_target.json), warehouse `24087b85239cacac`, read-only statements through the Statement Execution API.

## Design
* 54 questions (`x-001`..`x-054`), all `type:cross_view`, each tagged with two or more `view:` tags (x-050 uses all three views).
* Joins between metric views happen on result sets (CTEs), never on base tables: `Franchise ID` (sales, customer_activity, supplier_coverage), `Franchise Country` (sales, supplier_coverage) and the shared date grains (`Transaction Date/Week/Month/Month Label/Quarter/Quarter Label`, sales and customer_activity).
* Only additive measures are re-aggregated across franchises (revenue, transactions, units, customer revenue, customer transactions). Ratios are recomputed from their additive parts (for example x-005, x-021, x-031). `Active Customers` is never summed across franchises except in x-050, where the column is named `store_customer_count` and the question says "summed by store".
* Tags are fully qualified (`measure:<mv>.<m>`, `dimension:<mv>.<d>`). Free labels: `persona:` (stakeholders in docs/research/01_domain_overview.md), `edge:constant_unit_price` (x-027, x-047: unit price is always 3), `edge:no_supplier_record` (x-030: the top three stores have no supplier record, so supplier columns are NULL).
* Wording was written from the metric view YAML and research docs only; the agent's instructions and sample questions were not read.
* No `tile:` tags: the dashboard counter tiles are single-view KPIs covered by the group files (group_b.yml tags `tile:kpi_bakehouse_retail_sales_sales` and `tile:kpi_bakehouse_retail_sales_supplier_coverage`).

## Data caveats seen while checking
* One month of data (2024-05): month, quarter and year questions return one row.
* 21 of 48 franchises have no supplier record, so supplier-dimension breakdowns include a NULL group unless filtered out (x-004, x-005, x-040, x-043, x-047 keep the NULL group on purpose).

## Statement states (state, rows)

| id | state | rows | id | state | rows | id | state | rows |
|---|---|---|---|---|---|---|---|---|
| x-001 | SUCCEEDED | 2 | x-019 | SUCCEEDED | 21 | x-037 | SUCCEEDED | 1 |
| x-002 | SUCCEEDED | 27 | x-020 | SUCCEEDED | 162 | x-038 | SUCCEEDED | 5 |
| x-003 | SUCCEEDED | 5 | x-021 | SUCCEEDED | 6 | x-039 | SUCCEEDED | 10 |
| x-004 | SUCCEEDED | 7 | x-022 | SUCCEEDED | 27 | x-040 | SUCCEEDED | 21 |
| x-005 | SUCCEEDED | 6 | x-023 | SUCCEEDED | 10 | x-041 | SUCCEEDED | 1 |
| x-006 | SUCCEEDED | 10 | x-024 | SUCCEEDED | 98 | x-042 | SUCCEEDED | 9 |
| x-007 | SUCCEEDED | 5 | x-025 | SUCCEEDED | 9 | x-043 | SUCCEEDED | 21 |
| x-008 | SUCCEEDED | 1 | x-026 | SUCCEEDED | 6 | x-044 | SUCCEEDED | 12 |
| x-009 | SUCCEEDED | 17 | x-027 | SUCCEEDED | 1 | x-045 | SUCCEEDED | 1 |
| x-010 | SUCCEEDED | 3 | x-028 | SUCCEEDED | 3 | x-046 | SUCCEEDED | 27 |
| x-011 | SUCCEEDED | 3 | x-029 | SUCCEEDED | 17 | x-047 | SUCCEEDED | 6 |
| x-012 | SUCCEEDED | 1 | x-030 | SUCCEEDED | 3 | x-048 | SUCCEEDED | 5 |
| x-013 | SUCCEEDED | 1 | x-031 | SUCCEEDED | 12 | x-049 | SUCCEEDED | 1 |
| x-014 | SUCCEEDED | 1 | x-032 | SUCCEEDED | 2 | x-050 | SUCCEEDED | 9 |
| x-015 | SUCCEEDED | 9 | x-033 | SUCCEEDED | 5 | x-051 | SUCCEEDED | 3 |
| x-016 | SUCCEEDED | 9 | x-034 | SUCCEEDED | 1 | x-052 | SUCCEEDED | 27 |
| x-017 | SUCCEEDED | 9 | x-035 | SUCCEEDED | 1 | x-053 | SUCCEEDED | 6 |
| x-018 | SUCCEEDED | 1 | x-036 | SUCCEEDED | 1 | x-054 | SUCCEEDED | 1 |

## benchmark.coverage
* This file alone: 54 questions, cross-view 100%, every measure and dimension of the three views tagged; the only problems are the set-level ones (fewer than 100 questions, single-view types unused), which the sibling group files fill.
* Whole folder (`group_a.yml`, `group_b.yml`, `cross_view.yml`, `followups.yml`) with SDK 0.2.1 CLI `python -m genie_ontology_modeled_knowledge_sdk.benchmark coverage docs/tuning/benchmark ontology-metric-views/metric_views/bakehouse_retail_sales`: exit 0, `coverage: ok`; 134 questions, cross-view 54 (40.3%), per view customer_activity 48 / sales 83 / supplier_coverage 58, all eight single-turn types used, follow-up chains 8 (24 turns, outside the totals). The sibling files were read as they were at check time.
