"""Verify the control-workspace MCP service of the Builder Genie One MCP pattern.

Checks (see docs/guide.md section 8):
  tools     V1: tools/list returns exactly the allowlisted tools
  envelope  V2: a free-form genie_ask is denied by the guard policy
  whoami    V3: a read command reports the target identity and workspace
  plan      V5: a plan command reports changes: []

Usage:
  python verify_builder_mcp.py --config builder_genie_one_mcp.dev.yml --check tools whoami
Authenticates to the CONTROL workspace with the default Databricks credential (or --profile).
The service's own connection supplies the target credential; this script never sees it.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import time

import requests
import yaml
from databricks.sdk import WorkspaceClient


class McpClient:
    def __init__(self, url: str, headers: dict):
        self.url, self.headers, self.session_id, self._id = url, dict(headers), None, 0

    def _post(self, payload: dict) -> dict | None:
        h = {**self.headers, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session_id:
            h["Mcp-Session-Id"] = self.session_id
        resp = requests.post(self.url, headers=h, data=json.dumps(payload), timeout=300)
        self.session_id = resp.headers.get("Mcp-Session-Id", self.session_id)
        resp.raise_for_status()
        if "id" not in payload:
            return None
        if resp.headers.get("Content-Type", "").startswith("text/event-stream"):
            last = None
            for line in resp.text.splitlines():
                if line.startswith("data:"):
                    msg = json.loads(line[5:].strip())
                    if msg.get("id") == payload["id"]:
                        last = msg
            return last
        return resp.json()

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        return self._post({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}})

    def notify(self, method: str) -> None:
        self._post({"jsonrpc": "2.0", "method": method})

    def initialize(self) -> dict:
        out = self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "builder-mcp-verify", "version": "0.1"}})
        self.notify("notifications/initialized")
        return out

    def call(self, name: str, arguments: dict) -> dict:
        return self.request("tools/call", {"name": name, "arguments": arguments})


def envelope(mode: str, intent: str, label: str) -> str:
    cid = dt.datetime.utcnow().strftime("verify-%Y%m%dT%H%M%S")
    return (f"[builder-command v1]\ncommand_id: {cid}\nmode: {mode}\ntarget: {label}\nintent: {intent}\n"
            "constraints:\n  - Change nothing\nexpected_report: [summary, actions, changes, links, follow_ups]\n"
            "[/builder-command]")


QUESTION_ARG = "question"  # replaced from genie_ask's input schema in main()


def ask_and_wait(c: McpClient, question: str, max_wait_s: int = 600) -> dict:
    started = c.call("genie_ask", {QUESTION_ARG: question})
    if "error" in started or (started.get("result", {}) or {}).get("isError"):
        return started
    sc = (started.get("result", {}) or {}).get("structuredContent", {}) or {}
    conv, resp = sc.get("conversation_id"), sc.get("response_id")
    deadline, wait = time.time() + max_wait_s, 3
    while time.time() < deadline:
        polled = c.call("genie_poll_response", {"conversation_id": conv, "response_id": resp})
        status = ((polled.get("result", {}) or {}).get("structuredContent", {}) or {}).get("status")
        if status in ("completed", "incomplete", "failed", "cancelled"):
            return polled
        time.sleep(wait)
        wait = min(wait * 2, 20)
    return {"timeout": True, "conversation_id": conv, "response_id": resp}


def text_of(res: dict) -> str:
    parts = (res.get("result", {}) or {}).get("content", []) or []
    return "\n".join(p.get("text", "") for p in parts if p.get("type") == "text") or json.dumps(res)[:2000]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--profile", default=None)
    p.add_argument("--check", nargs="+", default=["tools"], choices=["tools", "envelope", "whoami", "plan"])
    args = p.parse_args()
    cfg = yaml.safe_load(pathlib.Path(args.config).read_text())
    c, t = cfg["control"], cfg["target"]
    w = WorkspaceClient(profile=args.profile) if args.profile else WorkspaceClient()
    url = f"{w.config.host.rstrip('/')}/ai-gateway/mcp-services/{c['catalog']}.{c['schema']}.{c['service_name']}"
    client = McpClient(url, w.config.authenticate())
    client.initialize()
    results = {}
    global QUESTION_ARG
    tools = client.request("tools/list")["result"]["tools"]
    ask = next((x for x in tools if x["name"] == "genie_ask"), None)
    if ask:
        props = (ask.get("inputSchema") or {}).get("properties", {})
        req = (ask.get("inputSchema") or {}).get("required", [])
        QUESTION_ARG = next((k for k in req if props.get(k, {}).get("type") == "string"), QUESTION_ARG)
        print(f"genie_ask question argument: {QUESTION_ARG!r} (the guard policy SQL must use the same name)")

    if "tools" in args.check:
        names = sorted(x["name"] for x in tools)
        results["V1 tools"] = ("PASS" if names == sorted(cfg["tools"]) else "FAIL", names)
    if "envelope" in args.check:
        out = client.call("genie_ask", {QUESTION_ARG: "What is the current user?"})
        denied = "error" in out or (out.get("result", {}) or {}).get("isError")
        results["V2 envelope required"] = ("PASS" if denied else "FAIL", text_of(out)[:300])
    if "whoami" in args.check:
        out = ask_and_wait(client, envelope("read", "Report your current user name and the workspace URL and ID you are running in.", t.get("label", "dev")))
        txt = text_of(out)
        ok = t["host"].split("//")[-1].split("/")[0].lower() in txt.lower() or str(t.get("workspace_id", "")) in txt
        results["V3 identity"] = ("PASS" if ok else "CHECK", txt[:1200])
    if "plan" in args.check:
        out = ask_and_wait(client, envelope("plan", "Plan (do not run) creating a scratch schema named builder_verify_scratch in your development catalog.", t.get("label", "dev")))
        txt = text_of(out)
        results["V5 plan changes nothing"] = ("PASS" if "changes: []" in txt.replace(" ", "").replace("changes:[]", "changes: []") else "CHECK", txt[:1200])

    for k, (status, detail) in results.items():
        print(f"{status:5}  {k}\n       {detail}\n")


if __name__ == "__main__":
    main()
