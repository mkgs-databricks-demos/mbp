# Small Builds — Glossary Candidates

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: candidates for the SDK glossary (new terms from builds 3b-9 research only)

Structured for UC Pages: definition, business context, data usage, related terms, source. Terms already in [sdk-glossary.md](sdk-glossary.md) are not repeated.

---

## Shard

**Definition:** A fixed-size group of in-scope source assets (default 30) that one discovery slot profiles in one session.

**Business Context:** Lets deep EDA scale to use cases with hundreds of tables without one session timing out.

**Data Usage:** Session 01 writes shards to `docs/inputs/shards/eda_shards.json`; slot `04-NN` reads shard NN. Size and count follow `shard_size` and `max_concurrent_sessions` in `sdk_config.json`.

**Related Terms:** Discovery Slot, Shard Plan, Merge Session

**Source:** Build 3b; research 2026-12-31_scale-out-discovery-limits.md

---

## Shard Plan

**Definition:** The run-time assignment of every in-scope asset (or supplemental file) to a shard, written by session 01 before discovery starts.

**Business Context:** Makes parallel discovery deterministic and auditable: every asset belongs to exactly one shard.

**Data Usage:** `docs/inputs/shards/eda_shards.json` and `context_shards.json`; gates check every shard has a profile per asset.

**Related Terms:** Shard, Discovery Slot

**Source:** Build 3b; L300-O1

---

## Discovery Slot

**Definition:** One of a fixed number of pre-rendered discovery sessions (`04-01`..`04-20` for EDA, `03-01`..`03-20` for context) that runs at concurrency `max_concurrent_sessions`.

**Business Context:** Manifests cannot add sessions at run time, so capacity is reserved up front; a slot with no shard ends pass with 'not triggered'.

**Data Usage:** Rendered into waves.json at scaffold time.

**Related Terms:** Shard, Not-triggered Slot

**Source:** Build 3b

---

## Not-triggered Slot

**Definition:** A discovery slot whose shard is empty; it ends with status pass and detail 'not triggered: no shard assigned'.

**Business Context:** Keeps gates strict (only pass is accepted) while allowing small use cases to use few slots.

**Data Usage:** Status file detail; gate counts triggered slots against the shard plan.

**Related Terms:** Discovery Slot

**Source:** Build 2 not-triggered pattern (observation 31)

---

## Merge Session

**Definition:** A session in wave 1b that combines the outputs of all slots into the single contract files later waves read.

**Business Context:** Cross-shard joins and duplicate glossary candidates can only be resolved after every shard is profiled.

**Data Usage:** `04m` writes `data_model_summary.md` (verified cross-table joins and cardinalities); `03m` writes `docs/context/00_source_inventory.md`.

**Related Terms:** Shard, Discovery Slot

**Source:** Build 3b

---

## Ontology Snippet

**Definition:** A unit of learned knowledge Unity Ontology extracts from existing assets (metric definitions, trusted sources, business rules, caveats), with an authority score and permission filtering.

**Business Context:** Existing knowledge in the workspace the SDK should reuse or reconcile rather than re-derive.

**Data Usage:** Retrieved with the Unity Ontology MCP tool `ontology_search`; not available on CMK workspaces.

**Related Terms:** Ontology Snippet Path, Modeled Knowledge

**Source:** Unity Ontology documentation

---

## Ontology Snippet Path

**Definition:** A candidate path for a metric view field, Page or wiki that comes from an ontology snippet and has been checked against EDA.

**Business Context:** Adds proven business definitions to the first build while keeping EDA as the gate.

**Data Usage:** Rows in `docs/context/ontology_snippets.md` with verification state verified, column_missing, out_of_scope or conflict; read by waves 2 and 4.

**Related Terms:** Ontology Snippet

**Source:** Build 3b; L300-O2

---

## Agent Composition

**Definition:** The per-table decision of how a source table is exposed to Genie: metric views only, alongside metric views in the domain agent, in a separate table sub-agent, or excluded.

**Business Context:** Balances accuracy, the 50-source agent limit, access scope and the rule that sub-agents cannot join.

**Data Usage:** `docs/research/agent_composition.md`, read by sessions 08 and 08c.

**Related Terms:** Table Sub-agent, Genie Sub-agent Router

**Source:** Build 7; research 2026-12-31_agent-composition-tables-vs-metric-views.md

---

## Table Sub-agent

**Definition:** A Genie Agent inside a domain that holds raw tables for row-level questions and is attached to the domain router as a sub-agent.

**Business Context:** Answers detail and lookup questions without spending the domain agent's sources; its results cannot be joined with metric-view answers.

**Data Usage:** Generated in suggest mode by session 08c; routing benchmark questions test it.

**Related Terms:** Agent Composition, Genie Sub-agent Router

**Source:** Build 7

---

## Open-Questions Document

**Definition:** The business-facing list of questions a build could not answer itself, with stable ids, sent to business owners after each build.

**Business Context:** Turns build gaps into decisions owned by the business; answers become an input of the next build.

**Data Usage:** `docs/report/open_questions.md`; answers in `docs/inputs/answers/<build>.md`.

**Related Terms:** Next-steps Report, Next-build Loop

**Source:** Build 4

---

## Next-steps Report

**Definition:** The post-build report listing open questions, data quality findings with proving queries, governance advice, silver suggestions, likely subject experts, MCPs, sub-agents and test plans, each with a suggested owner and order.

**Business Context:** Replaces the hand-written 'what next' e-mail with a repeatable artifact.

**Data Usage:** `docs/report/next_steps.md`, written by the report session.

**Related Terms:** Open-Questions Document, Run-vs-run Comparison

**Source:** Build 4

---

## Next-build Loop

**Definition:** The cycle report, business answers, planner request, next build.

**Business Context:** Makes each build start from the previous build's evidence instead of from scratch.

**Data Usage:** Next-build planner skill writes a plan request for the Build Waves planner.

**Related Terms:** Next-steps Report

**Source:** Build 4

---

## Run-vs-run Comparison

**Definition:** A like-for-like comparison of two builds of one project: model changes, accuracy on shared question ids and splits, coverage, findings and SDK versions.

**Business Context:** Shows whether a follow-up build improved the outcome.

**Data Usage:** `docs/report/run_comparison.md`.

**Related Terms:** Next-steps Report

**Source:** Build 4; request C10

---

## Masked Twin

**Definition:** Two in-scope views over the same data, one with column masks and one without.

**Business Context:** Modeling both duplicates metric views and can expose unmasked data through Genie.

**Data Usage:** Detected in pre-flight; one twin excluded with an owner question.

**Related Terms:** Pre-flight Probe

**Source:** Build 5

---

## Pre-flight Probe

**Definition:** A read-only check before wave 1 that the run-as identity can read every in-scope column, inputs exist, the workspace supports Pages and snippets, and grants are in place.

**Business Context:** Fail fast instead of discovering access gaps hours into a run.

**Data Usage:** `docs/inputs_report.md` sections; findings feed the next-steps report.

**Related Terms:** Masked Twin

**Source:** Build 5

---

## Tagging strategy and priority

| Priority | Terms | Why |
|---|---|---|
| 1 (with build 3b) | Shard, Shard Plan, Discovery Slot, Not-triggered Slot, Merge Session, Ontology Snippet, Ontology Snippet Path | Needed to read the new run kit waves |
| 2 (with build 4) | Open-Questions Document, Next-steps Report, Next-build Loop, Run-vs-run Comparison | Customer-facing report vocabulary |
| 3 (with builds 5 and 7) | Pre-flight Probe, Masked Twin, Agent Composition, Table Sub-agent | Design vocabulary for later builds |

Suggested tags: `sdk_term` (all), `sdk_build` = `3b` / `4` / `5` / `7`, `audience` = `operator` or `business`.
