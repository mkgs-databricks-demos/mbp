# Genie sub-agent routers

`subagents_mode`: **suggest** (requested suggest, source override). Sub-agents are a preview with no API or bundle attach path (B17 C21): routers deploy as ordinary agents and the subagents are attached by hand below. Subdomain agents keep their `related_agents` pointers (D12); routers only route (D13).

No router: every domain has a single agent.

## Router plan result (TPC-H)

`subagents.plan_routers(sdk_config.json, plan_agents(manifest), capabilities=capabilities.json)` returned **0 router plans**. The domain `tpch_supply_chain` has 7 registered metric views and one agent (`tpch_supply_chain_agent`, 7 metric views, under `max_metric_views_per_agent`), and a router needs at least 2 agents in a domain. This is the expected result (plan build-2/74, task 5).

## Manual attach checklist

1. A workspace admin turns on the Genie sub-agents preview.
2. Deploy the agents bundle (`bundle deploy -t <target>`); the routers deploy with their anchor data source.
3. Permissions: the person attaching holds CAN EDIT on the router and CAN VIEW on every subagent; every principal on the router holds CAN VIEW (or more) on every subagent. Same-bundle agents share `${var.agent_permissions}`, so this holds; cross-domain subagents need the same grant in their own bundle (owner request).
4. Open each router in Genie, add each subagent listed above (same workspace only) and paste its guidance.
5. Ask one question per subagent in the router and check it routes as described.
6. After any redeploy that changes a router file, re-check the attached subagents and repeat step 4 where they were dropped (C22).

## Owner request

* none
