# Session 71: Run Kit Manifest for Build-2 Features

## Scope
`templates/run/waves.json`, `templates/run/INDEX.md` and `tests/test_run_kit.py` gain every build-2 run kit session and gate check, using append-only wave ids with letter suffixes. Session 72 (same wave) owns the plan files and README.

## Context
* [REQUESTS wave mapping](REQUESTS.md#sequencing): 07b wikis, 08b dashboard curation, 08c router curation (wave 4, concurrency 4-5), wave 15 session 19 `19_preview_recommendations.md`, wave 16 session 20 `20_cross_domain_router.md`.
* New gate checks: `relationships` (wave 3, B23), `dashboard_file` (B20), `dashboard_probe` (B21), `subagent_grants`, `router_plan`, `routing_benchmark` (B32), `kpi_agreement` (B28), `preview_report` (B27), wave 2 dry-run report check (B35), wave 4 Pages Data usage check (B40), owner request point for benchmark corrections (B39).
* Plan file names (contract with session 72 and earlier sessions): `03_supplemental_context.md`, `04_deep_eda.md`, `05_metric_view_synthesis.md`, `06_metric_view_registration.md`, `07_uc_pages.md`, `07b_wikis.md`, `08_agent_curation.md`, `08b_dashboard_curation.md`, `08c_router_curation.md`, `09_agent_deployment.md`, `10`-`13` (existing), `19_preview_recommendations.md`, `20_cross_domain_router.md`.
* Deploying run kit sessions get the B7 `deploy_guard` step in their scope text, and the single-deployer rule stays (wave 5 deploys agents and the dashboard together, D1).
* `validate_manifest` and `validate_authorizations` from `../genie-build-waves` must report 0 errors and 0 warnings for a rendered kit.

## Tasks
1. `templates/run/waves.json`: the sessions and checks above; per-feature sessions gated on the resolved mode (`off` -> no-op pass with a note).
2. `templates/run/INDEX.md`: wave map and preview-feature table.
3. `tests/test_run_kit.py`: every referenced plan file exists; rendered kit validates; negative test for a deploying session without `bundle.deploy`.

## Acceptance Criteria
- [ ] Gate check `run_kit_validate`: a kit rendered by `scaffold_project` into `/tmp` has 0 errors and 0 warnings.
- [ ] `pytest` and `lint` pass.

## Owned Paths
- `templates/run/waves.json`, `templates/run/INDEX.md`, `tests/test_run_kit.py`

## Dependencies
- Sessions 57-70.
