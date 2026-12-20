# Release 0.2.3

Patch release for SDK `0.2.3` (build 2, owner stop P2-5), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary [2026-12-20_sdk-0.2.3-run-mode.md](../sessions/2026-12-20_sdk-0.2.3-run-mode.md). Changes: [CHANGELOG](../../CHANGELOG.md#023-build-2-p2-5-2026-12-20).

Date: 2026-12-20. Target: SDK bundle `dev`. Reason (owner): the customer-path preview run `bakehouse3` must record the benchmark run mode of every evaluation (build-2 observation 19).

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.3` (also `uv.lock`, `tests/test_version.py`, `tests/test_config.py`, metric-views template `sdk_version` default) |
| full `pytest` (clean `/tmp` copy) | 963 passed, 5 skipped, 0 failed |
| `ruff check` / `ruff format --check` (`src`, `tests`) | pass |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 1 to change (`sdk_smoke` job), 0 to delete, 5 unchanged |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.3-py3-none-any.whl` built and uploaded; 0 created, 1 changed, 0 deleted |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0`, `0.2.1`, `0.2.2`, `0.2.3` |
| release wheel content | all 19 Python files equal the commit's `src/`; `execution_mode` present in `benchmark.py` |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.3` |
| `publish_skills` run 1 (`sdk_version` `0.2.3`, not a dry run) | 7 skills, 8 changes (each `VERSION`, and `ontology_tuning/SKILL.md`), 0 differences |
| `publish_skills` run 2 (same inputs) | 7 skills, **0 changes**, 0 differences |

Wheel sha256: `003c194bf5b16ec2bfceade589dd71c0d79595d191653218ba240b5c9b640dc9`.

## Notes

* `releases/0.2.2/` is unchanged.
* No live Genie evaluation was run for this release: the change only sends `execution_mode` (default `chat`, the server default every build-2 run already used) and records it. The first live use is `bakehouse3`.
* Callers that pass an unknown `execution_mode` to `run_eval` now raise `ValueError` before a run starts.
