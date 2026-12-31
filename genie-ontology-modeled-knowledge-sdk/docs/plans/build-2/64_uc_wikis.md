# Session 64: UC Wikis (B25)

## Scope
`wikis.py` drafts one wiki per source table and metric view into `docs/previews/wikis/<object>.md`, upserts drafts through the wikis API in `apply` after checking `MANAGE`, keeps `COMMENT ON`, and lints for sensitive data; run kit plan `07b_wikis.md`. Mocked tests only (live on TPC-H in session 76).

## Context
* [REQUESTS B25](REQUESTS.md#b25-uc-wikis-beta); API shapes and disabled-feature responses from B17 (session 48, check "wikis across CREATE OR REPLACE").
* Wiki body: one-line description; grain, keys and caveats from EDA; sources = related Pages. Publish is opt-in.

## Tasks
1. New `wikis.py`: `draft_wikis(profiles, metric_views, pages) -> dict[str, str]`, `lint_sensitive(text) -> list[str]`, `upsert_wikis(client, drafts, publish=False)`.
2. `skills/ontology-deep-eda/SKILL.md`: the wiki body inputs it must record.
3. New `templates/run/plans/07b_wikis.md` (wave 4).
4. Tests: sensitive lint blocks sample values and personal identifiers; disabled-feature response drops to suggest.

## Acceptance Criteria
- [ ] B25 acceptance criteria as mocked tests; `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/wikis.py`, `skills/ontology-deep-eda/**`, `templates/run/plans/07b_wikis.md`, `tests/test_wikis.py`

## Dependencies
- Sessions 55, 57, 58.
