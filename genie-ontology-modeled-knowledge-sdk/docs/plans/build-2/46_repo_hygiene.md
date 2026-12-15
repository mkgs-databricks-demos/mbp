# Session 46: Repo Hygiene: Lint Coverage, sync.exclude, Plan Index (B33)

## Scope
Ruff covers `notebooks/`, `templates/`, `examples/` and `skills/`; `setup_sdk.ipynb` is in the SDK bundle's `sync.exclude`; `docs/plans/INDEX.md` shows the current `upsert_pages` signature.

## Context
* [REQUESTS B33](REQUESTS.md#b33-repo-hygiene-lint-coverage-syncexclude-stale-plan-index); build-1 observations rows 1 and 24.
* This is the first build-2 session: every later session works under the wider lint, so fix what it reports here rather than suppressing it broadly.
* Notebooks are `.ipynb`; ruff lints them natively. Databricks globals need `builtins`.

## Tasks
1. `pyproject.toml` `[tool.ruff]`: add `builtins = ["spark", "dbutils", "display", "displayHTML"]`; remove `notebooks`, `templates`, `examples`, `skills` from `extend-exclude`. Keep `.databricks`, `.rendered`, `build`, `dist` excluded.
2. Run `ruff check .` and `ruff format --check .`; fix findings in place. A finding that cannot be fixed without changing behavior gets a line-level `# noqa: <code>  <reason>`; no file-level or rule-level ignores. Lint fixes never change a version, constant, schema or public signature: setup warns that this session owns the sources of 11 tests it does not own, so a fix that would change pinned behavior is recorded as a request instead.
3. Root `databricks.yml`: add `notebooks/setup_sdk.ipynb` to `sync.exclude` next to `init_ontology_project.ipynb`.
4. `tests/test_sdk_bundle.py`: a test that `sync.exclude` lists both notebooks.
5. `docs/plans/INDEX.md`: replace the build-0 `upsert_pages` signature with the current one from `pages.py` (read it; do not edit `pages.py`).

## Acceptance Criteria
- [ ] `ruff check .` and `ruff format --check .` pass with the four folders linted (gate check `lint`).
- [ ] `pytest` passes, including the new `sync.exclude` test.
- [ ] `docs/plans/INDEX.md` matches `pages.upsert_pages`.

## Owned Paths
- `pyproject.toml`, `databricks.yml`, `tests/test_sdk_bundle.py`, `docs/plans/INDEX.md`
- Lint-only edits: `notebooks/**`, `templates/**`, `examples/**`, `skills/**`, `src/**`

## Dependencies
- Build 1 (archived).
