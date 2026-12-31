# Build 6 Pages and Business Context: Unknowns

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research notes for build 6

## Field findings

* Generated Pages repeated definitions that already live in metric view comments; reviewers wanted process and impact context (how the term is used, what decision it drives), not another definition.
* Pages leaned on web sources; customers wanted their own documents first.
* Drafts are visible early to people with access to the domain, which surprised stewards.
* Business metadata lived in an external metadata catalog, not in Unity Catalog.
* Teams had prior ontology or knowledge-graph assets to import.

## Unknowns

| # | Unknown | Proposed probe |
|---|---|---|
| 6-U1 | Does a wiki survive `CREATE OR REPLACE VIEW` if re-applied in the same job run (C5, observation 39)? | Registration job re-applies wikis; integration check lists wikis after a tuning registration |
| 6-U2 | Wiki markdown rendering and the response when the wikis preview is off (observation 71) | Probe with the preview on and off; pin codes in `previews.py` |
| 6-U3 | `MANAGE PAGES` read-only check and the publish `PATCH` (observation 73) | Scratch development domain with owner approval |
| 6-U4 | External metadata catalogs over MCP: which ones expose an MCP server and what shape their results have | Catalog list per customer; treat as an optional MCP input read by session 03 slots |
| 6-U5 | Importing prior ontology or graph assets (RDF/OWL, CSV term lists) | Parser for a CSV term list first; RDF later |
| 6-U6 | Review flow: repository PR versus Ontology Manager review | Document both; default is repository PR for Pages kept as files |

## Sources

* `docs/build-2-observations.md` rows 39, 71, 73
* `docs/research/uc-wikis-and-pages.md`
