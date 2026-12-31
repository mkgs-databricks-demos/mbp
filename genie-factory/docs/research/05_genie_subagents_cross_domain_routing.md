# Research 05 — Genie Sub-agents for Routing Across Domains

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 1 (target shape of the estate), 2 (launch ordering), 4 (upkeep)
**Question:** When Factory stands up many domain agents, how do users get one entry point, and what limits constrain the agent tree?

## Summary

* A Genie Agent can attach other Genie Agents as **subagents (Beta)**; the parent routes by each subagent's title, description and author guidance, asks chosen subagents, and combines answers. [Genie Agents concepts](https://learn.microsoft.com/en-us/azure/databricks/genie-agents/concepts/)
* Limits: up to **50 subagents** per parent, nesting up to **5 levels** (parent is level 1), up to **20 subagent runs** per question, same workspace only, **Agent mode only** (including Flash; not Chat), the parent **cannot query subagent tables**, and agents auto-created with dashboards cannot be attached. Attaching needs CAN EDIT on the parent and CAN VIEW on each subagent. [Create and manage a Genie Agent](https://learn.microsoft.com/en-us/azure/databricks/genie-agents/set-up/)
* Each user gets answers only from subagents they can view, and each subagent queries data **as the asking user**, so Unity Catalog permissions, row filters and column masks still apply.
* The SDK already plans routers: a per-domain router over split subdomain agents and a **project-level cross-domain router** from `cross_domain_agents` (logical references only), shipped in `suggest` mode because no attach API or bundle path was verified; `regulated_domain: true` forces routers off. The SDK names the cross-domain router "the natural entry point for the later estate-level phase". (`genie-ontology-modeled-knowledge-sdk/docs/design/L200-M-genie-subagent-router.md`)

## Implications for Factory

| Topic | Implication |
|---|---|
| Tree shape | Estate router (level 1) over domain routers (level 2) over subdomain agents (level 3) leaves headroom for 2 more levels; 50 children per parent caps one estate router at 50 domains |
| Run budget | 20 subagent runs per question: estate-level questions that fan out to many domains will be truncated; guidance must keep routing narrow |
| Joins | Cross-domain data questions need metric view relationships or a combined domain, not routing (SDK decision D13: relationships first) |
| Ordering | Domain agents must exist and be certified before the estate router references them; the launch contract orders router builds after domain builds |
| Identity | Router references stay logical (domain, bundle, agent key) and resolve per target, as SDK D16 does; Factory adds an estate-level registry of domain agents per environment |
| Regulated domains | Excluded from routers by SDK rule; Factory shows them as separate entry points |
| Genie One | Genie One also routes over certified agents and the ontology; whether an estate router adds value beyond Genie One is a review question |

## Open questions

* Should Factory build an estate router at all in v1, or rely on Genie One plus certified domain agents (review question)?
* Attach path: until an API or bundle path is verified, routers remain `suggest` with a manual attach checklist.
