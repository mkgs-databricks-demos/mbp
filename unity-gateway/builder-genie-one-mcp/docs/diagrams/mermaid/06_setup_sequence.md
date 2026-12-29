# Builder Genie One MCP: setup sequence

Who does what, in order, to stand the pattern up. The account admin step applies to per-user OAuth only. Source: guide section 7.

```mermaid
sequenceDiagram
  autonumber
  actor O as Owner
  actor A as Target account admin
  participant TW as Target workspace
  participant CW as Control workspace
  O->>TW: Grant target identity EXECUTE on system.ai.genie_one_mcp
  O->>TW: Confirm dev-only privileges, install builder-executor skill
  O->>TW: Allow control egress in the IP access list
  O->>A: Request OAuth app with the control redirect URL
  A-->>O: Client ID and secret through the secrets process
  O->>CW: Allow the target host in the serverless egress policy
  O->>CW: Store the secret in the schema
  O->>CW: setup_control_workspace.py dry run, review, apply
  O->>CW: Add the service in Genie One, sign in once
  O->>CW: Install builder-dispatch skill
  O->>CW: verify_builder_mcp.py, checks V1 to V7
```
