# Session 57 (wave 2-5): Feature Flags, Preview Probes and Build-2 Config Keys (B18)

Build run `605072441871957`, branch `mg-genie-ontology-build-2-plan`, mode `edit` (allow_execute). Plan: [build-2/57](../plans/build-2/57_feature_flags_and_probes.md). Status: pass.

## Problem

`sdk_config.json` had no way to enable, disable or detect preview features (only `pages_status`), and no build-2 keys (`regulated_domain`, `bi_import_dirs`, `cross_domain_agents`, `sdk_version`).

## Changes

1. **Schema** (`schemas/sdk_config.schema.json`): `$defs.preview_mode` (`off | suggest | apply`); `features.companion_dashboard` (`enabled`, `relationships`, `publish`); `features.previews` (`default_mode`, `mv_relationships`, `query_time_joins`, `wikis`, `pages_publish`, `domain_creation`, `subagents_mode`, `local_mv_mode` = `off | suggest | apply_extend`); top-level `regulated_domain` (bool), `bi_import_dirs` (array), `cross_domain_agents` (objects with required `domain`, `agents_bundle`, `agent_key`; logical refs only, D16), `sdk_version` (release version pattern). `additionalProperties: false` everywhere.
2. **`config.py`**: new `SdkConfig` fields (`features`, `regulated_domain`, `bi_import_dirs`, `cross_domain_agents`, `sdk_version`; all omitted from `to_dict` when unset, so build-1 configs round-trip unchanged); `to_dict` / `config_from_dict` deep-copy nested values. `resolve_modes(cfg, capabilities)` per D4 / D7: per-feature value, else `pages_status` alias for `pages_publish` (PUBLISHED = apply, DRAFT = suggest), else `default_mode` (default `suggest`); `apply` stands only on probe `enabled`, otherwise `suggest` + warning + normal-priority owner request; `regulated_domain` forces `subagents_mode` off and defaults `local_mv_mode` to off; `local_mv_mode` is not probe-gated. The old `local_metric_views` key (top level or in `features.previews`) gets an error naming `local_mv_mode`. New warnings: `pages_status` disagreeing with `pages_publish`; `subagents_mode` set in a regulated domain. Pure helpers `config_with_feature_overrides` (notebook widgets) and `config_with_sdk_version` (session 52 request; skips non-release versions such as `0+unknown`).
3. **New `previews.py`**: `check_previews(ws, cfg, ...)` never raises. Probes from the B17 go / no-go table: `warehouse_version` (`SELECT current_version()`, `dbsql_version` 2026.47+ or `dbr_version` 19+, C9); `mv_relationships` (version, then an add/drop relationship on two `scratch_<project>_probe_*` metric views, always dropped in `finally`, only with `allow_ddl=True` and `apply` requested; scratch schema identifiers validated before interpolation); `query_time_joins` (version); `wikis` (table exists, then GET page: 200/404 = enabled, other = disabled, C13); `pages_publish` (list one page; 403 = no Domain Admin, C15); `domain_creation` unknown (not checked in B17); `subagents_mode` disabled (no attach path, C21). `write_previews` writes `docs/previews/capabilities.json` and a marker-delimited section in `docs/inputs_report.md` (replaced on re-run).
4. **`setup_project.py`**: `check_prereqs(..., cfg=None, previews_result=None)` adds one `preview:<feature>` check per feature via new `check_preview_features`: `warn` for a dropped apply, `skip` for off, `pass` otherwise; never `action`. Without either argument nothing changes (existing callers and tests unaffected). No writes and no DDL from `check_prereqs`.
5. **Guided notebook**: `enable_previews`, `preview_<feature>`, `local_mv_mode` and `regulated_domain` dropdowns (all default empty = no change); config gets `features` / `regulated_domain` / `sdk_version` through the config helpers; `check_previews` runs read-only before the prerequisite checks (result passed as `previews_result`), and `write_previews` runs after scaffolding.
6. **Tests**: schema round-trip with every new key, bad-value table, renamed key, TPC-H config unchanged, mode resolution table (default, explicit off, override, apply ok, failed / unknown / unprobed apply), regulated domain, `pages_status` alias, widget helper, sdk_version helper (`tests/test_config.py`); fake-client probes for enabled, disabled and unknown, DDL gating and cleanup, injection guard, statement runner, files (`tests/test_previews.py`, new); `check_prereqs` warn-not-action, no preview checks without cfg, notebook widget strings (`tests/test_setup_project.py`).

## Decisions

* The relationship DDL probe is opt-in (`allow_ddl=True`) so setup stays read-only (`setup_project` never creates UC objects). Without it the probe is `unknown` and `apply` stays `suggest`; wave 0 should re-probe with DDL allowed.
* Probe statuses: `enabled | disabled | unknown`; only `enabled` keeps `apply`.
* `MANAGE` on the target schema (wikis) is not probed: the dev-prefixed schema usually does not exist at setup. Left to the wikis session (64) before `apply`.
* No scratch sweep of older `scratch_<project>_*` objects here; the `finally` drop removes what the probe created. The shared sweep belongs to `dry_run.py` (session 61).

## Checks (from a `/tmp/gos-57` copy of build_root)

| Check | Result |
|---|---|
| `pytest` (full suite, `databricks-sdk>=0.171`) | pass: 683 passed, 3 skipped |
| `ruff check .` | pass |
| `ruff format --check .` | pass (100 files) |
| `mypy src` | pass (14 files) |
| `config_schema`: `examples/tpch/sdk_config.json` unchanged validates; a config with every new key validates | pass (0 errors each) |

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/schemas/sdk_config.schema.json`, `config.py`, `previews.py` (new), `setup_project.py`
* `notebooks/init_ontology_project.ipynb`
* `tests/test_config.py`, `tests/test_previews.py` (new), `tests/test_setup_project.py`

## Requests

* Owner / run kit plan owner: `templates/run/plans/01_inputs_check.md` should run `previews.check_previews(ws, cfg, project_dir=..., allow_ddl=True)` in wave 0 and list `requests` as owner requests. Not owned here.
* Owner / docs owner: document the `features` block and new keys in `docs/usage.md` (B18 files list).
* Owner / scaffold owner: optionally call `config.config_with_sdk_version` inside `scaffold_project` for non-notebook callers (the guided notebook already writes `sdk_version`).
* Session 67: `config_warnings` still warns for `max_metric_views_per_agent` 50 (limit 30) until `AGENT_DATA_SOURCE_LIMIT` becomes 50; `tests/test_config.py::test_max_metric_views_above_30_warns_but_is_not_an_error` pins 30.
* Session 65 (`pages.py` / `previews.py`): build `pages_publish` on `resolve_modes(...)["features"]["pages_publish"]` and `previews.probe_pages`.
