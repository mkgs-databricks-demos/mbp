# CI for the Genie Ontology Modeled Knowledge SDK (staged)

Build sessions write only inside the SDK folder, so repository-root CI files are **staged here** and moved by the owner.

## Files

| Staged file | Moves to (repository root) | What it does |
|---|---|---|
| `ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml` | `.github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml` | Runs on pull requests that touch `genie-ontology-modeled-knowledge-sdk/**`. Jobs: `lint` (ruff check + format check), `typecheck` (mypy), `test` (pytest, matrix: the `databricks-sdk` floor and the latest release; `GENIE_BUILD_WAVES_DIR` points at the repo's `genie-build-waves/`), `bundle-validate` (`databricks bundle validate --strict` on the SDK bundle's three targets and both templates, with GitHub OIDC; skipped until the OIDC variables are set) |
| `ci/github/workflows/publish-genie-ontology-skills.yml` | `.github/workflows/publish-genie-ontology-skills.yml` | Publishes `skills/**` to Unity Catalog with the Unity Gateway `publish-skills` action on pushes to `main` (`production` environment, GitHub OIDC); `workflow_dispatch` defaults to a dry run. Mapping: `<repo root>/skills.yaml`, staged as `ci/skills.yaml` (see [docs/skills/README.md](../docs/skills/README.md)) |

The wheel build step is added in build 1 by session 23.

## Local equivalents

Run from the SDK folder (a copy outside `/Workspace` if pytest hits workspace file system limits):

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check .
mypy src
GENIE_BUILD_WAVES_DIR=../genie-build-waves python -m pytest -q -rs
```

Lint scope is set by `[tool.ruff] extend-exclude` in `pyproject.toml` (build 2, B33: `src/`, `tests/`, notebooks, templates, examples and skills are linted; docs and generated output are not).

## Action pinning rule

Every `uses:` in `ci/github/workflows/*.yml` (and, after the move, in these two files under `.github/workflows/`) that is not a local path (`./...`) is pinned to the **full 40-hex commit SHA of a reviewed release**, with the release tag in a trailing comment:

```yaml
- uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
```

* Never a tag (`@v4`), a branch (`@main`) or a short SHA: tags and branches can be moved to other code. Never the all-zero placeholder.
* Look the SHA up read-only from the action repository (the release tag's commit, for example `GET /repos/<owner>/<repo>/tags`), and confirm the step's `with:` inputs against the action's `action.yml` at that SHA.
* To upgrade, change the SHA and the tag comment together, in one reviewed change. Stay on the same major version unless the change says why.
* `tests/test_ci_workflows.py` enforces this (40-hex, not all zeros, tag comment present, `publish-skills` inputs) and fails on the build-1 placeholder.

Current pins (looked up 2026-12-15):

| Action | Release | Commit |
|---|---|---|
| `actions/checkout` | `v4.4.0` | `11d5960a326750d5838078e36cf38b85af677262` |
| `actions/setup-python` | `v5.6.0` | `a26af69be951a213d495a4c3e4e4022e16d87065` |
| `actions/upload-artifact` | `v4.6.2` | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| `databricks/setup-cli` | `v1.31.0` (tag; the repository publishes tags, not GitHub releases) | `f4149eb6f0fc4dea80433c0bbdc4b543dbcb9848` |
| `databricks/unity-gateway/actions/publish-skills` | `v0.2.3` | `c2f900b18728f999cc5401917d00ca069c89a3a9` |

## Owner step: move the workflows to the repository root

Build sessions never run Git, so the owner moves the staged workflows in one commit on a feature branch (not `main`), from the repository root:

```bash
mkdir -p .github/workflows
git mv genie-ontology-modeled-knowledge-sdk/ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml .github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml
git mv genie-ontology-modeled-knowledge-sdk/ci/github/workflows/publish-genie-ontology-skills.yml .github/workflows/publish-genie-ontology-skills.yml
git status --short
```

* Then run `python -m pytest -q tests/test_ci_workflows.py` from the SDK folder: it now checks `<repo root>/.github/workflows/` and must pass (not skip).
* The publish workflow also needs `<repo root>/skills.yaml`: move `ci/skills.yaml` as [docs/skills/README.md](../docs/skills/README.md) describes, in the same change that points `tests/test_skills.py` (which reads `ci/skills.yaml`) at the new path. Until then the publish job would fail at the action's mapping step, so keep the publish workflow staged or publish with `notebooks/publish_skills`.
* Set the publish workflow's repository variables and the `production` environment before the first push to `main` (header of the workflow file).

## databricks-sdk floor

`pyproject.toml` pins `databricks-sdk>=0.171.0,<1`. The floor is the latest release at the last review (0.171.0, 2026-11-30), raised from 0.45.0, the first release that has every `WorkspaceClient` method the SDK calls (the table below). `tests/test_sdk_services.py` checks those methods, and the CI `test` matrix runs it on the floor and the latest release. Keep the floor, the matrix entry and this section in sync.

Evidence: each release below was installed and the attributes probed on a `WorkspaceClient` (no network calls). 0.40.0 was the earliest release probed, so "<= 0.40.0" means present in every probed release.

| API used | Where | First probed release with it |
|---|---|---|
| `w.genie.start_conversation_and_wait` | `benchmark` | <= 0.40.0 |
| `w.genie.get_message_attachment_query_result` | `benchmark` | **0.45.0** (missing in 0.44.0) - sets the floor |
| `w.statement_execution.execute_statement` | `benchmark` | <= 0.40.0 |
| `w.catalogs.get`, `w.schemas.get`, `w.schemas.list`, `w.tables.get`, `w.tables.list` | `config` | <= 0.40.0 |
| `w.files.list_directory_contents` | `config` | <= 0.40.0 |
| `w.api_client.do` | `pages` (UC Pages REST), Genie eval-runs and skills APIs with no SDK wrapper | <= 0.40.0 (no floor needed) |

Upper bound: `<1` (next major).

## Owner setup (P1-7)

1. Move the workflow files to `.github/workflows/` at the repository root ([owner step above](#owner-step-move-the-workflows-to-the-repository-root)).
2. Create a service principal for CI in the dev workspace and a GitHub OIDC federation policy for this repository (no stored secret).
3. Set repository variables `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID` (the service principal's application id). `bundle-validate` runs only when both are set.
4. Grant the service principal what `bundle validate` needs (workspace access and `USE CATALOG` on the catalogs the placeholder overrides name, if any).
5. Branch protection on `main`: require the `lint`, `typecheck` and `test` checks (and `bundle-validate` once OIDC is configured).
