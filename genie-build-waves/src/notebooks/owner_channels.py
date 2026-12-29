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

MARKER = "[gbw-monitor tick"
MAX_BYTES = 25000
FOOTER = ("Monitor post for the owner. This thread is the build monitor's mailbox. Reply only ACK. "
          "Do not take any action or run code.")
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
