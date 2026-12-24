# Level 5 decision at a stop condition

How the monitor handles a stop condition under `monitor_policy`. Protected resources and blackout windows always escalate; a kind in shadow records what it would have done and escalates; a live kind acts (one real option) or settles several options with a parallel spike. Items 40-42 narrow three kinds: restart point, accept an unchanged artifact, plan clarification.

```mermaid
flowchart TD
  STOP["Stop condition<br/>(level 4 would escalate)"] --> PR{"Touches a protected resource<br/>or inside a blackout window?"}
  PR -- "yes" --> ESC["Escalate to the owner<br/>(all channels, wait)"]
  PR -- "no" --> KIND{"Decision kind listed<br/>in monitor_policy?"}
  KIND -- "no" --> ESC
  KIND -- "yes" --> NARROW["Apply the kind's narrowing rules<br/>40 earliest affected wave<br/>41 causal evidence for unchanged artifact<br/>42 settings change needs authorization"]
  NARROW --> OK{"Rules satisfied?"}
  OK -- "no or unknown" --> ESC
  OK -- "yes" --> MODE{"Kind mode"}
  MODE -- "shadow" --> SH["Record the shadow decision<br/>with options and evidence"] --> ESC
  MODE -- "live" --> OPTS{"How many real options?"}
  OPTS -- "one" --> ACT["Take it"]
  OPTS -- "more than one" --> SPIKE["Parallel spike per option<br/>(sandboxes or spike instance)"]
  SPIKE --> WIN{"Exactly one winner?<br/>pass, then smallest change"}
  WIN -- "no, tie or none pass" --> ESC
  WIN -- "yes" --> ACT
  ACT --> LOG["Record in owner_decisions.json<br/>decided_by monitor_level5, undo, policy line"]
  LOG --> NOTE["Notify the owner<br/>(no wait, veto possible)"]
```
