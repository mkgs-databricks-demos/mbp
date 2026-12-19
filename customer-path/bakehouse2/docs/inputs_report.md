# Inputs report

<!-- previews:start -->
## Preview features

Probed 2026-12-19T08:12:31+00:00. A failed probe is a warning, never a failure: `apply` drops to `suggest` (D4). Details: `docs/previews/capabilities.json`.

| Feature | Requested | Mode | Probe | Note |
|---|---|---|---|---|
| `mv_relationships` | off | off | unknown | DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0 |
| `query_time_joins` | off | off | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) |
| `wikis` | off | off | enabled | wikis API answers (no wiki on the probe table yet) |
| `pages_publish` | off | off | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) |
| `domain_creation` | off | off | unknown | no probe: B17 did not check domain creation |
| `subagents_mode` | off | off | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) |

Companion dashboard (GA): enabled = true, relationships = true, publish = false
<!-- previews:end -->
