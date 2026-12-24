# Hand-off prompt: level 5 monitor spikes (Genie One in the build workspace)

> Paste this into a new Genie One conversation in the **build workspace** after the builder sandbox notebook (`genie-build-waves/scripts/create_builder_sandbox`) printed `READY`. Replace the bracketed placeholders.

---

## Prompt

You are helping me run the genie-build-waves level 5 monitor spikes. The design is already decided; your job is to run spikes and record evidence, not to redesign.

**Read first (in this order), from the Git folder `[/Workspace/Users/<you>/<git folder>]`:**

1. `genie-build-waves/docs/plans/2026-12-24_level5-spikes-runbook.md` (what to run and the pass checks)
2. `genie-build-waves/docs/design/level5-monitor/L100_level5-monitor.md` (principles and decision log)
3. `genie-build-waves/docs/research/2026-12-24_cross-workspace-genie-one-control.md` (pattern P2: how you drive the sandbox)
4. `genie-build-waves/.genie/builder_sandbox.json` (sandbox id, profile, repo path, last checks)

**How to work**

* Run every command in the builder sandbox with `system.ai.sandbox` `run_code` and the sandbox id from the state file. Use `/bin/bash -c` style commands. Each call returns within about 45 seconds: run anything longer detached with `nohup ... > <log> 2>&1 &` and read the log on a later turn.
* Use only my identity (the sandbox's own credential). Never create tokens, service principals or grants; never touch `main`; never deploy to a non-scratch instance; scratch names start with `[scratch]` or an `instance_suffix` beginning `-s`.
* One spike at a time, in the runbook's order (S0, S8, S1). Before each acting step, tell me what you will run and on which resource; after it, show the ids and results.
* Record evidence in `[<scratch>]/out/<spike>.md` as you go (commands, ids, timings, each check with pass or fail).
* When a check fails, stop that spike, record the finding and ask me how to continue.

**Start with S0:** confirm the state file shows `READY`, then run checks S0.2 to S0.5 and report.
