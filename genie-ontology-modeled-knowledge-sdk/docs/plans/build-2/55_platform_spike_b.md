# Session 55: Platform Checks Spike, Part B: Sub-agents and Go / No-Go (B17)

## Scope
Finish B17: read a UI-attached subagent through the API, check whether a bundle redeploy of the parent keeps it, observe routing in Agent mode, and publish the go / no-go table every later session reads. Deploys only `spikes/b17`.

## Context
* [REQUESTS B17](REQUESTS.md#b17-platform-checks-spike), [B32](REQUESTS.md#b32-genie-sub-agent-routers-and-the-50-source-agent-limit), D14, D16; session 48's C-series checks and `spikes/b17/README.md`.
* Owner prerequisite P2-3: `.local/build-2.json` has `subagent_probe` = `attached` (the owner attached `scratch_b17_child` to `scratch_b17_parent` in the UI) or `unavailable` (preview off). With `unavailable`, record the sub-agent questions as "not checked" and B32 `apply` stays blocked.

## Tasks
1. `GET /api/2.0/genie/spaces/{parent}?include_serialized_space=true` (and `/api/2.0/genie/agents/{parent}` if it exists): record the key that holds subagents and whether the structure can be written back (only try a write on the scratch parent).
2. Redeploy `spikes/b17` without changing the parent file; GET again: is the subagent still attached?
3. Ask the parent 3 questions in Agent mode (one for the child, one it cannot answer, one join-style) and record routing, answers and the subagent-run count. Note the 20-run cap if observable.
4. `docs/research/platform-pattern-checks.md`: the remaining C-series entries; a "B17 go / no-go" table: feature, verdict, evidence check id, what later sessions must do (for example "dashboard relationships: no-go through deploy, fall back to suggest"); `MAX_DATA_SOURCES` verdict (50 or 30).
5. Research docs status lines: "verified by B17" or "partly verified" with what is left.
6. Drop the 51 limit-check scratch views (DDL on `scratch_b17_*` you created only). The owner destroys the scratch bundle (runbook in `spikes/b17/README.md`).

## Acceptance Criteria
- [ ] Gate check `spike_b`: the go / no-go table covers every B17 acceptance criterion in REQUESTS, each with an evidence check id or "not checked" and a reason.
- [ ] No committed file has a space id or workspace host.

## Owned Paths / Assets
- `docs/research/**`, `spikes/b17/**`
- `bundle:spikes/b17 (target dev)`; `scratch_b17_*` metric views in the SDK schema

## Dependencies
- Session 48.
