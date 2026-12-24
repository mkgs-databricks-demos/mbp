# L200-L — Preview Gating and Recommendations

Matthew Giglia | Field Engineering
Version: 0.2 | Date: 2026-12-24 | Status: Shipped in build 2 (SDK 0.2.x)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 0 (probe), every preview wave (mode resolution), Wave 8.5 (recommendations, run kit wave 15 / session 19)
**Request:** [B18, B27](../plans/build-2/REQUESTS.md#modeled-knowledge-feature-set-b17-b29); decisions D4, D7, D8
**Research:** [B17 platform checks C9-C15, C21](../research/platform-pattern-checks.md)

## Scope

One mechanism decides, per workspace and per feature, whether a preview feature is off, suggested or applied, and one wave turns every suggestion into a reviewable recommendation.

> See [Diagram 06 — Feature Tiers and Flags](../diagrams/mermaid/06_feature_tiers_and_flags.md)

### Settings (`sdk_config.json`)

| Key | Values | Default |
|---|---|---|
| `features.companion_dashboard` | `enabled`, `relationships`, `publish` | `{enabled: true, relationships: true, publish: false}` (`config.COMPANION_DASHBOARD_DEFAULTS`) |
| `features.previews.default_mode` and each feature (`mv_relationships`, `query_time_joins`, `wikis`, `pages_publish`, `domain_creation`, `subagents_mode`) | `off \| suggest \| apply` (`PREVIEW_MODES`) | `suggest` (`DEFAULT_PREVIEW_MODE`, D4: never off by default) |
| `features.previews.local_mv_mode` | `off \| suggest \| apply_extend` (`LOCAL_MV_MODES`) | `suggest`; `regulated_domain: true` defaults it to `off` |

The old `pages_status` input is an alias: `PUBLISHED` -> `pages_publish: apply`, `DRAFT` -> `suggest`.

### Probe and resolution

* `previews.check_previews(ws, cfg)` runs at setup: `probe_warehouse_version` (DBSQL 2026.47+ or DBR 19+, C9), `probe_mv_relationships` (scratch DDL, only with `allow_ddl=True`), `probe_wikis`, `probe_manage_pages`, `preflight_subagents`. Each returns `enabled | disabled | unknown` (`config.PROBE_STATUSES`).
* `config.resolve_modes(cfg, capabilities)` gives the effective mode: `apply` only when the probe is `enabled`; otherwise `suggest` with a warning and an owner request. The build never fails on a preview.
* Results go to `docs/previews/capabilities.json` and a section of `docs/inputs_report.md` (`render_inputs_report_section`).
* Every feature re-checks at use: a real API refusal at apply time (wikis non-404 error, Pages publish 403) also drops to `suggest`.

### Suggest outputs (`docs/previews/`)

| Feature | File |
|---|---|
| UC relationships | `mv_relationships.md` |
| Query-time joins | `query_time_joins.md` |
| Wikis | `wikis/<object>.md` |
| Pages publish | `pages_publish.md` (also written in `apply`) |
| Local metric views | `local_metric_views.md`; backlog `docs/recommendations/local_mv_backlog.md` |
| Domain creation | none: B29 planned `domains.md`, but no SDK 0.2.x module or run kit plan writes it; the mode is resolved and reported in `RECOMMENDATIONS.md` only |
| Sub-agent routers | `subagents.md` |
| BI import | `bi_import.md` (import instructions when no import output exists) |

### Recommendations wave (8.5)

Run kit session 19 consolidates the folder into `docs/previews/RECOMMENDATIONS.md` (requested mode, effective mode, probe result, what `apply` needs, owner actions, local metric view counts) and `docs/previews/README.md` (one line per file), raises one owner request per human action, completes the local metric view backlog, and replaces the body of the `## Preview features` section of the project `PROJECT_MEMORY.md`. Gate check `preview_report`; a downgrade is never a failure.

### Shipped vs decided

* **Sub-agents cannot reach `apply`.** B17 C21-C23 could not be checked (preview unavailable), so `subagents.ATTACH_PATH_VERIFIED = False` and `apply` always resolves to `suggest` with a manual attach checklist ([L200-M](L200-M-genie-subagent-router.md)).
* **Relationship probe needs approval.** Without `allow_ddl=True` `mv_relationships` is `unknown` and stays `suggest`.
* **MANAGE on the schema** is not probed at setup; wikis check it per object ([L200-K](L200-K-uc-wikis.md)).
* **TPC-H dogfood** requested `suggest` everywhere, so no feature was downgraded; `RECOMMENDATIONS.md` lists 7 owner actions and the local metric view backlog is empty ([session 79](../sessions/2026-12-18_w2-16-79-tpch-preview-recommendations.md)). The `PROJECT_MEMORY.md` edit was raised as an owner request in that dogfood run.

## Dependencies

* Setup (`setup_project`, [L200-A](L200-A-input-validation.md)) for the probe
* Every preview feature's writer ([L200-I](L200-I-companion-dashboard.md) to [L200-M](L200-M-genie-subagent-router.md))

## Open Questions

1. Feature-disabled error codes for wikis and Pages publish were not observed (C13, C15); any non-404 / 403 is treated as disabled.
2. A per-workspace probe result can go stale when a preview is enabled later; re-run setup to refresh `capabilities.json`.

## Testing Strategy

| Test | Level | Check |
|---|---|---|
| Mode resolution | Unit | every (requested, probe) pair; `apply` + `unknown` -> `suggest` |
| Config validation | Unit | `validate_config` rejects unknown modes; alias mapping |
| Probe | Integration | statuses written to `capabilities.json` |
| Gate `preview_report` | Run kit 19 | both files exist; every downgraded feature listed |

## Deployment

No bundle resource. The probe runs in the setup notebook, the writers in their run kit sessions, the recommendations in run kit session 19.
