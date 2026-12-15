# Session 52 (wave 2-2): Scaffold: Valid Agents Bundle, Merge on force, SDK Version (B34, B40 item 1, B14)

Mode: edit. Plan: [build-2/52](../plans/build-2/52_scaffold_fixes.md). Build run `1052560486948722`. Status: pass.

## Problems and root causes

* **B34:** the template `resources/genie_agents.yml` defined an `ontology_agent` entry whose `file_path` points at `.rendered/ontology_agent.geniespace.json`. Scaffold already skipped the placeholder agent file, so a fresh project had a resource entry with no source and `bundle validate` failed until curation rewrote the file.
* **B40 item 1:** `scaffold_project(force=True)` overwrote `sdk_config.json` from the passed config, dropping keys the inputs did not carry (`pages_domain_id`, `skills`, any extra key).
* **B14 (scaffold part):** the SDK version was only a token in the PROJECT_MEMORY status line; the scaffold report did not carry it.

## Changes

1. `templates/ontology-genie-agents/resources/genie_agents.yml`: `genie_spaces: {}`, with the per-agent entry shape kept as a comment for curation. CLI experiment first (v1.31.0): both `genie_spaces: {}` and a comment-only file pass `bundle validate --strict -t dev`; the explicit empty map was chosen.
2. `scaffold.py`:
   * With `force`, an existing `sdk_config.json` that parses as a JSON object is merged (`_merge_config`): keys given in `cfg` win (all keys of a dict input plus `sdk_distribution`; every serialized key for an `SdkConfig` input), existing keys not given are kept, in their original order, and listed in the new `ScaffoldReport.kept_keys`. A defaulted key the caller did not give (for example `max_metric_views_per_agent`) keeps the file's value. An unparseable file is replaced as before. Without `force` nothing changed (skipped).
   * `ScaffoldReport.sdk_version` (same value as the `{{sdk_version}}` token: `pyproject.toml` version, else `__version__`); both new fields are in `to_dict()`.
   * New `sdk_memory_section()`: the scaffolded `PROJECT_MEMORY.md` gets an `## SDK` section with the version and `sdk_distribution` (before the skills section). `templates/run/PROJECT_MEMORY.md` is not owned by this session, so the section is appended by scaffold, like the skills section.
   * Docstrings and `--force` help say `sdk_config.json` is merged, not replaced. `sdk_memory_section` and `skills_memory_section` added to `__all__`.
3. `templates/ontology-genie-agents/README.md`: layout row, validate note (a fresh bundle validates with only the overrides file) and the "Adding an agent" steps for the empty map.
4. Tests:
   * `tests/test_scaffold.py`: empty `genie_spaces` in a fresh project; merge on force keeps `pages_domain_id`, `skills` and an extra key while a given key wins, report lists kept keys, second forced run is stable; defaulted key keeps the file's value; no-force skip; unparseable file replaced; `sdk_version` in report and memory. The existing no-placeholder test still passes.
   * `tests/test_template_agent_bundle.py`: template has no agent entries; one resource per non-placeholder agent file (the placeholder is excluded via `scaffold.PLACEHOLDER_FILES`); a fresh-scaffold fixture with a dev overrides fixture checks no agent files, empty map and every required variable resolved; an opt-in live test runs `databricks bundle validate --strict -t dev` on the fresh bundle when `GOS_BUNDLE_VALIDATE=1` and the CLI is on `PATH` (`GOS_AGENTS_DEV_OVERRIDES` can point at a real overrides file; values are never printed). It is skipped by default so the gate's pytest does not need workspace auth.

## Decisions

* Kept the template's `agents/ontology_agent.geniespace.json` (sessions do not delete files; plan context). It has no resource entry and is never copied. README calls it a reference sample.
* `sdk_config.json` key `sdk_version` is left to session 57 (schema `additionalProperties: false`, owned there).
* `kept_keys` lists every existing key the inputs did not give, including defaulted ones; given keys are not listed.

## Checks (run from a `/tmp` copy of build_root)

| Check | Result |
|---|---|
| `pytest tests/test_scaffold.py tests/test_template_agent_bundle.py` with `GOS_BUNDLE_VALIDATE=1` | pass, 45 passed (live CLI test included) |
| Live CLI test with the real TPC-H dev agents overrides (`GOS_AGENTS_DEV_OVERRIDES`) | pass |
| Full `pytest` (after `pip install databricks-sdk>=0.171.0,<1`; the serverless image has 0.122.0 and `test_installed_sdk_meets_floor` fails without it) | pass, 583 passed, 1 skipped |
| `ruff check` / `ruff format --check` on the 3 changed Python files | pass |
| `ruff check .` repo-wide | 3 errors, none in this session's files: `setup_project.py` F401 x2 (session 51, in flight), `release.py` E501 (session 50, in flight) |
| `mypy src` (with databricks-sdk >= 0.171) | pass |
| `fresh_scaffold_validates`: `scaffold_project` into `/tmp/fresh52`, real dev overrides copied in, `databricks bundle validate --strict -t dev` | pass (`Validation OK!`), no `*.geniespace.json` in `agents/` |
| `bundle validate --strict -t dev` on the template folder (existing gitignored overrides) | pass |

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/scaffold.py`
* `templates/ontology-genie-agents/resources/genie_agents.yml`
* `templates/ontology-genie-agents/README.md`
* `tests/test_scaffold.py`
* `tests/test_template_agent_bundle.py`

## Owner steps and requests

* **Owner:** delete `templates/ontology-genie-agents/agents/ontology_agent.geniespace.json` if the template should carry no sample agent (B34 "delete the placeholder"). Then also drop the last-paragraph sentence about the reference sample in `templates/ontology-genie-agents/README.md`; `scaffold.PLACEHOLDER_FILES` and the tests keep working either way (`test_placeholder_agent_not_copied` asserts the template file exists, so update or drop that assertion in the same change).
* For session 51 (`setup_project.py`, guided notebook): `ScaffoldReport.to_dict()` now has `kept_keys` and `sdk_version`; the notebook can show them after a forced re-scaffold.
* For session 57: write `sdk_version` into `sdk_config.json` from `ScaffoldReport.sdk_version` once the schema has the key.
* Not covered here (other owners): B34 curation text in `skills/ontology-agent-curation/SKILL.md` and `templates/run/plans/08_agent_curation.md` (replace the empty map with one entry per agent file), and `docs/usage.md`.
