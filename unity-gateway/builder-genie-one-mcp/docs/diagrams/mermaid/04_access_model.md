# Builder Genie One MCP: access model

Grants on each side. Callers get only `EXECUTE` on the builder MCP service (plus usage on its parents); only the schema owner holds the connection. In the target, the target identity can use the Genie One MCP and owns development objects only, with nothing on production. Sources: guide sections 5 and 7, Research 01 F3 and F5.

```mermaid
flowchart LR
  subgraph CTRL["Control workspace"]
    OWN(["Schema owner"]) -->|"owns, CREATE SERVICE,<br/>CREATE CONNECTION"| SCH["catalog.schema"]
    SCH --> CON["connection"]
    SCH --> SVC["MCP service"]
    SCH --> FN["guard function"]
    SCH --> SEC["UC secret"]
    CAL(["Callers group"]) -->|"USE CATALOG, USE SCHEMA"| SCH
    CAL -->|"EXECUTE"| SVC
    CAL -. "never USE CONNECTION" .-x CON
    OWN -->|"MANAGE: attach policy"| SVC
  end
  subgraph TGT["Target workspace"]
    TID(["Target identity"]) -->|"EXECUTE, USE CATALOG system,<br/>USE SCHEMA system.ai"| GOM["system.ai.genie_one_mcp"]
    TID -->|"owns"| DEV["dev catalogs and schemas,<br/>own jobs and folders"]
    TID -. "no grants, catalogs not bound" .-x PRD["production catalogs"]
  end
  CON ==>|"credential for"| TID
```
