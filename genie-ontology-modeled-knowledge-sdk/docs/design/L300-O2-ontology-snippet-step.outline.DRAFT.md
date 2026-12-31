# L300-O2 — Ontology Snippet Step (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: planned L300 under [L200-O](L200-O-scale-out-discovery.outline.DRAFT.md); written after spikes 3b-S6..S9 pin the MCP schemas

## 1. Access path

* Primary: Genie Code session calls the Genie One MCP server's Unity Ontology tools (inherits the identity's MCP connections; spike 3b-S6).
* Fallback: notebook cell with an MCP client over HTTP to the Unity Gateway MCP URL (spike 3b-S9).
* Not triggered: `ontology_snippets.mode = off`, CMK workspace, MCP unavailable or no `EXECUTE`; status `pass` with the reason.

## 2. Probe questions

* Sources: `domain_context`, KPI and rule candidates from `03m`, table and column names and joins from `04m`.
* Bounded by `max_questions`; deduplicated; no data values.

## 3. Calls

* `ontology_list_domains` once; `ontology_search` per question (input schema from spike 3b-S7); `ontology_get_asset_info` per distinct hit, bounded by `max_asset_reads`; back off on HTTP 429.
* Never `ontology_create_page`; `ontology_submit_feedback` pending owner decision.

## 4. Output contract `docs/context/ontology_snippets.md`

* Header: identity used, workspace capability notes, counts.
* Table columns: `id`, `kind` (metric_definition, business_rule, trusted_source, caveat, term), `snippet` (text, no row-level data), `source_asset`, `tables_columns`, `verification` (verified, column_missing, out_of_scope, conflict), `consumer` (05, 07, 07b), `notes`.
* Conflicts become open questions for the build 4 report.

## 5. Consumers

* Session 05 may add a measure or dimension only from a `verified` row and cites the row id.
* Sessions 07 and 07b use rows as Page and wiki candidates (process context, synonyms).

## 6. Tests

* Fixture responses (redacted) for each tool; classification and verification unit tests; not-triggered paths.
