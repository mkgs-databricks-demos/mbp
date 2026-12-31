# Session 53 (wave 2-2): Pages: Title Collisions, Metric Views in Data Usage, values_from_eda (B6, B40 item 3, B41)

Run `1052560486948722`, mode `edit`, branch `mg-genie-ontology-build-2-plan` (checked read-only). Mocked tests only; no live API calls, no Git commands, no deploy.

## Problems and root causes

* **B6:** a glossary title that already exists on another project's page in the shared domain surfaced only in the live run (`exists_not_owned`). Nothing listed same-title pages in the domain before the build.
* **B40 item 3:** `pages.Term` had no place for registered metric view names, so "Data usage" never named them.
* **B41:** the `values_from_eda` marker existed only as a line inside a `## Values from EDA` extra section; `parse_glossary` did not carry it as a flag, and there was no term-level way to say values must be withheld.

## Changes (`src/genie_ontology_modeled_knowledge_sdk/pages.py`)

1. **`title_collisions(client, domain_id, terms, *, only_ids=None) -> list[str]`** (the contract for session 51). Lists only `domains/<id>` (read-only), compares titles case-insensitively, ignores pages from other domains even if the client returns them, and skips pages whose id is in `only_ids`. Returns the term titles in input order, without duplicates. `ValueError` on an empty `domain_id`. Accepts `Term` objects or plain titles.
2. **Dry run lists collisions:** `upsert_pages` dry runs without `only_ids` now add the flag `exists_in_domain` to `reason` when a same-title page already exists in the domain (flags joined with `"; "`). With `only_ids` the existing `exists_not_owned` skip still applies. Live runs are unchanged.
3. **`source_tables(term)`** parses the `Source tables:` line(s) of Data usage (comma-separated, first word per entry, backticks and a trailing period removed, `not yet mapped` ignored).
4. **`link_metric_views(terms, registered) -> list[Term]`**: `registered` maps a source table full name to the registered metric view full names on it (str or list; matched case-insensitively, without backticks). Returns copies with `metric_views` set (existing first, then new, deduplicated); inputs are not changed. `_render_body` adds a `Metric views: \`a\`, \`b\`` line at the end of "Data usage" (or a Data usage section with only that line).
5. **`Term.values_from_eda: bool = False`** and **`Term.sensitive: bool = False`** (new front matter keys, parsed as booleans, `ValueError` on other values; `write_terms` mappings accept them; `render_term_file` writes them only when true). When `values_from_eda` is true the page gets `## Values (from EDA)` right after Data usage, built from the term's `## Values from EDA` (or `## Values (from EDA)`) section with the marker line removed, plus `Profiling source: deep EDA table profiles (docs/data_profiles/).`; `_Not yet profiled._` when there is no section. A sensitive term shows a "values withheld" note instead, and its values section is dropped from the page even without the flag.
6. `Term.metric_views` is derived at page time: it is excluded from the term-file keys, so `write_terms` rejects it and term files never carry it. New Term fields were added after `path`, so positional construction is unaffected.

Terms without the new keys render byte-identical to before: checked against `tests/fixtures/glossary/golden/pre_0_2_0.json`, which I generated from the pre-change code (a `/tmp` copy) and checked to match that code's output again after writing it.

## Tests and fixtures

* `tests/test_pages.py`: 13 new tests (golden byte-identity, values_from_eda round trip and section order, mapping input, sensitive withholding with and without the flag, an unflagged values section renders as before, a bad flag raises, `title_collisions` with same-title page / `only_ids` / empty domain / leaky client, dry-run `exists_in_domain`, `source_tables`, `link_metric_views` rendering and idempotency, Data usage without text, a live upsert with linked views that is idempotent).
* `tests/fixtures/glossary/eda/return_flag.md` (`values_from_eda: true`), `tests/fixtures/glossary/eda/customer_phone.md` (`values_from_eda` + `sensitive`, fake values that must never reach a page), `tests/fixtures/glossary/golden/pre_0_2_0.json`, README updated. `parse_glossary` is not recursive, so the three top-level fixture terms (and every existing count-based test) are unchanged.

## Checks (in a `/tmp` copy of build_root)

| Check | Result |
|---|---|
| `pytest tests/test_pages.py` | pass (54 passed) |
| `pytest` (full, after `pip install --upgrade databricks-sdk`) | pass (581 passed, 3 skipped). With the image's databricks-sdk 0.122.0, `test_sdk_services.py::test_installed_sdk_meets_floor` fails (environment only, not a code issue) |
| `ruff check` / `ruff format --check` on `pages.py`, `test_pages.py` | pass |
| `ruff check .` (whole tree) | 3 errors, all in files of other wave 2-2 sessions in progress (`release.py` E501, session 50; `setup_project.py` F401 x2, session 51); `ruff format --check .` would reformat 2 files that are not mine (one is `tests/test_release.py`) |
| `mypy src` | pass after the databricks-sdk upgrade (with 0.122.0: `skills_publish.py` `catalog.Skill` missing, not my file) |

## Decisions and assumptions

* The plan did not say how a term is "marked sensitive". I added a `sensitive: true` front matter key. The deep EDA skill marks sensitive columns in profiles, not terms.
* "The dry run lists collisions": without `only_ids` the dry run cannot tell the project's own page from another project's, so it flags `exists_in_domain` (advisory) rather than changing the action. A re-run of a project that passes no `only_ids` will see this flag on its own pages; passing `only_ids` (from `pages_registration.md`) removes it.
* The section name stays `## Values from EDA` in term files (today's skill convention); on the page it is `## Values (from EDA)`. A `values_from_eda: true` line in the section is not treated as the flag (only the front matter key is), so existing files render as before.
* `link_metric_views` does not read `registration_results.md` itself, as the contract says: the caller builds the table -> metric view map (`registration_results.md` lists view names, not source tables; the YAML `source`/`joins` give the tables).

## Requests and notes for other sessions

* **Session 51 (setup hardening):** call `pages.title_collisions(client, pages_domain_id, terms, only_ids=...)`; it takes `Term` objects or plain titles and raises `ValueError` without a domain.
* **Sessions 58 (`ontology-deep-eda`) and 66 (`ontology-domain-research`):** document the `values_from_eda: true` and `sensitive: true` front matter keys (`write_terms` now accepts both). The current domain-research text says the marker is a section line because `write_terms` did not accept the key; that is no longer true.
* **Session 72 (wave 4 check / plan 07):** the check can use `pages.source_tables(term)` and `Term.metric_views` after `link_metric_views`; a page is linked when its body has the `Metric views:` line. The TPC-H term files from build 0 have no `Source tables:` line yet, so they map to no view until the TPC-H glossary is refreshed.

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/pages.py`
* `tests/test_pages.py`
* `tests/fixtures/glossary/README.md`
* `tests/fixtures/glossary/eda/return_flag.md` (new)
* `tests/fixtures/glossary/eda/customer_phone.md` (new)
* `tests/fixtures/glossary/golden/pre_0_2_0.json` (new)
