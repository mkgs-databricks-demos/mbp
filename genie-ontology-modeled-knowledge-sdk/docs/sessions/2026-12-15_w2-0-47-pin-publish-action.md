# Session 47 (wave 2-0): Pin the Publish-Skills Action (B12)

Build run `173649657388773`, branch `mg-genie-ontology-build-2-plan`, mode `edit`. Plan: [build-2/47](../plans/build-2/47_pin_publish_action.md). Status: **pass**.

## Problem

`ci/github/workflows/publish-genie-ontology-skills.yml` used `databricks/unity-gateway/actions/publish-skills@0000000000000000000000000000000000000000` (build-1 review M1), and every other `uses:` in both staged workflows was a moving tag or branch (`@v4`, `@v5`, `@main`).

## Lookup (read-only, GitHub API through the GitHub connector)

| Action | Release | Commit | How it was checked |
|---|---|---|---|
| `databricks/unity-gateway/actions/publish-skills` | `v0.2.3` (latest release, published 2026-12-14, not prerelease) | `c2f900b18728f999cc5401917d00ca069c89a3a9` | latest release + tag list; `actions/publish-skills/action.yml` read at that SHA |
| `actions/checkout` | `v4.4.0` (latest v4 release) | `11d5960a326750d5838078e36cf38b85af677262` | tag list (`v4` points to the same commit); release v4.4.0 read |
| `actions/setup-python` | `v5.6.0` (latest v5 release) | `a26af69be951a213d495a4c3e4e4022e16d87065` | tag list (`v5` = same commit); releases list |
| `actions/upload-artifact` | `v4.6.2` (latest v4 release) | `ea165f8d65b6e75b540449e92b4886f43607fa02` | tag list; releases list |
| `databricks/setup-cli` | `v1.31.0` (latest tag; the repo publishes no GitHub releases) | `f4149eb6f0fc4dea80433c0bbdc4b543dbcb9848` | tag list; `action.yml` read at that SHA |

## Changes

* Both workflows: every `uses:` pinned to the SHA above with a `# <tag>` comment; header note pointing to the pinning rule. Major versions kept (no behavior change intended). checkout v4.4.0's breaking backport (`allow-unsafe-pr-checkout`) affects only `pull_request_target`, which these workflows do not use.
* `publish-genie-ontology-skills.yml`: the input `mapping:` was not an input of the action (its `action.yml` at the pinned SHA has `mapping-file`, `skills-directory`, `target-schema`, `source-directory`, `dry-run`, `prune-files`, `workers`); renamed to `mapping-file: skills.yaml`. The build-1 TODO asked to confirm the input names. `dry-run` evaluates to `true`/`false` as the action requires. TODO removed.
* New `tests/test_ci_workflows.py` (17 tests): every non-local `uses:` has a lowercase 40-hex SHA that is not all zeros (docker refs need a sha256 digest), every `uses:` line has a tag comment, the YAML walk and the line scan see the same number of `uses:`, the build-1 placeholder fixture fails, tag/branch/short-SHA refs fail, and the publish step's inputs are a subset of the action's inputs. It checks the staged folder, or `<repo root>/.github/workflows/` after the owner move; it skips only in an SDK copy with neither.
* `ci/README.md`: publish workflow row in the files table, the action pinning rule with the current pins, the owner move step with exact `git mv` commands, the `skills.yaml` / `tests/test_skills.py` caveat, and the lint-scope line updated to B33 (session 46 owns `pyproject.toml`).

## Checks

| Check | Result |
|---|---|
| `pytest tests/test_ci_workflows.py` from a `/tmp` copy | pass, 17 passed, 0 skipped |
| Same test with the workflows moved to a simulated `<repo>/.github/workflows/` | pass, 17 passed |
| Same test in a copy with neither location | 13 passed, 3 skipped (expected) |
| `workflow_problems` on the HEAD version of the publish workflow | fails as required (all-zero SHA, `@v4`/`@v5`, missing comments) |
| `ruff check` + `ruff format --check` on the new test | pass |
| Full suite from a `/tmp` copy (gate command) | 524 passed; a first run failed only `test_sdk_services::test_installed_sdk_meets_floor` because the scratch compute had databricks-sdk 0.122.0; with `databricks-sdk>=0.171.0,<1` installed all 524 pass |
| `bundle validate` | skipped: no YAML bundle file touched |

## Requests

* Owner: `docs/skills/README.md` line 19 still says "Owner: pin the action to a reviewed SHA (`TODO(owner)` in the file) and check its input names"; now done, update that cell.
* Owner: before moving `ci/skills.yaml` to `<repo root>/skills.yaml`, point `tests/test_skills.py` (`MAPPING = SDK_ROOT / "ci" / "skills.yaml"`) at the new path in the same change; the publish workflow's `hygiene` job runs that test.

## Decisions and assumptions

* Pinned within the current major of each action rather than upgrading to the newest majors (checkout v7, setup-python v7, upload-artifact v7): scope is pinning, not upgrading.
* `databricks/setup-cli` has only tags, so the newest tag stands in for a release.
* No Git commands that change state were run (read-only `status`, `grep`, `ls-files`, `show`).

## Files

* `ci/github/workflows/publish-genie-ontology-skills.yml`
* `ci/github/workflows/genie-ontology-modeled-knowledge-sdk-ci.yml`
* `ci/README.md`
* `tests/test_ci_workflows.py` (new)
