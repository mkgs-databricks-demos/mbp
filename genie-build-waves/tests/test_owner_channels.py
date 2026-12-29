"""Owner channel helpers (L200-06; S6 item schema)."""

from owner_channels import MARKER, MAX_BYTES, build_post, owner_answers, post_with_retry


def _item(i, role, text, kind=None):
    return {"type": "message", "id": f"i{i}", "role": role, "create_time": f"t{i}", "response_id": f"r{i}",
            "content": [{"type": "input_text" if role == "user" else "output_text", "text": text}]}


S6 = {"object": "list", "data": [
    _item(1, "user", "[gbw-monitor tick s6-1] REPORT:\nwave 1 ..."),
    _item(2, "assistant", "ACK"),
    _item(3, "user", "option 1, repair from w1_sync"),  # no prefix, as in S6 G2
    _item(4, "assistant", "ACK. Your reply for the monitor is in this thread: option 1 ..."),
]}


def test_unprefixed_owner_reply_after_the_last_post_is_an_answer():
    a = owner_answers(S6)
    assert a == [{"id": "i3", "text": "option 1, repair from w1_sync", "create_time": "t3"}]
    assert owner_answers(S6, after_item_id="i3") == []


def test_a_later_monitor_post_resets_the_window():
    data = S6["data"] + [_item(5, "user", "[gbw-monitor tick s6-2] ESCALATION:\n1. ..."), _item(6, "assistant", "ACK")]
    assert owner_answers(data) == []
    data.append(_item(7, "user", "2"))
    assert [x["id"] for x in owner_answers(data)] == ["i7"]


def test_build_post_marker_footer_and_cut():
    p = build_post("ESCALATION", 555, "session 02 blocked")
    assert p.startswith(f"{MARKER} 555] ESCALATION:\n") and p.endswith("Do not take any action or run code.")
    big = build_post("REPORT", 1, "x" * 40000, more="docs/monitor/escalations/1-1.md")
    assert len(big.encode()) <= MAX_BYTES and "docs/monitor/escalations/1-1.md" in big


def test_post_retry_on_409():
    calls, slept = [], []
    answers = iter([{"status": 409}, {"status": 200, "conversation_id": "c"}])
    r = post_with_retry(lambda t, c: (calls.append(c), next(answers))[1], "x", "c", sleep=slept.append)
    assert r["status"] == 200 and slept == [60] and len(calls) == 2
    r = post_with_retry(lambda t, c: {"status": 409}, "x", "c", sleep=lambda s: None)
    assert r["skipped"]
