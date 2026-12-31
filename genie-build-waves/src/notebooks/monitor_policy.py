"""Level 5 monitor policy (C9; design L200-04 section 3.1, schema L300-01).

`authorization_policy.monitor_policy` in the manifest lists the level 5 decision kinds, their mode
(shadow or live), their per-build limits and the go-live gate defaults. Absent: level 5 is off for
the project (level 4 behaviour).

This build (plan 2026-12-31) is shadow only: `effective_policy` forces every kind to shadow, and a
kind set to `live` gets a warning (owner decision B6).

Plain Python; validation messages use the exact L300-01 section 4 prefixes (the tests pin them).
"""

import copy
import fnmatch

from protection import pattern_matches

LIVE_BUILT = False  # plan 2026-12-31 B6: no live actions on a frame in this build

V1_KINDS = {  # kind: default per_build (owner decision Q3, 2026-12-23)
    "choose_restart_point": 5,
    "accept_identical_artifact": 3,
    "plan_clarification": 3,
    "rerender_setup": 2,
    "run_named_job": 5,
    "clear_owner_stop": 3,
    "design_spike": 2,
    "second_build": 1,
    "listed_path_fix": 3,
}
NOT_IN_V1 = ("default_after_hours", "accept_gate_warning")
KIND_OWN_FIELDS = {
    "accept_identical_artifact": ("artifact_types",),
    "run_named_job": ("jobs",),
    "second_build": ("instances",),
    "listed_path_fix": ("paths",),
}
KIND_COMMON_FIELDS = ("mode", "per_build", "gate", "owner_confirmed_irreversible")
GATE_DEFAULTS = {"min_decisions": 5, "option_agreement": 0.9, "evidence_pass": 0.9, "irreversible_disagreements": 0}
GENERAL_GATE = {"min_decisions": 20, "min_projects": 3, "option_agreement": 0.9, "evidence_pass": 0.9,
                "irreversible_disagreements": 0}
TOP_DEFAULTS = {"level5_mode": "shadow", "kinds": {}, "gate_defaults": GATE_DEFAULTS, "general_gate": GENERAL_GATE,
                "spike_budget": 3, "max_parallel_spikes": 3, "spike_timeout_minutes": 120,
                "classifier_confidence": 0.8, "judge_model": None, "builder_sandbox": None}
RANGES = {"spike_budget": (0, 10), "max_parallel_spikes": (1, 10), "spike_timeout_minutes": (10, 480)}
MODES = ("shadow", "live")


def _int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def get_policy(manifest: dict):
    """The raw monitor_policy object, or None when the manifest has none."""
    return ((manifest or {}).get("authorization_policy") or {}).get("monitor_policy")


def _validate_gate(where: str, gate, errors: list, general: bool = False) -> None:
    if not isinstance(gate, dict):
        errors.append(f"{where}: must be an object")
        return
    allowed = set(GENERAL_GATE if general else GATE_DEFAULTS)
    for k, v in gate.items():
        if k not in allowed:
            errors.append(f"{where}: unknown key {k}")
        elif k in ("option_agreement", "evidence_pass"):
            if not _num(v) or not 0 <= v <= 1:
                errors.append(f"{where}.{k}: must be 0-1")
        elif k == "min_decisions":
            if not _int(v) or v < 1:
                errors.append(f"{where}.{k}: must be an integer of at least 1")
        elif not _int(v) or v < 0:
            errors.append(f"{where}.{k}: must be a non-negative integer")


def validate_monitor_policy(manifest: dict, instance_suffix: str | None = None, eligible_kinds=None):
    """(errors, warnings) for authorization_policy.monitor_policy (L300-01 section 4).

    eligible_kinds: kinds the latest eligibility report (L200-05) shows eligible; None = no report."""
    errors, warnings = [], []
    pol = get_policy(manifest)
    if pol is None:
        return errors, warnings
    if not isinstance(pol, dict):
        return ["monitor_policy: must be an object"], warnings
    for k in pol:
        if k not in TOP_DEFAULTS:
            errors.append(f"monitor_policy: unknown key {k}")
    mode = pol.get("level5_mode", "shadow")
    if mode not in MODES:
        errors.append(f"monitor_policy.level5_mode: must be shadow or live (got {mode!r})")
    for k, (lo, hi) in RANGES.items():
        if k in pol and (not _int(pol[k]) or not lo <= pol[k] <= hi):
            errors.append(f"monitor_policy.{k}: must be {lo}-{hi}")
    cc = pol.get("classifier_confidence")
    if cc is not None and (not _num(cc) or not 0.5 <= cc <= 1.0):
        errors.append("monitor_policy.classifier_confidence: must be 0.5-1.0")
    jm = pol.get("judge_model")
    if jm is not None and not (isinstance(jm, str) and jm.startswith("databricks:/") and len(jm) > 12):
        errors.append("monitor_policy.judge_model: must be databricks:/<endpoint>")
    if "gate_defaults" in pol:
        _validate_gate("monitor_policy.gate_defaults", pol["gate_defaults"], errors)
    if "general_gate" in pol:
        _validate_gate("monitor_policy.general_gate", pol["general_gate"], errors, general=True)

    kinds = pol.get("kinds", {})
    if not isinstance(kinds, dict):
        errors.append("monitor_policy.kinds: must be an object")
        kinds = {}
    protected = [r for r in (manifest or {}).get("protected_resources") or [] if isinstance(r, dict)]
    plans = ((manifest or {}).get("plans_dir") or "docs/plans").strip("/")
    live = []
    for kind, entry in kinds.items():
        w = f"monitor_policy.kinds.{kind}"
        if kind in NOT_IN_V1:
            errors.append(f"monitor_policy.kinds: {kind} not available in v1")
            continue
        if kind not in V1_KINDS:
            errors.append(f"monitor_policy.kinds: unknown kind {kind}")
            continue
        if not isinstance(entry, dict):
            errors.append(f"{w}: must be an object")
            continue
        for k in entry:
            if k not in KIND_COMMON_FIELDS + KIND_OWN_FIELDS.get(kind, ()):
                errors.append(f"{w}: unknown key {k}")
        km = entry.get("mode", "shadow")
        if km not in MODES:
            errors.append(f"{w}.mode: must be shadow or live (got {km!r})")
        elif km == "live":
            live.append(kind)
        if "per_build" in entry and (not _int(entry["per_build"]) or not 0 <= entry["per_build"] <= 10):
            errors.append(f"{w}.per_build: must be 0-10")
        if "gate" in entry:
            _validate_gate(f"{w}.gate", entry["gate"], errors)
        if "owner_confirmed_irreversible" in entry and not isinstance(entry["owner_confirmed_irreversible"], bool):
            errors.append(f"{w}.owner_confirmed_irreversible: must be true or false")
        if kind == "run_named_job":
            jobs = entry.get("jobs")
            if not isinstance(jobs, list) or not jobs or not all(isinstance(j, str) and j.strip() for j in jobs):
                errors.append(f"{w}.jobs: required, a non-empty list of job names")
            else:
                for j in jobs:
                    for r in protected:
                        if r.get("type") == "job" and pattern_matches("job", j, r.get("name_pattern")):
                            errors.append(f"{w}.jobs: {j} matches protected job {r.get('name_pattern')}")
        if kind == "second_build":
            inst = entry.get("instances")
            if not isinstance(inst, list) or not inst or not all(isinstance(s, str) and s.strip() for s in inst):
                errors.append(f"{w}.instances: required, a non-empty list of instance suffixes")
            else:
                for s in inst:
                    if instance_suffix is not None and s == instance_suffix:
                        errors.append(f"{w}.instances: {s} is the monitored instance")
        if kind == "listed_path_fix":
            paths = entry.get("paths")
            if not isinstance(paths, list) or not paths or not all(isinstance(g, str) and g.strip() for g in paths):
                errors.append(f"{w}.paths: required, a non-empty list of globs relative to build_root")
            else:
                for g in paths:
                    if g.startswith("/") or ".." in g.split("/"):
                        errors.append(f"{w}.paths: {g} must be relative to build_root")
                    elif _covers(g, f"{plans}/x.md") or _covers(g, "waves.json") or _covers(g, f"{plans}/waves.json"):
                        errors.append(f"{w}.paths: {g} covers plans or manifest")
                    for r in protected:
                        if r.get("type") == "workspace_path" and _covers(g, str(r.get("name_pattern") or "").lstrip("/")):
                            errors.append(f"{w}.paths: {g} matches protected workspace_path {r.get('name_pattern')}")
        if kind == "accept_identical_artifact" and "artifact_types" in entry:
            at = entry["artifact_types"]
            if not isinstance(at, list) or not all(isinstance(t, str) and t.strip() for t in at):
                errors.append(f"{w}.artifact_types: must be a list of runtime_targets types")
        if kind == "design_spike" and pol.get("spike_budget", 3) == 0:
            errors.append(f"{w}: needs spike_budget of at least 1")
        if kind == "clear_owner_stop" and not any((wv or {}).get("preconditions") for wv in (manifest or {}).get("waves") or []):
            warnings.append(f"{w}: no wave has preconditions, so this kind always escalates")
    for kind in live:
        if not LIVE_BUILT:
            warnings.append(f"monitor_policy.kinds.{kind}: live not built: runs as shadow")
        elif eligible_kinds is None or kind not in eligible_kinds:
            warnings.append(f"monitor_policy.kinds.{kind}: live but not eligible in the latest report "
                            f"({'no report' if eligible_kinds is None else 'not in the eligible kinds'})")
    if mode == "shadow" and live:
        warnings.append(f"monitor_policy.level5_mode is shadow: {len(live)} live kinds run as shadow")
    return errors, warnings


def _covers(glob: str, path: str) -> bool:
    """True when `glob` matches `path`, or would match files under it."""
    g = glob.rstrip("/")
    return fnmatch.fnmatchcase(path, g) or fnmatch.fnmatchcase(path, g + "/*") or g in ("**", "*", "**/*")


def effective_policy(manifest: dict):
    """The policy with defaults filled and the switches applied, or None (level 5 off).

    Each kind: {mode (effective), configured_mode, per_build, gate, ...own fields}. `mode` is shadow
    when level5_mode is shadow or live actions are not built (B6)."""
    pol = get_policy(manifest)
    if not isinstance(pol, dict):
        return None
    eff = copy.deepcopy({k: v for k, v in TOP_DEFAULTS.items() if k != "kinds"})
    for k, v in pol.items():
        if k in ("gate_defaults", "general_gate") and isinstance(v, dict):
            eff[k] = {**eff[k], **v}
        elif k != "kinds" and k in TOP_DEFAULTS:
            eff[k] = v
    master_live = eff.get("level5_mode") == "live"
    kinds = {}
    for kind, entry in (pol.get("kinds") or {}).items():
        if kind not in V1_KINDS or not isinstance(entry, dict):
            continue
        configured = entry.get("mode", "shadow")
        k = {**copy.deepcopy(entry), "configured_mode": configured,
             "mode": "live" if (configured == "live" and master_live and LIVE_BUILT) else "shadow",
             "per_build": entry.get("per_build", V1_KINDS[kind]),
             "gate": {**eff["gate_defaults"], **(entry.get("gate") or {})},
             "owner_confirmed_irreversible": bool(entry.get("owner_confirmed_irreversible", False))}
        kinds[kind] = k
    eff["kinds"] = kinds
    return eff


def summary_lines(manifest: dict) -> list[str]:
    """What setup prints: the effective policy, one line per kind."""
    eff = effective_policy(manifest)
    if eff is None:
        return ["monitor_policy: none (level 5 off; level 4 behaviour)"]
    out = [f"monitor_policy: level5_mode {eff['level5_mode']}" + ("" if LIVE_BUILT else " (live not built: shadow only)")]
    for kind, k in sorted(eff["kinds"].items()):
        out.append(f"  {kind}: {k['mode']}" + (f" (configured {k['configured_mode']})" if k["configured_mode"] != k["mode"] else "")
                   + f", per_build {k['per_build']}")
    return out
