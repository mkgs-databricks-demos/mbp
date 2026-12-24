# L200-E — Metric View Synthesizer

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 (v0.1-draft 2026-11-24; build 2 changes below)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 4

## Scope

This component synthesizes all context into metric view YAML candidates:

### Synthesis Inputs

| Source | Contributes |
|---|---|
| Wave 1 (Research) | Synonyms, display names, industry-standard measures |
| Wave 2 (Context) | Business rules, filters, calculated field logic |
| Wave 3 (EDA) | Join keys, cardinality, grain, data types, materialization signals |

### YAML Generation Rules

1. **Parameterized source** — `source: ${source_catalog}.${source_schema}.table_name`
2. **Explicit fields** — no wildcards in certified views
3. **Verified joins** — `rely: at_most_one_match: true` only where Wave 3 confirmed cardinality
4. **Semantic metadata** — comments from context, synonyms from research, formats from EDA
5. **Materialization blocks** — auto-generated for MVs meeting thresholds:
   - `refresh_policy: auto`
   - `cluster_by: { auto: true }`
   - Dimensions = categorical grouping columns (not continuous/unique)

### Manifest Generation

`manifest.json` — array of objects for the forEach task:

```json
[
  {
    "name": "mv_sales_revenue",
    "yaml_path": "metric_views/sales/mv_sales_revenue.yml",
    "domain": "sales",
    "subdomain": "revenue"
  }
]
```

### Output

- `metric_views/<domain>/*.yml` — one YAML per metric view
- `manifest.json` — forEach task input

## Build 2 Changes (SDK 0.2.x)

* **BI seed review (D9).** When `docs/context/bi_import/seed.yml` exists, each seeded measure, dimension and join is accepted, modified or rejected under the rules above ([L200-C](L200-C-supplemental-context.md)).
* **Relationship model (B19, D3).** Wave 4 writes `relationships/<domain>.yml`, the single source for dashboard relationships, UC relationships and query-time joins ([L200-J](L200-J-relationships-and-query-time-joins.md)). Rules: single grain per metric view; `rely` only for keys EDA proved unique; a view with a `one_to_many` join is flagged and never gets query-time join examples.
* **Registration dry run (B35).** `gos-mv-dry-run` (`dry_run.dry_run`) registers each rendered metric view under a scratch name (`scratch_<project>_<view>_<hash6>`), queries one dimension and every measure with `MEASURE()` and `LIMIT 1`, and always drops it with `DROP VIEW IF EXISTS`; `sweep` removes leftovers. `strip_materialization` removes the `materialization:` block for the dry run, because dropping a materialized metric view leaves pipeline objects behind ([session 61](../sessions/2026-12-15_w2-6-61-registration-dry-run.md)). Gate check `mv_dry_run` (run kit session 05).
* **Dimension coverage (B37).** Report-driven dimension coverage and measure naming checks ([session 66](../sessions/2026-12-15_w2-7-66-dimension-coverage.md)).

## Dependencies

- L100 system-level patterns (governance, observability, security, error handling)
- Previous waves' outputs (see L100 wave descriptions)

## Open Questions

_To be resolved during L200 detailed design._

## Testing Strategy

_To be defined per component._

## Deployment

Deployed as part of the Genie Build Waves pipeline. See L100 for the overall orchestration model.
