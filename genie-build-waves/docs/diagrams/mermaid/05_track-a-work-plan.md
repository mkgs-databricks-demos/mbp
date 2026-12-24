# Track A work plan (dependencies)

Order of work for track A. Prerequisites and spikes run in parallel where the arrows allow. S13 waits for Devin's shadow rows from the GOMK SDK Build 2 results.

```mermaid
flowchart LR
  subgraph PRE["Prerequisites"]
    I43["Item 43<br/>session jobs run_as"]
    W1["W1 owner decisions<br/>(item 10)"]
    W2["W2 wave preconditions<br/>(item 11)"]
    W4["W4 gate fresh_since<br/>(items 1, 14)"]
    R40["Item 40 helper<br/>earliest affected wave"]
  end

  subgraph SPIKES["Spikes"]
    S1["S1 tick end to end"]
    S8["S8 push tick"]
    S11["S11 classifier on level 5 actions"]
    S12["S12 Sandbox SDK from a job task"]
    S6["S6 Genie One thread"]
    S9["S9 table trigger (optional)"]
    S13["S13 MLflow scoring of shadow rows"]
  end

  subgraph BUILDM["Monitor build"]
    M2["M2 journal helper"]
    M1["M1 monitor job and tick_check"]
    M3["M3 monitor skill tick mode"]
    M6["M6 monitor_policy schema and kinds"]
    EV["E2 evaluation harness"]
  end

  ACC["Acceptance: level 4 build<br/>with level 5 in shadow"]
  LIVE["Owner flips first kinds live"]

  SHADOW(["Devin shadow rows<br/>(GOMK SDK Build 2 results)"]) --> S13
  S8 --> M1
  S1 --> M1
  S11 --> M3
  S12 --> M6
  S6 --> M3
  M2 --> M1
  M1 --> M3
  W1 --> M6
  W2 --> M6
  W4 --> M6
  R40 --> M6
  M3 --> ACC
  M6 --> ACC
  I43 --> ACC
  S13 --> EV
  EV --> LIVE
  ACC --> LIVE
```
