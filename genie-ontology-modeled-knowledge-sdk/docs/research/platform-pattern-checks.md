# Platform Pattern Checks (build-1 session 25)

Metric view YAML patterns that `ontology-mv-synthesis` documents, checked on the platform by registering scratch metric views (`CREATE OR REPLACE VIEW <sdk_schema>.scratch_* WITH METRICS LANGUAGE YAML`) over `samples.tpch` and querying them. Every query result was cross-checked against the same aggregate written in plain SQL over the source tables. Runtime: serverless, DBR 19.x. `<sdk_schema>` is the SDK bundle's schema (from `databricks bundle summary -t dev`); no catalog or schema names are recorded here.

Patterns in [skills/ontology-mv-synthesis/references/yaml-patterns.md](../../skills/ontology-mv-synthesis/references/yaml-patterns.md) that cite a check id below are **verified**.

## Results

| Id | Observation | Pattern | Scratch view | Result | Evidence / error text |
|---|---|---|---|---|---|
| C1 | 16 | Share of total with a **window measure** (`window: [{order: <dim>, range: all}]`) as the denominator, and a ratio ``MEASURE(`Part`) / MEASURE(`Part All <dim>`)`` | `scratch_share_window` | **pass** | Registers. Grouped by order year and supplier nation, the share matches plain SQL `v / SUM(v) OVER (PARTITION BY year)` to 6 decimals (e.g. 1995: 0.039179, 0.040847, 0.039684 for the first three nations), and the shares sum to 1.0 per year in the years checked (1992-1994: 1.000000, 1.000001, 1.000001, rounding). The denominator keeps every other grouped dimension, so it is "share within the rest of the query grain" |
| C2 | 16 | Share of total with a **fixed LOD dimension** (`SUM(x) OVER (PARTITION BY <expr>)`) and ``MEASURE(`Part`) / ANY_VALUE(`Total Dim`)`` | `scratch_share_fixed_lod` | **pass** (with caveat) | Registers and queries; grouped at the partition grain (order year) it returns 1.000000 as expected. Caveat (platform skill): fixed LOD ignores query filters, so the denominator does not follow a `WHERE` on another dimension. Use C1 for user-facing share KPIs |
| C3 | 16 | Naive share: ``MEASURE(`Volume`) / MEASURE(`Total Volume`)`` where both are plain aggregates | `scratch_share_naive` | **fail (as a share)** | Registers, but returns 1.0000000000 at every grain (both sides resolve at the same GROUP BY). Not a share-of-total pattern; documented as an anti-pattern |
| C4 | 16, 30 | `FILTER (WHERE <dim> = '<value>')` measure and a ratio over it (fixed-member share, TPC-H Q8 style), plus a `FILTER` count ratio | `scratch_filter_ratio` | **pass** | Brazil share by ship year matches plain SQL `SUM(CASE ...) / SUM(...)` (1992: 0.039594, 1993: 0.039569, 1994: 0.039592); `Return Line Rate` matches `AVG(CASE WHEN l_returnflag = 'R' ...)` exactly. The `FILTER` may reference a dimension by name (`` `Supplier Nation` ``) |
| C5 | 30 | `format: {type: percentage}` (with and without `decimal_places: {type: exact, places: 2}`) on a ratio measure | `scratch_filter_ratio` | **pass** | Registers; `DESCRIBE TABLE EXTENDED ... AS JSON` shows `metadata.format.percentage` on both ratio measures. The query value stays a 0-1 fraction (0.0396, 0.5000); format is display metadata only, so the comment must still say "fraction 0-1" |
| C6 | 17 | Snowflake dimension through a **nested join path**: `joins` nested three deep (lineitem -> orders -> customer -> customer_nation), dimension `expr: orders.customer.customer_nation.n_name`; also a nested supplier -> supplier_nation path `supplier.supplier_nation.n_name` (C1, C4) | `scratch_nested_join` | **pass** | Registers; revenue by customer nation matches plain SQL over the four joined tables for the nations compared (ALGERIA 43267609726.3182, ARGENTINA 43787525060.6422, BRAZIL 43548078846.5385) |
| C7 | 17 | Nested join referenced by the **leaf join name only** (`customer_nation.n_name`) | none created (registration failed) | **fail** (expected) | `[UNRESOLVED_COLUMN.WITH_SUGGESTION] A column, variable, or function parameter with name `customer_nation`.`n_name` cannot be resolved. ... SQLSTATE: 42703` |
| C8 | 20 | `EXPLAIN CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML` as a cheap dry run, on a valid definition and on five broken ones | none created | **fail** (EXPLAIN catches nothing) | On every definition, valid or broken, `EXPLAIN` returns a plan `Execute CreateMetricViewCommand` with the YAML as a literal: it neither parses the YAML nor resolves columns. No view is created by `EXPLAIN`. The table below lists what registration caught and `EXPLAIN` did not |

### C8 detail: EXPLAIN vs registration

Each broken definition is the C6 view with one change.

| Broken definition | `EXPLAIN` | Registration (`CREATE OR REPLACE`) error |
|---|---|---|
| Unknown column (`orders.customer.c_nope`) | plan returned, no error | `[FIELD_NOT_FOUND] No such struct field `c_nope` in `c_custkey`, ... SQLSTATE: 42704` |
| Leaf-only nested path (`customer_nation.n_name`) | plan returned, no error | `[UNRESOLVED_COLUMN.WITH_SUGGESTION] ... `customer_nation`.`n_name` cannot be resolved ... SQLSTATE: 42703` |
| `FILTER` on an undefined dimension | plan returned, no error | `[UNRESOLVED_COLUMN.WITH_SUGGESTION] ... `No Such Dim` cannot be resolved ... SQLSTATE: 42703` |
| `version: 1` | plan returned, no error | `[METRIC_VIEW_INVALID_VIEW_DEFINITION] ... Invalid YAML version: 1. SQLSTATE: 42K0E` |
| Materialization dimension not defined | plan returned, no error | `[METRIC_VIEW_INVALID_VIEW_DEFINITION] ... Invalid dimensions in materialized view: No Such Dim. SQLSTATE: 42K0E` |
| Valid definition | plan returned, no error | (not registered under the EXPLAIN name; `information_schema.tables` shows no such view afterwards) |

**Conclusion for obs 20:** `EXPLAIN` of the rendered DDL is not a dry run for metric views. The platform dry run is registration into a scratch name in a scratch schema (`scratch_<view>`), then a `SELECT ... MEASURE(...) ... LIMIT 1` per view. A failed registration creates nothing.

## Statements run

Only `CREATE OR REPLACE VIEW <sdk_schema>.scratch_* WITH METRICS LANGUAGE YAML` (DDL), `EXPLAIN` of the same statements, and read-only `SELECT` / `DESCRIBE`. No `DROP`.

| Statement | Outcome |
|---|---|
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_share_window ...` | created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_share_fixed_lod ...` | created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_filter_ratio ...` | created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_nested_join ...` | created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_share_naive ...` | created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_broken_column ...` | failed, nothing created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_broken_path ...` | failed, nothing created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_broken_filter_ref ...` | failed, nothing created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_broken_version ...` | failed, nothing created |
| `CREATE OR REPLACE VIEW <sdk_schema>.scratch_broken_materialization ...` | failed, nothing created |
| `EXPLAIN` of the five broken statements and of `... scratch_explain_valid ...` | plan only, nothing created |

Cleanup (owner step after the build): drop the five created `scratch_*` views.

## Build-2 B17 part A checks

Build-2 session 48 ([plan 48](../plans/build-2/48_platform_spike_a.md), request [B17](../plans/build-2/REQUESTS.md#b17-platform-checks-spike)). Scratch objects are `scratch_b17_*` metric views in `<sdk_schema>` over `samples.tpch`, plus the scratch bundle [spikes/b17](../../spikes/b17/README.md) (dashboard and Genie agents, target `dev`). SQL ran on a SQL warehouse; REST calls ran as the deploying developer. Ids, catalog and schema names are only in the session 48 summary. UI-dependent questions (sub-agent attach, redeploy of an attached parent, routing) are part B (session 55).

Scratch views: `scratch_b17_orders` (one row per order; dimensions `Order Key`, `Order Year`, `Order Status`; measures `Order Count`, `Total Order Price`) and `scratch_b17_lineitem` (dimensions `Order Key`, `Ship Year`, `Return Flag`; measures `Line Count`, `Revenue`), both `version: 1.1` with no YAML joins. `MEASURE(`Order Count`)` and `MEASURE(`Total Order Price`)` by `Order Year` match plain SQL over `samples.tpch.orders` exactly (1992: 1139873 and 172177707475.98).

| Id | Question (task) | Statement or API call | Observed result | Feature: go / no-go |
|---|---|---|---|---|
| C9 | Warehouse version for relationships and query-time joins (task 1) | `SELECT current_version()` | `{"dbr_version": null, "dbsql_version": "2026.47", ...}`. `dbr_version` is null on a SQL warehouse; the probe must read `dbsql_version` (2026.47+ needed) and `dbr_version` (19+) on clusters | **go** (probe reads both keys) |
| C10 | Add a relationship; validation (task 1) | `ALTER VIEW <sdk_schema>.scratch_b17_lineitem ADD CONSTRAINT scratch_b17_lineitem_to_orders MANY TO ONE RELATIONSHIP TO <sdk_schema>.scratch_b17_orders ON scratch_b17_lineitem.`Order Key` = scratch_b17_orders.`Order Key`` | Succeeds. `INFORMATION_SCHEMA.TABLE_CONSTRAINTS` row: `constraint_name` = the name, `constraint_type` = `RELATIONSHIP`, `table_name` = the source, `enforced` = `NO`. Same `ADD` again: `[CONSTRAINT_ALREADY_EXISTS_IN_SCHEMA] Constraint '...' already exists in database '<catalog>'.'<sdk_schema>'. SQLSTATE: 42710`. Unknown column in `ON`: `[UNRESOLVED_COLUMN.WITH_SUGGESTION] ... `scratch_b17_lineitem`.`Nope` cannot be resolved ... SQLSTATE: 42703`. `DROP CONSTRAINT IF EXISTS` on a missing name succeeds silently | **go** (Beta): field names with spaces work backtick-quoted, qualified by the view names |
| C11 | Does the relationship survive `CREATE OR REPLACE VIEW`? (task 1) | Replace the **source** (`scratch_b17_lineitem`) with the same YAML; read `TABLE_CONSTRAINTS` and `DESCRIBE`; `ADD` again. Then replace the **target** (`scratch_b17_orders`); read again; `ADD` without `DROP`; then `DROP CONSTRAINT IF EXISTS` + `ADD` | **Source replace deletes it:** `TABLE_CONSTRAINTS` empty, `table_constraints` absent from `DESCRIBE ... AS JSON`, and a plain `ADD` succeeds. `tables.get` shows a new `table_id` after the replace (the view is a new object). **Target replace hides it:** `TABLE_CONSTRAINTS` and `DESCRIBE` show nothing, but the name stays reserved (`ADD` fails with `CONSTRAINT_ALREADY_EXISTS_IN_SCHEMA`). `DROP CONSTRAINT IF EXISTS` then `ADD` restores it in both cases | **go, with the B19/B23 pattern:** after every registration run (any view replaced), re-apply **every** relationship of the domain with `DROP CONSTRAINT IF EXISTS` then `ADD`, not only those whose source changed. A probe that reads `TABLE_CONSTRAINTS` cannot detect a hidden relationship |
| C12 | `DESCRIBE TABLE EXTENDED ... AS JSON` relationship output (task 1) | `DESCRIBE TABLE EXTENDED <sdk_schema>.scratch_b17_lineitem AS JSON` | Top-level keys include `table_constraints`, but its value is **one string**, not a structured list: `"[(scratch_b17_lineitem_to_orders,MANY TO ONE RELATIONSHIP TO `<catalog>`.`<sdk_schema>`.`scratch_b17_orders` ON scratch_b17_lineitem.`Order Key` = scratch_b17_orders.`Order Key`)]"`. The target is fully qualified, the `ON` text is kept as written. The key is absent when the view has no constraints | **partial:** diff by name with `INFORMATION_SCHEMA.TABLE_CONSTRAINTS` (`constraint_type = 'RELATIONSHIP'`); parse the JSON string only for cardinality, target and condition, and treat that format as unstable |
| C13 | Wikis API and errors (task 2) | `GET /api/2.0/knowledge/tables/<catalog>.<sdk_schema>.<view>/page`; `PATCH` same path with `?update_mask=body,description,state` and `{"description", "body", "state": "DRAFT"}` | `PATCH` creates the wiki and returns `{name: "tables/<full_name>/page", body, description, state: "DRAFT", create_time, update_time}`; `GET` returns the same. No wiki: **404 `NOT_FOUND`** "No page found for table '<full_name>'.". Missing table on `GET`: the **same** 404 text (not distinguishable). Missing table on `PATCH`: 404 `NOT_FOUND` "Table '<full_name>' was not found.". `PATCH` without `update_mask`: 400 `INVALID_PARAMETER_VALUE` "Field 'update_mask' is required ...". Entity type `schemas`: 400 `INVALID_PARAMETER_VALUE` "entity_type 'schemas' does not support wikis; supported entity types: tables.". Feature-disabled response: **not checked** (Wikis Beta is on in the test workspace) | **go** (Beta). B18 probe: check the table exists first (UC `tables.get`), then read 404 `NOT_FOUND` on `GET` as "no wiki"; any other code (for example 403, 501, or `FEATURE_DISABLED`) as "feature off or no rights" until part B or a disabled workspace shows the exact code |
| C14 | Does a wiki survive `CREATE OR REPLACE VIEW`? (task 2) | `PATCH` a DRAFT wiki on `scratch_b17_orders`; `CREATE OR REPLACE VIEW` with the same YAML; `GET` | **Dropped:** `GET` returns 404 "No page found" after the replace (the view gets a new `table_id`, C11). Re-`PATCH` creates a new wiki (new `create_time`) | **go, with re-apply:** the wiki upsert (Wave 5.6) must run after every registration, from the committed draft bodies, and never assume an earlier wiki is still there |
| C15 | Pages list in the development domain, read-only (task 3) | `GET /api/2.0/knowledge/pages?filter=domain = "<pages_domain_id>"&page_size=100`, following `next_page_token` | 200. Page shape `{pages: [...], next_page_token}`; each item has only `name`, `domain`, `display_name`, `state`, `update_time`. 64 pages (all `DRAFT`) took **51 calls**: pages are sparse and often empty, so the caller must follow `next_page_token` until it is absent. A domain the caller cannot administer: **403 `PERMISSION_DENIED`** "Domain Admin permissions are required to list pages. Without a domain filter, account-wide domain administration is required." The missing-`MANAGE PAGES` error for publish: **not observable** (the developer administers the domain; nothing was published) | **partial:** list and paging go; publish rights are probed in B18 by the 403 above, the publish error itself is unverified |
| C16 | Dashboard through bundle deploy in development mode (task 4) | `databricks bundle deploy -t dev` of `spikes/b17` (`resources.dashboards`, `file_path`, `warehouse_id`, `dataset_catalog`, `dataset_schema`); then `lakeview get`, `lakeview get-published`, `GET /api/2.0/permissions/dashboards/<id>` (read-only export) | Name `[dev <user>] <display_name>`, created under `<bundle root>/resources/` in the bundle's workspace folder. **Published at deploy:** `get-published` returns a revision 0.2 s after creation, `embed_credentials: false` (viewer credentials, the bundle default). Permissions: deployer `CAN_MANAGE`, `admins` `CAN_MANAGE`; no others. The deployer owns it. **`relationshipGraphs` survives** deploy unchanged (sources, relationship, `measureExpressions`). **Dataset substitution works:** each SQL dataset in the deployed draft gains `catalog` / `schema` = the `dataset_catalog` / `dataset_schema` values, so unqualified metric view names resolve; both widgets return 7 rows each (`SUCCESS`). Grants: the deployer held `ALL_PRIVILEGES` and `MANAGE` on the catalog, owned the views and had warehouse `CAN_USE` (via `users`), so the **minimum** grant set is **not provable** with this identity; expected minimum (docs, not verified): warehouse `CAN_USE`, `USE CATALOG`, `USE SCHEMA`, `SELECT` on each metric view | **go** for deploy, relationships and substitution; D5 needs a decision: dev deploy publishes (with viewer credentials), it does not stay draft-only. Minimum grants: **partial** (part B or a least-privilege identity) |
| C17 | Authoring the `.lvdash.json` source in a Git folder (task 4) | Write the source file with unqualified dataset names | A `.lvdash.json` in a Git folder is a dashboard object, and saving it through the dashboard editor tooling runs each dataset on the default catalog: unqualified names fail (`TABLE_OR_VIEW_NOT_FOUND`, search path `<catalog>.default`), so the file was written through the Lakeview API (`lakeview update`), which stores it without running datasets. The bundle excludes `**/*.lvdash.json` from `sync` (docs: avoids a duplicate dashboard) and reads it through `file_path` | **go** (B20/B21: generate the file with tokens rendered per target into `.rendered/`, or unqualified names plus `dataset_catalog` / `dataset_schema`; keep it out of `sync`) |
| C18 | Per-agent data-source limit for a bundle-created agent (task 5) | 51 trivial scratch metric views; agent files with 50 and 51 rendered into `spikes/b17/.rendered/` with `geniespace.build_space`; deploy the 50 file as `scratch_b17_limit`, then one deploy with the 51 file | **50 accepted** (create through `POST /api/2.0/genie/spaces`; read-back shows 50 tables). **51 rejected** on update: 400 `BAD_REQUEST` "A space can have at most 50 tables." (`PATCH /api/2.0/genie/spaces/<id>`). Redeploy with the 50 file: 0 changes. Local check: `geniespace.validate_space` reports `data_sources: must have 1-30 tables/metric views` for both (SDK `MAX_DATA_SOURCES` = 30) | **go:** the platform limit is 50 (D14). B32 should raise `MAX_DATA_SOURCES` to 50 (and keep the 51 error text in a test fixture) |
| C19 | Parent agent with no tables (task 4) | Deploy `scratch_b17_parent` with an empty `data_sources.tables` | 400 `BAD_REQUEST` "Validation error in space configuration. This Genie Agent has no data sources." (`POST /api/2.0/genie/spaces`). The spike parent was redeployed with one placeholder metric view | **no-go** for a bundle-created router with no tables: a router agent (B32) needs at least one data source at create time, or sub-agents in the serialized space if part B finds a key for them. `validate_space` (1-30 rule) already rejects zero |
| C20 | Native BI import output (task 6) | Read `bi_import_sample_dir` from the owner's `.local/build-2.json` | **Not checked (owner skipped):** the owner set `bi_import_sample: skipped`, so there was no import output to read | not checked; B31 stays on the documented formats until an import sample exists |

## Build-2 B17 part B checks

Build-2 session 55 ([plan 55](../plans/build-2/55_platform_spike_b.md), request [B17](../plans/build-2/REQUESTS.md#b17-platform-checks-spike)). Same scratch objects and identity as part A. Owner prerequisite P2-3 was recorded as `subagent_probe: unavailable` in `.local/build-2.json` (the "Subagents in Genie Agents" preview is not available to the owner), so no sub-agent was attached to `scratch_b17_parent` and every question that needs an attached sub-agent is **not checked** below. Ids are only in the session summaries.

| Id | Question (task) | Statement or API call | Observed result | Feature: go / no-go |
|---|---|---|---|---|
| C21 | Can the API read (and write back) a UI-attached sub-agent, and under which key? (task 1) | `GET /api/2.0/genie/spaces/<parent>?include_serialized_space=true`; `GET /api/2.0/genie/agents/<parent>` | Both return 200. `serialized_space` (`version: 2`) has only `config.sample_questions` and `data_sources.tables` (the one placeholder view). `/api/2.0/genie/agents/<id>` exists: it returns `name: agents/<id>`, `display_name`, `definition.config` and `definition.resources.tables` (tables under `resources`, not `data_sources`), the same `etag` (weak) and `update_time`. No sub-agent key in either response, but nothing was attached, so the absence proves nothing. Write-back not tried (no sub-agent structure to write) | **not checked** (preview unavailable). B32 `apply` stays blocked; `suggest` with the manual attach checklist is the path |
| C22 | Does a bundle redeploy of the parent remove a UI-attached sub-agent? (task 2) | `bundle deploy -t dev` of `spikes/b17` with the parent file unchanged; `GET /api/2.0/genie/agents/<parent>` again | Deploy: "0 created, 0 changed, 0 deleted, 4 unchanged". The parent's `etag` and `update_time` are unchanged, so an unchanged file does not write the space at all. The risk case (a redeploy after the parent file changes, which sends a full `PATCH` of the serialized space) could not be tested without an attached sub-agent | **not checked** (preview unavailable). Until verified, treat any change to a router's agent file as able to drop UI-attached sub-agents: the attach checklist must be re-run after every router redeploy that changes the file |
| C23 | Routing in Agent mode, answers and the 20 sub-agent-run cap (task 3) | Three questions to the parent in Agent mode (child-only, unanswerable, join-style) | Not run: with no sub-agent attached, Agent mode has nothing to route to | **not checked** (preview unavailable). B32 routing benchmarks (Wave 8) stay specified but unverified |
| C24 | Cleanup of the limit check (task 6) | `DROP VIEW IF EXISTS <sdk_schema>.scratch_b17_limit_01` .. `_51` | 51 dropped; `information_schema.tables` now lists only `scratch_b17_orders` and `scratch_b17_lineitem` under `scratch_b17%`. The deployed `scratch_b17_limit` agent now points at dropped views until the owner destroys the scratch bundle ([runbook](../../spikes/b17/README.md)) | done |

### B17 go / no-go

One row per feature or question in [B17](../plans/build-2/REQUESTS.md#b17-platform-checks-spike), then one row per B17 acceptance criterion. "Not checked" rows give the reason.

| Feature or criterion | Verdict | Evidence | What later sessions must do |
|---|---|---|---|
| Warehouse version probe for relationships | go | C9 | B18 probe reads `dbsql_version` on warehouses (`dbr_version` is null there) and `dbr_version` on clusters |
| Metric view relationships: add and validate | go (Beta) | C10 | B19/B23 qualify fields by view name, backtick names with spaces |
| Relationships across `CREATE OR REPLACE VIEW` | go with re-apply | C11 | B19/B23/B25: after every registration run re-apply every relationship of the domain (`DROP CONSTRAINT IF EXISTS` + `ADD`); a `TABLE_CONSTRAINTS` probe cannot see hidden relationships |
| `DESCRIBE TABLE EXTENDED ... AS JSON` relationship output | partial | C12 | Diff by name with `INFORMATION_SCHEMA.TABLE_CONSTRAINTS`; parse the JSON string only for details and treat its format as unstable |
| Wikis API | go (Beta) | C13 | B18 probe: table exists first, then 404 on `GET` = no wiki |
| Wikis across `CREATE OR REPLACE VIEW` | go with re-apply | C14 | Wave 5.6 wiki upsert runs after every registration from committed draft bodies |
| Pages list and paging | go | C15 | Page through sparse results until no token |
| Pages / wikis API responses when the feature is disabled | not checked | C13, C15 | Both previews are on in the test workspace. B18 treats any non-404 error as "feature off or no rights" and falls back to `suggest` |
| Pages publish error without `MANAGE PAGES` | not checked | C15 | Nothing was published (read-only task). B18 probes rights by the 403 on the domain list |
| Dashboard relationships in `.lvdash.json` through bundle deploy | go | C16 | B20-B22 may deploy relationships; no fallback needed |
| `dataset_catalog` / `dataset_schema` substitution | go | C16, C17 | Unqualified dataset names plus the two fields, or tokens rendered per target into `.rendered/`; keep `.lvdash.json` out of `sync` |
| Development-mode dashboard name, publish state, permissions | go; D5 needs an owner decision | C16 | Name gets the `[dev <user>]` prefix; dev deploy **publishes** with viewer credentials (not draft-only). Owner decides D5 before B20/B21 rely on draft-only |
| Minimum grants for the dashboard deployer | not checked | C16 | The developer has all privileges on the catalog, so a minimum is not provable here; B18 preflight checks warehouse `CAN USE` and `USE` / `SELECT` as documented |
| Native BI import output (B31, D9) | not checked | C20 | Owner skipped the sample (`bi_import_sample: skipped`); B31 stays on the documented export formats |
| Sub-agent attach through the API or serialized space (B32) | not checked | C21 | Preview unavailable. B32 `apply` stays blocked and falls back to `suggest` with the manual attach checklist and an owner request |
| Redeploy of a parent with UI-attached sub-agents (B32) | not checked | C22 | Unchanged files are not rewritten (0 changes); a changed router file must be assumed to drop sub-agents, so the checklist is re-run after such a redeploy |
| Routing and the 20 sub-agent-run cap (B32) | not checked | C23 | Wave 8 routing benchmarks run in Agent mode once a sub-agent can be attached |
| Agent with no data sources (B32 routers) | no-go | C19 | A router needs at least one data source at create time; `validate_space` keeps rejecting zero |
| Per-agent data-source limit (D14) | go: 50 | C18 | **`MAX_DATA_SOURCES` verdict: 50.** B32 raises `geniespace.MAX_DATA_SOURCES` to 50 (51 is rejected with "A space can have at most 50 tables.") |
| AC: each open question answered with evidence, each feature has a go / no-go | met, with not-checked rows | C9-C24 | The not-checked rows above name their reason; none can be closed in this workspace without the sub-agents preview, a disabled-preview workspace, a least-privilege identity or a BI sample |
| AC: L200-I to L200-L (B29) have no blocking unknowns | met for the deploy path | C11, C14, C16, C17 | Remaining unknowns (disabled-preview codes, publish error, minimum grants) only change error text in preflight; each feature already has an `off` / `suggest` fallback. D5 is an owner decision, not a platform unknown |
| AC: BI import can be run or read without the UI; formats and locations | not checked | C20 | Owner skipped; re-run when a sample exists |
| AC: sub-agent attach path, redeploy, limit, routing / run cap | partly: limit verified (50); the rest not checked | C18, C21-C23 | B32 `apply` stays blocked; `MAX_DATA_SOURCES` = 50 confirmed |
| AC: development-mode dashboard name, owner / run-as, publish state, permissions, minimum grants | met except minimum grants | C16 | Minimum grants not provable with an all-privileges developer |

## C1 YAML (reference)

```yaml
version: 1.1
source: samples.tpch.lineitem
joins:
  - name: supplier
    source: samples.tpch.supplier
    on: source.l_suppkey = supplier.s_suppkey
    cardinality: many_to_one
    rely:
      at_most_one_match: true
    joins:
      - name: supplier_nation
        source: samples.tpch.nation
        on: supplier.s_nationkey = supplier_nation.n_nationkey
        cardinality: many_to_one
        rely:
          at_most_one_match: true
  - name: orders
    source: samples.tpch.orders
    on: source.l_orderkey = orders.o_orderkey
    cardinality: many_to_one
    rely:
      at_most_one_match: true
dimensions:
  - name: Order Year
    expr: YEAR(orders.o_orderdate)
  - name: Supplier Nation
    expr: supplier.supplier_nation.n_name
measures:
  - name: Market Volume
    expr: SUM(source.l_extendedprice * (1 - source.l_discount))
  - name: Market Volume All Nations
    expr: SUM(source.l_extendedprice * (1 - source.l_discount))
    window:
      - order: Supplier Nation
        range: all
  - name: Nation Market Share
    expr: MEASURE(`Market Volume`) / MEASURE(`Market Volume All Nations`)
    format:
      type: percentage
```

(The scratch views used literal `samples.tpch` sources because they were registered directly; SDK YAML uses the `${source_catalog}.${source_schema}` tokens.)
