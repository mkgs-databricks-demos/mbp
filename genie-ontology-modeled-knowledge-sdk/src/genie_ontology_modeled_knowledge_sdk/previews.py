"""Preview capability probes per workspace (build-2 B18).

Public API:

* ``check_previews(ws, cfg, ...) -> dict`` - one probe per preview feature, the
  resolved modes (``config.resolve_modes``, D4 / D7), warnings and owner
  requests; with ``project_dir`` it writes ``docs/previews/capabilities.json``
  and the previews section of ``docs/inputs_report.md``. Never raises.
* ``write_previews(result, project_dir) -> list[str]`` - write those two files
  from an earlier ``check_previews`` result (the guided notebook probes before
  scaffolding and writes after).
* ``render_inputs_report_section(result) -> str`` - the markdown section.
* ``preflight_subagents(ws, parent_id, subagent_ids, ...) -> dict`` - B32 manual-attach
  preflight: the ``subagents_mode`` probe, CAN EDIT on the router for the caller and CAN VIEW
  (or more) on every subagent, read through ``ws.permissions.get("genie", id)``. Never raises.

Probe semantics come from the B17 go / no-go table
(``docs/research/platform-pattern-checks.md``): a feature is ``enabled`` only on
positive evidence, ``disabled`` on an error that means "feature off or no
rights", and ``unknown`` when it cannot be checked (no input, B17 "not
checked", DDL not allowed). Only ``enabled`` lets ``apply`` stand; everything
else keeps the feature in ``suggest``.

* ``warehouse_version``: ``SELECT current_version()``; ``dbsql_version`` 2026.47+
  on a SQL warehouse (``dbr_version`` is null there, C9) or ``dbr_version`` 19+.
* ``mv_relationships``: warehouse version, then (only with ``allow_ddl=True``
  and ``apply`` requested) add and drop one relationship between two
  ``scratch_<project>_probe_*`` metric views in the SDK schema, always dropped
  in ``finally`` (B35 naming, C10).
* ``query_time_joins``: warehouse version.
* ``wikis``: the first source table must resolve (``tables.get``), then
  ``GET /api/2.0/knowledge/tables/<table>/page``: 200 or 404 ``NOT_FOUND`` =
  enabled (no wiki yet), any other error = disabled (C13).
* ``pages_publish``: the ``MANAGE PAGES`` probe (``probe_manage_pages``, B26):
  list one page in ``pages_domain_id``. Listing needs curator rights
  (``MANAGE DOMAIN`` / ``MANAGE DISCOVER``), which include ``MANAGE PAGES``, so
  200 = enabled. 403 = disabled: ``MANAGE PAGES`` alone (granted to All account
  users by default) cannot be confirmed read-only, and the publish error
  without it was not observed in B17 (C15), so ``apply`` stays ``suggest``.
* ``domain_creation``: no probe (B17 did not check it): ``unknown``.
* ``subagents_mode``: ``disabled``: B17 found no API or bundle path that
  attaches sub-agents (C21), so ``apply`` falls back to ``suggest``.

Pure Python; the ``WorkspaceClient`` (or a fake) and an optional SQL runner are
injected.
"""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from genie_ontology_modeled_knowledge_sdk.config import (
    SdkConfig,
    config_from_dict,
    resolve_modes,
)

__all__ = [
    "ENABLED",
    "DISABLED",
    "UNKNOWN",
    "CAPABILITIES_FILE",
    "INPUTS_REPORT_FILE",
    "MIN_DBSQL_VERSION",
    "MIN_DBR_MAJOR",
    "SqlRunner",
    "check_previews",
    "probe_warehouse_version",
    "probe_mv_relationships",
    "probe_wikis",
    "probe_manage_pages",
    "probe_pages",
    "preflight_subagents",
    "render_inputs_report_section",
    "write_previews",
]

ENABLED, DISABLED, UNKNOWN = "enabled", "disabled", "unknown"
CAPABILITIES_FILE = "docs/previews/capabilities.json"
INPUTS_REPORT_FILE = "docs/inputs_report.md"
SECTION_START = "<!-- previews:start -->"
SECTION_END = "<!-- previews:end -->"
MIN_DBSQL_VERSION = (2026, 47)  # C9: relationships and query-time joins
MIN_DBR_MAJOR = 19

# Runs one SQL statement and returns its rows; raises on failure.
SqlRunner = Callable[[str], list[list[Any]]]

_IDENT_RE = re.compile(r"^[A-Za-z0-9_]+$")


def _err(e: Exception) -> str:
    msg = str(e).strip() or type(e).__name__
    return msg.splitlines()[0][:300]


def _is_not_found(e: Exception) -> bool:
    text = f"{type(e).__name__} {e}".lower()
    return any(k in text for k in ("not_found", "notfound", "404", "no page found", "does not exist"))


def _is_permission_error(e: Exception) -> bool:
    text = f"{type(e).__name__} {e}".lower()
    return any(k in text for k in ("permission", "forbidden", "403", "unauthorized", "401", "not authorized"))


def _probe(status: str, detail: str, evidence: str = "") -> dict[str, str]:
    return {"status": status, "detail": detail, "evidence": evidence}


def _text(value: Any) -> str:
    value = getattr(value, "value", value)
    return "" if value is None else str(value)


def _statement_runner(ws: Any, warehouse_id: str) -> SqlRunner:
    """SQL runner over the Statement Execution API on ``warehouse_id``."""

    def run(sql: str) -> list[list[Any]]:
        resp = ws.statement_execution.execute_statement(warehouse_id=warehouse_id, statement=sql, wait_timeout="30s")
        status = getattr(resp, "status", None)
        state = _text(getattr(status, "state", "")).upper()
        if state and state != "SUCCEEDED":
            error = getattr(status, "error", None)
            raise RuntimeError(f"{state}: {_text(getattr(error, 'message', '')) or 'statement failed'}")
        result = getattr(resp, "result", None)
        return list(getattr(result, "data_array", None) or [])

    return run


def _version_tuple(value: Any) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", str(value or "")))


def probe_warehouse_version(run_sql: SqlRunner | None) -> dict[str, str]:
    """``SELECT current_version()``: DBSQL 2026.47+ or DBR 19+ is ``enabled`` (C9)."""
    if run_sql is None:
        return _probe(UNKNOWN, "no warehouse_id: version not checked")
    try:
        rows = run_sql("SELECT current_version()")
    except Exception as e:  # noqa: BLE001
        return _probe(UNKNOWN, f"SELECT current_version() failed ({_err(e)})")
    raw = rows[0][0] if rows and rows[0] else None
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            raw = None
    if not isinstance(raw, dict):
        return _probe(UNKNOWN, "current_version() returned no version struct")
    dbsql, dbr = raw.get("dbsql_version"), raw.get("dbr_version")
    evidence = f"dbsql_version={dbsql}, dbr_version={dbr}"
    if dbsql:
        ok = _version_tuple(dbsql)[:2] >= MIN_DBSQL_VERSION
        need = ".".join(str(n) for n in MIN_DBSQL_VERSION)
        return _probe(ENABLED if ok else DISABLED, f"DBSQL {dbsql} ({'meets' if ok else 'below'} {need})", evidence)
    if dbr:
        ok = (_version_tuple(dbr) or (0,))[0] >= MIN_DBR_MAJOR
        detail = f"DBR {dbr} ({'meets' if ok else 'below'} {MIN_DBR_MAJOR})"
        return _probe(ENABLED if ok else DISABLED, detail, evidence)
    return _probe(UNKNOWN, "current_version() has neither dbsql_version nor dbr_version", evidence)


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9_]", "_", (name or "project").lower()).strip("_") or "project"


_PROBE_MV_YAML = """version: 1.1
source: SELECT 1 AS k
dimensions:
  - name: K
    expr: k
measures:
  - name: N
    expr: COUNT(1)
"""


def probe_mv_relationships(
    run_sql: SqlRunner | None, scratch_schema: str | None, project: str, *, allow_ddl: bool = False
) -> dict[str, str]:
    """Add and drop one relationship between two scratch metric views (C10); always drops them.

    ``unknown`` without ``allow_ddl``, a warehouse or a ``catalog.schema`` scratch schema.
    """
    if not allow_ddl:
        return _probe(UNKNOWN, "DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0")
    if run_sql is None:
        return _probe(UNKNOWN, "no warehouse_id: relationship probe not run")
    parts = (scratch_schema or "").split(".")
    if len(parts) != 2 or not all(_IDENT_RE.match(p) for p in parts):
        return _probe(UNKNOWN, "no scratch schema (catalog.schema, the SDK schema): relationship probe not run")
    schema = ".".join(f"`{p}`" for p in parts)
    tag = uuid.uuid4().hex[:6]
    src = f"scratch_{_slug(project)}_probe_src_{tag}"
    tgt = f"scratch_{_slug(project)}_probe_tgt_{tag}"
    constraint = f"{src}_rel"
    created: list[str] = []
    try:
        for view in (tgt, src):
            run_sql(f"CREATE OR REPLACE VIEW {schema}.`{view}` WITH METRICS LANGUAGE YAML AS $$\n{_PROBE_MV_YAML}$$")
            created.append(view)
        run_sql(
            f"ALTER VIEW {schema}.`{src}` ADD CONSTRAINT `{constraint}` MANY TO ONE RELATIONSHIP TO "
            f"{schema}.`{tgt}` ON `{src}`.`K` = `{tgt}`.`K`"
        )
        run_sql(f"ALTER VIEW {schema}.`{src}` DROP CONSTRAINT IF EXISTS `{constraint}`")
    except Exception as e:  # noqa: BLE001
        status = DISABLED if created or _is_permission_error(e) else UNKNOWN
        return _probe(status, f"relationship probe failed ({_err(e)})", "ALTER VIEW ... RELATIONSHIP")
    finally:
        for view in reversed(created):
            try:
                run_sql(f"DROP VIEW IF EXISTS {schema}.`{view}`")
            except Exception:  # noqa: BLE001, S110 - best effort; the B35 sweep removes leftovers
                pass
    return _probe(ENABLED, "added and dropped a relationship on scratch metric views", "ALTER VIEW ... RELATIONSHIP")


def probe_wikis(ws: Any, table: str | None) -> dict[str, str]:
    """Table exists, then GET its wiki: 200 or 404 = enabled, any other error = disabled (C13)."""
    if not table:
        return _probe(UNKNOWN, "no source table to probe the wikis API with")
    try:
        ws.tables.get(table)
    except Exception as e:  # noqa: BLE001
        return _probe(UNKNOWN, f"probe table {table} not readable ({_err(e)})")
    try:
        ws.api_client.do("GET", f"/api/2.0/knowledge/tables/{table}/page")
    except Exception as e:  # noqa: BLE001
        if _is_not_found(e):
            return _probe(ENABLED, "wikis API answers (no wiki on the probe table yet)", "404 NOT_FOUND")
        return _probe(DISABLED, f"wikis API: feature off or no rights ({_err(e)})", "GET .../page")
    return _probe(ENABLED, "wikis API answers", "GET .../page 200")


def probe_manage_pages(ws: Any, domain_id: str | None) -> dict[str, str]:
    """``MANAGE PAGES`` on the Pages domain, read-only (B26, C15). Never writes a page.

    Lists one page in ``domain_id``. Success means curator rights on the domain
    (``MANAGE DOMAIN`` / ``MANAGE DISCOVER``, which include ``MANAGE PAGES``):
    ``enabled``. A 403 is ``disabled``: the caller is not a curator, and plain
    ``MANAGE PAGES`` cannot be confirmed without a write, so ``apply`` stays
    ``suggest`` (D4). Any other error is ``disabled`` (feature off or domain not
    readable); no ``domain_id`` is ``unknown``.
    """
    if not domain_id:
        return _probe(UNKNOWN, "no pages_domain_id: publishing deferred")
    dom = domain_id if domain_id.startswith("domains/") else f"domains/{domain_id}"
    try:
        ws.api_client.do("GET", "/api/2.0/knowledge/pages", query={"page_size": 1, "filter": f'domain = "{dom}"'})
    except Exception as e:  # noqa: BLE001
        if _is_permission_error(e):
            return _probe(
                DISABLED,
                "MANAGE PAGES not confirmed: no Domain Admin (curator) rights on the Pages domain; "
                f"plain MANAGE PAGES cannot be checked read-only ({_err(e)})",
                "403 on list",
            )
        return _probe(DISABLED, f"Pages API: feature off or domain not readable ({_err(e)})", "list pages")
    return _probe(ENABLED, "MANAGE PAGES held: Pages domain listable (Domain Admin / curator)", "list pages 200")


# Back-compat name (session 57).
probe_pages = probe_manage_pages


def _safe(fn: Callable[[], dict[str, str]]) -> dict[str, str]:
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - a probe never fails the caller
        return _probe(UNKNOWN, f"probe error ({_err(e)})")


def check_previews(
    ws: Any,
    cfg: SdkConfig | dict[str, Any],
    *,
    project_dir: str | Path | None = None,
    warehouse_id: str | None = None,
    scratch_schema: str | None = None,
    allow_ddl: bool = False,
    run_sql: SqlRunner | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Probe every preview feature and resolve its mode (B18). Never raises.

    ``warehouse_id`` default: ``cfg.warehouse_id``. ``scratch_schema`` default:
    the skills schema (the SDK schema) from ``cfg.skills``. The relationship DDL
    probe runs only with ``allow_ddl=True`` and ``mv_relationships`` requested as
    ``apply``. With ``project_dir`` the result is written (``write_previews``).

    Returns ``{"generated_at", "probes": {name: {status, detail, evidence}},
    "modes": {feature: mode}, "features": resolve_modes(...)["features"],
    "companion_dashboard", "warnings", "requests", "files"}``.
    """
    stamp = (now or datetime.now(UTC)).isoformat(timespec="seconds")
    try:
        c = cfg if isinstance(cfg, SdkConfig) else config_from_dict(cfg)
    except Exception as e:  # noqa: BLE001 - invalid config: every preview stays in suggest
        resolved = resolve_modes({}, None)
        result = _result(stamp, {"config": _probe(UNKNOWN, f"invalid config ({_err(e)})")}, resolved)
        return result

    wid = warehouse_id or c.warehouse_id or ""
    runner = run_sql or (_statement_runner(ws, wid) if wid else None)
    if scratch_schema is None and isinstance(c.skills, dict) and c.skills.get("catalog") and c.skills.get("schema"):
        scratch_schema = f"{c.skills['catalog']}.{c.skills['schema']}"
    requested = resolve_modes(c, None)["features"]

    probes: dict[str, dict[str, str]] = {}
    probes["warehouse_version"] = _safe(lambda: probe_warehouse_version(runner))
    version_ok = probes["warehouse_version"]["status"]
    if version_ok == ENABLED:
        want_ddl = allow_ddl and requested["mv_relationships"]["requested"] == "apply"
        probes["mv_relationships"] = _safe(
            lambda: probe_mv_relationships(runner, scratch_schema, c.domain_name, allow_ddl=want_ddl)
        )
    else:
        probes["mv_relationships"] = _probe(version_ok, "warehouse version: " + probes["warehouse_version"]["detail"])
    probes["query_time_joins"] = _probe(
        version_ok, "warehouse version: " + probes["warehouse_version"]["detail"], "current_version()"
    )
    probes["wikis"] = _safe(lambda: probe_wikis(ws, c.source_tables[0] if c.source_tables else None))
    probes["pages_publish"] = _safe(lambda: probe_manage_pages(ws, c.pages_domain_id))
    probes["domain_creation"] = _probe(UNKNOWN, "no probe: B17 did not check domain creation")
    probes["subagents_mode"] = _probe(
        DISABLED, "no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable)", "C21"
    )
    resolved = resolve_modes(c, probes)
    result = _result(stamp, probes, resolved)
    if project_dir:
        try:
            result["files"] = write_previews(result, project_dir)
        except OSError as e:
            result["warnings"].append(f"previews: could not write {CAPABILITIES_FILE} ({_err(e)})")
    return result


_EDIT_LEVELS = ("CAN_EDIT", "CAN_MANAGE")
_VIEW_LEVELS = ("CAN_VIEW", "CAN_RUN", "CAN_EDIT", "CAN_MANAGE")


def _levels_for(acl: Any, principals: set[str]) -> set[str]:
    """Permission levels the given principals hold in a permissions response (dict or SDK object)."""
    entries = acl.get("access_control_list") if isinstance(acl, dict) else getattr(acl, "access_control_list", None)
    out: set[str] = set()
    for e in entries or []:
        get = e.get if isinstance(e, dict) else (lambda k, _e=e: getattr(_e, k, None))
        names = {str(get(k)) for k in ("user_name", "group_name", "service_principal_name") if get(k)}
        if not names & principals:
            continue
        for p in get("all_permissions") or []:
            level = p.get("permission_level") if isinstance(p, dict) else getattr(p, "permission_level", None)
            level = getattr(level, "value", level)
            if level:
                out.add(str(level))
    return out


def preflight_subagents(
    ws: Any,
    parent_id: str,
    subagent_ids: dict[str, str],
    *,
    principals: list[str] | tuple[str, ...] = (),
    capabilities: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Checks before a person attaches subagents to a router by hand (B32). Never raises.

    ``subagent_ids`` maps a subagent key to its Genie Agent id; ``principals`` are the user
    names / groups / service principals of the person attaching (CAN EDIT on the parent,
    CAN VIEW on each subagent). Returns ``{"ok", "checks": [{name, status, detail}],
    "warnings"}``; ``status`` is ``enabled`` (pass), ``disabled`` (fail) or ``unknown``.
    """
    who = {str(p) for p in principals if p}
    checks: list[dict[str, str]] = []
    cap = (capabilities or {}).get("subagents_mode")
    status = cap.get("status") if isinstance(cap, dict) else cap
    checks.append(
        {
            "name": "subagents preview",
            "status": status if status in (ENABLED, DISABLED, UNKNOWN) else DISABLED,
            "detail": "sub-agents attach in the Genie UI only (B17 C21); a workspace admin turns the preview on",
        }
    )

    def level_check(name: str, space_id: str, need: tuple[str, ...]) -> None:
        if not who:
            checks.append({"name": name, "status": UNKNOWN, "detail": "no principals given"})
            return
        try:
            held = _levels_for(ws.permissions.get("genie", space_id), who)
        except Exception as e:  # noqa: BLE001 - preflight reports, never raises
            checks.append({"name": name, "status": UNKNOWN, "detail": f"permissions read failed ({_err(e)})"})
            return
        ok = bool(held & set(need))
        detail = f"needs {need[0]} or more; holds {', '.join(sorted(held)) or 'nothing'}"
        checks.append({"name": name, "status": ENABLED if ok else DISABLED, "detail": detail})

    level_check("CAN EDIT on router", parent_id, _EDIT_LEVELS)
    for key in sorted(subagent_ids):
        level_check(f"CAN VIEW on {key}", subagent_ids[key], _VIEW_LEVELS)
    warnings = [f"subagents preflight: {c['name']}: {c['detail']}" for c in checks if c["status"] != ENABLED]
    return {"ok": not warnings, "checks": checks, "warnings": warnings}


def _result(stamp: str, probes: dict[str, dict[str, str]], resolved: dict[str, Any]) -> dict[str, Any]:
    return {
        "generated_at": stamp,
        "probes": probes,
        "modes": {name: v["mode"] for name, v in resolved["features"].items()},
        "features": resolved["features"],
        "companion_dashboard": resolved["companion_dashboard"],
        "warnings": list(resolved["warnings"]),
        "requests": list(resolved["requests"]),
        "files": [],
    }


def render_inputs_report_section(result: dict[str, Any]) -> str:
    """Markdown section for ``docs/inputs_report.md`` (between the previews markers)."""
    lines = [
        SECTION_START,
        "## Preview features",
        "",
        f"Probed {result.get('generated_at', '')}. A failed probe is a warning, never a failure: "
        "`apply` drops to `suggest` (D4). Details: `docs/previews/capabilities.json`.",
        "",
        "| Feature | Requested | Mode | Probe | Note |",
        "|---|---|---|---|---|",
    ]
    for name, f in (result.get("features") or {}).items():
        note = (f.get("warning") or f.get("detail") or "").replace("|", "/")
        lines.append(f"| `{name}` | {f.get('requested', '')} | {f.get('mode', '')} | {f.get('probe', '')} | {note} |")
    dash = result.get("companion_dashboard") or {}
    if dash:
        lines += ["", "Companion dashboard (GA): " + ", ".join(f"{k} = {str(v).lower()}" for k, v in dash.items())]
    requests = result.get("requests") or []
    if requests:
        lines += ["", "Owner requests (normal priority):", ""]
        lines += [f"* {r.get('change', '')}" for r in requests]
    lines.append(SECTION_END)
    return "\n".join(lines) + "\n"


def write_previews(result: dict[str, Any], project_dir: str | Path) -> list[str]:
    """Write ``docs/previews/capabilities.json`` and the inputs report section; return the paths.

    The section replaces an earlier one between the markers, or is appended;
    the rest of ``docs/inputs_report.md`` is kept.
    """
    root = Path(project_dir)
    cap_path = root / CAPABILITIES_FILE
    cap_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {k: v for k, v in result.items() if k != "files"}
    cap_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = root / INPUTS_REPORT_FILE
    section = render_inputs_report_section(result)
    text = report.read_text(encoding="utf-8") if report.is_file() else "# Inputs report\n"
    start, end = text.find(SECTION_START), text.find(SECTION_END)
    if start != -1 and end > start:
        text = text[:start] + section + text[end + len(SECTION_END) :].lstrip("\n")
    else:
        text = text.rstrip("\n") + "\n\n" + section
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(text, encoding="utf-8")
    return [str(cap_path), str(report)]
