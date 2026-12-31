# L200-F — Metric View & Pages Registration Pipeline

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 (v0.1-draft 2026-11-24; build 2 changes below)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Waves 5 + 5.5

## Scope

This component handles the registration of metric views and UC Pages:

### Wave 5: Metric View Registration

Uses the DAB 1 forEach workflow:

1. **generate-manifest** — reads `metric_views/` directory, outputs JSON array as task value
2. **register-each-mv** — forEach task with concurrency 4:
   - Reads YAML from repo
   - Substitutes `${var.source_catalog}`, `${var.source_schema}`, `${var.target_catalog}`, `${var.target_schema}`
   - Executes `CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`
   - Validates view was created
3. **smoke-test** — queries each MV with `MEASURE()` syntax
4. **cardinality-test** — verifies join cardinality doesn't inflate measures

> See [Diagram 04 — forEach Registration Flow](../diagrams/mermaid/04_foreach_registration_flow.md)

### Wave 5.5: UC Pages Registration

Uses a Genie Code workflow task (not SQL DDL):

1. Reads glossary candidates from `docs/semantics/`
2. Formats each as a UC Page (definition, business context, data usage, related terms, source)
3. Calls the Pages API to register each page
4. Associates pages with domain/subdomain (if created via opt-in Domain Wave)

### Testing Strategy

| Test | Level | What It Validates |
|---|---|---|
| YAML structure | Static | Required keys, unique names, no hardcoded catalogs |
| Bundle validate | Deploy | `databricks bundle validate -t dev` |
| Smoke query | Runtime | Each MV is queryable with `MEASURE()` |
| Cardinality | Runtime | Joins don't inflate measures |
| Type check | Runtime | Measures return expected types |

## Build 2 Changes (SDK 0.2.x)

* **Relationships task (Wave 5.2, B23).** After `register_each_mv`, the condition task `check_mv_relationships` (job parameter `enable_mv_relationships`, default `"false"`) gates `register_relationships`, which drops and re-adds every relationship of the domain on every run, because `CREATE OR REPLACE VIEW` removes them (B17 C11). Gate check `relationships`. See [L200-J](L200-J-relationships-and-query-time-joins.md).
* **Task values (B30).** `register_single_mv` no longer sets task values ([session 49](../sessions/2026-12-15_w2-2-49-register-single-mv-task-values.md)).
* **Pages preflight and terms (B6, B41).** Title-collision preflight (`pages.title_collisions`) and `values_from_eda` on glossary terms ([session 53](../sessions/2026-12-15_w2-2-53-pages-preflight-and-terms.md)).
* **Pages publish flag (B26, D8).** Pages are written as DRAFT. `features.previews.pages_publish` (`pages_status` is the back-compat alias) controls publishing: `pages.publish_mode` / `publish_plan`; `apply` PATCHes the state with `update_mask=state` (`apply_publish`); `write_publish_preview` writes `docs/previews/pages_publish.md` in both modes. A 403 or other refusal drops to `suggest` with an owner request ([session 65](../sessions/2026-12-15_w2-7-65-pages-publish-flag.md)). Listing pages pages through `next_page_token`, and a non-admin gets 403 (B17 C15).
* **Wikis (Wave 5.6).** Wikis are upserted after registration in run kit session 07b; see [L200-K](L200-K-uc-wikis.md).

## Dependencies

- L100 system-level patterns (governance, observability, security, error handling)
- Previous waves' outputs (see L100 wave descriptions)

## Open Questions

_To be resolved during L200 detailed design._

## Testing Strategy

_To be defined per component._

## Deployment

Deployed as part of the Genie Build Waves pipeline. See L100 for the overall orchestration model.
