# Feature Tiers and Flags

```mermaid
graph TB
    subgraph GA["GA Standard (always on)"]
        G1[Metric views<br/>DAB 1 registration]
        G2[UC Pages<br/>DRAFT]
        G3[Genie Agents<br/>DAB 2]
        G4[Companion dashboard<br/>features.companion_dashboard]
        G5[Benchmarks + tuning]
    end

    subgraph CFG["sdk_config.json"]
        C1[features.previews.default_mode<br/>off / suggest / apply<br/>default suggest D4]
        C2[per-feature override]
        C3[local_mv_mode<br/>off / suggest / apply_extend]
        C4[regulated_domain]
        C5[pages_status alias<br/>PUBLISHED = apply, DRAFT = suggest]
    end

    subgraph PROBE["Wave 0 probe: previews.check_previews"]
        P1[probe_warehouse_version<br/>DBSQL 2026.47+ / DBR 19+]
        P2[probe_mv_relationships<br/>only with allow_ddl]
        P3[probe_wikis]
        P4[probe_manage_pages]
        P5[preflight_subagents]
        CAP[docs/previews/capabilities.json<br/>enabled / disabled / unknown]
    end

    RES{config.resolve_modes}

    subgraph PREV["Preview features"]
        F1[mv_relationships]
        F2[query_time_joins]
        F3[wikis]
        F4[pages_publish]
        F5[domain_creation]
        F6[subagents_mode<br/>apply blocked: ATTACH_PATH_VERIFIED False]
        F7[local metric views]
    end

    APPLY[apply<br/>write to the workspace]
    SUGGEST[suggest<br/>write docs/previews/*.md<br/>+ owner request]
    OFF[off<br/>nothing]
    REC[Wave 8.5<br/>RECOMMENDATIONS.md + README.md<br/>gate preview_report]

    C1 --> RES
    C2 --> RES
    C5 --> RES
    C4 -->|forces subagents_mode off<br/>local_mv_mode default off| RES
    P1 --> CAP
    P2 --> CAP
    P3 --> CAP
    P4 --> CAP
    P5 --> CAP
    CAP --> RES
    RES --> F1 & F2 & F3 & F4 & F5 & F6
    C3 --> F7

    F1 & F2 & F3 & F4 & F5 & F6 & F7 -->|requested apply and probe enabled| APPLY
    F1 & F2 & F3 & F4 & F5 & F6 & F7 -->|probe disabled or unknown, or API refusal| SUGGEST
    F1 & F2 & F3 & F4 & F5 & F6 & F7 -->|requested off| OFF
    SUGGEST --> REC
    APPLY --> REC
```

`local_mv_mode` is not probe-gated. A downgrade from `apply` to `suggest` is a warning, never a failure. See [L100 — Feature Tiers](../../design/L100-genie-ontology-modeled-knowledge-sdk.md#feature-tiers-ga-standard-vs-preview) and [L200-L](../../design/L200-L-preview-gating-and-recommendations.md).
