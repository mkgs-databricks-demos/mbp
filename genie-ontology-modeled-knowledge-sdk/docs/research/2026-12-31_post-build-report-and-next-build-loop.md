# Post-build Report and the Next-build Loop

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research for build 4

## Problem

A build ends with many useful findings spread across `docs/`: preview recommendations, tuning summaries, EDA data quality flags, owner requests in status files, coverage gaps. Field teams then write the "what next" email by hand. Business owners never see the open questions in one place, and their answers arrive in chat, not as an input the next build can read. Two field runs showed the cost: owners asked for one open-questions document per build, and a team was unsure whether to restart from the first build or add a follow-up build.

## What the report contains

One report per build, `docs/report/next_steps.md`, plus one business-facing `docs/report/open_questions.md`. Every item has a **suggested owner role** (business owner, data steward, platform admin, data engineer, SDK operator) and an **order** (now, before next build, later).

| Section | Content | Built from |
|---|---|---|
| Summary | What was built (domains, metric views, Pages, agents, dashboard), accuracy curve, verdict | registration results, tuning summary, preview recommendations |
| Open questions | Business questions the build could not answer itself: ambiguous definitions, conflicting snippets, unmodeled fields, benchmark defects needing a business answer | context `## Open questions`, `ontology_snippets.md` conflicts, `coverage_gaps.md`, `benchmark_defect` tags |
| Data quality findings | Each finding with the **query that proves it** (read-only, bounded, no row-level values from sensitive columns), its effect on answers, and a suggested fix | EDA `## Data quality flags`, orphan rates, row-filter artifacts (build 7) |
| Governance advice | Missing column comments, tags, certification candidates, owner and steward gaps, Pages review state | EDA column comments, `information_schema` tags, Pages results |
| Silver suggestions | Tables or columns the build needed but found only in gold, pre-aggregated or missing | EDA lineage counts, build 7 silver-first notes |
| Likely subject experts | People or groups associated with the domain's assets and pages, found with Unity Ontology functions (asset owners, page authors), never inferred from query history | `ontology_get_asset_info`, UC ownership |
| MCPs to add | External sources the business context pointed to (ticketing, document stores, external metadata catalogs) | context extraction, Pages templates (build 6) |
| Sub-agents | Router and table sub-agent recommendations | `subagents.md`, `agent_composition.md` (build 7) |
| Test plans and SDLC | Promotion path (dev to test to prod catalogs), benchmark hand-off, business sign-off steps | CI/CD L100 section, build 8 sign-off |
| Restart or follow-up | Recommendation: re-run the initial build, or add a follow-up build | rules below |
| Run-vs-run comparison | When a previous build exists | rules below |

## Feeding answers back

* `open_questions.md` has stable ids (`OQ-<build>-<n>`), plain-language questions, why each matters, and an empty answer field. It is sent to business owners as a document (the SDK never sends it).
* Answers come back as a new input file, `docs/inputs/answers/<build>.md` (or a list in `sdk_config.json` `answers_files`), parsed by a new helper. Wave 0 lists answered and unanswered ids in `docs/inputs_report.md`.
* A **next-build planner skill** turns answers plus the report into a Build Waves plan request for the genie-build-waves planner: which waves to re-run, which inputs changed, which owner decisions apply. It produces the request; the planner (framework) produces the manifest.

## Restart the initial build or add a follow-up build

| Situation | Recommendation | Why |
|---|---|---|
| Source scope changed (new schemas, silver instead of gold), domain split changed, or more than about a third of metric views would change | Re-run the initial build (full regeneration; resolved decision 6) | Synthesis, Pages and agents depend on the whole model; patching invites drift |
| Answers refine definitions, add fields or Pages, tune agents; the model and scope stay | Follow-up build: append waves (archived earlier waves, `rerun_sessions` once the framework release lands) | Keeps tuning history and benchmark continuity |
| Only benchmark or tuning issues | Follow-up build from the benchmark waves | Avoids redeploying unchanged assets |

## Run-vs-run comparison

Compare two builds of the same project: metric view, measure and dimension counts (added, removed, renamed); relationships; Pages and wikis; agent source counts; benchmark accuracy on the **shared question ids and the same split** (build-3 request C10: like-for-like only); coverage gaps; data quality findings opened and closed; SDK version of each (C2). Output `docs/report/run_comparison.md`.

## Inputs the report needs from other builds

* Build 5 pre-flight findings (access, masked twins, dev/temp tables, CMK) feed the governance and data quality sections.
* Build 7 agent composition and silver suggestions.
* Build 8 success questions and sign-off status.
The report degrades gracefully: a missing input becomes a one-line `not available in this build` note.

## Open questions

1. Report wave placement: after preview recommendations (wave 15) and before the cross-domain router, or last?
2. Subject experts: allowed to name individuals in a customer report, or roles and groups only by default?
3. Answers format: markdown with ids, or a CSV/sheet the business can fill?

## Sources

* Existing run kit outputs: `templates/run/waves.json` waves 13-15; `docs/previews/RECOMMENDATIONS.md` pattern
* Build-3 requests C2, C10 (`docs/plans/build-3/REQUESTS.md`)
* Unity Ontology MCP tools: https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/
