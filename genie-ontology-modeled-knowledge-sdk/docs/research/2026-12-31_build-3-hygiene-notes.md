# Build 3 Hygiene: Notes and Options

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research for build 3 (hygiene and customer-facing pass)

## Observation 1: `[tool.databricks.environment]` and `uv.lock`

`pyproject.toml` carries `[tool.databricks.environment]` (`environment_version = '6'`) and the SDK folder ships `uv.lock`. Since then the workspace editor's project-environment sync fails for the SDK folder in a sparse checkout ("Project directory `.` does not exist").

| Option | For customers | Against |
|---|---|---|
| A. Remove both | Plain wheel project; pip and serverless notebooks work as documented; no editor sync surprise | Loses a pinned editor environment for SDK developers |
| B. Keep both, document | Reproducible developer environment | Customers inherit a failing editor sync in sparse or nested checkouts |
| C. Move the environment table and lock to a developer-only location (for example `dev/`), keep the wheel project clean | Customers get A; SDK developers keep a lock | One more folder to maintain |

Recommendation: **C** (or A if the developer lock is not used). The wheel, the bundles and the notebooks never read the lock.

## CI move

Repository-root `.github/workflows/` exists on main and holds only the access-controls workflow (moved by the access-controls PR). The SDK's two workflows are still staged in `ci/github/workflows/` and `ci/skills.yaml` is staged in `ci/`. Move them with path filters (`genie-ontology-modeled-knowledge-sdk/**`) so the SDK CI runs only on SDK changes, as the access-controls workflow does. Fix first, so the moved CI is green on its first run: mypy in `dashboard.py` `validate_dashboard` (a local `spec` reused with a different type near lines 1053-1054) and `ruff format` on `tests/test_release.py`.

## Customer-facing pass: inventory (2026-12-31 scan of the SDK folder)

| Pattern | Files | Action |
|---|---|---|
| Named external monitor agent | 22 | Replace with "external monitor" |
| Internal e-mail addresses | 8 | Remove or replace with `<owner>` |
| Internal workspace host names | 2 | Replace with `<workspace-host>` |
| 15-16 digit run or job ids in markdown | 134 | Move ids to a gitignored local log or replace with `<run>`; PROJECT_MEMORY's own rule says ids belong outside it |
| Personal Discover domain names | 6 | Replace with `<pages_domain>` |

The hardcoded development host flagged by the open community PR lives in the genie-build-waves bundle (outside this SDK folder); the fix is the same pattern: bundle variables set through guided Genie Code instructions.

## Bundle variable overrides through Genie Code instructions

Instead of committed values or a host in `databricks.yml`, each bundle README gets a "Set your overrides with Genie Code" section: a short instruction block the user pastes into Genie Code, with the questions Genie Code asks (workspace, catalog, schema, warehouse, curator group, run-as) and the answers it writes to the gitignored `variable-overrides.json`. Setup's `check_prereqs` already reports missing overrides; it will point to the section.

## Release 0.2.6

Ships the obs-13 wheel immutability guard fix (compare wheel content, not zip bytes) plus the hygiene fixes. No feature change.

## Sources

* `docs/build-2-observations.md` rows 1, 13, 69
* genie-build-waves manifest schema (session and task rules)
