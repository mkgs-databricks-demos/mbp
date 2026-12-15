# Session 80: SDK 0.2.0 Release (B1, B14, B16, B30)

## Scope
Bump the SDK to 0.2.0, write the CHANGELOG, deploy the SDK bundle (wheel build and upload), run `sdk_release` and `sdk_smoke`, publish the skills, and run the wheel-content and skill-hash checks from session 50. Deploys only the SDK bundle.

## Context
* Release checklist: `docs/distribution/wheel_publish.md` (session 50). B16 rule: the release is valid only if this build run's verdict shows every build-2 wave `pass` with none `disabled`; this session cannot see its own wave's verdict, so it records the waves 2-0..2-16 statuses and the owner confirms the final verdict before merging.
* CHANGELOG lines from session summaries (B30 credits PR #19 and its author).

## Tasks
1. Version 0.2.0 in `pyproject.toml` and `__init__.py`; `tests/test_version.py`.
2. `CHANGELOG.md` 0.2.0: B-numbers grouped by feature.
3. `bundle deploy -t dev`; `bundle run sdk_release -t dev`; `bundle run sdk_smoke -t dev`.
4. `publish_skills` (seven skills, version stamped); run twice, second has 0 changes.
5. `compare_wheel_to_src` and `compare_published_skills` return nothing; record in `docs/distribution/release_0.2.0.md` (no ids or paths).

## Acceptance Criteria
- [ ] Gate checks `wheel_published` (0.2.0 under `releases/0.2.0/`, 0.1.x versions still present), `sdk_smoke` (run started in this build run, SUCCESS, prints 0.2.0), `skills_published` (seven skills, hashes match), `wheel_content`.

## Owned Paths / Assets
- `pyproject.toml`, `src/genie_ontology_modeled_knowledge_sdk/__init__.py`, `CHANGELOG.md`, `docs/distribution/**`, `docs/skills/**`, `tests/test_version.py`, `tests/test_skills.py`
- `bundle:build_root (SDK bundle databricks.yml, target dev)`, `sdk_release job of the SDK bundle (target dev)`, `sdk_smoke job of the SDK bundle (target dev)`, `SDK skills in the SDK schema (SDK bundle at build_root, target dev)`

## Dependencies
- Sessions 77, 78, 79.
