"""Automation prompt skill loading: MCP first, Files API fallback, workspace copy last (item 34)."""

import ast
import json
import os
import re

import skill_prompt as sp

FQN = "cat.sch.genie_build_session_runner"
FILES = sp.published_skill_path("cat", "sch", "genie_build_session_runner")
WS = "/Workspace/x/genie-build-session-runner/SKILL.md"


def _code_spans(text):
    return re.findall(r"`([^`]+)`", text)


def test_published_path():
    assert FILES == "/Skills/cat/sch/genie_build_session_runner/SKILL.md"


def test_order_mcp_then_files_then_workspace():
    text = sp.skill_source_lines(FQN, FILES, WS, published=True)
    i_mcp, i_files, i_ws = text.index("/ai-gateway/skills/"), text.index("w.files.download"), text.index(f"`{WS}`")
    assert i_mcp < i_files < i_ws
    for src in (f"mcp:{FQN}", f"files:{FILES}", f"workspace:{WS}"):
        assert src in text
    assert "skill_source" in text


def test_code_lines_are_valid_python():
    for code in (sp.mcp_load_code(FQN), sp.files_load_code(FILES)):
        ast.parse(code)


def test_mcp_body_is_a_load_skill_call():
    code = sp.mcp_load_code(FQN)
    body = json.loads(code.split("body=", 1)[1].split(", headers=", 1)[0])
    assert body["method"] == "tools/call"
    assert body["params"] == {"name": "load_skill", "arguments": {"full_name": FQN}}
    assert "skill_text = r['result']['content'][0]['text']" in code


def test_mcp_code_runs_against_a_fake_client(monkeypatch):
    calls = []

    class Api:
        def do(self, method, path, body=None, headers=None):
            calls.append((method, path, body, headers))
            return {"result": {"content": [{"type": "text", "text": f"[Loaded {FQN}]\n\nbody"}]}}

    class WC:
        api_client = Api()

    import types, sys
    fake = types.ModuleType("databricks.sdk")
    fake.WorkspaceClient = lambda: WC()
    monkeypatch.setitem(sys.modules, "databricks.sdk", fake)
    scope = {}
    exec(sp.mcp_load_code(FQN), scope)
    assert scope["skill_text"].startswith(f"[Loaded {FQN}]")
    assert calls[0][:2] == ("POST", "/ai-gateway/skills/")
    assert calls[0][3]["Accept"] == "application/json, text/event-stream"


def test_unpublished_offers_only_the_workspace_copy():
    text = sp.skill_source_lines(FQN, FILES, WS, published=False)
    assert "/ai-gateway/skills/" not in text and "files.download" not in text
    assert f"`{WS}`" in text and f"workspace:{WS}" in text


def test_no_double_open_braces():
    # The Genie Code runtime substitutes {{param}} placeholders in the prompt.
    assert "{{" not in sp.skill_source_lines(FQN, FILES, WS, published=True)


def test_no_backticks_inside_code_spans():
    # The code lines sit inside markdown backticks in the prompt.
    for code in (sp.mcp_load_code(FQN), sp.files_load_code(FILES)):
        assert "`" not in code


def test_setup_notebook_uses_the_helper():
    path = os.path.join(os.path.dirname(__file__), "..", "src", "notebooks", "setup_build_waves_job.ipynb")
    with open(path) as f:
        src = "".join("".join(c["source"]) for c in json.load(f)["cells"])
    assert "skill_source_lines(" in src and "published_skill_path(" in src
    assert "If you cannot load it, read and follow" not in src  # old workspace-first fallback is gone
