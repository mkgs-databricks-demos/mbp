# L200-I — Companion AI/BI Dashboard

Matthew Giglia | Field Engineering
Version: 0.2 | Date: 2026-12-24 | Status: Shipped in build 2 (SDK 0.2.x)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 7.5 (curated in run kit session 08b, deployed with the agents in session 09)
**Request:** [B20, B21, B22, B28](../plans/build-2/REQUESTS.md#modeled-knowledge-feature-set-b17-b29); decisions D1, D2, D5, D6
**Research:** [B17 platform checks C16, C17](../research/platform-pattern-checks.md)

## Scope

GA standard tier: on by default, turned off only by `features.companion_dashboard.enabled: false`. One AI/BI dashboard per domain (D2) over the registered metric views, built from the same YAMLs the agents use, so dashboard and Genie answer the same KPI the same way.

### What is built

| Item | Shipped behavior |
|---|---|
| Source file | `ontology-genie-agents/dashboards/<domain>.lvdash.json`, tokenized with `${target_catalog}.${target_schema}.` (`dashboard.TOKEN_PREFIX`) |
| Builder | `dashboard.build_dashboard` / `gos-render-dashboards build --metric-views ... --relationships ...` reads the metric view YAMLs and `relationships/<domain>.yml` |
| Datasets | SQL datasets that query each metric view with `MEASURE()`; default 4 measures per dataset (`DEFAULT_MAX_MEASURES`) |
| Widgets | KPI counter tiles (`kpi_widget_name`, tagged `tile:<widget name>` for KPI agreement) on the `kpi_overview` page, and up to 2 bar or line charts per dataset (`WIDGETS_PER_DATASET`) |
| Relationships | Dashboard relationships rendered from the shared relationship file (`relationships.render_dashboard_model`, `features.companion_dashboard.relationships`); see [L200-J](L200-J-relationships-and-query-time-joins.md) |
| Rendering | `gos-render-dashboards render dashboards --params ../docs/registration/resolved_target.json` writes the gitignored `.rendered/<domain>.lvdash.json` with real names; no token may remain |
| Validation | `dashboard.validate_dashboard` at curation; `docs/dashboards/dashboard_probe.md` after deploy (TPC-H example) |
| Local metric views | Optional, `local_mv_mode` ([L200-L](L200-L-preview-gating-and-recommendations.md)); `local_` / `dash_` prefixes, `validate_local_metric_view`; in `apply_extend` `write_local_mv_notes` writes `docs/recommendations/local_mv_backlog.md`, otherwise `docs/previews/local_metric_views.md` |

### Bundle resource (D1: DAB 2, no third bundle)

`templates/ontology-genie-agents/resources/dashboards.yml` starts with an empty `dashboards` map so a fresh scaffold validates (B34). Session 08b adds one entry per domain (shape from `dashboard.bundle_resource`): `display_name`, `file_path: ../.rendered/<domain>.lvdash.json`, `warehouse_id`, `dataset_catalog`, `dataset_schema`, `embed_credentials: ${var.dashboard_data_access.embed_credentials}`, `permissions: ${var.dashboard_permissions}`, and the `sync.exclude` of `../**/*.lvdash.json` so file sync does not create a second dashboard object (C17).

### Shipped vs decided

* **Publish (D5 revised).** D5 first planned a draft-only default with `dashboard_publish`. B17 C16 showed a bundle deploy always publishes, so there is no publish setting; access is controlled by `dashboard_data_access` (object variable, `viewer` = `embed_credentials: false` default, `owner` = `true`) and `dashboard_permissions`, with `dashboard_run_as` for promoted targets. A nested-variable form failed strict validate, so the object form shipped, guarded by `check_dashboard_data_access`.
* **Sync exclude.** Not in the scaffold template because strict validate rejects a pattern that matches nothing; curation adds it with the first dashboard file.
* **Companion Genie (D6).** The Genie space a published dashboard can create is ignored; the SDK's own agents are the Genie surface.

## Dependencies

* Registered metric views (Wave 5) and `relationships/<domain>.yml` (Wave 4, [L200-E](L200-E-metric-view-synthesizer.md))
* `docs/registration/resolved_target.json` for rendering
* DAB 2 deploy (Wave 7, [L200-G](L200-G-genie-agent-curator.md))

## Open Questions

1. Minimum grants for a viewer when `embed_credentials: false` were not proven by B17 C16 (only deployer and admins CAN_MANAGE were observed).
2. Serialization of local metric views inside `.lvdash.json` is unverified (session 62); `local_mv_mode` stays `suggest` by default.
3. Dashboards written into a Git folder become dashboard objects and fail on unqualified names (C17); the SDK writes source files with tokens and deploys only the rendered copy.

## Testing Strategy

| Test | Level | Check |
|---|---|---|
| Build and validate | Unit | `validate_dashboard` 0 errors; rebuild byte-identical to the committed file |
| Render | Unit | no `${...}` tokens left in `.rendered/` |
| Gate `dashboard_file` | Run kit 08b | dashboard file exists and validates |
| Gate `dashboard_probe` | Run kit 09 | dashboard ACTIVE and published; every dataset executes (`EXPLAIN` / run on the bundle warehouse) |
| Gate `kpi_agreement` | Run kit 10c / 18 | each KPI tile value equals the Genie answer within tolerance |

TPC-H: 14 datasets, 4 pages, 7 counter tiles; 7 of 7 tiles agree with Genie ([session 77](../sessions/2026-12-18_w2-15-77-tpch-evaluation-v2-run2.md)).

## Deployment

Deployed by `databricks bundle deploy -t <target>` of DAB 2 together with the agents ([session 74](../sessions/2026-12-18_w2-13-74-tpch-agents-dashboard-deploy.md), [session 68](../sessions/2026-12-18_w2-8-68-dashboard-deploy-wiring.md)). In dev mode the name is prefixed `[dev <user>]`. See [Diagram 03](../diagrams/mermaid/03_two_dab_deployment.md).
