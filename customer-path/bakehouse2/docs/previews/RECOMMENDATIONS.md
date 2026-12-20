# Preview recommendations (bakehouse_retail_sales)

Written by session 19 (wave 15, run 557758343291315, 2026-12-20). Modes come from `genie_ontology_modeled_knowledge_sdk.config.resolve_modes(sdk_config.json, capabilities.probes)` (SDK 0.2.2) over the probes in `docs/previews/capabilities.json` (generated 2026-12-19T08:12:31Z). Nothing was re-probed. Every one of the six preview features resolves to `off` (owner override in `sdk_config.json` `features.previews`); `local_mv_mode` resolves to `suggest` and produced no candidates.

## Feature modes

| Feature | Requested | Effective | Source | Probe status | Probe detail | Preview file |
|---|---|---|---|---|---|---|
| `mv_relationships` | off | off | override | unknown | DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0 | `docs/previews/mv_relationships.md` |
| `query_time_joins` | off | off | override | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) | none |
| `wikis` | off | off | override | enabled | wikis API answers (no wiki on the probe table yet) | none (`docs/wikis/wikis_results.md` records the skip) |
| `pages_publish` | off | off | override | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) | none (`docs/pages/pages_results.md` records the DRAFT pages) |
| `domain_creation` | off | off | override | unknown | no probe: B17 did not check domain creation | none (`docs/domain_manifest.yml` is the proposal) |
| `subagents_mode` | off | off | override | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) | none |
| `local_mv_mode` | suggest | suggest | default | not_required | GA, opt-in; not probe-gated (D7) | none (`docs/recommendations/local_mv_backlog.md`) |

`resolve_modes` returned no warnings and no requests.

## Downgraded features

none. No feature requested `apply`, so no feature dropped from `apply` to `suggest`.

## Owner actions

1. **Publish or keep the DRAFT UC Pages.** Session 07 upserted 22 pages as DRAFT into Pages domain `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`; `pages_publish` is `off`, so none were published or certified. Review and publish them by hand, or set `pages_publish` to `apply` (probe `enabled`) and re-run session 07. Source: `docs/pages/pages_results.md`. Owner request: `docs/pages/pages_results.md` in session 19's status file.
2. **Create the proposed domain and subdomains (opt-in).** `docs/domain_manifest.yml` proposes domain `bakehouse_retail_sales` with subdomains `customer`, `sales` and `supply`, all served by `bakehouse_retail_sales_agent`. `domain_creation` is `off` and unprobed. Create them by hand or enable the feature after a probe. Source: `docs/domain_manifest.yml` (session 08). Owner request: `docs/domain_manifest.yml`.
3. **Decide on metric view relationships.** `ontology-metric-views/relationships/bakehouse_retail_sales.yml` declares 2 relationships (`sales_to_supplier_coverage_by_franchise`, `customer_activity_to_supplier_coverage_by_franchise`) that were not created. To enable: re-run `check_previews(allow_ddl=True)`, set `mv_relationships` to `suggest` or `apply` (apply needs the preview enabled and DBR 19+ or a SQL warehouse), then re-run session 06. Source: `docs/previews/mv_relationships.md`. Owner request: `docs/previews/mv_relationships.md`.
4. **Fix the `query_time_joins.md` ownership gap.** Plan 08 task 4b lists `docs/previews/query_time_joins.md`, but the manifest `owned_paths` of session 08 do not, so the file was never written (mode `off`, so it would hold no examples). Add it to a session's `owned_paths` before turning `query_time_joins` on. Source: `docs/sessions/2026-12-19_w4-08-agent-curation.md` (session 08 request). Owner request: `docs/previews/query_time_joins.md`.

Not owner actions here: sub-agents (mode `off`, one agent, no router; `docs/sessions/2026-12-19_w4b-08c-router-curation.md`), wiki lint (wikis `off`, no drafts or lint findings; `docs/wikis/wikis_results.md`), BI import (`docs/context/bi_import/` does not exist), local metric view promotion (no rows). Earlier non-preview requests (UC skill loading by UC id, benchmark expectations, follow-up chain token rendering) stay with the sessions that raised them and are not repeated here.

## Local metric views

0 backlog rows (dashboard local metric views) and 0 suggest candidates. See [local_mv_backlog.md](../recommendations/local_mv_backlog.md).
