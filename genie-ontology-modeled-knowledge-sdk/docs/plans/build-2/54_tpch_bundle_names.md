# Session 54: TPC-H Bundle Names and the Bind Runbook (B13)

## Scope
Rename the TPC-H bundles to `tpch-ontology-metric-views` / `tpch-ontology-genie-agents` in their `databricks.yml`, write the owner runbook that binds the existing resources to the renamed bundles, and add a test that every bundle in `examples/` has a project-specific name. No deploy and no bind: the owner binds (P2-4) and session 56 deploys.

## Context
* [REQUESTS B13](REQUESTS.md#b13-project-specific-bundle-names-for-the-tpc-h-example); build-1 customer path row 14 (shared bundle state incident) and its unbind/bind recovery.
* The bundle name sets `workspace.root_path`, so the renamed bundles start with empty state; `bundle deployment bind` must attach the existing register job, schema, volume (if any) and Genie space before the first deploy.

## Tasks
1. Rename `bundle.name` in both TPC-H `databricks.yml` files.
2. `docs/runbooks/b13_tpch_bundle_rename.md`: for each bundle and resource, the exact `databricks bundle deployment bind <resource_key> <id> -t dev --auto-approve` command with placeholders for ids, how to read each id from the old bundle's `bundle summary` (run it in a temp checkout of the commit before the rename), then `bundle plan -t dev` must show 0 creates and 0 deletes; and the line the owner adds to `.local/build-2.json` (`"tpch_rebind": "done"`).
3. `tests/test_examples.py`: every `examples/*/*/databricks.yml` has a bundle name that starts with the example folder name.
4. `examples/tpch/README.md`: new bundle names and the runbook link.

## Acceptance Criteria
- [ ] `bundle validate --strict -t dev` passes for both TPC-H bundles (gate `validate_bundles`).
- [ ] The test passes and fails on the old names.

## Owned Paths
- `examples/tpch/ontology-metric-views/databricks.yml`, `examples/tpch/ontology-genie-agents/databricks.yml`, `examples/tpch/README.md`, `docs/runbooks/**`, `tests/test_examples.py`

## Dependencies
- Session 46 (lint).
