# Session 56: TPC-H Renamed Bundles Deploy and Registration Check (B13, B30)

## Scope
After the owner's bind (P2-4), prove the renamed TPC-H bundles own the existing resources: `bundle plan` shows no create or delete, deploy both, and run `register_metric_views` so every `register_each_mv` iteration ends SUCCESS with the B30 notebook.

## Context
* [REQUESTS B13](REQUESTS.md#b13-project-specific-bundle-names-for-the-tpc-h-example), [B30](REQUESTS.md#b30-remove-taskvaluesset-from-register_single_mv-supersedes-pr-19); runbook `docs/runbooks/b13_tpch_bundle_rename.md` (session 54).
* Run the pre-deploy check by hand (the B7 guard from session 51 exists as a function; use it on the `bundle plan` JSON).
* Stop `blocked` if the plan shows any create or delete: never deploy over it.

## Tasks
1. `bundle plan -t dev -o json` for both bundles; run `setup_project.deploy_guard`; record the result in `examples/tpch/docs/deployment/b13_rebind.md` (no ids).
2. Deploy the metric-views bundle, run `register_metric_views`; deploy the agents bundle.
3. Confirm the Genie space and job ids are unchanged from before the rename (compare in the session summary only).

## Acceptance Criteria
- [ ] Gate check `rebind_clean`: plan had 0 creates and 0 deletes for both bundles.
- [ ] Gate check `registration_job`: a `register_metric_views` run started in this build run ended SUCCESS with every iteration SUCCESS.

## Owned Paths / Assets
- `examples/tpch/docs/deployment/**`
- `bundle:examples/tpch/ontology-metric-views (target dev)`, `register_metric_views job of examples/tpch/ontology-metric-views (target dev)`, `bundle:examples/tpch/ontology-genie-agents (target dev)`

## Dependencies
- Sessions 49, 51, 54.
