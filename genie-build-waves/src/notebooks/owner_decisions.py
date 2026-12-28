"""Owner decisions recorded in Git (backlog item 10, W1; design L200-03 3.4, schema L300-02 section 4).

`<build_root>/<plans_dir>/owner_decisions.json` is a JSON array, tracked on the build branch, so a
decision that changes a wave's outcome no longer needs a hand edit of a status file in the workspace.
A repair from `w<w>_sync` pulls it in.

Kinds applied by the gate and the integrator, for entries of the current build only:
* pass_deferred   {wave, session_id}  the session counts as pass (reported `deferred`, never plain pass)
* waive_check     {wave, check}       a failing check of that name is reported `waived`, not a failure
* waive_gate_line {wave, gate_line}   the same for the check reporting that gate line
* level5          applied by the action it records (C14), never by the gate

An entry applies when its `build` equals the manifest's build label (build_ledger.build_label; both
empty counts as equal), it is not superseded by a later entry (`supersedes`), and `expires_build` is
not the current build. Plain Python, no Spark or dbutils.
"""

import json
import os

FILE_NAME = "owner_decisions.json"
GATE_KINDS = ("pass_deferred", "waive_check", "waive_gate_line")
KINDS = GATE_KINDS + ("level5",)
DECIDED_BY = ("owner", "monitor_level5")
REQUIRED = ("id", "at", "wave", "decision", "reason", "decided_by")


def decisions_path(build_root: str, manifest: dict) -> str:
    return os.path.join(build_root, manifest.get("plans_dir") or "docs/plans", FILE_NAME)


def load_decisions(path: str):
    """(entries, errors). A missing file is no decisions; anything but a JSON array is an error."""
    if not os.path.isfile(path):
        return [], []
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        return [], [f"{FILE_NAME}: unreadable ({type(e).__name__}: {str(e)[:200]})"]
    if not isinstance(data, list):
        return [], [f"{FILE_NAME}: must be a JSON array of decision entries"]
    return data, []


def _same_build(a, b) -> bool:
    return str(a or "").strip() == str(b or "").strip()


def validate_decisions(entries, manifest: dict, build=None):
    """(errors, warnings) for the decision entries against the manifest and the current build."""
    errors, warnings = [], []
    waves = {str(w.get("wave_id")): {str(s.get("session_id")) for s in w.get("sessions") or []}
             for w in manifest.get("waves") or []}
    ids = set()
    for i, e in enumerate(entries or []):
        where = f"{FILE_NAME}[{i}]"
        if not isinstance(e, dict):
            errors.append(f"{where} must be an object")
            continue
        missing = [f for f in REQUIRED if e.get(f) in (None, "")]
        if missing:
            errors.append(f"{where}: missing {', '.join(missing)}")
        did = e.get("id")
        if did in ids:
            errors.append(f"{where}: duplicate id {did!r}")
        ids.add(did)
        kind = e.get("decision")
        if kind not in KINDS:
            errors.append(f"{where}: decision must be one of {list(KINDS)}")
        if e.get("decided_by") not in DECIDED_BY:
            errors.append(f"{where}: decided_by must be one of {list(DECIDED_BY)}")
        wave = str(e.get("wave")) if e.get("wave") is not None else None
        if wave is not None and wave not in waves:
            errors.append(f"{where}: wave {wave!r} is not in the manifest")
        sid = e.get("session_id")
        if kind == "pass_deferred" and not sid:
            errors.append(f"{where}: pass_deferred needs session_id")
        if sid and wave in waves and str(sid) not in waves[wave]:
            errors.append(f"{where}: session {sid!r} is not in wave {wave}")
        if kind == "waive_check" and not e.get("check"):
            errors.append(f"{where}: waive_check needs check")
        if kind == "waive_gate_line" and not e.get("gate_line"):
            errors.append(f"{where}: waive_gate_line needs gate_line")
        if kind == "level5" or e.get("decided_by") == "monitor_level5":
            if kind != "level5" or e.get("decided_by") != "monitor_level5":
                errors.append(f"{where}: level5 decisions are decided_by monitor_level5, and only they are")
            if not e.get("frame_id") or not e.get("policy_kind"):
                errors.append(f"{where}: a level5 decision needs frame_id and policy_kind (written by C14)")
        if build is not None and not _same_build(e.get("build"), build):
            warnings.append(f"{where} ({did}): for build {e.get('build')!r}, not the current build: inactive")
        elif build is not None and e.get("expires_build") and _same_build(e.get("expires_build"), build):
            warnings.append(f"{where} ({did}): expired at build {e.get('expires_build')!r}: inactive")
    for i, e in enumerate(entries or []):
        if isinstance(e, dict) and e.get("supersedes") and e["supersedes"] not in ids:
            errors.append(f"{FILE_NAME}[{i}]: supersedes unknown id {e['supersedes']!r}")
    return errors, warnings


def active_decisions(entries, build) -> list:
    """Gate-applied entries (GATE_KINDS) that apply to the current build, in file order."""
    entries = [e for e in entries or [] if isinstance(e, dict)]
    superseded = {e.get("supersedes") for e in entries if e.get("supersedes")}
    return [e for e in entries
            if e.get("decision") in GATE_KINDS and e.get("id") not in superseded
            and _same_build(e.get("build"), build)
            and not (e.get("expires_build") and _same_build(e.get("expires_build"), build))]


def wave_decisions(active, wave) -> dict:
    """{"deferred": {session_id: entry}, "waived": {check or gate line: entry}} for one wave."""
    out = {"deferred": {}, "waived": {}}
    for e in active or []:
        if str(e.get("wave")) != str(wave):
            continue
        if e["decision"] == "pass_deferred":
            out["deferred"][str(e["session_id"])] = e
        elif e["decision"] == "waive_check":
            out["waived"][str(e["check"])] = e
        elif e["decision"] == "waive_gate_line":
            out["waived"][str(e["gate_line"])] = e
    return out


def decision_label(e: dict) -> str:
    return f"{e.get('id')} ({e.get('decided_by')}: {str(e.get('reason') or '')[:120]})"


def active_summary(active) -> list[str]:
    """Lines setup prints for the active decisions."""
    out = []
    for e in active or []:
        what = {"pass_deferred": f"session {e.get('session_id')} deferred",
                "waive_check": f"check {e.get('check')!r} waived",
                "waive_gate_line": f"gate line {e.get('gate_line')!r} waived"}[e["decision"]]
        out.append(f"wave {e.get('wave')}: {what}: {decision_label(e)}")
    return out
