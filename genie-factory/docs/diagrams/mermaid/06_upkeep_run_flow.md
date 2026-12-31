# 06 — Track 4 — Upkeep Run

```mermaid
flowchart LR
    S["Schedule"] --> N["New estate snapshot"]
    N --> X["Diff with last snapshot<br/>new, changed, dropped tables and columns"]
    X --> Y{"Affects a built domain?"}
    Y -->|yes| Z["Impact on metric views,<br/>Pages and agents"]
    Y -->|no, new area| P["Track 1 candidate"]
    Z --> R["Refresh industry research"]
    R --> FB["Feature branch<br/>change proposal and tuning plan"]
    FB --> BM["SDK benchmark"]
    BM --> REV{"Owner review"}
    P --> REV
```

Upkeep reuses the track 1 and track 3 paths; it adds detection and impact analysis only.
