# Two-DAB Deployment Model

```mermaid
graph LR
    subgraph "DAB 1: ontology-metric-views"
        D1_YML[databricks.yml]
        D1_RES[resources/<br/>ontology_schema.yml<br/>register_metric_views.job.yml]
        D1_MV[metric_views/<br/>domain/*.yml]
        D1_REL[relationships/<br/>domain.yml]
        D1_RNB[notebooks/<br/>register_relationships.ipynb<br/>gated by check_mv_relationships]
        D1_NB[notebooks/<br/>generate_manifest.py<br/>register_single_mv.py]
        D1_TEST[tests/<br/>test_yaml_structure.py<br/>test_metric_view_smoke.sql]
        D1_TGT[targets/<br/>dev.yml / tst.yml / uat.yml / prd.yml]
    end

    subgraph "DAB 2: ontology-genie-agents"
        D2_YML[databricks.yml<br/>engine: direct]
        D2_RES[resources/<br/>genie_agents.yml<br/>dashboards.yml]
        D2_AGT[agents/<br/>*.geniespace.json<br/>incl. router agents]
        D2_DASH[dashboards/<br/>*.lvdash.json]
        D2_NB[notebooks/<br/>curate_agent.py<br/>tune_agent.py]
        D2_TGT[targets/<br/>dev.yml / prd.yml]
    end

    D1_MV -->|forEach| D1_NB
    D1_NB -->|CREATE OR REPLACE VIEW| UC_MV[UC Metric Views]
    D2_AGT -->|genie_spaces resource| UC_GA[UC Genie Agents]
    D2_DASH -->|dashboards resource| UC_DB[AI/BI Dashboard]
    D1_REL --> D1_RNB
    D1_RNB -->|ALTER VIEW relationships| UC_MV
    D1_REL -.->|semantic model joins| D2_DASH

    UC_MV -->|referenced by| UC_GA
    UC_MV -->|referenced by| UC_DB
```

Build 2: the companion dashboard deploys with the agents in one DAB 2 `bundle deploy` (D1); the relationships task runs only when `enable_mv_relationships` is `"true"`. See [L200-I](../../design/L200-I-companion-dashboard.md) and [Diagram 07](07_relationship_source_of_truth.md).
