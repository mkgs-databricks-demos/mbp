# Local metric view backlog (bakehouse_retail_sales)

Created by session 19 (wave 15, build run 780404945425020, 2026-12-23) from the run kit template `templates/run/recommendations/local_mv_backlog.md` (B27, D7). A local metric view extends exactly one SDK metric view: it adds fields and measures only, never sources, joins or filters. Promotion means adding the measure or dimension to the UC metric view YAML (MV-first) and then removing the local metric view from the dashboard.

`local_mv_mode`: requested `suggest`, effective `suggest` (source `default`, probe `not_required`: GA, opt-in; not probe-gated (D7)). Resolved with `config.resolve_modes(sdk_config.json, docs/previews/capabilities.json probes)`, SDK 0.2.3 (installed wheel).

## Local metric views in the dashboard (`apply_extend`)

None. `local_mv_mode` is `suggest`, not `apply_extend`, and the deployed dashboard file `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` has 6 datasets, none named `local_<name>` (and the string `local_` does not occur in the file): `ds_bakehouse_retail_sales_customer_activity`, `ds_bakehouse_retail_sales_sales`, `ds_bakehouse_retail_sales_supplier_coverage` and their three `_kpi` counterparts, all on the SDK metric views. Session 08b wrote no backlog rows (`docs/sessions/2026-12-21_w4-08b-companion-dashboard-revalidate.md`).

| Local metric view | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| none | | | | | | |

## Suggest candidates (`suggest`)

None. Session 08b produced no local metric view candidates, so `docs/previews/local_metric_views.md` was not written.

| Candidate | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| none | | | | | | |

No rows, so no promotion owner requests. Session 19 created no local metric view.
