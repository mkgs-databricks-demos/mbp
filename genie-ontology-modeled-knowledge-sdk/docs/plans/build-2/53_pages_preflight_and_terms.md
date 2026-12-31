# Session 53: Pages: Title Collisions, Metric Views in Data Usage, values_from_eda (B6, B40, B41)

## Scope
`pages.py`: a title-collision preflight, metric view names in each page's "Data usage", and the optional `values_from_eda` term field. Mocked tests only.

## Context
* [REQUESTS B6](REQUESTS.md#b6-pages-preflight-reports-title-collisions), [B40](REQUESTS.md#b40-scaffold-and-pages-gaps-from-a-consumer-project-build) item 3, [B41](REQUESTS.md#b41-values_from_eda-on-glossary-terms).
* Contract for session 51: `title_collisions(client, domain_id, terms) -> list[str]`.
* Data usage input: `docs/registration/registration_results.md` (registered metric views) and each term's `Source tables:` line. Contract: `link_metric_views(terms, registered: dict[str, list[str]]) -> list[Term]` (metric view full names per source table).
* The skill text for B41 is sessions 58 (`ontology-deep-eda`) and 66 (`ontology-domain-research`); plan 07's wave 4 check text is session 72's.

## Tasks
1. `title_collisions`; the dry run lists collisions.
2. `link_metric_views`; `upsert_pages` renders the full names in "Data usage".
3. `Term.values_from_eda: bool = False`; `parse_glossary` / `write_terms` round-trip it; when true, render `## Values (from EDA)` under Data usage; sensitive terms keep values withheld.
4. Tests and fixtures (a term with and without the key; the without case is byte-identical to the current output).

## Acceptance Criteria
- [ ] B6, B40 item 3 and B41 acceptance criteria pass as mocked tests; `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/pages.py`, `tests/test_pages.py`, `tests/fixtures/glossary/**`

## Dependencies
- Session 46 (lint).
