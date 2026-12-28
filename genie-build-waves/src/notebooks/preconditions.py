"""Machine-checked wave preconditions (backlog item 11, W2).

A wave may list `preconditions`: [{name, check, hint, ...}]. The w<w>_preconditions notebook task
(between the branch sync and the sessions) runs them in seconds. When one fails, the wave's sessions
are Excluded and build_verdict reports PRECONDITION_FAILED with its hint, instead of every session
discovering the problem after minutes and ending `blocked`. No session ran, so after the owner's fix
a repair from w<w>_preconditions is enough.

Checks (values that must not be committed are read from the files a check names):
* file_exists        {path}                     relative to build_root (gitignored files too)
* uc_object_exists   {object_type, object}      catalog | schema | table | volume, full name
* json_value_matches {file, key, object_type}   the value at dotted `key` in JSON `file` (relative to
                                                build_root) names an existing UC object

Plain Python; the notebook injects the Unity Catalog lookup.
"""

import json
import os

CHECKS = {
    "file_exists": ("path",),
    "uc_object_exists": ("object_type", "object"),
    "json_value_matches": ("file", "key", "object_type"),
}
UC_OBJECT_TYPES = ("catalog", "schema", "table", "volume")
_UC_PARTS = {"catalog": 1, "schema": 2, "table": 3, "volume": 3}
TASK_SUFFIX = "_preconditions"
OK_SUFFIX = "_preconditions_ok"


def preconditions_keys(prefix: str) -> dict:
    """Task keys for wave prefix w<wave_id>: the notebook and its If/else."""
    return {"check": f"{prefix}{TASK_SUFFIX}", "ok": f"{prefix}{OK_SUFFIX}"}


def preconditions_result_path(status_dir: str, wave) -> str:
    return os.path.join(status_dir, f"wave_{wave}_preconditions.json")


def validate_preconditions(wave_id, items) -> list[str]:
    """Manifest errors for one wave's preconditions list (None = no preconditions)."""
    if items is None:
        return []
    if not isinstance(items, list):
        return [f"wave {wave_id}: preconditions must be a list"]
    errors, names = [], set()
    for i, p in enumerate(items):
        where = f"wave {wave_id}: preconditions[{i}]"
        if not isinstance(p, dict):
            errors.append(f"{where} must be an object")
            continue
        name = p.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{where}: name is required")
        elif name in names:
            errors.append(f"{where}: duplicate name {name!r}")
        else:
            names.add(name)
        if not isinstance(p.get("hint"), str) or not p["hint"].strip():
            errors.append(f"{where}: hint is required (what to do when it fails)")
        check = p.get("check")
        if check not in CHECKS:
            errors.append(f"{where}: check must be one of {sorted(CHECKS)}")
            continue
        for field in CHECKS[check]:
            if not isinstance(p.get(field), str) or not p[field].strip():
                errors.append(f"{where}: {check} needs {field}")
        if "object_type" in CHECKS[check] and p.get("object_type") not in UC_OBJECT_TYPES:
            errors.append(f"{where}: object_type must be one of {list(UC_OBJECT_TYPES)}")
        for field in ("path", "file"):
            if isinstance(p.get(field), str) and os.path.isabs(p[field]):
                errors.append(f"{where}: {field} must be relative to build_root")
    return errors


def _json_get(data, dotted):
    cur = data
    for part in str(dotted).split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return None, f"key {dotted!r} not found"
    return cur, None


def _uc(object_type, full_name, uc_exists):
    parts = _UC_PARTS[object_type]
    if not isinstance(full_name, str) or len(full_name.split(".")) != parts or not all(full_name.split(".")):
        return "fail", f"{object_type} name {full_name!r} must have {parts} dot-separated part(s)"
    try:
        ok = uc_exists(object_type, full_name)
    except Exception as e:
        return "error", f"lookup of {object_type} {full_name} failed ({type(e).__name__}: {str(e)[:200]})"
    return ("pass", f"{object_type} {full_name} exists") if ok else ("fail", f"{object_type} {full_name} does not exist")


def run_precondition(p: dict, build_root: str, uc_exists) -> dict:
    """{name, check, result: pass | fail | error, detail, hint} for one precondition.

    uc_exists(object_type, full_name) -> bool; it may raise for an unexpected API error (error).
    """
    check = p.get("check")
    out = {"name": p.get("name"), "check": check, "hint": p.get("hint")}
    try:
        if check == "file_exists":
            ok = os.path.exists(os.path.join(build_root, p["path"]))
            out.update(result="pass" if ok else "fail", detail=f"{p['path']} {'exists' if ok else 'not found'}")
        elif check == "uc_object_exists":
            out["result"], out["detail"] = _uc(p["object_type"], p["object"], uc_exists)
        elif check == "json_value_matches":
            path = os.path.join(build_root, p["file"])
            if not os.path.isfile(path):
                out.update(result="fail", detail=f"{p['file']} not found")
            else:
                with open(path) as f:
                    value, err = _json_get(json.load(f), p["key"])
                if err:
                    out.update(result="fail", detail=f"{p['file']}: {err}")
                else:
                    res, det = _uc(p["object_type"], value, uc_exists)
                    out.update(result=res, detail=f"{p['file']} {p['key']} = {value!r}: {det}")
        else:
            out.update(result="error", detail=f"unknown check {check!r}")
    except Exception as e:  # unreadable JSON, missing field: never raise from the task
        out.update(result="error", detail=f"{type(e).__name__}: {str(e)[:200]}")
    return out


def run_preconditions(items, build_root: str, uc_exists) -> dict:
    """{"passed": bool, "results": [...], "failed": [names]} for a wave's preconditions."""
    results = [run_precondition(p, build_root, uc_exists) for p in items or []]
    failed = [r["name"] for r in results if r["result"] != "pass"]
    return {"passed": not failed, "results": results, "failed": failed}


def precondition_problems(result: dict) -> list[str]:
    """PRECONDITION_FAILED lines for the verdict, one per failed or errored precondition."""
    return [f"PRECONDITION_FAILED: {r['name']}: {r.get('hint')} ({r.get('detail')})"
            for r in (result or {}).get("results") or [] if r.get("result") != "pass"]
