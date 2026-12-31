# Post-build Report and Next-build Loop (Build 4, proposed)

```mermaid
flowchart TD
    OUT["Build N outputs<br/>registration, Pages, agents,<br/>tuning summary, previews,<br/>EDA flags, pre-flight findings"]
    REP["Report session<br/>next-steps report skill"]
    NS["docs/report/next_steps.md<br/>each item: owner role and order"]
    OQ["docs/report/open_questions.md<br/>stable ids OQ-N-k"]
    CMP["docs/report/run_comparison.md<br/>like-for-like vs build N-1"]
    BIZ(["Business owners<br/>and stewards"])
    ANS["docs/inputs/answers/build-N.md"]
    PLAN["Next-build planner skill<br/>plan request"]
    BW["Build Waves planner<br/>framework"]
    DEC{"Scope or model<br/>changed a lot?"}
    RE["Re-run the initial build<br/>full regeneration"]
    FU["Follow-up build<br/>append waves, re-run named sessions"]
    NEXT["Build N+1"]

    OUT --> REP
    REP --> NS
    REP --> OQ
    REP --> CMP
    OQ -->|sent as a document| BIZ
    BIZ -->|answers| ANS
    ANS --> PLAN
    NS --> PLAN
    PLAN --> BW
    BW --> DEC
    DEC -->|yes| RE
    DEC -->|no| FU
    RE --> NEXT
    FU --> NEXT
    NEXT -.->|wave 0 reads answers| ANS
```

Sections of the next-steps report: open questions, data quality findings each with the query that proves it, governance advice (column comments, tags, certification), silver suggestions, likely subject experts (Unity Ontology functions), MCPs to add, sub-agents, test plans and SDLC, restart-or-follow-up advice. See [L200-P outline](../../design/L200-P-post-build-report.outline.DRAFT.md).
