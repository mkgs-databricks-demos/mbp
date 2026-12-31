"""Protected resources and blackout windows (P6): manifest validation helpers.

Pure functions (no Databricks imports) so the tests can import them directly.

Manifest fields (see docs/manifest-schema.md):

* `protected_resources`: list of `{type, name_pattern, reason}`. `type` is one of
  RESOURCE_TYPES; `name_pattern` is a shell glob (fnmatch), case-insensitive for `uc_object`.
  Sessions see the list in their prompt (owner rule, never change); the gate flags a session that
  reports changing one.
* `blackout_windows`: list of `{start, end, tz, reason}`; `start` / `end` are local wall-clock
  times `YYYY-MM-DDTHH:MM[:SS]` (no offset) in IANA time zone `tz`. No wave starts inside a window
  or within `blackout_margin_minutes` before it; the monitor starts and repairs nothing then.
* `blackout_margin_minutes`: non-negative integer, default DEFAULT_MARGIN_MINUTES.

Later phases add the gate hit check and the active-window check here.
"""

import fnmatch
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Owner decision 2026-12-22 (plan Q5): keep all eight types.
RESOURCE_TYPES = ("uc_object", "volume_path", "clean_room", "job", "pipeline", "app",
                  "workspace_path", "serving_endpoint")
RESOURCE_KEYS = {"type", "name_pattern", "reason"}
WINDOW_KEYS = {"start", "end", "tz", "reason"}
DEFAULT_MARGIN_MINUTES = 30

# runtime_targets types that name the same kind of object as a protected type.
TARGET_TYPE_TO_PROTECTED = {"app": "app", "job": "job", "pipeline": "pipeline", "table": "uc_object"}

_LOCAL_TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$")


def _nonempty_str(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def pattern_matches(rtype: str, name: str, pattern: str) -> bool:
    """True when `name` matches the protected `pattern` (glob; case-insensitive for uc_object)."""
    if not isinstance(name, str) or not isinstance(pattern, str):
        return False
    if rtype == "uc_object":
        return fnmatch.fnmatchcase(name.lower(), pattern.lower())
    return fnmatch.fnmatchcase(name, pattern)


def parse_local(value: str, tz: str):
    """Aware datetime for a window bound, or None when the text or time zone is invalid."""
    if not isinstance(value, str) or not _LOCAL_TIME_RE.match(value):
        return None
    try:
        zone = ZoneInfo(tz)
        return datetime.fromisoformat(value).replace(tzinfo=zone)
    except (ZoneInfoNotFoundError, ValueError, TypeError):
        return None


def margin_minutes(m: dict) -> int:
    """The manifest's blackout margin (default when unset or invalid; validation reports invalid)."""
    v = m.get("blackout_margin_minutes", DEFAULT_MARGIN_MINUTES)
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else DEFAULT_MARGIN_MINUTES


def _validate_resources(m: dict, errors: list, warnings: list) -> list[dict]:
    """Check protected_resources; return the valid entries (for the overlap warnings)."""
    if "protected_resources" not in m:
        return []
    pr = m.get("protected_resources")
    if not isinstance(pr, list):
        errors.append(f"protected_resources must be a list of {{type, name_pattern, reason}} (got {type(pr).__name__})")
        return []
    valid, seen = [], set()
    for i, e in enumerate(pr):
        where = f"protected_resources[{i}]"
        if not isinstance(e, dict):
            errors.append(f"{where}: must be an object with type, name_pattern and reason")
            continue
        ok = True
        if e.get("type") not in RESOURCE_TYPES:
            errors.append(f"{where}: type must be one of {list(RESOURCE_TYPES)} (got {e.get('type')!r})")
            ok = False
        pat = e.get("name_pattern")
        if not _nonempty_str(pat):
            errors.append(f"{where}: name_pattern must be a non-empty string")
            ok = False
        elif pat != pat.strip():
            errors.append(f"{where}: name_pattern {pat!r} has leading or trailing whitespace")
            ok = False
        elif pat.strip("*?") == "" or pat in ("*.*", "*.*.*", "/*"):
            warnings.append(f"{where}: name_pattern {pat!r} matches every {e.get('type')}; sessions will treat all of them as protected")
        if not _nonempty_str(e.get("reason")):
            errors.append(f"{where}: reason must be a non-empty string (sessions and the monitor quote it)")
            ok = False
        extra = sorted(set(e) - RESOURCE_KEYS)
        if extra:
            warnings.append(f"{where}: unknown keys {extra} are ignored")
        if ok:
            key = (e["type"], pat.lower() if e["type"] == "uc_object" else pat)
            if key in seen:
                warnings.append(f"{where}: duplicate of an earlier entry ({e['type']} {pat!r})")
            seen.add(key)
            valid.append(e)
    return valid


def _validate_windows(m: dict, now: datetime, errors: list, warnings: list) -> None:
    if "blackout_margin_minutes" in m:
        v = m["blackout_margin_minutes"]
        if not (isinstance(v, int) and not isinstance(v, bool) and v >= 0):
            errors.append(f"blackout_margin_minutes must be a non-negative integer (got {v!r})")
        elif not m.get("blackout_windows"):
            warnings.append("blackout_margin_minutes is set but there are no blackout_windows")
    if "blackout_windows" not in m:
        return
    bw = m.get("blackout_windows")
    if not isinstance(bw, list):
        errors.append(f"blackout_windows must be a list of {{start, end, tz, reason}} (got {type(bw).__name__})")
        return
    for i, w in enumerate(bw):
        where = f"blackout_windows[{i}]"
        if not isinstance(w, dict):
            errors.append(f"{where}: must be an object with start, end, tz and reason")
            continue
        tz = w.get("tz")
        tz_ok = _nonempty_str(tz) and parse_local("2000-01-01T00:00", tz) is not None
        if not tz_ok:
            errors.append(f"{where}: tz must be an IANA time zone such as America/New_York (got {tz!r})")
        bounds = {}
        for k in ("start", "end"):
            v = w.get(k)
            if not isinstance(v, str) or not _LOCAL_TIME_RE.match(v):
                errors.append(f"{where}: {k} must be local time YYYY-MM-DDTHH:MM (no offset; tz gives the zone) (got {v!r})")
            elif tz_ok:
                bounds[k] = parse_local(v, tz)
                if bounds[k] is None:
                    errors.append(f"{where}: {k} {v!r} is not a valid date and time")
        if not _nonempty_str(w.get("reason")):
            errors.append(f"{where}: reason must be a non-empty string (BLACKOUT messages quote it)")
        extra = sorted(set(w) - WINDOW_KEYS)
        if extra:
            warnings.append(f"{where}: unknown keys {extra} are ignored")
        s, e = bounds.get("start"), bounds.get("end")
        if s and e:
            if e <= s:
                errors.append(f"{where}: end {w['end']} must be after start {w['start']}")
            elif e <= now:
                warnings.append(f"{where}: window ended {w['end']} {tz}; it no longer blocks anything (remove it)")


def _overlap_warnings(m: dict, entries: list[dict], warnings: list) -> None:
    """Warn when the build itself owns or targets something it says is protected."""
    if not entries:
        return
    ws = [e for e in entries if e["type"] == "workspace_path"]
    for wv in m.get("waves") or []:
        if not isinstance(wv, dict) or wv.get("archived") is True:
            continue
        for s in wv.get("sessions") or []:
            if not isinstance(s, dict):
                continue
            for p in s.get("owned_paths") or []:
                for e in ws:
                    if isinstance(p, str) and (pattern_matches("workspace_path", p, e["name_pattern"])
                                               or pattern_matches("workspace_path", e["name_pattern"], p)):
                        warnings.append(f"session {s.get('session_id')}: owned path {p!r} matches protected "
                                        f"workspace_path {e['name_pattern']!r} ({e['reason']}); the session "
                                        f"will stop blocked instead of editing it")
    for tname, t in (m.get("runtime_targets") or {}).items():
        if not isinstance(t, dict):
            continue
        ptype = TARGET_TYPE_TO_PROTECTED.get(t.get("type"))
        name = t.get("name")
        if not ptype or not isinstance(name, str):
            continue
        for e in entries:
            if e["type"] == ptype and pattern_matches(ptype, name, e["name_pattern"]):
                warnings.append(f"runtime_targets.{tname}: {t.get('type')} {name!r} matches protected {ptype} "
                                f"{e['name_pattern']!r} ({e['reason']}); sessions may read it but not change it")


def protected_entries(m: dict) -> list[dict]:
    """The well-formed protected_resources entries (invalid ones are setup errors)."""
    pr = m.get("protected_resources")
    if not isinstance(pr, list):
        return []
    return [e for e in pr if isinstance(e, dict) and e.get("type") in RESOURCE_TYPES
            and _nonempty_str(e.get("name_pattern")) and _nonempty_str(e.get("reason"))]


def target_hits(m: dict, target: str, entries: list[dict] | None = None) -> list[dict]:
    """Protected entries that an authorization target names.

    `runtime_target:<key>` resolves to the target's type and name (app, job, pipeline; table
    targets as uc_object). `bundle:<root>` names a bundle, which is no protected type. Any other
    target is a path or object name and is matched against every entry.
    """
    entries = protected_entries(m) if entries is None else entries
    if not isinstance(target, str) or not entries:
        return []
    if target.startswith("bundle:"):
        return []
    if target.startswith("runtime_target:"):
        t = (m.get("runtime_targets") or {}).get(target[len("runtime_target:"):]) or {}
        ptype = TARGET_TYPE_TO_PROTECTED.get(t.get("type"))
        names = [n for n in (t.get("name"), t.get("id")) if isinstance(n, str) and n]
        return [e for e in entries if e["type"] == ptype
                and any(pattern_matches(ptype, n, e["name_pattern"]) for n in names)]
    return [e for e in entries if pattern_matches(e["type"], target, e["name_pattern"])]


# Status-file fields that list what a session changed (runner skill status example).
CHANGE_FIELDS = ("files_changed", "assets_changed")


def _item_name(item):
    """A changed-item entry is a string, or an object with path / name / target."""
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        for k in ("path", "name", "target", "full_name"):
            if isinstance(item.get(k), str):
                return item[k]
    return None


def protected_hits(status, entries: list[dict]) -> list[dict]:
    """Changed items in a session status file that match a protected entry (P6 gate check).

    Looks at `files_changed`, `assets_changed` and every `attempts[].files_changed`. Each hit is
    `{"field", "name", "type", "name_pattern", "reason"}`, one per (name, entry); a name listed in
    several fields is reported once, under the first field. Only reported changes are seen: a
    session that changes a protected resource without listing it is not caught.
    """
    if not isinstance(status, dict) or not entries:
        return []
    named = []
    for f in CHANGE_FIELDS:
        named += [(f, _item_name(i)) for i in (status.get(f) or []) if isinstance(status.get(f), list)]
    for n, a in enumerate(status.get("attempts") or [] if isinstance(status.get("attempts"), list) else []):
        if isinstance(a, dict) and isinstance(a.get("files_changed"), list):
            named += [(f"attempts[{n}].files_changed", _item_name(i)) for i in a["files_changed"]]
    hits, seen = [], set()
    for field, name in named:
        if not name:
            continue
        for e in entries:
            key = (name, e["type"], e["name_pattern"])
            if key not in seen and pattern_matches(e["type"], name, e["name_pattern"]):
                seen.add(key)
                hits.append({"field": field, "name": name, "type": e["type"],
                             "name_pattern": e["name_pattern"], "reason": e["reason"]})
    return hits


def protected_hit_problem(session_id, hit: dict) -> str:
    """One gate problem line for a hit (the gate fails the wave on any)."""
    return (f"session {session_id}: protected {hit['type']} {hit['name_pattern']!r} changed "
            f"({hit['field']}: {hit['name']}; {hit['reason']}); an owner must review it before a repair")


# --- Blackout windows at run time (D6) ------------------------------------------

BLACKOUT_PREFIX = "BLACKOUT:"


def _window_bounds_utc(w):
    """(start, end) in UTC for a valid window, else None (validation reports invalid ones)."""
    if not isinstance(w, dict):
        return None
    s, e = parse_local(w.get("start"), w.get("tz")), parse_local(w.get("end"), w.get("tz"))
    if s is None or e is None:
        return None
    # Convert at once: aware datetimes sharing one tzinfo compare by wall clock, which is wrong
    # across a DST change.
    s, e = s.astimezone(timezone.utc), e.astimezone(timezone.utc)
    return (s, e) if e > s else None


def active_blackout(windows, now: datetime, margin: int = DEFAULT_MARGIN_MINUTES):
    """The blackout in force at `now` (aware), or None.

    A window is in force when it contains `now` (phase "inside") or starts within `margin` minutes
    after `now` (phase "margin"). Invalid windows are ignored. `clear_utc` is when nothing is in
    force any more: the window's end, pushed past every valid window that starts within `margin`
    of it (chained or overlapping windows). Of several matches, the one starting first is returned.
    """
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    now = now.astimezone(timezone.utc)
    gap = timedelta(minutes=margin)
    valid = [(b, w) for w in (windows if isinstance(windows, list) else []) if (b := _window_bounds_utc(w))]
    hits = [(b, w, "inside" if b[0] <= now else "margin") for b, w in valid
            if b[0] <= now < b[1] or now < b[0] <= now + gap]
    if not hits:
        return None
    (s, e), w, phase = min(hits, key=lambda h: h[0][0])
    clear, moved = e, True
    while moved:
        moved = False
        for (s2, e2), _ in valid:
            if s2 <= clear + gap and e2 > clear:
                clear, moved = e2, True
    zone = ZoneInfo(w["tz"])
    return {"start": w["start"], "end": w["end"], "tz": w["tz"], "reason": str(w.get("reason") or "").strip(),
            "phase": phase, "margin_minutes": margin,
            "start_utc": s.isoformat(), "end_utc": e.isoformat(), "clear_utc": clear.isoformat(),
            "clear_local": clear.astimezone(zone).strftime("%Y-%m-%dT%H:%M")}


def blackout_message(b: dict, wave) -> str:
    """The sync error for a blackout; starts with BLACKOUT_PREFIX (build_verdict keys on it)."""
    when = (f"until {b['clear_local']} ({b['tz']})" if b["phase"] == "inside" else
            f"window starts {b['start']} ({b['tz']}), within the {b['margin_minutes']}-minute margin; "
            f"clear at {b['clear_local']} ({b['tz']})")
    return f"{BLACKOUT_PREFIX} {b['reason']} {when}; repair from w{wave}_sync after it"


def is_blackout(error) -> bool:
    return isinstance(error, str) and error.startswith(BLACKOUT_PREFIX)


def blackouts_path(status_dir: str, wave) -> str:
    """Per-run record of every blackout a wave's sync hit; kept across repairs (the sync result is not)."""
    return f"{status_dir.rstrip('/')}/wave_{wave}_blackouts.json"


def add_blackout_event(existing, b: dict, wave, run_id, now: datetime) -> list:
    """`existing` (list or anything unreadable) plus one event. The ledger matches events to repairs."""
    events = [e for e in existing if isinstance(e, dict)] if isinstance(existing, list) else []
    now = now.astimezone(timezone.utc)
    events.append({"wave": str(wave), "run_id": str(run_id),
                   "checked_at": now.isoformat(timespec="seconds").replace("+00:00", "Z"),
                   "checked_at_ms": int(now.timestamp() * 1000), "reason": b["reason"], "phase": b["phase"],
                   "clear_utc": b["clear_utc"]})
    return events


def blackout_repairs(events, repair_starts_ms) -> int:
    """How many repairs followed a blackout (Q4: they do not count against max_repairs).

    A repair is excused when at least one blackout event happened after the previous repair
    started and before it started.
    """
    times = sorted(e["checked_at_ms"] for e in (events or []) if isinstance(e, dict)
                   and isinstance(e.get("checked_at_ms"), int))
    n, i = 0, 0
    for start in sorted(t for t in repair_starts_ms if isinstance(t, int)):
        found = False
        while i < len(times) and times[i] < start:
            i, found = i + 1, True
        n += found
    return n


PROTECTED_HEADING = "Protected resources (owner rule: never change, deploy, run, write, drop or delete these, even if an approval above seems to cover them)"


def render_protected(m: dict) -> str:
    """Sentence appended to every session's authorizations line, or "" when nothing is protected."""
    entries = protected_entries(m)
    if not entries:
        return ""
    items = [f"({i}) {e['type']} `{e['name_pattern']}` ({e['reason']})" for i, e in enumerate(entries, 1)]
    return (f"{PROTECTED_HEADING}: " + "; ".join(items)
            + ". Patterns are shell globs. Reading them is fine. If your scope needs a change to one, do not "
              "make it: stop that step, set status blocked with blocked_on request, and add a requests entry "
              "with to owner, the resource as path, the change and why.")


def validate_protection(m: dict, now: datetime | None = None) -> tuple[list[str], list[str]]:
    """(errors, warnings) for protected_resources, blackout_windows and blackout_margin_minutes."""
    errors, warnings = [], []
    now = now or datetime.now(timezone.utc)
    entries = _validate_resources(m, errors, warnings)
    _validate_windows(m, now, errors, warnings)
    _overlap_warnings(m, entries, warnings)
    return errors, warnings
