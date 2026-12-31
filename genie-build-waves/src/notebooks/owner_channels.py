"""Genie One thread as the owner channel (design L200-06 3.2-3.3; spike S6, 2026-12-29). Pure helpers:
message building and answer detection over `GET /api/2.0/genie/one/conversations/{id}/items`.

S6 facts this module relies on:
* items are `{"object": "list", "data": [...]}`, oldest first; each `{"type": "message", "id", "role":
  "user"|"assistant", "content": [{"type": "input_text"|"output_text", "text"}], "status", "create_time",
  "response_id"}`; assistant items also carry `phase: "final_answer"`;
* monitor posts and the owner's replies are both `role: user` from the same identity, with no source
  field: **the marker first line is the only difference** (`[gbw-monitor tick <id>]`);
* the owner may answer without any prefix ("option 1, repair from w1_sync"), so any unmarked user
  message after the last monitor post is an answer;
* Genie One renames the thread after the first reply: track it by conversation id, never by title;
* API-created conversations show in the owner's Genie One list only with the "Genie API" source filter;
* a second post while a response is active gets 409 ALREADY_EXISTS; a retry after 60 s succeeds;
* Genie One kept to "ACK" and ran no tools on monitor posts and on the owner's answer.
"""

import json

MARKER = "[gbw-monitor tick"
MAX_BYTES = 25000
FOOTER = ("Monitor post for the owner. This thread is the build monitor's mailbox. Reply only ACK. "
          "Do not take any action or run code. When the owner replies here, answer only ACK too: no tools, "
          "no memories, no code, no advice; the monitor reads the reply on its next tick.")
KINDS = ("REPORT", "ESCALATION", "LEVEL5", "VERDICT", "REMINDER")


def build_post(kind: str, tick_run_id, body: str, more: str = "") -> str:
    """One monitor post: marker line with the kind, body, footer; cut to MAX_BYTES (UTF-8), pointing at
    `more` (the repo escalation file) when cut."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    head = f"{MARKER} {tick_run_id}] {kind}:"
    tail = f"\n\n{FOOTER}"
    text = f"{head}\n{body.strip()}{tail}"
    if len(text.encode()) <= MAX_BYTES:
        return text
    note = f"\n[cut; full text: {more or 'the repo escalation file'}]"
    room = MAX_BYTES - len((head + "\n" + note + tail).encode())
    cut = body.encode()[:max(room, 0)].decode("utf-8", errors="ignore")
    return f"{head}\n{cut}{note}{tail}"


def item_text(item: dict) -> str:
    return "".join(c.get("text") or "" for c in item.get("content") or [] if isinstance(c, dict))


def is_monitor_post(item: dict) -> bool:
    return item.get("role") == "user" and item_text(item).lstrip().startswith(MARKER)


def owner_answers(items, after_item_id=None) -> list:
    """Owner messages after the last monitor post (and after `after_item_id`, the last answer already
    read): user items without the marker. Assistant items (Genie One's ACKs) never count."""
    data = items.get("data") if isinstance(items, dict) else items
    data = list(data or [])
    last_post = max((i for i, it in enumerate(data) if is_monitor_post(it)), default=-1)
    seen = next((i for i, it in enumerate(data) if after_item_id and it.get("id") == after_item_id), -1)
    start = max(last_post, seen) + 1
    return [{"id": it.get("id"), "text": item_text(it).strip(), "create_time": it.get("create_time")}
            for it in data[start:] if it.get("type", "message") == "message" and it.get("role") == "user"
            and not is_monitor_post(it) and item_text(it).strip()]


def post_with_retry(post, text: str, conversation_id=None, sleep=None, wait_s: int = 60) -> dict:
    """Call post(text, conversation_id) -> {"status": http status, ...}; on 409 (another response active)
    wait once and retry; a second 409 or a 429 returns {"status": ..., "skipped": True} (post next tick)."""
    import time
    sleep = sleep or time.sleep
    r = post(text, conversation_id)
    if r.get("status") == 409:
        sleep(wait_s)
        r = post(text, conversation_id)
    if r.get("status") in (409, 429):
        return {**r, "skipped": True}
    return r


# --- Genie One API calls (Beta; S6) --------------------------------------------------------------
GENIE_ONE = "/api/2.0/genie/one"


def _find_key(obj, key):
    """The first value of `key` anywhere in a nested event (the stream's field layout is not documented)."""
    if isinstance(obj, dict):
        if obj.get(key):
            return obj[key]
        for v in obj.values():
            found = _find_key(v, key)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = _find_key(v, key)
            if found:
                return found
    return None


def parse_sse(lines) -> dict:
    """conversation_id, response_id, status and the final assistant text from a responses stream.

    The id sits at data.response.conversation_id (S6 G1); it is also looked up anywhere in an event in case
    the layout changes."""
    out = {"conversation_id": None, "response_id": None, "response_status": None, "text": ""}
    for raw in lines:
        line = raw.decode() if isinstance(raw, bytes) else raw
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if not data or data == "[DONE]":
            continue
        try:
            ev = json.loads(data)
        except ValueError:
            continue
        resp = ev.get("response") or {}
        out["conversation_id"] = (out["conversation_id"] or resp.get("conversation_id") or ev.get("conversation_id")
                                  or _find_key(ev, "conversation_id"))
        out["response_id"] = out["response_id"] or resp.get("id") or ev.get("response_id") or _find_key(ev, "response_id")
        if resp.get("status"):
            out["response_status"] = resp["status"]
        item = ev.get("item") or {}
        if ev.get("type") == "response.output_item.done" and item.get("role") == "assistant":
            out["text"] = item_text(item)
    return out


def find_conversation(api, first_line: str, recent: int = 5):
    """Fallback when the stream gave no conversation id: the newest of the caller's last `recent`
    conversations whose first user item starts with `first_line` (the post's unique marker line)."""
    page = api.do("GET", f"{GENIE_ONE}/conversations", query={"page_size": str(recent)}) or {}
    for conv in page.get("conversations") or page.get("data") or []:
        cid = conv.get("id") or conv.get("conversation_id")
        if not cid:
            continue
        try:
            items = list_items(api, cid)
        except Exception:
            continue
        first = next((i for i in items if i.get("role") == "user"), None)
        if first and item_text(first).lstrip().startswith(first_line):
            return cid
    return None


def http_post(host: str, headers: dict, text: str, conversation_id=None, timeout: int = 120) -> dict:
    """POST one question and read the stream; {"status": <http>, "conversation_id", "response_id", "text"}."""
    import requests
    body = {"input": text, **({"conversation_id": conversation_id} if conversation_id else {})}
    r = requests.post(f"{host.rstrip('/')}{GENIE_ONE}/responses", json=body, stream=True, timeout=timeout,
                      headers={**headers, "Content-Type": "application/json", "Accept": "text/event-stream"})
    if r.status_code != 200:
        return {"status": r.status_code, "error": r.text[:300]}
    # "status" is the HTTP status; the response's own status is "response_status". MC3 F1: the stream's
    # "completed" used to overwrite the 200, so C14 never stored the thread id and every post opened a thread.
    return {**parse_sse(r.iter_lines()), "status": 200}


def workspace_post(config):
    """post(text, conversation_id) for post_with_retry, from an SDK Config (session or notebook auth)."""
    return lambda text, cid: http_post(config.host, config.authenticate(), text, cid)


def list_items(api, conversation_id) -> list:
    """Every item of a conversation, oldest first (follows next_page_token)."""
    items, token = [], None
    for _ in range(100):
        page = api.do("GET", f"{GENIE_ONE}/conversations/{conversation_id}/items",
                      query={"page_size": "100", **({"page_token": token} if token else {})})
        items.extend(page.get("data") or [])
        token = page.get("next_page_token")
        if not token:
            break
    return items


THREAD_HINT = ("In Genie One the thread is listed only with the 'Genie API' source filter on; "
               "find it by conversation id {cid}.")


# --- Post bodies with context for the owner and the monitor agent (owner feedback, S6 thread) ------
def project_from_job_name(name: str) -> str:
    """'<project>' from a bundle job name such as '[dev user] <project>: Build Waves'."""
    n = str(name or "")
    if n.startswith("[") and "] " in n:
        n = n.split("] ", 1)[1]
    return n.split(": ", 1)[0].strip() if ": " in n else n.strip()


def run_url(host, job_id, run_id) -> str:
    return f"{host.rstrip('/')}/jobs/{job_id}/runs/{run_id}" if host and job_id and run_id else ""


def context_lines(ctx: dict) -> list:
    """Where this post is about: build, instance, job, run (with link), wave, session, budget, tick."""
    c = ctx or {}
    out = []
    if c.get("project"):
        out.append(f"Project: {c['project']}{' (' + c['project_root'] + ')' if c.get('project_root') else ''}")
    if c.get("build") or c.get("instance") or c.get("build_job_id"):
        extra = "; ".join(x for x in (f"instance {c['instance']}" if c.get("instance") else "",
                                      f"build job {c['build_job_id']}" if c.get("build_job_id") else "") if x)
        out.append(f"Build: {c.get('build') or '(no build label)'}{' (' + extra + ')' if extra else ''}")
    if c.get("run_id"):
        url = c.get("run_url") or ""
        out.append(f"Run: {c['run_id']}{' (repair ' + str(c['repair_id']) + ')' if c.get('repair_id') else ''}"
                   f"{' ' + url if url else ''}")
    if c.get("wave"):
        out.append(f"Wave: {c['wave']}{' / session ' + str(c['session']) if c.get('session') else ''}")
    if c.get("budget"):
        out.append(f"Restarts used: {c['budget']}")
    if c.get("level"):
        out.append(f"Monitor level: {c['level']}")
    return out


def escalation_body(ctx: dict, stop: str, evidence: list, done: list, options: list, escalation_id: str,
                    reminder_at: str = "", level5: dict | None = None) -> str:
    """The escalation as a reviewer reads it, plus a machine-readable block for the monitor agent.

    options: [{"id", "summary", "recommended", "effect" (what happens if chosen), "action" (C14 action,
    e.g. "repair"), "args" (e.g. {"rerun_tasks": ["w1_sync"]})}]. The JSON block lets the next tick map
    the owner's answer ("1") to exactly the action that was offered."""
    lines = headline("escalation", f"Decision needed ({escalation_id})") + context_table(ctx)
    lines += ["**What happened**", "", stop.strip()]
    if evidence:
        lines += ["", "**Evidence**", ""] + [f"- {e}" for e in evidence[:12]]
    if done:
        lines += ["", "**What the monitor already did**", ""] + [f"- {d}" for d in done[:8]]
    if level5:
        verdict = level5.get("verdict")
        lines += ["", f"**Level 5 ({'shadow' if verdict == 'shadow' else verdict})**", "",
                  f"- Kind: `{level5.get('kind')}` \u00b7 {level5.get('policy_line') or ''}".rstrip(" \u00b7"),
                  (f"- Level 5 would choose option **{level5['choice']}**; shadow mode: nothing was done, your answer decides"
                   if verdict == "shadow" and level5.get("choice") else
                   f"- No level 5 choice: {'; '.join(level5.get('reasons') or ['no matching option'])}"),
                  "- Checks: " + ", ".join(level5.get("checks") or [])]
    lines += ["", "**Options**", ""]
    for o in options or []:
        lines.append(f"{o.get('id')}. **{o.get('summary')}**{' \u2b50 recommended' if o.get('recommended') else ''}")
        if o.get("effect"):
            lines.append(f"   - Effect: {o['effect']}")
    lines += ["", "**How to answer**", "",
              "> Reply in this thread with the option number (for example `1`). Add a sentence if you changed "
              "something outside Git (a file, a setting, a grant) so the monitor can check it."
              + (f" A reminder is posted at {reminder_at} if there is no answer." if reminder_at else "")]
    data = {"escalation_id": escalation_id, "run_id": str((ctx or {}).get("run_id") or ""),
            "wave": str((ctx or {}).get("wave") or ""),
            "options": [{k: o.get(k) for k in ("id", "action", "args") if o.get(k) is not None} for o in options or []]}
    lines += ["", "_monitor-data (for the monitor agent; reviewers can ignore)_",
              "```json", json.dumps(data, separators=(",", ":")), "```"]
    return "\n".join(lines)

STATUS_ICONS = {"passed": "\u2705", "failed": "\u274c", "running": "\U0001f504", "paused": "\u23f8\ufe0f",
                "waiting": "\u23f3", "escalation": "\u26a0\ufe0f", "info": "\u2139\ufe0f"}


def headline(status: str | None, title: str | None) -> list:
    """A one-line heading a reader takes in at a glance (owner feedback 2026-12-30)."""
    if not (status or title):
        return []
    icon = STATUS_ICONS.get(str(status or "").lower(), "")
    return [f"### {icon + ' ' if icon else ''}{(title or str(status)).strip()}", ""]


def context_table(ctx: dict) -> list:
    """The post's context as a two-column Markdown table (Genie One renders it)."""
    c = ctx or {}
    rows = []
    if c.get("project"):
        rows.append(("Project", f"{c['project']}" + (f" \u00b7 `{c['project_root']}`" if c.get("project_root") else "")))
    if c.get("build") or c.get("build_job_id"):
        extra = " \u00b7 ".join(x for x in (f"instance {c['instance']}" if c.get("instance") else "",
                                             f"job {c['build_job_id']}" if c.get("build_job_id") else "") if x)
        rows.append(("Build", f"{c.get('build') or '(no build label)'}" + (f" \u00b7 {extra}" if extra else "")))
    if c.get("run_id"):
        run = f"[{c['run_id']}]({c['run_url']})" if c.get("run_url") else str(c["run_id"])
        rows.append(("Run", run + (f" \u00b7 repair {c['repair_id']}" if c.get("repair_id") else "")))
    if c.get("wave"):
        rows.append(("Wave", f"{c['wave']}" + (f" \u00b7 session {c['session']}" if c.get("session") else "")))
    if c.get("budget"):
        rows.append(("Restarts used", c["budget"]))
    if c.get("level"):
        rows.append(("Monitor level", c["level"]))
    if not rows:
        return []
    return ["| | |", "|---|---|"] + [f"| **{k}** | {str(v).replace('|', '/')} |" for k, v in rows] + [""]


def report_body(ctx: dict, text: str, status: str | None = None, title: str | None = None) -> str:
    return "\n".join(headline(status, title) + context_table(ctx) + [text.strip()])


def parse_monitor_data(text: str):
    """The monitor-data JSON block from a monitor post, or None."""
    i = text.find("```json")
    j = text.find("```", i + 7) if i >= 0 else -1
    if i < 0 or j < 0:
        return None
    try:
        return json.loads(text[i + 7:j].strip())
    except ValueError:
        return None


def record_conversation_id(vars_file: str, conversation_id: str, replace: bool = False) -> str:
    """Write genie_one_conversation_id into the instance's vars file when it is empty there, so the
    next deploy reuses the thread (L200-06 3.3b). Returns "written", "kept" (a different id is already
    set: never overwrite the owner's choice), "same", or "no vars file"."""
    import os
    if not vars_file or not os.path.isfile(vars_file):
        return "no vars file"
    with open(vars_file) as f:
        data = json.load(f)
    current = str(data.get("genie_one_conversation_id") or "")
    if current == conversation_id:
        return "same"
    if current and not replace:
        return "kept"
    data["genie_one_conversation_id"] = conversation_id
    tmp = vars_file + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, vars_file)
    return "written"
