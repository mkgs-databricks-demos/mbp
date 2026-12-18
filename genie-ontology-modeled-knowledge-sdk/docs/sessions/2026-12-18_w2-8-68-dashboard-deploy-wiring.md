# Session 68 (wave 2-8): Dashboard Deploy Wiring and Relationships in DAB 2 (B21, B22)

Run 605072441871957, branch `mg-genie-ontology-build-2-plan`, mode edit.

## Changes
* `templates/ontology-genie-agents/databricks.yml`, `examples/tpch/ontology-genie-agents/databricks.yml`: variables `dashboard_data_access` (complex, default `{mode: viewer, embed_credentials: false}`), `dashboard_run_as` (default empty = deploying identity), `dashboard_permissions` (complex, default `[]` = deployer CAN_MANAGE + admins only). No `dashboard_publish` (D5 revised 2026-12-15: deploy always publishes). TPC-H has `sync.exclude: ["**/*.lvdash.json"]`; the template only carries it as a comment.
* `resources/dashboards.yml`: template `dashboards: {}` (B34, fresh scaffold validates); TPC-H entry `tpch_supply_chain` = `dashboard.bundle_resource("tpch_supply_chain", "TPC-H Supply Chain")`.
* `dashboard.py`: `bundle_resource`, `render_params` (render `--params` now accepts a `resolved_target.json` / overrides file or JSON text), `relationship_mode` off|suggest|apply (default apply), `BuildResult.semantic_model`, `write_semantic_model_notes` (suggest fallback to `docs/dashboards/<domain>_semantic_model.md`), CLI `--relationship-mode`. Semantic model still comes only from the relationship file via `relationships.render_dashboard_model`; unsupported joins are skipped and printed.
* `setup_project.py`: `ProjectInputs.dashboard_data_access` (viewer|owner), `dashboard_run_as`, `dashboard_viewers`; `dashboard_data_access()`, `check_dashboard_data_access()`, `dashboard_permissions()` (CAN_READ, typed keys); `project_overrides` always writes `dashboard_data_access`, the others only when set.
* `templates/ontology-genie-agents/README.md`: layout, variables, override example, dashboard render step, companion dashboard section.
* `templates/run/plans/09_agent_deployment.md`: one deploy for agents + dashboard, `dashboard_probe` task and acceptance criterion, dashboard id in `docs/deployment/`.
* Tests: `test_dashboard.py` (cross-subdomain rendered, one_to_one reported, suggest notes, render params, bundle resource), `test_setup_project.py` (dashboard overrides, validation), `test_template_agent_bundle.py` (variables, defaults, no publish var, entries, embed_credentials default false / owner true, live CLI validate with and without owner override).

## Decisions
* `dashboard_data_access` is an object because nested `${var.<map>.${var.mode}}` fails `bundle validate --strict` (expected bool, found string). Setup writes both keys; `check_dashboard_data_access` catches inconsistent hand edits.
* Token style deploy via `.rendered/<domain>.lvdash.json`, same as agent files; `dataset_catalog` / `dataset_schema` still set.
* `sync.exclude` for `**/*.lvdash.json` is not in the template: strict validate fails with "Pattern ... does not match any files" on a fresh scaffold. README tells curation to add it with the first dashboard file.
* B22 fallback kept as an option (`suggest`) although B17 C16 showed relationships survive deploy.

## Verification (/tmp/gos-gate-2-8)
* pytest: 894 passed, 5 skipped, 1 failed: `tests/test_run_kit.py::test_every_plan_is_referenced`, caused by session 67's new `templates/run/plans/08c_router_curation.md` and `20_cross_domain_router.md` not referenced in `templates/run/waves.json` (passes on the pre-wave snapshot; not owned here).
* ruff check, ruff format --check, mypy src: clean. router_plan (`tests/test_subagents.py`): 20 passed.
* `bundle validate --strict -t dev`: template rc 0 (default and owner override); TPC-H rc 0 after render, `embed_credentials` false by default, true with owner override (permissions add deployer CAN_MANAGE). `GOS_BUNDLE_VALIDATE=1` template tests: 25 passed.

## Requests (not owned)
* `templates/run/waves.json` + `tests/test_run_kit.py` (session 71/owner): reference plans 08c/20; session 09 scope with `dashboard_probe`; 08b should own `ontology-genie-agents/resources/dashboards.yml` and the `sync.exclude` line (session 08 owns `resources/**`).
* `notebooks/init_ontology_project.ipynb`: widgets for `dashboard_data_access`, `dashboard_run_as`, `dashboard_viewers`.
* `tests/test_scaffold.py`: list `resources/dashboards.yml` in the layout check.
* `docs/plans/build-2/REQUESTS.md` B21 still mentions `dashboard_publish` / draft wording, stale after D5.
