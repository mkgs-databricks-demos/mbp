# CI for access-controls (staged)

Build sessions write only inside the `access-controls` folder, so repository-root CI files are **staged here** and moved by the owner.

## Files

| Staged file | Moves to (repository root) | What it does |
|---|---|---|
| `ci/github/workflows/access-controls-ci.yml` | `.github/workflows/access-controls-ci.yml` | Runs on pull requests that touch `access-controls/**`. Jobs: `lint` (ruff check + format check), `test` (pytest with a local SparkSession, matrix: PySpark 3.5 and 4.0; `REQUIRE_SPARK=1` so the rule tests fail instead of skipping if Spark cannot start), `bundle-validate` (`databricks bundle validate --strict -t dev` with GitHub OIDC; skipped until the variables below are set) |

## Local equivalents

Run from `examples/abac_policies_bundle` (a copy outside `/Workspace` if pytest hits workspace file system limits):

```bash
pip install "pytest>=8" "pyyaml>=6" "pyspark==3.5.*" "ruff==0.17.8"
ruff check . && ruff format --check .
REQUIRE_SPARK=1 python -m pytest -q -rs     # needs Java 17 for local Spark
```

## Repository variables for `bundle-validate`

| Variable | Value |
|---|---|
| `DATABRICKS_HOST` | Dev workspace URL |
| `DATABRICKS_CLIENT_ID` | Service principal with a GitHub OIDC federation policy for this repository |
| `ACCESS_CONTROLS_CATALOG` | Sandbox catalog the bundle validates against |

## Action pinning rule

Every `uses:` that is not a local path (`./...`) is pinned to the **full 40-hex commit SHA of a reviewed release**, with the release tag in a trailing comment. Same rule and same pins as `genie-ontology-modeled-knowledge-sdk/ci/README.md`:

| Action | Release | Commit |
|---|---|---|
| `actions/checkout` | `v4.4.0` | `11d5960a326750d5838078e36cf38b85af677262` |
| `actions/setup-python` | `v5.6.0` | `a26af69be951a213d495a4c3e4e4022e16d87065` |
| `databricks/setup-cli` | `v1.31.0` | `f4149eb6f0fc4dea80433c0bbdc4b543dbcb9848` |

* Never a tag (`@v4`), a branch (`@main`) or a short SHA.
* To upgrade, change the SHA and the tag comment together, in one reviewed change.
* Java comes from the runner image (`JAVA_HOME_17_X64`), so no `setup-java` action is needed.
* `examples/abac_policies_bundle/tests/test_ci_workflow.py` enforces the pins, the trigger paths, the working directory and `REQUIRE_SPARK`.

## Owner step: move the workflow to the repository root

From the repository root, on a feature branch:

```bash
mkdir -p .github/workflows
git mv access-controls/ci/github/workflows/access-controls-ci.yml .github/workflows/access-controls-ci.yml
git status --short
```

Then `tests/test_ci_workflow.py` checks `<repo root>/.github/workflows/access-controls-ci.yml` instead of the staged copy.
