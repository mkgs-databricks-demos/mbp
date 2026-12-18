# Local metric view backlog: tpch_supply_chain

From the run kit template `templates/run/recommendations/local_mv_backlog.md` (B27, D7), filled by session 79 (build 2, wave 2-16). A local metric view extends exactly one SDK metric view: it adds fields and measures only, never sources, joins or filters. Promotion means adding the measure or dimension to the UC metric view YAML (MV-first) and then removing the local metric view from the dashboard.

Status: `local_mv_mode` is `suggest` (requested `suggest`, not probe-gated). The dashboard file `ontology-genie-agents/dashboards/tpch_supply_chain.lvdash.json` has 7 datasets, all SDK metric views (`ds_tpch_supply_chain_*`), and the deployed dashboard has no `local_` dataset or `dash_` measure. There is no `docs/previews/local_metric_views.md`. Both tables are empty: 0 rows, 0 owner requests.

## Local metric views in the dashboard (`apply_extend`)

One row per local metric view in `ontology-genie-agents/dashboards/tpch_supply_chain.lvdash.json` (dataset `local_<name>`, measures prefixed `dash_`). The `preview_report` check fails on a local metric view with no row.

| Local metric view | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|

## Suggest candidates (`suggest`)

One row per candidate in `docs/previews/local_metric_views.md`. Nothing is in the dashboard file.

| Candidate | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
