"""Registration dry run of metric view YAML in a scratch schema (build-2 B35).

Static checks (``mv_yaml.validate_mv``) and ``EXPLAIN`` of the rendered DDL do
not catch nested join, ``FILTER``, window measure or materialization errors:
only registration does (build-1 obs 16, platform-pattern-checks C7 / C8). The
dry run registers each rendered metric view under a scratch name in the SDK
schema, queries it once and always drops it.

Public API:

* ``scratch_name(project, view, ddl) -> str`` - ``scratch_<project>_<view>_<hash6>``.
* ``dry_run(metric_view_dir, catalog, schema, project, ws, ...) -> list[Result]`` -
  per view: render (``mv_yaml.render_ddl``), ``CREATE OR REPLACE VIEW`` under the
  scratch name, ``SELECT`` one dimension (plus window order dimensions) and every
  measure with ``MEASURE()`` and ``LIMIT 1``, then ``DROP VIEW IF EXISTS`` in
  ``finally`` (also after an error). Afterwards it sweeps
  ``scratch_<project>_*`` views older than a day.
* ``sweep(catalog, schema, project, ws, ...) -> list[str]`` - drop
  ``scratch_<project>_*`` views created before ``now - older_than``.
* ``render_report(results, ...)`` / ``write_report(results, path, ...)`` - the
  markdown report (``docs/registration/dry_run.md`` in a run project). Error
  text is redacted: the scratch catalog and schema never appear in it.

Materialization: a metric view with a ``materialization:`` block creates a
pipeline (materialized views and an ``event_log_*`` table) that ``DROP VIEW``
does not remove. By default the dry run therefore registers the view with the
block removed (``keep_materialization=False``); the static rule MV007 still
checks the block. Pass ``keep_materialization=True`` only where the caller may
clean up the pipeline objects.

CLI (console script ``gos-mv-dry-run``)::

    gos-mv-dry-run run metric_views --catalog C --schema S --project tpch \\
        --warehouse-id W --param source_catalog=samples --param source_schema=tpch \\
        --report docs/registration/dry_run.md
    gos-mv-dry-run sweep --catalog C --schema S --project tpch --warehouse-id W

``run`` exits 1 when any view has an error.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from . import mv_yaml

__all__ = [
    "Result",
    "SqlRunner",
    "dry_run",
    "main",
    "render_report",
    "scratch_name",
    "statement_runner",
    "strip_materialization",
    "sweep",
    "write_report",
]

# Runs one SQL statement and returns its rows; raises on failure.
SqlRunner = Callable[[str], list[list[Any]]]

PASS = "pass"
ERROR = "error"
DEFAULT_SWEEP_AGE = timedelta(days=1)

_IDENT_RE = re.compile(r"^[A-Za-z0-9_]+$")
_MAT_START_RE = re.compile(r"^materialization[ \t]*:")


@dataclass
class Result:
    """Outcome of one metric view: ``status`` is ``pass`` or ``error``; ``stage``
    is where it failed (``render``, ``create``, ``query``), empty on pass."""

    view: str
    scratch_name: str
    status: str
    stage: str = ""
    error: str = ""
    dropped: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ------------------------------------------------------------------ helpers


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", (name or "project").lower()).strip("_") or "project"


def _check_ident(kind: str, value: str) -> str:
    if not isinstance(value, str) or not _IDENT_RE.match(value):
        raise ValueError(f"{kind} {value!r} must match [A-Za-z0-9_]+")
    return value


def _text(value: Any) -> str:
    value = getattr(value, "value", value)
    return "" if value is None else str(value)


def _first_line(e: Exception) -> str:
    msg = str(e).strip() or type(e).__name__
    return msg.splitlines()[0][:500]


def _redact(text: str, catalog: str, schema: str) -> str:
    """Replace the scratch catalog and schema names in ``text``."""
    out = text
    pairs = ((f"{catalog}.{schema}", "<scratch_schema>"), (schema, "<scratch_schema>"), (catalog, "<catalog>"))
    for value, label in pairs:
        out = re.sub(rf"`?\b{re.escape(value)}\b`?", label, out)
    return out


def scratch_name(project: str, view: str, ddl: str) -> str:
    """``scratch_<project>_<view>_<hash6>``; the hash is over the rendered DDL."""
    digest = hashlib.sha1(ddl.encode("utf-8"), usedforsecurity=False).hexdigest()[:6]
    return f"scratch_{_slug(project)}_{_slug(view)}_{digest}"


def strip_materialization(text: str) -> str:
    """Remove the top-level ``materialization:`` block (and its indented lines)."""
    out: list[str] = []
    skipping = False
    for line in text.splitlines(keepends=True):
        if skipping:
            if not line.strip() or line[:1] in (" ", "\t"):
                continue
            skipping = False
        if _MAT_START_RE.match(line):
            skipping = True
            continue
        out.append(line)
    return "".join(out)


def _quote(name: str) -> str:
    return "`" + name.replace("`", "``") + "`"


def _query_sql(doc: Mapping[str, Any], fq: str) -> str | None:
    """``SELECT`` one dimension, the window order dimensions and every measure."""
    dims = [d["name"] for d in doc.get("dimensions") or [] if isinstance(d, Mapping) and d.get("name")]
    measures = [m for m in doc.get("measures") or [] if isinstance(m, Mapping) and m.get("name")]
    if not measures:
        return None
    selected: list[str] = dims[:1]
    for m in measures:
        windows = m.get("window") or []
        for w in windows if isinstance(windows, list) else [windows]:
            order = w.get("order") if isinstance(w, Mapping) else None
            if isinstance(order, str) and order in dims and order not in selected:
                selected.append(order)
    cols = [_quote(d) for d in selected] + [f"MEASURE({_quote(m['name'])})" for m in measures]
    group = " GROUP BY ALL" if selected else ""
    return f"SELECT {', '.join(cols)} FROM {fq}{group} LIMIT 1"


def statement_runner(ws: Any, warehouse_id: str, *, timeout_s: float = 600.0, poll_s: float = 2.0) -> SqlRunner:
    """SQL runner over the Statement Execution API; polls until a terminal state."""

    def run(sql: str) -> list[list[Any]]:
        api = ws.statement_execution
        resp = api.execute_statement(warehouse_id=warehouse_id, statement=sql, wait_timeout="30s")
        deadline = time.monotonic() + timeout_s
        while _text(getattr(getattr(resp, "status", None), "state", "")).upper() in ("PENDING", "RUNNING"):
            if time.monotonic() > deadline:
                api.cancel_execution(resp.statement_id)
                raise TimeoutError(f"statement did not finish in {timeout_s:.0f}s")
            time.sleep(poll_s)
            resp = api.get_statement(resp.statement_id)
        status = getattr(resp, "status", None)
        state = _text(getattr(status, "state", "")).upper()
        if state and state != "SUCCEEDED":
            error = getattr(status, "error", None)
            raise RuntimeError(f"{state}: {_text(getattr(error, 'message', '')) or 'statement failed'}")
        result = getattr(resp, "result", None)
        return list(getattr(result, "data_array", None) or [])

    return run


def _runner(ws: Any, warehouse_id: str | None, run_sql: SqlRunner | None) -> SqlRunner:
    if run_sql is not None:
        return run_sql
    if ws is None or not warehouse_id:
        raise ValueError("pass run_sql, or ws and warehouse_id")
    return statement_runner(ws, warehouse_id)


def _parse_ts(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        ts = value
    else:
        text = _text(value).strip().replace(" ", "T")
        if not text:
            return None
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            ts = datetime.fromisoformat(text)
        except ValueError:
            return None
    return ts if ts.tzinfo else ts.replace(tzinfo=UTC)


# --------------------------------------------------------------------- API


def sweep(
    catalog: str,
    schema: str,
    project: str,
    ws: Any = None,
    *,
    warehouse_id: str | None = None,
    run_sql: SqlRunner | None = None,
    older_than: timedelta = DEFAULT_SWEEP_AGE,
    now: datetime | None = None,
) -> list[str]:
    """Drop ``scratch_<project>_*`` views in ``catalog.schema`` created before
    ``now - older_than``; returns the dropped names (sorted)."""
    _check_ident("catalog", catalog)
    _check_ident("schema", schema)
    run = _runner(ws, warehouse_id, run_sql)
    prefix = f"scratch_{_slug(project)}_"
    cutoff = (now or datetime.now(UTC)) - older_than
    rows = run(
        f"SELECT table_name, created FROM {_quote(catalog)}.information_schema.tables "
        f"WHERE table_schema = '{schema}' AND startswith(table_name, '{prefix}')"
    )
    dropped: list[str] = []
    for row in rows:
        name, created = _text(row[0]), _parse_ts(row[1] if len(row) > 1 else None)
        if not name.startswith(prefix) or created is None or created >= cutoff:
            continue
        run(f"DROP VIEW IF EXISTS {_quote(catalog)}.{_quote(schema)}.{_quote(name)}")
        dropped.append(name)
    return sorted(dropped)


def _view_files(metric_view_dir: str | Path) -> list[Path]:
    return sorted(mv_yaml.iter_mv_files(metric_view_dir), key=lambda p: p.stem)


def dry_run(
    metric_view_dir: str | Path,
    catalog: str,
    schema: str,
    project: str,
    ws: Any = None,
    *,
    params: Mapping[str, str] | None = None,
    warehouse_id: str | None = None,
    run_sql: SqlRunner | None = None,
    keep_materialization: bool = False,
    query: bool = True,
    sweep_older_than: timedelta | None = DEFAULT_SWEEP_AGE,
) -> list[Result]:
    """Register every metric view YAML under ``metric_view_dir`` as a scratch view
    in ``catalog.schema``, query it, and always drop it.

    ``params`` supplies the YAML tokens (``source_catalog``, ``source_schema``);
    ``target_catalog`` / ``target_schema`` default to the scratch schema. One
    scratch view exists at a time; the drop runs in ``finally`` for every view.
    """
    _check_ident("catalog", catalog)
    _check_ident("schema", schema)
    run = _runner(ws, warehouse_id, run_sql)
    values = {"target_catalog": catalog, "target_schema": schema, **dict(params or {})}
    results: list[Result] = []
    for path in _view_files(metric_view_dir):
        view = path.stem
        text = path.read_text(encoding="utf-8")
        body = text if keep_materialization else strip_materialization(text)
        probe_fq = f"{_quote(catalog)}.{_quote(schema)}.{_quote('scratch_probe')}"
        try:
            ddl_probe = mv_yaml.render_ddl(body, probe_fq, values)
            name = scratch_name(project, view, ddl_probe)
            fq = f"{_quote(catalog)}.{_quote(schema)}.{_quote(name)}"
            ddl = mv_yaml.render_ddl(body, fq, values)
            doc = mv_yaml.load_mv_text(mv_yaml.strip_sdk_only_keys(mv_yaml.substitute(body, values)))
        except Exception as e:  # noqa: BLE001 - report, never raise
            results.append(Result(view, "", ERROR, "render", _redact(_first_line(e), catalog, schema)))
            continue
        result = Result(view, name, PASS)
        stage = "create"
        try:
            run(ddl)
            stage = "query"
            sql = _query_sql(doc, fq) if query else None
            if sql:
                run(sql)
        except Exception as e:  # noqa: BLE001 - report, never raise
            result.status, result.stage = ERROR, stage
            result.error = _redact(_first_line(e), catalog, schema)
        finally:
            try:
                run(f"DROP VIEW IF EXISTS {fq}")
                result.dropped = True
            except Exception as e:  # noqa: BLE001 - recorded; the sweep removes leftovers
                note = f"drop failed: {_redact(_first_line(e), catalog, schema)}"
                result.error = f"{result.error}; {note}" if result.error else note
        results.append(result)
    if sweep_older_than is not None:
        try:
            sweep(catalog, schema, project, run_sql=run, older_than=sweep_older_than)
        except Exception:  # noqa: BLE001, S110 - best effort; the next run sweeps again
            pass
    return results


def render_report(
    results: Sequence[Result], *, project: str, note: str = "", keep_materialization: bool = False
) -> str:
    """Markdown report; contains no catalog or schema names."""
    n_pass = sum(1 for r in results if r.status == PASS)
    n_err = len(results) - n_pass
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        f"# Metric View Registration Dry Run: {project}",
        "",
        f"Run: {stamp}." + (f" {note}" if note else ""),
        "",
        "Each view was registered under a scratch name in the SDK schema (`CREATE OR REPLACE VIEW ... WITH "
        "METRICS LANGUAGE YAML`), queried once (one dimension, every measure with `MEASURE()`, `LIMIT 1`) and "
        "dropped. "
        + (
            "Materialization blocks were registered too."
            if keep_materialization
            else "Materialization blocks were removed for the dry run (they create a pipeline that `DROP VIEW` "
            "leaves behind); rule MV007 checks them statically."
        ),
        "",
        f"Result: {n_pass} pass, {n_err} error, {len(results)} total.",
        "",
        "| Metric view | Result | Stage | Scratch view dropped | Error |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        err = r.error.replace("|", "\\|")
        lines.append(f"| {r.view} | {r.status} | {r.stage or '-'} | {'yes' if r.dropped else 'no'} | {err or '-'} |")
    return "\n".join(lines) + "\n"


def write_report(
    results: Sequence[Result],
    path: str | Path,
    *,
    project: str,
    note: str = "",
    keep_materialization: bool = False,
) -> str:
    """Write ``render_report`` to ``path`` (parents created); returns the path."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        render_report(results, project=project, note=note, keep_materialization=keep_materialization),
        encoding="utf-8",
    )
    return str(out)


# --------------------------------------------------------------------- CLI


def _params(pairs: Sequence[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for pair in pairs:
        key, sep, value = pair.partition("=")
        if not sep or not key:
            raise SystemExit(f"error: --param {pair!r} must be name=value")
        out[key] = value
    return out


def _workspace_client() -> Any:  # pragma: no cover - needs a workspace
    from databricks.sdk import WorkspaceClient

    return WorkspaceClient()


def _cmd_run(args: argparse.Namespace) -> int:
    results = dry_run(
        args.metric_view_dir,
        args.catalog,
        args.schema,
        args.project,
        _workspace_client(),
        params=_params(args.param),
        warehouse_id=args.warehouse_id,
        keep_materialization=args.keep_materialization,
    )
    for r in results:
        print(f"{r.view}: {r.status}" + (f" ({r.stage}: {r.error})" if r.error else ""))
    if args.report:
        write_report(results, args.report, project=args.project, keep_materialization=args.keep_materialization)
    n_err = sum(1 for r in results if r.status != PASS)
    print(f"{len(results)} metric view(s): {len(results) - n_err} pass, {n_err} error")
    return 1 if n_err or not results else 0


def _cmd_sweep(args: argparse.Namespace) -> int:
    dropped = sweep(
        args.catalog,
        args.schema,
        args.project,
        _workspace_client(),
        warehouse_id=args.warehouse_id,
        older_than=timedelta(hours=args.older_than_hours),
    )
    print(f"dropped {len(dropped)} view(s)" + (": " + ", ".join(dropped) if dropped else ""))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gos-mv-dry-run", description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "sweep"):
        p = sub.add_parser(name)
        if name == "run":
            p.add_argument("metric_view_dir", help="directory of metric view YAML (searched recursively)")
        p.add_argument("--catalog", required=True, help="catalog of the SDK schema")
        p.add_argument("--schema", required=True, help="the SDK schema (scratch views live here)")
        p.add_argument("--project", required=True, help="project name used in scratch_<project>_*")
        p.add_argument("--warehouse-id", required=True)
        if name == "run":
            p.add_argument("--param", action="append", default=[], help="token value, e.g. source_catalog=samples")
            p.add_argument("--report", help="write the markdown report here")
            p.add_argument("--keep-materialization", action="store_true", help="register materialization blocks too")
            p.set_defaults(func=_cmd_run)
        else:
            p.add_argument("--older-than-hours", type=float, default=24.0)
            p.set_defaults(func=_cmd_sweep)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
