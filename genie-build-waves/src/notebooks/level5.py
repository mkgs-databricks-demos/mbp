"""Level 5 decision pipeline (C10; design L200-04 sections 3.2-3.5, frame schema L300-02 section 3).

check(proposal, ctx) -> frame. Order: guard (protected targets, blackout) -> policy present -> kind
listed -> per-build limit -> kind classification (recorded, not gating in build 1: B2) -> kind helper
-> irreversible -> mode. In build 1 every kind runs as shadow (B6), so the verdict is `shadow` or
`escalate`, never `allow`.

Pure: C14 (`monitor_act.Act.level5_check`) gathers ctx and writes the frame.
"""

import hashlib
import json

import level5_kinds as lk
from monitor_policy import effective_policy
from protection import active_blackout, protected_entries, target_hits

COUNTED = ("allow", "shadow")


def proposal_sha(proposal: dict) -> str:
    return hashlib.sha256(json.dumps(proposal, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def used_in_build(journal: dict, kind: str, build_key: str) -> int:
    """Frames of this kind for this build that the pipeline did not escalate (B5)."""
    return sum(1 for f in (journal or {}).get("frames") or []
               if f.get("kind") == kind and f.get("verdict") in COUNTED and str(f.get("build_key")) == str(build_key))


def next_frame_id(journal: dict, tick_run_id) -> str:
    n = sum(1 for f in (journal or {}).get("frames") or [] if str(f.get("tick_run_id")) == str(tick_run_id))
    return f"f-{tick_run_id}-{n + 1}"


def check(proposal: dict, ctx: dict) -> dict:
    """ctx: manifest, journal, tick_run_id, now (aware datetime), at (ISO text), build_key (the followed
    build: run id of the first run), inputs (for the helper), classifier ({"choice", "confidence"} or
    None), targets (names the proposal's action touches)."""
    manifest, journal = ctx.get("manifest") or {}, ctx.get("journal") or {}
    kind = str((proposal or {}).get("kind") or "")
    checks, reasons = [], []
    frame = {"frame_id": next_frame_id(journal, ctx.get("tick_run_id")), "at": ctx.get("at"),
             "tick_run_id": str(ctx.get("tick_run_id") or ""), "build_key": str(ctx.get("build_key") or ""),
             "kind": kind, "proposal_sha": proposal_sha(proposal or {}), "proposal": proposal,
             "checks": checks, "reasons": reasons, "reversible": True, "undo": "", "policy_line": "",
             "allowed_action": None, "verdict": "escalate"}

    def stop(name, why, **detail):
        checks.append({"name": name, "ok": False, **detail})
        reasons.append(why)
        return frame

    # 1. guard
    entries = protected_entries(manifest)
    hits = [h for t in ctx.get("targets") or [] for h in target_hits(manifest, t, entries)]
    if hits:
        return stop("guard.protected", f"protected resource: {hits[0].get('name_pattern')} ({hits[0].get('reason')})")
    checks.append({"name": "guard.protected", "ok": True})
    if ctx.get("now") is not None:
        b = active_blackout(manifest.get("blackout_windows") or [], ctx["now"])
        if b:
            return stop("guard.blackout", f"blackout window in force until {b.get('clear_utc')}")
        checks.append({"name": "guard.blackout", "ok": True})
    # 2. policy and kind
    pol = effective_policy(manifest)
    if pol is None:
        return stop("policy", "no monitor_policy in the manifest: level 5 is off")
    entry = pol["kinds"].get(kind)
    if entry is None:
        return stop("policy.kind", f"kind {kind or '(none)'} is not listed in monitor_policy")
    used, limit = used_in_build(journal, kind, frame["build_key"]), int(entry.get("per_build") or 0)
    frame["policy_line"] = f"kinds.{kind} ({entry['mode']}, {used} of {limit} used)"
    if used >= limit:
        return stop("policy.per_build", f"{kind}: per-build limit used ({used} of {limit})")
    checks.append({"name": "policy.per_build", "ok": True, "used": used, "limit": limit})
    # 3. classification (recorded; not gating in build 1)
    cl = ctx.get("classifier")
    if cl:
        agree = cl.get("choice") == kind and float(cl.get("confidence") or 0) >= float(pol.get("classifier_confidence") or 0.8)
        checks.append({"name": "classifier.ai_decide", "ok": bool(agree), "choice": cl.get("choice"),
                       "confidence": cl.get("confidence"), "gating": False})
    else:
        checks.append({"name": "classifier.ai_decide", "ok": None, "detail": "not run", "gating": False})
    # 4. helper
    h = lk.run_helper(kind, proposal or {}, ctx.get("inputs") or {}, manifest)
    checks.append({"name": f"helper.{kind}", "ok": h["ok"], "detail": h.get("evidence")})
    if not h["ok"]:
        reasons.append(h["reason"])
        return frame
    frame.update(reversible=h.get("reversible", True), undo=h.get("undo", ""))
    if not frame["reversible"] and not entry.get("owner_confirmed_irreversible"):
        return stop("irreversible", f"{kind}: irreversible and owner_confirmed_irreversible is not set")
    # 5. mode
    frame["allowed_action"] = h["action"]
    frame["verdict"] = "allow" if entry["mode"] == "live" else "shadow"
    return frame


# -- kind classification check (L200-04 3.2a; recorded, not gating in build 1: B2) -----------------
KIND_DESCRIPTIONS = {
    "choose_restart_point": "A fix was pushed after a failure; the decision is which wave to restart from",
    "accept_identical_artifact": "A deployed artifact is reported different but may be identical to its source",
    "plan_clarification": "A session needs a plan wording clarification, not a scope change",
    "rerender_setup": "Setup must be re-run because the manifest or skills changed",
    "run_named_job": "A listed helper job must be run",
    "clear_owner_stop": "A session or wave stopped on an owner prerequisite that a wave precondition checks",
    "design_spike": "Several fixes are possible and need a short trial to choose",
    "second_build": "A comparison build on a scratch instance is needed",
    "listed_path_fix": "A small code fix inside listed paths",
    "none": "None of these: a platform failure, a blocked session needing the owner, or anything else",
}


def classifier_sql(proposal: dict, kinds) -> str:
    """One ai_decide call (version 2.0): a choice question over the listed kinds plus none, with the
    stop and evidence as state. Inputs are passed base64-encoded so no text needs SQL escaping."""
    import base64
    state = [{"type": "json", "data": {"stop": (proposal or {}).get("stop"),
                                       "evidence": ((proposal or {}).get("evidence") or [])[:20],
                                       "options": [{"id": o.get("id"), "summary": o.get("summary"), "action": o.get("action")}
                                                   for o in (proposal or {}).get("options") or []]}}]
    criteria = {k: KIND_DESCRIPTIONS.get(k, k) for k in list(kinds) + ["none"]}
    questions = {"kind": {"type": "choice", "criteria": criteria,
                          "instructions": "Which kind of build-monitor decision is this stop?"}}
    enc = lambda o: base64.b64encode(json.dumps(o).encode()).decode()
    return ("SELECT to_json(ai_decide(state => parse_json(cast(unbase64('" + enc(state) + "') AS STRING)), "
            "questions => parse_json(cast(unbase64('" + enc(questions) + "') AS STRING)), "
            "options => map('version', '2.0'))) AS decision")


def parse_classifier(result) -> dict | None:
    """{"choice", "confidence"} from ai_decide's JSON result, or None when it has no answer."""
    try:
        d = json.loads(result) if isinstance(result, str) else (result or {})
        a = ((d.get("response") or {}).get("answers") or {}).get("kind") or {}
        if a.get("choice") is None:
            return None
        return {"choice": a["choice"], "confidence": a.get("confidence"), "probabilities": a.get("probabilities")}
    except Exception:
        return None
