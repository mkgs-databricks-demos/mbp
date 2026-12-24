# Policy kind go-live (measured gate)

Lifecycle of one level 5 policy kind (decision A6). Numbers are the proposed defaults; the owner sets them in the policy. Only the owner moves a kind to live.

```mermaid
stateDiagram-v2
  [*] --> Shadow: kind added to monitor_policy
  Shadow --> Shadow: shadow decision recorded and labelled by the owner
  Shadow --> Eligible: gate passes (at least 5 decisions, 90 percent same option, 90 percent evidence judge, no irreversible disagreement)
  Eligible --> Live: owner flips the kind live
  Eligible --> Shadow: new disagreement
  Live --> Shadow: owner veto or disagreement on review
  Live --> Retired: owner removes the kind
  Shadow --> Retired: owner removes the kind
  note right of Eligible
    Irreversible kinds and default_after_hours
    never go live on the record alone
  end note
```
