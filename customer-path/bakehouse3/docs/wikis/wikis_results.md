# UC Wikis Results — bakehouse_retail_sales

Session 07b (wave 4), build run 491469137478902, 2026-12-21. SDK `genie_ontology_modeled_knowledge_sdk` 0.2.3 (installed wheel).

## Effective mode

* Requested: `apply` (`sdk_config.json` `features.previews.wikis`).
* Probe: `enabled` (`docs/previews/capabilities.json` `probes.wikis`: wikis API answers, 404 NOT_FOUND on the probe table).
* Effective: **apply**. Published: no (`publish=False`; no publish approval).
* Metric view target: `<catalog>.<schema>` from `docs/registration/resolved_target.json` (dev target, development-mode schema prefix).

## Lint

`lint_drafts` over all 7 drafts: **0 findings**. A second `lint_sensitive` over the written files in `docs/previews/wikis/` also found 0. No object was blocked for sensitive data.

## Objects

| Full name | Kind | Action | State | Reason |
| --- | --- | --- | --- | --- |
| `<catalog>.<schema>.mv_bakehouse_retail_sales_customer_activity` | metric view | created | DRAFT | |
| `<catalog>.<schema>.mv_bakehouse_retail_sales_sales` | metric view | created | DRAFT | |
| `<catalog>.<schema>.mv_bakehouse_retail_sales_supplier_coverage` | metric view | created | DRAFT | |
| `samples.bakehouse.sales_customers` | source table | skipped | | no MANAGE or ownership on the table, schema or catalog |
| `samples.bakehouse.sales_franchises` | source table | skipped | | no MANAGE or ownership on the table, schema or catalog |
| `samples.bakehouse.sales_suppliers` | source table | skipped | | no MANAGE or ownership on the table, schema or catalog |
| `samples.bakehouse.sales_transactions` | source table | skipped | | no MANAGE or ownership on the table, schema or catalog |

Runs: dry run (`would_create` x3, 0 changes), live run (3 changes: 3 created), second live run (**0 changes**, 3 unchanged). Verified independently with `GET /api/2.0/knowledge/tables/<full_name>/page`: all 3 metric view wikis exist with state `DRAFT`.

## Warnings

* Source table wikis were skipped: `samples` is a shared, read-only sample catalog. The drafts are in `docs/previews/wikis/` for the owner to use.
* `wikis_mode(cfg, capabilities)` gives `suggest` when it is passed the whole `capabilities.json` file (its probes show as `unknown`), and `apply` when it is passed `capabilities["probes"]`. This session used the probes. That matches `capabilities.json` `modes.wikis` = `apply`.
* `CREATE OR REPLACE VIEW` drops a metric view's wiki. After each later registration run (tuning waves), re-apply the wikis from these drafts.

## Owner requests

* (normal) To add wikis on the source tables: grant the run identity MANAGE (or ownership) on `samples.bakehouse.sales_customers`, `sales_franchises`, `sales_suppliers` and `sales_transactions`. On the shared `samples` catalog this is usually not possible, so accepting the skip is the expected outcome.
* (normal) Publishing the 3 DRAFT metric view wikis needs a separate publish approval.
