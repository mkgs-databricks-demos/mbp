"""How an automation prompt tells a Genie Code session to load its skill (backlog item 34).

Genie Code's own skill loading finds a UC Skill only when the run-as user has enabled it under
Customizations > Skills, and a skill published through the API starts Disabled. So the prompt
loads the published skill explicitly, in this order:

1. Skills MCP server `load_skill` (JSON-RPC `POST /ai-gateway/skills/`), the main method.
2. Files API read of `/Skills/<catalog>/<schema>/<skill_id>/SKILL.md`, the published copy.
3. The workspace copy under `skills_dir`, last, because it can be a live checkout.

The session records which one it followed (`mcp:<fqn>`, `files:<path>` or `workspace:<path>`):
the runner as a `skill_source` check in its status file, every session in its final response.
Spikes 2026-12-20: both published routes read a Disabled skill in a job task, and a real runner
session followed the skill loaded through MCP (backlog item 34).
"""

import json

MCP_PATH = "/ai-gateway/skills/"


def published_skill_path(catalog: str, schema: str, skill_id: str) -> str:
    """Files API path of a published skill's SKILL.md."""
    return f"/Skills/{catalog}/{schema}/{skill_id}/SKILL.md"


def mcp_load_code(fqn: str) -> str:
    """One line of Python that loads `fqn` through the Skills MCP server into `skill_text`."""
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "load_skill", "arguments": {"full_name": fqn}}}
    return ("from databricks.sdk import WorkspaceClient; w = WorkspaceClient(); "
            f"r = w.api_client.do('POST', '{MCP_PATH}', body={json.dumps(body)}, "
            "headers={'Accept': 'application/json, text/event-stream'}); "
            "skill_text = r['result']['content'][0]['text']")


def files_load_code(path: str) -> str:
    """One line of Python that reads a published SKILL.md into `skill_text`."""
    return ("from databricks.sdk import WorkspaceClient; w = WorkspaceClient(); "
            f"skill_text = w.files.download('{path}').contents.read().decode()")


def skill_source_lines(fqn: str, files_path: str, workspace_path: str, published: bool) -> str:
    """Prompt lines that load the skill. `workspace_path` is the workspace SKILL.md.
    When the skill was not published, only the workspace copy is offered."""
    if not published:
        return (f"Read and follow `{workspace_path}` exactly.\n"
                f"Report the skill source `workspace:{workspace_path}` in your final response "
                "(and, as a session runner, as a `skill_source` check in your status file).\n")
    return (
        f"Load the `{fqn}` UC Skill through the Skills MCP server and follow it exactly. Run Python:\n"
        f"`{mcp_load_code(fqn)}`\n"
        "Print all of `skill_text` (in parts if it is long) and read it before you start; "
        "the first line is a `[Loaded ...]` header.\n"
        f"If that fails, read the published copy with the Files API and follow it: `{files_load_code(files_path)}`\n"
        f"If that fails too, read and follow `{workspace_path}`.\n"
        f"Report which source you followed (`mcp:{fqn}`, `files:{files_path}` or `workspace:{workspace_path}`) "
        "in your final response and, as a session runner, as a `skill_source` check in your status file.\n"
    )
