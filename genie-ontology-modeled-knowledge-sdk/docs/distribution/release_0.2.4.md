# Release 0.2.4

Patch release for SDK `0.2.4` (build 2, owner stop P2-5), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary [2026-12-22_sdk-0.2.4-run-kit-fixes.md](../sessions/2026-12-22_sdk-0.2.4-run-kit-fixes.md). Changes: [CHANGELOG](../../CHANGELOG.md#024-build-2-p2-5-2026-12-22).

Date: 2026-12-22. Target: SDK bundle `dev`. Reason (owner, option B scope): ship the run kit fixes the customer-path child `bakehouse3` needed as owner commits (build-2 observations 15, 16, 28, 29, 30, 31, 32, 33, 35 and 36), so new and re-scaffolded children get them.

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.4` (also `uv.lock`, `tests/test_version.py`, `tests/test_config.py`, metric-views template `sdk_version` default) |
| full `pytest` (clean `/tmp` copy, `GENIE_BUILD_WAVES_DIR` set) | 979 passed, 3 skipped (live CLI tests, opt-in), 0 failed |
| `ruff check` / `ruff format --check` (`src`, `tests`) | pass |
| `bundle validate --strict -t dev` | pass |
| live `bundle validate --strict -t dev -o json` on generated agent bundles (fresh, curated viewer, curated owner) | pass on all three; merged `sync.exclude` is `**/*.lvdash.json` (not `resources/**/*.lvdash.json`); `embed_credentials` false (viewer) and true (owner) |
| `bundle plan -t dev` (deploy guard) | 0 to add, 1 to change (`sdk_smoke` job), 0 to delete, 5 unchanged |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.4-py3-none-any.whl` built and uploaded; 0 created, 1 changed, 0 deleted |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0`, `0.2.1`, `0.2.2`, `0.2.3`, `0.2.4` |
| release wheel content | every Python file equals `src/` (none missing, none extra, none different); `METADATA` version `0.2.4`; `dashboard.SYNC_EXCLUDE` present |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.4` |
| `publish_skills` runs 1 and 2 | pending: run after the active `bakehouse3` build run ends (second run must report 0 changes) |

Wheel sha256: `bce2a637a499b81f0a79c47918d41d74acaf6b5b93587f54cd94acbd2df2fbb5`.

## Notes

* `releases/0.2.3/` is unchanged (sha256 `003c194bf5b16ec2bfceade589dd71c0d79595d191653218ba240b5c9b640dc9`).
* Live CLI validation must run on a bundle outside any gitignored path: under the SDK's gitignored `.local/` every file is ignored and strict validation fails with "There are no files to sync", even for a fresh scaffold.
* The included `sync.exclude` replaces the owner prerequisite `P-dashboard-sync` proposed earlier in this release (observation 36); the only `databricks.yml` change in the agents template is a comment.
* Still open after 0.2.4: observation 16 `check_prereqs` `git check-ignore` check, observation 27 (nested joins), observation 33 field-rename map for copied benchmarks, and the `bakehouse3` child amendment for observation 35.
