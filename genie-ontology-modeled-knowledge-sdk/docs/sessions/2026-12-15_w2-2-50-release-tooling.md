# Session 50 (wave 2-2): Release Tooling - Wheel and Skill Checks, Versioned Content (B1, B2, B14, B15, B16)

Build run `1052560486948722`, task `w2-2_session`, mode `edit` (mocked tests only; no deploy, no publish, no Git commands). Plan: [build-2/50](../plans/build-2/50_release_tooling.md).

## Changes

* **New `src/genie_ontology_modeled_knowledge_sdk/release.py`** (task 1): `wheel_manifest`, `src_manifest`, `compare_wheel_to_src` (`missing in wheel` / `extra in wheel` / `changed`), `skills_hashes`, `compare_published_skills(client, "<catalog>.<schema>", skills_dir, mapping=None, sdk_version=None)` (missing skill, missing / extra / changed published file, `VERSION` stamp), `version_bump_needed` (pure rule) and `needs_version_bump(base_ref, head_ref, version_files, repo_dir=, run=)` (git diff `--relative`, so it works from the SDK subfolder of a monorepo). Beyond the plan's list, also `release_verdict_errors(verdict, required_waves)` for the B16 rule (passed, no `disabled`, every required wave `pass`; shape taken from an existing `build_verdict.json`). CLI: `python -m genie_ontology_modeled_knowledge_sdk.release compare-wheel | needs-bump | check-verdict`, exit 1 on any difference.
* **`skills_publish.py`** (task 2): every published skill gets a top-level `VERSION` file with the SDK version (`publish(..., sdk_version=None)` defaults to the package `__version__`; `plan_publish` and CLI `--sdk-version` too; new `publish_files`, `VERSION_FILE`). **Decision:** a `VERSION` file, not metadata: the UC `Skill` dataclass (databricks-sdk 0.176.0) has no version field, only `comment` (set at create) and fields derived from `SKILL.md`. `VERSION` is reserved (`skill_limit_errors` rejects a local one and counts the stamp toward the 50-entry limit). The module docstring now states the B15 scope: published skill files are always replaced by the repo version; the "never replaced" rule belongs to `setup_project` and covers local project files only.
* **`notebooks/sdk_release.ipynb`** (task 3): new widgets `skills_catalog` / `skills_schema`; the exit moved to a new last cell "Release checks" that runs `compare_wheel_to_src(release wheel, src/)` when the release version equals the tree's `pyproject.toml` version (skipped for verify-only runs of older versions) and `compare_published_skills(..., sdk_version=version)` when the skills widgets are set and `skills/` is present; any difference raises. The checks import `release` from the synced `src/`, so verifying an older release copy that predates `release.py` still works. `resources/sdk_release.job.yml`: parameters `skills_catalog` / `skills_schema` (default empty).
* **`notebooks/publish_skills.ipynb`**: `sdk_version` widget defaults to the checkout's `pyproject.toml` version (was a fixed `0.1.2`); `plan_publish` / `publish` get `sdk_version`; after a real run `compare_published_skills` must return nothing or the run fails.
* **CI** (task 4): new `version-bump` job in `ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml` (checkout `fetch-depth: 0`, `release needs-bump --base $(git merge-base origin/<base_ref> HEAD)`). Same pinned `uses:` SHAs and tag comments as session 47; no other job changed.
* **Docs** (task 5): `docs/distribution/wheel_publish.md` "Publishing a new version" replaced by a **Release checklist** (B14 bump, CHANGELOG, B16 verdict rule with `check-verdict`, deploy, `sdk_release` with `checks.wheel_content`, `sdk_smoke`, `publish_skills` twice, release record, B2: versioned paths are never pruned and pinned projects keep working). `docs/skills/README.md`: version stamp and B15 sections, `release.py` row, `publish_skills` now installs from `releases/<sdk_version>/` (the row still said `.internal/`).
* **Tests** (task 6): new `tests/test_release.py` (24 test cases: fake wheel built from a fake `src/`; drift reports changed + missing + extra; fake-client published skills; changed `SKILL.md`; version stamp; version-bump rule table; fake git runner; real `git` repo with the SDK in a subfolder; CI job present; B16 verdict cases and CLI). `tests/test_skills_publish.py`: upload count includes the stamp; new tests for the stamp, a version change uploading only `VERSION`, republish replacing a remote file (B15), reserved `VERSION`.

## Checks

| Check | Result |
|---|---|
| `pytest` (full suite, `/tmp/gos-s50` copy, `GENIE_BUILD_WAVES_DIR` set) | Final run: 598 passed, 1 skipped (live CLI test). An earlier run had 1 failure in `tests/test_setup_project.py::test_init_notebook_setup_hardening_b4_b5_b40` while session 51 was still editing `init_ontology_project.ipynb`; it passed once session 51 finished. `test_release.py`: 24 passed |
| `ruff check .`, `ruff format --check .` (ruff 0.17.7) | pass (96 files) |
| `mypy src` | pass (12 files) |
| Real wheel: `pip wheel` of the tree, `release compare-wheel` | 0 differences; after appending a line to `pages.py`, `changed: .../pages.py`, exit 1 |
| `bundle validate --strict -t dev` at `build_root` | Validation OK |

Acceptance criteria: `compare_wheel_to_src` reports a changed and a missing module in fixtures (yes); `needs_version_bump` is true for a `skills/` change without a bump (yes, fake runner and real git); replacement and stamp tested (yes); pytest/lint/validate as above.

## Notes for later sessions

* **Session 80:** pass `sdk_version=0.2.0` (or leave it empty after the bump) to `publish_skills`; it needs the 0.2.0 wheel because 0.1.2 has no `release` module or `sdk_version` argument. In the `sdk_release` job the skills check reports `skipped` (the SDK bundle's `sync.exclude` drops `skills/`); the skills hash check for the release record is the one `publish_skills` runs. `checks.wheel_content` in the `sdk_release` exit JSON is the wheel-content evidence.
* **Not here:** B2's `setup_project.check_prereqs` path and `docs/usage.md` (session 51), B14's scaffold `sdk_version` (session 52), B16's gate-only mode in genie-build-waves (outside `build_root`).
* The GitHub `publish-skills` action does not write `VERSION`; skills published by it fail the stamp check until `publish_skills` runs (documented in `docs/skills/README.md`).
* Stale published files (left in place by `publish`) are reported by `compare_published_skills` as `extra published file`.

## Files modified

`src/genie_ontology_modeled_knowledge_sdk/release.py` (new), `src/genie_ontology_modeled_knowledge_sdk/skills_publish.py`, `notebooks/sdk_release.ipynb`, `notebooks/publish_skills.ipynb`, `resources/sdk_release.job.yml`, `ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml`, `docs/distribution/wheel_publish.md`, `docs/skills/README.md`, `tests/test_release.py` (new), `tests/test_skills_publish.py`.

## CHANGELOG line (for session 80)

* Release checks (`release.py`: wheel content vs `src/`, published skill hashes, version-bump rule, B16 verdict rule), `VERSION` stamp on published skills, CI `version-bump` job, release checklist (B1, B2, B14, B15, B16).
