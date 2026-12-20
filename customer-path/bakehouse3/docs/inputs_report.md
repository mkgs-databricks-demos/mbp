# Inputs report

<!-- previews:start -->
## Preview features

Probed 2026-12-20T23:08:39+00:00. A failed probe is a warning, never a failure: `apply` drops to `suggest` (D4). Details: `docs/previews/capabilities.json`.

| Feature | Requested | Mode | Probe | Note |
|---|---|---|---|---|
| `mv_relationships` | apply | suggest | unknown | mv_relationships: apply requested but the capability probe is unknown: DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0; using suggest |
| `query_time_joins` | apply | apply | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) |
| `wikis` | apply | apply | enabled | wikis API answers (no wiki on the probe table yet) |
| `pages_publish` | apply | apply | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) |
| `domain_creation` | apply | suggest | unknown | domain_creation: apply requested but the capability probe is unknown: no probe: B17 did not check domain creation; using suggest |
| `subagents_mode` | suggest | suggest | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) |

Companion dashboard (GA): enabled = true, relationships = true, publish = false

Owner requests (normal priority):

* enable the mv_relationships preview (or grant the rights its probe needs), then re-run previews.check_previews; until then the feature runs in suggest
* enable the domain_creation preview (or grant the rights its probe needs), then re-run previews.check_previews; until then the feature runs in suggest
<!-- previews:end -->
