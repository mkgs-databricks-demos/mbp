"""Companion AI/BI dashboard generation (B20): one ``.lvdash.json`` per domain over SDK metric views.

The companion dashboard is a governed consumer surface next to the Genie Agents. It is generated,
never hand-edited, from three inputs:

* the domain's metric views (``ontology-metric-views/metric_views/manifest.json`` + YAMLs);
* the domain relationship file (``relationships/<domain>.yml``, B19), rendered through
  ``relationships.render_dashboard_model`` so dashboard relationships and UC relationships come
  from the same file (D3);
* optionally the native BI import seed (``docs/context/bi_import/seed.yml``, B31 / D9): its tiles
  give layout hints (page, title, widget type, position). Datasets are always regenerated over SDK
  metric views; the seed's own metric views are never read.

Rules (``validate_dashboard``):

* exactly one file per domain (D2), with datasets for every subdomain's metric views;
* SQL datasets read SDK metric views only, as ``${target_catalog}.${target_schema}.<view>``
  (default token style, rendered per target into ``.rendered/``) or as an unqualified ``<view>``
  (``style="unqualified"``, resolved at deploy by the bundle's ``dataset_catalog`` /
  ``dataset_schema``; B17 C16 / C17). A literal catalog or schema is an error (rule MV004 reused);
* every measure is wrapped in ``MEASURE()``; no other aggregate appears in a dataset query;
* metric view parameters are bound to dashboard dataset parameters (``mv(p => :p)``);
* no publish, run-as, data access, warehouse or companion Genie settings in the file (D5, D6);
* local metric views (D7) only with ``local_mv_mode = apply_extend``: each extends one SDK metric
  view (no new source, join or filter), is refused for a parameterized base view, and adds only
  ``dash_``-prefixed measures that collide with no UC measure of the domain.

Local metric views are rendered as ``local_<name>`` SQL datasets over their base view (the native
local metric view serialization is not verified; see the ``ontology-dashboard`` skill).

KPI tiles (B28): with ``kpi_tiles=True`` (default) the first page, ``Overview``, holds one counter
widget ``kpi_<view>`` per metric view (in name order) for its first measure not already shown by
an earlier counter (a view whose measures are all shown gets none). Each counter reads its own ungrouped
dataset ``ds_<view>_kpi`` (``SELECT MEASURE(m) AS a FROM view``), so a ratio measure is the
view's own total and never an aggregate of grouped rows. ``benchmark.kpi_tiles`` reads these
widgets; a benchmark question tagged ``tile:kpi_<view>`` checks each one (``kpi_agreement``).

CLI (console script ``gos-render-dashboards``)::

    gos-render-dashboards build --metric-views <dir> [--relationships <file>] [--seed <seed.yml>] --out <dir>
    gos-render-dashboards validate <file> [--metric-views <dir>] [--local-mv-mode M]
    gos-render-dashboards render <file-or-dir> --params <resolved_target.json | JSON text>

``render`` writes qualified copies into ``.rendered/`` next to the ``dashboards/`` folder.

Deploy (B21): the agents bundle (DAB 2) deploys the rendered file with one ``resources.dashboards``
entry per domain (``bundle_resource``); data access, run-as identity and grants are per-target
bundle variables, and a bundle deploy always publishes (D5). The semantic model
(``relationshipGraphs``) comes only from the relationship file (B22): ``relationship_mode``
``apply`` (default; B17 C16 verified that relationships survive deploy) writes it into the file,
``suggest`` leaves it out and ``write_semantic_model_notes`` writes it to ``docs/dashboards/``
with the Genie Code import step, ``off`` drops it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import mv_yaml, relationships
from .config import DEFAULT_LOCAL_MV_MODE, LOCAL_MV_MODES
from .relationships import RelationshipSet

__all__ = [
    "TOKEN_STYLE",
    "UNQUALIFIED_STYLE",
    "STYLES",
    "LOCAL_PREFIX",
    "DASH_PREFIX",
    "FORBIDDEN_SETTING_KEYS",
    "RELATIONSHIP_MODES",
    "DEFAULT_RELATIONSHIP_MODE",
    "SEMANTIC_MODEL_NOTES",
    "KPI_PAGE",
    "KPI_WIDGET_PREFIX",
    "KPI_DATASET_SUFFIX",
    "kpi_widget_name",
    "FileDimension",
    "FileMeasure",
    "FileParameter",
    "MetricViewSpec",
    "LocalMetricView",
    "BuildResult",
    "load_domain",
    "build",
    "build_dashboard",
    "validate_dashboard",
    "validate_local_metric_view",
    "dataset_queries",
    "render",
    "write",
    "write_local_mv_notes",
    "write_semantic_model_notes",
    "render_params",
    "bundle_resource",
    "SYNC_EXCLUDE",
    "main",
]

TOKEN_STYLE = "token"
UNQUALIFIED_STYLE = "unqualified"
STYLES = (TOKEN_STYLE, UNQUALIFIED_STYLE)
LOCAL_PREFIX = "local_"
DASH_PREFIX = "dash_"
TOKEN_PREFIX = "${target_catalog}.${target_schema}."
DEFAULT_MAX_MEASURES = 4
WIDGETS_PER_DATASET = 2
GRID_COLUMNS = 6
WIDGET_WIDTH = 3
WIDGET_HEIGHT = 6
WIDGET_TYPES = ("bar", "line")
KPI_PAGE = "kpi_overview"
KPI_WIDGET_PREFIX = "kpi_"
KPI_DATASET_SUFFIX = "_kpi"
COUNTER_WIDTH = 2
COUNTER_HEIGHT = 3
# Lakeview rejects widget names longer than 63 characters (0.2.1).
MAX_WIDGET_NAME = 63
_NAME_HASH_LEN = 8
LOCAL_MV_BACKLOG = "docs/recommendations/local_mv_backlog.md"
LOCAL_MV_PREVIEW = "docs/previews/local_metric_views.md"
# For sync.exclude in resources/dashboards.yml, not databricks.yml: the CLI resolves
# patterns relative to the declaring file. Add only once a dashboard file exists.
SYNC_EXCLUDE = "../**/*.lvdash.json"
# Semantic model handling (B22): apply = in the file (default), suggest = docs/dashboards/ only.
RELATIONSHIP_MODES = ("off", "suggest", "apply")
DEFAULT_RELATIONSHIP_MODE = "apply"
SEMANTIC_MODEL_NOTES = "docs/dashboards/{domain}_semantic_model.md"

#: Settings that belong to bundle variables per target (D5) or to the companion Genie (D6).
#: Compared after lower-casing and removing ``_`` / ``-``.
FORBIDDEN_SETTING_KEYS = frozenset(
    {
        "published",
        "publish",
        "embedcredentials",
        "runas",
        "runasuser",
        "runasserviceprincipal",
        "serviceprincipalname",
        "dataaccessmode",
        "warehouseid",
        "genie",
        "geniespace",
        "geniespaceid",
        "genieenabled",
        "enablegenie",
        "companiongenie",
        "linkedgeniespaceid",
    }
)
_TOP_KEYS = {"datasets", "pages", "relationshipGraphs", "uiSettings"}

_IDENT = r"(?:\$\{[A-Za-z_][A-Za-z0-9_]*\}|`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)"
_REF = rf"{_IDENT}(?:\s*\.\s*{_IDENT})*"
_FROM_REF_RE = re.compile(rf"\b(?:FROM|JOIN)\s+({_REF})(\s*\()?", re.IGNORECASE)
_PART_RE = re.compile(_IDENT)
_STRING_RE = re.compile(r"'(?:[^'\\]|\\.)*'")
_MEASURE_CALL_RE = re.compile(r"\bMEASURE\s*\(\s*(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*\)", re.IGNORECASE)
_AGG_RE = re.compile(
    r"\b(sum|count|count_if|avg|mean|min|max|median|stddev|stddev_pop|stddev_samp|variance|var_pop|"
    r"var_samp|percentile|percentile_approx|approx_count_distinct|collect_list|collect_set|any_value|"
    r"array_agg|bool_and|bool_or|first|last|measure)\s*\(",
    re.IGNORECASE,
)
_SELECT_RE = re.compile(r"^\s*SELECT\s+(.*?)\s+FROM\s", re.IGNORECASE | re.DOTALL)
_ALIAS_RE = re.compile(r"^(.*?)\s+AS\s+(`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)\s*$", re.IGNORECASE | re.DOTALL)
_FILTER_RE = re.compile(r"\b(WHERE|HAVING|QUALIFY|JOIN|UNION|INTERSECT|EXCEPT)\b", re.IGNORECASE)
_PARAM_REF_RE = re.compile(r"(?<![:\w]):([A-Za-z_][A-Za-z0-9_]*)")
_ADDITIVE_RE = re.compile(r"^\s*(SUM|COUNT)\s*\((?!\s*DISTINCT)", re.IGNORECASE)
_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PARAM_TYPES = {
    "string": "STRING",
    "int": "INTEGER",
    "integer": "INTEGER",
    "bigint": "INTEGER",
    "double": "DECIMAL",
    "decimal": "DECIMAL",
    "float": "DECIMAL",
    "date": "DATE",
    "timestamp": "DATETIME",
}


# --------------------------------------------------------------------------- model


@dataclass(frozen=True)
class FileDimension:
    name: str
    format_type: str | None = None


@dataclass(frozen=True)
class FileMeasure:
    name: str
    expr: str = ""

    @property
    def additive(self) -> bool:
        """``SUM(...)`` / ``COUNT(...)`` (not ``COUNT(DISTINCT ...)``): safe to re-sum in a widget."""
        return bool(_ADDITIVE_RE.match(self.expr))


@dataclass(frozen=True)
class FileParameter:
    name: str
    data_type: str = "STRING"
    default: str | None = None


@dataclass(frozen=True)
class MetricViewSpec:
    """What the dashboard generator needs to know about one SDK metric view."""

    name: str
    domain: str | None = None
    subdomain: str | None = None
    dimensions: tuple[FileDimension, ...] = ()
    measures: tuple[FileMeasure, ...] = ()
    parameters: tuple[FileParameter, ...] = ()

    @property
    def field_names(self) -> set[str]:
        return {d.name for d in self.dimensions}

    @property
    def measure_names(self) -> set[str]:
        return {m.name for m in self.measures}


@dataclass(frozen=True)
class LocalMetricView:
    """A dashboard-only extension of one SDK metric view (D7).

    ``fields`` are fields of the base view; ``measures`` maps a ``dash_``-prefixed name to an
    expression over ``MEASURE()`` of base measures. ``extra`` holds any other key from the spec
    (``source``, ``joins``, ``filter``, ...), which the validator rejects.
    """

    name: str
    base: str
    fields: tuple[str, ...] = ()
    measures: Mapping[str, str] = field(default_factory=dict)
    extra: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> LocalMetricView:
        known = {"name", "base", "fields", "measures"}
        return cls(
            name=str(d.get("name", "")),
            base=str(d.get("base", "")),
            fields=tuple(d.get("fields") or ()),
            measures=dict(d.get("measures") or {}),
            extra={k: v for k, v in d.items() if k not in known},
        )


@dataclass
class BuildResult:
    """``dashboard`` (the ``.lvdash.json`` dict), the domain, skipped relationships and local MV notes."""

    domain: str
    dashboard: dict[str, Any]
    skipped_relationships: list[dict[str, str]] = field(default_factory=list)
    local_metric_views: list[LocalMetricView] = field(default_factory=list)
    local_mv_mode: str = DEFAULT_LOCAL_MV_MODE
    seed_hints: dict[str, str] = field(default_factory=dict)
    # The rendered relationshipGraphs entry (None when nothing was rendered) and how it was used.
    relationship_mode: str = DEFAULT_RELATIONSHIP_MODE
    semantic_model: dict[str, Any] | None = None


# --------------------------------------------------------------------------- load


def _spec_from_doc(name: str, doc: Mapping[str, Any], domain: str | None, subdomain: str | None) -> MetricViewSpec:
    dims: list[FileDimension] = []
    for key in ("dimensions", "fields"):
        for col in doc.get(key) or []:
            if isinstance(col, Mapping) and isinstance(col.get("name"), str):
                fmt = col.get("format")
                ftype = fmt.get("type") if isinstance(fmt, Mapping) else None
                dims.append(FileDimension(col["name"], ftype if isinstance(ftype, str) else None))
    measures = tuple(
        FileMeasure(m["name"], str(m.get("expr") or ""))
        for m in doc.get("measures") or []
        if isinstance(m, Mapping) and isinstance(m.get("name"), str)
    )
    params: list[FileParameter] = []
    for p in doc.get("parameters") or []:
        if isinstance(p, Mapping) and isinstance(p.get("name"), str):
            ptype = _PARAM_TYPES.get(str(p.get("type") or "string").lower(), "STRING")
            default = p.get("default")
            params.append(FileParameter(p["name"], ptype, None if default is None else str(default)))
    return MetricViewSpec(name, domain, subdomain, tuple(dims), measures, tuple(params))


def load_domain(metric_views_dir: str | Path, domain: str | None = None) -> list[MetricViewSpec]:
    """Read the SDK metric views from a ``metric_views/`` folder (``manifest.json`` + YAMLs).

    ``yaml_path`` in the manifest is relative to the bundle root (the folder's parent). Without a
    manifest every YAML under the folder is read (name = file stem, no subdomain). ``domain``
    keeps only that domain's views.
    """
    root = Path(metric_views_dir)
    out: list[MetricViewSpec] = []
    manifest_path = root / "manifest.json"
    if manifest_path.is_file():
        for entry in json.loads(manifest_path.read_text(encoding="utf-8")):
            if domain is not None and entry.get("domain") not in (None, domain):
                continue
            rel = Path(entry["yaml_path"])
            candidates = [root.parent / rel, root / rel]
            if len(rel.parts) > 1:
                candidates.append(root / Path(*rel.parts[1:]))
            yml = next((c for c in candidates if c.is_file()), None)
            if yml is None:
                raise FileNotFoundError(f"manifest entry {entry['name']}: {rel} not found under {root}")
            out.append(_spec_from_doc(entry["name"], mv_yaml.load_mv(yml), entry.get("domain"), entry.get("subdomain")))
        return sorted(out, key=lambda s: s.name)
    for yml in mv_yaml.iter_mv_files(root):
        out.append(_spec_from_doc(yml.stem, mv_yaml.load_mv(yml), domain, None))
    return sorted(out, key=lambda s: s.name)


# --------------------------------------------------------------------------- helpers


def _q(ident: str) -> str:
    return f"`{ident}`"


def _unquote(ident: str) -> str:
    ident = ident.strip()
    return ident[1:-1] if ident.startswith("`") and ident.endswith("`") and len(ident) > 1 else ident


def _view_ref(name: str, style: str) -> str:
    return f"{TOKEN_PREFIX}{name}" if style == TOKEN_STYLE else name


def _dataset_name(mv: str) -> str:
    base = mv[3:] if mv.startswith("mv_") else mv
    return f"ds_{base}"


def _widget_name(name: str) -> str:
    """``name`` unchanged when it fits ``MAX_WIDGET_NAME``; else a stable truncation.

    The long form keeps a readable prefix and ends in ``_`` plus the first 8 hex digits of the
    full name's SHA-1, so two long names that share a prefix stay distinct and a rebuild gives
    the same name.
    """
    if len(name) <= MAX_WIDGET_NAME:
        return name
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:_NAME_HASH_LEN]
    return f"{name[: MAX_WIDGET_NAME - _NAME_HASH_LEN - 1].rstrip('_')}_{digest}"


def _title(text: str) -> str:
    return " ".join(w.capitalize() for w in re.split(r"[_\s]+", text) if w)


def _aliases(names: Iterable[str], taken: set[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for n in names:
        alias = relationships.dashboard_field_alias(n)
        base, i = alias, 2
        while alias in taken:
            alias, i = f"{base}_{i}", i + 1
        taken.add(alias)
        out[n] = alias
    return out


def _primary_dimension(spec: MetricViewSpec) -> str | None:
    for d in spec.dimensions:
        if d.name.lower().endswith("year"):
            return d.name
    for d in spec.dimensions:
        if d.format_type not in ("date", "timestamp", *mv_yaml.CONTINUOUS_FORMATS):
            return d.name
    return spec.dimensions[0].name if spec.dimensions else None


def _join_fields(rs: RelationshipSet | None) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """``(from_fields, to_fields)`` per metric view, from single-equality relationships."""
    from_fields: dict[str, list[str]] = {}
    to_fields: dict[str, list[str]] = {}
    if rs is None:
        return from_fields, to_fields
    for rel in sorted(rs.relationships, key=lambda r: r.name):
        pairs = relationships._equality_pairs(rel)
        if not pairs:
            continue
        f, t = pairs[0]
        from_fields.setdefault(rel.from_view, [])
        if f not in from_fields[rel.from_view]:
            from_fields[rel.from_view].append(f)
        target = to_fields.setdefault(rel.to_view, [])
        if t not in target:
            target.append(t)
    return from_fields, to_fields


def _grain(spec: MetricViewSpec, from_fields: Mapping[str, list[str]], to_fields: Mapping[str, list[str]]) -> list[str]:
    """Dataset dimensions: a relationship target is grouped exactly by its (first) join field."""
    fields = spec.field_names
    if spec.name in to_fields:
        first = next((f for f in to_fields[spec.name] if f in fields), None)
        if first:
            return [first]
    dims = [f for f in from_fields.get(spec.name, []) if f in fields]
    if dims:
        return dims
    primary = _primary_dimension(spec)
    return [primary] if primary else []


def _seed_layout(seed: Any, rename: Mapping[str, str], mv_names: set[str]) -> dict[str, Any]:
    """First seed widget per SDK metric view: ``{mv: SeedWidget}`` (layout hints only, D9)."""
    hints: dict[str, Any] = {}
    if seed is None:
        return hints
    for dash in getattr(seed, "dashboards", ()) or ():
        datasets = {d.name: d for d in dash.datasets}
        for widget in dash.widgets:
            for ds_name in widget.datasets:
                ds = datasets.get(ds_name)
                if ds is None or not ds.metric_view:
                    continue
                parts = [_unquote(p) for p in _PART_RE.findall(ds.metric_view)]
                seed_mv = parts[-1] if parts else ds.metric_view
                sdk = rename.get(ds.metric_view) or rename.get(seed_mv)
                if sdk is None and seed_mv in mv_names:
                    sdk = seed_mv
                if sdk in mv_names and sdk not in hints:
                    hints[sdk] = widget
    return hints


def _view_call(spec: MetricViewSpec, style: str) -> tuple[str, list[dict[str, Any]]]:
    """The FROM reference (parameters bound to ``:name``) and the dataset parameters."""
    ref = _view_ref(spec.name, style)
    params: list[dict[str, Any]] = []
    if spec.parameters:
        ref += "(" + ", ".join(f"{p.name} => :{p.name}" for p in spec.parameters) + ")"
        for p in spec.parameters:
            param: dict[str, Any] = {"displayName": _title(p.name), "keyword": p.name, "dataType": p.data_type}
            if p.default is not None:
                param["defaultSelection"] = {
                    "values": {"dataType": p.data_type, "values": [{"value": p.default}]},
                }
            params.append(param)
    return ref, params


def _dataset(spec: MetricViewSpec, dims: list[str], max_measures: int, style: str) -> tuple[dict[str, Any], dict]:
    taken: set[str] = set()
    dim_alias = _aliases(dims, taken)
    measures = list(spec.measures[:max_measures])
    measure_alias = _aliases([m.name for m in measures], taken)
    select = [f"{_q(d)} AS {dim_alias[d]}" for d in dims]
    select += [f"MEASURE({_q(m.name)}) AS {measure_alias[m.name]}" for m in measures]
    ref, params = _view_call(spec, style)
    lines = ["SELECT " + ", ".join(select) + "\n", f"FROM {ref}\n", "GROUP BY ALL"]
    ds: dict[str, Any] = {"name": _dataset_name(spec.name), "displayName": spec.name, "queryLines": lines}
    if params:
        ds["parameters"] = params
    meta = {"dims": dims, "dim_alias": dim_alias, "measures": measures, "measure_alias": measure_alias}
    return ds, meta


def kpi_widget_name(mv: str) -> str:
    """Counter widget name for a metric view (``kpi_<view without mv_>``); tag ``tile:<name>``."""
    return _widget_name(KPI_WIDGET_PREFIX + (mv[3:] if mv.startswith("mv_") else mv))


def _kpi_dataset(spec: MetricViewSpec, measure: str, style: str) -> tuple[dict[str, Any], str]:
    """Ungrouped dataset with one measure of the view (one row: the view's total)."""
    alias = relationships.dashboard_field_alias(measure)
    ref, params = _view_call(spec, style)
    ds: dict[str, Any] = {
        "name": _dataset_name(spec.name) + KPI_DATASET_SUFFIX,
        "displayName": f"{spec.name} ({measure})",
        "queryLines": [f"SELECT MEASURE({_q(measure)}) AS {alias}\n", f"FROM {ref}"],
    }
    if params:
        ds["parameters"] = params
    return ds, alias


def _counter_widget(name: str, dataset: str, alias: str, label: str) -> dict[str, Any]:
    return {
        "name": _widget_name(name),
        "queries": [
            {
                "name": "main",
                "query": {
                    "datasetName": dataset,
                    "fields": [{"name": alias, "expression": _q(alias)}],
                    "disaggregated": True,
                },
            }
        ],
        "spec": {
            "version": 2,
            "widgetType": "counter",
            "frame": {"title": label, "showTitle": True},
            "encodings": {"value": {"fieldName": alias, "displayName": label}},
            "data": {"queryName": "main"},
        },
    }


def _widget(name: str, dataset: str, x_alias: str, x_label: str, y_alias: str, y_label: str, title: str, wtype: str):
    y_field = f"sum({y_alias})"
    return {
        "name": _widget_name(name),
        "queries": [
            {
                "name": "main",
                "query": {
                    "datasetName": dataset,
                    "fields": [
                        {"name": x_alias, "expression": _q(x_alias)},
                        {"name": y_field, "expression": f"SUM({_q(y_alias)})"},
                    ],
                    "disaggregated": False,
                },
            }
        ],
        "spec": {
            "version": 3,
            "widgetType": wtype,
            "frame": {"title": title, "showTitle": True},
            "encodings": {
                "x": {"fieldName": x_alias, "displayName": x_label, "scale": {"type": "categorical"}},
                "y": {"fieldName": y_field, "displayName": y_label, "scale": {"type": "quantitative"}},
            },
            "data": {"queryName": "main"},
        },
    }


# --------------------------------------------------------------------------- local metric views


def validate_local_metric_view(
    lmv: LocalMetricView, specs: Mapping[str, MetricViewSpec], *, taken_measures: Iterable[str] = ()
) -> list[str]:
    """D7 rules for one local metric view spec (before rendering)."""
    where = f"local metric view {lmv.name!r}"
    errors: list[str] = []
    if not _NAME_RE.match(lmv.name or ""):
        errors.append(f"{where}: name must be an identifier")
    for key in sorted(lmv.extra):
        errors.append(f"{where}: '{key}' is not allowed; a local metric view adds no sources, joins or filters")
    base = specs.get(lmv.base)
    if base is None:
        errors.append(f"{where}: base {lmv.base!r} is not an SDK metric view of the domain")
        return errors
    if base.parameters:
        errors.append(f"{where}: base {lmv.base} has parameters; parameterized metric views cannot be extended")
    for f in lmv.fields:
        if f not in base.field_names:
            errors.append(f"{where}: field {f!r} is not a field of {lmv.base}")
    uc = {m.lower() for s in specs.values() for m in s.measure_names}
    uc |= {relationships.dashboard_field_alias(m) for s in specs.values() for m in s.measure_names}
    uc |= {t.lower() for t in taken_measures}
    if not lmv.measures:
        errors.append(f"{where}: needs at least one dash_ measure")
    for name, expr in lmv.measures.items():
        if not name.startswith(DASH_PREFIX) or not _NAME_RE.match(name):
            errors.append(f"{where}: measure {name!r} must be an identifier starting with {DASH_PREFIX!r}")
        if name.lower() in uc:
            errors.append(f"{where}: measure {name!r} collides with a UC measure of the domain")
        uc.add(name.lower())
        scrubbed = _STRING_RE.sub("''", expr)
        for m in _MEASURE_CALL_RE.findall(scrubbed):
            if _unquote(m) not in base.measure_names:
                errors.append(f"{where}: {name}: MEASURE({m}) is not a measure of {lmv.base}")
        rest = _AGG_RE.search(_MEASURE_CALL_RE.sub("0", scrubbed))
        if rest:
            errors.append(f"{where}: {name}: use MEASURE() of base measures only (found {rest.group(1)}(...))")
        if _FILTER_RE.search(scrubbed) or re.search(r"\bFROM\b", scrubbed, re.IGNORECASE):
            errors.append(f"{where}: {name}: expression must not read sources or filter rows")
    return errors


def _local_dataset(lmv: LocalMetricView, style: str) -> dict[str, Any]:
    taken: set[str] = set()
    alias = _aliases(lmv.fields, taken)
    select = [f"{_q(f)} AS {alias[f]}" for f in lmv.fields]
    select += [f"{expr} AS {name}" for name, expr in lmv.measures.items()]
    return {
        "name": f"{LOCAL_PREFIX}{lmv.name}",
        "displayName": f"{lmv.name} (local, extends {lmv.base})",
        "queryLines": ["SELECT " + ", ".join(select) + "\n", f"FROM {_view_ref(lmv.base, style)}\n", "GROUP BY ALL"],
    }


# --------------------------------------------------------------------------- build


def build(
    manifest: Sequence[MetricViewSpec] | str | Path,
    relationship_set: RelationshipSet | None = None,
    seed: Any = None,
    *,
    domain: str | None = None,
    seed_rename: Mapping[str, str] | None = None,
    local_mv_mode: str = DEFAULT_LOCAL_MV_MODE,
    local_metric_views: Iterable[LocalMetricView | Mapping[str, Any]] = (),
    style: str = TOKEN_STYLE,
    max_measures: int = DEFAULT_MAX_MEASURES,
    include_relationships: bool = True,
    relationship_mode: str | None = None,
    kpi_tiles: bool = True,
) -> BuildResult:
    """Build the domain's companion dashboard. See ``build_dashboard`` for the arguments.

    ``relationship_mode`` (``off`` | ``suggest`` | ``apply``) defaults to ``apply`` when
    ``include_relationships`` is true and ``off`` otherwise.
    """
    mode = relationship_mode or (DEFAULT_RELATIONSHIP_MODE if include_relationships else "off")
    if mode not in RELATIONSHIP_MODES:
        raise ValueError(f"relationship_mode must be one of {RELATIONSHIP_MODES}, got {mode!r}")
    if style not in STYLES:
        raise ValueError(f"style must be one of {STYLES}, got {style!r}")
    if local_mv_mode not in LOCAL_MV_MODES:
        raise ValueError(f"local_mv_mode must be one of {LOCAL_MV_MODES}, got {local_mv_mode!r}")
    specs = list(load_domain(manifest, domain) if isinstance(manifest, str | Path) else manifest)
    if domain is not None:
        specs = [s for s in specs if s.domain in (None, domain)]
    domains = sorted({s.domain for s in specs if s.domain})
    if domain is None:
        if len(domains) > 1:
            raise ValueError(f"one dashboard per domain (D2): pass domain=, found {domains}")
        domain = domains[0] if domains else (relationship_set.domain if relationship_set else "")
    if not specs:
        raise ValueError(f"no metric views for domain {domain!r}")
    by_name = {s.name: s for s in sorted(specs, key=lambda s: s.name)}
    rs = relationship_set if mode != "off" else None
    if rs is not None and rs.domain and domain and rs.domain != domain:
        raise ValueError(f"relationship file is for domain {rs.domain!r}, not {domain!r}")
    from_fields, to_fields = _join_fields(rs)
    hints = _seed_layout(seed, seed_rename or {}, set(by_name))

    datasets: list[dict[str, Any]] = []
    metas: dict[str, dict] = {}
    for spec in by_name.values():
        ds, meta = _dataset(spec, _grain(spec, from_fields, to_fields), max_measures, style)
        datasets.append(ds)
        metas[spec.name] = {**meta, "dataset": ds["name"]}

    # Pages: seed pages for hinted views, otherwise one page per subdomain.
    page_of: dict[str, str] = {}
    for spec in by_name.values():
        hint = hints.get(spec.name)
        page_of[spec.name] = (hint.page if hint is not None and hint.page else None) or (spec.subdomain or domain)
    page_order: list[str] = []
    for spec in sorted(by_name.values(), key=lambda s: (hints.get(s.name) is None, page_of[s.name], s.name)):
        if page_of[spec.name] not in page_order:
            page_order.append(page_of[spec.name])

    pages: list[dict[str, Any]] = []
    if kpi_tiles:
        counters: list[dict[str, Any]] = []
        shown: set[str] = set()
        for spec in by_name.values():
            measure = next((m.name for m in spec.measures if m.name.lower() not in shown), None)
            if measure is None:
                continue
            shown.add(measure.lower())
            kds, alias = _kpi_dataset(spec, measure, style)
            datasets.append(kds)
            counters.append(_counter_widget(kpi_widget_name(spec.name), kds["name"], alias, measure))
        if counters:
            per_row = GRID_COLUMNS // COUNTER_WIDTH
            kpi_layout = [
                {
                    "widget": w,
                    "position": {
                        "x": (i % per_row) * COUNTER_WIDTH,
                        "y": (i // per_row) * COUNTER_HEIGHT,
                        "width": COUNTER_WIDTH,
                        "height": COUNTER_HEIGHT,
                    },
                }
                for i, w in enumerate(counters)
            ]
            pages.append(
                {
                    "name": KPI_PAGE,
                    "displayName": "Overview",
                    "layout": kpi_layout,
                    "pageType": "PAGE_TYPE_CANVAS",
                    "layoutVersion": "GRID_V1",
                }
            )
    for page_name in page_order:
        layout: list[dict[str, Any]] = []
        placed_bottom = 0
        auto: list[dict[str, Any]] = []
        for mv in sorted(n for n in by_name if page_of[n] == page_name):
            meta = metas[mv]
            if not meta["dims"] or not meta["measures"]:
                continue
            x = meta["dims"][0]
            single_grain = len(meta["dims"]) == 1
            chosen = [m for m in meta["measures"] if single_grain or m.additive][:WIDGETS_PER_DATASET]
            hint = hints.get(mv)
            for i, m in enumerate(chosen):
                title = f"{m.name} by {x}"
                wtype = "bar"
                if i == 0 and hint is not None:
                    title = hint.title or title
                    wtype = hint.widget_type if hint.widget_type in WIDGET_TYPES else "bar"
                widget = _widget(
                    f"{meta['dataset']}_{meta['measure_alias'][m.name]}",
                    meta["dataset"],
                    meta["dim_alias"][x],
                    x,
                    meta["measure_alias"][m.name],
                    m.name,
                    title,
                    wtype,
                )
                pos = hint.position if (i == 0 and hint is not None) else None
                if isinstance(pos, Mapping) and {"x", "y", "width", "height"} <= set(pos):
                    position = {k: int(pos[k]) for k in ("x", "y", "width", "height")}
                    placed_bottom = max(placed_bottom, position["y"] + position["height"])
                    layout.append({"widget": widget, "position": position})
                else:
                    auto.append(widget)
        per_row = GRID_COLUMNS // WIDGET_WIDTH
        for i, widget in enumerate(auto):
            position = {
                "x": (i % per_row) * WIDGET_WIDTH,
                "y": placed_bottom + (i // per_row) * WIDGET_HEIGHT,
                "width": WIDGET_WIDTH,
                "height": WIDGET_HEIGHT,
            }
            layout.append({"widget": widget, "position": position})
        pages.append(
            {
                "name": relationships.dashboard_field_alias(page_name),
                "displayName": _title(page_name),
                "layout": layout,
                "pageType": "PAGE_TYPE_CANVAS",
                "layoutVersion": "GRID_V1",
            }
        )

    dashboard: dict[str, Any] = {"datasets": datasets}
    skipped: list[dict[str, str]] = []
    semantic_model: dict[str, Any] | None = None
    if rs is not None and rs.relationships:
        spec_map = {
            mv: {"dataset": m["dataset"], "fields": dict(m["dim_alias"]), "grain": list(m["dims"])}
            for mv, m in metas.items()
        }
        model = relationships.render_dashboard_model(rs, spec_map)
        skipped = list(model["skipped"])
        kept: list[dict[str, str]] = []
        for rel in model["graph"]["relationships"]:
            src = next(r for r in rs.relationships if r.name == rel["name"])
            pairs = relationships._equality_pairs(src) or []
            ok = bool(pairs) and pairs[0][0] in metas[src.from_view]["dim_alias"]
            ok = ok and pairs[0][1] in metas[src.to_view]["dim_alias"]
            if ok:
                kept.append(rel)
            else:
                skipped.append({"name": rel["name"], "reason": "join field is not a column of both datasets"})
        used = {r["from"] for r in kept} | {r["to"] for r in kept}
        if kept:
            sources = [s for s in model["graph"]["sources"] if s["name"] in used]
            semantic_model = {"sources": sources, "relationships": kept}
            if mode == "apply":
                dashboard["relationshipGraphs"] = [semantic_model]

    locals_: list[LocalMetricView] = [
        lmv if isinstance(lmv, LocalMetricView) else LocalMetricView.from_dict(lmv) for lmv in local_metric_views
    ]
    if local_mv_mode == "apply_extend":
        taken: list[str] = []
        for lmv in locals_:
            errors = validate_local_metric_view(lmv, by_name, taken_measures=taken)
            if errors:
                raise ValueError("; ".join(errors))
            taken.extend(lmv.measures)
            datasets.append(_local_dataset(lmv, style))
    dashboard["pages"] = pages
    return BuildResult(
        domain=domain,
        dashboard=dashboard,
        skipped_relationships=skipped,
        local_metric_views=locals_ if local_mv_mode != "off" else [],
        local_mv_mode=local_mv_mode,
        seed_hints={mv: w.name for mv, w in hints.items()},
        relationship_mode=mode,
        semantic_model=semantic_model,
    )


def build_dashboard(
    manifest: Sequence[MetricViewSpec] | str | Path,
    relationships: RelationshipSet | None = None,
    seed: Any = None,
    **kwargs: Any,
) -> dict:
    """Build exactly one ``.lvdash.json`` dict for one domain (D2).

    ``manifest``: the domain's ``MetricViewSpec`` list, or a ``metric_views/`` folder (read with
    ``load_domain``). ``relationships``: the domain ``RelationshipSet`` (``relationships.load``);
    relationships the dashboard cannot express are skipped (see ``build``). ``seed``: a
    ``bi_seed.Seed`` whose tiles give layout hints; ``seed_rename`` maps seed metric view names to
    SDK metric view names (seed views with the same name as an SDK view map to it). Datasets are
    always regenerated over SDK metric views.

    Keyword options: ``domain``, ``seed_rename``, ``local_mv_mode`` (``off`` | ``suggest`` |
    ``apply_extend``, default ``suggest``), ``local_metric_views`` (rendered only in
    ``apply_extend``), ``style`` (``token`` | ``unqualified``), ``max_measures`` (per dataset,
    default 4), ``include_relationships`` (``features.companion_dashboard.relationships``),
    ``relationship_mode`` (``off`` | ``suggest`` | ``apply``; see the module docstring),
    ``kpi_tiles`` (default true: an ``Overview`` page of counter tiles, one per metric view).
    Deterministic: the same inputs give the same dict.
    """
    return build(manifest, relationships, seed, **kwargs).dashboard


# --------------------------------------------------------------------------- validate


def _norm_key(key: str) -> str:
    return re.sub(r"[_\-]", "", key).lower()


def _forbidden_keys(obj: Any, path: str, out: list[str]) -> None:
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            if isinstance(k, str) and _norm_key(k) in FORBIDDEN_SETTING_KEYS:
                out.append(
                    f"{path}.{k}: publish, run-as, data access, warehouse and companion Genie settings "
                    "belong to bundle variables per target, not the dashboard file (D5, D6)"
                )
            _forbidden_keys(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _forbidden_keys(v, f"{path}[{i}]", out)


def _split_top(text: str) -> list[str]:
    items: list[str] = []
    cur: list[str] = []
    depth, tick = 0, False
    for ch in text:
        if ch == "`":
            tick = not tick
        elif not tick and ch == "(":
            depth += 1
        elif not tick and ch == ")":
            depth -= 1
        if ch == "," and depth == 0 and not tick:
            items.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    if "".join(cur).strip():
        items.append("".join(cur).strip())
    return items


def _select_items(query: str) -> list[tuple[str, str]]:
    """``[(expression, alias)]`` of the SELECT list (alias = expression when not aliased)."""
    m = _SELECT_RE.match(query)
    if not m:
        return []
    out: list[tuple[str, str]] = []
    for item in _split_top(m.group(1)):
        am = _ALIAS_RE.match(item)
        out.append((am.group(1).strip(), _unquote(am.group(2))) if am else (item, _unquote(item)))
    return out


def _refs(query: str) -> list[tuple[list[str], bool]]:
    scrubbed = _STRING_RE.sub("''", query)
    return [(list(_PART_RE.findall(ref)), bool(call)) for ref, call in _FROM_REF_RE.findall(scrubbed)]


def _as_specs(metric_views: Any) -> tuple[set[str] | None, dict[str, MetricViewSpec]]:
    if metric_views is None:
        return None, {}
    if isinstance(metric_views, str | Path):
        specs = load_domain(metric_views)
        return {s.name for s in specs}, {s.name: s for s in specs}
    if isinstance(metric_views, Mapping):
        return set(metric_views), {k: v for k, v in metric_views.items() if isinstance(v, MetricViewSpec)}
    items = list(metric_views)
    spec_map = {s.name: s for s in items if isinstance(s, MetricViewSpec)}
    names = {s.name if isinstance(s, MetricViewSpec) else str(s) for s in items}
    return names, spec_map


def validate_dashboard(
    d: Mapping[str, Any],
    *,
    metric_views: Any = None,
    local_mv_mode: str | None = None,
) -> list[str]:
    """Problems with a companion dashboard dict (empty = valid).

    ``metric_views``: SDK metric view names, ``MetricViewSpec`` list / mapping, or a
    ``metric_views/`` folder; when given, every dataset must read one of them and bare measure
    columns are caught by name. ``local_mv_mode``: when ``off`` or ``suggest`` (or ``None`` =
    default ``suggest``) no ``local_`` dataset is allowed.
    """
    errors: list[str] = []
    if not isinstance(d, Mapping):
        return ["dashboard must be a JSON object"]
    mode = local_mv_mode or DEFAULT_LOCAL_MV_MODE
    if mode not in LOCAL_MV_MODES:
        errors.append(f"local_mv_mode must be one of {LOCAL_MV_MODES}, got {mode!r}")
    unknown = sorted(set(d) - _TOP_KEYS)
    if unknown:
        errors.append(f"unknown top-level keys {unknown}")
    _forbidden_keys(d, "$", errors)
    names, specs = _as_specs(metric_views)
    datasets = d.get("datasets")
    if not isinstance(datasets, list) or not datasets:
        errors.append("'datasets' must be a non-empty list")
        datasets = []
    columns: dict[str, set[str]] = {}
    uc_measure_aliases: set[str] = set()
    local_measures: list[tuple[str, str]] = []
    for i, ds in enumerate(datasets):
        if not isinstance(ds, Mapping) or not isinstance(ds.get("name"), str):
            errors.append(f"datasets[{i}]: must be an object with a 'name'")
            continue
        name = ds["name"]
        where = f"dataset {name}"
        if name in columns:
            errors.append(f"{where}: duplicate dataset name")
        if "asset_name" in ds or "assetName" in ds:
            errors.append(f"{where}: use a SQL dataset over an SDK metric view, not a direct asset")
        lines = ds.get("queryLines")
        query = "".join(lines) if isinstance(lines, list) else ds.get("query")
        if not isinstance(query, str) or not query.strip():
            errors.append(f"{where}: needs 'queryLines' (a SQL dataset)")
            columns[name] = set()
            continue
        items = _select_items(query)
        columns[name] = {alias for _, alias in items}
        is_local = name.startswith(LOCAL_PREFIX)
        refs = _refs(query)
        if len(refs) != 1:
            errors.append(f"{where}: must read exactly one SDK metric view, found {len(refs)} table references")
        view_names: list[str] = []
        for parts, call in refs:
            ref = ".".join(parts)
            view = _unquote(parts[-1]) if parts else ""
            view_names.append(view)
            if len(parts) == 3 and parts[:2] == ["${target_catalog}", "${target_schema}"]:
                pass
            elif len(parts) == 1 and not parts[0].startswith("${"):
                pass
            elif any(p.startswith("${") for p in parts):
                errors.append(
                    f"{where}: {ref} must use ${{target_catalog}}.${{target_schema}}.<view> (SDK metric views)"
                )
            elif len(parts) >= 3:
                errors.append(
                    f"{where}: literal catalog in {ref}; use ${{target_catalog}}.${{target_schema}}.<view> "
                    "or an unqualified view name (MV004)"
                )
            else:
                errors.append(f"{where}: literal schema in {ref}; use tokens or an unqualified view name (MV004)")
            if names is not None and view not in names:
                errors.append(f"{where}: {view} is not an SDK metric view of the domain")
            if is_local and (call or (view in specs and specs[view].parameters)):
                errors.append(f"{where}: local metric view extends parameterized {view}; not allowed (D7)")
        scrubbed = _STRING_RE.sub("''", query)
        agg = _AGG_RE.search(_MEASURE_CALL_RE.sub("0", scrubbed))
        if agg:
            errors.append(f"{where}: aggregate {agg.group(1)}(...) outside MEASURE(); wrap every measure in MEASURE()")
        spec = specs.get(view_names[0]) if view_names else None
        for expr, alias in items:
            if spec is not None and _unquote(expr) in spec.measure_names:
                errors.append(f"{where}: measure {_unquote(expr)!r} must be wrapped in MEASURE()")
            for m in _MEASURE_CALL_RE.findall(expr):
                if spec is not None and _unquote(m) not in spec.measure_names:
                    errors.append(f"{where}: MEASURE({m}) is not a measure of {spec.name}")
                if not is_local:
                    uc_measure_aliases.add(alias.lower())
            if is_local and spec is not None and _unquote(expr) not in spec.field_names and alias != _unquote(expr):
                local_measures.append((name, alias))
            elif is_local and spec is None and _MEASURE_CALL_RE.search(expr):
                local_measures.append((name, alias))
        declared = {p.get("keyword") for p in ds.get("parameters") or [] if isinstance(p, Mapping)}
        for ref_param in sorted(set(_PARAM_REF_RE.findall(scrubbed))):
            if ref_param not in declared:
                errors.append(f"{where}: parameter :{ref_param} is not declared in the dataset parameters")
        if spec is not None and spec.parameters and not is_local:
            for p in spec.parameters:
                if f":{p.name}" not in scrubbed:
                    errors.append(f"{where}: metric view parameter {p.name} is not bound to a dashboard parameter")
        if is_local:
            if mode != "apply_extend":
                errors.append(f"{where}: local metric views are generated only with local_mv_mode apply_extend (D7)")
            filt = _FILTER_RE.search(scrubbed)
            if filt:
                errors.append(f"{where}: a local metric view adds no joins or filters ({filt.group(1).upper()})")
    uc_names = {m.lower() for s in specs.values() for m in s.measure_names}
    uc_names |= {relationships.dashboard_field_alias(m) for s in specs.values() for m in s.measure_names}
    seen_local: set[str] = set()
    for ds_name, alias in local_measures:
        if not alias.startswith(DASH_PREFIX):
            errors.append(f"dataset {ds_name}: local measure {alias!r} must start with {DASH_PREFIX!r}")
        if alias.lower() in uc_names or alias.lower() in uc_measure_aliases or alias.lower() in seen_local:
            errors.append(f"dataset {ds_name}: local measure {alias!r} collides with a UC measure of the domain")
        seen_local.add(alias.lower())
    for gi, graph in enumerate(d.get("relationshipGraphs") or []):
        node_ds: dict[str, str] = {}
        for s in graph.get("sources") or []:
            node_ds[s.get("name")] = s.get("datasetName")
            if s.get("datasetName") not in columns:
                errors.append(f"relationshipGraphs[{gi}]: source {s.get('name')} has unknown dataset")
        for rel in graph.get("relationships") or []:
            for side in ("from", "to"):
                if rel.get(side) not in node_ds:
                    errors.append(f"relationshipGraphs[{gi}] {rel.get('name')}: unknown {side} node {rel.get(side)}")
    pages = d.get("pages")
    if not isinstance(pages, list) or not pages:
        errors.append("'pages' must be a non-empty list")
        pages = []
    for page in pages:
        for item in page.get("layout") or []:
            widget = item.get("widget") or {}
            wname = widget.get("name")
            if isinstance(wname, str) and len(wname) > MAX_WIDGET_NAME:
                errors.append(f"widget {wname}: name is {len(wname)} characters, the limit is {MAX_WIDGET_NAME}")
            wqueries = widget.get("queries") or []
            if wqueries:
                spec = widget.get("spec") if isinstance(widget.get("spec"), Mapping) else {}
                data = spec.get("data") if isinstance(spec.get("data"), Mapping) else {}
                qnames = {q.get("name") for q in wqueries if isinstance(q, Mapping)}
                if data.get("queryName") not in qnames:
                    errors.append(
                        f"widget {wname}: spec.data.queryName must name one of its queries {sorted(map(str, qnames))}"
                        " (without it the widget renders empty)"
                    )
            for q in wqueries:
                wquery = q.get("query") or {}
                wds = wquery.get("datasetName")
                if wds not in columns:
                    errors.append(f"widget {widget.get('name')}: unknown dataset {wds}")
                    continue
                for f in wquery.get("fields") or []:
                    for col in re.findall(r"`([^`]+)`", str(f.get("expression", ""))):
                        if col not in columns[wds]:
                            errors.append(f"widget {widget.get('name')}: column {col} is not in dataset {wds}")
    return errors


# --------------------------------------------------------------------------- render / write


def _replace_params(query: str, defaults: Mapping[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        return defaults.get(m.group(1), "NULL")

    return _PARAM_REF_RE.sub(repl, query)


def dataset_queries(d: Mapping[str, Any], params: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """``[(dataset name, SQL)]`` with tokens substituted and ``:param`` replaced by its default.

    For ``EXPLAIN`` checks: a parameter without a default is replaced by ``NULL``.
    """
    out: list[tuple[str, str]] = []
    for ds in d.get("datasets") or []:
        query = "".join(ds.get("queryLines") or [])
        if params is not None:
            query = mv_yaml.substitute(query, params)
        defaults: dict[str, str] = {}
        for p in ds.get("parameters") or []:
            values = ((p.get("defaultSelection") or {}).get("values") or {}).get("values") or []
            if values:
                defaults[p["keyword"]] = "'" + str(values[0].get("value", "")).replace("'", "''") + "'"
        query = _replace_params(query, defaults)
        out.append((ds["name"], query))
    return out


def render_params(values: Mapping[str, Any]) -> dict[str, str]:
    """Render parameters from a ``resolved_target.json`` / ``variable-overrides.json`` dict.

    ``catalog`` -> ``target_catalog`` and ``schema`` -> ``target_schema``; explicit
    ``target_catalog`` / ``target_schema`` keys win. Other keys are ignored.
    """
    out: dict[str, str] = {}
    for token, key in (("target_catalog", "catalog"), ("target_schema", "schema")):
        value = values.get(token, values.get(key))
        if value is not None:
            out[token] = value
    return out


def bundle_resource(domain: str, display_name: str | None = None) -> dict[str, Any]:
    """The ``resources.dashboards`` entry of a domain in the agents bundle (B21), keyed by domain.

    ``file_path`` is relative to ``resources/dashboards.yml`` and points at the rendered copy.
    Data access, run-as identity and grants are bundle variables; there is no publish setting
    (a bundle deploy always publishes, D5).
    """
    if not _NAME_RE.match(domain):
        raise ValueError(f"domain {domain!r} must be an identifier")
    title = display_name or domain.replace("_", " ").title()
    return {
        domain: {
            "display_name": title,
            "file_path": f"../.rendered/{domain}.lvdash.json",
            "warehouse_id": "${var.warehouse_id}",
            "dataset_catalog": "${var.catalog}",
            "dataset_schema": "${var.schema}",
            "embed_credentials": "${var.dashboard_data_access.embed_credentials}",
            "permissions": "${var.dashboard_permissions}",
        }
    }


def render(d: Mapping[str, Any], params: Mapping[str, str]) -> dict[str, Any]:
    """Copy of ``d`` with ``${target_catalog}`` / ``${target_schema}`` substituted in every dataset."""
    out = json.loads(json.dumps(d))
    for ds in out.get("datasets") or []:
        ds["queryLines"] = [mv_yaml.substitute(line, params) for line in ds.get("queryLines") or []]
    return out


def dumps(d: Mapping[str, Any]) -> str:
    """Deterministic JSON text (2-space indent, trailing newline)."""
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


def write(d: Mapping[str, Any], path: str | Path) -> Path:
    """Write a dashboard dict to ``path`` (a ``.lvdash.json`` file, or a folder + ``dashboard.lvdash.json``)."""
    p = Path(path)
    if p.suffix != ".json":
        p = p / "dashboard.lvdash.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(dumps(d), encoding="utf-8")
    return p


def write_local_mv_notes(result: BuildResult, project_dir: str | Path) -> Path | None:
    """Record local metric views per D7: backlog (``apply_extend``), preview (``suggest``), none (``off``)."""
    if result.local_mv_mode == "off" or not result.local_metric_views:
        return None
    rel = LOCAL_MV_BACKLOG if result.local_mv_mode == "apply_extend" else LOCAL_MV_PREVIEW
    heading = (
        "Local metric views generated in the companion dashboard (B27 backlog: promote or keep)"
        if result.local_mv_mode == "apply_extend"
        else "Local metric view candidates (suggest only; not in the dashboard file)"
    )
    lines = [f"# {heading}", "", f"Domain: `{result.domain}`. Mode: `{result.local_mv_mode}`.", ""]
    lines += ["| Local metric view | Base metric view | Fields | Measures |", "|---|---|---|---|"]
    for lmv in result.local_metric_views:
        measures = "; ".join(f"`{n}` = `{e}`" for n, e in lmv.measures.items())
        lines.append(f"| `{lmv.name}` | `{lmv.base}` | {', '.join(lmv.fields)} | {measures} |")
    out = Path(project_dir) / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_semantic_model_notes(result: BuildResult, project_dir: str | Path) -> Path | None:
    """``suggest`` fallback (B22): write the semantic model to ``docs/dashboards/<domain>_semantic_model.md``.

    The note holds the rendered ``relationshipGraphs`` entry, the skipped relationships and the
    Genie Code import step. Returns ``None`` in ``apply`` / ``off`` mode or when nothing rendered.
    """
    if result.relationship_mode != "suggest" or result.semantic_model is None:
        return None
    lines = [
        f"# Companion dashboard semantic model: {result.domain} (suggest)",
        "",
        "Rendered from the relationship file only (D3). It is not in the dashboard file. To add it,",
        "open the deployed dashboard, start Genie Code and ask it to add these relationships to the",
        "dashboard's semantic model (Data tab), then confirm each join.",
        "",
        "| Relationship | From | To | On | Cardinality |",
        "|---|---|---|---|---|",
    ]
    for rel in result.semantic_model["relationships"]:
        lines.append(f"| `{rel['name']}` | `{rel['from']}` | `{rel['to']}` | `{rel['on']}` | {rel['cardinality']} |")
    if result.skipped_relationships:
        lines += ["", "Skipped (not supported by dashboards):", ""]
        lines += [f"* `{s['name']}`: {s['reason']}" for s in result.skipped_relationships]
    lines += ["", "```json", json.dumps({"relationshipGraphs": [result.semantic_model]}, indent=2), "```"]
    out = Path(project_dir) / SEMANTIC_MODEL_NOTES.format(domain=result.domain)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# --------------------------------------------------------------------------- CLI


def _cmd_build(args: argparse.Namespace) -> int:
    rs = relationships.load(args.relationships) if args.relationships else None
    seed = None
    if args.seed:
        from . import bi_seed

        seed = bi_seed.load_seed(args.seed)
    rename = json.loads(args.seed_rename) if args.seed_rename else {}
    local = json.loads(Path(args.local_metric_views).read_text(encoding="utf-8")) if args.local_metric_views else []
    result = build(
        args.metric_views,
        rs,
        seed,
        domain=args.domain,
        seed_rename=rename,
        local_mv_mode=args.local_mv_mode,
        local_metric_views=local,
        style=args.style,
        max_measures=args.max_measures,
        include_relationships=not args.no_relationships,
        relationship_mode=args.relationship_mode,
    )
    errors = validate_dashboard(result.dashboard, metric_views=args.metric_views, local_mv_mode=args.local_mv_mode)
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    if errors:
        return 1
    path = write(result.dashboard, Path(args.out) / f"{result.domain}.lvdash.json")
    for s in result.skipped_relationships:
        print(f"SKIPPED relationship {s['name']}: {s['reason']}")
    if args.project_dir:
        for notes in (
            write_local_mv_notes(result, args.project_dir),
            write_semantic_model_notes(result, args.project_dir),
        ):
            if notes:
                print(f"wrote {notes}")
    print(f"wrote {path}: {len(result.dashboard['datasets'])} datasets, {len(result.dashboard['pages'])} pages")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    d = json.loads(Path(args.file).read_text(encoding="utf-8"))
    errors = validate_dashboard(d, metric_views=args.metric_views, local_mv_mode=args.local_mv_mode)
    for e in errors:
        print(f"ERROR {e}")
    print(f"{args.file}: {len(d.get('datasets') or [])} datasets, {len(errors)} errors")
    return 1 if errors else 0


def _cmd_render(args: argparse.Namespace) -> int:
    text = args.params.strip()
    raw = json.loads(text if text.startswith("{") else Path(text).read_text(encoding="utf-8"))
    params = render_params(raw)
    src = Path(args.src)
    files = sorted(src.glob("*.lvdash.json")) if src.is_dir() else [src]
    out_dir = Path(args.out) if args.out else (src if src.is_dir() else src.parent).parent / ".rendered"
    for f in files:
        rendered = render(json.loads(f.read_text(encoding="utf-8")), params)
        print(f"wrote {write(rendered, out_dir / f.name)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gos-render-dashboards", description="Companion AI/BI dashboard (B20)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="generate <out>/<domain>.lvdash.json from the metric views")
    b.add_argument("--metric-views", required=True, help="ontology-metric-views/metric_views folder")
    b.add_argument("--relationships", help="relationships/<domain>.yml")
    b.add_argument("--seed", help="docs/context/bi_import/seed.yml (layout hints only)")
    b.add_argument("--seed-rename", help='JSON map of seed metric view -> SDK metric view, e.g. \'{"sales": "mv_x"}\'')
    b.add_argument("--domain")
    b.add_argument("--local-mv-mode", choices=LOCAL_MV_MODES, default=DEFAULT_LOCAL_MV_MODE)
    b.add_argument("--local-metric-views", help="JSON file with a list of local metric view specs")
    b.add_argument("--project-dir", help="project root for the local metric view backlog / preview")
    b.add_argument("--style", choices=STYLES, default=TOKEN_STYLE)
    b.add_argument("--max-measures", type=int, default=DEFAULT_MAX_MEASURES)
    b.add_argument("--no-relationships", action="store_true")
    b.add_argument(
        "--relationship-mode",
        choices=RELATIONSHIP_MODES,
        default=None,
        help="apply (default): semantic model in the file; suggest: docs/dashboards/ note (needs --project-dir)",
    )
    b.add_argument("--out", required=True, help="ontology-genie-agents/dashboards folder")
    b.set_defaults(func=_cmd_build)
    v = sub.add_parser("validate", help="validate a .lvdash.json file")
    v.add_argument("file")
    v.add_argument("--metric-views")
    v.add_argument("--local-mv-mode", choices=LOCAL_MV_MODES, default=None)
    v.set_defaults(func=_cmd_validate)
    r = sub.add_parser("render", help="substitute target tokens into .rendered/")
    r.add_argument("src", help="a .lvdash.json file or a dashboards/ folder")
    r.add_argument(
        "--params",
        required=True,
        help="resolved_target.json / variable-overrides.json file (catalog, schema) or JSON text "
        '({"target_catalog": ..., "target_schema": ...})',
    )
    r.add_argument("--out", help="output folder (default: ../.rendered next to the dashboards folder)")
    r.set_defaults(func=_cmd_render)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
