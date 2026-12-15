# Session 65: Pages Publish Flag (B26)

## Scope
`pages_publish` (`off | suggest | apply`, default `suggest`): pages are always created as DRAFT; `suggest` writes `docs/previews/pages_publish.md` and an owner request; `apply` publishes after a `MANAGE PAGES` check, dropping to `suggest` on failure. `pages_status` stays a back-compat alias. Mocked tests only.

## Context
* [REQUESTS B26](REQUESTS.md#b26-pages-publish-flag-beta); D4, D5 (dev builds produce drafts; `apply` is for promoted targets), D8.
* The `MANAGE PAGES` probe belongs in `previews.py` (created by session 57); you own it in this wave.
* Certification is listed as a curator suggestion, never applied.

## Tasks
1. `pages.py`: `publish_plan(...)`, `publish(client, ids)`, mode handling; `pages_status` alias.
2. `previews.py`: `MANAGE PAGES` probe.
3. `templates/run/plans/07_uc_pages.md`: modes, outputs, and the B40 item 3 wave 4 check text (metric view names in Data usage).
4. Tests: each mode; failed probe drops `apply` to `suggest` with a warning.

## Acceptance Criteria
- [ ] B26 acceptance criteria as mocked tests; `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/pages.py`, `src/genie_ontology_modeled_knowledge_sdk/previews.py`, `templates/run/plans/07_uc_pages.md`, `tests/test_pages.py`, `tests/test_previews.py`

## Dependencies
- Sessions 53, 57.
