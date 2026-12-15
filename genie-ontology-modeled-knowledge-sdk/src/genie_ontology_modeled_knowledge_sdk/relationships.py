"""Relationship model between metric views (B19): load, validate, render.

One relationship file per domain, ``relationships/<domain>.yml`` next to the
metric view YAMLs (D2), is the single source of truth for both rendered outputs
(D3): the idempotent UC SQL (``ALTER VIEW ... DROP CONSTRAINT IF EXISTS`` then
``ADD CONSTRAINT ... RELATIONSHIP TO``, Beta) and the dashboard relationship
model (``relationshipGraphs`` entry of a ``.lvdash.json``, GA). Never edit the
rendered outputs by hand; regenerate them from the file.

File format::

    version: 1
    domain: tpch_supply_chain
    relationships:
      - name: profit_to_orders_by_order_year      # unique per schema
        from: mv_tpch_supply_chain_profit          # source metric view
        to: mv_tpch_supply_chain_orders            # target metric view
        from_subdomain: procurement
        to_subdomain: sales
        cardinality: many_to_many                  # many_to_one | one_to_many | one_to_one | many_to_many
        on: mv_tpch_supply_chain_profit.`Order Year` = mv_tpch_supply_chain_orders.`Order Year`
        # or: using: [Order Year]                  # 1-20 fields present in both views
        source: eda                                # provenance: eda | bi_import | owner (default eda)
        evidence: "query or profile reference"     # optional
        orphan_rate: 0.0                           # optional, from EDA
        query_time_join: true                      # optional, default true
        comment: "..."                             # optional

Rules (``validate``): names are SQL identifiers and unique in the file (the
file covers the domain's schema); ``from`` and ``to`` are metric views of the
domain and the subdomains match the manifest; exactly one of ``on`` /
``using``; ``on`` is at most 1,024 characters, has no measures, aggregates,
windows, generators or non-deterministic functions, and references only fields
of the two views qualified by view name; ``using`` has 1-20 fields present in
both views; ``cardinality`` is one of the enum; a relationship is refused for
query-time joins (``query_time_join`` true, the default) when either view has
``one_to_many`` YAML joins.

B17 verdict (C11): ``CREATE OR REPLACE VIEW`` deletes the relationships of a
replaced source and hides those of a replaced target, so ``render_sql`` always
renders every relationship of the domain as drop-then-add, to be applied after
every registration run.

CLI::

    python -m genie_ontology_modeled_knowledge_sdk.relationships validate <file> --metric-views <dir>
    python -m genie_ontology_modeled_knowledge_sdk.relationships render-sql <file> --catalog C --schema S
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import yaml

from . import mv_yaml

__all__ = [
    "CARDINALITIES",
    "SOURCES",
    "MAX_ON_LENGTH",
    "MAX_USING_COLUMNS",
    "Relationship",
    "RelationshipSet",
    "MetricViewInfo",
    "load",
    "load_text",
    "parse",
    "load_metric_views",
    "validate",
    "merge_candidates",
    "render_sql",
    "render_dashboard_model",
    "dashboard_field_alias",
    "main",
]

CARDINALITIES = ("many_to_one", "one_to_many", "one_to_one", "many_to_many")
#: Provenance markers. ``bi_import`` marks candidates from a native BI import seed (B31, D9).
SOURCES = ("eda", "bi_import", "owner")
MAX_ON_LENGTH = 1024
MAX_USING_COLUMNS = 20
FILE_VERSIONS = (1,)

_ENTRY_KEYS = {
    "name",
    "from",
    "to",
    "from_subdomain",
    "to_subdomain",
    "cardinality",
    "on",
    "using",
    "source",
    "evidence",
    "orphan_rate",
    "query_time_join",
    "comment",
}
_TOP_KEYS = {"version", "domain", "relationships"}

_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# Plain or backtick-quoted identifier for catalog / schema values spliced into SQL.
_SAFE_IDENT_RE = re.compile(r"^(?:[A-Za-z_][A-Za-z0-9_]*|`[^`]+`)$")
_AGG_FUNCS = (
    "measure",
    "sum",
    "count",
    "count_if",
    "avg",
    "mean",
    "min",
    "max",
    "median",
    "stddev",
    "stddev_pop",
    "stddev_samp",
    "variance",
    "var_pop",
    "var_samp",
    "percentile",
    "percentile_approx",
    "approx_count_distinct",
    "collect_list",
    "collect_set",
    "first",
    "last",
    "any_value",
    "array_agg",
    "bool_and",
    "bool_or",
    "every",
    "some",
)
_GENERATOR_FUNCS = ("explode", "explode_outer", "posexplode", "posexplode_outer", "inline", "inline_outer", "stack")
_NONDETERMINISTIC_FUNCS = ("rand", "random", "randn", "uuid", "now", "current_timestamp", "current_date", "shuffle")
_FORBIDDEN_CALL_RE = re.compile(
    r"\b(" + "|".join(_AGG_FUNCS + _GENERATOR_FUNCS + _NONDETERMINISTIC_FUNCS) + r")\s*\(",
    re.IGNORECASE,
)
_WINDOW_RE = re.compile(r"\bover\s*\(", re.IGNORECASE)
# view.`Field Name` or view.field (view may be backtick-quoted)
_QUALIFIED_REF_RE = re.compile(r"(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*\.\s*(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)")
_SINGLE_EQ_RE = re.compile(
    r"^\s*(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*\.\s*(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*=\s*"
    r"(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*\.\s*(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*$"
)
_STRING_LITERAL_RE = re.compile(r"'(?:[^'\\]|\\.)*'")

_UC_CARDINALITY = {
    "many_to_one": "MANY TO ONE",
    "one_to_many": "ONE TO MANY",
    "one_to_one": "ONE TO ONE",
    "many_to_many": "MANY TO MANY",
}
_DASHBOARD_CARDINALITY = {
    "many_to_one": "CARDINALITY_MANY_TO_ONE",
    "one_to_many": "CARDINALITY_ONE_TO_MANY",
}


# --------------------------------------------------------------------------- model


@dataclass(frozen=True)
class Relationship:
    """One named, directional relationship between two metric views of a domain."""

    name: str
    from_view: str
    to_view: str
    cardinality: str
    on: str | None = None
    using: tuple[str, ...] = ()
    from_subdomain: str | None = None
    to_subdomain: str | None = None
    source: str = "eda"
    evidence: str | None = None
    orphan_rate: float | None = None
    query_time_join: bool = True
    comment: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """File representation (keys in file order, unset optional keys omitted)."""
        d: dict[str, Any] = {"name": self.name, "from": self.from_view, "to": self.to_view}
        if self.from_subdomain is not None:
            d["from_subdomain"] = self.from_subdomain
        if self.to_subdomain is not None:
            d["to_subdomain"] = self.to_subdomain
        d["cardinality"] = self.cardinality
        if self.on is not None:
            d["on"] = self.on
        if self.using:
            d["using"] = list(self.using)
        d["source"] = self.source
        for key in ("evidence", "orphan_rate", "comment"):
            value = getattr(self, key)
            if value is not None:
                d[key] = value
        if not self.query_time_join:
            d["query_time_join"] = False
        return d


@dataclass(frozen=True)
class RelationshipSet:
    """Parsed relationship file. ``problems`` holds structural errors found while parsing."""

    domain: str
    relationships: tuple[Relationship, ...] = ()
    version: int = 1
    path: str | None = None
    problems: tuple[str, ...] = field(default=(), compare=False)

    @property
    def names(self) -> list[str]:
        return [r.name for r in self.relationships]

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "domain": self.domain,
            "relationships": [r.to_dict() for r in self.relationships],
        }

    def dump(self) -> str:
        """YAML text of the file (deterministic key order)."""
        return yaml.safe_dump(self.to_dict(), sort_keys=False, allow_unicode=True, width=1000)


@dataclass(frozen=True)
class MetricViewInfo:
    """What the validator needs to know about one metric view of the domain."""

    name: str
    subdomain: str | None = None
    fields: frozenset[str] = frozenset()
    measures: frozenset[str] = frozenset()
    has_one_to_many: bool = False


# --------------------------------------------------------------------------- load


def _parse_entry(raw: Any, idx: int, problems: list[str]) -> Relationship | None:
    where = f"relationships[{idx}]"
    if not isinstance(raw, Mapping):
        problems.append(f"{where}: must be a mapping")
        return None
    # YAML 1.1 (PyYAML) reads a bare ``on:`` key as the boolean True; map it back.
    raw = {("on" if k is True else k): v for k, v in raw.items()}
    unknown = sorted(str(k) for k in set(raw) - _ENTRY_KEYS)
    if unknown:
        problems.append(f"{where}: unknown keys {unknown}")
    for key in ("name", "from", "to", "cardinality"):
        if not isinstance(raw.get(key), str) or not raw.get(key, "").strip():
            problems.append(f"{where}: '{key}' is required and must be a non-empty string")
    if any(not isinstance(raw.get(k), str) for k in ("name", "from", "to", "cardinality")):
        return None
    using_raw = raw.get("using")
    using: tuple[str, ...] = ()
    if using_raw is not None:
        if isinstance(using_raw, str):
            using = (using_raw,)
        elif isinstance(using_raw, list) and all(isinstance(u, str) for u in using_raw):
            using = tuple(using_raw)
        else:
            problems.append(f"{where}: 'using' must be a list of field names")
    on = raw.get("on")
    if on is not None and not isinstance(on, str):
        problems.append(f"{where}: 'on' must be a string")
        on = None
    qtj = raw.get("query_time_join", True)
    if not isinstance(qtj, bool):
        problems.append(f"{where}: 'query_time_join' must be true or false")
        qtj = True
    orphan = raw.get("orphan_rate")
    if orphan is not None and (isinstance(orphan, bool) or not isinstance(orphan, int | float)):
        problems.append(f"{where}: 'orphan_rate' must be a number")
        orphan = None
    opt_str: dict[str, str | None] = {}
    for key in ("from_subdomain", "to_subdomain", "evidence", "comment"):
        value = raw.get(key)
        if value is not None and not isinstance(value, str):
            problems.append(f"{where}: '{key}' must be a string")
            value = None
        opt_str[key] = value
    source = raw.get("source", "eda")
    if not isinstance(source, str):
        problems.append(f"{where}: 'source' must be a string")
        source = "eda"
    return Relationship(
        name=raw["name"].strip(),
        from_view=raw["from"].strip(),
        to_view=raw["to"].strip(),
        cardinality=raw["cardinality"].strip(),
        on=on.strip() if isinstance(on, str) else None,
        using=using,
        from_subdomain=opt_str["from_subdomain"],
        to_subdomain=opt_str["to_subdomain"],
        source=source,
        evidence=opt_str["evidence"],
        orphan_rate=float(orphan) if orphan is not None else None,
        query_time_join=qtj,
        comment=opt_str["comment"],
    )


def parse(doc: Any, *, path: str | None = None) -> RelationshipSet:
    """Build a ``RelationshipSet`` from a parsed YAML document; structural errors go to ``problems``."""
    problems: list[str] = []
    if not isinstance(doc, Mapping):
        return RelationshipSet(domain="", path=path, problems=("relationship file must be a mapping",))
    unknown = sorted(set(doc) - _TOP_KEYS)
    if unknown:
        problems.append(f"unknown top-level keys {unknown}")
    version = doc.get("version", 1)
    if version not in FILE_VERSIONS:
        problems.append(f"version must be one of {list(FILE_VERSIONS)}, got {version!r}")
        version = 1
    domain = doc.get("domain")
    if not isinstance(domain, str) or not domain.strip():
        problems.append("'domain' is required and must be a non-empty string")
        domain = ""
    raw_list = doc.get("relationships", [])
    if raw_list is None:
        raw_list = []
    if not isinstance(raw_list, list):
        problems.append("'relationships' must be a list")
        raw_list = []
    rels = [r for i, raw in enumerate(raw_list) if (r := _parse_entry(raw, i, problems)) is not None]
    return RelationshipSet(
        domain=domain.strip(), relationships=tuple(rels), version=int(version), path=path, problems=tuple(problems)
    )


def load_text(text: str, *, path: str | None = None) -> RelationshipSet:
    """Parse relationship YAML text."""
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return RelationshipSet(domain="", path=path, problems=(f"invalid YAML: {exc}",))
    return parse(doc if doc is not None else {}, path=path)


def load(path: str | Path) -> RelationshipSet:
    """Load ``relationships/<domain>.yml``."""
    p = Path(path)
    return load_text(p.read_text(encoding="utf-8"), path=str(p))


def _mv_info(name: str, doc: Mapping, subdomain: str | None) -> MetricViewInfo:
    fields: set[str] = set()
    for key in ("dimensions", "fields"):
        for col in doc.get(key) or []:
            if isinstance(col, Mapping) and isinstance(col.get("name"), str):
                fields.add(col["name"])
    measures = {
        m["name"] for m in doc.get("measures") or [] if isinstance(m, Mapping) and isinstance(m.get("name"), str)
    }

    def _has_otm(joins: Any) -> bool:
        for j in joins or []:
            if isinstance(j, Mapping) and (j.get("cardinality") == "one_to_many" or _has_otm(j.get("joins"))):
                return True
        return False

    return MetricViewInfo(
        name=name,
        subdomain=subdomain,
        fields=frozenset(fields),
        measures=frozenset(measures),
        has_one_to_many=_has_otm(doc.get("joins")),
    )


def load_metric_views(metric_views_dir: str | Path) -> dict[str, MetricViewInfo]:
    """Read the domain's metric views from a ``metric_views/`` folder.

    Uses ``manifest.json`` (name, ``yaml_path`` relative to the bundle root, subdomain)
    when present, otherwise every YAML under the folder (name = file stem).
    """
    root = Path(metric_views_dir)
    out: dict[str, MetricViewInfo] = {}
    manifest_path = root / "manifest.json"
    if manifest_path.is_file():
        entries = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in entries:
            rel = Path(entry["yaml_path"])
            # yaml_path is relative to the bundle root (metric_views/<domain>/<mv>.yml)
            candidates = [root.parent / rel, root / rel]
            if len(rel.parts) > 1:
                candidates.append(root / Path(*rel.parts[1:]))
            yml = next((c for c in candidates if c.is_file()), None)
            if yml is None:
                raise FileNotFoundError(f"manifest entry {entry['name']}: {rel} not found under {root}")
            out[entry["name"]] = _mv_info(entry["name"], mv_yaml.load_mv(yml), entry.get("subdomain"))
        return out
    for yml in mv_yaml.iter_mv_files(root):
        out[yml.stem] = _mv_info(yml.stem, mv_yaml.load_mv(yml), None)
    return out


# --------------------------------------------------------------------------- validate


def _unquote(ident: str) -> str:
    ident = ident.strip()
    return ident[1:-1] if ident.startswith("`") and ident.endswith("`") else ident


def _validate_on(rel: Relationship, mvs: Mapping[str, MetricViewInfo], where: str) -> list[str]:
    errors: list[str] = []
    on = rel.on or ""
    if not on:
        return [f"{where}: 'on' is empty"]
    if len(on) > MAX_ON_LENGTH:
        errors.append(f"{where}: 'on' is {len(on)} characters, more than {MAX_ON_LENGTH}")
    scrubbed = _STRING_LITERAL_RE.sub("''", on)
    call = _FORBIDDEN_CALL_RE.search(scrubbed)
    if call:
        errors.append(
            f"{where}: 'on' must not use measures, aggregates, generators or non-deterministic functions "
            f"(found {call.group(1)}(...))"
        )
    if _WINDOW_RE.search(scrubbed):
        errors.append(f"{where}: 'on' must not use window functions (OVER)")
    refs = _QUALIFIED_REF_RE.findall(scrubbed)
    if not refs:
        errors.append(
            f"{where}: 'on' must reference fields qualified by the view names {rel.from_view!r} and {rel.to_view!r}"
        )
    for view_raw, col_raw in refs:
        view, col = _unquote(view_raw), _unquote(col_raw)
        if view not in (rel.from_view, rel.to_view):
            errors.append(f"{where}: 'on' references {view!r}, which is neither {rel.from_view!r} nor {rel.to_view!r}")
            continue
        info = mvs.get(view)
        if info is None:
            continue  # reported as a missing view
        if col in info.measures:
            errors.append(f"{where}: 'on' references measure {view}.{col!r}; join on fields only")
        elif info.fields and col not in info.fields:
            errors.append(f"{where}: 'on' references {view}.{col!r}, which is not a field of {view}")
    return errors


def _validate_using(rel: Relationship, mvs: Mapping[str, MetricViewInfo], where: str) -> list[str]:
    errors: list[str] = []
    if not 1 <= len(rel.using) <= MAX_USING_COLUMNS:
        errors.append(f"{where}: 'using' must list 1-{MAX_USING_COLUMNS} fields, got {len(rel.using)}")
    if len(set(rel.using)) != len(rel.using):
        errors.append(f"{where}: 'using' lists a field twice")
    for col in rel.using:
        for view in (rel.from_view, rel.to_view):
            info = mvs.get(view)
            if info is None:
                continue
            if col in info.measures:
                errors.append(f"{where}: 'using' field {col!r} is a measure of {view}; join on fields only")
            elif col not in info.fields:
                errors.append(f"{where}: 'using' field {col!r} is not a field of {view}")
    return errors


def _validate_one(rel: Relationship, mvs: Mapping[str, MetricViewInfo], where: str) -> list[str]:
    errors: list[str] = []
    if not _NAME_RE.match(rel.name):
        errors.append(f"{where}: name {rel.name!r} must be a SQL identifier (letters, digits, underscore)")
    if rel.cardinality not in CARDINALITIES:
        errors.append(f"{where}: cardinality {rel.cardinality!r} must be one of {list(CARDINALITIES)}")
    if rel.source not in SOURCES:
        errors.append(f"{where}: source {rel.source!r} must be one of {list(SOURCES)}")
    if rel.orphan_rate is not None and not 0.0 <= rel.orphan_rate <= 1.0:
        errors.append(f"{where}: orphan_rate must be between 0 and 1")
    if rel.from_view == rel.to_view:
        errors.append(f"{where}: self-relationships need an alias and are not supported")
    for role, view, sub in (("from", rel.from_view, rel.from_subdomain), ("to", rel.to_view, rel.to_subdomain)):
        info = mvs.get(view)
        if info is None:
            errors.append(f"{where}: '{role}' metric view {view!r} is not a metric view of the domain")
            continue
        if sub is None:
            errors.append(f"{where}: '{role}_subdomain' is required (D2)")
        elif info.subdomain is not None and sub != info.subdomain:
            errors.append(f"{where}: '{role}_subdomain' is {sub!r} but {view} is in subdomain {info.subdomain!r}")
        if rel.query_time_join and info.has_one_to_many:
            errors.append(
                f"{where}: {view} has one_to_many YAML joins, so it cannot take part in query-time joins; "
                "pre-aggregate it or set query_time_join: false"
            )
    has_on, has_using = rel.on is not None, bool(rel.using)
    if has_on == has_using:
        errors.append(f"{where}: exactly one of 'on' or 'using' is required")
    elif has_on:
        errors.extend(_validate_on(rel, mvs, where))
    else:
        errors.extend(_validate_using(rel, mvs, where))
    return errors


def validate(rs: RelationshipSet, metric_views: Mapping[str, MetricViewInfo] | Iterable[MetricViewInfo]) -> list[str]:
    """Validate a relationship set against the domain's metric views. Returns error messages (empty = valid)."""
    mvs = metric_views if isinstance(metric_views, Mapping) else {m.name: m for m in metric_views}
    errors = list(rs.problems)
    seen: dict[str, int] = {}
    for idx, rel in enumerate(rs.relationships):
        where = f"relationships[{idx}] {rel.name!r}"
        if rel.name.lower() in seen:
            first = seen[rel.name.lower()]
            errors.append(f"{where}: duplicate name (also relationships[{first}]); names are unique per schema")
        else:
            seen[rel.name.lower()] = idx
        errors.extend(_validate_one(rel, mvs, where))
    return errors


def merge_candidates(
    rs: RelationshipSet,
    candidates: Iterable[Mapping[str, Any]],
    metric_views: Mapping[str, MetricViewInfo] | Iterable[MetricViewInfo],
    *,
    source: str = "bi_import",
) -> tuple[RelationshipSet, list[str]]:
    """Add candidate relationships (for example from a BI import seed, B31) that pass the same validation.

    Each accepted candidate keeps the ``source`` marker (default ``bi_import``). Rejected candidates are
    returned as messages and are not added. A candidate whose name already exists is rejected.
    """
    mvs = metric_views if isinstance(metric_views, Mapping) else {m.name: m for m in metric_views}
    accepted = list(rs.relationships)
    messages: list[str] = []
    for idx, raw in enumerate(candidates):
        problems: list[str] = []
        rel = _parse_entry({**raw, "source": source}, idx, problems)
        if rel is None or problems:
            messages.extend(f"candidate {idx}: {p}" for p in problems or ["not a valid entry"])
            continue
        trial = replace(rs, relationships=(*accepted, rel), problems=())
        errs = [e for e in validate(trial, mvs) if e.startswith(f"relationships[{len(accepted)}]")]
        if errs:
            messages.extend(f"candidate {idx} {rel.name!r} rejected: {e}" for e in errs)
            continue
        accepted.append(rel)
    return replace(rs, relationships=tuple(accepted)), messages


# --------------------------------------------------------------------------- render


def _quote(ident: str) -> str:
    ident = ident.strip()
    if ident.startswith("`") and ident.endswith("`"):
        return ident
    return f"`{ident}`"


def _safe(value: str, what: str) -> str:
    if not isinstance(value, str) or not _SAFE_IDENT_RE.match(value.strip()):
        raise ValueError(f"{what} {value!r} must be a plain or backtick-quoted identifier")
    return _quote(value)


def _sorted(rs: RelationshipSet) -> list[Relationship]:
    return sorted(rs.relationships, key=lambda r: r.name)


def render_sql(rs: RelationshipSet, catalog: str, schema: str) -> list[str]:
    """Idempotent UC statements for every relationship: ``DROP CONSTRAINT IF EXISTS`` then ``ADD``.

    Deterministic (sorted by name). Apply after every registration run (B17 C11). The caller must
    validate first; an invalid set raises ``ValueError``.
    """
    if rs.problems:
        raise ValueError(f"relationship file has errors: {list(rs.problems)}")
    cat, sch = _safe(catalog, "catalog"), _safe(schema, "schema")
    statements: list[str] = []
    for rel in _sorted(rs):
        if not _NAME_RE.match(rel.name) or rel.cardinality not in _UC_CARDINALITY:
            raise ValueError(f"relationship {rel.name!r} is invalid; run validate() first")
        src = f"{cat}.{sch}.{_safe(rel.from_view, 'view')}"
        tgt = f"{cat}.{sch}.{_safe(rel.to_view, 'view')}"
        if rel.using:
            condition = "USING (" + ", ".join(_quote(c) for c in rel.using) + ")"
        elif rel.on:
            condition = f"ON {rel.on}"
        else:
            raise ValueError(f"relationship {rel.name!r} has neither on nor using; run validate() first")
        statements.append(f"ALTER VIEW {src} DROP CONSTRAINT IF EXISTS {rel.name}")
        statements.append(
            f"ALTER VIEW {src} ADD CONSTRAINT {rel.name} {_UC_CARDINALITY[rel.cardinality]} "
            f"RELATIONSHIP TO {tgt} {condition}"
        )
    return statements


def dashboard_field_alias(field_name: str) -> str:
    """Default dataset column alias for a metric view field: ``Order Year`` -> ``order_year``."""
    alias = re.sub(r"[^0-9A-Za-z]+", "_", field_name).strip("_").lower()
    return alias or "field"


def _equality_pairs(rel: Relationship) -> list[tuple[str, str]] | None:
    """``[(from_field, to_field)]`` for a single equality join, else ``None``."""
    if rel.using:
        return [(rel.using[0], rel.using[0])] if len(rel.using) == 1 else None
    m = _SINGLE_EQ_RE.match(rel.on or "")
    if not m:
        return None
    lv, lc, rv, rc = (_unquote(g) for g in m.groups())
    if lv == rel.from_view and rv == rel.to_view:
        return [(lc, rc)]
    if lv == rel.to_view and rv == rel.from_view:
        return [(rc, lc)]
    return None


def _dataset_spec(spec: str | Mapping[str, Any]) -> tuple[str, Mapping[str, str], frozenset[str] | None]:
    if isinstance(spec, str):
        return spec, {}, None
    grain = spec.get("grain")
    return str(spec["dataset"]), spec.get("fields") or {}, frozenset(grain) if grain is not None else None


def render_dashboard_model(rs: RelationshipSet, datasets: Mapping[str, str | Mapping[str, Any]]) -> dict[str, Any]:
    """Render the dashboard relationship model (one ``relationshipGraphs`` entry) from the file only (D3).

    ``datasets`` maps a metric view name to its dashboard dataset: either the dataset name, or
    ``{"dataset": name, "fields": {field: column_alias}, "grain": [fields the dataset groups by]}``.
    Column aliases default to ``dashboard_field_alias(field)``.

    Dashboards support many-to-one and one-to-many single equality joins only (B22). A
    ``many_to_many`` relationship is rendered when one side's dataset is grouped exactly by its join
    field (that side then has one row per key): ``MANY_TO_ONE`` toward it. Every other relationship
    is skipped and reported.

    Returns ``{"graph": {"sources": [...], "relationships": [...]}, "skipped": [{"name", "reason"}]}``;
    ``graph`` is the ``relationshipGraphs`` entry as the ``.lvdash.json`` stores it. Deterministic.
    """
    if rs.problems:
        raise ValueError(f"relationship file has errors: {list(rs.problems)}")
    resolved = {mv: _dataset_spec(spec) for mv, spec in datasets.items()}
    rels_out: list[dict[str, str]] = []
    skipped: list[dict[str, str]] = []
    used: dict[str, str] = {}  # node name -> dataset name

    def node(mv: str) -> str:
        name = mv
        used[name] = resolved[mv][0]
        return name

    for rel in _sorted(rs):
        missing = [v for v in (rel.from_view, rel.to_view) if v not in resolved]
        if missing:
            skipped.append({"name": rel.name, "reason": f"no dashboard dataset for {', '.join(missing)}"})
            continue
        pairs = _equality_pairs(rel)
        if pairs is None:
            skipped.append({"name": rel.name, "reason": "dashboards support single equality joins only"})
            continue
        (from_field, to_field) = pairs[0]
        _, from_fields, from_grain = resolved[rel.from_view]
        _, to_fields, to_grain = resolved[rel.to_view]
        frm, to = rel.from_view, rel.to_view
        cardinality = _DASHBOARD_CARDINALITY.get(rel.cardinality)
        if cardinality is None and rel.cardinality == "many_to_many":
            if to_grain == frozenset({to_field}):
                cardinality = _DASHBOARD_CARDINALITY["many_to_one"]
            elif from_grain == frozenset({from_field}):
                cardinality = _DASHBOARD_CARDINALITY["one_to_many"]
        if cardinality is None:
            skipped.append(
                {
                    "name": rel.name,
                    "reason": f"cardinality {rel.cardinality} is not supported by dashboards at this dataset grain",
                }
            )
            continue
        from_alias = from_fields.get(from_field) or dashboard_field_alias(from_field)
        to_alias = to_fields.get(to_field) or dashboard_field_alias(to_field)
        rels_out.append(
            {
                "name": rel.name,
                "from": node(frm),
                "to": node(to),
                "on": f"`{frm}`.`{from_alias}` = `{to}`.`{to_alias}`",
                "cardinality": cardinality,
            }
        )
    sources = [{"name": n, "datasetName": used[n]} for n in sorted(used)]
    return {"graph": {"sources": sources, "relationships": rels_out}, "skipped": skipped}


# --------------------------------------------------------------------------- CLI


def _cmd_validate(args: argparse.Namespace) -> int:
    rs = load(args.file)
    errors = validate(rs, load_metric_views(args.metric_views))
    for e in errors:
        print(f"ERROR {e}")
    print(f"{args.file}: {len(rs.relationships)} relationships, {len(errors)} errors")
    return 1 if errors else 0


def _cmd_render_sql(args: argparse.Namespace) -> int:
    rs = load(args.file)
    if args.metric_views:
        errors = validate(rs, load_metric_views(args.metric_views))
        if errors:
            for e in errors:
                print(f"ERROR {e}", file=sys.stderr)
            return 1
    for stmt in render_sql(rs, args.catalog, args.schema):
        print(stmt + ";")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="genie_ontology_modeled_knowledge_sdk.relationships")
    sub = parser.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="validate a relationship file against a metric_views folder")
    v.add_argument("file")
    v.add_argument("--metric-views", required=True)
    v.set_defaults(func=_cmd_validate)
    r = sub.add_parser("render-sql", help="print the idempotent ALTER VIEW statements")
    r.add_argument("file")
    r.add_argument("--catalog", required=True)
    r.add_argument("--schema", required=True)
    r.add_argument("--metric-views")
    r.set_defaults(func=_cmd_render_sql)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
