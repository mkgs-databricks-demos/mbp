# ontology-genie-agents (DAB 2)

Declarative Automation Bundle that deploys the Genie Agents of a Genie Ontology project. Each agent is one `agents/<name>.geniespace.json` file (a serialized v2 Genie space) and one `genie_spaces` resource entry. It is the second bundle of a project: deploy the `ontology-metric-views` bundle (DAB 1) first, because the agents point at its metric views.

* Engine: `engine: direct` (the `genie_spaces` resource needs the direct deployment engine; Databricks CLI >= 1.3.0).
* Targets: `dev` (`mode: development`, default) and `prd` (`mode: production`). No workspace hosts are set: select the workspace with your CLI profile.
* In `dev`, agent titles get the development prefix (`[dev <user>] Ontology Agent`), like jobs.

## Layout

| Path | Contents |
|---|---|
| `databricks.yml` | Bundle, variables, targets |
| `resources/genie_agents.yml` | One `genie_spaces` entry per agent; an empty map until agent curation writes the entries |
| `resources/dashboards.yml` | One `dashboards` entry and the top-level `sync.exclude` for the companion dashboard, written together by session 08b; an empty map and no sync mapping until curation writes the dashboard file |
| `dashboards/<domain>.lvdash.json` | Committed, **tokenized** companion AI/BI dashboard (B20). Session 08b adds `sync.exclude: ["../**/*.lvdash.json"]` (`dashboard.SYNC_EXCLUDE`) to the included `resources/dashboards.yml`, not `databricks.yml`, so file sync does not create a second dashboard object. Patterns are relative to the declaring file; strict validate rejects the pattern while no such file exists |
| `agents/*.geniespace.json` | Committed, **tokenized** space files (`${target_catalog}.${target_schema}.<metric_view>`) |
| `.rendered/` | Rendered space and dashboard files with real names. Gitignored; produced by the render step |
| `.databricks/bundle/<target>/variable-overrides.json` | Your workspace-specific variable values. Gitignored |

## Interpolation experiment (why there is a render step)

Question: does the CLI apply `${var.*}` interpolation inside a `genie_spaces` `file_path` JSON?

Test (Databricks CLI v1.27.0, 2026-11-24): a scratch bundle with `variables.catalog`/`schema` and a space file whose identifier was `${var.catalog}.${var.schema}.mv_exp`. `bundle validate --output json` showed `resources.genie_spaces.exp.serialized_space` with the literal text `${var.catalog}.${var.schema}.mv_exp`.

**Result: not interpolated.** The CLI inlines the file content as `serialized_space` unchanged. So the committed agent files stay tokenized and are rendered per target before validate/deploy, and `file_path` points at the rendered copy (`../.rendered/<agent>.geniespace.json`, relative to `resources/genie_agents.yml`).

## Variables

| Variable | Required | Default | Meaning |
|---|---|---|---|
| `warehouse_id` | yes | | SQL warehouse the agents query with |
| `catalog` | yes | | Catalog of the metric views (the environment discriminator) |
| `schema` | yes | | Full metric view schema name, including any dev prefix that DAB 1 applies in `dev` |
| `agent_permissions` | no | `dev`: none beyond you (the deploying developer owns the agents); other targets: `CAN_RUN` for `account users` | List of `{level, user_name | group_name | service_principal_name}` on every agent, for example `CAN_RUN` for readers and `CAN_EDIT` for a curator group. Override the whole list per target in `variable-overrides.json` |
| `genie_parent_path` | `prd` only | `dev`: `${workspace.root_path}/genie` | Workspace folder the agents are created in |
| `dashboard_data_access` | no | `{mode: viewer, embed_credentials: false}` in every target | Companion dashboard data access. `viewer`: each viewer queries with their own permissions. `owner` (`{mode: owner, embed_credentials: true}`): viewers query with the deploying identity's credentials. A per-target override is the only way to embed credentials; keep both keys consistent |
| `dashboard_run_as` | no | empty (the deploying user; the developer in `dev`) | Identity a promoted target deploys the dashboard as, for example a service principal application id applied through CI/CD. A bundle deploy owns the dashboard as the deploying identity, so this records who that must be |
| `dashboard_permissions` | no | none beyond the deployer (`CAN_MANAGE`) and `admins` | List of `{level, user_name | group_name | service_principal_name}` on the dashboard, for example `CAN_READ` for a reader group |
| `cross_domain_agent_ids` | no | `{}` | Genie Agent ids for the cross-domain router, keyed `<domain>.<agent_key>`. They win over the ids read from each listed project's `bundle summary`. Set per target in `variable-overrides.json` only |

There is no publish variable: a bundle deploy always publishes the dashboard (D5).

## 1. Write the overrides file

Create `.databricks/bundle/dev/variable-overrides.json` (gitignored; never commit it):

```json
{
  "warehouse_id": "<warehouse id>",
  "catalog": "<metric view catalog>",
  "schema": "<metric view schema, with dev prefix>",
  "agent_permissions": [
    {"level": "CAN_RUN", "group_name": "<account-level reader group>"},
    {"level": "CAN_RUN", "service_principal_name": "<service principal application id>"},
    {"level": "CAN_EDIT", "group_name": "<curator group>"}
  ]
}
```

`agent_permissions` is optional; leave it out to keep the target default. The dashboard keys are optional too; for owner data access and a reader group add:

```json
{
  "dashboard_data_access": {"mode": "owner", "embed_credentials": true},
  "dashboard_permissions": [{"level": "CAN_READ", "group_name": "<account-level reader group>"}]
}
```

`setup_project.write_overrides` writes these keys from the project setup inputs (`dashboard_data_access`, `dashboard_run_as`, `dashboard_viewers`). A bundle variable cannot map the string `owner` to a boolean (nested `${var.<map>.${var.<mode>}}` fails `bundle validate --strict`), which is why `dashboard_data_access` is an object.

Take `catalog` and `schema` from the metric-views bundle's `resolved_target.json` (next step) rather than typing them: in `dev` the schema has the `dev_<user>_` prefix.

For `prd`, write `.databricks/bundle/prd/variable-overrides.json` with the same keys plus `genie_parent_path`. For a validate-only check, placeholder values are fine.

## 2. Render the agent files

Render from the metric-views bundle's resolved target, the single source of truth for catalog and schema. First write it (after DAB 1 is deployed):

```bash
python -m genie_ontology_modeled_knowledge_sdk.targets resolve --bundle ../ontology-metric-views --target dev --out ../docs/registration/resolved_target.json
```

Then, from this folder, with the SDK on `PYTHONPATH` (or installed):

```bash
python -m genie_ontology_modeled_knowledge_sdk.geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check
```

The command maps `catalog` -> `${target_catalog}` and `schema` -> `${target_schema}` (keys `catalog`, `schema`, `warehouse_id`), writes every `agents/*.geniespace.json` to `.rendered/`, and exits 1 (writing nothing) if any token is unresolved. `--check` also looks up the target schema and every metric view identifier in Unity Catalog and exits non-zero listing the missing ones. Re-run it after every agent file change and when you switch targets.

Render the companion dashboard the same way (same params file):

```bash
gos-render-dashboards render dashboards --params ../docs/registration/resolved_target.json
```

It writes `.rendered/<domain>.lvdash.json`, which the `dashboards` entry's `file_path` points at.

## 3. Validate and deploy

```bash
databricks bundle validate --strict --target dev
databricks bundle deploy --target dev
```

A freshly scaffolded bundle has no agents (`genie_spaces: {}`) and no dashboard (`dashboards: {}`), so it validates with only the overrides file from step 1. Once agents or the dashboard exist, validate fails reading `file_path` until step 2 has run.

One deploy deploys the agents and the companion dashboard. The dashboard is published on every deploy; in `dev` it has viewer credentials, is owned by you and has no grants beyond you and `admins`.

## Companion dashboard (B21, B22)

* The `dashboards` entry is `dashboard.bundle_resource("<domain>")`: `display_name`, `file_path: ../.rendered/<domain>.lvdash.json`, `warehouse_id`, `dataset_catalog` / `dataset_schema` (`${var.catalog}` / `${var.schema}`, used by unqualified dataset names), `embed_credentials: ${var.dashboard_data_access.embed_credentials}` and `permissions: ${var.dashboard_permissions}`.
* The dashboard's semantic model (`relationshipGraphs`) comes only from the domain relationship file (`relationships.render_dashboard_model`). Only many-to-one and one-to-many single equality joins are rendered (a many-to-many one when one side's dataset is grouped exactly by its join field); every other relationship is skipped and reported by `gos-render-dashboards build`. Relationships survive a bundle deploy (B17 C16). The fallback `--relationship-mode suggest --project-dir ..` leaves them out of the file and writes `docs/dashboards/<domain>_semantic_model.md` with the Genie Code import step.

## Sub-agent routers (B32)

* When agent curation splits a domain into more than one agent, run-kit session 08c writes `agents/<domain>_router_agent.geniespace.json` and its `genie_spaces` entry. When `sdk_config.json` lists `cross_domain_agents`, session 20 writes `agents/cross_domain_router_agent.geniespace.json` over other projects' agents. Both write files only; session 09 deploys them with the other agents.
* Sub-agents are attached by hand in the Genie UI: no API, `serialized_space` field or bundle path attaches them yet (B17 C21). `subagents_mode` `apply` therefore runs as `suggest`, and `regulated_domain: true` turns routers off.
* After the deploy and before attaching, run `previews.preflight_subagents(ws, router_id, {key: agent_id}, principals=[...])` with the ids from `bundle summary`. It checks the sub-agents preview, `CAN EDIT` on the router and `CAN VIEW` on each sub-agent for the person attaching, and never raises.
* Cross-domain ids come from `bundle summary -t <target> -o json` of each listed project; `cross_domain_agent_ids` overrides them. The resolved ids go to the gitignored `.rendered/cross_domain_agents.<target>.json`.

## Adding an agent

1. Generate `agents/<name>.geniespace.json` with `genie_ontology_modeled_knowledge_sdk.geniespace` (`plan_agents` -> `build_space` -> `space_to_json`). Keep identifiers tokenized and check it with `validate_space` (at most 50 data sources per agent).
2. Add one entry under `resources.genie_spaces` in `resources/genie_agents.yml` (replace the empty `{}` map for the first agent), with `file_path: ../.rendered/<name>.geniespace.json`, `warehouse_id: ${var.warehouse_id}`, `parent_path: ${var.genie_parent_path}`, `permissions: ${var.agent_permissions}` and its own `title` / `description` (the comment at the top of the file shows the shape).
3. Render (step 2) and validate (step 3).

After curation the file has exactly one entry per `agents/*.geniespace.json` file. The template's `agents/ontology_agent.geniespace.json` is a reference sample over a placeholder metric view `mv_placeholder`; it has no resource entry, and `scaffold_project` never copies it into a project.

Note for Databricks workspace Git folders: the workspace file editor cannot create files ending in `.geniespace.json` ("Requested node type [UNKNOWN] is not supported"). Write them from a terminal, the render CLI, or the workspace import API with `format: RAW`.
