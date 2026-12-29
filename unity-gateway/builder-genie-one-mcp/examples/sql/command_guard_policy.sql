-- Builder Genie One MCP: command guard for the control-workspace MCP service.
--
-- Attached as a service policy (Beta, Unity Gateway Service Policies preview) on the MCP service.
-- Runs before each tools/call (PRE_CALL). Decisions:
--   * non-genie_ask tools (poll, get result, cancel)       -> ALLOW (they only read a command's own response)
--   * genie_ask without the [builder-command v1] envelope  -> DENY  (free-form chat never reaches the target)
--   * genie_ask naming a production marker                 -> DENY
--   * genie_ask with "mode: apply"                         -> ASK   (held for the caller's approval)
--   * genie_ask with "mode: read" or "mode: plan"          -> ALLOW
--   * anything else                                        -> DENY  (fail closed)
--
-- setup_control_workspace.py replaces ${function_full_name} and ${production_markers}
-- (a comma-separated list of lower-case quoted strings). To run by hand, replace them yourself.
-- The tool argument holding the question is assumed to be "question" (check with tools/list; adjust if it differs).

CREATE OR REPLACE FUNCTION ${function_full_name}(event VARIANT)
RETURNS VARIANT
LANGUAGE SQL
COMMENT 'Builder Genie One MCP command guard: envelope required, production markers denied, apply held for approval'
RETURN
  CASE
    WHEN event:type::string <> 'request'
      THEN to_variant_object(named_struct('result', 'ALLOW', 'reason', ''))
    WHEN COALESCE(event:context.tool.name::string, '') IN ('genie_poll_response', 'genie_get_query_result', 'genie_cancel_response')
      THEN to_variant_object(named_struct('result', 'ALLOW', 'reason', ''))
    WHEN COALESCE(event:context.tool.name::string, '') <> 'genie_ask'
      THEN to_variant_object(named_struct('result', 'DENY', 'reason', 'Only the Genie One ask, poll, result and cancel tools are allowed.'))
    WHEN NOT (lower(COALESCE(event:context.tool.arguments.question::string, '')) LIKE '%[builder-command v1]%'
              AND lower(COALESCE(event:context.tool.arguments.question::string, '')) LIKE '%[/builder-command]%')
      THEN to_variant_object(named_struct('result', 'DENY', 'reason', 'Commands to the target workspace must use the [builder-command v1] envelope.'))
    WHEN exists(array(${production_markers}), m -> lower(event:context.tool.arguments.question::string) LIKE concat('%', m, '%'))
      THEN to_variant_object(named_struct('result', 'DENY', 'reason', 'The command names a production resource. Production stays in this workspace.'))
    WHEN lower(event:context.tool.arguments.question::string) RLIKE 'mode:\\s*apply'
      THEN to_variant_object(named_struct('result', 'ASK', 'reason', 'Apply commands change the target workspace. Approve to send.'))
    WHEN lower(event:context.tool.arguments.question::string) RLIKE 'mode:\\s*(read|plan)'
      THEN to_variant_object(named_struct('result', 'ALLOW', 'reason', ''))
    ELSE to_variant_object(named_struct('result', 'DENY', 'reason', 'Missing or unknown mode (use read, plan or apply).'))
  END;

-- POLICY ATTACHMENT (setup_control_workspace.py sends the equivalent REST call)
-- databricks api post /api/2.1/unity-catalog/policies --json '{
--   "name": "builder_command_guard",
--   "on_securable_type": "MCP_SERVICE",
--   "on_securable_fullname": "<catalog>.<schema>.<service_name>",
--   "for_securable_type": "MCP_SERVICE",
--   "policy_type": "POLICY_TYPE_SERVICE",
--   "to_principals": ["account users"],
--   "service": {
--     "custom": {"sql_function": {"function_name": "functions/<catalog>.<schema>.builder_command_guard"}},
--     "phases": ["PRE_CALL"], "mode": "ENFORCE", "rank": 1
--   }
-- }'
--
-- Notes
-- * Policies are fail-closed: a missing field, unsupported function or evaluation error is a DENY. Test
--   with the V2-V6 checks in docs/guide.md before relying on it.
-- * The policy body supports a restricted SQL subset. If exists()/RLIKE are rejected, replace them with
--   chained LIKE conditions (one per marker) and LIKE '%mode: apply%'.
-- * ASK needs a client that supports MCP URL-mode elicitation; whether Genie One surfaces it is an open
--   check (O3). Until confirmed, keep the target-side confirmation in the builder-executor skill.
