# Release 0.2.2

Patch release for SDK `0.2.2` (build 2, owner stop P2-5), following the [release checklist](wheel_publish.md#release-checklist). Run, job and workspace identifiers are in the session summary [2026-12-20_sdk-0.2.2-chain-tokens.md](../sessions/2026-12-20_sdk-0.2.2-chain-tokens.md). Changes: [CHANGELOG](../../CHANGELOG.md#022-build-2-p2-5-2026-12-20).

Date: 2026-12-20. Target: SDK bundle `dev`.

## Steps

| Step | Result |
|---|---|
| `pyproject.toml` version | `0.2.2` |
| full `pytest` (clean `/tmp` copy) | 956 passed, 5 skipped, 0 failed; the 6 new `benchmark` tests fail on 0.2.1 code |
| `ruff check` / `ruff format --check` (`src`, `tests`) | pass |
| live check on a temp copy (child `bakehouse2` agent, 8 chains) | without `params`: `ValueError` before any Genie call; with `params`: 24 turns judged, no `PARSE_SYNTAX_ERROR` |
| `bundle validate --strict -t dev` | pass |
| `bundle plan -t dev` (deploy guard) | 0 to add, 1 to change (`sdk_smoke` job), 0 to delete, 5 unchanged |
| `bundle deploy -t dev` | pass; wheel `genie_ontology_modeled_knowledge_sdk-0.2.2-py3-none-any.whl` built and uploaded; 0 created, 1 changed, 0 deleted |
| `bundle run sdk_release -t dev` | SUCCESS; action `published`; `checks.wheel_content` `[]`; releases after the run: `0.1.1`, `0.1.2`, `0.2.0`, `0.2.1`, `0.2.2` |
| release wheel content | `benchmark.py` in `releases/0.2.2/` equals the commit's source |
| `bundle run sdk_smoke -t dev` | SUCCESS; `__version__` `0.2.2` |
| `publish_skills` run 1 (`sdk_version` `0.2.2`, not a dry run) | 7 skills, 8 changes (each `VERSION`, and `ontology_tuning/SKILL.md`), 0 differences |
| `publish_skills` run 2 (same inputs) | 7 skills, **0 changes**, 0 differences |

Wheel sha256: `5ecb6ca767a4fbf18bb3529f240dc0b2ca5df66dae77d9e0077b1f9496e4f2b5`.

## Notes

* `releases/0.2.1/` is unchanged. The bundle deploy replaced the wheel under `.internal/`, which now holds only 0.2.2.
* The published `ontology_tuning` skill equals the repository file. The genie-build-waves skills in the same schema were not changed (monitor skill hash unchanged).
* Callers that pass `warehouse_id` to `run_chains`, `run_chain` or `run_benchmark` with tokenized `expected_sql` must now pass `params`; without it they raise instead of scoring 0.
