# L200-N — Build 3 Hygiene and Customer-facing Pass (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 3 | **Size:** S | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [build 3 hygiene notes](../research/2026-12-31_build-3-hygiene-notes.md)

## 1. Overview

* Make main CI-green, release 0.2.6, and make the SDK folder customer-facing.
* Framework catch-up is a second, on-hold part of the same build.

## 2. Dependencies

* None for the SDK-only items (start now)
* Framework catch-up items wait for the Level 5 framework PR to merge, then adopt directly (no later pass)

## 3. Design (outline)

* CI: move `ci/github/workflows/*` to repository-root `.github/workflows/` with SDK path filters (same pattern as the access-controls move); move `ci/skills.yaml` to the root location its README names
* Fix mypy in `dashboard.py` `validate_dashboard` (`spec` reused with a different type) and `ruff format tests/test_release.py` before the move so the first CI run is green
* README and PROJECT_MEMORY status: replace the stale 'build 2 in its last wave' line and the old customer-path status; remove the build run id from PROJECT_MEMORY
* Observation 1: move `[tool.databricks.environment]` and `uv.lock` to a developer-only location (recommended) or remove them
* Customer-facing pass: replace the named external monitor agent, internal e-mail addresses, internal host names, run/job ids and personal domain names (inventory in research); add a link-and-pattern check to CI that fails on them
* Bundle variable overrides via Genie Code: each bundle README gets a guided instruction block with the questions Genie Code asks and the answers it writes to the gitignored overrides; no hardcoded host (closes the open community PR on the dev host when the framework bundle follows the same pattern)
* Release 0.2.6 ships the observation-13 wheel guard
* On hold until the Level 5 PR: new `branch` in `docs/plans/waves.json`, setup re-run, run kit docs for session jobs, ledger and BLACKOUT, `run_as` in the vars writer, `owner_decisions` and `rerun_sessions` in the run kit

## 4. Requests and observations closed

* Observations 1, 13, 69, 103 (diagram render freshness check optional)
* Dec 30 review follow-ups 1-5

## 5. Non-functional requirements

* No behaviour change in the SDK library; tests stay green (pytest, ruff, mypy)
* Customer-facing check runs in CI in under a minute

## 6. Testing

* Existing suite; new test for the customer-facing pattern check; CI dry run on the branch

## 7. Deployment and release

* Version bump to 0.2.6 with a release record; wheel published to `releases/0.2.6/`

## Open questions

1. Should the customer-facing pass rewrite historical session summaries, or only redact ids and names (keep history)?
2. Does build 3 also edit the genie-build-waves dev target to close the community PR, or leave that to a framework branch?
3. Observation 1: developer-only location or full removal?
