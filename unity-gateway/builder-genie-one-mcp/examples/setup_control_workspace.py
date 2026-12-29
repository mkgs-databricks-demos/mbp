"""Set up the control-workspace side of the Builder Genie One MCP pattern.

Creates, in a schema you own in the control (production) workspace:
  1. the schema (if missing)
  2. a schema-level HTTP connection to the target workspace's Genie One MCP
  3. an MCP service on that connection with a tool allowlist
  4. grants for the callers (USE CATALOG, USE SCHEMA, EXECUTE); never USE CONNECTION
  5. optionally, the command guard function and a service policy on the MCP service

Idempotent: existing objects are left as they are and compared with the config; differences are
reported, not overwritten (credentials are never rotated by this script). Dry run by default.

Usage (notebook: set sys.argv first, or run from a terminal with a configured Databricks profile):
  python setup_control_workspace.py --config builder_genie_one_mcp.dev.yml --dry-run
  python setup_control_workspace.py --config builder_genie_one_mcp.dev.yml --apply

Requires databricks-sdk and pyyaml. The caller needs USE CATALOG and CREATE SCHEMA on the catalog
(or ownership of the schema), and, for the policy, MANAGE on the MCP service.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from urllib.parse import quote

import yaml
from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import DatabricksError

AUTH_MODES = {"oauth_u2m_per_user", "dcr", "bearer", "oauth_m2m"}


def load_config(path: str) -> dict:
    cfg = yaml.safe_load(pathlib.Path(path).read_text())
    mode = cfg["auth"]["mode"]
    if mode not in AUTH_MODES:
        raise SystemExit(f"auth.mode must be one of {sorted(AUTH_MODES)}, got {mode!r}")
    for key in ("catalog", "schema", "connection_name", "service_name"):
        if str(cfg["control"].get(key, "")).startswith("<"):
            raise SystemExit(f"control.{key} is not filled in")
    if str(cfg["target"].get("host", "")).startswith("https://<"):
        raise SystemExit("target.host is not filled in")
    return cfg


def secret_ref(cfg: dict, key: str) -> str:
    c = cfg["control"]
    return "{{secrets/%s.%s.%s}}" % (c["catalog"], c["schema"], cfg["auth"][key])


def connection_body(cfg: dict) -> dict:
    c, t, a = cfg["control"], cfg["target"], cfg["auth"]
    host = t["host"].rstrip("/")
    options = {"host": host, "port": "443", "base_path": t["base_path"]}
    mode = a["mode"]
    if mode == "oauth_u2m_per_user":
        options.update(
            client_id=a["client_id"],
            client_secret=secret_ref(cfg, "client_secret_secret"),
            authorization_endpoint=f"{host}/oidc/v1/authorize",
            token_endpoint=f"{host}/oidc/v1/token",
            oauth_scope=a["oauth_scope"],
        )
    elif mode == "oauth_m2m":
        options.update(
            client_id=a["client_id"],
            client_secret=secret_ref(cfg, "client_secret_secret"),
            token_endpoint=f"{host}/oidc/v1/token",
            oauth_scope=a.get("oauth_scope", "all-apis"),
        )
    elif mode == "bearer":
        options["bearer_token"] = secret_ref(cfg, "bearer_token_secret")
    # dcr: host, port and base path only
    return {
        "name": c["connection_name"],
        "parent": f"schemas/{c['catalog']}.{c['schema']}",
        "connection_type": "HTTP",
        "comment": f"Builder Genie One MCP to {t.get('label', 'target')} ({host})",
        "options": options,
    }


class Runner:
    def __init__(self, w: WorkspaceClient, apply: bool):
        self.w, self.apply, self.notes = w, apply, []

    def api(self, method: str, path: str, body: dict | None = None, query: dict | None = None):
        return self.w.api_client.do(method, path, body=body, query=query)

    def step(self, title: str, method: str, path: str, body: dict | None = None, query: dict | None = None):
        shown = json.dumps(body, indent=2) if body else ""
        print(f"\n-- {title}\n   {method} {path} {query or ''}\n{shown}")
        if not self.apply:
            print("   (dry run: not sent)")
            return None
        return self.api(method, path, body, query)

    def exists(self, path: str, query: dict | None = None) -> dict | None:
        try:
            return self.api("GET", path, query=query)
        except DatabricksError as e:
            if getattr(e, "error_code", "") in ("NOT_FOUND", "RESOURCE_DOES_NOT_EXIST") or "not found" in str(e).lower() or "does not exist" in str(e).lower():
                return None
            raise


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", default=True)
    g.add_argument("--apply", action="store_true")
    p.add_argument("--profile", default=None, help="Databricks CLI profile for the control workspace")
    args = p.parse_args()

    cfg = load_config(args.config)
    c, t = cfg["control"], cfg["target"]
    w = WorkspaceClient(profile=args.profile) if args.profile else WorkspaceClient()
    r = Runner(w, apply=args.apply)
    schema_full = f"{c['catalog']}.{c['schema']}"
    service_full = f"{schema_full}.{c['service_name']}"
    print(f"Control workspace: {w.config.host}  ({'APPLY' if args.apply else 'DRY RUN'})")
    print(f"Target: {t['host']}  auth: {cfg['auth']['mode']}")
    if w.config.host and t["host"].rstrip("/").lower() == w.config.host.rstrip("/").lower():
        raise SystemExit("target.host equals the control workspace host; the target must be a different workspace")

    # 1. schema
    if r.exists(f"/api/2.1/unity-catalog/schemas/{schema_full}"):
        print(f"\n-- schema {schema_full}: exists")
    else:
        r.step(f"create schema {schema_full}", "POST", "/api/2.1/unity-catalog/schemas",
               {"catalog_name": c["catalog"], "name": c["schema"],
                "comment": "Builder Genie One MCP: connection, service, secrets and guard function"})

    # 2. connection (schema-level; never updated in place, so credentials are not touched)
    body = connection_body(cfg)
    found = None
    listing = r.exists("/api/2.1/unity-catalog/connections", {"parent": body["parent"]}) or {}
    for conn in listing.get("connections", []):
        if conn.get("name") in (c["connection_name"], f"{schema_full}.{c['connection_name']}") or conn.get("full_name") == f"{schema_full}.{c['connection_name']}":
            found = conn
    if found:
        opts = found.get("options", {}) or {}
        drift = {k: (opts.get(k), v) for k, v in body["options"].items()
                 if k in ("host", "base_path", "oauth_scope", "client_id") and opts.get(k) not in (None, v)}
        print(f"\n-- connection {c['connection_name']}: exists" + (f"; DIFFERS from config: {drift}" if drift else ""))
        if drift:
            r.notes.append("Connection differs from config: recreate it deliberately (delete + rerun) after checking who uses it.")
    else:
        r.step(f"create connection {c['connection_name']}", "POST", "/api/2.1/unity-catalog/connections", body)

    # 3. MCP service with tool allowlist
    svc_listing = r.exists("/api/2.1/unity-catalog/mcp-services", {"parent": f"schemas/{schema_full}"}) or {}
    services = svc_listing.get("mcp_services", svc_listing.get("services", []))
    svc = next((s for s in services if str(s.get("name", "")).endswith(c["service_name"])), None)
    svc_body = {
        "comment": c.get("service_comment", ""),
        "config": {
            "include_tool_selectors": cfg["tools"],
            "source_connection": {"name": f"connections/{schema_full}.{c['connection_name']}"},
        },
    }
    if svc:
        have = sorted((svc.get("config") or {}).get("include_tool_selectors") or [])
        want = sorted(cfg["tools"])
        print(f"\n-- MCP service {service_full}: exists" + ("" if have == want else f"; tool selectors {have} != config {want}"))
        if have != want:
            r.notes.append("Tool selectors differ: update config.include_tool_selectors on the service (UI: MCP > Tools) after review.")
    else:
        r.step(f"create MCP service {service_full}", "POST", "/api/2.1/unity-catalog/mcp-services", svc_body,
               {"parent": f"schemas/{schema_full}", "mcp_service_id": c["service_name"]})

    # 4. grants: callers get USE CATALOG, USE SCHEMA, EXECUTE. Never USE CONNECTION.
    callers = [x for x in c.get("callers", []) if not str(x).startswith("<")]
    if not callers:
        r.notes.append("No callers listed: nobody can use the service yet.")
    for securable, name, privs in (("catalog", c["catalog"], ["USE_CATALOG"]),
                                   ("schema", schema_full, ["USE_SCHEMA"]),
                                   ("mcp_service", service_full, ["EXECUTE"])):
        if callers:
            r.step(f"grant {privs} on {securable} {name} to {callers}", "PATCH",
                   f"/api/2.1/unity-catalog/permissions/{securable}/{quote(name)}",
                   {"changes": [{"principal": who, "add": privs} for who in callers]})

    # 5. optional guard function + service policy
    pol = c.get("policy", {}) or {}
    if pol.get("enabled"):
        fn_full = f"{schema_full}.{pol['function_name']}"
        sql_path = pathlib.Path(__file__).parent / "sql" / "command_guard_policy.sql"
        sql = sql_path.read_text().split("-- POLICY ATTACHMENT")[0]
        markers = [m for m in c.get("production_markers", []) if not str(m).startswith("<")]
        marker_sql = ", ".join("'" + m.lower().replace("'", "''") + "'" for m in markers) or "'__no_marker__'"
        sql = (sql.replace("${function_full_name}", fn_full)
                  .replace("${production_markers}", marker_sql))
        if c.get("warehouse_id") and not str(c["warehouse_id"]).startswith("<"):
            r.step(f"create guard function {fn_full}", "POST", "/api/2.0/sql/statements",
                   {"warehouse_id": c["warehouse_id"], "statement": sql, "wait_timeout": "30s"})
        else:
            print(f"\n-- guard function {fn_full}: no warehouse_id; run this SQL yourself:\n{sql}")
        r.step(f"attach policy {pol['policy_name']} to {service_full}", "POST", "/api/2.1/unity-catalog/policies", {
            "name": pol["policy_name"],
            "on_securable_type": "MCP_SERVICE",
            "on_securable_fullname": service_full,
            "for_securable_type": "MCP_SERVICE",
            "policy_type": "POLICY_TYPE_SERVICE",
            "to_principals": ["account users"],
            "service": {"custom": {"sql_function": {"function_name": f"functions/{fn_full}"}},
                        "phases": ["PRE_CALL"], "mode": "ENFORCE", "rank": 1},
        })

    print("\nNext: add the service to a Genie One chat (Browse connectors), sign in if prompted, then run verify_builder_mcp.py.")
    for n in r.notes:
        print(f"NOTE: {n}")


if __name__ == "__main__":
    try:
        main()
    except DatabricksError as e:
        print(f"Databricks API error: {e}", file=sys.stderr)
        sys.exit(1)
