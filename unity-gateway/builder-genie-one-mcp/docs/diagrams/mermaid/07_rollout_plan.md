# Builder Genie One MCP: rollout plan

Suggested order from design review to a team pilot. Durations are planning estimates, not commitments; spikes S1 to S6 gate each step. Sources: Research 01 section 7, guide section 8.

```mermaid
gantt
  title Builder Genie One MCP rollout
  dateFormat YYYY-MM-DD
  axisFormat %b %d
  section Design
  Research, diagrams, review gate      :done, d1, 2026-12-29, 1d
  L100 to L400 design docs             :d2, after d1, 3d
  section Spikes (bearer, single user)
  S1 gateway path and S5 base path     :s1, after d1, 1d
  S2 tool parity and S6 limits         :s2, after s1, 1d
  S3 approvals in Genie One            :s3, after s1, 1d
  section Per-user identity
  S4 DCR test                          :i1, after s2, 1d
  OAuth app request and setup          :i2, after i1, 5d
  Checks V1 to V7                      :i3, after i2, 1d
  section Pilot
  One team, one dev workspace          :p1, after i3, 10d
  Review audit trail and measures      :p2, after p1, 1d
```
