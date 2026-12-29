# Builder Genie One MCP: security layers

The five layers from guide section 5 and the threats from Research 02 each one answers. Each layer stands alone; any one of the kill switches stops the path.

```mermaid
flowchart TB
  L1["1. Workspace separation<br/>no production grants or bindings in the target<br/>T2, T4"]
  L2["2. Control gateway<br/>EXECUTE only, exact tool allowlist,<br/>command guard: envelope, markers, ASK on apply<br/>T1, T6, T7, T8, T10"]
  L3["3. Target behaviour<br/>executor skill scope table, refusal rules,<br/>least privilege, target policies<br/>T1, T4, T7"]
  L4["4. Data and prompt hygiene<br/>reports are data, no secrets or production identifiers in commands<br/>T2, T3"]
  L5["5. Audit and kill switch<br/>usage + audit logs on both sides joined by command_id,<br/>revoke EXECUTE, connection or OAuth app<br/>T9, T11, T12"]
  L1 --> L2 --> L3 --> L4 --> L5
```
