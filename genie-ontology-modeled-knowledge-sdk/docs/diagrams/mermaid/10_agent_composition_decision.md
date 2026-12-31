# Agent Composition Decision per Source Table (Build 7, proposed)

```mermaid
flowchart TD
    T["Source table in scope"]
    R1{"R1: dev, temp or backup copy,<br/>masked twin, or scope-filtered?"}
    R2{"R2: every needed field is in a<br/>registered metric view and no<br/>row-level questions?"}
    R3{"R3: small dimension or reference table,<br/>source headroom left under 50,<br/>agent users already have SELECT?"}
    R4{"R4: subagents_mode suggest or apply<br/>and regulated_domain false?"}
    EX["Exclude<br/>documented in EDA"]
    MV["Metric views only"]
    AL["Table alongside metric views<br/>in the domain Genie Agent"]
    TS["Separate table sub-agent<br/>in the domain, suggest mode<br/>no cross-sub-agent joins"]
    EXQ["Exclude from Genie<br/>plus owner question:<br/>add a metric view or curated view"]
    OUT[("docs/research/agent_composition.md<br/>read by sessions 08 and 08c")]
    RB["Routing benchmark<br/>one question per table sub-agent<br/>plus a negative question"]

    T --> R1
    R1 -->|yes| EX
    R1 -->|no| R2
    R2 -->|yes| MV
    R2 -->|no| R3
    R3 -->|yes| AL
    R3 -->|no| R4
    R4 -->|yes| TS
    R4 -->|no| EXQ
    EX --> OUT
    MV --> OUT
    AL --> OUT
    TS --> OUT
    EXQ --> OUT
    TS --> RB
```

Evidence per row: EDA profile (rows, width, keys, sensitivity), success questions, benchmark gaps tagged `unmodeled:` or `row_level`, and the agent source budget (`geniespace.MAX_DATA_SOURCES` = 50, reserve to be decided). Sub-agents answer in Agent mode only and cannot join across sub-agents; relationships stay in the semantic layer. See [research](../../research/2026-12-31_agent-composition-tables-vs-metric-views.md).
