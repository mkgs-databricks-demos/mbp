# 05 — Permissions and Access Model

```mermaid
graph LR
    subgraph ID["Factory identities"]
        INV["Inventory principal<br/>service principal"]
        COL["Collector principal<br/>OAuth M2M or U2M"]
        BLD["Build identity<br/>SDK run as"]
        REVW["Human reviewer<br/>OAuth U2M"]
    end
    subgraph RO["Read-only grants"]
        IS["information_schema<br/>auto-filtered"]
        LIN["Views on lineage<br/>and query history"]
        TRV["Per-scope trace views<br/>SELECT only"]
        AUV["Audit views<br/>SELECT only"]
        MCP["Genie One MCP<br/>EXECUTE, read-only policy"]
    end
    subgraph RW["Write scope"]
        FBR["Feature branches"]
        DEVC["Dev catalog and schema"]
        DRAFT["Draft Pages in dev domain"]
    end
    subgraph MGR["Interactive review"]
        MON["Genie Agent Monitor tab<br/>CAN MANAGE"]
    end
    INV --> IS
    INV --> LIN
    INV --> MCP
    COL --> TRV
    COL --> AUV
    COL --> MCP
    BLD --> FBR
    BLD --> DEVC
    BLD --> DRAFT
    REVW --> MON
    REVW -->|approves| FBR
```

No Factory identity holds SELECT on the base trace table, MANAGE on production agents, or write access to production catalogs. Grants, permissions and secrets stay owner-only, as in genie-build-waves tier 4.
