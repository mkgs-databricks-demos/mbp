"""Native BI import output as a metric view synthesis seed (B31, D9).

Databricks imports Power BI and Tableau files natively: Genie Code "Import from
Power BI / Tableau" builds metric views that mirror the source logic plus an
AI/BI dashboard with dashboard relationships, and ``/importBI`` builds a metric
view only. Per D9 the SDK never extracts BI files itself. The owner runs the
import and saves its output in a directory listed in ``sdk_config.json``
``bi_import_dirs``; this module reads that output and writes a **seed**:

* ``docs/context/bi_import/seed.yml``: candidate metric views, dimensions,
  measures and relationships, plus dashboard layout hints, each item carrying
  ``source_object`` = ``<source>:<file>#<object>`` (its BI import object);
* ``docs/context/bi_import/<source>.md``: one readable summary per import dir.

Seed candidates are recommendations and are never registered as-is: metric view
synthesis reviews every candidate into ``seed_review.md`` (accept / modify /
reject), and seed relationships reach ``relationships/<domain>.yml`` only through
``relationships.merge_candidates`` (see ``relationship_candidates``).

Recognised import output, **from docs, not verified** (the B17 BI import check was
skipped by the owner; formats follow ``docs/research/aibi-dashboards.md``):

* metric view YAML: ``*.yml`` / ``*.yaml`` with ``source`` and ``dimensions`` /
  ``fields`` / ``measures``; the metric view name is the file stem;
* metric view DDL: ``*.sql`` with ``CREATE [OR REPLACE] VIEW <name> WITH METRICS
  LANGUAGE YAML AS $$ ... $$`` and UC relationships ``ALTER VIEW <a> ADD
  CONSTRAINT <n> <CARDINALITY> RELATIONSHIP TO <b> ON ... | USING (...)``;
* AI/BI dashboards: ``*.lvdash.json`` or any ``*.json`` with ``datasets`` or
  ``pages`` (datasets, ``relationshipGraphs``, widget layout).

Original BI files (``.pbit``, ``.pbix``, ``.tmdl``, ``.bim``, ``.twb``, ``.twbx``,
``.tds``, ``.tdsx``) only identify the tool; they are listed as skipped and never
parsed. ``bi_import_dirs`` entries may be UC Volume (``/Volumes/...``), workspace
(``/Workspace/...``, ``/Users/...``, ``/Shared/...``, ``/Repos/...``) or
project-relative paths, like ``supplemental_volume_dirs``.

CLI::

    python -m genie_ontology_modeled_knowledge_sdk.bi_seed [--config sdk_config.json] [--project-dir .] [dir ...]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

__all__ = [
    "SEED_VERSION",
    "SEED_LABEL",
    "FORMAT_STATUS",
    "DEFAULT_OUT_DIR",
    "DEFAULT_PREVIEW_PATH",
    "SeedSource",
    "SeedMetricView",
    "SeedField",
    "SeedRelationship",
    "SeedDataset",
    "SeedWidget",
    "SeedDashboard",
    "Seed",
    "resolve_dir",
    "ingest",
    "write_seed",
    "load_seed",
    "relationship_candidates",
    "needs_import_instructions",
    "write_import_instructions",
    "ingest_from_config",
    "main",
]

SEED_VERSION = 1
#: Every seed artifact carries this label: candidates, never registered as-is (B31 item 5).
SEED_LABEL = "seed"
#: B17 did not check the native import output (owner set ``bi_import_sample: skipped``).
FORMAT_STATUS = "from docs, not verified"
DEFAULT_OUT_DIR = "docs/context/bi_import"
DEFAULT_PREVIEW_PATH = "docs/previews/bi_import.md"
POWER_BI_EXTS = frozenset({".pbit", ".pbix", ".tmdl", ".bim"})
TABLEAU_EXTS = frozenset({".twb", ".twbx", ".tds", ".tdsx"})
MAX_FILES_PER_DIR = 500
_WORKSPACE_PREFIXES = ("/Users/", "/Shared/", "/Repos/")

_IDENT = r"(?:`[^`]+`|[A-Za-z_][A-Za-z0-9_]*)"
_QNAME = rf"{_IDENT}(?:\s*\.\s*{_IDENT})*"
_IDENT_RE = re.compile(_IDENT)
_CREATE_MV_RE = re.compile(
    rf"CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+(?:IF\s+NOT\s+EXISTS\s+)?({_QNAME})"
    r".*?WITH\s+METRICS\s+LANGUAGE\s+YAML\s+AS\s+\$(\w*)\$(.*?)\$\2\$",
    re.IGNORECASE | re.DOTALL,
)
_ALTER_REL_RE = re.compile(
    rf"ALTER\s+VIEW\s+({_QNAME})\s+ADD\s+CONSTRAINT\s+({_IDENT})\s+((?:MANY|ONE)\s+TO\s+(?:MANY|ONE))\s+"
    rf"RELATIONSHIP\s+TO\s+({_QNAME})\s+(ON\s+[^;]+|USING\s*\([^)]*\))",
    re.IGNORECASE | re.DOTALL,
)
_FROM_RE = re.compile(rf"\bFROM\s+({_QNAME})", re.IGNORECASE)
_ALIAS_RE = re.compile(rf"(?:MEASURE\s*\(\s*)?({_IDENT})\s*\)?\s+AS\s+({_IDENT})", re.IGNORECASE)
_EQ_RE = re.compile(rf"^\s*({_IDENT})\s*\.\s*({_IDENT})\s*=\s*({_IDENT})\s*\.\s*({_IDENT})\s*$")
_CARDINALITY = {
    "MANY TO ONE": "many_to_one",
    "ONE TO MANY": "one_to_many",
    "ONE TO ONE": "one_to_one",
    "MANY TO MANY": "many_to_many",
}


# --------------------------------------------------------------------------- model


def _plain(value: Any) -> Any:
    """YAML-safe copy: tuples to lists, dataclasses to dicts, ``None`` values dropped."""
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, Mapping):
        return {str(k): _plain(v) for k, v in value.items() if v is not None}
    if isinstance(value, list | tuple):
        return [_plain(v) for v in value]
    return value


def _fields_dict(obj: Any, names: Sequence[str]) -> dict[str, Any]:
    return {n: _plain(getattr(obj, n)) for n in names if getattr(obj, n) not in (None, (), {})}


@dataclass(frozen=True)
class SeedSource:
    """One ``bi_import_dirs`` entry. ``status``: ``read`` | ``empty`` | ``error: <message>``."""

    name: str
    path: str
    tool: str = "unknown"  # power_bi | tableau | unknown
    status: str = "read"
    files: tuple[str, ...] = ()
    skipped: tuple[tuple[str, str], ...] = ()  # (file, reason)

    def to_dict(self) -> dict[str, Any]:
        d = _fields_dict(self, ("name", "path", "tool", "status", "files"))
        if self.skipped:
            d["skipped"] = [{"file": f, "reason": r} for f, r in self.skipped]
        return d


@dataclass(frozen=True)
class SeedField:
    """A candidate dimension or measure. ``metric_view`` is ``None`` for a cross-dataset dashboard measure."""

    name: str
    source: str
    source_object: str
    metric_view: str | None = None
    expr: str | None = None
    comment: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return _fields_dict(self, ("name", "metric_view", "expr", "comment", "source", "source_object"))


@dataclass(frozen=True)
class SeedMetricView:
    """A candidate metric view from the import (its YAML, summarised)."""

    name: str
    source: str
    source_object: str
    file: str
    source_table: str | None = None
    dimensions: tuple[str, ...] = ()
    measures: tuple[str, ...] = ()
    joins: tuple[str, ...] = ()
    filter: str | None = None
    comment: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return _fields_dict(
            self,
            (
                "name",
                "source_table",
                "dimensions",
                "measures",
                "joins",
                "filter",
                "comment",
                "file",
                "source",
                "source_object",
            ),
        )


@dataclass(frozen=True)
class SeedRelationship:
    """A candidate relationship between two import metric views.

    ``origin``: ``dashboard`` (``relationshipGraphs``) or ``uc_ddl`` (``ALTER VIEW ... RELATIONSHIP TO``).
    ``status``: ``translated`` (metric view level ``on`` / ``using`` and cardinality known) or
    ``needs_review`` (kept for the reviewer, never merged automatically).
    """

    name: str
    source: str
    source_object: str
    origin: str
    status: str
    from_view: str | None = None
    to_view: str | None = None
    cardinality: str | None = None
    on: str | None = None
    using: tuple[str, ...] = ()
    original: str | None = None
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"name": self.name}
        if self.from_view is not None:
            d["from"] = self.from_view
        if self.to_view is not None:
            d["to"] = self.to_view
        d.update(
            _fields_dict(
                self, ("cardinality", "on", "using", "origin", "status", "original", "note", "source", "source_object")
            )
        )
        return d


@dataclass(frozen=True)
class SeedDataset:
    """A dashboard dataset: the metric view it reads and its column alias -> field map."""

    name: str
    source_object: str
    display_name: str | None = None
    metric_view: str | None = None
    columns: Mapping[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return _fields_dict(self, ("name", "display_name", "metric_view", "columns", "source_object"))


@dataclass(frozen=True)
class SeedWidget:
    """A dashboard tile: layout hint for the companion dashboard (B20); datasets are always regenerated."""

    name: str
    source_object: str
    page: str | None = None
    title: str | None = None
    widget_type: str | None = None
    datasets: tuple[str, ...] = ()
    fields: tuple[str, ...] = ()
    position: Mapping[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return _fields_dict(
            self, ("name", "page", "title", "widget_type", "datasets", "fields", "position", "source_object")
        )


@dataclass(frozen=True)
class SeedDashboard:
    name: str
    source: str
    source_object: str
    file: str
    datasets: tuple[SeedDataset, ...] = ()
    widgets: tuple[SeedWidget, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return _fields_dict(self, ("name", "file", "datasets", "widgets", "source", "source_object"))


@dataclass(frozen=True)
class Seed:
    """Everything read from ``bi_import_dirs``. Seed only: candidates for synthesis review."""

    sources: tuple[SeedSource, ...] = ()
    metric_views: tuple[SeedMetricView, ...] = ()
    dimensions: tuple[SeedField, ...] = ()
    measures: tuple[SeedField, ...] = ()
    relationships: tuple[SeedRelationship, ...] = ()
    dashboards: tuple[SeedDashboard, ...] = ()
    problems: tuple[str, ...] = ()

    @property
    def is_empty(self) -> bool:
        """True when no candidate of any kind was found."""
        return not (self.metric_views or self.dimensions or self.measures or self.relationships or self.dashboards)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": SEED_VERSION,
            "label": SEED_LABEL,
            "format_status": FORMAT_STATUS,
            "sources": _plain(self.sources),
            "metric_views": _plain(self.metric_views),
            "dimensions": _plain(self.dimensions),
            "measures": _plain(self.measures),
            "relationships": _plain(self.relationships),
            "dashboards": _plain(self.dashboards),
            "problems": list(self.problems),
        }

    def for_source(self, name: str) -> Seed:
        """The part of the seed that came from one source."""
        return Seed(
            sources=tuple(s for s in self.sources if s.name == name),
            metric_views=tuple(m for m in self.metric_views if m.source == name),
            dimensions=tuple(d for d in self.dimensions if d.source == name),
            measures=tuple(m for m in self.measures if m.source == name),
            relationships=tuple(r for r in self.relationships if r.source == name),
            dashboards=tuple(d for d in self.dashboards if d.source == name),
        )


# --------------------------------------------------------------------------- helpers


def _str(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _unquote(ident: str) -> str:
    ident = ident.strip()
    return ident[1:-1] if len(ident) >= 2 and ident.startswith("`") and ident.endswith("`") else ident


def _last_part(qname: str) -> str:
    parts = _IDENT_RE.findall(qname)
    return _unquote(parts[-1]) if parts else qname.strip()


def _slug(text: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", text.lower()).strip("_") or "bi_import"


def _ident(text: str) -> str:
    name = _slug(text)
    return name if not name[0].isdigit() else f"r_{name}"


def _cardinality(raw: Any) -> str | None:
    if not isinstance(raw, str):
        return None
    key = re.sub(r"\s+", " ", raw.upper().replace("CARDINALITY_", "").replace("_", " ")).strip()
    return _CARDINALITY.get(key)


def resolve_dir(path: str, base_dir: str | Path | None = None) -> Path:
    """Local path of a ``bi_import_dirs`` entry (Volume, workspace or project-relative).

    ``/Volumes/...`` and ``/Workspace/...`` are used as they are (FUSE paths on Databricks compute);
    ``dbfs:/Volumes/...`` drops the scheme; ``/Users/``, ``/Shared/`` and ``/Repos/`` get the
    ``/Workspace`` prefix; a relative path is resolved against ``base_dir`` (the project root).
    """
    p = path.strip()
    if p.startswith("dbfs:/Volumes/"):
        p = p[len("dbfs:") :]
    if p.startswith(_WORKSPACE_PREFIXES):
        return Path("/Workspace" + p)
    if p.startswith("/"):
        return Path(p)
    return Path(base_dir or ".") / p


def _tool_for(files: Iterable[str], dir_name: str) -> str:
    exts = {Path(f).suffix.lower() for f in files}
    pbi, tab = bool(exts & POWER_BI_EXTS), bool(exts & TABLEAU_EXTS)
    if pbi != tab:
        return "power_bi" if pbi else "tableau"
    if not pbi:
        low = dir_name.lower()
        if "tableau" in low:
            return "tableau"
        if "powerbi" in low.replace("_", "").replace("-", "") or "pbi" in low:
            return "power_bi"
    return "unknown"


# --------------------------------------------------------------------------- parsers


@dataclass
class _Acc:
    """Mutable accumulator for one source while parsing."""

    source: str
    metric_views: list[SeedMetricView] = field(default_factory=list)
    dimensions: list[SeedField] = field(default_factory=list)
    measures: list[SeedField] = field(default_factory=list)
    relationships: list[SeedRelationship] = field(default_factory=list)
    dashboards: list[SeedDashboard] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)


def _is_mv_doc(doc: Any) -> bool:
    return isinstance(doc, Mapping) and any(isinstance(doc.get(k), list) for k in ("dimensions", "fields", "measures"))


def _join_names(joins: Any) -> list[str]:
    names: list[str] = []
    for j in joins or []:
        if isinstance(j, Mapping):
            if isinstance(j.get("name"), str):
                names.append(j["name"])
            names.extend(_join_names(j.get("joins")))
    return names


def _add_metric_view(acc: _Acc, name: str, doc: Mapping[str, Any], rel: str) -> None:
    so = f"{acc.source}:{rel}#{name}"
    dims: list[str] = []
    for key in ("dimensions", "fields"):
        for d in doc.get(key) or []:
            if isinstance(d, Mapping) and _str(d.get("name")):
                dims.append(d["name"])
                acc.dimensions.append(
                    SeedField(
                        name=d["name"],
                        source=acc.source,
                        source_object=f"{so}.{key}[{d['name']}]",
                        metric_view=name,
                        expr=_str(d.get("expr")),
                        comment=_str(d.get("comment")),
                    )
                )
    meas: list[str] = []
    for m in doc.get("measures") or []:
        if isinstance(m, Mapping) and _str(m.get("name")):
            meas.append(m["name"])
            acc.measures.append(
                SeedField(
                    name=m["name"],
                    source=acc.source,
                    source_object=f"{so}.measures[{m['name']}]",
                    metric_view=name,
                    expr=_str(m.get("expr")),
                    comment=_str(m.get("comment")),
                )
            )
    acc.metric_views.append(
        SeedMetricView(
            name=name,
            source=acc.source,
            source_object=so,
            file=rel,
            source_table=_str(doc.get("source")),
            dimensions=tuple(dims),
            measures=tuple(meas),
            joins=tuple(_join_names(doc.get("joins"))),
            filter=_str(doc.get("filter")),
            comment=_str(doc.get("comment")),
        )
    )


def _parse_yaml(acc: _Acc, text: str, path: Path, rel: str) -> None:
    doc = yaml.safe_load(text)
    if not _is_mv_doc(doc):
        acc.skipped.append((rel, "not a metric view YAML (no dimensions, fields or measures)"))
        return
    _add_metric_view(acc, _name_from_file(path), doc, rel)


def _name_from_file(path: Path) -> str:
    name = path.name
    for suffix in (".lvdash.json", ".yaml", ".yml", ".json", ".sql"):
        if name.lower().endswith(suffix):
            return name[: -len(suffix)]
    return path.stem


def _parse_sql(acc: _Acc, text: str, rel: str) -> None:
    found = False
    for m in _CREATE_MV_RE.finditer(text):
        doc = yaml.safe_load(m.group(3))
        if _is_mv_doc(doc):
            _add_metric_view(acc, _last_part(m.group(1)), doc, rel)
            found = True
    for m in _ALTER_REL_RE.finditer(text):
        found = True
        from_q, to_q = m.group(1), m.group(4)
        from_mv, to_mv = _last_part(from_q), _last_part(to_q)
        name = _unquote(m.group(2))
        card = _cardinality(m.group(3))
        cond = m.group(5).strip()
        on: str | None = None
        using: tuple[str, ...] = ()
        if cond.upper().startswith("USING"):
            inner = cond[cond.index("(") + 1 : cond.rindex(")")]
            using = tuple(_unquote(c) for c in inner.split(",") if c.strip())
        else:
            # Fully qualified view names in the condition become bare view names (relationships file rule).
            on = cond[2:].strip().replace(from_q, from_mv).replace(to_q, to_mv)
        acc.relationships.append(
            SeedRelationship(
                name=_ident(name),
                source=acc.source,
                source_object=f"{acc.source}:{rel}#{name}",
                origin="uc_ddl",
                status="translated" if card else "needs_review",
                from_view=from_mv,
                to_view=to_mv,
                cardinality=card,
                on=on,
                using=using,
                original=cond,
                note=None if card else f"unknown cardinality {m.group(3)!r}",
            )
        )
    if not found:
        acc.skipped.append((rel, "no metric view DDL or relationship statement"))


def _dataset_target(query: str) -> tuple[str | None, dict[str, str]]:
    """Metric view a dataset query reads, and its ``alias -> field`` map."""
    m = _FROM_RE.search(query)
    select_part = query[: m.start()] if m else query
    aliases = {_unquote(a): _unquote(f) for f, a in _ALIAS_RE.findall(select_part)}
    return (_last_part(m.group(1)) if m else None), aliases


def _translate_on(
    raw_on: str | None,
    from_alias: str | None,
    to_alias: str | None,
    from_target: tuple[str | None, Mapping[str, str]],
    to_target: tuple[str | None, Mapping[str, str]],
) -> tuple[str | None, str | None]:
    """Metric view level ``on`` for a dashboard relationship, or ``(None, reason)``."""
    (from_mv, from_cols), (to_mv, to_cols) = from_target, to_target
    if not from_mv or not to_mv:
        return None, "a dataset of this relationship does not read a metric view"
    m = _EQ_RE.match(raw_on or "")
    if not m:
        return None, "not a single equality join; translate by hand"
    a_src, a_col, b_src, b_col = (_unquote(g) for g in m.groups())
    if (a_src, b_src) == (from_alias, to_alias):
        f_col, t_col = a_col, b_col
    elif (a_src, b_src) == (to_alias, from_alias):
        f_col, t_col = b_col, a_col
    else:
        return None, "the join condition references sources other than from / to"
    return f"{from_mv}.`{from_cols.get(f_col, f_col)}` = {to_mv}.`{to_cols.get(t_col, t_col)}`", None


def _parse_dashboard(acc: _Acc, doc: Mapping[str, Any], path: Path, rel: str) -> None:
    dash_name = _str(doc.get("displayName")) or _name_from_file(path)
    so = f"{acc.source}:{rel}"
    datasets: list[SeedDataset] = []
    targets: dict[str, tuple[str | None, dict[str, str]]] = {}
    for d in doc.get("datasets") or []:
        if not isinstance(d, Mapping) or not _str(d.get("name")):
            continue
        asset = _str(d.get("asset_name")) or _str(d.get("assetName"))
        if asset:
            target: tuple[str | None, dict[str, str]] = (_last_part(asset), {})
        else:
            lines = d.get("queryLines")
            query = "".join(x for x in lines if isinstance(x, str)) if isinstance(lines, list) else d.get("query")
            target = _dataset_target(query if isinstance(query, str) else "")
        targets[d["name"]] = target
        datasets.append(
            SeedDataset(
                name=d["name"],
                source_object=f"{so}#datasets[{d['name']}]",
                display_name=_str(d.get("displayName")),
                metric_view=target[0],
                columns=dict(sorted(target[1].items())),
            )
        )
    for gi, graph in enumerate(doc.get("relationshipGraphs") or []):
        if not isinstance(graph, Mapping):
            continue
        sources = {
            s["name"]: s.get("datasetName")
            for s in graph.get("sources") or []
            if isinstance(s, Mapping) and isinstance(s.get("name"), str)
        }
        for ri, r in enumerate(graph.get("relationships") or []):
            if not isinstance(r, Mapping):
                continue
            rname = _str(r.get("name")) or f"relationship_{gi}_{ri}"
            from_alias, to_alias = _str(r.get("from")), _str(r.get("to"))
            from_t = targets.get(str(sources.get(from_alias or "")), (None, {}))
            to_t = targets.get(str(sources.get(to_alias or "")), (None, {}))
            card = _cardinality(r.get("cardinality"))
            on, reason = _translate_on(_str(r.get("on")), from_alias, to_alias, from_t, to_t)
            notes = [n for n in (reason, None if card else "unknown cardinality") if n]
            acc.relationships.append(
                SeedRelationship(
                    name=_ident(rname),
                    source=acc.source,
                    source_object=f"{so}#relationshipGraphs[{gi}].relationships[{rname}]",
                    origin="dashboard",
                    status="translated" if on and card else "needs_review",
                    from_view=from_t[0],
                    to_view=to_t[0],
                    cardinality=card,
                    on=on,
                    original=_str(r.get("on")),
                    note="; ".join(notes) or None,
                )
            )
        for me in graph.get("measureExpressions") or []:
            if isinstance(me, Mapping) and _str(me.get("name")):
                acc.measures.append(
                    SeedField(
                        name=me["name"],
                        source=acc.source,
                        source_object=f"{so}#relationshipGraphs[{gi}].measureExpressions[{me['name']}]",
                        expr=_str(me.get("expression")),
                        comment="cross-dataset measure from a dashboard relationship graph",
                    )
                )
    widgets: list[SeedWidget] = []
    for page in doc.get("pages") or []:
        if not isinstance(page, Mapping):
            continue
        pname = _str(page.get("displayName")) or _str(page.get("name"))
        for li, item in enumerate(page.get("layout") or []):
            widget = item.get("widget") if isinstance(item, Mapping) else None
            if not isinstance(widget, Mapping):
                continue
            wname = _str(widget.get("name")) or f"widget_{li}"
            spec_raw = widget.get("spec")
            spec: Mapping[str, Any] = spec_raw if isinstance(spec_raw, Mapping) else {}
            frame_raw = spec.get("frame")
            frame: Mapping[str, Any] = frame_raw if isinstance(frame_raw, Mapping) else {}
            ds_names: list[str] = []
            fields: list[str] = []
            for q in widget.get("queries") or []:
                query = q.get("query") if isinstance(q, Mapping) else None
                if not isinstance(query, Mapping):
                    continue
                dsn = _str(query.get("datasetName"))
                if dsn and dsn not in ds_names:
                    ds_names.append(dsn)
                fields.extend(
                    f["name"] for f in query.get("fields") or [] if isinstance(f, Mapping) and _str(f.get("name"))
                )
            position = item.get("position")
            widgets.append(
                SeedWidget(
                    name=wname,
                    source_object=f"{so}#pages[{pname}].widgets[{wname}]",
                    page=pname,
                    title=_str(frame.get("title")),
                    widget_type=_str(spec.get("widgetType")),
                    datasets=tuple(ds_names),
                    fields=tuple(fields),
                    position=dict(position) if isinstance(position, Mapping) else None,
                )
            )
    acc.dashboards.append(
        SeedDashboard(
            name=dash_name,
            source=acc.source,
            source_object=so,
            file=rel,
            datasets=tuple(datasets),
            widgets=tuple(widgets),
        )
    )


def _parse_file(acc: _Acc, path: Path, rel: str) -> None:
    lower = path.name.lower()
    suffix = path.suffix.lower()
    if suffix in POWER_BI_EXTS or suffix in TABLEAU_EXTS:
        acc.skipped.append((rel, "original BI file: import it natively; the SDK does not parse BI files (D9)"))
        return
    if suffix not in (".yml", ".yaml", ".sql", ".json"):
        acc.skipped.append((rel, f"unsupported file type {suffix or '(none)'}"))
        return
    try:
        text = path.read_text(encoding="utf-8")
        if suffix in (".yml", ".yaml"):
            _parse_yaml(acc, text, path, rel)
        elif suffix == ".sql":
            _parse_sql(acc, text, rel)
        else:
            doc = json.loads(text)
            if isinstance(doc, Mapping) and ("datasets" in doc or "pages" in doc):
                _parse_dashboard(acc, doc, path, rel)
            elif _is_mv_doc(doc):
                _add_metric_view(acc, _name_from_file(path), doc, rel)
            else:
                lvdash = lower.endswith(".lvdash.json")
                acc.skipped.append((rel, "not a dashboard export" if lvdash else "not a dashboard or metric view"))
    except (OSError, UnicodeDecodeError, ValueError, yaml.YAMLError) as exc:
        acc.skipped.append((rel, f"error: {type(exc).__name__}: {exc}"))


# --------------------------------------------------------------------------- ingest / write / load


def _hidden(rel: Path) -> bool:
    return any(part.startswith(".") for part in rel.parts)


def ingest(dirs: Iterable[str | Path], *, base_dir: str | Path | None = None) -> Seed:
    """Read native BI import output from each directory into one ``Seed``.

    Never raises for a missing or unreadable directory: the source gets ``status: error: ...``
    and a line in ``problems``. Files are read in sorted order, so the seed is deterministic.
    """
    sources: list[SeedSource] = []
    used: set[str] = set()
    acc_all = _Acc(source="")
    problems: list[str] = []
    for raw in dirs:
        raw_s = str(raw)
        root = resolve_dir(raw_s, base_dir)
        name = _slug(root.name)
        base, n = name, 2
        while name in used:
            name, n = f"{base}_{n}", n + 1
        used.add(name)
        try:
            if not root.is_dir():
                raise FileNotFoundError("not found or not a directory")
            files = sorted(p for p in root.rglob("*") if p.is_file() and not _hidden(p.relative_to(root)))
        except OSError as exc:
            msg = str(exc) if isinstance(exc, FileNotFoundError) else f"{type(exc).__name__}: {exc}"
            sources.append(SeedSource(name=name, path=raw_s, status=f"error: {msg}"))
            problems.append(f"{raw_s}: {msg}")
            continue
        if len(files) > MAX_FILES_PER_DIR:
            problems.append(f"{raw_s}: {len(files)} files, only the first {MAX_FILES_PER_DIR} were read")
            files = files[:MAX_FILES_PER_DIR]
        acc = _Acc(source=name)
        rels = [p.relative_to(root).as_posix() for p in files]
        for p, rel in zip(files, rels, strict=True):
            _parse_file(acc, p, rel)
        found = acc.metric_views or acc.relationships or acc.dashboards or acc.measures or acc.dimensions
        sources.append(
            SeedSource(
                name=name,
                path=raw_s,
                tool=_tool_for(rels, root.name),
                status="read" if found else "empty",
                files=tuple(rels),
                skipped=tuple(acc.skipped),
            )
        )
        for key in ("metric_views", "dimensions", "measures", "relationships", "dashboards"):
            getattr(acc_all, key).extend(getattr(acc, key))
    return Seed(
        sources=tuple(sources),
        metric_views=tuple(acc_all.metric_views),
        dimensions=tuple(acc_all.dimensions),
        measures=tuple(acc_all.measures),
        relationships=tuple(acc_all.relationships),
        dashboards=tuple(acc_all.dashboards),
        problems=tuple(problems),
    )


_SEED_HEADER = (
    "# BI import SEED (B31, D9): candidates for metric view synthesis, never registered as-is.\n"
    "# Review every candidate in seed_review.md (accept / modify / reject); relationships reach\n"
    "# relationships/<domain>.yml only through relationships.merge_candidates. Generated by bi_seed.\n"
)


def _cell(value: Any) -> str:
    if value is None or value == "" or value == () or value == []:
        return ""
    if isinstance(value, list | tuple):
        value = ", ".join(str(v) for v in value)
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    if not rows:
        out.append("| none found" + " |" * len(headers))
    for row in rows:
        out.append("| " + " | ".join(_cell(v) for v in row) + " |")
    return out


def _source_markdown(seed: Seed, src: SeedSource) -> str:
    part = seed.for_source(src.name)
    lines = [
        f"# BI import seed: {src.name}",
        "",
        "Label: **seed**. Native BI import output, read as recommendations for metric view synthesis "
        "(B31, D9). Nothing here is registered as-is; synthesis records accept / modify / reject for every "
        "candidate in `seed_review.md`.",
        "",
        f"* Import directory: `{src.path}`",
        f"* Tool: {src.tool} | Status: {src.status}",
        f"* Parser formats: {FORMAT_STATUS} (B17 BI import check skipped)",
        "",
        "## Candidate metric views",
        "",
        *_table(
            ["metric view", "source table", "dimensions", "measures", "joins", "source object"],
            [
                (m.name, m.source_table, len(m.dimensions), len(m.measures), m.joins, m.source_object)
                for m in part.metric_views
            ],
        ),
        "",
        "## Candidate dimensions",
        "",
        *_table(
            ["dimension", "metric view", "expression", "source object"],
            [(d.name, d.metric_view, d.expr, d.source_object) for d in part.dimensions],
        ),
        "",
        "## Candidate measures",
        "",
        *_table(
            ["measure", "metric view", "expression", "source object"],
            [(m.name, m.metric_view or "(cross-dataset)", m.expr, m.source_object) for m in part.measures],
        ),
        "",
        "## Candidate relationships",
        "",
        *_table(
            ["name", "from", "to", "cardinality", "condition", "status", "source object"],
            [
                (
                    r.name,
                    r.from_view,
                    r.to_view,
                    r.cardinality,
                    r.on or (f"USING ({', '.join(r.using)})" if r.using else r.original),
                    r.status + (f" ({r.note})" if r.note else ""),
                    r.source_object,
                )
                for r in part.relationships
            ],
        ),
        "",
        "## Dashboard layout hints",
        "",
        *_table(
            ["dashboard", "page", "widget", "type", "title", "datasets", "fields", "source object"],
            [
                (d.name, w.page, w.name, w.widget_type, w.title, w.datasets, w.fields, w.source_object)
                for d in part.dashboards
                for w in d.widgets
            ],
        ),
        "",
        "## Skipped files",
        "",
        *_table(["file", "reason"], list(src.skipped)),
        "",
    ]
    return "\n".join(lines)


def write_seed(seed: Seed, out_dir: str | Path) -> list[Path]:
    """Write ``seed.yml`` and one ``<source>.md`` per source into ``out_dir``. Returns the paths written."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = [out / "seed.yml"]
    body = yaml.safe_dump(seed.to_dict(), sort_keys=False, allow_unicode=True, width=1000)
    written[0].write_text(_SEED_HEADER + body, encoding="utf-8")
    for src in seed.sources:
        path = out / f"{src.name}.md"
        path.write_text(_source_markdown(seed, src), encoding="utf-8")
        written.append(path)
    return written


def _tuple(value: Any) -> tuple[Any, ...]:
    return tuple(value) if isinstance(value, list | tuple) else ()


def _seed_from_dict(doc: Mapping[str, Any]) -> Seed:
    def items(key: str) -> list[Mapping[str, Any]]:
        return [x for x in doc.get(key) or [] if isinstance(x, Mapping)]

    def fld(x: Mapping[str, Any]) -> SeedField:
        return SeedField(
            name=x["name"],
            source=x.get("source", ""),
            source_object=x.get("source_object", ""),
            metric_view=x.get("metric_view"),
            expr=x.get("expr"),
            comment=x.get("comment"),
        )

    return Seed(
        sources=tuple(
            SeedSource(
                name=x["name"],
                path=x.get("path", ""),
                tool=x.get("tool", "unknown"),
                status=x.get("status", "read"),
                files=_tuple(x.get("files")),
                skipped=tuple((s.get("file", ""), s.get("reason", "")) for s in x.get("skipped") or []),
            )
            for x in items("sources")
        ),
        metric_views=tuple(
            SeedMetricView(
                name=x["name"],
                source=x.get("source", ""),
                source_object=x.get("source_object", ""),
                file=x.get("file", ""),
                source_table=x.get("source_table"),
                dimensions=_tuple(x.get("dimensions")),
                measures=_tuple(x.get("measures")),
                joins=_tuple(x.get("joins")),
                filter=x.get("filter"),
                comment=x.get("comment"),
            )
            for x in items("metric_views")
        ),
        dimensions=tuple(fld(x) for x in items("dimensions")),
        measures=tuple(fld(x) for x in items("measures")),
        relationships=tuple(
            SeedRelationship(
                name=x["name"],
                source=x.get("source", ""),
                source_object=x.get("source_object", ""),
                origin=x.get("origin", ""),
                status=x.get("status", "needs_review"),
                from_view=x.get("from"),
                to_view=x.get("to"),
                cardinality=x.get("cardinality"),
                # YAML 1.1 (PyYAML) reads a bare ``on:`` key as the boolean True.
                on=x.get("on", next((v for k, v in x.items() if k is True), None)),
                using=_tuple(x.get("using")),
                original=x.get("original"),
                note=x.get("note"),
            )
            for x in items("relationships")
        ),
        dashboards=tuple(
            SeedDashboard(
                name=x["name"],
                source=x.get("source", ""),
                source_object=x.get("source_object", ""),
                file=x.get("file", ""),
                datasets=tuple(
                    SeedDataset(
                        name=d["name"],
                        source_object=d.get("source_object", ""),
                        display_name=d.get("display_name"),
                        metric_view=d.get("metric_view"),
                        columns=dict(d.get("columns") or {}),
                    )
                    for d in x.get("datasets") or []
                ),
                widgets=tuple(
                    SeedWidget(
                        name=w["name"],
                        source_object=w.get("source_object", ""),
                        page=w.get("page"),
                        title=w.get("title"),
                        widget_type=w.get("widget_type"),
                        datasets=_tuple(w.get("datasets")),
                        fields=_tuple(w.get("fields")),
                        position=w.get("position"),
                    )
                    for w in x.get("widgets") or []
                ),
            )
            for x in items("dashboards")
        ),
        problems=_tuple(doc.get("problems")),
    )


def load_seed(path: str | Path) -> Seed:
    """Read a ``seed.yml`` written by ``write_seed`` (for synthesis review and the companion dashboard)."""
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(doc, Mapping) or doc.get("label") != SEED_LABEL:
        raise ValueError(f"{path}: not a BI import seed (label: {SEED_LABEL} missing)")
    return _seed_from_dict(doc)


def relationship_candidates(
    seed: Seed,
    *,
    rename: Mapping[str, str] | None = None,
    subdomain_of: Mapping[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Translated seed relationships as relationship-file entries for ``relationships.merge_candidates``.

    ``rename`` maps import metric view names to the SDK metric view names chosen in synthesis
    (unmapped names are kept); ``subdomain_of`` maps SDK metric view names to subdomains.
    ``needs_review`` relationships are left out; ``merge_candidates`` sets ``source: bi_import`` and
    validates each entry against the SDK metric views, rejecting the rest with a reason.
    """
    ren = dict(rename or {})
    subs = dict(subdomain_of or {})
    out: list[dict[str, Any]] = []
    for r in seed.relationships:
        if r.status != "translated" or not r.from_view or not r.to_view or not r.cardinality:
            continue
        frm, to = ren.get(r.from_view, r.from_view), ren.get(r.to_view, r.to_view)
        entry: dict[str, Any] = {"name": r.name, "from": frm, "to": to}
        if frm in subs:
            entry["from_subdomain"] = subs[frm]
        if to in subs:
            entry["to_subdomain"] = subs[to]
        entry["cardinality"] = r.cardinality
        if r.using:
            entry["using"] = list(r.using)
        elif r.on:
            on = re.sub(rf"(?<![\w`]){re.escape(r.from_view)}(?=\s*\.)", frm, r.on)
            entry["on"] = re.sub(rf"(?<![\w`]){re.escape(r.to_view)}(?=\s*\.)", to, on)
        entry["evidence"] = r.source_object
        entry["comment"] = f"BI import seed ({r.origin})"
        out.append(entry)
    return out


# --------------------------------------------------------------------------- missing import output


def needs_import_instructions(dashboard_inputs: Sequence[str] | None, seed: Seed | None) -> bool:
    """``dashboard_inputs`` are configured but no import output was found (B31 item 4)."""
    return bool(dashboard_inputs) and (seed is None or seed.is_empty)


def write_import_instructions(
    dashboard_inputs: Sequence[str],
    out_path: str | Path,
    *,
    bi_import_dirs: Sequence[str] = (),
    request_path: str = DEFAULT_PREVIEW_PATH,
) -> dict[str, str]:
    """Write ``docs/previews/bi_import.md`` (which files to import, the Genie Code steps, where to save).

    Returns the normal-priority owner request for the session status file. The build does not fail.
    """
    files = sorted(dict.fromkeys(dashboard_inputs))
    dirs = list(bi_import_dirs)
    where = (
        "one of the configured `bi_import_dirs`: " + ", ".join(f"`{d}`" for d in dirs)
        if dirs
        else "a new Volume or workspace folder, then add it to `sdk_config.json` `bi_import_dirs`"
    )
    lines = [
        "# BI import needed (B31)",
        "",
        "`dashboard_inputs` lists BI files, but no native import output was found, so metric view synthesis "
        "runs without a BI seed. The SDK does not parse BI files itself (D9). The build does not fail.",
        "",
        "## Files to import",
        "",
        *(f"* `{f}`" for f in files),
        "",
        "## Steps (Genie Code)",
        "",
        "1. For each file, use Genie Code **Import from Power BI** or **Import from Tableau** (builds metric views, "
        "an AI/BI dashboard and dashboard relationships), or `/importBI` (`.twb`, `.twbx`, `.tds`, `.tdsx`, "
        "`.pbit`, `.tmdl`; builds a metric view only).",
        f"2. Save the output in {where}: each generated metric view as YAML (`<name>.yml`) or DDL "
        "(`<name>.sql`, `CREATE VIEW ... WITH METRICS LANGUAGE YAML`), any UC relationship statements "
        "(`.sql`), and the dashboard export (`<name>.lvdash.json`).",
        "3. Rerun the supplemental context session: it writes `docs/context/bi_import/seed.yml`, which synthesis "
        "reviews as a seed (nothing from the import is registered as-is).",
        "",
    ]
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines), encoding="utf-8")
    return {
        "to": "owner",
        "path": request_path,
        "change": f"run the native BI import for {len(files)} dashboard_inputs file(s) and save the output "
        "in bi_import_dirs (steps in the file)",
        "why": "B31: the SDK uses the native import as a synthesis seed and has no BI extraction of its own",
        "priority": "normal",
    }


def _cfg_list(cfg: Any, key: str) -> list[str]:
    if hasattr(cfg, "to_dict"):
        cfg = cfg.to_dict()
    value = cfg.get(key) if isinstance(cfg, Mapping) else None
    return [str(v) for v in value] if isinstance(value, list | tuple) else []


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def ingest_from_config(
    cfg: Any,
    project_dir: str | Path,
    *,
    out_dir: str = DEFAULT_OUT_DIR,
    preview_path: str = DEFAULT_PREVIEW_PATH,
) -> dict[str, Any]:
    """Run kit entry point (plan 03): read ``bi_import_dirs``, write the seed, or the import instructions.

    ``cfg`` is the ``sdk_config.json`` mapping (or an ``SdkConfig``). Returns a summary with ``status``:
    ``no_inputs`` | ``seeded`` | ``empty`` | ``import_needed`` | ``blocked`` (every import dir unreadable),
    plus ``written``, ``requests`` and ``problems``.
    """
    root = Path(project_dir)
    dirs, inputs = _cfg_list(cfg, "bi_import_dirs"), _cfg_list(cfg, "dashboard_inputs")
    summary: dict[str, Any] = {"status": "no_inputs", "written": [], "requests": [], "problems": []}
    seed: Seed | None = None
    if dirs:
        seed = ingest(dirs, base_dir=root)
        summary["written"] = [_rel(p, root) for p in write_seed(seed, root / out_dir)]
        summary["problems"] = list(seed.problems)
        summary["counts"] = {
            k: len(getattr(seed, k)) for k in ("metric_views", "dimensions", "measures", "relationships", "dashboards")
        }
        if all(s.status.startswith("error") for s in seed.sources):
            summary["status"] = "blocked"
        else:
            summary["status"] = "empty" if seed.is_empty else "seeded"
    if needs_import_instructions(inputs, seed) and summary["status"] != "blocked":
        request = write_import_instructions(inputs, root / preview_path, bi_import_dirs=dirs, request_path=preview_path)
        summary["written"].append(preview_path)
        summary["requests"].append(request)
        summary["status"] = "import_needed"
    return summary


# --------------------------------------------------------------------------- CLI


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m genie_ontology_modeled_knowledge_sdk.bi_seed",
        description="Read native BI import output (bi_import_dirs) into docs/context/bi_import/ as a synthesis seed.",
    )
    parser.add_argument("dirs", nargs="*", help="import directories (default: sdk_config.json bi_import_dirs)")
    parser.add_argument("--project-dir", default=".", help="run project root")
    parser.add_argument("--config", default="sdk_config.json", help="config path, relative to --project-dir")
    parser.add_argument("--out", default=DEFAULT_OUT_DIR, help="seed output folder, relative to --project-dir")
    parser.add_argument("--preview", default=DEFAULT_PREVIEW_PATH, help="import instructions file")
    args = parser.parse_args(argv)
    root = Path(args.project_dir)
    cfg_path = root / args.config
    cfg: dict[str, Any] = {}
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    elif not args.dirs:
        print(f"{cfg_path}: not found and no directories given", file=sys.stderr)
        return 2
    if args.dirs:
        cfg = {**cfg, "bi_import_dirs": list(args.dirs)}
    summary = ingest_from_config(cfg, root, out_dir=args.out, preview_path=args.preview)
    print(json.dumps(summary, indent=2))
    return 1 if summary["status"] == "blocked" else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
