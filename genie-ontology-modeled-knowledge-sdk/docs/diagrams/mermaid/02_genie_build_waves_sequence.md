# Genie Build Waves Sequence

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as SDK Pipeline
    participant Web as Web Search
    participant UC as Unity Catalog
    participant Repo as Git Repo
    participant Agent as Genie Agent

    Dev->>SDK: Provide inputs (catalogs, context, repo)

    Note over SDK: Wave 0 - Init
    SDK->>Repo: Create feature branch
    SDK->>Repo: Scaffold folder structure
    SDK->>UC: Validate inputs exist
    SDK->>UC: Probe previews (warehouse version, wikis, Pages, subagents)
    SDK->>Repo: Write docs/previews/capabilities.json + docs/inputs_report.md

    Note over SDK: Wave 1 - Research
    SDK->>Web: Search domain terminology, KPIs, trends
    SDK->>Repo: Write docs/research/*.md

    Note over SDK: Wave 2 - Context
    SDK->>UC: Read supplemental volumes
    SDK->>Repo: Write docs/context/*.md + docs/semantics/*.md
    SDK->>Repo: Ingest BI import output to docs/context/bi_import/seed.yml

    Note over SDK: Wave 3 - Deep EDA
    SDK->>UC: Profile each source table
    SDK->>Repo: Write docs/data_profiles/*.md (relationship candidates, wiki inputs)

    Note over SDK: Wave 4 - Synthesis
    SDK->>Repo: Generate metric_views/*.yml + manifest.json + relationships/domain.yml
    SDK->>UC: Dry run in scratch schema (always dropped)

    Note over SDK: Wave 5 - MV Registration
    SDK->>UC: forEach CREATE OR REPLACE VIEW WITH METRICS
    SDK->>UC: Run smoke tests

    Note over SDK: Wave 5.2 - UC Relationships
    SDK->>UC: Drop and re-add relationships (apply) or write docs/previews/mv_relationships.md

    Note over SDK: Wave 5.5 - Pages
    SDK->>UC: Register UC Pages via Pages API (DRAFT; publish if pages_publish is apply)

    Note over SDK: Wave 5.6 - Wikis
    SDK->>UC: Upsert table and metric view wikis (apply) or write docs/previews/wikis/

    Note over SDK: Wave 6 - Agent Curation
    SDK->>Repo: Generate agents/*.geniespace.json (+ router plan)
    SDK->>Repo: Generate companion dashboard .lvdash.json

    Note over SDK: Wave 7 - Agent + Dashboard Deployment
    SDK->>Agent: Deploy agents and dashboard in one DAB 2 deploy
    SDK->>Repo: Write docs/previews/subagents.md (manual attach checklist)

    Note over SDK: Wave 7.5 - Benchmark Authoring
    SDK->>Repo: Write benchmarks (cross-view, chains, routing, KPI tiles)

    Note over SDK: Wave 8 - Tuning
    SDK->>Agent: Run benchmark questions
    SDK->>Repo: Write tuning plan + results
    SDK->>UC: Update MV synonyms/comments

    Note over SDK: Wave 8.5 - Preview Recommendations
    SDK->>Repo: Write docs/previews/RECOMMENDATIONS.md + README.md
    SDK->>Dev: Owner requests for each human action
```

Build 2 (SDK 0.2.x) waves; the project-level cross-domain router runs after all domains. See [L100](../../design/L100-genie-ontology-modeled-knowledge-sdk.md).
