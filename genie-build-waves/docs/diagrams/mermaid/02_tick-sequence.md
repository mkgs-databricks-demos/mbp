# One monitor tick (push or safety schedule)

Sequence of one tick. The agent runs only when something changed; it takes at most one acting step per tick and records everything in the journal before ending. Mermaid note: no semicolons or arrows inside message text.

```mermaid
sequenceDiagram
  autonumber
  participant Gate as Wave gate or build_verdict
  participant MonJob as Monitor job
  participant Tick as tick_check
  participant Jobs as Jobs API
  participant Journal as Journal and ledger
  participant Agent as Monitor task (Genie Code)
  participant Owner as Owner (Genie One thread)

  Gate->>MonJob: run-now with build run id
  Note over MonJob: or the hourly safety schedule fires
  MonJob->>Tick: start
  Tick->>Jobs: read build run, tasks, repair history
  Tick->>Journal: read last tick state
  Tick->>Owner: read thread items since last post
  alt nothing changed and no owner answer
    Tick-->>MonJob: needs_agent false, end
  else change or answer
    Tick-->>MonJob: needs_agent true
    MonJob->>Agent: start with build ids, level, policy
    Agent->>Journal: read state, budget, open escalations
    Agent->>Jobs: read failing task output
    Agent->>Agent: decide with the level 4 table and monitor_policy
    alt one acting step allowed
      Agent->>Jobs: repair from the chosen wave sync
    else stop condition
      Agent->>Owner: post escalation with numbered options
    end
    Agent->>Journal: append action, decision, cursor
  end
```
