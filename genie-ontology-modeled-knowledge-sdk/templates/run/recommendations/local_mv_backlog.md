# Local metric view backlog

Template for `docs/recommendations/local_mv_backlog.md` (B27, D7). Session 08b writes the first four columns in `local_mv_mode: apply_extend` (`dashboard.write_local_mv_notes`); session 19 fills the rest, adds the suggest candidates and raises one owner request per row. A local metric view extends exactly one SDK metric view: it adds fields and measures only, never sources, joins or filters. Promotion means adding the measure or dimension to the UC metric view YAML (MV-first) and then removing the local metric view from the dashboard.

## Local metric views in the dashboard (`apply_extend`)

One row per local metric view in `ontology-genie-agents/dashboards/<domain>.lvdash.json` (dataset `local_<name>`, measures prefixed `dash_`). The `preview_report` check fails on a local metric view with no row.

| Local metric view | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| `<name>` | `<base metric view>` | `<field>, <field>` | `<measure>` = `<expression>` | `<reason, e.g. a ratio used by one tile>` | `ontology-metric-views/metric_views/<domain>/<file>.yml`: add measure `<Measure Name>` | `promote` or `keep dashboard-only` |

## Suggest candidates (`suggest`)

One row per candidate in `docs/previews/local_metric_views.md`. Nothing is in the dashboard file.

| Candidate | Base metric view | Fields | Measures | Why dashboard-only | Promotion target (UC metric view YAML) | Owner request |
|---|---|---|---|---|---|---|
| `<name>` | `<base metric view>` | `<field>, <field>` | `<measure>` = `<expression>` | `<reason>` | `ontology-metric-views/metric_views/<domain>/<file>.yml`: add measure `<Measure Name>` | `promote` or `drop` |
