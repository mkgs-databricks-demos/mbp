# Small Builds: Research and Design (review gate)

Matthew Giglia | Field Engineering
Date: 2026-12-31 | Branch: `mg-gomk-small-builds-plan` | Status: stopped at the review gate (owner approval pending)

## Scope

Discovery-and-design pass for the accepted small-build plan (builds 3, 3b, 4-9): research, glossary candidates, Mermaid diagrams, L100 v0.3 outline, one L200 outline per build, two planned L300 outlines. No code, no SVG or HTML renders, no full L100/L200s.

## Read first

README, PROJECT_MEMORY, CHANGELOG, design L100 v0.2 and L200-A..M, build-2 and build-3 requests, build-2 observations, run kit `templates/run/waves.json`, the deep EDA and context extraction skills, `geniespace.py` (`MAX_DATA_SOURCES` = 50), `subagents.py`, `config.py`, the config schema, and the genie-build-waves manifest schema on main.

## Files written

* Research: `docs/research/2026-12-31_scale-out-discovery-limits.md`, `..._unity-ontology-mcp-snippets.md`, `..._agent-composition-tables-vs-metric-views.md`, `..._post-build-report-and-next-build-loop.md`, `..._build-3-hygiene-notes.md`, `..._build-5-preflight-unknowns.md`, `..._build-6-pages-context-unknowns.md`, `..._build-7-silver-first-unknowns.md`, `..._build-8-benchmark-integrity-unknowns.md`, `..._build-9-customer-path-versioning-unknowns.md`
* Semantics: `docs/semantics/2026-12-31_small-builds-glossary-candidates.md` (15 terms)
* Diagrams: `docs/diagrams/mermaid/08_scale_out_discovery_waves.md`, `09_post_build_report_loop.md`, `10_agent_composition_decision.md`, `11_small_build_sequence.md`, `12_ontology_snippet_step_sequence.md` (all five parse with Mermaid 11)
* Design (drafts): `docs/design/L100-v0.3-outline.DRAFT.md`, `L200-N`..`L200-U` outlines, `L300-O1` and `L300-O2` outlines

## Key findings

* The Jobs 1,000-task limit is not binding: slots are `for_each` iterations; the run kit is about 225 tasks and 3b adds about 24.
* Genie Code concurrency per identity is undocumented: spike 3b-S1 before setting the default of 20.
* Warehouse sizing matters at 20 profilers: about one cluster per 10 concurrent queries (classic and pro).
* Unity Ontology tools (`ontology_search`, `ontology_get_asset_info`, `ontology_list_domains`, plus two write tools) run as the caller and are permission-filtered; snippets do not support CMK, the same workspace class where Pages fail.
* Deploy waves must be single-session, so the agent composition session cannot share wave 3 with registration.

## Next

Owner review of the review artifact "GOMK SDK Small Builds Design Review" (questions R1-R16). After approval: render diagrams 08-12 to SVG and HTML, write the full L100 v0.3 and the L200s, then the build-3 and build-3b plans.
