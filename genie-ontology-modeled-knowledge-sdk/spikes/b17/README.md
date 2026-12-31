# B17 Platform Spike (scratch bundle `gos-b17-spike`)

Scratch objects for the build-2 platform checks ([B17](../../docs/plans/build-2/REQUESTS.md#b17-platform-checks-spike)). Part A (session 48) created and deployed them; part B (session 55) uses them for the UI-dependent checks. Results are in [platform-pattern-checks.md](../../docs/research/platform-pattern-checks.md) (C9 onward). Nothing here is part of the SDK; delete it after session 55.

Workspace-specific values (catalog, schema, warehouse id, space and dashboard ids) are never committed. Pass them as `--var` flags or in the gitignored `.databricks/bundle/dev/variable-overrides.json`; the space ids are in the session 48 summary under `docs/sessions/`.

## Objects

| Object | Where | Purpose |
|---|---|---|
| `scratch_b17_orders`, `scratch_b17_lineitem` | metric views in the SDK schema (`<sdk_schema>`, from `databricks bundle summary -t dev` at the repo root), over `samples.tpch` | Relationship checks (C9-C12): `scratch_b17_lineitem_to_orders` (MANY TO ONE on `Order Key`) across `CREATE OR REPLACE VIEW` |
| draft wiki on `scratch_b17_orders` | UC wiki (Beta) | Wiki API and wiki-across-`CREATE OR REPLACE` checks (C13-C14) |
| `scratch_b17_limit_01` .. `scratch_b17_limit_51` | 51 trivial metric views over `samples.tpch.nation` | Per-agent data-source limit check (C18) |
| `scratch_b17_dashboard` | `dashboards/scratch_b17.lvdash.json`, bundle resource | SQL datasets with `MEASURE()` over the two scratch views, unqualified names resolved by `dataset_catalog` / `dataset_schema`, one dashboard relationship (C16-C17) |
| `scratch_b17_child` | Genie agent, one data source (`scratch_b17_orders`) | Sub-agent for part B |
| `scratch_b17_parent` | Genie agent, one placeholder data source (`scratch_b17_lineitem`); the plan asked for none, but the API rejects an agent with no data sources (C19) | Parent for part B (sub-agent attach, redeploy behavior) |
| `scratch_b17_limit` | Genie agent with 50 data sources | Limit check (C18) |

Agent files are generated, not committed: `render_agents.py` builds them with `geniespace.build_space` into `.rendered/` (gitignored).

## Deploy

```bash
cd spikes/b17
PYTHONPATH=../../src python render_agents.py --catalog <catalog> --schema <sdk_schema>
databricks bundle validate --strict -t dev --var catalog=<catalog> --var schema=<sdk_schema> --var warehouse_id=<warehouse_id>
databricks bundle deploy -t dev --var catalog=<catalog> --var schema=<sdk_schema> --var warehouse_id=<warehouse_id>
```

The 51-source attempt (C18) adds `--var limit_agent_file=../.rendered/scratch_b17_limit_51.geniespace.json` to one deploy; redeploy without it afterwards so the bundle state holds the 50-source agent.

## Owner step for part B

In the Genie UI, open `scratch_b17_parent` (the dev-prefixed title, under the bundle's `genie` folder) and attach `scratch_b17_child` as a sub-agent (needs the admin preview "Subagents in Genie Agents"). Then session 55 reads the parent back through the API and redeploys this bundle to see whether the attachment survives.

## Owner cleanup (after session 55)

1. `cd spikes/b17 && databricks bundle destroy -t dev --var catalog=<catalog> --var schema=<sdk_schema> --var warehouse_id=<warehouse_id>` (removes the dashboard and the three agents).
2. Drop the scratch metric views in the SDK schema: `scratch_b17_orders`, `scratch_b17_lineitem` (dropping it also deletes its relationship; dropping `scratch_b17_orders` removes its draft wiki) and `scratch_b17_limit_01` .. `scratch_b17_limit_51`.
3. Delete the source dashboard object `dashboards/scratch_b17.lvdash.json` from the Git folder only if you remove this folder from the branch.
