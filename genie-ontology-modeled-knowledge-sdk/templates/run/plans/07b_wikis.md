# Session 07b: UC Wikis

## Scope
Draft one Unity Catalog wiki (Beta) per `{{domain_name}}` source table and per registered metric view, lint every draft for sensitive data, and, in `apply` mode only, upsert the drafts through the wikis API as drafts (publishing is opt-in). Runs in wave 4 beside sessions 07 and 08, after metric view registration. Does not deploy and does not change `COMMENT ON` comments.

## Context
* SDK functions (`genie_ontology_modeled_knowledge_sdk.wikis`): `load_profiles(dir)`, `load_metric_views(dir)`, `draft_wikis(profiles, metric_views, pages) -> dict[str, str]`, `lint_drafts(drafts)` / `lint_sensitive(text)`, `write_drafts(drafts, project_dir)`, `upsert_wikis(client, drafts, publish=False, catalog=..., schema=..., dry_run=False)`, `RestWikisClient(ws)`, `wikis_mode(cfg, capabilities)`.
* Mode: `features.previews.wikis` in `sdk_config.json`, resolved with `docs/previews/capabilities.json` (`wikis_mode`). `off`: do nothing and end `pass`. `suggest` (default): drafts and lint only. `apply`: drafts, lint, then the upsert. A failed probe already dropped `apply` to `suggest` (D4).
* Inputs: `docs/data_profiles/*.md` (session 04, `## Wiki inputs` section), `ontology-metric-views/metric_views/` (manifest and YAMLs), glossary terms in `docs/semantics/` (`pages.parse_glossary`) for the Sources list.
* Metric view drafts are keyed by view name; the upsert qualifies them with the metric view catalog and schema of the target (the `ontology-metric-views` bundle variables for `{{bundle_target}}`). Source table drafts use the table full name.
* Platform facts (B17 C13, C14): `GET` returns 404 when there is no wiki; `PATCH` with `update_mask` creates or updates. `CREATE OR REPLACE VIEW` drops a metric view's wiki, so this session re-applies every wiki after each registration run, from the committed drafts.
* Writing a wiki needs `MANAGE` or ownership on the table, schema or catalog. Objects without it are skipped with an owner request (shared or sample source tables usually are). Approvals: the wiki writes in `apply` must be in the session's `authorizations`; publishing (`publish=True`) needs its own approval.
* Sensitive data: wikis have no customer-managed key support. A draft with lint findings is never upserted; fix the profile's `## Wiki inputs` (owned by session 04) rather than the draft.

## Tasks
1. Resolve the mode with `wikis_mode`. If `off`, write `docs/wikis/wikis_results.md` saying "wikis off" and stop.
2. Load profiles, metric views and glossary terms; run `draft_wikis` and `write_drafts` (writes `docs/previews/wikis/<object>.md`).
3. Run `lint_drafts`. List every finding (rule and line, never the value) in `docs/wikis/wikis_results.md` and raise an owner request per blocked object.
4. Only in `apply`: run `upsert_wikis(RestWikisClient(ws), drafts, publish=False, catalog=..., schema=...)` with `dry_run=True` first, then live. If the result `mode` is `suggest`, record its warnings and requests: this is not a failure.
5. Only in `apply`: run the upsert a second time and confirm `changes` is 0.
6. Write `docs/wikis/wikis_results.md`: one row per object with full name, kind, action (`created`, `updated`, `unchanged`, `blocked`, `skipped`), state and reason; then the effective mode and the owner requests.

## Acceptance Criteria
- [ ] A draft exists in `docs/previews/wikis/` for every source table and every registered metric view (unless the mode is `off`).
- [ ] No upserted draft has lint findings; blocked objects are listed with an owner request.
- [ ] In `apply`, the second upsert reports 0 changes, and no wiki was published without an approval.
- [ ] A dropped `apply` (disabled feature or missing `MANAGE`) is recorded as a warning and an owner request, and the session still ends `pass`.

## Owned Paths
- `docs/previews/wikis/**`
- `docs/wikis/**`

## Dependencies
- Session 04: profiles with `## Wiki inputs`. Session 02: glossary terms. Session 06: registered metric views.
