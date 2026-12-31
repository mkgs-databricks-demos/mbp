# 02 — Track 1 — Estate to Ontology Flow

```mermaid
flowchart LR
    A["Scope<br/>catalogs in scope"] --> B["Inventory job<br/>information_schema, tags"]
    B --> C["Lineage and usage<br/>table_lineage, query history"]
    C --> D[("Estate snapshot<br/>snapshot_id")]
    E["Supplemental context<br/>volume folders"] --> F
    D --> F["Candidate builder<br/>structure, graph clusters"]
    G["Platform signals<br/>existing and recommended domains"] --> F
    F --> H["Genie One session<br/>Unity Ontology MCP, web research"]
    H --> I["Size for SDK<br/>split at agent source limit"]
    I --> J["Score<br/>cohesion, readiness, confidence"]
    J --> K["Domain proposal<br/>md and json"]
    K --> L{"Owner review"}
    L -->|accept or modify| M["Launch manifest entry"]
    L -->|defer or reject| N["Proposal log"]
```

Nothing is created in Unity Catalog during track 1. Domain tags are applied by the owner after approval.
