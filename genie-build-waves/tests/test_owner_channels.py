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
    assert p.startswith(f"{MARKER} 555] ESCALATION:\n") and p.endswith("the monitor reads the reply on its next tick.")
    big = build_post("REPORT", 1, "x" * 40000, more="docs/monitor/escalations/1-1.md")
    assert len(big.encode()) <= MAX_BYTES and "docs/monitor/escalations/1-1.md" in big


def test_post_retry_on_409():
    calls, slept = [], []
    answers = iter([{"status": 409}, {"status": 200, "conversation_id": "c"}])
    r = post_with_retry(lambda t, c: (calls.append(c), next(answers))[1], "x", "c", sleep=slept.append)
    assert r["status"] == 200 and slept == [60] and len(calls) == 2
    r = post_with_retry(lambda t, c: {"status": 409}, "x", "c", sleep=lambda s: None)
    assert r["skipped"]


def test_parse_sse_stream():
    from owner_channels import parse_sse
    lines = [
        'data: {"type": "response.created", "response": {"id": "r1", "conversation_id": "c1", "status": "in_progress"}}',
        'data: {"type": "response.output_item.done", "item": {"role": "assistant", "content": [{"type": "output_text", "text": "ACK"}]}}',
        'data: {"type": "response.completed", "response": {"id": "r1", "conversation_id": "c1", "status": "completed"}}',
        "data: [DONE]",
    ]
    assert parse_sse(lines) == {"conversation_id": "c1", "response_id": "r1", "response_status": "completed", "text": "ACK"}


def test_list_items_follows_pages():
    from owner_channels import list_items

    class Api:
        def __init__(self):
            self.pages = [{"data": [{"id": "a"}], "next_page_token": "t"}, {"data": [{"id": "b"}]}]

        def do(self, method, path, query=None, body=None):
            return self.pages.pop(0)

    assert [i["id"] for i in list_items(Api(), "c")] == ["a", "b"]


def test_escalation_body_has_context_effects_and_machine_block():
    from owner_channels import escalation_body, parse_monitor_data
    ctx = {"project": "mc3", "project_root": "/Workspace/p", "build": "mc3-1", "instance": "-mc3", "build_job_id": "7", "run_id": "100",
           "run_url": "https://h/jobs/7/runs/100", "wave": "1", "session": "02", "budget": "0 of 2", "level": "4"}
    opts = [{"id": "1", "summary": "Delete the flag, then I repair from w1_sync", "recommended": True,
             "effect": "re-runs session 02 only; uses 1 of 2 restarts", "action": "repair",
             "args": {"rerun_tasks": ["w1_sync"]}},
            {"id": "2", "summary": "Keep the flag", "effect": "no change; the build stays failed", "action": "none"}]
    body = escalation_body(ctx, "Session 02 is blocked on a manual prerequisite.",
                           [".build-status/100/02.json: status=blocked, blocked_on=external_fix"],
                           ["no repairs yet"], opts, "e-0001")
    for needle in ("### \u26a0\ufe0f Decision needed (e-0001)", "| **Project** | mc3 \u00b7 `/Workspace/p` |",
                   "| **Build** | mc3-1 \u00b7 instance -mc3 \u00b7 job 7 |", "| **Run** | [100](https://h/jobs/7/runs/100) |",
                   "| **Wave** | 1 \u00b7 session 02 |", "| **Restarts used** | 0 of 2 |", "**Evidence**",
                   "**What the monitor already did**",
                   "1. **Delete the flag, then I repair from w1_sync** \u2b50 recommended", "   - Effect: re-runs session 02 only",
                   "> Reply in this thread with the option number"):
        assert needle in body, needle
    data = parse_monitor_data(body)
    assert data["escalation_id"] == "e-0001" and data["options"][0] == {"id": "1", "action": "repair",
                                                                       "args": {"rerun_tasks": ["w1_sync"]}}


def test_project_from_job_name_and_partial_context():
    from owner_channels import context_lines, project_from_job_name
    assert project_from_job_name("[dev matthew_giglia] mc3: Build Waves") == "mc3"
    assert project_from_job_name("bakehouse3: Build Waves") == "bakehouse3"
    assert context_lines({"project": "mc3", "build_job_id": "7"}) == ["Project: mc3", "Build: (no build label) (build job 7)"]


def test_parse_sse_finds_nested_ids():
    from owner_channels import parse_sse
    lines = ['data: {"type": "response.created", "response": {"id": "r9", "conversation": {"conversation_id": "c9"}}}']
    out = parse_sse(lines)
    assert out["conversation_id"] == "c9" and out["response_id"] == "r9"


def test_http_post_keeps_the_http_status(monkeypatch):
    # MC3 F1: the stream's "completed" overwrote the HTTP 200, so C14 never stored the thread id.
    import types, sys
    import owner_channels
    line = ('data: {"response":{"id":"r1","status":"completed","conversation_id":"c1"},"type":"response.completed"}')

    class R:
        status_code = 200
        text = ""

        def iter_lines(self):
            return [line]

    fake = types.SimpleNamespace(post=lambda *a, **k: R())
    monkeypatch.setitem(sys.modules, "requests", fake)
    out = owner_channels.http_post("https://h", {}, "x")
    assert out["status"] == 200 and out["conversation_id"] == "c1" and out["response_status"] == "completed"


def test_record_conversation_id_never_overwrites_the_owners_choice(tmp_path):
    from owner_channels import record_conversation_id
    p = tmp_path / "v.json"
    p.write_text('{"genie_one_conversation_id": "mine"}')
    assert record_conversation_id(str(p), "other") == "kept"
    assert record_conversation_id(str(p), "mine") == "same"
    assert record_conversation_id(str(p), "other", replace=True) == "written"
    assert record_conversation_id("", "x") == "no vars file"


def test_report_body_headline_and_table():
    from owner_channels import report_body
    b = report_body({"project": "mc3", "run_id": "9", "run_url": "https://h/r/9", "budget": "1 of 2"},
                    "**Action:** none", status="passed", title="Wave 1 passed \u00b7 BUILD_PASSED")
    lines = b.split("\n")
    assert lines[0] == "### \u2705 Wave 1 passed \u00b7 BUILD_PASSED"
    assert "| **Run** | [9](https://h/r/9) |" in lines and lines[-1] == "**Action:** none"
    assert report_body({}, "x") == "x"
