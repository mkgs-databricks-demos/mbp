"""Tick journal (`<status_dir>/monitor/journal.json`, schema L300-02 section 1). Written only by C14
(monitor_act.py) and, once, by monitor_ctl.py start.

* atomic writes: a `.tmp` file next to the journal, then os.replace (a stale `.tmp` is ignored on read);
* `actions`, `escalations` and `spikes` are append-only; ids are monotonic (a-0001, e-0001, s-0001);
* an existing escalation may only gain `reminded_at`, `answered_*`, `answer`, `via` and `closed_at`.
Plain Python.
"""

import copy
import json
import os
from datetime import datetime, timezone

APPEND_ONLY = ("actions", "escalations", "spikes", "frames")
ESCALATION_UPDATABLE = ("reminded_at", "answered_at", "answer", "answered_by", "via", "closed_at")


def now_iso(now=None) -> str:
    return (now or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def journal_path(build_root: str, manifest: dict) -> str:
    return os.path.join(build_root, manifest["status_dir"], "monitor", "journal.json")


def load(path: str):
    """The journal, or None when there is none. An unreadable journal raises (fail closed)."""
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        return json.load(f)


def next_id(items, prefix: str) -> str:
    n = 0
    for it in items or []:
        try:
            n = max(n, int(str(it.get("id", "")).split("-")[-1]))
        except ValueError:
            continue
    return f"{prefix}-{n + 1:04d}"


def check_append_only(old: dict, new: dict) -> list:
    """Problems when `new` rewrites history in `old` (append-only lists, escalation fields)."""
    problems = []
    for key in APPEND_ONLY:
        o, n = (old or {}).get(key) or [], (new or {}).get(key) or []
        if len(n) < len(o):
            problems.append(f"{key}: {len(o) - len(n)} entr(y/ies) removed")
            continue
        for a, b in zip(o, n):
            if key == "escalations":
                changed = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
                bad = sorted(changed - set(ESCALATION_UPDATABLE))
                if bad:
                    problems.append(f"escalation {a.get('id')}: fields {bad} changed")
            elif a != b:
                problems.append(f"{key}: entry {a.get('id')} changed")
    return problems


def save(path: str, old, new: dict) -> None:
    """Write `new` atomically after checking it only appends to `old`."""
    problems = check_append_only(old or {}, new)
    if problems:
        raise ValueError("journal rewrite refused: " + "; ".join(problems))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(new, f, indent=2, default=str)
    os.replace(tmp, path)


def copy_of(journal) -> dict:
    return copy.deepcopy(journal or {})
