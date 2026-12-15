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
