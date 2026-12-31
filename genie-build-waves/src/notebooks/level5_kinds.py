"""Level 5 kind helpers (C10; design L200-04 section 3.3). Build 1 (plan 2026-12-31, B1): restart
point, clear owner stop, identical artifact; every other kind escalates "helper not built".

Each helper is pure: helper(proposal, inputs, manifest) -> {"ok": bool, "reason", "action": {"action",
"args"} or None, "evidence": {...}, "reversible": bool, "undo": str}. `inputs` holds what C14 gathered
(changed paths, precondition results, gate entries, ...), so the helpers never read files or call APIs.
"""

from restart_point import choose_restart_point, restart_plan
from waves_manifest import runnable_waves

BUILT = ("choose_restart_point", "clear_owner_stop", "accept_identical_artifact")


def _fail(reason, evidence=None):
    return {"ok": False, "reason": reason, "action": None, "evidence": evidence or {}, "reversible": True, "undo": ""}


def norm_action(a) -> dict | None:
    """{"action", "args"} with list arguments kept in order and string ids, for comparison."""
    if not isinstance(a, dict) or not a.get("action"):
        return None
    args = {k: ([str(x) for x in v] if isinstance(v, list) else (str(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v))
            for k, v in (a.get("args") or {}).items()}
    return {"action": str(a["action"]), "args": args}


def chosen_action(proposal: dict) -> dict | None:
    """The action of the option the agent chose (proposal["chosen"] is the option id)."""
    for o in proposal.get("options") or []:
        if str(o.get("id")) == str(proposal.get("chosen")):
            return norm_action(o)
    return None


REQUIRED_ARGS = {"repair": ("rerun_tasks",), "fresh_run": ("job_parameters", "only"), "accept_artifact": ("target",)}
ALLOWED_EXTRA = {"rerun_dependent_tasks": True}


def _same(expected: dict, chosen: dict | None) -> bool:
    """The chosen option does exactly what the helper allows: same action, the required arguments
    present and equal, any other argument it gives equal to the helper's (rerun_dependent_tasks=true
    is always allowed)."""
    if chosen is None or expected["action"] != chosen["action"]:
        return False
    for k in REQUIRED_ARGS.get(expected["action"], ()):
        if chosen["args"].get(k) != expected["args"].get(k):
            return False
    for k, v in chosen["args"].items():
        if k in ALLOWED_EXTRA and v == ALLOWED_EXTRA[k]:
            continue
        if k not in expected["args"] or expected["args"][k] != v:
            return False
    return True


def restart_point_helper(proposal: dict, inputs: dict, manifest: dict) -> dict:
    """choose_restart_point (item 40, L300-03): one restart wave and plan, equal to the proposal's."""
    point = choose_restart_point(manifest, inputs.get("changed_paths") or [], inputs.get("failed_wave"),
                                 manifest_path=inputs.get("manifest_path"), manifest_before=inputs.get("manifest_before"))
    ev = {"changed_paths": list(inputs.get("changed_paths") or [])[:50], "failed_wave": str(inputs.get("failed_wave"))}
    if point.get("status") != "ok":
        return _fail("restart point unknown: " + "; ".join(point.get("unknown") or []), {**ev, "point": point})
    ev.update(wave=point["wave"], skipped_waves=point.get("skipped_waves"),
              affected=[a.get("session") for a in point.get("affected") or []])
    plan = restart_plan(manifest, point, inputs.get("session_runs") or {}, inputs.get("run_id"),
                        inputs.get("task_keys"), session_jobs=inputs.get("session_jobs", True))
    ev["plan"] = {k: plan.get(k) for k in ("mode", "task_key", "rerun_sessions", "reason")}
    if plan["mode"] == "repair":
        expected = norm_action({"action": "repair", "args": {"run_id": inputs.get("run_id"), "rerun_tasks": [plan["task_key"]]}})
    elif plan["mode"] == "fresh_run":
        expected = norm_action({"action": "fresh_run", "args": {"job_parameters": plan["job_parameters"], "only": plan["only"]}})
    else:
        return _fail(plan.get("reason") or "no restart plan", ev)
    chosen = chosen_action(proposal)
    if not _same(expected, chosen):
        return _fail(f"the proposal ({chosen}) differs from the restart point ({expected})", ev)
    earlier = [w for w in (str(x.get("wave_id")) for x in runnable_waves(manifest)) if w < str(point["wave"])]
    undo = f"restart from an earlier wave (w{earlier[-1]}_sync)" if earlier else "restart from the first wave"
    return {"ok": True, "reason": "", "action": expected, "evidence": ev, "reversible": True, "undo": undo}


def clear_owner_stop_helper(proposal: dict, inputs: dict, manifest: dict) -> dict:
    """clear_owner_stop (W2): a wave precondition names the stop and passes now."""
    stop = proposal.get("stop") or {}
    wave, name = str(stop.get("wave") or inputs.get("failed_wave") or ""), stop.get("precondition")
    wv = next((w for w in runnable_waves(manifest) if str(w.get("wave_id")) == wave), None)
    names = [p.get("name") for p in (wv or {}).get("preconditions") or []]
    ev = {"wave": wave, "precondition": name, "wave_preconditions": names}
    if not name or name not in names:
        return _fail(f"no precondition of wave {wave} names this stop" + (f" ({name!r} not in {names})" if name else ""), ev)
    res = next((r for r in (inputs.get("precondition_results") or []) if r.get("name") == name), None)
    ev["check"] = res
    if not res:
        return _fail(f"precondition {name} was not checked this tick", ev)
    if res.get("result") != "pass":
        return _fail(f"precondition {name} still {res.get('result')}: {res.get('detail')}"
                     + (f" (hint: {res.get('hint')})" if res.get("hint") else ""), ev)
    expected = norm_action({"action": "repair", "args": {"run_id": inputs.get("run_id"),
                                                          "rerun_tasks": [f"w{wave}_preconditions"]}})
    chosen = chosen_action(proposal)
    if not _same(expected, chosen):
        return _fail(f"the proposal ({chosen}) differs from the repair the precondition allows ({expected})", ev)
    return {"ok": True, "reason": "", "action": expected, "evidence": ev, "reversible": True,
            "undo": "none needed: the precondition is re-checked before the sessions run"}


def identical_artifact_helper(proposal: dict, inputs: dict, manifest: dict) -> dict:
    """accept_identical_artifact (item 41): deployed equals source, gate entry fresher than its inputs,
    no open rule, settings or execution question."""
    target = (proposal.get("stop") or {}).get("target")
    art = (inputs.get("artifacts") or {}).get(target) if target else None
    ev = {"target": target}
    if not art:
        return _fail(f"no comparison for artifact {target!r}", ev)
    diffs = list(art.get("differences") or [])
    ev.update(differences=diffs[:10], checked_at=art.get("checked_at"), inputs_changed_at=art.get("inputs_changed_at"),
              basis=art.get("basis"))
    if diffs:
        return _fail(f"{target}: deployed differs from source ({len(diffs)} paths; first {diffs[0]})", ev)
    if not art.get("compared"):
        return _fail(f"{target}: no content comparison (timestamp only)", ev)
    ca, ic = art.get("checked_at"), art.get("inputs_changed_at")
    if not ca or (ic and str(ca) <= str(ic)):
        return _fail(f"{target}: the gate entry ({ca}) is not newer than its inputs ({ic})", ev)
    if art.get("open_questions"):
        return _fail(f"{target}: open question in the session status: {art['open_questions'][0]}", ev)
    expected = norm_action({"action": "accept_artifact", "args": {"target": target, "wave": str(art.get("wave") or "")}})
    chosen = chosen_action(proposal)
    if not _same(expected, chosen):
        return _fail(f"the proposal ({chosen}) differs from accepting {target} ({expected})", ev)
    return {"ok": True, "reason": "", "action": expected, "evidence": ev, "reversible": True,
            "undo": "withdraw the owner decision and repair from the wave's gate"}


HELPERS = {"choose_restart_point": restart_point_helper, "clear_owner_stop": clear_owner_stop_helper,
           "accept_identical_artifact": identical_artifact_helper}


def run_helper(kind: str, proposal: dict, inputs: dict, manifest: dict) -> dict:
    h = HELPERS.get(kind)
    if h is None:
        return _fail(f"helper not built for {kind} (build 1 has {', '.join(BUILT)})")
    try:
        return h(proposal, inputs or {}, manifest or {})
    except Exception as e:  # a helper bug must escalate, never allow
        return _fail(f"helper error: {type(e).__name__}: {str(e)[:200]}")
