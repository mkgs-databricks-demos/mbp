---
name: ontology-dashboard
description: Generate and curate the companion AI/BI dashboard of an ontology domain - exactly one .lvdash.json per domain over the SDK metric views, with MEASURE() SQL datasets, target-catalog tokens, dashboard relationships from the domain relationship file, optional BI import seed layout and D7 local metric views. Use in run kit session 08b; never deploys.
---

# Ontology Dashboard (B20)

The companion dashboard is the governed consumer surface next to the Genie Agents. It reads the same UC metric views, so a dashboard KPI and a Genie answer use the same measure definition. Generate it with the SDK; never hand-edit dataset SQL.

## Inputs

* `ontology-metric-views/metric_views/manifest.json` and the metric view YAMLs (registered views only).
* `ontology-metric-views/relationships/<domain>.yml` (B19): the only source of dashboard relationships (D3).
* Optional `docs/context/bi_import/seed.yml` (B31): layout hints only (D9).
* `sdk_config.json` `features.companion_dashboard` (`enabled`, `relationships`) and `features.previews.local_mv_mode` (`off | suggest | apply_extend`, default `suggest`).

## Steps

1. **Build** one file per domain (D2, never per subdomain or per agent):
   `gos-render-dashboards build --metric-views ontology-metric-views/metric_views --relationships ontology-metric-views/relationships/<domain>.yml --out ontology-genie-agents/dashboards [--seed docs/context/bi_import/seed.yml --seed-rename '<json>'] [--local-mv-mode <mode> --local-metric-views <json> --project-dir .]`.
   Python: `dashboard.build(manifest_dir, relationships.load(file), seed, ...)` returns the dict plus skipped relationships; `dashboard.build_dashboard(...)` returns the dict only.
2. **Validate**: `gos-render-dashboards validate <file> --metric-views <dir>` must report 0 errors.
3. **EXPLAIN every dataset** (read-only): `dashboard.dataset_queries(d, {"target_catalog": ..., "target_schema": ...})` gives the SQL; run `EXPLAIN <sql>` on the warehouse. A result starting with `Error occurred during query planning` is a failure even when the statement succeeds.
4. Record skipped relationships and seed decisions in the session summary.

## Rules

* **Datasets:** SQL datasets over SDK metric views only, one view per dataset, no joins or filters. Every measure is `MEASURE(\`Name\`)`; no other aggregate. Dimensions and measures keep their metric view names; aliases are snake_case (`relationships.dashboard_field_alias`).
* **No literal catalog or schema** (MV004 reused). Default style: `${target_catalog}.${target_schema}.<view>`, rendered per target with `gos-render-dashboards render <dashboards dir> --params <json>` into `.rendered/` (gitignored). Alternative `--style unqualified`: plain `<view>`, resolved by the bundle's `dataset_catalog` / `dataset_schema` (B17 C16 / C17). Pick one style per project.
* **Parameters:** a parameterized metric view is read as `view(p => :p)` with a dataset parameter of the same keyword and the YAML default.
* **Relationships:** rendered by `relationships.render_dashboard_model`. A relationship target dataset is grouped exactly by its join field, so `many_to_many` conformed-dimension joins render many-to-one. Multi-field or non-equality joins are skipped and reported; fix them in the relationship file, never in the dashboard.
* **No deploy settings in the file** (D5, D6): no publish, embed credentials, run-as, data access mode, warehouse id or companion Genie keys. Those are per-target bundle variables (session 09 deploys; B21).
* **Seed (D9):** a seed tile maps to an SDK view through `--seed-rename` (seed view -> SDK view) or an identical name. Its page, title, widget type (`bar` / `line`) and position are reused for the first widget of that view; datasets are always regenerated, and the seed's own views are never read.
* **Widgets:** up to two bar charts per dataset, first dimension on x. Multi-dimension datasets only chart additive measures (`SUM` / `COUNT`, not `COUNT(DISTINCT)`), so a widget never re-sums a ratio.

## Local metric views (D7)

* `off`: none. `suggest`: candidates go to `docs/previews/local_metric_views.md` only; the file has none. `apply_extend`: rendered as `local_<name>` datasets and listed in `docs/recommendations/local_mv_backlog.md` for B27.
* Each spec `{name, base, fields, measures}` extends one SDK view: no `source`, `joins` or `filter`; fields are base fields; measures are `dash_`-prefixed, use only `MEASURE()` of base measures, and collide with no UC measure of the domain. A parameterized base view is refused.
* The native local metric view serialization is not verified; the SDK renders the extension as a SQL dataset over the base view. Confirm in the deploy probe before relying on it.

## Unattended rules

* Never deploy, publish or call dashboard APIs; never write a resolved catalog, schema or warehouse id into a committed file.
* A `.lvdash.json` committed in a Git folder becomes a dashboard object; edit it only by regenerating.
* If a dataset fails `EXPLAIN` because a field is not registered yet, build from the registered YAMLs and say so; do not edit metric views here.

## Checklist

- [ ] Exactly one `ontology-genie-agents/dashboards/<domain>.lvdash.json`, datasets for every subdomain.
- [ ] `validate` reports 0 errors; every dataset `EXPLAIN`s.
- [ ] Skipped relationships and seed mapping recorded.
- [ ] Local metric views match `local_mv_mode`.
