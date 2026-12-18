# Runbook: bind the existing TPC-H resources to the renamed bundles (B13)

Owner runbook for build-2 owner item **P2-4** (wave 2-4 deploys right after it). Request: [B13](../plans/build-2/REQUESTS.md#b13-project-specific-bundle-names-for-the-tpc-h-example).

## Why this is needed

Build 2 session 54 renamed the TPC-H bundles:

| Bundle folder | Old `bundle.name` | New `bundle.name` |
|---|---|---|
| `examples/tpch/ontology-metric-views` | `ontology-metric-views` | `tpch-ontology-metric-views` |
| `examples/tpch/ontology-genie-agents` | `ontology-genie-agents` | `tpch-ontology-genie-agents` |

The bundle name sets `workspace.root_path` (dev: `~/.bundle/<bundle.name>/dev`) and therefore the deployment state. The renamed bundles start with **empty state**: a plain `bundle deploy` would create a second registration job, try to create the schema again and create a duplicate Genie space. Bind the existing resources first, check the plan, and only then deploy (session 56).

This is the same unbind/bind pattern as the build-1 customer path recovery (intervention log row 14). Do every step from the web terminal (or a local checkout) as the developer who owns the existing TPC-H dev deployment, with the same CLI profile as before. Use the `dev` target only.

## Resources to bind

| Bundle | Resource key | Type | Id to bind |
|---|---|---|---|
| `tpch-ontology-metric-views` | `register_metric_views` | job | numeric job id |
| `tpch-ontology-metric-views` | `ontology_schema` | schema | full name `<catalog>.<schema>` (dev: the dev-prefixed schema) |
| `tpch-ontology-genie-agents` | `tpch_supply_chain_agent` | Genie space | space id |

The TPC-H metric view bundle defines no volume; if `bundle summary` in step 1 lists one, bind it the same way with its resource key and full name `<catalog>.<schema>.<volume>`.

## 1. Read the existing ids from the old bundles

Run `bundle summary` in a temporary checkout of the commit **before** the rename, so the CLI reads the old bundle's state under the old `root_path`. Do not switch the branch of the shared build Git folder.

```bash
# <pre_rename_commit>: the parent of the commit that renamed the bundles
# (git log --oneline -- examples/tpch/ontology-metric-views/databricks.yml).
git worktree add /tmp/tpch-pre-rename <pre_rename_commit>

# The overrides are gitignored: copy them into the temp checkout.
for b in ontology-metric-views ontology-genie-agents; do
  mkdir -p /tmp/tpch-pre-rename/examples/tpch/$b/.databricks/bundle/dev
  cp examples/tpch/$b/.databricks/bundle/dev/variable-overrides.json \
     /tmp/tpch-pre-rename/examples/tpch/$b/.databricks/bundle/dev/
done

cd /tmp/tpch-pre-rename/examples/tpch/ontology-metric-views
databricks bundle summary -t dev --output json
# -> resources.jobs.register_metric_views.id           = <register_job_id>
# -> resources.schemas.ontology_schema.id              = <catalog>.<schema>

cd ../ontology-genie-agents
PYTHONPATH=../../../src python -m genie_ontology_modeled_knowledge_sdk.geniespace render agents .rendered --params .databricks/bundle/dev/variable-overrides.json
databricks bundle summary -t dev --output json
# -> resources.genie_spaces.tpch_supply_chain_agent.id = <genie_space_id>
# Also note workspace.root_path (old genie_parent_path = <old_root_path>/genie).
```

Write the ids in `docs/sessions/` (the session summary for this step), never in committed bundle files.

## 2. Clear the local state cache of the renamed bundles

The local `.databricks/bundle/dev/` folder of each bundle may still cache the **old** bundle's state (in the build Git folder it held only `variable-overrides.json` on 2026-12-15; a local checkout that deployed before can hold more). If it holds anything else, move everything in it except `variable-overrides.json` aside (do not delete it until step 5 passes), so the CLI starts from the new, empty remote state:

```bash
cd <sdk_root>/examples/tpch/ontology-metric-views
mkdir -p /tmp/tpch-state-backup/metric-views
find .databricks/bundle/dev -mindepth 1 -maxdepth 1 ! -name variable-overrides.json -exec mv {} /tmp/tpch-state-backup/metric-views/ \;
# Repeat for ../ontology-genie-agents into /tmp/tpch-state-backup/genie-agents
```

## 3. Bind the metric view bundle

```bash
cd <sdk_root>/examples/tpch/ontology-metric-views
databricks bundle validate --strict -t dev
databricks bundle deployment bind register_metric_views <register_job_id> -t dev --auto-approve
databricks bundle deployment bind ontology_schema <catalog>.<schema> -t dev --auto-approve
```

## 4. Bind the Genie Agents bundle

The Genie space's `parent_path` is `genie_parent_path` = `${workspace.root_path}/genie`, which changes with the bundle name. To keep the space where it is (and avoid a recreate), set `genie_parent_path` to the **old** value `<old_root_path>/genie` in the gitignored `.databricks/bundle/dev/variable-overrides.json` before binding.

```bash
cd <sdk_root>/examples/tpch/ontology-genie-agents
PYTHONPATH=../../../src python -m genie_ontology_modeled_knowledge_sdk.geniespace render agents .rendered --params .databricks/bundle/dev/variable-overrides.json
databricks bundle validate --strict -t dev
databricks bundle deployment bind tpch_supply_chain_agent <genie_space_id> -t dev --auto-approve
```

If the CLI refuses to bind a `genie_spaces` resource, stop: do not deploy. Record the message in the session summary and leave `tpch_rebind` unset, so wave 2-4 does not start on an empty state.

## 5. Check the plan: 0 creates, 0 deletes

```bash
cd <sdk_root>/examples/tpch/ontology-metric-views && databricks bundle plan -t dev
cd ../ontology-genie-agents && databricks bundle plan -t dev
```

Both plans must show **0 creates and 0 deletes** (and no recreate) for the bound resources. Updates are expected (job name and tags, files under the new `root_path`). If any resource would be created, deleted or recreated, stop, find the missing or wrong bind, and do not deploy.

Then compare `databricks bundle summary -t dev --output json` of each renamed bundle with step 1: the job id, schema name and Genie space id must be the same.

## 6. Record the result

Add this key to the gitignored `.local/build-2.json` (keep the existing keys):

```json
"tpch_rebind": "done"
```

Session 56 (wave 2-4) deploys both renamed bundles and checks that no resource was created or deleted, the registration job still runs and the Genie space still answers.

## Cleanup (after session 56 passes)

* `git worktree remove /tmp/tpch-pre-rename` and delete `/tmp/tpch-state-backup`.
* Delete `~/.bundle/ontology-metric-views` by hand, only after the renamed metric-views bundle has deployed and `register_metric_views` reports the new bundle's state (`deployment.metadata_file_path` under `~/.bundle/tpch-ontology-metric-views/dev`).
* In `~/.bundle/ontology-genie-agents/dev`, delete only `files/`, `artifacts/` and `state/`. **Keep `genie/`:** it holds the bound Genie space as long as `genie_parent_path` points there (step 4). Deleting the whole folder would trash the space the renamed bundle manages. Moving the space out is a separate change.
* Never run `bundle destroy` from the pre-rename checkout: it would delete the bound job, schema and Genie space.
