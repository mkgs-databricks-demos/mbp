# Session 51 (wave 2-2): Setup and Guided Notebook Hardening (B3, B4, B5, B6, B7, B11, B15, B40)

Run `1052560486948722`, branch `mg-genie-ontology-build-2-plan`, mode `edit`. Plan: [build-2/51](../plans/build-2/51_setup_hardening.md). Mocked tests only; no deploy, no Git commands, no Unity Catalog writes.

## Changes

| Task | Request | Change |
|---|---|---|
| 1 | B3 | `_git_folder` treats a `DIRECTORY` as a Git folder when `repos.get(object_id)` or `repos.list(path_prefix=...)` (exact path) knows it; `REPO` handling unchanged; plain directories still report `action`. |
| 2 | B4 | `config_with_setup_inputs(cfg, inputs)` adds `pages_domain_id` (as `domains/<id>`) and `skills` (`catalog`, `schema`; existing `ids` kept) before `scaffold_project`. Notebook: `reset_widgets` dropdown (`removeAll` then exit), prints every widget value (`dbutils.widgets.getAll`), passes `branch=project.branch` to `scaffold_project`, warns via `inside_sdk_checkout` when run inside the SDK folder. Both notebooks have no saved outputs (test). `max_metric_views_per_agent` default stays 50 (D14). |
| 3 | B5 | `ProjectInputs.monitor_principal`, `monitor_job_level` (validated; default `CAN_MANAGE_RUN` when a principal is set), `create_skills_schema` (`"true"`/`"false"`, bool accepted); `vars_file_values` writes them only when set (without them, the vars file is unchanged). Notebook widgets for all three (`create_skills_schema` defaults to `false`). |
| 4 | B6 | `check_title_collisions` -> check `page_titles` (after a readable `pages_domain`), calling session 53's `pages.title_collisions(RestPagesClient(ws), domain, terms)` with the project's `docs/semantics/` terms when present. |
| 5 | B7 | `deploy_guard(plan_json, project_resources) -> list[str]`: refuses `delete` / `recreate` / `replace` of resources the project did not create and `update`s that change `name` / `display_name` / `title`; accepts a dict, JSON text or a list of entries. `check_bundle_state` -> `bundle_state` (`warn`) when `<root>/state` exists at either bundle root path (`bundle_names`, `bundle_root_paths`). New status `WARN` (counts as ok). |
| 6 | B11 | `check_skill_load` -> `skill_load`: `ai_gateway.get_skill(skills/<fqn>)` then `files.download(/Skills/<cat>/<sch>/<id>/SKILL.md)` as the current identity, run only after the `skills` check passes; `action` names the id and the likely cause (grant vs id format). |
| 7 | B40 item 2 | `check_scaffold_committed(project_dir, branch, git=...)` -> `scaffold_committed`: `action` with exact `git add/commit/push` commands for untracked or uncommitted files, no upstream, or unpushed commits; `skip` when not scaffolded or no Git CLI. In `check_prereqs` (runner via `git_runner=`) and in the notebook's summary cell after the scaffold. |
| 8 | B15 | Module docstring states the scope: local setup files are never replaced unless `force`; published UC skill files are always replaced by `skills_publish.publish`. Test: a second setup run leaves an edited vars file byte-identical. |
| 9 | docs | `docs/usage.md` step 2: monitor widgets, reset and printed widgets, D14 default, `branch` passed; step 3 lists every check (incl. `skill_load`, `page_titles`, `bundle_state`, `scaffold_committed`); step 4 says `pages_domain_id` / `skills` are written (the "add by hand" step is gone); scaffold commit is the owner's and precedes the first build; step 4 of the run section documents `bundle plan -o json` in the web terminal + `deploy_guard`, and the vars-file monitor keys. |

## Decisions and assumptions

* `bundle plan -o json` shape: assumed `{"plan": {"resources.<type>.<key>": {"action": ..., "changes": {...}}}}` (direct engine); the guard also accepts a list of `{"resource", "action"}`. Not verified against a live plan (the CLI cannot run from serverless notebook shells; build-1 obs 26).
* Bundle root paths: `dev` = `/Users/<user>/.bundle/<project_name>-ontology-*/dev` (bundle default); other targets `/.bundle/<name>/<target>` (templates' `root_path`). The state marker probed is `<root>/state`.
* `bundle_state` is a `warn`, not an `action`: state from this project's own earlier deploys is expected; the owner decides.
* The skill probe runs as whoever runs the notebook (the build owner, who is also the default run-as identity of build tasks); it cannot impersonate another principal.
* `page_titles` before the discovery wave has no terms to compare, so it passes trivially then; usage says to re-run before the Pages wave.
* Session 53 contract `pages.title_collisions(client, domain_id, terms)` is present in the tree (`client` is a `PagesClient`, hence the `RestPagesClient(ws)` wrap). One test uses the real function; if session 53's change is reverted that test fails.

## Checks (from a /tmp copy of build_root, databricks-sdk upgraded in the session env)

* `pytest -q` (full suite, with `GENIE_BUILD_WAVES_DIR`): 599 passed, 1 skipped. `tests/test_setup_project.py`: 45 passed. Before upgrading databricks-sdk, `test_installed_sdk_meets_floor` failed on the preinstalled 0.122.0 (environment, not this session).
* `ruff check .`: pass; `ruff format --check .`: 96 files formatted; `mypy src`: no issues (with the old preinstalled SDK, mypy flagged `skills_publish.py:326` `catalog.Skill`, environment only).
* Both notebooks: 0 saved outputs.
* `databricks bundle validate --strict -t dev` at build_root: exit 0 (no YAML changed).

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/setup_project.py`
* `tests/test_setup_project.py`
* `notebooks/init_ontology_project.ipynb`
* `docs/usage.md`

`notebooks/setup_sdk.ipynb` unchanged (already output-free; covered by the new no-outputs test).

## For later sessions

* Session 72 (run kit plans): deploying plans 06, 09, 11-17 should run `setup_project.deploy_guard` on a `bundle plan -o json` before deploy; B11 skill-id text is yours.
* Sessions 56, 73, 74, 77: call `deploy_guard(plan, project_resources)` before deploying; pass the bundle's own resource keys.
* B2 follow-up (not in this plan's tasks): `check_prereqs` still looks for the wheel under `.internal/` (`DEFAULT_WHEEL_SUBPATH`), not `releases/<version>/`.
