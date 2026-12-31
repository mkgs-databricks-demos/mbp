# 2026-12-18 Initial bundle

## Goal
Turn the ABAC policy examples into a deployable bundle under a new top-level `access-controls` section.

## Changes
- New `access-controls/` section: README, `docs/sessions`, `examples/abac_policies_bundle`.
- Bundle: one sequential job (9 tasks), runner notebook, 9 SQL templates, `governed_tags.yml`.
- Policy partition matrix seeded as `security.policy_partition`; inheritance-aware checks as views.

## Decisions
- One governed tag key per regime (`reg_*`, `*_col`, `hipaa_phi`, `entity_key`).
- All policies attach `ON CATALOG ${catalog}` in one sandbox catalog so partitioning is exercised.
- Beta-only statements (DENY, external-agent mask) gated by `include_beta`.

## Verification
- YAML parses; SQL templates split into the expected statement counts.
- NOT yet run: `databricks bundle validate/deploy` (CLI unavailable in the Genie sandbox) and no policy executed in a workspace.

## Follow-ups
- Validate and deploy from the web terminal; test personas per regime.
- Export canvases to `docs/`; add a row to the root README topic table.
- Add pytest checks for template rendering.
