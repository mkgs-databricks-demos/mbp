# 04 — Track 3 — Feedback and Tuning Loop with SDLC Promotion

```mermaid
flowchart TB
    subgraph PRD["Production workspace (read-only for Factory)"]
        U["Users ask Genie One and domain agents"]
        AUD[("Audit events<br/>ratings, requests")]
        TR[("Unified trace table<br/>prompts, SQL, tool calls, citations")]
        U --> AUD
        U --> TR
    end
    V["Per-scope views<br/>ABAC row filter"]
    AUD --> V
    TR --> V
    V --> COL["Collector principal<br/>scheduled job"]
    COL --> NF[("Feedback findings<br/>redacted, classified")]
    NF --> MAP["Map to SDK inputs<br/>metric view, Page, relationship, instruction, context"]
    MAP --> FB["Feature branch<br/>tuning proposal"]
    FB --> BM["SDK benchmark<br/>before and after, holdout"]
    BM --> REV{"Owner review"}
    REV -->|approve| PR["Pull request merge"]
    REV -->|reject| NF
    PR --> DEV["Deploy dev"]
    DEV --> TST["Test and UAT gates"]
    TST --> PRDDEP["Promote to production<br/>CI/CD only"]
    PRDDEP --> U
```

Factory never writes to production. Learned snippets are not edited; fixes change modeled knowledge or source assets.
