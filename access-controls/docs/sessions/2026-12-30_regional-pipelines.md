# 2026-12-30 - Regional pipelines (EMEA, Middle East, US federal)

Matthew Giglia | Field Engineering

## Done
- Added three SDP pipelines and jobs to `examples/abac_policies_bundle`: `emea_transfer_gate`, `me_residency`, `usfed_doj_gate`,
  with shared helpers in `src/pipelines/common/regional.py`, per-region YAML configs, SQL 12-20 and `src/seed_regional_sample.py`.
- Extended shared SQL: GDPR transfer register tables (00), register-aware `gdpr_transfer_gate()` (05), `reg_doj` partition row (18).
- New variables: `emea_catalog`, `me_catalog`, `me_country`, `me_residency`, `usfed_catalog`; runner substitutes them.
- New governed tags: `reg_doj`, `residency`, `privacy`.
- Matching pipeline card added to the US federal tab of the artifact; Regulation explorer now built from the regional tabs.
- Checked in the sandbox: every .py parses, every .yml loads, configs resolve with no unreplaced variables, and the vendor
  access rule returns the expected result on fictional vendors (India vendor allowed below threshold, blocked once bulk
  thresholds apply without CISA attestation; Singapore vendor with a China parent blocked; self-approved entry blocked).

## Not done / next
- `databricks bundle validate / deploy / run` for the three jobs (CLI unavailable in the Genie sandbox).
- Verify the items under "Not yet validated" in the bundle README.
- Persona tests: third-country entity via the transfer register, in-country vs out-of-country users, vendor principals.
- Commit on `mg-access-controls` (still untracked).

## Follow-up (same day): tests, persona notebook, root README
- Moved the regional rules into `src/pipelines/common/rules.py`; the three pipelines now call them.
- Added `pyproject.toml` (pytest config) and `tests/`: `test_regional_configs.py` (56 static checks, no Spark) and
  `test_regional_rules.py` (9 rule tests; local Spark or Databricks Connect, otherwise skipped).
  In the Genie sandbox: 56 passed, 9 skipped under pytest; the 9 rule tests passed when run against the sandbox Spark session.
- Added `src/persona_tests_regional.py` (setup by governance, check by each persona) and README sections for tests and persona tests.
- Added the access-controls row to the repo root README.

## Follow-up (same day): CI workflow
- Staged `access-controls/ci/github/workflows/access-controls-ci.yml` (lint, test matrix PySpark 3.5/4.0 with `REQUIRE_SPARK=1`,
  OIDC-gated `bundle validate`) and `access-controls/ci/README.md` (owner move step, pins, repository variables).
- Added `tests/test_ci_workflow.py`, ruff config (explicit rule set) in `pyproject.toml`, and ran `ruff format` on the bundle.
- Sandbox: ruff check and format check pass; pytest 61 passed, 9 skipped (no local Spark); rule tests 9/9 against the sandbox Spark.
- Owner step: `git mv access-controls/ci/github/workflows/access-controls-ci.yml .github/workflows/access-controls-ci.yml`.

## Follow-up (same day): consistency review
- Artifact: EMEA card now extends the existing gdpr_transfer_gate() with the register (no second row filter, no new reg_gdpr
  values) and puts aggregates in an untagged reporting catalog; Middle East card uses the bundle's me_* schemas, me_gov tables,
  privacy = pdpl_personal WHEN clause and bundle variables; builder includes reg_doj; Regulation explorer builds Texas cards
  from the Texas tab too (31 regimes).
- Bundle: every reg_* row-filter policy in 01-07 now also excludes reg_doj; hipaa_lds_requires_dua excludes every other regime;
  EMEA aggregates moved to emea_reporting (untagged); pdpl_col added to governed_tags.yml; static test now covers SQL 01-20.
- Sandbox: ruff clean; pytest 73 passed, 9 skipped; rule tests 9/9.

## Follow-up (same day): HTML version
- Added `access-controls/fine-grained-access-control-best-practices.html`: a standalone, offline HTML export of the Genie
  artifact (same template and logic, run by a small embedded renderer; no external dependencies). Linked from the
  access-controls README. Checked in node with a stub DOM: all 10 tabs render, 186 controls clicked without errors,
  no unresolved template values, SVG elements namespaced. Not yet opened in a real browser.
- Regenerate it after artifact changes (it is a snapshot, not linked to the artifact).

## Follow-up (same day): presenter notes and clean HTML
- Presenter notes in the Genie artifact are now generic for any Databricks presenter (no first-person or personal history).
- The HTML version no longer contains presenter notes: the notes panels and toggle are removed from the page, and the note
  text is stripped from the embedded logic. Pipeline-view notes (technical content) are kept.
- Scanned the HTML and the whole access-controls folder for customer names and internal references: none found. The only
  person named is the author line.
- Checked in node with a stub DOM: 10 tabs, 182 controls clicked, no errors, no unresolved values, no presenter-note text.

## Follow-up (same day): research export
- Exported the regulatory landscape research (v0.3) to `docs/regulatory-landscape-research.md` and linked it from the README.
- Removed internal references: the internal compliance-matrix column in the TX-RAMP table, the internal source line, the
  internal team and channel in open questions, and the anonymised customer escalation (rewritten as general Azure
  admin-inheritance guidance). "Before each deal" wording made neutral. All 122 public source links kept.

## Follow-up (same day): illustrative-only notice
- Added an "Illustrative examples only: not deployed" notice to the access-controls README (top, and on the bundle row)
  and to the bundle README. Nothing in `examples/` has been validated, deployed or run in a workspace.

## Follow-up (same day): CI workflow moved
- Moved the workflow from `access-controls/ci/github/workflows/` to `.github/workflows/access-controls-ci.yml` and updated
  its header, `ci/README.md` and the bundle README. `tests/test_ci_workflow.py` now reads the repo-root copy.
- Prepared a corrected commit message for 49ada88 (subject + body); the amend and force-push are run by the owner.
