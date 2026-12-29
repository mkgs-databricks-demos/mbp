# Builder Genie One MCP: identity options

How the control workspace's connection authenticates to the target, and which identity the target sees. Per-user OAuth is the default; DCR is worth testing first because it would avoid the OAuth app request; bearer is a single-user stopgap; machine-to-machine suits team builds with a named builder principal. Sources: guide section 4, Research 01 F6.

```mermaid
flowchart TB
  Q1{"More than one person<br/>sends commands?"}
  Q1 -- "no, just me" --> Q2{"Proving the path<br/>this week?"}
  Q2 -- "yes" --> C["C. Bearer token<br/>short-lived, UC secret<br/>EXECUTE for one user"]
  Q2 -- "no" --> Q3
  Q1 -- "yes" --> Q3{"Must the target<br/>see each person?"}
  Q3 -- "yes" --> Q4{"Target accepts<br/>DCR? (spike S4)"}
  Q4 -- "yes" --> B["B. Dynamic Client Registration<br/>no OAuth app request"]
  Q4 -- "no" --> A["A. Per-user OAuth U2M<br/>custom OAuth app in target account<br/>scope ai-gateway offline_access"]
  Q3 -- "no, a builder principal" --> D["D. OAuth M2M<br/>dedicated target service principal"]
  C -. "before anyone else uses it" .-> A
```
