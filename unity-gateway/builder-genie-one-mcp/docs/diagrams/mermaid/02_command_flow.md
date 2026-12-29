# Builder Genie One MCP: one command end to end

A design turned into a plan, then applied, from the production conversation. `genie_ask` starts an asynchronous response that the control side polls; `apply` is held by the command guard until the person approves. Sources: guide section 6, Research 01 F2 and F8.

```mermaid
sequenceDiagram
  autonumber
  actor P as Person
  participant C as Genie One (control)
  participant S as Builder MCP service and guard
  participant T as Genie One MCP (target)
  participant X as Target Genie One turn
  P->>C: Build the silver pipeline from design D-12 in dev
  C->>P: Shows the command envelope with mode plan
  P->>C: OK
  C->>S: tools/call genie_ask with the envelope
  S->>S: EXECUTE, tool allowed, envelope, no production markers, mode plan
  S->>T: Forwarded with the connection credential
  T->>X: Start a response as the target identity
  T-->>C: conversation_id, response_id, in_progress
  loop until completed
    C->>S: genie_poll_response
    S->>T: Forwarded
    T-->>C: Progress or final answer
  end
  X-->>C: builder-report with the plan and no changes
  C->>P: Summary, links, command log row
  P->>C: Apply it
  C->>S: genie_ask with the envelope, mode apply
  S-->>P: ASK, approval link
  P->>S: Approve
  S->>T: Forwarded
  X-->>C: builder-report with changes and run links
```
