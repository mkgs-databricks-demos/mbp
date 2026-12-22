# Session 07: UC Pages Registration

## Scope
Publish the `{{domain_name}}` glossary as UC Pages. Parse the terms, link the registered metric views, run a dry-run upsert, then do the live upsert as DRAFT. Apply the `pages_publish` flag (`off | suggest | apply`). Associate pages with the domain/subdomain when one exists, and record the results in `docs/pages/` and `docs/previews/pages_publish.md`. This session runs in parallel with session 08 and does not deploy.

## Context
* Skill: the platform `discover-pages` skill covers the Pages API. The SDK wraps it.
* SDK functions (`genie_ontology_modeled_knowledge_sdk.pages`): `parse_glossary(dir)`, `source_tables(term)`, `registered_view_map(mv_bundle_dir, params, registered=None)`, `link_metric_views(terms, registered)`, `to_page_payload(term, domain_id=None)`, `upsert_pages(terms, client, dry_run=True)`, `publish_plan(results, mode, probe=...)`, `apply_publish(client, plan)`, `write_publish_preview(plan, project_dir)`, `PagesClient`, `RestPagesClient(ws)`. Probe: `genie_ontology_modeled_knowledge_sdk.previews.probe_manage_pages(ws, pages_domain_id)` (read-only).
* Inputs: `docs/semantics/` (session 02) and `docs/context/glossary_candidates/` (session 03, may be absent). When both define a term, the `docs/semantics/` version wins and the context candidate's synonyms and sources are merged in. `docs/research/05_domain_subdomain_proposal.md` gives the domain structure. `docs/registration/registration_results.md` lists the registered metric views to link from Data usage.
* Prerequisite (wave `manual_prereqs`): `sdk_config.json` `pages_domain_id`, an existing Discover domain the owner controls. Without it, run the dry run only and end `pass` with "publishing deferred" in `pages_results.md`.
* Live upserts always pass `domain_id` = `pages_domain_id` and `status=DRAFT`: SDK-created pages are always drafts (D8). Publishing happens only through the `pages_publish` flag.
* `pages_publish` mode: `config.resolve_modes(cfg, previews_probes)["features"]["pages_publish"]` (`features.previews.pages_publish`, else the back-compat alias `pages_status`: `PUBLISHED` = `apply`, `DRAFT` = `suggest`, else `default_mode`, default `suggest`, D4).
  * `off`: drafts only; write nothing about publishing.
  * `suggest` (default): drafts, plus `docs/previews/pages_publish.md` (pages to publish, grants needed) and a normal-priority owner request in your status file.
  * `apply`: meant for promoted targets at promotion through the normal SDLC / CI-CD (D5); a dev build on the feature branch produces drafts. Publish only after `probe_manage_pages` is `enabled`. A failed probe or a refused publish drops to `suggest` with a warning and an owner request; it is never a session failure (D4).
  * Certification is only listed as a curator suggestion in `pages_publish.md`; never certify a page.
* Approvals: creating and updating pages in that domain is approved in the session's `authorizations`. Creating domains is opt-in (design decision 2). Propose them in `docs/pages/domain_proposal.md`, but do not create a domain unless the prompt approves it.

## Tasks
1. Parse both glossary folders and merge the terms.
2. Link metric views (B40 item 3): build the map from each source table full name to the registered metric views that read it with `registered = registered_view_map("ontology-metric-views", params, registered=views)`, then `terms = link_metric_views(terms, registered)`. `params` is `docs/registration/resolved_target.json` (target `catalog` and `schema`) plus `source_catalog` and `source_schema` from the `ontology-metric-views` bundle variables for target `{{bundle_target}}`; `views` are the views `docs/registration/registration_results.md` lists as registered. Do not write your own YAML walk: a view reads its `source` and every join `source` at any depth, including nested (snowflake) joins under `joins[].joins`, and the helper (`mv_yaml.referenced_tables`) lists them all, so a term's table reached only through a nested join links to that view too. Every term whose `Source tables:` map to a registered metric view gets a `Metric views:` line with that view's full name in "Data usage".
3. Run `upsert_pages(terms, RestPagesClient(ws), dry_run=True)` and write the planned creates and updates to `docs/pages/pages_dry_run.md`.
4. Only when `pages_domain_id` is set: run the live upsert with that `domain_id` and `status="DRAFT"`. Otherwise skip to task 6 and record "publishing deferred".
5. Publishing: `plan = publish_plan(results, mode, probe=probe_manage_pages(ws, pages_domain_id))`; in `apply`, `plan = apply_publish(RestPagesClient(ws), plan)`; then `write_publish_preview(plan, project_dir)` (writes nothing in `off`). Copy `plan.warnings` to your summary and `plan.requests` to your status file as owner requests (normal priority).
6. Write `docs/pages/pages_results.md` with one row per term: term, action (created, updated or unchanged), page id, status (DRAFT or PUBLISHED), domain/subdomain, linked metric views, error.

## Acceptance Criteria
- [ ] `pages_results.md` has one row per merged term with page id and status, and no row has an error; or it says "publishing deferred" after a clean dry run.
- [ ] No domain was created without an approval.
- [ ] Page ids are recorded for the tuning stage.
- [ ] Every SDK-created page was created as DRAFT; pages are PUBLISHED only in `apply` mode after an `enabled` `MANAGE PAGES` probe. With `suggest` (the default), `docs/previews/pages_publish.md` exists; with `off`, it is not written. A dropped `apply` is a warning plus an owner request, and the session still passes.
- [ ] No page was certified.
- [ ] Data usage check (wave 4 gate, B40 item 3): for every term whose `Source tables:` (`pages.source_tables(term)`) include a table of a registered metric view, the page body's "Data usage" has a `Metric views:` line naming that view's full name. A term with a mapped table but no such line fails the check.

## Owned Paths
- `docs/pages/**`
- `docs/previews/pages_publish.md`

## Dependencies
- Sessions 02 and 03: glossary files. Session 06: registered metric views.
