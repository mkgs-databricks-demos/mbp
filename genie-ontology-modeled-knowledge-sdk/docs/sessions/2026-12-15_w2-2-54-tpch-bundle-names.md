# Session 54 (wave 2-2): TPC-H bundle names and the bind runbook (B13)

Run `1052560486948722`, mode `edit`, branch `mg-genie-ontology-build-2-plan`. No deploy, no bind (owner item P2-4, then session 56).

## Problem

The TPC-H bundles used the generic template names `ontology-metric-views` / `ontology-genie-agents`, so a project scaffolded from a pre-`cc19637` template could share TPC-H's deployment state (build-1 intervention log row 14).

## Changes

* `examples/tpch/ontology-metric-views/databricks.yml`: `bundle.name` -> `tpch-ontology-metric-views` (with a comment pointing at the runbook).
* `examples/tpch/ontology-genie-agents/databricks.yml`: `bundle.name` -> `tpch-ontology-genie-agents`.
* `docs/runbooks/b13_tpch_bundle_rename.md` (new): read ids with `bundle summary` from a temporary checkout of the pre-rename commit; clear the local state cache if present; `bundle deployment bind` for `register_metric_views` (job id), `ontology_schema` (`<catalog>.<schema>`) and `tpch_supply_chain_agent` (Genie space id), `-t dev --auto-approve`; `bundle plan -t dev` must show 0 creates / 0 deletes; then add `"tpch_rebind": "done"` to `.local/build-2.json`. Cleanup of the old `~/.bundle/ontology-*/dev` folders only after session 56.
* `tests/test_examples.py` (new): every `examples/*/*/databricks.yml` has a `bundle.name` starting with `<example>-` and not a generic template name; a guard that the glob finds both TPC-H bundles; exact TPC-H names; negative cases (old names, empty, missing dash, another project's prefix).
* `examples/tpch/README.md`: layout rows name the bundles; new "Bundle names" section with the runbook link.

## Decisions

* The TPC-H metric view bundle defines no volume (resources: `ontology_schema`, `register_metric_views`), so the runbook binds three resources and tells the owner to bind a volume too if the old `bundle summary` lists one.
* `genie_parent_path` defaults to `${workspace.root_path}/genie`, which moves with the bundle name. The runbook has the owner set the old value in the gitignored overrides before binding so the space is not moved or recreated. Session 56 should confirm the plan shows no recreate for the Genie space.
* If the CLI refuses to bind a `genie_spaces` resource, the runbook says to stop and leave `tpch_rebind` unset.
* The flat example bundles `examples/dab1_metric_views` / `examples/dab2_genie_agents` sit at `examples/*/databricks.yml`, outside the plan's `examples/*/*/databricks.yml` pattern, so they are not checked.

## Checks (in a /tmp copy, `/tmp/gos-s54`)

* `pytest tests/test_examples.py`: 9 passed.
* Full `pytest`: 533 passed, 2 skipped (run before the final line-wrap fix in `tests/test_examples.py`, which changed formatting only; the file's 9 tests re-passed after it).
* Negative: with the metric view bundle set back to `ontology-metric-views`, 2 tests failed as expected.
* `ruff check` and `ruff format --check` on `tests/test_examples.py`: pass (first run found one E501, fixed). `mypy src`: no issues.
* `bundle validate --strict -t dev`: Validation OK for both TPC-H bundles (agents bundle after the render step), root paths `~/.bundle/tpch-ontology-metric-views/dev` and `~/.bundle/tpch-ontology-genie-agents/dev`.

## Requests

* Owner: REQUESTS B13 lists `docs/usage.md` under Files, but it is outside this session's `owned_paths` and the manifest scope does not name it. `docs/usage.md` already documents project-specific bundle names; optionally add a link to the B13 runbook there.
* Session 56: deploy only after `tpch_rebind: done`, and confirm 0 creates / 0 deletes / no recreate before deploying.

## Files modified

`examples/tpch/ontology-metric-views/databricks.yml`, `examples/tpch/ontology-genie-agents/databricks.yml`, `examples/tpch/README.md`, `docs/runbooks/b13_tpch_bundle_rename.md`, `tests/test_examples.py`.
