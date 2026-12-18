"""Unity Catalog wikis (Beta) for source tables and metric views (build-2 B25, wave 5.6).

One wiki per source table and per metric view: a one-line description and a
body with the grain, keys and caveats from the deep EDA profiles
(``docs/data_profiles/<table>.md``, ``## Wiki inputs`` section) and the
metric view YAMLs, plus the related UC Pages as sources. Drafts are written to
``docs/previews/wikis/<object>.md`` in every mode except ``off``; only
``apply`` writes to Unity Catalog.

Draft file format (``render_draft`` / ``parse_draft``)::

    ---
    object: samples.tpch.orders          # table full name, or the metric view name
    kind: table                          # table | metric_view
    description: One line, no values.
    sources: [Order Volume, Order Status]  # related Page titles
    ---
    <markdown body sent as the wiki body>

Metric views are drafted by name only (the catalog is the environment
discriminator), so ``upsert_wikis`` qualifies them with ``catalog`` / ``schema``.

Public API:

* ``draft_wikis(profiles, metric_views, pages) -> dict[str, str]``: object key ->
  draft file text.
* ``lint_sensitive(text) -> list[str]``: findings (empty = clean). Blocks sample
  values and personal identifiers: wikis have no customer-managed key support,
  and the docs say not to put PII or regulated data in them.
* ``upsert_wikis(client, drafts, publish=False, ...) -> dict``: idempotent upsert
  in ``apply`` (second run: 0 changes). Per object: lint, then ``MANAGE`` (or
  ownership), then ``GET``; ``PATCH`` only the fields that differ. New wikis are
  ``DRAFT``; ``publish=True`` is the opt-in publish. A published wiki is never
  unpublished. A wikis API error other than 404 (feature off or no rights)
  drops the run to ``suggest`` with a warning and an owner request (D4), never
  a failure.
* ``wikis_mode(cfg, capabilities)``: the resolved ``features.previews.wikis``
  mode (``config.resolve_modes``).
* ``load_profiles(dir)``, ``load_metric_views(dir)``, ``write_drafts(drafts, project_dir)``,
  ``render_draft``, ``parse_draft``, ``WikisClient`` (protocol), ``RestWikisClient(ws)``.

``COMMENT ON`` is kept: wikis and comments do not sync, and Genie and
``information_schema`` read the comments, so the metric view YAML ``comment``
and table comments stay the source for those. B17 C14: ``CREATE OR REPLACE
VIEW`` drops a metric view's wiki, so the upsert runs after every registration,
from the committed drafts.

REST shapes (B17 C13): ``GET /api/2.0/knowledge/tables/<full_name>/page`` (404
``NOT_FOUND`` = no wiki, also for a missing table); ``PATCH`` the same path with
``update_mask`` (required) and ``{"description", "body", "state"}``.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol, runtime_checkable
from urllib.parse import quote

import yaml

__all__ = [
    "WIKIS_DIR",
    "KINDS",
    "STATES",
    "MAX_DESCRIPTION",
    "WikiDraft",
    "WikisClient",
    "RestWikisClient",
    "WikiFeatureError",
    "draft_wikis",
    "render_draft",
    "parse_draft",
    "lint_sensitive",
    "lint_drafts",
    "load_profiles",
    "load_metric_views",
    "write_drafts",
    "upsert_wikis",
    "wikis_mode",
]

WIKIS_DIR = "docs/previews/wikis"
KINDS = ("table", "metric_view")
STATES = ("DRAFT", "PUBLISHED")
MAX_DESCRIPTION = 200

_FRONT_MATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
_HEADING = re.compile(r"^##[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
_PROFILE_TITLE = re.compile(r"^#[ \t]+Profile:[ \t]*`?([^`\s]+)`?", re.MULTILINE)
_FULL_NAME = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")
_VIEW_NAME = re.compile(r"^[A-Za-z0-9_-]+$")
_PLACEHOLDER_PREFIX = re.compile(r"^(?:\$\{[^}]+\}\.)+")


# --------------------------------------------------------------------------- model


@dataclass(frozen=True)
class WikiDraft:
    """One wiki draft: the object it documents and the text sent to the wikis API."""

    object: str
    kind: str
    description: str
    body: str
    sources: tuple[str, ...] = field(default=())


def render_draft(d: WikiDraft) -> str:
    """Draft file text (front matter + body). Deterministic."""
    meta = {"object": d.object, "kind": d.kind, "description": d.description, "sources": list(d.sources)}
    front = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000).strip()
    return f"---\n{front}\n---\n{d.body.strip()}\n"


def parse_draft(text: str, *, key: str | None = None) -> WikiDraft:
    """Parse a draft file. Raises ``ValueError`` on a missing or invalid front matter."""
    m = _FRONT_MATTER.match(text or "")
    if not m:
        raise ValueError(f"wiki draft {key or '(unnamed)'}: missing front matter")
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, Mapping):
        raise ValueError(f"wiki draft {key or '(unnamed)'}: front matter must be a mapping")
    obj = str(meta.get("object") or key or "").strip()
    kind = str(meta.get("kind") or "").strip()
    if not obj:
        raise ValueError("wiki draft: 'object' is required")
    if kind not in KINDS:
        raise ValueError(f"wiki draft {obj}: kind must be one of {list(KINDS)}, got {kind!r}")
    sources = meta.get("sources") or []
    if not isinstance(sources, list):
        sources = [sources]
    return WikiDraft(
        object=obj,
        kind=kind,
        description=str(meta.get("description") or "").strip(),
        body=text[m.end() :].strip(),
        sources=tuple(str(s) for s in sources),
    )


# --------------------------------------------------------------------------- sensitive lint

# (rule, pattern). Each finding names the rule and the line, never the matched value.
_LINT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("email address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("US social security number", re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")),
    (
        "phone number",
        re.compile(r"(?<![\w-])(?:\+?\d{1,3}[-. ])?\(?\d{2,3}\)?[-. ]\d{3}[-. ]\d{3,4}(?:[-. ]\d{4})?(?![\w-])"),
    ),
    ("payment card number", re.compile(r"(?<!\d)\d{4}([ -]?)\d{4}\1\d{4}\1\d{1,7}(?!\d)")),
    ("IP address", re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")),
    ("long numeric identifier", re.compile(r"(?<![\d,.])\d{9,}(?![\d,.])")),
    ("record identifier value", re.compile(r"\b[A-Za-z]+#\d{3,}\b")),
    (
        "personal identifier value",
        re.compile(
            r"\b(?:member|patient|subscriber|employee|customer|account|person|user|mrn|ssn|npi|passport)"
            r"[ _-]?(?:id|number|no|num|key)?\s*[:=#]\s*['\"`]?[A-Za-z]{0,4}\d",
            re.IGNORECASE,
        ),
    ),
    ("date of birth value", re.compile(r"\b(?:dob|date of birth|birth[ _]?date)\b\s*[:=]?\s*\d", re.IGNORECASE)),
    (
        "sample values",
        re.compile(
            r"\b(?:sample|example|top)[ _-]+(?:values?|rows?|records?)\b|\bvalue distributions?\b",
            re.IGNORECASE,
        ),
    ),
)


def lint_sensitive(text: str) -> list[str]:
    """Findings for sample values and personal identifiers in wiki text; empty = clean.

    One finding per rule and line, as ``line <n>: <rule>``; the matched value is
    never echoed (the finding itself must not leak it).
    """
    findings: list[str] = []
    for n, line in enumerate((text or "").splitlines(), start=1):
        for rule, rx in _LINT_RULES:
            if rx.search(line):
                findings.append(f"line {n}: {rule}")
    return findings


def lint_drafts(drafts: Mapping[str, str]) -> dict[str, list[str]]:
    """``lint_sensitive`` over every draft (front matter included); only drafts with findings."""
    out: dict[str, list[str]] = {}
    for key in sorted(drafts):
        found = lint_sensitive(drafts[key])
        if found:
            out[key] = found
    return out


# --------------------------------------------------------------------------- inputs


def _sections(text: str) -> dict[str, str]:
    """``## Heading`` -> section text (lower-case heading keys)."""
    out: dict[str, str] = {}
    matches = list(_HEADING.finditer(text or ""))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[m.group(1).strip().lower()] = text[m.end() : end].strip()
    return out


def _bullets(section: str) -> list[str]:
    return [ln.strip()[2:].strip() for ln in section.splitlines() if ln.strip().startswith(("* ", "- "))]


def _table_rows(section: str) -> list[dict[str, str]]:
    lines = [ln.strip() for ln in section.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return []
    header = [c.strip().lower() for c in lines[0].strip("|").split("|")]
    rows = []
    for ln in lines[2:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        rows.append(dict(zip(header, cells, strict=False)))
    return rows


def _field(text: str, label: str) -> str:
    """Value of ``<label>: value`` up to the next `` | `` or line end."""
    m = re.search(rf"\b{re.escape(label)}[ \t]*:[ \t]*([^|\n]*)", text, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def _one_line(text: str, limit: int = MAX_DESCRIPTION) -> str:
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[: limit - 3].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "..."


def _short(name: str) -> str:
    """Last name segment, without ``${...}.`` placeholders or backticks."""
    name = _PLACEHOLDER_PREFIX.sub("", str(name or "").strip())
    return name.split(".")[-1].strip("`").lower()


@dataclass(frozen=True)
class _Profile:
    table: str
    grain: str = ""
    primary_key: str = ""
    role: str = ""
    cadence: str = ""
    description: str = ""
    caveats: tuple[str, ...] = ()
    keys: tuple[str, ...] = ()


def _parse_profile(text: str) -> _Profile | None:
    m = _PROFILE_TITLE.search(text or "")
    if not m:
        return None
    secs = _sections(text)
    head = text[: text.find("\n## ")] if "\n## " in text else text
    primary = re.sub(r"\s*\(.*$", "", _field(head, "Primary key")).strip()
    cadence = re.split(r"\s+\(|;", _field(head, "Update cadence"), maxsplit=1)[0].strip()
    inputs = secs.get("wiki inputs", "")
    description, caveats = "", []
    for b in _bullets(inputs):
        label, _, value = b.partition(":")
        if label.strip().lower() == "description":
            description = value.strip()
        elif label.strip().lower() in ("caveat", "caveats") and value.strip():
            caveats.append(value.strip())
    if not inputs:
        caveats = _bullets(secs.get("data quality flags", ""))
    keys = []
    for row in _table_rows(secs.get("keys and joins", "")):
        col = row.get("column", "").strip("`")
        if not col:
            continue
        ref = row.get("references", "")
        card = row.get("verified_cardinality", "")
        keys.append(f"`{col}`: {ref}" + (f" ({card})" if card else ""))
    return _Profile(
        table=m.group(1).strip(),
        grain=_field(head, "Grain"),
        primary_key=primary,
        role=_field(head, "Role"),
        cadence=cadence,
        description=description,
        caveats=tuple(caveats),
        keys=tuple(keys),
    )


def load_profiles(profiles_dir: str | Path) -> dict[str, str]:
    """``docs/data_profiles/*.md`` (except ``data_model_summary.md``): file stem -> text."""
    root = Path(profiles_dir)
    if not root.is_dir():
        return {}
    return {
        p.stem: p.read_text(encoding="utf-8")
        for p in sorted(root.glob("*.md"))
        if p.name.lower() not in ("data_model_summary.md", "index.md", "readme.md")
    }


def load_metric_views(metric_views_dir: str | Path) -> dict[str, dict[str, Any]]:
    """Metric view name -> parsed YAML (plus ``subdomain``), from ``manifest.json`` + YAMLs.

    ``yaml_path`` in the manifest is relative to the bundle root (the parent of
    ``metric_views/``), as in ``relationships.load_metric_views``.
    """
    root = Path(metric_views_dir)
    manifest = root / "manifest.json"
    if not manifest.is_file():
        return {}
    out: dict[str, dict[str, Any]] = {}
    for entry in json.loads(manifest.read_text(encoding="utf-8")):
        path = root.parent / entry["yaml_path"]
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}
        doc = dict(doc or {})
        doc.setdefault("subdomain", entry.get("subdomain"))
        out[entry["name"]] = doc
    return out


def _page_title(page: Any) -> str:
    if isinstance(page, Mapping):
        return str(page.get("term") or page.get("title") or page.get("display_name") or "").strip()
    return str(getattr(page, "term", "") or "").strip()


def _page_tables(page: Any) -> set[str]:
    if isinstance(page, Mapping):
        tables = page.get("source_tables") or []
    else:
        from . import pages as _pages

        tables = _pages.source_tables(page)
    return {str(t).strip().lower() for t in tables if str(t).strip()}


def _page_text(page: Any) -> str:
    if isinstance(page, Mapping):
        return " ".join(str(page.get(k) or "") for k in ("data_usage", "body", "metric_views"))
    return str(getattr(page, "data_usage", "") or "")


def _related_pages(
    pages: Iterable[Any], *, table: str | None, views: Iterable[str], tables: Iterable[str]
) -> list[str]:
    """Titles of pages related to a table or a metric view.

    A page relates to a table when its ``Source tables:`` line lists it or its
    Data usage text names the table's full name; to a metric view when it names
    the view or one of the view's source tables (``<schema>.<table>`` suffix).
    """
    view_names = {v.lower() for v in views}
    short_tables = {_short(t) for t in tables if _short(t)}
    titles = set()
    for page in pages:
        title = _page_title(page)
        if not title:
            continue
        ptables = _page_tables(page)
        pshort = {_short(t) for t in ptables}
        text = _page_text(page).lower()
        if table:
            full = table.lower()
            if full in ptables or re.search(rf"(?<![\w.]){re.escape(full)}(?![\w])", text):
                titles.add(title)
            continue
        if short_tables & pshort:
            titles.add(title)
        elif any(re.search(rf"(?<![\w.]){re.escape(v)}(?!\w)", text) for v in view_names):
            titles.add(title)
        elif any(re.search(rf"\w\.{re.escape(s)}(?![\w.])", text) for s in short_tables):
            titles.add(title)
    return sorted(titles, key=str.lower)


def _join_lines(joins: Any, depth: int = 0) -> tuple[list[str], bool]:
    lines: list[str] = []
    one_to_many = False
    for j in joins or []:
        if not isinstance(j, Mapping):
            continue
        card = str(j.get("cardinality") or "many_to_one")
        one_to_many = one_to_many or card == "one_to_many"
        lines.append(f"{'  ' * depth}* `{j.get('name', '')}`: `{_short(j.get('source', ''))}` ({card})")
        sub, sub_otm = _join_lines(j.get("joins"), depth + 1)
        lines += sub
        one_to_many = one_to_many or sub_otm
    return lines, one_to_many


def _names(items: Any) -> list[str]:
    return [str(i.get("name")) for i in items or [] if isinstance(i, Mapping) and i.get("name")]


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", " ".join((text or "").split())) if s.strip()]


def _section(title: str, lines: list[str]) -> list[str]:
    return ["", f"## {title}", *lines] if lines else []


def _table_draft(p: _Profile, pages: list[Any]) -> WikiDraft:
    role = p.role.lower()
    description = p.description or _one_line(
        f"{role.capitalize() + ' table' if role else 'Table'}: {p.grain or 'grain not profiled'}."
    )
    grain = [f"* {p.grain[:1].upper() + p.grain[1:]}." if p.grain else "* Grain not profiled."]
    if p.primary_key:
        grain.append(f"* Primary key: `{p.primary_key}` (verified in deep EDA).")
    if p.role:
        grain.append(f"* Role: {role}.")
    if p.cadence:
        grain.append(f"* Update cadence: {p.cadence}.".replace("..", "."))
    sources = _related_pages(pages, table=p.table, views=(), tables=())
    body = [_one_line(description)]
    body += _section("Grain", grain)
    body += _section("Keys and joins", [f"* {k}" for k in p.keys])
    body += _section("Caveats", [f"* {c}" for c in p.caveats])
    body += _section("Sources", [f"* Page: {s}" for s in sources])
    return WikiDraft(
        object=p.table, kind="table", description=_one_line(description), body="\n".join(body), sources=tuple(sources)
    )


def _mv_draft(name: str, doc: Mapping[str, Any], profiles: Mapping[str, _Profile], pages: list[Any]) -> WikiDraft:
    sentences = _sentences(str(doc.get("comment") or ""))
    description = _one_line(sentences[0] if sentences else f"Metric view {name}.")
    source = _short(doc.get("source", ""))
    prof = profiles.get(source)
    join_lines, one_to_many = _join_lines(doc.get("joins"))
    tables = [source] + [ln.split("`")[3] for ln in join_lines if ln.count("`") >= 4]
    grain = [f"* Source table: `{source}`" + (f" ({prof.grain})." if prof and prof.grain else ".")]
    if doc.get("subdomain"):
        grain.append(f"* Subdomain: {doc['subdomain']}.")
    dims, measures = _names(doc.get("dimensions")), _names(doc.get("measures"))
    if dims:
        grain.append("* Dimensions: " + ", ".join(f"`{d}`" for d in dims) + ".")
    if measures:
        grain.append("* Measures: " + ", ".join(f"`{m}`" for m in measures) + ".")
    caveats = sentences[1:]
    if one_to_many:
        caveats.append("Has `one_to_many` joins: not a query-time join input.")
    sources = _related_pages(pages, table=None, views=[name], tables=tables)
    body = [description]
    body += _section("Grain", grain)
    body += _section("Joins", join_lines)
    body += _section("Caveats", [f"* {c}" for c in caveats])
    body += _section("Sources", [f"* Page: {s}" for s in sources])
    return WikiDraft(
        object=name, kind="metric_view", description=description, body="\n".join(body), sources=tuple(sources)
    )


def draft_wikis(
    profiles: Mapping[str, str],
    metric_views: Mapping[str, Mapping[str, Any]],
    pages: Iterable[Any] = (),
) -> dict[str, str]:
    """Draft one wiki per profiled source table and per metric view.

    ``profiles``: any key -> profile markdown (``load_profiles``); the key used in
    the result is the profile's ``# Profile: <catalog.schema.table>`` name.
    ``metric_views``: view name -> parsed YAML (``load_metric_views``).
    ``pages``: glossary ``pages.Term`` objects or mappings with ``term`` and
    ``source_tables``. Returns object key -> draft file text, sorted by key.
    """
    page_list = list(pages or [])
    parsed = [p for p in (_parse_profile(t) for t in profiles.values()) if p is not None]
    by_short = {_short(p.table): p for p in parsed}
    drafts: dict[str, WikiDraft] = {p.table: _table_draft(p, page_list) for p in parsed}
    for name, doc in metric_views.items():
        drafts[name] = _mv_draft(name, doc or {}, by_short, page_list)
    return {k: render_draft(drafts[k]) for k in sorted(drafts)}


def write_drafts(drafts: Mapping[str, str], project_dir: str | Path) -> list[str]:
    """Write ``docs/previews/wikis/<object>.md`` per draft; return the relative paths."""
    root = Path(project_dir)
    folder = root / WIKIS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for key in sorted(drafts):
        if not (_FULL_NAME.match(key) or _VIEW_NAME.match(key)):
            raise ValueError(f"wiki draft key {key!r} is not a table full name or metric view name")
        path = folder / f"{key}.md"
        path.write_text(drafts[key], encoding="utf-8")
        paths.append(str(path.relative_to(root)))
    return paths


# --------------------------------------------------------------------------- client


class WikiFeatureError(RuntimeError):
    """The wikis API answered with an error that means "feature off or no rights"."""


@runtime_checkable
class WikisClient(Protocol):
    """What ``upsert_wikis`` needs. ``get`` returns ``None`` when there is no wiki."""

    def get(self, full_name: str) -> dict[str, Any] | None: ...

    def update(self, full_name: str, payload: dict[str, Any], update_mask: list[str]) -> dict[str, Any]: ...

    def has_manage(self, full_name: str) -> bool: ...


def _is_not_found(e: Exception) -> bool:
    text = f"{type(e).__name__} {e}".lower()
    return any(k in text for k in ("not_found", "notfound", "404", "no page found", "was not found"))


class RestWikisClient:
    """``WikisClient`` over a ``databricks.sdk.WorkspaceClient`` (raw REST, B17 C13)."""

    def __init__(self, ws: Any, principal: str | None = None) -> None:
        self.ws = ws
        self._principal = principal

    @staticmethod
    def _path(full_name: str) -> str:
        if not _FULL_NAME.match(full_name):
            raise ValueError(f"not a table full name: {full_name!r}")
        return f"/api/2.0/knowledge/tables/{quote(full_name, safe='.')}/page"

    def get(self, full_name: str) -> dict[str, Any] | None:
        path = self._path(full_name)
        try:
            resp = self.ws.api_client.do("GET", path)
        except Exception as e:  # noqa: BLE001 - classified below
            if _is_not_found(e):
                return None
            raise WikiFeatureError(str(e).splitlines()[0][:300] if str(e) else type(e).__name__) from e
        return dict(resp or {})

    def update(self, full_name: str, payload: dict[str, Any], update_mask: list[str]) -> dict[str, Any]:
        path = self._path(full_name)
        try:
            resp = self.ws.api_client.do("PATCH", path, query={"update_mask": ",".join(update_mask)}, body=payload)
        except Exception as e:  # noqa: BLE001 - classified by the caller
            if _is_not_found(e):
                raise LookupError(f"table {full_name} was not found") from e
            raise WikiFeatureError(str(e).splitlines()[0][:300] if str(e) else type(e).__name__) from e
        return dict(resp or {})

    def principal(self) -> str:
        if self._principal is None:
            self._principal = str(getattr(self.ws.current_user.me(), "user_name", "") or "")
        return self._principal

    def has_manage(self, full_name: str) -> bool:
        """``MANAGE`` (effective, so inherited from schema or catalog) or ownership of the table, schema or catalog.

        Ownership through a group is not resolved: that returns ``False`` and the
        object is skipped with an owner request (conservative).
        """
        me = self.principal()
        if not me or not _FULL_NAME.match(full_name):
            return False
        catalog, schema, _ = full_name.split(".")
        try:
            owners = [
                getattr(self.ws.tables.get(full_name), "owner", None),
                getattr(self.ws.schemas.get(f"{catalog}.{schema}"), "owner", None),
                getattr(self.ws.catalogs.get(catalog), "owner", None),
            ]
        except Exception:  # noqa: BLE001 - unreadable: no MANAGE evidence
            return False
        if me in owners:
            return True
        try:
            resp = self.ws.api_client.do(
                "GET",
                f"/api/2.1/unity-catalog/effective-permissions/table/{quote(full_name, safe='.')}",
                query={"principal": me},
            )
        except Exception:  # noqa: BLE001
            return False
        for assignment in (resp or {}).get("privilege_assignments") or []:
            for priv in assignment.get("privileges") or []:
                if str(priv.get("privilege", "")).upper() == "MANAGE":
                    return True
        return False


# --------------------------------------------------------------------------- upsert


def _qualify(key: str, kind: str, catalog: str | None, schema: str | None) -> str | None:
    if _FULL_NAME.match(key):
        return key
    if kind == "metric_view" and _VIEW_NAME.match(key) and catalog and schema:
        full = f"{catalog}.{schema}.{key}"
        return full if _FULL_NAME.match(full) else None
    return None


_ENABLE_CHANGE = "enable the wikis preview (or grant the rights it needs), then re-run plan 07b"


def _request(change: str, why: str, priority: str = "normal") -> dict[str, str]:
    return {"to": "owner", "feature": "wikis", "change": change, "why": why, "priority": priority}


def upsert_wikis(
    client: WikisClient,
    drafts: Mapping[str, str],
    publish: bool = False,
    *,
    catalog: str | None = None,
    schema: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Upsert the drafts as UC wikis (``apply`` mode). Never raises on API errors.

    ``catalog`` / ``schema`` qualify metric view drafts (the metric view schema of
    the target). New wikis are ``DRAFT`` unless ``publish``; an existing wiki is
    updated only where ``description`` or ``body`` differ (and ``state`` only to
    publish), so a second run reports 0 changes. ``dry_run`` reads only.

    Returns ``{"mode", "results": [{object, full_name, action, state, reason}],
    "changes", "warnings", "requests"}``; ``action`` is ``created``, ``updated``,
    ``unchanged``, ``would_create``, ``would_update``, ``blocked`` (lint), or
    ``skipped``. A wikis API error other than 404 stops the run in ``suggest``.
    """
    target_state = "PUBLISHED" if publish else "DRAFT"
    results: list[dict[str, Any]] = []
    warnings: list[str] = []
    requests: list[dict[str, str]] = []
    mode = "apply"
    no_manage: list[str] = []

    def add(obj: str, full: str | None, action: str, state: str = "", reason: str = "") -> None:
        results.append({"object": obj, "full_name": full or "", "action": action, "state": state, "reason": reason})

    for key in sorted(drafts):
        if mode != "apply":
            add(key, None, "skipped", reason="wikis API unavailable: run dropped to suggest")
            continue
        try:
            draft = parse_draft(drafts[key], key=key)
        except ValueError as e:
            add(key, None, "skipped", reason=str(e))
            continue
        findings = lint_sensitive(drafts[key])
        if findings:
            add(key, None, "blocked", reason="sensitive lint: " + "; ".join(findings))
            warnings.append(f"wikis: {key} blocked by the sensitive-data lint ({len(findings)} findings)")
            continue
        full = _qualify(draft.object, draft.kind, catalog, schema)
        if full is None:
            add(key, None, "skipped", reason="no full name (metric views need catalog and schema)")
            continue
        if not client.has_manage(full):
            no_manage.append(full)
            add(key, full, "skipped", reason="no MANAGE or ownership on the table, schema or catalog")
            continue
        try:
            current = client.get(full)
        except WikiFeatureError as e:
            mode = "suggest"
            msg = f"wikis: API error on {full} ({e}); feature off or no rights, using suggest"
            warnings.append(msg)
            requests.append(_request(_ENABLE_CHANGE, msg))
            add(key, full, "skipped", reason=str(e))
            continue
        payload = {"description": draft.description, "body": draft.body}
        if current is None:
            mask, payload["state"], action = ["body", "description", "state"], target_state, "created"
        else:
            mask = [f for f in ("body", "description") if (current.get(f) or "").strip() != payload[f].strip()]
            state = str(current.get("state") or "").upper()
            if publish and state != "PUBLISHED":
                mask.append("state")
                payload["state"] = "PUBLISHED"
            if not mask:
                add(key, full, "unchanged", state=state)
                continue
            payload = {f: payload[f] for f in mask}
            action = "updated"
        if dry_run:
            add(key, full, f"would_{action[:-1]}", state=payload.get("state", ""))
            continue
        try:
            resp = client.update(full, payload, mask)
        except LookupError as e:
            add(key, full, "skipped", reason=str(e))
            continue
        except WikiFeatureError as e:
            mode = "suggest"
            msg = f"wikis: update of {full} failed ({e}); feature off or no rights, using suggest"
            warnings.append(msg)
            requests.append(_request(_ENABLE_CHANGE, msg))
            add(key, full, "skipped", reason=str(e))
            continue
        add(key, full, action, state=str((resp or {}).get("state") or payload.get("state") or ""))

    if no_manage:
        requests.append(
            _request(
                "grant MANAGE (or ownership) to the run identity on: " + ", ".join(sorted(no_manage)),
                "wikis need MANAGE or ownership on the table, schema or catalog",
            )
        )
    changes = sum(1 for r in results if r["action"] in ("created", "updated"))
    return {"mode": mode, "results": results, "changes": changes, "warnings": warnings, "requests": requests}


def wikis_mode(cfg: Any, capabilities: Any = None) -> str:
    """Resolved mode of ``features.previews.wikis`` (``off | suggest | apply``), per D4."""
    from .config import resolve_modes

    return str(resolve_modes(cfg, capabilities)["features"]["wikis"]["mode"])
