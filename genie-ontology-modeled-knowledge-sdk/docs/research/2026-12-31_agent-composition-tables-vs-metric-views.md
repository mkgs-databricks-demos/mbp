# Agent Composition: Raw Tables, Metric Views and Table Sub-agents

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research for build 7 (agent composition session); builds on [genie-sub-agents.md](genie-sub-agents.md)

## Question

For each in-scope source table, where does it belong in what a domain exposes to Genie?

1. **Metric views only**: the table is reachable only through metric views (today's SDK default).
2. **Table alongside metric views** in the domain Genie Agent.
3. **Separate table sub-agent** inside the domain (a Genie Agent holding raw tables, attached to the domain router as a sub-agent).
4. **Excluded** from Genie (still documented in EDA).

## Platform facts that decide it

| Fact | Source | Consequence |
|---|---|---|
| A Genie Agent holds at most 50 tables, views or metric views; best practice is "five or fewer" focused tables, and metric views are recommended for pre-defined metrics | Curate an effective Genie Agent | Every raw table added to the domain agent costs one of 50 sources and dilutes focus |
| A Genie Agent uses only attached sources; users need `SELECT` on every attached table | Create and manage a Genie Agent | Adding a raw table widens the access requirement of the whole agent |
| Sub-agents (Beta): up to 50 per parent, 5 levels, 20 sub-agent runs per question; Agent mode only (Chat ignores sub-agents); the parent cannot query a sub-agent's tables or join across sub-agents; each sub-agent answers as the end user | genie-sub-agents.md | A table sub-agent can answer row-level questions but its rows can never be joined with metric-view answers; routing fails in Chat mode |
| Sub-agents are not on the compliance-profile page | genie-sub-agents.md | `regulated_domain` forces `subagents_mode = off` (existing rule) |
| Attach is UI-only today (`subagents.ATTACH_PATH_VERIFIED = False`) | build-2 observation 58 | A table sub-agent is `suggest` (generated file plus manual attach checklist) until attach is verified |
| Metric view relationships and query-time joins exist for cross-view joins | L200-J | Joins belong in the semantic layer, not across sub-agents |

## Decision rules (proposal)

Evaluate per table, in order. The first rule that fires decides.

| # | Evidence | Decision |
|---|---|---|
| R1 | Table is a dev/temp/backup copy, a masked or unmasked twin of another in-scope view, or excluded by the scope filter (build 5) | **Exclude** |
| R2 | Every column the success questions and benchmark need is a measure or dimension of a registered metric view, and the table has no row-level ("list the ...", "show me the record for ...") questions | **Metric views only** |
| R3 | Row-level or lookup questions exist (detail lists, free-text search, single-record lookups) **and** the table is a small dimension or reference table **and** the domain agent has source headroom (current sources + 1 <= 50, with a reserve of 5) **and** users of the agent already have `SELECT` on it | **Table alongside metric views** in the domain agent |
| R4 | Row-level questions exist but R3 fails (large fact, wide event or document table, different access audience, or no source headroom), and `subagents_mode` resolves to `suggest` or `apply` | **Separate table sub-agent** in the domain (no cross-sub-agent joins: questions that need a join with metric-view results stay with the metric views) |
| R5 | Row-level questions exist, R3 fails and sub-agents are off (`regulated_domain` or mode `off`) | **Exclude** from Genie, with an owner question: add a metric view, a curated view, or accept the gap |

Evidence comes from the EDA profile (row count, width, keys, sensitivity flags), the success questions (build 8 makes them a required input), benchmark coverage gaps tagged `unmodeled:` or `row_level`, and the agent plan (`geniespace.plan_agents` source counts).

## Field evidence this addresses

* A large pre-aggregated gold source lost dimensions that users asked for: metric views over it could not answer "by store" or "by SKU" questions; the raw silver table would have (build 7 silver-first also addresses this).
* Users ask record-level questions ("show the open orders for customer X") that metric views answer poorly by design.
* Agents near the source limit: adding raw tables without a budget pushed domains toward a split.

## Output contract (for build 7 session 05b)

`docs/research/agent_composition.md` with one row per source table: `table`, `decision` (`mv_only` | `alongside` | `table_subagent` | `exclude`), `rule` (R1-R5), `evidence` (links to profile sections, question ids), `source_budget` (domain agent sources before and after), `access_note`. Read by session 08 (adds `alongside` tables to the agent) and session 08c (writes table sub-agent files and the router guidance, suggest mode). The routing benchmark (wave 6) adds at least one question per `table_subagent` row and one negative question that must stay with the metric views.

## Open questions

1. Should a table sub-agent be one per domain (all row-level tables together) or one per subdomain?
2. Source reserve: keep 5 of 50 sources free for tuning additions, or less?
3. Placement: the agent composition session cannot share wave 3 with registration (deploy waves are single-session); run it in wave 2 next to synthesis, or in a new wave after registration?

## Sources

* Curate an effective Genie Agent: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/best-practices/
* Create and manage a Genie Agent: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/set-up/
* [genie-sub-agents.md](genie-sub-agents.md) (Beta limits, routing, identity)
* genie-build-waves design rule 7 (deploys are single-writer): `genie-build-waves/docs/manifest-schema.md`
