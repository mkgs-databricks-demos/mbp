# L200-J — Relationships and Query-Time Joins

Matthew Giglia | Field Engineering
Version: 0.2 | Date: 2026-12-24 | Status: Shipped in build 2 (SDK 0.2.x); UC relationships and query-time joins are Beta

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 4 (model), Wave 5.2 (UC relationships, run kit session 06), Wave 7.5 (dashboard relationships), Waves 6 and 8 (query-time joins)
**Request:** [B19, B22, B23, B24](../plans/build-2/REQUESTS.md#modeled-knowledge-feature-set-b17-b29); decisions D3, D4, D13
**Research:** [B17 platform checks C9-C12](../research/platform-pattern-checks.md)

## Scope

One relationship model per domain, `ontology-metric-views/relationships/<domain>.yml`, is the single source of truth (D3). Everything else is rendered from it and never edited by hand.

> See [Diagram 07 — Relationship Source of Truth](../diagrams/mermaid/07_relationship_source_of_truth.md)

### Model file

* Top-level keys `version` (only `1`), `domain`, `relationships`. Each entry has a `name` (unique in the file), `from`, `to`, `from_subdomain`, `to_subdomain`, `cardinality` and an `on` condition (TPC-H example: [tpch_supply_chain.yml](../../examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml)).
* `cardinality` is one of `many_to_one`, `one_to_many`, `one_to_one`, `many_to_many`; candidate sources are `eda`, `bi_import`, `owner` (`relationships.CARDINALITIES`, `SOURCES`).
* `relationships.load` / `validate` check names, referenced metric views (read from `manifest.json` `yaml_path`), condition length and `USING` column count; `merge_candidates` folds BI-seed candidates in after EDA verification.
* Wave 4 rules: single grain per metric view, `rely` only for keys EDA proved unique, `one_to_many` flagged as not eligible for query-time joins.

### Renderings

| Target | Tier | Renderer | Output |
|---|---|---|---|
| Dashboard relationships | GA | `relationships.render_dashboard_model` | relationship graph inside `<domain>.lvdash.json` ([L200-I](L200-I-companion-dashboard.md)) |
| UC metric view relationships | Beta, `mv_relationships` | `relationships.render_sql` | `relationships/rendered/<domain>.sql` (`ALTER VIEW ... ADD CONSTRAINT ... RELATIONSHIP`) |
| Query-time joins | Beta, `query_time_joins` | `benchmark.query_time_join_examples`, written by `write_query_time_joins_md`, checked by `check_query_time_join_sql` | `docs/previews/query_time_joins.md` in every mode (run kit 08); example SQL goes into the agent holding both views only in `apply` (`to_space_example_sqls`); never for a view with a `one_to_many` join |

### Registration task (DAB 1)

`register_metric_views.job.yml`: `register_each_mv` -> `check_mv_relationships` (condition task, job parameter `enable_mv_relationships`, default `"false"`) -> `register_relationships`. The task drops and re-adds every relationship of the domain (`DROP CONSTRAINT IF EXISTS`, then `ADD`).

### Shipped vs decided

* **Re-apply on every run.** The plan assumed relationships persist. B17 C11 showed `CREATE OR REPLACE VIEW` deletes relationships on the source view and hides (but reserves) them on the target view, and a second `ADD` fails with `CONSTRAINT_ALREADY_EXISTS_IN_SCHEMA` (C10). So every registration re-applies the full set.
* **No reliable read-back.** `DESCRIBE ... AS JSON` returns table constraints as one string (C12, partial). B17 suggested diffing by name through `INFORMATION_SCHEMA.TABLE_CONSTRAINTS`; the shipped task does not diff, it drops and re-adds every relationship by name.
* **TPC-H cardinality.** The TPC-H fact views relate only through conformed dimensions (Order Year, Part Type), so the model is `many_to_many`; the dashboard renderer turns them into many-to-one toward a dataset grouped exactly by the join field ([session 58](../sessions/2026-12-15_w2-5-58-relationship-model.md)).
* **Probe.** The relationship probe needs scratch DDL (`allow_ddl=True`); without that approval it reports `unknown` and `apply` stays `suggest`. On TPC-H all features resolved to `suggest` ([session 73](../sessions/2026-12-18_w2-12-73-tpch-mv-registration-relationships.md)).
* **Relationships first (D13).** A parent router cannot join across subagents, so cross-subdomain answers depend on these relationships, not on routers ([L200-M](L200-M-genie-subagent-router.md)).

## Dependencies

* Wave 3 relationship candidates ([L200-D](L200-D-deep-eda.md)); BI seed candidates ([L200-C](L200-C-supplemental-context.md))
* Registered metric views ([L200-F](L200-F-registration-pipeline.md))
* Warehouse at DBSQL 2026.47+ or DBR 19+ for the Beta features (`previews.MIN_DBSQL_VERSION`, `MIN_DBR_MAJOR`, C9)

## Open Questions

1. Row-key (`many_to_one`) relationships need key fields exposed in the metric views; not done for TPC-H.
2. Beta syntax may change before GA; the renderer is the only place to update.

## Testing Strategy

| Test | Level | Check |
|---|---|---|
| Load / validate | Unit | invalid names, unknown views, duplicate names rejected |
| Render | Unit | SQL and dashboard model regenerate identically from the file |
| Gate `relationships` | Run kit 06 | rendered SQL present; in `apply` every relationship exists after registration |
| Query-time joins | Run kit 10c | `check_query_time_join_sql` 0 problems; `EXPLAIN` succeeds (TPC-H: 5 of 5, [session 77](../sessions/2026-12-18_w2-15-77-tpch-evaluation-v2-run2.md)) |
| Cross-view benchmarks | Run kit 10c-17 | `cross_view` category scored apart from single-view accuracy |

## Deployment

The model and rendered SQL ship in DAB 1 ([session 63](../sessions/2026-12-15_w2-7-63-uc-mv-relationships-task.md)); dashboard relationships ship in DAB 2 inside the dashboard file. In `suggest` the relationship SQL is written to `docs/previews/mv_relationships.md` and the query-time join examples to `docs/previews/query_time_joins.md` for the owner (TPC-H kept its reviewed copy in `docs/tuning/query_time_joins.md`).
