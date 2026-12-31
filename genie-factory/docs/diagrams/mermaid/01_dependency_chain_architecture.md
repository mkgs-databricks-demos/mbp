# 01 — Dependency Chain and Architecture

```mermaid
graph TB
    subgraph GF["Genie Factory (this project)"]
        T1["Track 1<br/>Estate to ontology<br/>inventory, domain proposals"]
        T2["Track 2<br/>Launch contract<br/>manifest to SDK inputs"]
        T3["Track 3<br/>Feedback and tuning<br/>findings, tuning proposals"]
        T4["Track 4<br/>Upkeep<br/>scheduled change detection"]
    end
    subgraph SDK["GOMK SDK (one domain per run)"]
        CFG["sdk_config.json<br/>validate_config, check_access"]
        SCAF["scaffold_project<br/>project bundles"]
        RUNKIT["run kit waves.json"]
    end
    subgraph GBW["Genie Build Waves"]
        INST["instance per project<br/>setup job"]
        JOB["build job<br/>sessions, integrate, gate"]
    end
    subgraph UC["Unity Catalog and Genie"]
        MV["metric views"]
        PG["Pages and domains"]
        GA["Genie Agents"]
        G1["Genie One and Unity Ontology"]
    end
    OWNER(["Domain owner review"])
    T1 --> OWNER
    OWNER -->|approved launch manifest| T2
    T2 --> CFG
    T2 --> SCAF
    SCAF --> RUNKIT
    RUNKIT --> INST
    INST --> JOB
    JOB --> MV
    JOB --> PG
    JOB --> GA
    GA --> G1
    G1 -->|audit events and traces| T3
    T3 -->|feature branch tuning proposal| OWNER
    T4 -->|new snapshot and diffs| T1
    T4 -->|change proposals| OWNER
```

Factory calls only public SDK and genie-build-waves contracts. Every arrow into a build passes the owner review gate.
