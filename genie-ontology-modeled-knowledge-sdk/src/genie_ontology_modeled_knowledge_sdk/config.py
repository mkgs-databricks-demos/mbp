"""Input contract for a Genie Ontology Modeled Knowledge SDK run (``sdk_config.json``).

Public API (cross-session contract, see ``docs/plans/INDEX.md``):

* ``SdkConfig``                         - typed view of a validated config
* ``load_config(path) -> SdkConfig``    - read JSON (or YAML) and validate
* ``config_from_dict(d) -> SdkConfig``  - validate a dict and apply defaults
* ``validate_config(d) -> list[str]``   - schema + name-shape problems (empty = valid); emits a
  ``UserWarning`` for each ``config_warnings(d)`` item
* ``config_warnings(d) -> list[str]``   - non-fatal advice (``max_metric_views_per_agent`` above
  ``AGENT_DATA_SOURCE_LIMIT``,
  ``pages_status`` disagreeing with ``pages_publish``, ``subagents_mode`` in a regulated domain)
* ``check_access(cfg, ws) -> list[str]`` - L200-A Unity Catalog / volume checks; never raises
* ``expand_tables(cfg, ws) -> list[str]`` - catalogs/schemas/tables -> sorted unique 3-part names
* ``resolve_modes(cfg, capabilities) -> dict`` - feature modes per D4 / D7 (build-2 B18)
* ``config_with_feature_overrides(d, ...)`` / ``config_with_sdk_version(d, version)`` - pure dict
  helpers the guided notebook and scaffolding use to write ``features``, ``regulated_domain`` and
  ``sdk_version`` into ``sdk_config.json``

Pure Python: no Spark imports. Databricks access goes through an injected
``WorkspaceClient`` (or any object with the same ``catalogs`` / ``schemas`` /
``tables`` / ``files`` surface), so tests can pass a fake.
"""

from __future__ import annotations

import copy
import json
import re
import warnings
from collections.abc import Iterable
from dataclasses import dataclass, field, fields
from functools import lru_cache
from importlib import resources
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from genie_ontology_modeled_knowledge_sdk.geniespace import MAX_DATA_SOURCES

__all__ = [
    "DEFAULT_MAX_METRIC_VIEWS_PER_AGENT",
    "AGENT_DATA_SOURCE_LIMIT",
    "SdkConfig",
    "load_schema",
    "load_config",
    "config_from_dict",
    "validate_config",
    "config_warnings",
    "check_access",
    "expand_tables",
    "PREVIEW_MODES",
    "PREVIEW_FEATURES",
    "LOCAL_MV_MODES",
    "DEFAULT_PREVIEW_MODE",
    "DEFAULT_LOCAL_MV_MODE",
    "COMPANION_DASHBOARD_DEFAULTS",
    "PROBE_STATUSES",
    "resolve_modes",
    "config_with_feature_overrides",
    "config_with_sdk_version",
]

DEFAULT_MAX_METRIC_VIEWS_PER_AGENT = 50
# Most data sources one Genie Agent holds: geniespace.MAX_DATA_SOURCES, the single source of
# this limit (D14, B32). plan_agents never splits above it.
AGENT_DATA_SOURCE_LIMIT = MAX_DATA_SOURCES
SOURCE_KEYS = ("source_catalogs", "source_schemas", "source_tables")
_SYSTEM_SCHEMAS = {"information_schema"}

# Feature flags (build-2 B18; decisions D4, D7). Preview features take off | suggest | apply.
PREVIEW_MODES = ("off", "suggest", "apply")
PREVIEW_FEATURES = (
    "mv_relationships",
    "query_time_joins",
    "wikis",
    "pages_publish",
    "domain_creation",
    "subagents_mode",
)
# Local metric views (D7): GA, opt-in, not probe-gated.
LOCAL_MV_MODES = ("off", "suggest", "apply_extend")
DEFAULT_PREVIEW_MODE = "suggest"  # D4: never off by default
DEFAULT_LOCAL_MV_MODE = "suggest"
COMPANION_DASHBOARD_DEFAULTS = {"enabled": True, "relationships": True, "publish": False}
# Capability probe results (previews.check_previews): only ``enabled`` lets ``apply`` stand.
PROBE_STATUSES = ("enabled", "disabled", "unknown")
# Keys replaced in build 2: old name -> message.
_RENAMED_PREVIEW_KEYS = {
    "local_metric_views": "renamed to features.previews.local_mv_mode (off | suggest | apply_extend)",
}
_SDK_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+([.+-][0-9A-Za-z.+-]*)?$")


@lru_cache(maxsize=1)
def load_schema() -> dict[str, Any]:
    """Return the JSON Schema (draft 2020-12) for ``sdk_config.json``."""
    text = (
        resources.files("genie_ontology_modeled_knowledge_sdk")
        .joinpath("schemas", "sdk_config.schema.json")
        .read_text(encoding="utf-8")
    )
    return json.loads(text)


@dataclass
class SdkConfig:
    """Validated SDK inputs (L100 Inputs & Interface Contract)."""

    target_catalog: str
    target_schema: str
    domain_name: str
    domain_context: str
    source_catalogs: list[str] = field(default_factory=list)
    source_schemas: list[str] = field(default_factory=list)
    source_tables: list[str] = field(default_factory=list)
    supplemental_volume_dirs: list[str] = field(default_factory=list)
    dashboard_inputs: list[str] = field(default_factory=list)
    source_catalog_for_reads: str | None = None
    source_schema_for_reads: str | None = None
    warehouse_id: str | None = None
    max_metric_views_per_agent: int = DEFAULT_MAX_METRIC_VIEWS_PER_AGENT
    project_root: str | None = None
    repo_path: str | None = None
    # Published SDK skills location: {"catalog", "schema", "ids"} (build-1 R1).
    skills: dict[str, Any] | None = None
    # Run kit (build-1 R3): Discover domain for UC Pages, live page status, SDK distribution mode.
    pages_domain_id: str | None = None
    pages_status: str | None = None
    sdk_distribution: str | None = None
    # Build-2 keys (B18): feature flags, regulated domain (D7), BI import seed (B31),
    # cross-domain router refs (B32, D16), scaffolded SDK version (B14).
    features: dict[str, Any] | None = None
    regulated_domain: bool | None = None
    bi_import_dirs: list[str] = field(default_factory=list)
    cross_domain_agents: list[dict[str, Any]] = field(default_factory=list)
    sdk_version: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a ``sdk_config.json``-shaped dict.

        ``None`` values and empty lists are omitted, so the result always passes
        ``validate_config`` again (round trip).
        """
        out: dict[str, Any] = {}
        for f in fields(self):
            value = getattr(self, f.name)
            if value is None or (isinstance(value, list) and not value):
                continue
            # deep copies: nested dicts (features, skills) and list items never alias the config
            out[f.name] = copy.deepcopy(value) if isinstance(value, (dict, list)) else value
        return out


def _split_name(name: str) -> list[str]:
    return [part.strip().strip("`") for part in name.split(".")]


def _name_shape_errors(key: str, names: Iterable[Any], parts: int, shape: str) -> list[str]:
    errors = []
    for i, name in enumerate(names):
        if not isinstance(name, str):
            continue  # reported by the schema
        split = _split_name(name)
        if len(split) != parts or not all(split):
            errors.append(f"{key}[{i}]: '{name}' must be a {parts}-part name {shape}")
    return errors


def _format_schema_error(err: jsonschema.ValidationError) -> str:
    if err.validator == "anyOf" and not err.absolute_path:
        return "config: at least one of source_catalogs, source_schemas, source_tables must be a non-empty list"
    where = ".".join(str(p) for p in err.absolute_path) or "config"
    return f"{where}: {err.message}"


def validate_config(d: Any) -> list[str]:
    """Return the problems with a raw config dict (empty list = valid).

    Checks the JSON Schema, then name shapes the schema does not express:
    ``source_tables`` entries must be 3-part names, ``source_schemas`` entries
    2-part names. Each ``config_warnings(d)`` item is emitted as a ``UserWarning``
    and is not an error.
    """
    if not isinstance(d, dict):
        return ["config: must be a JSON object"]
    for message in config_warnings(d):
        warnings.warn(message, UserWarning, stacklevel=2)
    validator = jsonschema.Draft202012Validator(load_schema())
    errors = sorted(
        (_format_schema_error(e) for e in validator.iter_errors(d)),
    )
    tables = d.get("source_tables")
    if isinstance(tables, list):
        errors += _name_shape_errors("source_tables", tables, 3, "catalog.schema.table")
    schemas = d.get("source_schemas")
    if isinstance(schemas, list):
        errors += _name_shape_errors("source_schemas", schemas, 2, "catalog.schema")
    errors += _renamed_key_errors(d)
    return errors


def _previews_block(d: dict[str, Any]) -> dict[str, Any]:
    features = d.get("features")
    previews = features.get("previews") if isinstance(features, dict) else None
    return previews if isinstance(previews, dict) else {}


def _renamed_key_errors(d: dict[str, Any]) -> list[str]:
    """Errors naming the replacement for keys renamed in build 2 (top level or in features.previews)."""
    errors = []
    for old, message in _RENAMED_PREVIEW_KEYS.items():
        if old in d:
            errors.append(f"{old}: {message}")
        if old in _previews_block(d):
            errors.append(f"features.previews.{old}: {message}")
    return errors


def config_warnings(d: Any) -> list[str]:
    """Non-fatal advice for a raw config dict (empty list = nothing to report).

    ``max_metric_views_per_agent`` above ``AGENT_DATA_SOURCE_LIMIT``
    (``geniespace.MAX_DATA_SOURCES``): a Genie Agent holds no more data sources, so
    agents are split at that limit anyway.
    """
    if not isinstance(d, dict):
        return []
    out: list[str] = []
    value = d.get("max_metric_views_per_agent")
    if isinstance(value, int) and not isinstance(value, bool) and value > AGENT_DATA_SOURCE_LIMIT:
        out.append(
            f"max_metric_views_per_agent: {value} is above {AGENT_DATA_SOURCE_LIMIT}, the most data sources "
            f"a Genie Agent can hold; agents are split at {AGENT_DATA_SOURCE_LIMIT} metric views"
        )
    previews = _previews_block(d)
    status, publish = d.get("pages_status"), previews.get("pages_publish")
    if status in _PAGES_STATUS_ALIAS and publish in PREVIEW_MODES and _PAGES_STATUS_ALIAS[status] != publish:
        out.append(
            f"pages_status: '{status}' is the back-compat alias of features.previews.pages_publish; "
            f"pages_publish '{publish}' wins"
        )
    if d.get("regulated_domain") is True and previews.get("subagents_mode") not in (None, "off"):
        out.append("features.previews.subagents_mode: forced to off because regulated_domain is true")
    return out


# pages_status (build-1) -> pages_publish mode (B18 alias).
_PAGES_STATUS_ALIAS = {"PUBLISHED": "apply", "DRAFT": "suggest"}


def _raw(cfg: Any) -> dict[str, Any]:
    if isinstance(cfg, SdkConfig):
        return cfg.to_dict()
    return dict(cfg) if isinstance(cfg, dict) else {}


def _capability(capabilities: Any, feature: str) -> tuple[str, str]:
    """``(status, detail)`` of one feature in a capabilities mapping; anything missing is ``unknown``."""
    if not isinstance(capabilities, dict):
        return "unknown", "not probed"
    cap = capabilities.get(feature)
    if isinstance(cap, str):
        return (cap if cap in PROBE_STATUSES else "unknown"), ""
    if isinstance(cap, dict):
        status = cap.get("status")
        return (status if status in PROBE_STATUSES else "unknown"), str(cap.get("detail") or "")
    return "unknown", "not probed"


def resolve_modes(cfg: SdkConfig | dict[str, Any], capabilities: Any = None) -> dict[str, Any]:
    """Effective feature modes for a config and its capability probe results (B18).

    ``capabilities`` maps a preview feature to a probe status (``enabled``,
    ``disabled``, ``unknown``) or to ``{"status": ..., "detail": ...}``; the
    ``probes`` of ``previews.check_previews`` fit. Rules:

    * D4: the requested mode is the per-feature value, else ``default_mode``
      (default ``suggest``, never ``off`` by default). ``pages_status`` is the
      alias of ``pages_publish`` when that is not set (``PUBLISHED`` = ``apply``,
      ``DRAFT`` = ``suggest``). ``apply`` stands only when the probe is
      ``enabled``; otherwise the mode drops to ``suggest`` with a warning and a
      normal-priority owner request. Nothing here fails.
    * ``regulated_domain: true`` forces ``subagents_mode`` to ``off`` (B32).
    * D7: ``local_mv_mode`` defaults to ``suggest``, or ``off`` with
      ``regulated_domain: true`` unless set explicitly; it is not probe-gated.

    Returns ``{"features": {name: {mode, requested, source, probe, detail, warning}},
    "companion_dashboard": {...}, "warnings": [...], "requests": [...]}``. ``source``
    is ``override``, ``default``, ``pages_status`` or ``regulated_domain``.
    """
    d = _raw(cfg)
    raw_features = d.get("features")
    features: dict[str, Any] = raw_features if isinstance(raw_features, dict) else {}
    previews = _previews_block(d)
    regulated = d.get("regulated_domain") is True
    default_mode = previews.get("default_mode")
    if default_mode not in PREVIEW_MODES:
        default_mode = DEFAULT_PREVIEW_MODE
    out: dict[str, Any] = {"features": {}, "warnings": [], "requests": []}

    for name in PREVIEW_FEATURES:
        explicit = previews.get(name)
        status, detail = _capability(capabilities, name)
        if name == "subagents_mode" and regulated:
            requested, source = "off", "regulated_domain"
        elif explicit in PREVIEW_MODES:
            requested, source = explicit, "override"
        elif name == "pages_publish" and d.get("pages_status") in _PAGES_STATUS_ALIAS:
            requested, source = _PAGES_STATUS_ALIAS[d["pages_status"]], "pages_status"
        else:
            requested, source = default_mode, "default"
        mode, warning = requested, ""
        if requested == "apply" and status != "enabled":
            mode = "suggest"
            why = f": {detail}" if detail else ""
            warning = f"{name}: apply requested but the capability probe is {status}{why}; using suggest"
            out["warnings"].append(warning)
            out["requests"].append(
                {
                    "to": "owner",
                    "feature": name,
                    "change": f"enable the {name} preview (or grant the rights its probe needs), then re-run "
                    "previews.check_previews; until then the feature runs in suggest",
                    "why": warning,
                    "priority": "normal",
                }
            )
        out["features"][name] = {
            "mode": mode,
            "requested": requested,
            "source": source,
            "probe": status,
            "detail": detail,
            "warning": warning,
        }

    explicit_local = previews.get("local_mv_mode")
    if explicit_local in LOCAL_MV_MODES:
        local, source = explicit_local, "override"
    elif regulated:
        local, source = "off", "regulated_domain"
    else:
        local, source = DEFAULT_LOCAL_MV_MODE, "default"
    out["features"]["local_mv_mode"] = {
        "mode": local,
        "requested": local,
        "source": source,
        "probe": "not_required",
        "detail": "GA, opt-in; not probe-gated (D7)",
        "warning": "",
    }
    raw_dash = features.get("companion_dashboard")
    dash: dict[str, Any] = raw_dash if isinstance(raw_dash, dict) else {}
    out["companion_dashboard"] = {
        k: (dash[k] if isinstance(dash.get(k), bool) else v) for k, v in COMPANION_DASHBOARD_DEFAULTS.items()
    }
    return out


def config_with_feature_overrides(
    d: dict[str, Any],
    *,
    enable_previews: str = "",
    overrides: dict[str, str] | None = None,
    regulated_domain: str | bool | None = "",
) -> dict[str, Any]:
    """Copy of a raw config dict with the guided notebook's feature widgets applied (B18).

    Empty values change nothing, so default widgets leave a config without
    ``features`` as it is (GA defaults, every preview ``suggest``).
    ``enable_previews`` sets ``features.previews.default_mode``; ``overrides``
    maps a preview feature or ``local_mv_mode`` to its mode; ``regulated_domain``
    is ``true`` / ``false`` (a bool is accepted). Raises ``ValueError`` on an
    unknown feature or mode.
    """
    out = copy.deepcopy(dict(d))
    updates: dict[str, str] = {}
    mode = str(enable_previews or "").strip()
    if mode:
        if mode not in PREVIEW_MODES:
            raise ValueError(f"enable_previews must be one of {', '.join(PREVIEW_MODES)} or empty, got '{mode}'")
        updates["default_mode"] = mode
    for name, value in (overrides or {}).items():
        value = str(value or "").strip()
        if not value:
            continue
        allowed = LOCAL_MV_MODES if name == "local_mv_mode" else PREVIEW_MODES
        if name != "local_mv_mode" and name not in PREVIEW_FEATURES:
            raise ValueError(f"unknown preview feature '{name}'")
        if value not in allowed:
            raise ValueError(f"{name} must be one of {', '.join(allowed)}, got '{value}'")
        updates[name] = value
    if updates:
        features = out.setdefault("features", {})
        features.setdefault("previews", {}).update(updates)
    if isinstance(regulated_domain, bool):
        out["regulated_domain"] = regulated_domain
    else:
        flag = str(regulated_domain or "").strip().lower()
        if flag not in ("", "true", "false"):
            raise ValueError("regulated_domain must be true, false or empty")
        if flag:
            out["regulated_domain"] = flag == "true"
    return out


def config_with_sdk_version(d: dict[str, Any], version: str | None = None) -> dict[str, Any]:
    """Copy of a raw config dict with ``sdk_version`` set (B14; session 52 request).

    ``version`` default: the installed SDK ``__version__``. A value that is not
    a release version (for example ``0+unknown`` outside a source tree or
    wheel) leaves the dict unchanged, so the result always validates.
    """
    if version is None:
        from genie_ontology_modeled_knowledge_sdk import __version__

        version = __version__
    out = copy.deepcopy(dict(d))
    if isinstance(version, str) and _SDK_VERSION_RE.match(version.strip()):
        out["sdk_version"] = version.strip()
    return out


def config_from_dict(d: dict[str, Any]) -> SdkConfig:
    """Validate ``d`` and return an ``SdkConfig`` with defaults applied.

    Raises ``ValueError`` listing every problem when ``d`` is invalid.
    """
    errors = validate_config(d)
    if errors:
        raise ValueError("invalid sdk config:\n  " + "\n  ".join(errors))
    known = {f.name for f in fields(SdkConfig)}
    kwargs: dict[str, Any] = {
        k: (copy.deepcopy(v) if isinstance(v, (dict, list)) else v) for k, v in d.items() if k in known
    }
    return SdkConfig(**kwargs)


def load_config(path: str | Path) -> SdkConfig:
    """Read ``sdk_config.json`` (or a ``.yml`` / ``.yaml`` file) and validate it."""
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() in {".yml", ".yaml"}:
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    return config_from_dict(data)


def _as_config(cfg: SdkConfig | dict[str, Any]) -> SdkConfig:
    return cfg if isinstance(cfg, SdkConfig) else config_from_dict(cfg)


def _err(e: Exception) -> str:
    msg = str(e).strip() or type(e).__name__
    return msg.splitlines()[0]


def check_access(cfg: SdkConfig | dict[str, Any], ws: Any) -> list[str]:
    """Run the L200-A input checks against Unity Catalog. Never raises.

    Each check calls the matching ``get`` (``ws.catalogs.get``,
    ``ws.schemas.get``, ``ws.tables.get``) or, for volume directories,
    ``ws.files.list_directory_contents``. A failed call (not found, no
    permission) becomes one problem string. Existence and readability are
    checked; fine-grained privileges (``CREATE SCHEMA``) are not.
    """
    try:
        c = _as_config(cfg)
    except Exception as e:  # invalid config: report it, do not raise
        return [f"config: {_err(e)}"]

    problems: list[str] = []

    def probe(label: str, fn, *args, **kwargs) -> None:
        try:
            result = fn(*args, **kwargs)
            if result is not None and not isinstance(result, (dict, str)) and hasattr(result, "__iter__"):
                next(iter(result), None)  # force lazy iterators to make the call
        except Exception as e:
            problems.append(f"{label}: not found or not accessible ({_err(e)})")

    try:
        for name in c.source_catalogs:
            probe(f"source catalog '{name}'", ws.catalogs.get, name)
        for name in c.source_schemas:
            probe(f"source schema '{name}'", ws.schemas.get, name)
        for name in c.source_tables:
            probe(f"source table '{name}'", ws.tables.get, name)
        probe(f"target catalog '{c.target_catalog}'", ws.catalogs.get, c.target_catalog)
        if c.source_catalog_for_reads:
            probe(
                f"source_catalog_for_reads '{c.source_catalog_for_reads}'",
                ws.catalogs.get,
                c.source_catalog_for_reads,
            )
        for kind, paths in (
            ("supplemental volume dir", c.supplemental_volume_dirs),
            ("dashboard input", c.dashboard_inputs),
        ):
            for path in paths:
                if not path.startswith("/Volumes/"):
                    problems.append(f"{kind} '{path}': must be a /Volumes/ path")
                    continue
                if kind == "dashboard input" and not path.endswith("/"):
                    # a dashboard input may be a single file: check its directory
                    parent = path.rsplit("/", 1)[0]
                    probe(f"{kind} '{path}'", ws.files.list_directory_contents, parent)
                else:
                    probe(f"{kind} '{path}'", ws.files.list_directory_contents, path)
    except Exception as e:  # defensive: a broken client must not raise
        problems.append(f"check_access: unexpected error ({_err(e)})")
    return problems


def _table_full_name(t: Any) -> str:
    full = getattr(t, "full_name", None)
    if full:
        return full
    return f"{t.catalog_name}.{t.schema_name}.{t.name}"


def _schema_name(s: Any) -> str:
    name = getattr(s, "name", None)
    if name:
        return name
    return _split_name(s.full_name)[-1]


def expand_tables(cfg: SdkConfig | dict[str, Any], ws: Any) -> list[str]:
    """Resolve all source inputs to sorted, unique 3-part table names.

    ``source_tables`` are taken as given; each ``source_schemas`` entry is listed
    with ``ws.tables.list``; each ``source_catalogs`` entry is listed with
    ``ws.schemas.list`` (skipping ``information_schema``) and then
    ``ws.tables.list``. API errors propagate; run ``check_access`` first.
    """
    c = _as_config(cfg)
    names: set[str] = {".".join(_split_name(t)) for t in c.source_tables}

    def add_schema(catalog: str, schema: str) -> None:
        for t in ws.tables.list(catalog_name=catalog, schema_name=schema):
            names.add(_table_full_name(t))

    for full in c.source_schemas:
        catalog, schema = _split_name(full)
        add_schema(catalog, schema)
    for catalog in c.source_catalogs:
        for s in ws.schemas.list(catalog_name=catalog):
            schema = _schema_name(s)
            if schema in _SYSTEM_SCHEMAS:
                continue
            add_schema(catalog, schema)
    return sorted(names)
