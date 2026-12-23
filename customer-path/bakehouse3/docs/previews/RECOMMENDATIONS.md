# Preview recommendations: bakehouse_retail_sales

Written by session 19 (wave 15, build run 780404945425020, 2026-12-23). Modes resolved with `genie_ontology_modeled_knowledge_sdk.config.resolve_modes(sdk_config.json, capabilities.json["probes"])` (SDK 0.2.3, installed wheel), over the probes `previews.check_previews` wrote to `docs/previews/capabilities.json` (generated 2026-12-21T05:34:39Z). The result equals `capabilities.json` `modes` for every feature. No feature was re-probed.

SDK version note (owner, 2026-12-23): 0.2.3 is the version this child pins (`sdk_config.json` `sdk_version`), and the session summaries that name a version record that wheel (sessions 18 and 19 included). Session 17 (tuning iterations 6 and 7) ran SDK 0.2.5 from the SDK checkout, so `docs/tuning/tuning_summary.md` reports 0.2.5. The owner checked that these modes do not depend on the version: `config.resolve_modes` has identical source in the 0.2.3 wheel and in 0.2.5, and 0.2.5 over the same `capabilities.json` probes gives the same mode for all 7 features.

Note: passing the whole `capabilities.json` object (instead of its `probes`) makes `resolve_modes` report every probe as `unknown` and drop every `apply` to `suggest`. This report uses the probes, as session 07b did (`docs/wikis/wikis_results.md`).

## Feature modes

| Feature | Requested | Effective | Probe | Detail | Preview file |
|---|---|---|---|---|---|
| `mv_relationships` | apply | apply | enabled | added and dropped a relationship on scratch metric views | `docs/previews/mv_relationships.md` |
| `query_time_joins` | apply | apply | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) | `docs/previews/query_time_joins.md` |
| `wikis` | apply | apply | enabled | wikis API answers (no wiki on the probe table yet) | `docs/previews/wikis/` (7 drafts); results in `docs/wikis/wikis_results.md` |
| `pages_publish` | apply | apply | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) | `docs/previews/pages_publish.md` |
| `domain_creation` | apply | **suggest** | unknown | no probe: B17 did not check domain creation | none (proposal in `docs/research/05_domain_subdomain_proposal.md`) |
| `subagents_mode` | suggest | suggest | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) | none (single agent; session 08c wrote no `subagents.md`) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) | none (no `local_metric_views.md`); backlog `docs/recommendations/local_mv_backlog.md` |

Other preview inputs: `bi_import` has no inputs (`docs/context/00_source_inventory.md`: no `bi_import_dirs`, so no `docs/previews/bi_import.md`). `regulated_domain` is not set (false). `cross_domain_agents` is not set, so the cross-domain router (wave 16) is not triggered.

State checked read-only in this session (2026-12-23):

* `mv_relationships`: `hls_fde_dev.information_schema.table_constraints` (RELATIONSHIP) for the dev schema holds exactly `customer_activity_to_supplier_coverage_on_franchise` and `sales_to_supplier_coverage_on_franchise`, each on its `from` view. The registration job re-applies them after every registration run.
* `wikis`: `GET /api/2.0/knowledge/tables/<view>/page` returns "No page found" for all 3 metric views. The tuning waves re-registered the views with `CREATE OR REPLACE VIEW`, which drops their wikis (warning in `docs/wikis/wikis_results.md`). See owner action 2.

## Downgraded features

| Feature | Requested | Effective | Probe result | What to enable |
|---|---|---|---|---|
| `domain_creation` | apply | suggest | `unknown`: no probe: B17 did not check domain creation | Add or run a domain creation probe (or confirm the run identity may create Discover domains, e.g. account-level `MANAGE DISCOVER`), re-run `previews.check_previews`, then re-run with `domain_creation: apply`. Owner request R1. |

A downgrade is never a session or gate failure.

## Owner actions

1. **Decide on the proposed domain and subdomains.** `docs/research/05_domain_subdomain_proposal.md` proposes domain `bakehouse_retail_sales` with subdomains `sales`, `customer` and `supply`; "Create the domain and subdomains in UC (opt-in)" is still unchecked. The pages already sit in the existing domain `sdk_config.json` `pages_domain_id`. Create the subdomains by hand (domain_creation is in suggest) or keep the existing domain. Source: `docs/research/05_domain_subdomain_proposal.md`, `capabilities.json`. Owner request R2.
2. **Re-apply the 3 metric view wikis.** They were created as DRAFT in build run 457528214461507 and are now gone (checked 2026-12-23) because later registration runs replaced the views. Re-run session 07b (or `wikis` apply) from the unchanged drafts in `docs/previews/wikis/` after the last registration run. Source: `docs/wikis/wikis_results.md`. Owner request R3.
3. **Approve publishing the metric view wikis.** The SDK writes them as DRAFT (`publish=False`); publishing needs a separate approval. Source: `docs/wikis/wikis_results.md`. Owner request R4.
4. **Source table wikis.** The 4 `samples.bakehouse.*` drafts were skipped (no MANAGE or ownership on the shared `samples` catalog). Grant MANAGE on the tables, or accept the skip (expected). Source: `docs/wikis/wikis_results.md`, `docs/previews/wikis/samples.bakehouse.*.md`. Owner request R5.
5. **Certify the published glossary pages (curator).** All 24 pages are PUBLISHED; nothing is left to publish. Certification is a curator step the SDK never applies. Source: `docs/previews/pages_publish.md`, `docs/pages/pages_results.md`. Owner request R6.

No action for: `mv_relationships` (applied and verified), `query_time_joins` (examples in the agent), `subagents_mode` (single agent, no router; no sub-agent to attach and no CAN VIEW grant needed), BI import (no inputs), local metric views (no backlog rows, no candidates).

Owner requests outside the previews (raised by session 17, not repeated here): accept the tuning curve in `docs/tuning/owner_acceptance.md`, and close the Customer Gender coverage gap under a new benchmark version (`docs/sessions/2026-12-23_w13-17-tuning-iteration-6.md`).

## Local metric views

0 backlog rows (no local metric view in `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json`) and 0 suggest candidates. See [local_mv_backlog.md](../recommendations/local_mv_backlog.md).
