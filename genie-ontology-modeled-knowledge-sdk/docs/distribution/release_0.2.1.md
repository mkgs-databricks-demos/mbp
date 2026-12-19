# Release 0.2.1

Patch release for SDK `0.2.1` (build 2, owner stop P2-5), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary [2026-12-19_sdk-0.2.1-dashboard-patch.md](../sessions/2026-12-19_sdk-0.2.1-dashboard-patch.md). Changes: [CHANGELOG](../../CHANGELOG.md#021-build-2-p2-5-2026-12-19).

Date: 2026-12-19. Target: SDK bundle `dev`.

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.1` |
| full `pytest` (clean `/tmp` copy, databricks-sdk 0.178.0) | 950 passed, 5 skipped, 0 failed |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 2 to change (`sdk_release`, `sdk_smoke` jobs), 0 to delete, 4 unchanged |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.1-py3-none-any.whl` built and uploaded; 0 created, 2 changed, 0 deleted |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0`, `0.2.1` |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.1` |
| `publish_skills` run 1 (`sdk_version` `0.2.1`, not a dry run) | 7 skills, 7 changes (the `VERSION` file of each), 0 differences |
| `publish_skills` run 2 (same inputs) | 7 skills, **0 changes**, 0 differences |

Wheel sha256: `03829bee2069a456ec039c10cfeb1c7c9d5890b8691fa9ebf13da0921d5d70ea`.

## Notes

* `releases/0.2.0/` is unchanged, so projects pinned to 0.2.0 keep working. The bundle deploy replaced the wheel under `.internal/`, which now holds only 0.2.1; a project whose `P-wheel` prerequisite names the `.internal/` 0.2.0 wheel must move to 0.2.1 (the `bakehouse2` child did).
* Skill content did not change; only each published skill's `VERSION` file moved to `0.2.1`. The genie-build-waves skills in the same schema were not changed.
* The deployed TPC-H dashboard keeps the 0.2.0 counters until its agents bundle is redeployed.
