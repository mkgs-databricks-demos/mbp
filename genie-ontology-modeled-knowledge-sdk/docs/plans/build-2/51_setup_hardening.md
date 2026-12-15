# Session 51: Setup and Guided Notebook Hardening (B3, B4, B5, B6, B7, B11, B15, B40)

## Scope
`setup_project.py` and the guided notebook: Git folders returned as `DIRECTORY`, every widget input written, monitor and skills-schema options in the vars file, Pages title-collision preflight, pre-deploy bundle-state guard, a UC skill load-by-id probe, untracked-scaffold detection, and the "never replaced" scope for local files. Mocked tests only.

## Context
* [REQUESTS B3](REQUESTS.md#b3-git-folder-prerequisite-for-directory-objects), [B4](REQUESTS.md#b4-guided-notebook-writes-every-input-the-run-kit-reads) (item 2 superseded by D14: the default stays 50), [B5](REQUESTS.md#b5-write_vars_file-takes-the-monitor-and-skills-schema-options), [B6](REQUESTS.md#b6-pages-preflight-reports-title-collisions), [B7](REQUESTS.md#b7-pre-deploy-guard-against-another-projects-bundle-state), [B11](REQUESTS.md#b11-uc-skills-load-by-id-in-unattended-child-sessions), [B15](REQUESTS.md#b15-say-what-never-overwritten-covers), [B40](REQUESTS.md#b40-scaffold-and-pages-gaps-from-a-consumer-project-build) item 2.
* Contract with session 53 (same wave): `pages.title_collisions(client, domain_id, terms) -> list[str]` (titles in the domain not owned by the project). Call it; mock it in tests.
* B7's run kit plan text (deploying plans 06, 09, 11-17 run the guard before deploy) is session 72's; B11's run kit skill-id text is session 72's.
* B4 item 1's scaffold side (pass `branch`) and B40 item 1 (merge on `force`) are session 52's; call `scaffold_project(..., branch=...)` as it is today.
* The Databricks CLI cannot run from serverless notebook shells (build-1 obs 26): the guard reads a `bundle plan` JSON given as input, or is run from the web terminal; document both.

## Tasks
1. B3: `_git_folder` tries `repos.get` (or `GET /api/2.0/repos?path_prefix=`) when a parent is `DIRECTORY`.
2. B4: write `pages_domain_id` and `skills` into `sdk_config.json` before scaffolding; pass `branch`; `reset_widgets` option and print all inputs; outputs stripped from the notebook; warn when run inside the SDK folder.
3. B5: `monitor_principal`, `monitor_job_level` (default `CAN_MANAGE_RUN` when a principal is set), `create_skills_schema` on `ProjectInputs` and widgets; `write_vars_file` writes them.
4. B6: `check_prereqs` reports `action` with the colliding titles when `pages_domain_id` is set.
5. B7: `deploy_guard(plan_json, project_resources) -> list[str]` refuses deletes or renames of resources the project did not create; `check_prereqs` warns when the bundle root already has state.
6. B11: `check_prereqs` probe that loads one skill by id as the build identity; `action` with the failing id and the likely cause (grant, id format).
7. B40 item 2: `check_prereqs` reports `action` when scaffold files are untracked or the branch is not pushed, with the exact commands.
8. B15: docstring and `docs/usage.md`: local files written by setup are never replaced; test it.
9. `docs/usage.md`: update the steps that said "add `pages_domain_id` and `skills` by hand".

## Acceptance Criteria
- [ ] Each task has a mocked test; `pytest` and `lint` pass.
- [ ] With all widgets set, the scaffolded `sdk_config.json` has `pages_domain_id` and `skills` (test with a temp folder).
- [ ] The notebook has no saved outputs.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/setup_project.py`, `notebooks/init_ontology_project.ipynb`, `notebooks/setup_sdk.ipynb`, `tests/test_setup_project.py`, `docs/usage.md`

## Dependencies
- Session 46 (lint).
