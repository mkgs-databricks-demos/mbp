# Release 0.2.5

Patch release for SDK `0.2.5` (build 2, owner stop P2-5), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary [2026-12-22_sdk-0.2.5-nested-joins.md](../sessions/2026-12-22_sdk-0.2.5-nested-joins.md). Changes: [CHANGELOG](../../CHANGELOG.md#025-build-2-p2-5-2026-12-22).

Date: 2026-12-22. Target: SDK bundle `dev`. Reason (owner): fix build-2 observation 27 in the SDK. Plan 07 (UC pages) task 2 read as top-level joins only, so terms on a table reached through a nested join lost their Data usage link to the metric view that reads it. New and re-scaffolded children get a public helper and plan wording that cover nested joins.

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.5` (also `uv.lock`, `tests/test_version.py`, `tests/test_config.py`, metric-views template `sdk_version` default, the last approved by the owner) |
| full `pytest` (clean `/tmp` copy, `GENIE_BUILD_WAVES_DIR` set) | 987 passed, 3 skipped (live CLI tests, opt-in), 0 failed |
| `ruff check` / `ruff format --check` | pass |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 1 to change (`sdk_smoke` job), 0 to delete, 5 unchanged |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.5-py3-none-any.whl` built and uploaded; 0 created, 1 changed, 0 deleted |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0`, `0.2.1`, `0.2.2`, `0.2.3`, `0.2.4`, `0.2.5` |
| release wheel content (read from the volume) | every Python file equals `src/` (none missing, none extra, none different); `METADATA` version `0.2.5`; `mv_yaml.referenced_tables` and `pages.registered_view_map` present |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.5` |
| `publish_skills` runs 1 and 2 | pending (owner step; second run must report 0 changes). `sdk_release` reported skill publishing skipped (skills catalog and schema not set), as in 0.2.4 |

Wheel sha256: `6ed4b8a65da9f16b9afc50e3e9b2dc8e11416aa8d828bef9f485690e769d497d`.

## Notes

* `releases/0.2.4/` is unchanged (sha256 `bce2a637a499b81f0a79c47918d41d74acaf6b5b93587f54cd94acbd2df2fbb5`).
* The helper names differ from the observation's suggestion: `pages.source_tables` already exists (a glossary term's source tables), so the metric view walk is `mv_yaml.referenced_tables` and the map is `pages.registered_view_map`.
* The `bakehouse3` child keeps its own owner fix (`ae81ddc`, recursive wording in its plan 07); it can move to the helper when it is re-scaffolded or amended.
* Still open after 0.2.5: observation 16 `check_prereqs` `git check-ignore` check, observation 33 field-rename map for copied benchmarks, and the `bakehouse3` child amendment for observation 35.
