# Session 50: Release Tooling: Wheel and Skill Checks, Versioned Content (B1, B2, B14, B15, B16)

## Scope
The checks and code a release needs, without releasing: wheel-content and skill-hash checks, a version-bump check that covers `src/`, `skills/` and `templates/`, a published-version stamp on each skill, versioned wheel paths that are never pruned, the "never overwritten" scope stated and tested, and the release checklist. The release itself runs in session 80.

## Context
* [REQUESTS B1](REQUESTS.md#b1-release-wave), [B2](REQUESTS.md#b2-keep-older-wheel-versions) (done in 0.1.2; follow-up: docs and a test), [B14](REQUESTS.md#b14-skills-and-templates-carry-a-published-version), [B15](REQUESTS.md#b15-say-what-never-overwritten-covers), [B16](REQUESTS.md#b16-a-release-needs-one-run-that-checks-every-wave).
* Existing: `notebooks/sdk_release.ipynb` (keeps every wheel under `releases/<version>/`), `notebooks/sdk_smoke.ipynb`, `notebooks/publish_skills.ipynb`, `skills_publish.py`, root `databricks.yml` / `resources/*.yml`.
* B14's scaffold part (write the SDK version into a project's `sdk_config.json`) is session 52's; B15's `setup_project.py` docstring is session 51's.
* B16's genie-build-waves part (gate-only verification mode) is outside `build_root`; here only the SDK release rule: the release run's `build_verdict.json` must list every build-2 wave `pass` and none `disabled`.

## Tasks
1. New `src/genie_ontology_modeled_knowledge_sdk/release.py`: `wheel_manifest(wheel_path) -> {module: sha256}`, `compare_wheel_to_src(wheel_path, src_dir) -> list[str]` (missing, extra, changed), `skills_hashes(skills_dir) -> {skill: {file: sha256}}`, `compare_published_skills(client, schema, skills_dir) -> list[str]`, `needs_version_bump(base_ref, head_ref, version_files) -> bool` (true when `src/`, `skills/` or `templates/` changed and the version did not).
2. `skills_publish.py`: stamp `sdk_version` into each published skill's metadata (or a `VERSION` file in the skill bundle if metadata has no field; record which); state in the module docstring that published skill files are always replaced by the repo version (B15). Test both.
3. `notebooks/sdk_release.ipynb`: call `compare_wheel_to_src` and `compare_published_skills` after build and publish; fail on any difference.
4. `ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml`: a step that runs `needs_version_bump` against the merge base; keep session 47's pinned `uses:` lines unchanged.
5. `docs/distribution/wheel_publish.md`: release checklist (B1 steps, B16 verdict rule, B2 versioned paths and that pinned projects keep working); `docs/skills/README.md`: B15 scope.
6. Tests: `tests/test_release.py` (fake wheel and skills dirs), `tests/test_skills_publish.py` updates.

## Acceptance Criteria
- [ ] `compare_wheel_to_src` reports a changed module and a missing module in fixtures; `needs_version_bump` is true for a `skills/` change without a bump.
- [ ] Published-skill replacement and the version stamp are tested.
- [ ] `pytest` and `lint` pass; `bundle validate --strict -t dev` at `build_root` passes.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/release.py`, `src/genie_ontology_modeled_knowledge_sdk/skills_publish.py`
- `notebooks/sdk_release.ipynb`, `notebooks/sdk_smoke.ipynb`, `notebooks/publish_skills.ipynb`, `resources/**`, `ci/github/**`
- `docs/distribution/**`, `docs/skills/**`, `tests/test_release.py`, `tests/test_skills_publish.py`, `tests/test_skills.py`

## Dependencies
- Sessions 46 (lint), 47 (CI workflows).
