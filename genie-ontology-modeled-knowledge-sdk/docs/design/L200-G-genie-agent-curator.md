# L200-G — Genie Agent Curator

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 (v0.1-draft 2026-11-24; build 2 changes below)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Waves 6–7

## Scope

This component handles Genie Agent organization, configuration generation, and deployment:

### Wave 6: Agent Curation

#### Organization Logic

- If ≤ 50 metric views → single agent for the domain
- If > 50 → split by subdomain:
  - Minimize redundancy (no MV in multiple agents unless cross-domain)
  - Minimize ambiguity (similar measures in the same agent, not split)
  - Maximize usability (group by business function, not technical structure)
- Cross-domain MVs assigned to the most natural subdomain agent
- Related agents get join instructions pointing to each other

#### `.geniespace.json` Generation

For each agent, generate:

| Section | Source |
|---|---|
| `data_sources.tables` | Registered metric views from Wave 5 |
| `instructions.text_instructions` | Synthesized from research + business rules |
| `instructions.example_question_sqls` | Generated from common KPI patterns |
| `instructions.join_specs` | Verified join relationships from Wave 3 |
| `config.sample_questions` | Domain-relevant business questions from Wave 1 |

#### Domain Manifest (Hybrid)

Generate `docs/domain_manifest.yml` — proposed domain/subdomain structure:

```yaml
domains:
  - name: Sales Analytics
    description: Revenue, customer, and order metrics
    subdomains:
      - name: Revenue
        metric_views: [mv_sales_revenue, mv_monthly_revenue]
        agent: sales_revenue_agent
      - name: Customer
        metric_views: [mv_customer_retention, mv_customer_ltv]
        agent: sales_customer_agent
```

### Wave 7: Agent Deployment

- Deploys DAB 2 with generated `.geniespace.json` files
- Uses native `genie_spaces` resource with `file_path`
- Validates each agent is accessible and responds to sample questions

## Build 2 Changes (SDK 0.2.x)

* **Split threshold (D14).** An agent holds at most 50 data sources (`geniespace.MAX_DATA_SOURCES = 50`; 51 is rejected, B17 C18). The split runs at `min(max_metric_views_per_agent, 50)` (`config.DEFAULT_MAX_METRIC_VIEWS_PER_AGENT = 50`, `AGENT_DATA_SOURCE_LIMIT`); build 1 capped at 30.
* **Query-time join examples (B24).** `benchmark.query_time_join_examples` turns relationships into example SQL; it goes into the agent holding both views only when `query_time_joins` is `apply` ([L200-J](L200-J-relationships-and-query-time-joins.md)).
* **Routers (B32).** When a domain splits, run kit session 08c plans a `<domain>_router_agent` over the subdomain agents; the project-level cross-domain router comes after the domains. See [L200-M](L200-M-genie-subagent-router.md).
* **Companion dashboard in DAB 2 (D1).** The dashboard resource deploys with the agents in one `bundle deploy`; Wave 7 adds gate checks `dashboard_probe` and `subagent_grants` to `agent_probe`. See [L200-I](L200-I-companion-dashboard.md).

## Dependencies

- L100 system-level patterns (governance, observability, security, error handling)
- Previous waves' outputs (see L100 wave descriptions)

## Open Questions

_To be resolved during L200 detailed design._

## Testing Strategy

_To be defined per component._

## Deployment

Deployed as part of the Genie Build Waves pipeline. See L100 for the overall orchestration model.
