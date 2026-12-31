# Research 03 — Estate Inventory Approaches

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 1 (estate-to-ontology), 4 (upkeep)
**Question:** How does Factory build a repeatable, permission-aware inventory of a customer's Unity Catalog estate, with enough signal (structure, tags, lineage, usage, existing semantics) to propose domains?

## Summary

* The inventory is a **snapshot table set**, built by a scheduled Factory job, never a live crawl inside a Genie conversation. Each snapshot has an id that the domain proposal and the launch manifest cite.
* **Coverage equals the inventory principal's access.** `information_schema` filters rows to the objects the caller can access, without an explicit `SELECT` grant. [Information schema](https://learn.microsoft.com/en-us/azure/databricks/sql/language-manual/sql-ref-information-schema/) The inventory principal and its grants are part of the snapshot record.
* **Lineage and query history** give the relationship and usage signals that domain clustering needs; both are system tables with their own access and retention. Lineage tables keep a rolling **395-day** window and are a subset of read and write events. [Lineage system tables reference](https://learn.microsoft.com/en-us/azure/databricks/admin/system-tables/lineage/)
* The SDK rule applies upstream: domain runs read **silver** tables; gold tables and their lineage are evidence for joins, not run sources. The inventory therefore classifies layer per table.

## Signals

| Signal | Source | What it gives | Notes |
|---|---|---|---|
| Structure | `system.information_schema.catalogs`, `schemas`, `tables`, `columns`, `views` | Names, types, comments, owners, `last_altered`, table type (table, view, materialized view, streaming table, metric view, foreign) | Auto-filtered by privileges |
| Constraints | `information_schema.table_constraints`, `key_column_usage` | Declared primary and foreign keys | Often missing; SDK deep EDA verifies keys from data |
| Tags | `information_schema.catalog_tags`, `schema_tags`, `table_tags`, `column_tags` | Governed tags, including **domain tags** (domains are built on governed tags; a catalog or schema tag is inherited by its tables) | [Domains and subdomains](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/domains/) |
| Lineage | `system.access.table_lineage`, `column_lineage` | Source-to-target edges, entity type (notebook, job, pipeline, dashboard, query), created by | 395-day window; not all events captured; no UC UDF lineage |
| Usage | `system.query.history` (admin by default); audit `unityCatalog` read events | Query counts, users, co-usage of tables in one query, join pairs | [Query history](https://learn.microsoft.com/en-us/azure/databricks/sql/user/queries/query-history/) |
| Existing semantics | metric views (table type), Genie Agents and AI/BI dashboards (workspace APIs), domains and Pages (Ontology MCP `ontology_list_domains`, `ontology_get_asset_info`) | What is already modeled; avoids re-proposing covered domains | Research 01 |
| Certification | certified / deprecated flags | Prefer certified sources; exclude deprecated | Ontology ranks certified assets higher |
| Supplemental context | Owner-supplied volume folders (glossaries, KPI catalogs, BI exports, org charts) | Business vocabulary the data lacks | Mirrors SDK `supplemental_volume_dirs` |
| Industry context | Web research (Genie One web search) | KPI families and reference domains for the industry | Starting context, not a fixed model |

## Snapshot model (draft)

| Table | Grain | Key columns |
|---|---|---|
| `estate_snapshot` | one row per snapshot | `snapshot_id`, `taken_at`, `inventory_principal`, `scope` (catalog list), `sources_used`, `row_counts`, `hash` |
| `estate_table` | table per snapshot | `snapshot_id`, `full_name`, `table_type`, `layer` (bronze/silver/gold/unknown, inferred), `owner`, `comment_present`, `column_count`, `last_altered`, `tags`, `certified`, `deprecated` |
| `estate_column` | column per snapshot | name, type, comment present, tags, sensitive-tag flag |
| `estate_edge` | table pair per snapshot | `edge_type` (lineage, co_usage, join, shared_upstream), `weight`, `window_days` |
| `estate_semantic_asset` | existing metric view, agent, dashboard, Page, domain | asset type, id, domain tag, certified |
| `estate_context_doc` | supplemental document | path, type, extracted terms |

## Design rules

1. **Metadata only** in the inventory: no sample values or row data, so it can be shared with reviewers who lack data access. Sensitive tags are carried as flags.
2. **Layer inference** from naming, tags and lineage depth; owner can override per catalog or schema in the manifest.
3. **Snapshots are immutable**; upkeep (track 4) diffs consecutive snapshots.
4. **Scope is explicit**: the owner lists catalogs in scope; system, sandbox and personal catalogs are excluded by default.
5. **Least privilege**: a dedicated inventory service principal with metadata-level access to in-scope catalogs, `SELECT` on curated views of lineage and query history, and no data `SELECT` beyond what profiling later needs (profiling is the SDK's deep EDA, per domain, under the domain's run identity). The exact metadata-only privilege set is a spike item (S3-3).

## Open questions

* Can the inventory principal see enough metadata without broad data `SELECT`? Confirm the minimal privilege set per object type (S3-3).
* How to inventory workspace objects (dashboards, Genie Agents) across several workspaces sharing a metastore (v1: one workspace, per SDK decision 7).
* Query history volume for co-usage: aggregate in a daily rollup rather than scanning raw history on each run.
