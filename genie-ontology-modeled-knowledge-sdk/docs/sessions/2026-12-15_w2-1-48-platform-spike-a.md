# Session 48 (wave 2-1): Platform Checks Spike, Part A (B17)

Build run `1052560486948722`, branch `mg-genie-ontology-build-2-plan`, mode `edit` (allow_execute, allow_deploy). Plan: [build-2/48](../plans/build-2/48_platform_spike_a.md). Results: [platform-pattern-checks.md C9-C20](../research/platform-pattern-checks.md#build-2-b17-part-a-checks).

## Workspace-specific values (for the owner and session 55; never in committed docs)

| Item | Value |
|---|---|
| SDK schema (`<sdk_schema>`) | `hls_fde_dev.dev_matthew_giglia_ontology_sdk` |
| SQL warehouse | `24087b85239cacac` (`current_version()`: dbsql 2026.47) |
| Spike bundle | `gos-b17-spike`, target `dev`, root `/Workspace/Users/matthew.giglia@databricks.com/.bundle/gos-b17-spike/dev` |
| Dashboard `scratch_b17_dashboard` | id `01f1f87d78e7134bb00db7a231784c50`, `[dev matthew_giglia] scratch_b17 Orders and Lineitem` (published, viewer credentials) |
| Genie agent `scratch_b17_parent` | space id `01f1f87d9297134b9cb6ac40df1f73b7` |
| Genie agent `scratch_b17_child` | space id `01f1f87d790d1939b1646516d1e3077b` |
| Genie agent `scratch_b17_limit` (50 sources) | space id `01f1f87d790410bd843ab58787bfab07` |
| Pages domain (read-only list) | `pages_domain_id` from `.local/build-2.json` (64 DRAFT pages) |
| Source dashboard object in the Git folder | `spikes/b17/dashboards/scratch_b17.lvdash.json` (resource id `01f1f87d48be112a8aab783c1a8517b7`) |

Deploy command used (from `spikes/b17`): `bundle deploy -t dev --var catalog=hls_fde_dev --var schema=dev_matthew_giglia_ontology_sdk --var warehouse_id=24087b85239cacac`, after `PYTHONPATH=../../src python render_agents.py --catalog hls_fde_dev --schema dev_matthew_giglia_ontology_sdk`. The `.databricks/` overrides file was not written (excluded path), so part B passes the same `--var` flags.

## What was done

1. **Scratch metric views (task 1):** `scratch_b17_orders`, `scratch_b17_lineitem` over `samples.tpch`; relationship `scratch_b17_lineitem_to_orders` (MANY TO ONE on `Order Key`). Checked add, duplicate add, bad column, `TABLE_CONSTRAINTS`, `DESCRIBE ... AS JSON`, source replace (deletes, new `table_id`), target replace (hides, name still reserved), and the `DROP CONSTRAINT IF EXISTS` + `ADD` restore. Final state: the relationship exists (one `TABLE_CONSTRAINTS` row). Measure check: `Order Count` / `Total Order Price` by year match plain SQL exactly.
2. **Wikis (task 2):** `GET` / `PATCH /api/2.0/knowledge/tables/<full_name>/page`. Created a DRAFT wiki, `CREATE OR REPLACE` dropped it, re-created it (final state: one DRAFT wiki on `scratch_b17_orders`). Error codes recorded in C13. The feature-disabled response could not be observed.
3. **Pages (task 3):** read-only list of the development domain: 64 DRAFT pages over 51 calls (sparse paging); 403 text for a domain without admin rights.
4. **Scratch bundle (task 4):** `spikes/b17` with the dashboard (two `MEASURE()` SQL datasets with unqualified names, `relationshipGraphs` with one relationship, `dataset_catalog` / `dataset_schema`) and agents child, parent, limit. First deploy failed for the parent only (no data sources, C19); fixed by giving the parent one placeholder view (`scratch_b17_lineitem`), redeployed. Exported the dashboard read-only: relationships and substitution survived; both widgets SUCCESS (7 rows each).
5. **Limit (task 5):** 51 views `scratch_b17_limit_01..51` (over `samples.tpch.nation`). 50 accepted; one deploy with the 51 file failed with "A space can have at most 50 tables."; redeployed the 50 file (0 changes).
6. **BI import (task 6):** not checked; owner set `bi_import_sample: skipped`.
7. **Docs (task 7):** C9-C20 in `platform-pattern-checks.md`; status lines "partly verified (B17 part A)" in the four research docs; local metric views GA (2026-08-20) noted in the aibi-dashboards status line (the doc body already said GA).
8. **README (task 8):** `spikes/b17/README.md` with objects, the part B owner step and the cleanup.

## Findings that change later plans

* **C11 / C14 (B19, B23, B25):** `CREATE OR REPLACE VIEW` gives the view a new `table_id`: its relationships and its wiki are lost, and relationships that **target** it become hidden but keep their names. Registration must re-apply every relationship of the domain (`DROP CONSTRAINT IF EXISTS` + `ADD`) and every wiki after each registration run.
* **C12:** `DESCRIBE ... AS JSON` returns `table_constraints` as one string; use `INFORMATION_SCHEMA.TABLE_CONSTRAINTS` for names.
* **C16 (D5):** bundle deploy in development mode **publishes** the dashboard (viewer credentials, `embed_credentials: false`); D5 assumed draft-only in dev. Owner decision needed.
* **C18 (B32, D14):** platform limit is 50; SDK `MAX_DATA_SOURCES` is still 30.
* **C19 (B32):** an agent with no data sources is rejected; a router needs at least one data source (or a sub-agent key, part B).
* **C9 (B18):** on a SQL warehouse `current_version()` has `dbr_version: null`; probe `dbsql_version`.
* **C17 (B20/B21):** a `.lvdash.json` in a Git folder is a dashboard object; editor tooling runs datasets on save, so unqualified names fail there. Written through the Lakeview API; the bundle excludes `**/*.lvdash.json` from sync.

## Not checked (with reason)

* Wikis / Pages feature-disabled responses: both previews are on in this workspace.
* Missing `MANAGE PAGES` error on publish: nothing published (read-only task), developer administers the domain.
* Minimum grants for the dashboard deployer: the developer has `ALL_PRIVILEGES` + `MANAGE` on the catalog, so the minimum is not provable here.
* BI import formats: owner skipped.

## Checks run

| Check | Result |
|---|---|
| `bundle validate --strict -t dev` (spikes/b17, final code) | pass |
| `bundle deploy -t dev` (spikes/b17) in this run | pass (final deploy: 0 changes, 4 resources) |
| Dashboard widgets (`readDashboardQueryResult`) | pass, 2/2 SUCCESS |
| Dataset `EXPLAIN` with dashboard catalog/schema | pass, 2/2 |
| Leak grep (host, schema, space/domain ids, home path, warehouse id) over every changed file | pass, no matches |
| `ruff check` + `ruff format --check` on `render_agents.py` | pass |
| `.rendered/` is gitignored (`git check-ignore`) | pass |

## Files modified

* `docs/research/platform-pattern-checks.md`, `aibi-dashboards.md`, `metric-view-joins-and-relationships.md`, `uc-wikis-and-pages.md`, `genie-sub-agents.md`
* New: `spikes/b17/databricks.yml`, `.gitignore`, `resources/spike.yml`, `render_agents.py`, `README.md`, `dashboards/scratch_b17.lvdash.json`

## Assets created (all named `scratch_b17_*`, owner cleanup in `spikes/b17/README.md`)

* 53 metric views in `<sdk_schema>`: `scratch_b17_orders`, `scratch_b17_lineitem`, `scratch_b17_limit_01..51`; relationship `scratch_b17_lineitem_to_orders`; DRAFT wiki on `scratch_b17_orders`.
* Bundle `gos-b17-spike` (dev): one dashboard, three Genie agents (ids above).

## Requests

* Owner: decide D5 given C16 (dev deploy publishes).
* Owner, part B (session 55): attach `scratch_b17_child` to `scratch_b17_parent` in the UI (README owner step). Session 55 also needs the plan to note that the parent has one placeholder data source.
* Plan for B32 sessions: raise `geniespace.MAX_DATA_SOURCES` to 50 (C18) and require at least one data source on routers (C19).
* Plan for B19/B23/B25 sessions: re-apply all relationships and wikis after every registration (C11, C14).
