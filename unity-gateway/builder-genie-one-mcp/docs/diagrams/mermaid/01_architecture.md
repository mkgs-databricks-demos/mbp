# Builder Genie One MCP: architecture and trust boundaries

Components on both sides and the single, one-way path between them. The production (control) workspace holds the builder MCP service and its schema-level connection; the development (target) workspace runs the Databricks-provided Genie One MCP and does the work. Production catalogs are neither bound to nor granted in the target. Sources: guide sections 3 and 5, Research 01.

```mermaid
flowchart LR
  subgraph CTRL["Control workspace (production)"]
    U([Person]) --> G1["Genie One<br/>design, Q and A, Unity Ontology<br/>builder-dispatch skill"]
    PROD[("Production catalogs<br/>Unity Ontology")] --- G1
    G1 -->|"tools/call: genie_ask, poll"| SVC["Builder MCP service<br/>catalog.schema.service<br/>tool allowlist + command guard"]
    SVC --> CONN["Schema-level HTTP connection<br/>target credential"]
    SVC -.-> AUD1[("Usage and audit logs")]
  end
  subgraph TGT["Target workspace (development)"]
    GW["Unity Gateway<br/>system.ai.genie_one_mcp<br/>EXECUTE check"] --> G2["Genie One turn<br/>as the target identity<br/>builder-executor skill"]
    G2 --> WORK["Dev catalogs, jobs, bundles,<br/>pipelines, Git branches"]
    GW -.-> AUD2[("Usage and audit logs")]
  end
  CONN ==>|"HTTPS, per-user OAuth<br/>IP access list + egress policy"| GW
  G2 -.->|"builder-report, returned as the call's answer"| G1
```
