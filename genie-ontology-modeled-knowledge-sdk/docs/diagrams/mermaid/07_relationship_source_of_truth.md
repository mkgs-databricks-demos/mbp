# Relationship Source of Truth

```mermaid
graph LR
    subgraph Candidates
        EDA[Wave 3 EDA<br/>keys, cardinality, orphan rate<br/>source eda]
        BI[BI import seed<br/>bi_seed.relationship_candidates<br/>source bi_import]
    end

    REVIEW[Wave 4 review<br/>verified against data]
    SRC[(relationships/domain.yml<br/>single source of truth D3)]

    subgraph Consumers
        DASH[Companion dashboard<br/>semantic model joins<br/>GA, features.companion_dashboard.relationships]
        UCREL[UC metric view relationships<br/>register_relationships task<br/>mv_relationships mode]
        QTJ[Query-time join examples<br/>benchmark.query_time_join_examples<br/>query_time_joins mode]
        BENCH[Cross-view benchmark<br/>questions]
    end

    UCMV[UC metric views]
    AGENT[Genie Agent<br/>holding both views]
    PREVR[docs/previews/mv_relationships.md]
    PREVQ[docs/previews/query_time_joins.md]

    EDA --> REVIEW
    BI --> REVIEW
    REVIEW --> SRC
    SRC --> DASH
    SRC --> UCREL
    SRC --> QTJ
    SRC --> BENCH
    UCREL -->|apply: DROP IF EXISTS then ADD,<br/>every registration run| UCMV
    UCREL -->|suggest| PREVR
    QTJ -->|apply| AGENT
    QTJ -->|suggest| PREVQ
```

`CREATE OR REPLACE VIEW` removes a metric view's relationships, so the task re-applies the whole file after every registration run instead of diffing. A view with a `one_to_many` join gets no query-time join examples. See [L200-J](../../design/L200-J-relationships-and-query-time-joins.md).
