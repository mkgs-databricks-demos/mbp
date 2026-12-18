# Session 83: Build-2 Documentation and Observations

## Scope
README, usage guide, skills README and TPC-H README for 0.2.0; `docs/build-2-observations.md` with one row per skill gap, template fix or platform limit from the build-2 session summaries (46-82); close or carry forward the open rows of the build-0 and build-1 observation tables that build 2 addressed.

## Context
* Session summaries in `docs/sessions/` (read-only); B-number to observation-row map in REQUESTS.

## Tasks
1. `README.md`, `docs/usage.md`, `skills/README.md`, `examples/tpch/README.md`. `docs/usage.md` gets a sub-agent router section (B32; session 67 request): when routers are written (run-kit sessions 08c and 20), that sub-agents attach by hand in the Genie UI (B17 C21), `previews.preflight_subagents` after the deploy and before attaching, and the `cross_domain_agent_ids` override. Follow `templates/ontology-genie-agents/README.md` "Sub-agent routers".
2. `docs/build-2-observations.md`.
3. `docs/build-0-observations.md`, `docs/build-1-observations.md`: mark rows closed by build 2 with the B-number (status column only).

## Acceptance Criteria
- [ ] Gate checks `link_check` and `observations`; no committed file outside `docs/sessions/` has a workspace host, user home path, resolved dev schema name, domain id or space id.

## Owned Paths
- `README.md`, `docs/usage.md`, `skills/README.md`, `examples/tpch/README.md`, `docs/build-2-observations.md`, `docs/build-0-observations.md`, `docs/build-1-observations.md`

## Dependencies
- Session 81.
