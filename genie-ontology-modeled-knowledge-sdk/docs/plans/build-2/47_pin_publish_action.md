# Session 47: Pin the Publish-Skills Action (B12)

## Scope
Every `uses:` line in `ci/github/workflows/*.yml` is pinned to a reviewed 40-hex commit SHA, and a test fails on an all-zero or missing SHA.

## Context
* [REQUESTS B12](REQUESTS.md#b12-pin-the-publish-skills-action); build-1 review M1.
* The workflows stay staged under `ci/github/workflows/` (moving them to `.github/workflows/` is an owner step at the repository root, outside `build_root`). `ci/README.md` documents that step.
* Find the action's latest release tag and its commit SHA from the action repository (public web or GitHub API, read-only). If no release can be read, stop `blocked` with the lookup you tried; never invent a SHA.

## Tasks
1. Replace `@0000000000000000000000000000000000000000` in `publish-genie-ontology-skills.yml` with the release commit SHA and a `# <tag>` comment; pin any other unpinned `uses:` the same way.
2. New `tests/test_ci_workflows.py`: parse every workflow YAML; every `uses:` that is not a local path has `@<40 hex>` that is not all zeros. Prove it fails on the old placeholder (fixture string).
3. `ci/README.md`: the pinning rule and the owner step to move the workflows, with the exact `git mv` commands.

## Acceptance Criteria
- [ ] Gate check `ci_pinned` passes; the test fails on a placeholder fixture.

## Owned Paths
- `ci/github/**`, `ci/README.md`, `tests/test_ci_workflows.py` (not `ci/skills.yaml`, which `tests/test_skills.py` pins)

## Dependencies
- Build 1 (archived).
