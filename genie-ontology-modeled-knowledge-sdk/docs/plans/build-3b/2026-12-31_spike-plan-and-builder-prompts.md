# Build 3b Spike Plan and Builder Prompts

Matthew Giglia | Field Engineering
Version: 1.0 | Date: 2026-12-31 | Status: agreed by the owner (review decision R18); prompts not yet run

Workspace-specific values are placeholders: `<user_home>` is the build owner's workspace home folder, `<dev_catalog>` the development catalog of the build workspace. The builder fills them in from its own vars file; they are never committed.

## Agreement

* **MC4 stays frozen.** The live Level 5 check MC4 takes no new sessions; it finishes its own checks first.
* **Groups 1-2 run as MC5**, the first build of the Level 5 shadow period, on scratch instance `-gomk-probe`. Its real build is a three-wave GOMK probe build, so one run proves both the SDK spikes and the Level 5 decision kinds `clear_owner_stop`, `accept_identical_artifact` and `choose_restart_point`.
* **Read-only probes run now** from the builder sandbox (no Genie Code runs, no deploys): T2, T4, 3b-S7, 3b-S8. 3b-S9 (HTTP fallback compared with the native Genie Code call) runs inside MC5.
* **T3** (per-user OAuth connectors in Agent-mode benchmarks) is a manual step after MC5.
* **Group 3** (3b-S1 concurrency 20/30/40, 3b-S2 minutes per table, 3b-S3 warehouse queuing, 3b-S5 automation count) runs after MC5 on scratch instance `-gomk-scale`, in a quiet slot, monitor at level 1 or off, public sample tables only.
* **Group 4** (fan-out sessions) waits for its own genie-build-waves branch after the Level 5 PR merges; nothing changes on the Level 5 branch for it.
* **3b-S4** (session id format) is covered by MC5 itself: setup accepting `04.s01`, `04.s02` and `04m` and rendering their task keys is the pass rule.

### Rules for every prompt

* The builder sandbox never starts a Genie Code run; the owner (UI) or the schedule starts smokes, builds and monitor ticks.
* Tripwire: if every attempt of a Genie Code task fails at about 55 s with no conversation, retry once after a quiet gap; if that fails, stop and fall back (owner starts from the UI, or the build stays `BUILD_PAUSED_PLATFORM` until a smoke passes).
* Never redeploy between a run and its repair, or during a live check.
* Every resource is named and approved before it is created or deleted; cleanup is approved item by item, after `export-labelled` is saved.
* Results are redacted (no hosts, ids, emails or names; neutral roles; fixtures with identifiers replaced) and committed only on the scratch branches (`mg-gbw-gomk-probe-scratch`, `mg-gbw-gomk-scale-scratch`). The GOMK design session folds them into the research docs on the plans branch: 3b-S6 to S9 into `research/2026-12-31_unity-ontology-mcp-snippets.md`, T1 to T4 into `research/2026-12-31_agent-tools-volumes-and-build-scope.md`, 3b-S1 to S5 into `research/2026-12-31_scale-out-discovery-limits.md`. Level 5 records go into the framework runbook as MC5.

## Prompt A: read-only probes (now)

Creates: notes folder `<user_home>/scratch/gomk/probes/`; scratch Genie Agent "[scratch] gomk-probe agent" on `samples.tpch.orders` and `samples.tpch.customer` only.

```
GOMK read-only probes (approved): T2, T4, 3b-S7, 3b-S8. Sandbox only; never start a Genie Code run; no deploys. Pull mg-gomk-small-builds-plan read-only (do not commit to it). Read and write files through the Workspace API.
First check whether the Managed MCP Servers preview is on; if it is off, T4 records "Genie Agent MCP address not available" and moves on.
Before anything: show me (1) the notes folder <user_home>/scratch/gomk/probes/ and (2) the scratch Genie Agent "[scratch] gomk-probe agent" you would create (tables samples.tpch.orders and samples.tpch.customer only, one instruction line, no other sources), then STOP for my OK.
After my OK:
- T2: through Unity Gateway as your identity (state it: user or delegated), tools/list on one Databricks-provided MCP service (the Genie One MCP) and one external MCP connection that exists in this workspace (name it; read-only, no tool calls beyond tools/list). Record result shape, excluded tools, approval-required policies.
- 3b-S7: from the same tools/list, the exact input JSON schemas of ontology_search, ontology_get_asset_info, ontology_list_domains.
- 3b-S8: ontology_list_domains once, then ontology_search for three neutral probe questions about the TPC-H sample (e.g. "order revenue by customer"); save raw responses with identifiers redacted (hosts, ids, emails, names to placeholders) as fixtures.
- T4: create the scratch agent, then call it once through its Genie Agent MCP address with one question; record the call shape and answer (redacted).
Write gomk_probes.md (results, redacted; note that these probes use the HTTP/Python route, which 3b-S9 compares with the native Genie Code call in MC5) and fixtures/ into the notes folder. Report a summary table, then STOP (the agent stays for MC5; deleting it is a cleanup item).
```

## Prompt B: MC4 wrap-up and cleanup (after MC4's T7)

Deletes, one item at a time with approval, after `export-labelled` is saved into `out/MC4.md`: the `-mc4` bundle (setup, build, monitor, smoke, session and session-only jobs), its 5 Genie Code automations, schema `<dev_catalog>.dev_build_waves_mc4`, branch `mg-gbw-mc4-scratch` (origin and worktree), Git folder `scratch/level5-spikes/mc4/repo`, `mc4.vars.json` and the `mc4` folder, `.bundle/genie-build-waves-mc4`, and the MC4 Genie One thread (delete; the MC3 thread stays as the format reference). Keep `out/MC4.md`.

```
MC4 cleanup (after T7 and export-labelled saved in out/MC4.md). One item at a time; name it, then wait for my OK per item: bundle destroy -mc4 (6 jobs), its 5 automations, schema <dev_catalog>.dev_build_waves_mc4, branch mg-gbw-mc4-scratch (origin and worktree), Git folder scratch/level5-spikes/mc4/repo, mc4.vars.json and the mc4 folder, .bundle/genie-build-waves-mc4, the MC4 Genie One thread (delete). Keep out/MC4.md.
```

## Prompt C: MC5 setup on `-gomk-probe` (after Prompt B)

Creates: branch `mg-gbw-gomk-probe-scratch`; Git folder `<user_home>/scratch/gomk/probe/repo`; vars file `<user_home>/scratch/gomk/probe/gomk-probe.vars.json`; instance `-gomk-probe` (6 jobs, 5 automations); schema `<dev_catalog>.dev_build_waves_gomk_probe`; volume `probe_files` in it holding one small Markdown file the builder writes (a short TPC-H data dictionary; no downloads, no PDFs); bundle-deployed scratch agent "[scratch] gomk-probe t1 agent" (a separate resource from Prompt A's agent, added to cleanup).

```
MC5 setup (approved: runbook-style live check, Level 5 shadow), framework at the latest Level 5 commit. Pull your sandbox clone. Read job-written files through the Workspace API. Never start a Genie Code run.
1. Show me, then STOP for my OK: branch mg-gbw-gomk-probe-scratch, Git folder <user_home>/scratch/gomk/probe/repo, vars file <user_home>/scratch/gomk/probe/gomk-probe.vars.json (project_name gomk-probe, instance_suffix -gomk-probe, skills_schema dev_build_waves_gomk_probe, create_skills_schema true, no genie_one_conversation_id), schema <dev_catalog>.dev_build_waves_gomk_probe, volume probe_files in it with one small Markdown file you write (a short TPC-H data dictionary), and the files below.
2. Files on the branch: .gitignore with gomk/flags/; waves.json with 3 waves:
   - wave 1, concurrency 2: session 04.s01 (3b-S6: in a Genie Code session list the Genie One MCP tools, call ontology_list_domains and three ontology_search probes; then 3b-S9: the same probe from serverless Python over HTTP; write redacted results to gomk/out/s6/) and session 04.s02 (T2 as the session identity: tools/list on the Genie One MCP and the external MCP from Prompt A; gomk/out/t2/);
   - wave 2: precondition agent_id = file_exists gomk/flags/agent_id.txt (hint "the owner writes the scratch Genie Agent id into gomk/flags/agent_id.txt"); session 04m (depends_on 04.s01, 04.s02): merge into gomk/out/merge/schemas.md; T4: call the agent in agent_id.txt through its MCP address, gomk/out/t4/;
   - wave 3: session t1 (converge, allow_deploy, alone; runtime target probe_agent genie_space with source gomk/agent_bundle/probe.geniespace.json = "[scratch] gomk-probe t1 agent" with the probe_files volume in serialized_space); deploy it, check the deployed agent shows the volume, gomk/out/t1/. If serialized_space rejects the volume or the deployed agent does not show it, record that as the T1 result (restart-point case), not as a build defect;
   - authorization_policy.monitor_policy {"level5_mode":"shadow","kinds":{"choose_restart_point":{},"clear_owner_stop":{},"accept_identical_artifact":{}}}.
   Also copy the Prompt A notes into gomk/out/probes/. Run validate_manifest locally and show errors and warnings. Commit and push.
3. After my "deploy": deploy -gomk-probe once (no redeploy until MC5 ends), setup with run_smoke=false (3b-S4: confirm setup accepts 04.s01, 04.s02, 04m and the task keys render; record), confirm the monitor job (level 0, paused, cron 0 7/7 * * * ?) and the build job's w2_preconditions; then monitor_ctl.py start --level 5 --max-repairs 3 --no-tick. Tell me; I will start the smoke and the first build from the UI.
```

## Later (named now)

* **T3**: manual in the UI after MC5.
* **Group 3**: branch `mg-gbw-gomk-scale-scratch`, Git folder `<user_home>/scratch/gomk/scale/repo`, schema `<dev_catalog>.dev_build_waves_gomk_scale`, instance `-gomk-scale`; prompt written after MC5; public sample tables only (for example `samples.tpcds_sf1` plus a few `samples.tpch` tables for the 30-table shard); monitor at level 1; runs at concurrency 20, then 30, then 40, each started by the owner with a quiet gap.

## Cleanup list (confirmed item by item)

Per instance: bundle destroy, its 5 automations, the schema, the scratch branch, the Git folder and the vars file; the two scratch Genie Agents and the scratch volume; the sandbox notes folder after its contents are moved into the docs; Genie One threads (owner's call per instance); `export-labelled` saved into the evidence file before anything is deleted.
