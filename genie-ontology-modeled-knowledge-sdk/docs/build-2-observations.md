# Build-2 Observations

Consolidated skill gaps, template fixes and platform limits that the build-2 sessions (46-82) reported in their session summaries ([docs/sessions/](sessions/INDEX.md)). Session 83 completes this list from those summaries; rows added by the owner before session 83 are marked with source `owner`.

Types (same as builds 0 and 1):

* **skill gap**: a `skills/ontology-*` skill is missing a rule, pattern or check.
* **template fix**: a change to SDK code (`src/genie_ontology_modeled_knowledge_sdk/`), a bundle template, the run kit, the guided notebook or the TPC-H example.
* **platform limit**: a Databricks platform or tooling behavior the SDK has to work around.

Status: **fixed** (closed during build 2, keep the test), **documented** (worked around in docs, code change still open), **open** (proposed for build 3).

## Observations (sessions 46-82)

| # | Source session | Observation | Type | Status | Proposed build-3 change |
|---|---|---|---|---|---|
| 1 | owner (2026-12-15, [hand-off summary](sessions/2026-12-15_build-2-deploy-and-devin-handoff.md)) | Since `[tool.databricks.environment]` (`environment_version = '6'`) was committed to `pyproject.toml` with `uv.lock`, the workspace editor's project-environment sync (`uv sync --project <SDK root>`) fails with "Project directory `.` does not exist". The same `uv sync` as a dry run from serverless compute resolves cleanly, so the project files are valid; the lock file lists the project as `editable = "."`. Build jobs are not affected (waves 2-0..2-3 passed lint and pytest after the change). | platform limit | open | Decide whether the SDK root should carry `[tool.databricks.environment]` at all: remove it (and `uv.lock`) in a session that owns `pyproject.toml`, or keep it and document the editor limit |
| 2 | owner (2026-12-18, [hand-off summary](sessions/2026-12-15_build-2-deploy-and-devin-handoff.md)) | Plan ordering: the wave 2-7 gate check `dashboard_file` runs `EXPLAIN` on every TPC-H dashboard dataset against the **registered** metric views, but session 66 (same wave) changed the TPC-H metric view YAML (`Order Year` on the fulfillment view) and re-registration is session 73 (wave 2-12). The gate failed 6/7 until the owner ran the TPC-H registration job. | template fix | documented | Build planner rule: a gate that checks registered objects must come after the session that registers them, or the wave must re-register first; alternatively `EXPLAIN` against the committed YAML |
| 3 | 62 | Genie Code runner tools cannot write a `.lvdash.json` with content in a Git folder: the path is a dashboard object, `dashboards_write` rejects token SQL (`${...}`), file tools cannot edit the object, and a Lakeview `PATCH` does not change the Git file. The owner imported the rendered file with the workspace import API (format `AUTO`), which round-trips byte for byte. | platform limit | documented | Give dashboard-writing sessions an approved workspace-import path, or have the integrator import rendered `.lvdash.json` files |
| 4 | 77 (owner, 2026-12-18) | B28 KPI agreement could not run end to end. Three sessions each built one part and nothing joined them: the generator (session 62) made only bar and line widgets; `benchmark.kpi_tiles` (session 70) counts only `counter` widgets; and no benchmark question had a `tile:` tag. Also, `kpi_agreement_rate` returned 1.0 with no tiles, which looks like full agreement. Wave 2-15 failed with `kpi_agreement.md` missing. Owner fix: the generator adds an Overview page with one counter per metric view (its first measure not already shown) on an ungrouped `ds_<view>_kpi` dataset; the rate is `None` (not tested) with no tiles; session 77 writes tagged tile questions. | template fix | fixed in build 2 | Build planner rule: when a feature spans sessions (generator, reader, benchmark), give one session an end-to-end acceptance test on the example domain, and fail a check that compares nothing instead of passing it |
