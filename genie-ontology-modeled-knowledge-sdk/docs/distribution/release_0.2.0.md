# Release 0.2.0

Release record for SDK `0.2.0` (build 2, wave 2-17, plan [build-2/80](../plans/build-2/80_release.md)), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary under `docs/sessions/`, not here. Changes: [CHANGELOG](../../CHANGELOG.md#020-build-2-2026-12-18).

Date: 2026-12-18. Target: SDK bundle `dev`.

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.0` (`__version__` reads it; no code change in `__init__.py`) |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 2 to change (`sdk_release`, `sdk_smoke` jobs), 0 to delete |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.0-py3-none-any.whl` built from a clean `build/` and `dist/` and uploaded |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0` |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.0` |
| `publish_skills` run 1 (`sdk_version` `0.2.0`, not a dry run) | 7 skills, 15 file changes across the 7 skills, 0 differences |
| `publish_skills` run 2 (same inputs) | 7 skills, **0 changes**, 0 differences |

Wheel sha256: `9cd8a95a316d32d4807cb3813dae27ecba4f50fed74730af2e435fd565f78a5e`.

## Repair run (build run E)

The first release run (build run D, table above) was blocked only by version pins outside the release session's paths; the monitor bumped them to `0.2.0` before this run. This run repeated the release steps on the same working tree:

| Step | Result |
|---|---|
| full `pytest` (clean `/tmp` copy) | 946 passed, 5 skipped, 0 failed |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 0 to change, 0 to delete, 6 unchanged |
| `bundle deploy -t dev` | pass; wheel rebuilt and uploaded; 0 created, 0 changed, 0 deleted |
| `bundle run sdk_release -t dev` | **FAILED** by the immutability guard: `releases/0.2.0/` already holds a 0.2.0 wheel with a different file sha256. The rebuilt wheel has the same 25 entries with identical per-entry sha256; only the zip entry timestamps differ (the wheel build is not reproducible). The published wheel was left unchanged (no `allow_replace`) |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.0` |
| `publish_skills` run 1 (`sdk_version` `0.2.0`, not a dry run) | 7 skills, 0 changes (already published by run D), 0 differences |
| `publish_skills` run 2 (same inputs) | 7 skills, **0 changes**, 0 differences |
| `release.compare_wheel_to_src` (published wheel vs `src/`) | no differences (`[]`) |
| releases present | `0.1.1`, `0.1.2`, `0.2.0` |

The published wheel (sha256 above) is unchanged and matches `src/`. **Owner decision needed** for the failed `sdk_release` rerun: accept it (the published wheel is correct), or change the release guard to compare wheel contents instead of whole-file bytes (or make the wheel build reproducible) so a rebuild of a published version reports `already published (identical)`.

## Release checks

| Check | Result |
|---|---|
| `release.compare_wheel_to_src` (released wheel vs `src/` of the release working tree) | no differences (`[]`); an independent per-file sha256 comparison agrees: 20 files in both, 0 mismatches |
| `release.compare_published_skills` (Unity Catalog vs `skills/`, `VERSION` = `0.2.0`) | no differences (`[]`) after each run |
| Older releases kept (B2) | `releases/0.1.1/` and `releases/0.1.2/` still present next to `releases/0.2.0/` |

Published skills (ids from `ci/skills.yaml`): `ontology_domain_research`, `ontology_context_extraction`, `ontology_deep_eda`, `ontology_mv_synthesis`, `ontology_agent_curation`, `ontology_tuning`, `ontology_dashboard`.

## B16: wave statuses

B16 requires one verification run on the release commit that evaluates every wave (`release.release_verdict_errors`). Latest gate result per build-2 wave before this release:

| Waves | Gate result | Evaluated in |
|---|---|---|
| 2-0, 2-1, 2-2, 2-3 | pass | build run A |
| 2-4 .. 2-11 | pass | build run B |
| 2-12, 2-13, 2-14 | pass | build run C |
| 2-15, 2-16 | pass | build run D (first release run) |
| 2-17 | fail (session 80 blocked on version pins) | build run D; repair in build run E |
| 2-18, 2-19 | pass | final run `858914245062436` (after this release; `skip_passed` skipped 2-0..2-17) |

All of 2-0..2-16 passed, but across four build runs; no single run evaluated every wave, and no run has a `build_verdict.json` that passes. So the B16 rule is **not met** by this release on its own.

**Verdict: accepted on per-wave results (owner decision, 2026-12-30).** Every wave of build 2 now has a passing gate across runs A–E and the final run (`858914245062436`, `BUILD_PASSED`), but no single run evaluated every wave — the final run used `skip_passed`, which makes B16's single-run assumption moot in the current framework. No dedicated verification build was run for this release; 0.2.0 is accepted on the per-wave results above (0.2.1–0.2.5 have shipped since, each with its own release record).

## Open items

* Resolved before build run E: `templates/ontology-metric-views/databricks.yml` `variables.sdk_version.default` and `tests/test_config.py` now pin `0.2.0`; full `pytest` passes.
* `sdk_release` rerun on an already published version fails because the wheel build is not byte-reproducible (see Repair run).
* The release commit is the integrator's commit of this wave; the checks above ran on the working tree of the release session.
