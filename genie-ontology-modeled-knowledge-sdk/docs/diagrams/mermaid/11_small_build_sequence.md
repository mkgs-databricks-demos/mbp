# Small-build Sequence and Dependencies (accepted plan, 2026-12-30)

```mermaid
flowchart LR
    PLANS["Plans PR<br/>all small-build plans to main first"]
    B3["Build 3 (S)<br/>hygiene, CI move, release 0.2.6,<br/>customer-facing pass"]
    B3B["Build 3b (S-M)<br/>scale-out discovery,<br/>ontology snippets"]
    L5["Framework Level 5 PR<br/>merges upstream"]
    B3F["Build 3 framework catch-up<br/>on hold: branch, setup re-run,<br/>run kit docs, run_as,<br/>owner_decisions, rerun_sessions"]
    B4["Build 4 (M-L)<br/>post-build report,<br/>next-build loop"]
    B5["Build 5 (M)<br/>pre-flight and setup"]
    B6["Build 6 (M)<br/>Pages and business context"]
    B7["Build 7 (M)<br/>silver-first, agent composition"]
    B8["Build 8 (M-L)<br/>benchmark and tuning integrity"]
    B9["Build 9 (M)<br/>customer path, versioning"]
    FW["Framework items<br/>C16, C17, not_applicable result,<br/>cleanup and scratch-DDL authorizations"]

    PLANS --> B3
    PLANS --> B3B
    L5 --> B3F
    B3 --> B3F
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B5 --> B7
    B6 --> B8
    B7 --> B8
    B8 --> B9
    L5 -.-> FW
    B5 -.->|findings feed the report| B4
```

Each small build has one branch and one PR to `main`. Build 3b runs alongside build 3. Build order follows the accepted plan (3, 3b, 4, 5, 6, 7, 8, 9); build 7 depends on build 5. Framework items are genie-build-waves branches, not SDK builds.
