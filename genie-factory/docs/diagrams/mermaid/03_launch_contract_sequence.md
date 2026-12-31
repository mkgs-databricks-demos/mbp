# 03 — Track 2 — Launch Contract Sequence

```mermaid
sequenceDiagram
    participant OW as Domain owner
    participant GIT as Factory repo branch
    participant FL as Factory launcher job
    participant SDK as GOMK SDK
    participant GBW as Genie Build Waves
    OW->>GIT: Commit approved launch manifest
    GIT->>FL: Start prepare run with manifest hash
    loop For each domain key
        FL->>SDK: Render sdk_config.json from manifest entry
        FL->>SDK: validate_config and check_access
        FL->>SDK: scaffold_project on a feature branch
        FL->>GBW: Render vars file and validate_manifest
    end
    FL->>GIT: Write prepare report with config hashes
    OW->>GIT: Review diffs and approve launch
    Note over OW,GIT: Owner commits scaffolds and deploys instances in v1
    GIT->>FL: Start launch run with approved hashes
    loop For each domain in bounded batches
        FL->>GBW: Run setup job then build job
        GBW-->>FL: Build verdict and ledger
    end
    FL->>GIT: Write Factory run report with cost by tag
```

Message text avoids semicolons and arrows. The v1 human step (scaffold commit and instance deploy) is removed only after spike S4.
