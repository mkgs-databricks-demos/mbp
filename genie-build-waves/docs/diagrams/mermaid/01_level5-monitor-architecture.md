# Level 5 monitor: architecture (track A)

Components of the Databricks-native monitor after the 2026-12-23 decisions: the build job pushes the monitor job at every wave end, an hourly schedule is the safety net, `tick_check` de-duplicates, and a Genie Code monitor task (running as the developer) acts and records. Sources: research `2026-12-23_level5-monitor-platform-research.md` (A2-A6), item 37 plan (M1-M9), level 5 prerequisites plan (W1-W4).

```mermaid
flowchart LR
  subgraph BUILD["Build instance (bundle)"]
    BJ["Build job<br/>w&lt;w&gt;_sessions, w&lt;w&gt;_gate, build_verdict"]
    SJ["Session jobs<br/>(runner, status_check)"]
    BJ --> SJ
  end

  subgraph STATE["Build state (files)"]
    LED["Build ledger<br/>build_ledger.json"]
    OD["owner_decisions.json<br/>(Git, W1)"]
    JRN["Monitor journal<br/>tick state (status folder)"]
    GJ["monitor.journal.json<br/>lessons (Git)"]
  end

  subgraph MON["Monitor job (instance bundle, runs as the developer)"]
    TC["tick_check<br/>(notebook, no model)"]
    NA{"needs_agent?"}
    MA["Monitor task<br/>Genie Code + genie-build-genie-monitor skill"]
    TP["tick_pause<br/>(own schedule only)"]
    TC --> NA
    NA -- "yes" --> MA
    NA -- "pause" --> TP
  end

  PUSH(["Push: gate and build_verdict<br/>run-now with run id"]) --> TC
  SAFE(["Hourly safety schedule"]) --> TC
  BJ -. "wave end" .-> PUSH

  BJ --> LED
  TC --> LED
  TC --> JRN
  MA --> JRN
  MA --> OD
  MA --> GJ
  MA -- "repair, fresh run, push" --> BJ

  subgraph OUT["Owner channels"]
    G1["Genie One thread<br/>(posts and answers)"]
    SL["Slack"]
    REPO["Repo escalation file"]
    FAIL["Job failure message"]
  end
  MA --> G1
  MA --> SL
  MA --> REPO
  MA --> FAIL
  G1 -. "owner answer" .-> TC

  subgraph SPK["Spikes (level 5)"]
    SB["Throwaway sandboxes<br/>(Sandbox SDK)"]
    SI["Spike instances<br/>(generated manifest)"]
  end
  MA --> SB
  MA --> SI

  subgraph EVAL["Go-live evidence"]
    ML["MLflow evaluation<br/>shadow vs owner decisions"]
  end
  OD --> ML
  GJ --> ML
```
