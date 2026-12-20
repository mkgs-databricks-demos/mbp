# Local metric view backlog (bakehouse_retail_sales)

Created by session 19 (wave 15, run 557758343291315, 2026-12-20) from the run kit template `templates/run/recommendations/local_mv_backlog.md` (B27, D7). A local metric view extends exactly one SDK metric view: it adds fields and measures only, never sources, joins or filters. Promotion means adding the measure or dimension to the UC metric view YAML (MV-first) and then removing the local metric view from the dashboard.

`local_mv_mode`: requested `suggest`, effective `suggest` (source `default`, probe `not_required`: GA, opt-in; not probe-gated (D7)). Resolved with `config.resolve_modes(sdk_config.json, docs/previews/capabilities.json probes)`, SDK 0.2.2.

## Local metric views in the dashboard (`apply_extend`)

None. `local_mv_mode` is `suggest`, not `apply_extend`, and the deployed dashboard file `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` has 6 datasets, none named `local_<name>`: `ds_bakehouse_retail_sales_customer_activity`, `ds_bakehouse_retail_sales_sales`, `ds_bakehouse_retail_sales_supplier_coverage` and their three `_kpi` counterparts, all on the SDK metric views. Session 08b wrote no backlog rows.

| Local metric view | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| none | | | | | | |

## Suggest candidates (`suggest`)

None. Session 08b received no local metric view specs, so `docs/previews/local_metric_views.md` was not written (`docs/sessions/2026-12-19_w4-08b-companion-dashboard-sdk-0.2.1.md`).

| Candidate | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| none | | | | | | |

No rows, so no promotion owner requests. Session 19 created no local metric view.
