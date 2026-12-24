# L200-K — UC Wikis

Matthew Giglia | Field Engineering
Version: 0.2 | Date: 2026-12-24 | Status: Shipped in build 2 (SDK 0.2.x); UC wikis are Beta

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 5.6 (run kit session 07b)
**Request:** [B25](../plans/build-2/REQUESTS.md#b25-uc-wikis-beta); decision D4
**Research:** [B17 platform checks C13, C14](../research/platform-pattern-checks.md)

## Scope

One wiki per profiled source table and per metric view (`wikis.KINDS = ("table", "metric_view")`), set by `features.previews.wikis` (`off | suggest | apply`, default `suggest`).

### Drafts

* `wikis.draft_wikis(profiles, metric_views, pages)` builds deterministic drafts from the deep EDA profiles (`docs/data_profiles/<table>.md`), the metric view YAMLs and the related UC Pages.
* Draft file `docs/previews/wikis/<object>.md` (`WIKIS_DIR`), written in every mode except `off`: YAML front matter (`object`, `kind`, `description` up to 200 characters, `sources` = related Page titles) and a markdown body with grain, keys and joins, caveats and sources ([session 64](../sessions/2026-12-15_w2-7-64-uc-wikis.md)).
* Metric views are drafted by name only (the catalog is the environment discriminator); `upsert_wikis` qualifies them with `catalog` / `schema`.
* `lint_sensitive` / `lint_drafts` block sample values and personal identifiers, because wikis have no customer-managed key support. Findings name the rule and line, never the value.

### Upsert (`apply`)

`wikis.upsert_wikis(client, drafts, publish=False, ...)`: per object lint, qualify, `MANAGE` (or ownership) check, `GET`, then `PATCH` only the fields that differ, with `update_mask` always set. REST shape from C13: `GET` / `PATCH /api/2.0/knowledge/tables/<full_name>/page` with `description`, `body`, `state`; 404 `NOT_FOUND` = no wiki. New wikis are `DRAFT` (`STATES = ("DRAFT", "PUBLISHED")`); `publish=True` promotes; a published wiki is never unpublished; a second run makes 0 changes.

### Shipped vs decided

* **Re-upsert after every registration.** B17 C14 showed `CREATE OR REPLACE VIEW` drops a metric view's wiki, so the upsert runs after each registration from the committed drafts.
* **Errors drop to `suggest`.** Any wikis API error other than 404 (feature off or no rights) drops the run to `suggest` with a warning and an owner request (D4), never a failure. The feature-disabled error code itself was not observed in B17.
* **MANAGE at setup.** The setup probe does not check MANAGE on the schema; it is checked per object at upsert time, and objects owned by a group whose membership cannot be resolved are skipped with an owner request.
* **Comments stay.** `COMMENT ON` is kept: wikis and comments do not sync, and Genie and `information_schema` read the comments, so metric view YAML comments remain the source for those.

## Dependencies

* Wave 3 profiles ([L200-D](L200-D-deep-eda.md)), Wave 5.5 Pages ([L200-F](L200-F-registration-pipeline.md)), registered metric views
* Preview probe `previews.probe_wikis` ([L200-L](L200-L-preview-gating-and-recommendations.md))

## Open Questions

1. The API covers tables only (C13); metric view wikis use the same table path.
2. Group ownership resolution for MANAGE is not implemented.

## Testing Strategy

| Test | Level | Check |
|---|---|---|
| Draft render / parse | Unit | round trip, deterministic output |
| Sensitive lint | Unit | seeded PII and sample values blocked |
| Upsert idempotence | Unit (fake client) | second run 0 changes; published never unpublished |
| Run kit 07b | Run | drafts present for every object; in `apply` the wiki matches the draft |

TPC-H: drafts for the 7 metric views are in `examples/tpch/docs/previews/wikis/` ([session 76](../sessions/2026-12-18_w2-14-76-tpch-wikis.md)).

## Deployment

No bundle resource: wikis are written through REST by the run kit session (`RestWikisClient(ws)`), after DAB 1 registration.
