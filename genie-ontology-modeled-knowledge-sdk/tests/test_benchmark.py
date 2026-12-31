"""Tests for genie_ontology_modeled_knowledge_sdk.benchmark (fake Genie client, no live API calls)."""

from __future__ import annotations

import itertools
import json
import re
import threading
import time
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
import yaml

import genie_ontology_modeled_knowledge_sdk.benchmark as bm
from genie_ontology_modeled_knowledge_sdk.benchmark import (
    ACCURACY_GATE,
    DEFAULT_EXECUTION_MODE,
    EXECUTION_MODES,
    Question,
    Result,
    append_history,
    assign_splits,
    asymptote,
    benchmark_id,
    coverage,
    history_entry,
    load_question_set,
    load_questions,
    run_benchmark,
    run_eval,
    score,
    to_space_benchmarks,
    write_iteration_md,
    write_results_md,
)

FIXTURES = Path(__file__).parent / "fixtures" / "benchmark"
QUESTIONS = FIXTURES / "questions.yml"
MV_DIR = FIXTURES / "metric_views"
QUESTION_SET = FIXTURES / "question_set"
SPACE = "space-1"


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    """Record backoff/poll sleeps instead of sleeping; no jitter."""
    sleeps = []
    monkeypatch.setattr(bm, "_sleep", sleeps.append)
    monkeypatch.setattr(bm, "_jitter", lambda: 1.0)
    return sleeps


def _stmt(rows, columns=("c1", "c2"), state="SUCCEEDED", error=None):
    return NS(
        status=NS(state=NS(value=state), error=NS(message=error) if error else None),
        manifest=NS(schema=NS(columns=[NS(name=c) for c in columns])),
        result=NS(data_array=[list(r) for r in rows]),
    )


class FakeGenie:
    """Answers keyed by question text: ``{"sql": ..., "rows": ..., "state": ...}``,
    ``{"text": ...}`` (no SQL) or ``{"raise": Exception}``."""

    def __init__(self, answers):
        self.answers = answers
        self.calls = []
        self._results = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def start_conversation_and_wait(self, space_id, content, *, timeout=None, **_):
        with self._lock:
            self.calls.append(("start", space_id, content, timeout))
            n = next(self._ids)
        return self._message(content, n, f"c{n}")

    def create_message_and_wait(self, space_id, conversation_id, content, *, timeout=None, **_):
        with self._lock:
            self.calls.append(("message", space_id, conversation_id, content, timeout))
            n = next(self._ids)
        return self._message(content, n, conversation_id)

    def _message(self, content, n, conversation_id):
        a = self.answers[content]
        if "raise" in a:
            raise a["raise"]
        atts = []
        if a.get("text"):
            atts.append(NS(attachment_id=f"t{n}", text=NS(content=a["text"]), query=None))
        if "sql" in a:
            atts.append(NS(attachment_id=f"a{n}", text=None, query=NS(query=a["sql"])))
            self._results[f"a{n}"] = _stmt(a.get("rows", []), state=a.get("state", "SUCCEEDED"), error=a.get("error"))
        return NS(
            conversation_id=conversation_id,
            message_id=f"m{n}",
            id=f"m{n}",
            status=NS(value="COMPLETED"),
            error=None,
            attachments=atts,
        )

    def get_message_attachment_query_result(self, space_id, conversation_id, message_id, attachment_id):
        with self._lock:
            self.calls.append(("result", space_id, conversation_id, message_id, attachment_id))
        return NS(statement_response=self._results[attachment_id])


class FakeStatements:
    def __init__(self, rows):
        self.rows = rows
        self.calls = []

    def execute_statement(self, statement, warehouse_id, **kw):
        self.calls.append((statement, warehouse_id, kw))  # list.append is atomic under the GIL
        return _stmt(self.rows)


def _ws(answers, expected_rows=None):
    return NS(genie=FakeGenie(answers), statement_execution=FakeStatements(expected_rows or []))


@pytest.fixture
def questions():
    return load_questions(QUESTIONS)


GOOD_ANSWERS = {
    "What is total net revenue?": {"sql": "SELECT SUM(x) FROM t", "rows": [["1000.50"]]},
    "How many orders are there per order priority?": {
        "sql": "SELECT p, COUNT(*) FROM o GROUP BY p",
        "rows": [["2-HIGH", "2"], ["1-urgent", "3"]],
    },
    "Which region has the most customers?": {"sql": "SELECT r, COUNT(*) FROM c GROUP BY r", "rows": [["ASIA", "30"]]},
    "Describe the supplier table.": {"text": "The supplier table has one row per supplier."},
}


def test_load_questions(questions):
    assert [q.id for q in questions] == ["q01", "q02", "q03", "q04"]
    assert questions[0].expected_answer == 1000.5 and questions[0].tags == ["revenue"]
    assert questions[1].expected_answer == [["1-URGENT", 3], ["2-HIGH", 2]]
    assert questions[2].expected_sql.startswith("SELECT r_name") and questions[2].tags == ["region"]
    assert not questions[3].has_expectation and questions[3].tags == []


@pytest.mark.parametrize(
    "text, message",
    [
        ("- id: a\n  question: x\n- id: a\n  question: y\n", "duplicate id"),
        ("- question: x\n", "missing 'id'"),
        ("- id: a\n  question: ''\n", "empty question"),
        ("- id: a\n  question: x\n  answer: 1\n", "unknown keys"),
        ("id: a\n", "expected a YAML list"),
    ],
)
def test_load_questions_rejects_bad_input(tmp_path, text, message):
    f = tmp_path / "q.yml"
    f.write_text(text)
    with pytest.raises(ValueError, match=message):
        load_questions(f)


def test_load_questions_accepts_questions_mapping(tmp_path):
    f = tmp_path / "q.yml"
    f.write_text("questions:\n  - id: a\n    question: x\n")
    assert [q.id for q in load_questions(f)] == ["a"]


def test_run_benchmark_captures_sql_and_matches(questions):
    ws = _ws(GOOD_ANSWERS, expected_rows=[["asia", 30]])
    results = run_benchmark(SPACE, questions, ws, timeout_s=30, warehouse_id="wh")
    by_id = {r.question_id: r for r in results}
    assert by_id["q01"].sql == "SELECT SUM(x) FROM t" and by_id["q01"].matches_expected is True
    assert by_id["q02"].matches_expected is True  # row order and case ignored
    assert by_id["q03"].matches_expected is True  # compared with expected_sql rows
    assert by_id["q04"].sql_generated is False and by_id["q04"].matches_expected is None
    assert by_id["q04"].text.startswith("The supplier table")
    assert by_id["q01"].columns == ["c1", "c2"] and by_id["q01"].conversation_id
    # one conversation per question, timeout passed through
    starts = [c for c in ws.genie.calls if c[0] == "start"]
    assert len(starts) == 4 and all(c[1] == SPACE and c[3].total_seconds() == 30 for c in starts)
    assert ws.statement_execution.calls[0][1] == "wh"


def test_expected_sql_without_warehouse_is_not_evaluated(questions):
    ws = _ws(GOOD_ANSWERS)
    results = run_benchmark(SPACE, questions, ws)
    assert results[2].matches_expected is None
    assert ws.statement_execution.calls == []


def test_wrong_answers_failed_sql_and_errors_are_recorded(questions):
    answers = dict(GOOD_ANSWERS)
    answers["What is total net revenue?"] = {"sql": "SELECT 1", "rows": [["999"]]}
    answers["How many orders are there per order priority?"] = {
        "sql": "SELECT bad",
        "state": "FAILED",
        "error": "UNRESOLVED_COLUMN",
    }
    answers["Which region has the most customers?"] = {"raise": TimeoutError("timed out after 120s")}
    results = run_benchmark(SPACE, questions, _ws(answers), warehouse_id="wh")
    r1, r2, r3, r4 = results
    assert r1.sql_succeeded and r1.matches_expected is False
    assert r2.sql_generated and not r2.sql_succeeded and r2.matches_expected is False
    assert "UNRESOLVED_COLUMN" in r2.error
    assert r3.error.startswith("TimeoutError") and r3.matches_expected is False
    assert r4.error is None  # the run continued after the failure


def test_numeric_tolerance_and_scalar_in_first_row():
    assert bm._match_answer([["SUPPLIER#1", "1000.5000001"]], 1000.5)
    assert not bm._match_answer([["x"], ["1000.5"]], 1000.5)  # only the first row counts
    assert not bm._match_answer([], 1)
    assert bm._match_answer([["1,234.00"]], 1234)
    assert bm._rows_equal([["a", None]], [["A", "NULL"]])
    assert not bm._rows_equal([["a"]], [["a"], ["a"]])


def _r(qid, gen, ok, match, error=None):
    return Result(
        question_id=qid, question=qid, sql_generated=gen, sql_succeeded=ok, matches_expected=match, error=error
    )


def test_score_accuracy_uses_expectations_when_present():
    s = score(
        [
            _r("a", True, True, True),
            _r("b", True, True, False),
            _r("c", True, True, True),
            _r("d", True, False, False, error="x"),
            _r("e", True, True, None),
            _r("f", False, False, None),
        ]
    )
    assert (s.total, s.sql_generated, s.sql_succeeded) == (6, 5, 4)
    assert (s.with_expectations, s.matches_expected, s.errors) == (4, 2, 1)
    assert s.accuracy == pytest.approx(0.5) and s.accuracy_basis == "expected"
    assert not s.passes_gate


def test_score_falls_back_to_succeeded_and_handles_empty():
    s = score([_r("a", True, True, None), _r("b", True, True, None), _r("c", False, False, None)])
    assert s.accuracy == pytest.approx(2 / 3) and s.accuracy_basis == "succeeded"
    assert score([]).accuracy == 0.0
    assert score([_r(str(i), True, True, i < 7) for i in range(10)]).passes_gate  # 70% meets the gate
    assert ACCURACY_GATE == 0.70


def test_score_definition_is_documented():
    doc = bm.__doc__
    for phrase in (
        "Scoring definition",
        "accuracy",
        "with_expectations",
        "sql_succeeded / total",
        "0.70",
        "unit_mismatch",
        "eval-runs",
        "Stop rule",
        "benchmark_question_ids",
    ):
        assert phrase in doc


def test_write_results_md(tmp_path, questions):
    results = run_benchmark(SPACE, questions, _ws(GOOD_ANSWERS, expected_rows=[["ASIA", "30"]]), warehouse_id="wh")
    results[0].question = "Revenue | by region?"
    summary = score(results)
    out = write_results_md(summary, results, tmp_path / "tuning" / "benchmark_results.md")
    text = out.read_text()
    assert text.startswith("# Benchmark results")
    assert "| Accuracy | 100.0% (expected) |" in text and "| Gate (>= 70%) | pass |" in text
    assert "Revenue \\| by region?" in text  # pipes escaped in table cells
    assert "| q04 |" in text and "| n/a |" in text
    assert "```sql\nSELECT SUM(x) FROM t\n```" in text and "_No SQL generated._" in text
    header = next(line for line in text.splitlines() if line.startswith("| ID |"))
    row = next(line for line in text.splitlines() if line.startswith("| q02 |"))
    assert header.count("|") == row.count("|")  # same number of columns


# ---------------------------------------------------------------------------
# Question sets and coverage
# ---------------------------------------------------------------------------


def test_load_question_set_parses_tags_and_splits():
    qs = load_question_set(QUESTION_SET)
    assert [q.id for q in qs] == ["x001", "s001", "s002"]  # files sorted by name: cross.yml, simple.yml
    x, s1, s2 = qs
    assert x.type == "cross_view" and x.views == ["mv_orders", "mv_suppliers"]
    assert x.measures == ["mv_orders.Order Count", "mv_suppliers.Supplier Count"] and x.dimensions == ["Nation"]
    assert s1.type == "simple" and s1.views == ["mv_orders"] and s1.measures == ["Order Count"] and s1.split is None
    assert s2.split == "holdout" and s2.dimensions == ["Region"] and "returns" in s2.tags
    assert "${target_catalog}" in x.expected_sql  # tokens are kept


def test_load_question_set_rejects_cross_file_duplicates_and_bad_input(tmp_path):
    (tmp_path / "a.yml").write_text("- id: q1\n  question: x\n")
    (tmp_path / "b.yml").write_text("- id: q1\n  question: y\n")
    with pytest.raises(ValueError, match="duplicate id 'q1' \\(also in a.yml\\)"):
        load_question_set(tmp_path)
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError, match="no \\*.yml"):
        load_question_set(empty)
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "q.yml").write_text("- id: q1\n  question: x\n  split: train\n")
    with pytest.raises(ValueError, match="split"):
        load_question_set(bad)


ORDERS_MEASURES = ["Order Count", "Net Revenue", "Return Rate"]
ORDERS_DIMS = ["Order Year", "Region"]
SINGLE_TYPES = [t for t in bm.SINGLE_TURN_TYPES if t != "cross_view"]


def _q(qid, qtype, views, measures=(), dims=(), sql="SELECT 1"):
    tags = [f"type:{qtype}"] + [f"view:{v}" for v in views]
    tags += [f"measure:{m}" for m in measures] + [f"dimension:{d}" for d in dims]
    return Question(id=qid, question=f"question {qid}", expected_sql=sql, tags=tags)


def _set(n=100, n_cross=25, n_parts=20):
    """A question set that meets every coverage rule with the defaults."""
    qs = [
        _q(
            f"x{i:03d}",
            "cross_view",
            ["mv_orders", "mv_suppliers"],
            ["mv_orders.Net Revenue", "mv_suppliers.Supplier Count"],
            ["Nation"],
        )
        for i in range(n_cross)
    ]
    qs += [_q(f"p{i:03d}", "simple", ["mv_parts"], ["Part Count"], ["Brand"]) for i in range(n_parts)]
    for i in range(n - n_cross - n_parts):
        qs.append(
            _q(
                f"s{i:03d}",
                SINGLE_TYPES[i % len(SINGLE_TYPES)],
                ["mv_orders"],
                [ORDERS_MEASURES[i % 3]],
                [ORDERS_DIMS[i % 2]],
            )
        )
    return qs


def test_coverage_ok_for_a_complete_set():
    rep = coverage(_set(), MV_DIR)
    assert rep.ok, rep.problems
    assert rep.total == 100 and rep.cross_view == 25 and rep.cross_view_share == pytest.approx(0.25)
    assert rep.per_view == {"mv_orders": 80, "mv_parts": 20, "mv_suppliers": 25}
    assert rep.per_measure["mv_orders.Net Revenue"] >= 25 and rep.per_dimension["mv_suppliers.Nation"] == 25
    assert set(rep.type_mix) == set(bm.SINGLE_TURN_TYPES)
    assert rep.to_dict()["ok"] is True and "coverage: ok" in rep.to_text()


@pytest.mark.parametrize(
    "kwargs, problem",
    [
        ({"n": 99}, "99 questions; need at least 100"),
        ({"n": 499, "n_cross": 125}, "499 questions; at most 498 allowed"),
        ({"n_parts": 11}, "metric view mv_parts: 11 questions; need at least 12"),
        ({"n_cross": 24}, "cross-view share 24.0% (24/100)"),
    ],
)
def test_coverage_fails_on_each_rule(kwargs, problem):
    rep = coverage(_set(**kwargs), [MV_DIR])
    assert not rep.ok
    assert len(rep.problems) == 1 and rep.problems[0].startswith(problem), rep.problems


def test_coverage_reports_gaps_and_unknown_tags():
    qs = _set()
    qs = [q for q in qs if "Region" not in q.dimensions]  # Region never asked
    qs += [_q(f"e{i}", "simple", ["mv_orders"], ["Order Count"]) for i in range(100 - len(qs))]
    qs[-1].tags = ["view:mv_nope", "measure:Bogus", "dimension:mv_parts.Nope"]  # no type tag either
    qs[-2].expected_sql = None
    qs[-3].tags = ["type:trick", "view:mv_orders"]
    text = "\n".join(coverage(qs, MV_DIR).problems)
    assert "metric view mv_orders: dimensions never asked about: Region" in text
    assert "1 question(s) without a type: tag" in text
    assert "1 question(s) without expected_sql" in text
    assert "unknown types: e" in text and ":trick" in text
    assert "unknown views:" in text and ":mv_nope" in text
    assert "unknown measures:" in text and ":Bogus" in text
    assert "unknown dimensions:" in text and ":mv_parts.Nope" in text


def test_coverage_unqualified_tags_credit_the_questions_views():
    rep = coverage([_q("a", "simple", ["mv_orders"], ["order count"], ["region"])], MV_DIR)
    assert rep.per_measure["mv_orders.Order Count"] == 1 and rep.per_dimension["mv_orders.Region"] == 1
    # without a view tag, every view with that column is credited
    rep = coverage([_q("b", "simple", [], ["Supplier Count"])], MV_DIR)
    assert rep.per_measure["mv_suppliers.Supplier Count"] == 1


def test_coverage_cli(tmp_path, capsys):
    good = tmp_path / "good"
    good.mkdir()
    rows = [{"id": q.id, "question": q.question, "expected_sql": q.expected_sql, "tags": q.tags} for q in _set()]
    (good / "all.yml").write_text(yaml.safe_dump(rows, sort_keys=False))
    assert bm.main(["coverage", str(good), str(MV_DIR)]) == 0
    assert "coverage: ok" in capsys.readouterr().out
    (good / "all.yml").write_text(yaml.safe_dump(rows[:99], sort_keys=False))
    assert bm.main(["coverage", str(good), str(MV_DIR), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["ok"] is False
    assert bm.main(["coverage", str(tmp_path / "missing"), str(MV_DIR)]) == 2


# ---------------------------------------------------------------------------
# Splits and space benchmarks
# ---------------------------------------------------------------------------


def test_assign_splits_is_stable_and_explicit_split_wins():
    ids = [f"s{i:03d}" for i in range(1, 21)]
    first = assign_splits([Question(i, "x") for i in ids])
    second = assign_splits([Question(i, "x") for i in reversed(ids)])
    assert first == second
    # pinned: the split depends only on sha256(id), so it must not change between releases
    assert sorted(k for k, v in first.items() if v == "holdout") == ["s003", "s014", "s017", "s018"]
    many = assign_splits([Question(f"q{i}", "x") for i in range(1000)])
    assert 150 <= sum(v == "holdout" for v in many.values()) <= 250
    pinned = Question("s003", "x", split="tuning")
    assert assign_splits([pinned]) == {"s003": "tuning"} and pinned.split == "tuning"
    assert set(assign_splits([Question(i, "x") for i in ids], holdout=0.0).values()) == {"tuning"}
    with pytest.raises(ValueError):
        assign_splits([], holdout=1.0)


def test_to_space_benchmarks_shape():
    qs = load_question_set(QUESTION_SET)
    section = to_space_benchmarks(qs)
    items = section["questions"]
    assert [i["id"] for i in items] == sorted(i["id"] for i in items)
    by_id = {i["id"]: i for i in items}
    x = by_id[benchmark_id("x001")]
    assert x["question"] == ["Compare order count and supplier count by nation."]
    assert x["answer"][0]["format"] == "SQL" and len(x["answer"]) == 1
    assert "".join(x["answer"][0]["content"]) == qs[0].expected_sql  # tokenized SQL kept as lines
    assert all(len(i["id"]) == 32 and int(i["id"], 16) >= 0 for i in items)
    assert benchmark_id("x001") == benchmark_id("x001") != benchmark_id("x002")


def test_to_space_benchmarks_limits():
    qs = [Question(f"q{i}", f"question {i}", expected_sql="SELECT 1") for i in range(500)]
    assert len(to_space_benchmarks(qs)["questions"]) == 500
    with pytest.raises(ValueError, match="at most 500"):
        to_space_benchmarks(qs + [Question("q500", "x", expected_sql="SELECT 1")])
    with pytest.raises(ValueError, match="needs expected_sql"):
        to_space_benchmarks([Question("a", "x")])
    with pytest.raises(ValueError, match="duplicate"):
        to_space_benchmarks([Question("a", "x", expected_sql="S"), Question("a", "y", expected_sql="S")])


# ---------------------------------------------------------------------------
# Scoring: unit_mismatch and per-split accuracy
# ---------------------------------------------------------------------------


def test_unit_mismatch_is_flagged_but_still_a_miss():
    qs = [
        Question("r1", "What share of orders are returned?", expected_answer=0.25, tags=["type:ratio"]),
        Question("r2", "Return rate for ASIA?", expected_answer=0.125),
        Question("r3", "Return rate by region?", expected_answer=[["ASIA", 0.125], ["EUROPE", 0.5]]),
        Question("c1", "How many orders?", expected_answer=3),
        Question("r4", "Exact ratio?", expected_answer=0.25, tags=["type:ratio"]),
    ]
    answers = {
        qs[0].question: {"sql": "SELECT 25", "rows": [["25.0"]]},  # x100
        qs[1].question: {"sql": "SELECT 0.00125", "rows": [["0.00125"]]},  # /100
        qs[2].question: {"sql": "SELECT", "rows": [["europe", "50"], ["asia", "12.5"]]},
        qs[3].question: {"sql": "SELECT 300", "rows": [["300"]]},  # integer count: not a unit mismatch
        qs[4].question: {"sql": "SELECT 0.25", "rows": [["0.25"]]},
    }
    results = run_benchmark(SPACE, qs, _ws(answers))
    flags = {r.question_id: (r.matches_expected, r.unit_mismatch) for r in results}
    assert flags == {
        "r1": (False, True),
        "r2": (False, True),
        "r3": (False, True),
        "c1": (False, False),
        "r4": (True, False),
    }
    s = score(results)
    assert s.unit_mismatch == 3 and s.matches_expected == 1


def test_unit_mismatch_against_expected_sql_rows():
    q = Question("r", "Return rate?", expected_sql="SELECT ...")
    ws = _ws({"Return rate?": {"sql": "SELECT 12.5", "rows": [["12.5"]]}}, expected_rows=[["0.125"]])
    (r,) = run_benchmark(SPACE, [q], ws, warehouse_id="wh")
    assert r.matches_expected is False and r.unit_mismatch is True


def test_score_per_split_accuracy():
    results = [
        Result("a", "a", matches_expected=True, split="tuning"),
        Result("b", "b", matches_expected=False, split="tuning"),
        Result("c", "c", matches_expected=True, split="tuning"),
        Result("d", "d", matches_expected=True, split="holdout"),
        Result("e", "e", matches_expected=None, split="holdout"),  # no expectation: not scored
        Result("f", "f", matches_expected=False),
    ]
    s = score(results)
    assert s.tuning == {"n": 3, "correct": 2, "accuracy": pytest.approx(2 / 3)}
    assert s.holdout == {"n": 1, "correct": 1, "accuracy": 1.0}
    s = score(results, splits={"f": "holdout", "d": "tuning"})
    assert (s.tuning["n"], s.tuning["correct"]) == (4, 3) and (s.holdout["n"], s.holdout["correct"]) == (1, 0)
    assert score([]).tuning == {"n": 0, "correct": 0, "accuracy": 0.0}


# ---------------------------------------------------------------------------
# Backoff and bounded concurrency
# ---------------------------------------------------------------------------


class HttpError(Exception):
    def __init__(self, status_code, message="boom"):
        super().__init__(message)
        self.status_code = status_code


def test_with_backoff_retries_429_and_5xx(no_sleep):
    calls = iter([HttpError(429), HttpError(503), "ok"])

    def fn():
        item = next(calls)
        if isinstance(item, Exception):
            raise item
        return item

    assert bm._with_backoff(fn, base_s=2.0) == "ok"
    assert no_sleep == [2.0, 4.0]  # exponential


def test_with_backoff_does_not_retry_client_errors_and_gives_up(no_sleep):
    def bad_request():
        raise HttpError(400)

    with pytest.raises(HttpError):
        bm._with_backoff(bad_request)
    assert no_sleep == []

    def always_429():
        raise HttpError(429)

    with pytest.raises(HttpError):
        bm._with_backoff(always_429, retries=3, base_s=1.0, max_s=3.0)
    assert no_sleep == [1.0, 2.0, 3.0]  # capped at max_s


def test_with_backoff_recognizes_sdk_errors():
    errors = pytest.importorskip("databricks.sdk.errors")
    assert bm._is_retryable(errors.TooManyRequests("slow down"))
    assert not bm._is_retryable(errors.NotFound("missing"))
    assert not bm._is_retryable(TimeoutError("timed out"))


class FlakyGenie(FakeGenie):
    """Raises HTTP 429 on the first attempt of each question; tracks concurrency."""

    def __init__(self, answers):
        super().__init__(answers)
        self.seen = set()
        self.active = 0
        self.max_active = 0

    def start_conversation_and_wait(self, space_id, content, *, timeout=None, **kw):
        with self._lock:
            first = content not in self.seen
            self.seen.add(content)
            self.active += 1
            self.max_active = max(self.max_active, self.active)
        try:
            time.sleep(0.01)
            if first:
                raise HttpError(429, "RESOURCE_EXHAUSTED")
            return super().start_conversation_and_wait(space_id, content, timeout=timeout, **kw)
        finally:
            with self._lock:
                self.active -= 1


def test_run_benchmark_bounded_concurrency_and_429_backoff(questions, no_sleep):
    many = questions * 3
    many = [Question(f"{q.id}-{i}", q.question, q.expected_sql, q.expected_answer, q.tags) for i, q in enumerate(many)]
    ws = NS(genie=FlakyGenie(GOOD_ANSWERS), statement_execution=FakeStatements([["ASIA", "30"]]))
    results = run_benchmark(SPACE, many, ws, warehouse_id="wh", max_workers=2)
    assert [r.question_id for r in results] == [q.id for q in many]  # order kept
    assert all(r.error is None for r in results)
    assert sum(r.matches_expected is True for r in results) == 9
    assert ws.genie.max_active <= 2
    assert len(no_sleep) == 4  # one 429 per distinct question text, each retried once


# ---------------------------------------------------------------------------
# Genie benchmark evaluation runs
# ---------------------------------------------------------------------------


def _sql_resp(sql, rows, state="SUCCEEDED"):
    return {
        "response": sql,
        "response_type": "SQL",
        "sql_execution_result": {
            "status": {"state": state},
            "manifest": {"schema": {"columns": [{"name": "v"}]}},
            "result": {"data_array": rows},
        },
    }


class FakeApi:
    """Fake ``ws.api_client`` for the eval-runs API: RUNNING -> DONE, two result pages."""

    def __init__(self, questions, final_status="DONE", polls_running=1, throttle_first_get=True):
        self.calls = []
        self.final_status = final_status
        self.polls_running = polls_running
        self.throttle = throttle_first_get
        b = {q.id: benchmark_id(q.id) for q in questions}
        self.items = [
            {"result_id": "r1", "benchmark_question_id": b["s001"], "question": "q1", "status": "DONE"},
            {"result_id": "r2", "benchmark_question_id": b["s002"], "question": "q2", "status": "DONE"},
            {"result_id": "r3", "benchmark_question_id": b["x001"], "question": "q3", "status": "DONE"},
            {"result_id": "r4", "benchmark_question_id": "f" * 32, "question": "Unknown?", "status": "DONE"},
        ]
        self.details = {
            "r1": {"assessment": "GOOD", "actual_response": [_sql_resp("SELECT 3", [["3"]])]},
            "r2": {
                "assessment": "BAD",
                "actual_response": [_sql_resp("SELECT 25", [["25"]]), {"response": "Rate", "response_type": "TEXT"}],
                "expected_response": [_sql_resp("SELECT 0.25", [["0.25"]])],
            },
            "r3": {"assessment": "NEEDS_REVIEW", "actual_response": [{"response": "No SQL", "response_type": "TEXT"}]},
            "r4": {"assessment": "GOOD", "manual_assessment": True, "actual_response": []},
        }

    def do(self, method, path, body=None, query=None):
        self.calls.append((method, path, body, query))
        if method == "POST":
            return {"eval_run_id": "run1", "eval_run_status": "NOT_STARTED"}
        if path.endswith("/eval-runs/run1"):
            if self.throttle:
                self.throttle = False
                raise HttpError(429)
            self.polls_running -= 1
            if self.polls_running >= 0:
                return {"eval_run_id": "run1", "eval_run_status": "RUNNING", "num_done": 1}
            return {
                "eval_run_id": "run1",
                "eval_run_status": self.final_status,
                "num_questions": 4,
                "num_done": 4,
                "num_correct": 2,
                "num_needs_review": 1,
            }
        if path.endswith("/results"):
            if not (query or {}).get("page_token"):
                return {"eval_results": self.items[:2], "next_page_token": "p2"}
            return {"eval_results": self.items[2:]}
        result_id = path.rsplit("/", 1)[1]
        return {"result_id": result_id, **self.details[result_id]}


def test_run_eval_polls_pages_and_maps_results(no_sleep):
    qs = load_question_set(QUESTION_SET)
    assign_splits(qs)
    api = FakeApi(qs)
    run = run_eval(SPACE, NS(api_client=api), question_ids=["s001", "s002"], poll_s=10, questions=qs)
    post = api.calls[0]
    assert post[:2] == ("POST", f"/api/2.0/genie/spaces/{SPACE}/eval-runs")
    assert post[2] == {
        "benchmark_question_ids": [benchmark_id("s001"), benchmark_id("s002")],
        "execution_mode": "GENIE_EVAL_EXECUTION_MODE_CHAT",
    }
    assert run.eval_run_id == "run1" and run.status == "DONE" and run.num_correct == 2
    pages = [c for c in api.calls if c[1].endswith("/results")]
    assert [c[3] for c in pages] == [{"page_size": 100}, {"page_size": 100, "page_token": "p2"}]
    by_id = {r.question_id: r for r in run.results}
    assert list(by_id) == ["s001", "s002", "x001", "f" * 32]  # unmapped keeps the Genie id
    s1, s2, x1, unknown = by_id.values()
    assert s1.matches_expected is True and s1.sql == "SELECT 3" and s1.sql_succeeded and s1.rows == [["3"]]
    assert s2.matches_expected is False and s2.unit_mismatch is True and s2.text == "Rate"
    assert s2.split == "holdout" and s1.split == assign_splits([Question("s001", "x")])["s001"]
    assert x1.matches_expected is False and x1.needs_review is True and not x1.sql_generated
    assert unknown.matches_expected is True and unknown.assessment == "GOOD"  # a reviewed verdict is in assessment
    assert run.needs_review == ["x001"]
    # poll sleeps grow; the 429 on the first poll was retried with backoff
    assert no_sleep[0] == 10 and 2.0 in no_sleep and 15.0 in no_sleep
    s = score(run.results)
    assert (s.total, s.matches_expected, s.needs_review, s.unit_mismatch) == (4, 2, 1, 1)


@pytest.mark.parametrize("assessment", ["GOOD", "BAD", "NEEDS_REVIEW"])
@pytest.mark.parametrize("manual", [False, True])
def test_manual_assessment_is_a_flag_not_a_verdict(no_sleep, assessment, manual):
    # Real API (wave 1-7): every result had manual_assessment=false next to the real verdict.
    qs = load_question_set(QUESTION_SET)
    api = FakeApi(qs, throttle_first_get=False)
    for d in api.details.values():
        d["assessment"], d["manual_assessment"] = assessment, manual
    run = run_eval(SPACE, NS(api_client=api), questions=qs)
    assert {r.assessment for r in run.results} == {assessment}
    assert all(r.matches_expected is (assessment == "GOOD") for r in run.results)
    assert score(run.results).matches_expected == (len(run.results) if assessment == "GOOD" else 0)


def test_run_eval_without_question_ids_runs_all_and_fails_loud():
    qs = load_question_set(QUESTION_SET)
    api = FakeApi(qs, throttle_first_get=False)
    run_eval(SPACE, NS(api_client=api), questions=qs)
    assert api.calls[0][2] == {"execution_mode": "GENIE_EVAL_EXECUTION_MODE_CHAT"}  # no ids: all questions
    with pytest.raises(RuntimeError, match="ended EVALUATION_FAILED"):
        run_eval(SPACE, NS(api_client=FakeApi(qs, final_status="EVALUATION_FAILED")), questions=qs)
    with pytest.raises(TimeoutError, match="still"):
        run_eval(SPACE, NS(api_client=FakeApi(qs, polls_running=10**6)), timeout_s=-1)


# ---------------------------------------------------------------------------
# B36: row rescoring, basis, evaluation timeout
# ---------------------------------------------------------------------------

NO_ROWS = json.loads((FIXTURES / "eval_results" / "no_rows.json").read_text())


class SqlWarehouse:
    """Fake ``ws.statement_execution``: rows keyed by SQL text; unknown SQL fails."""

    def __init__(self, rows_by_sql):
        self.rows_by_sql = rows_by_sql
        self.calls = []

    def execute_statement(self, statement, warehouse_id, **kw):
        self.calls.append((statement, warehouse_id, kw))
        if statement not in self.rows_by_sql:
            return _stmt([], state="FAILED", error="TABLE_OR_VIEW_NOT_FOUND")
        return _stmt(self.rows_by_sql[statement])


def _no_rows_run(warehouse_rows=None, warehouse_id="wh-1", **kw):
    qs = load_question_set(QUESTION_SET)
    api = FakeApi(qs, throttle_first_get=False)
    api.details.update(json.loads(json.dumps(NO_ROWS["details"])))
    wh = SqlWarehouse(NO_ROWS["warehouse_rows"] if warehouse_rows is None else warehouse_rows)
    run = run_eval(SPACE, NS(api_client=api, statement_execution=wh), questions=qs, warehouse_id=warehouse_id, **kw)
    return {r.question_id: r for r in run.results}, run, wh


def test_eval_result_without_rows_is_scored_by_rerun():
    by_id, run, wh = _no_rows_run()
    s2, x1 = by_id["s002"], by_id["x001"]
    # x100 ratio answer: still a BAD verdict, now a unit mismatch from the rerun rows
    assert s2.basis == "rerun" and s2.unit_mismatch is True and s2.matches_expected is False
    assert s2.sql_succeeded and s2.rows == [["EUROPE", "25.0"], ["ASIA", "12.5"]]
    assert bm.failure_class(s2) == "unit_mismatch"
    # Genie could not grade x001; its rows match, so the rows decide
    assert x1.basis == "rerun" and x1.matches_expected is True and x1.needs_review is False
    assert run.needs_review == []
    # s001 had eval rows but no expected response, and its expected_sql is tokenized: nothing to compare
    assert by_id["s001"].basis == "none" and by_id["f" * 32].basis == "none"
    assert {c[0] for c in wh.calls} == set(NO_ROWS["warehouse_rows"])
    assert all(c[1] == "wh-1" and c[2]["row_limit"] == bm.RERUN_ROW_CAP for c in wh.calls)
    s = score(run.results)
    assert s.rows_basis == {"eval": 0, "rerun": 2, "none": 2} and s.unit_mismatch == 1


def test_eval_rows_are_basis_eval_and_no_warehouse_means_no_rerun():
    qs = load_question_set(QUESTION_SET)
    run = run_eval(SPACE, NS(api_client=FakeApi(qs, throttle_first_get=False)), questions=qs)
    assert {r.question_id: r.basis for r in run.results}["s002"] == "eval"  # both sides carried rows
    by_id, _, wh = _no_rows_run(warehouse_id=None)
    assert wh.calls == [] and by_id["s002"].basis == "none" and by_id["s002"].unit_mismatch is False
    assert by_id["x001"].needs_review is True


def test_rerun_failure_and_row_cap_leave_basis_none():
    rows = dict(NO_ROWS["warehouse_rows"])
    del rows["SELECT region, return_rate FROM expected"]  # expected SQL fails on the warehouse
    by_id, _, _ = _no_rows_run(rows)
    s2 = by_id["s002"]
    assert s2.basis == "none" and s2.unit_mismatch is False and "rerun failed" in s2.error
    assert s2.matches_expected is False  # the BAD verdict stands
    by_id, _, wh = _no_rows_run(row_cap=2)
    assert by_id["s002"].basis == "none" and "row cap" in by_id["s002"].error
    assert by_id["x001"].basis == "rerun"  # one row each, under the cap
    assert all(c[2]["row_limit"] == 2 for c in wh.calls)


def test_score_from_rows():
    assert bm.score_from_rows([["a", "1.0"]], [["A", 1]]) == (True, False)
    assert bm.score_from_rows([["25"]], [["0.25"]]) == (False, True)
    assert bm.score_from_rows([[25]], [0.25]) == (False, True)  # scalar items are one-column rows
    assert bm.score_from_rows([["3"]], [["4"]]) == (False, False)


@pytest.mark.parametrize(("n", "expected"), [(0, 1800), (10, 1800), (30, 1800), (233, 13980), (498, 29880)])
def test_eval_timeout_s(n, expected):
    assert bm.eval_timeout_s(n) == expected
    assert bm.eval_timeout_s(n) >= max(30 * 60, 60 * n)


def test_run_eval_default_timeout_is_sized_from_the_question_count(monkeypatch):
    seen = []

    def spy(n):
        seen.append(n)
        return 1800

    monkeypatch.setattr(bm, "eval_timeout_s", spy)
    qs = load_question_set(QUESTION_SET)
    run_eval(SPACE, NS(api_client=FakeApi(qs, throttle_first_get=False)), question_ids=["s001", "s002"], questions=qs)
    run_eval(SPACE, NS(api_client=FakeApi(qs, throttle_first_get=False)), questions=qs)
    run_eval(SPACE, NS(api_client=FakeApi(qs, throttle_first_get=False)), timeout_s=60)
    assert seen == [2, len(qs)]


REPO = Path(__file__).resolve().parents[1]
_TIMEOUT_LITERAL = re.compile(r"timeout_s\s*=\s*([0-9][0-9_]*)")


def test_no_plan_or_skill_passes_a_small_eval_timeout_literal():
    small = []
    for root in (REPO / "templates" / "run", REPO / "skills"):
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in (".md", ".py", ".ipynb", ".json", ".yml", ".yaml"):
                continue
            for m in _TIMEOUT_LITERAL.finditer(path.read_text(encoding="utf-8", errors="replace")):
                if int(m.group(1).replace("_", "")) < bm.EVAL_TIMEOUT_MIN_S:
                    small.append(f"{path.relative_to(REPO)}: {m.group(0)}")
    assert small == []


# ---------------------------------------------------------------------------
# Accuracy history and the asymptote rule
# ---------------------------------------------------------------------------


def _hist(tuning, holdout=None):
    holdout = holdout or [70.0] * len(tuning)
    return [
        {
            "iteration": i,
            "label": "baseline" if i == 0 else f"plan {i:02d}",
            "tuning": {"n": 1000, "correct": round(t * 10), "accuracy": t / 100},
            "holdout": {"n": 1000, "correct": round(h * 10), "accuracy": h / 100},
        }
        for i, (t, h) in enumerate(zip(tuning, holdout, strict=True))
    ]


@pytest.mark.parametrize(
    "tuning, holdout, reached, reason",
    [
        ([60.0, 69.2, 70.0], None, False, "2 tuning plan(s) applied"),
        ([60.0, 69.2, 70.0, 70.4], None, True, "gained < 1.0 pp"),
        ([60.0, 69.2, 70.0, 70.4], [65.0, 70.0, 68.0, 67.5], False, "holdout accuracy is 2.5 pp below its best"),
        ([60.0, 68.0, 70.0, 72.0], None, False, "still improving"),
        ([80.0, 90.0, 95.0, 100.0], None, True, "reached 100%"),
        ([60.0, 69.2, 70.0, 70.4], [65.0, 70.0, 68.0, 68.0], True, "holdout within 2.0 pp"),
    ],
)
def test_asymptote_rule(tuning, holdout, reached, reason):
    state = asymptote(_hist(tuning, holdout))
    assert state["reached"] is reached and reason in state["reason"], state
    assert state["fix_iterations"] == len(tuning) - 1 and not state["exhausted"]


def test_asymptote_reports_deltas_gap_and_exhaustion():
    state = asymptote(list(reversed(_hist([60.0, 69.2, 70.0, 70.4]))))  # order of entries does not matter
    assert state["last_deltas_pp"] == [0.8, 0.4] and state["holdout_gap_pp"] == 0.0
    state = asymptote(_hist([50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0]))
    assert not state["reached"] and state["exhausted"] and "6 tuning plans applied" in state["reason"]
    assert asymptote([])["reached"] is False


def test_append_history_and_history_entry(tmp_path):
    path = tmp_path / "tuning" / "accuracy_history.json"
    s = score(
        [
            Result("a", "a", matches_expected=True, split="tuning"),
            Result("b", "b", matches_expected=False, split="holdout"),
        ]
    )
    entry = history_entry(0, "baseline", s, eval_run_id="run0", started_at="2026-11-25T00:00:00+00:00")
    assert entry["tuning"] == {"n": 1, "correct": 1, "accuracy": 1.0} and entry["changes"] == []
    assert append_history(path, entry) == [entry]
    second = history_entry(1, "plan 01", s, changes=["mv_orders: comment"])
    hist = append_history(path, second)
    assert [h["iteration"] for h in hist] == [0, 1] and json.loads(path.read_text()) == hist
    with pytest.raises(ValueError, match="already recorded"):
        append_history(path, entry)
    with pytest.raises(ValueError, match="missing"):
        append_history(path, {"iteration": 5})


def test_write_iteration_md_lists_only_tuning_failures(tmp_path):
    hist = _hist([60.0, 69.2, 70.0, 70.4])
    entry = dict(hist[-1], eval_run_id="run3", changes=["mv_orders.Return Rate: format percentage"])
    results = [
        Result("t1", "tuning miss | pipe", matches_expected=False, split="tuning", unit_mismatch=True),
        Result("t2", "tuning hit", matches_expected=True, split="tuning"),
        Result("h1", "holdout miss", matches_expected=False, split="holdout"),
    ]
    out = write_iteration_md(
        tmp_path / "iterations" / "3.md",
        entry,
        state=asymptote(hist),
        results=results,
        plan_applied="tuning_plan_03.md",
        next_plan="tuning_plan_04.md",
    )
    text = out.read_text()
    assert text.startswith("# Tuning iteration 3: plan 03")
    assert "| Tuning accuracy | 70.4% (704/1000) |" in text and "| Asymptote reached | yes |" in text
    assert "| Plan applied | tuning_plan_03.md |" in text and "* mv_orders.Return Rate: format percentage" in text
    assert "| t1 | tuning miss \\| pipe |" in text and "t2" not in text
    assert "h1" not in text and "holdout miss" not in text


def test_write_results_md_has_split_and_unit_columns(tmp_path):
    results = [
        Result(
            "a", "a", sql_generated=True, sql_succeeded=True, matches_expected=False, split="tuning", unit_mismatch=True
        )
    ]
    text = write_results_md(score(results), results, tmp_path / "r.md").read_text()
    assert "| Unit mismatches | 1 |" in text and "| Tuning accuracy | 0.0% (0/1) |" in text
    header = next(line for line in text.splitlines() if line.startswith("| ID |"))
    row = next(line for line in text.splitlines() if line.startswith("| a |"))
    assert "Split" in header and "Unit mismatch" in header and header.count("|") == row.count("|")
    assert "Basis" in header and "| Row basis | eval 0, rerun 0, none 1 |" in text


def test_write_iteration_md_lists_unit_mismatches_as_their_own_class(tmp_path):
    hist = _hist([60.0])
    results = [
        Result(
            "u1",
            "ratio as pct",
            sql_generated=True,
            sql_succeeded=True,
            matches_expected=False,
            split="tuning",
            unit_mismatch=True,
            basis="rerun",
        ),
        Result("w1", "wrong", sql_generated=True, sql_succeeded=True, matches_expected=False, split="tuning"),
        Result("n1", "no sql", matches_expected=False, split="tuning"),
        Result("r1", "ungraded", matches_expected=False, split="tuning", needs_review=True),
        Result("f1", "failed sql", sql_generated=True, matches_expected=False, split="tuning"),
    ]
    assert [bm.failure_class(r) for r in results] == [
        "unit_mismatch",
        "wrong_answer",
        "no_sql",
        "needs_review",
        "sql_failed",
    ]
    assert bm.failure_class(Result("ok", "ok", matches_expected=True)) is None
    text = write_iteration_md(tmp_path / "1.md", hist[-1], results=results).read_text()
    for cls in bm.FAILURE_CLASSES:
        assert f"| {cls} | 1 |" in text
    assert "| u1 | ratio as pct | unit_mismatch | rerun |" in text
    section = text.split("## Unit mismatches", 1)[1]
    assert "* u1: ratio as pct (basis rerun)" in section and "w1" not in section


# ---------------------------------------------------------------------------
# Follow-up chains (B38)
# ---------------------------------------------------------------------------

FOLLOWUPS = FIXTURES / "followups.yml"
CHAIN_ANSWERS = {
    "What was net revenue for France?": {"sql": "SELECT 10", "rows": [["10"]]},
    "Now the same for all European customers.": {"sql": "SELECT 50", "rows": [["50"]]},
    "Split that by order year.": {"sql": "SELECT y, r", "rows": [["1995", "20"], ["1996", "30"]]},
    "How many orders are there?": {"sql": "SELECT 7", "rows": [["7"]]},
    "Only the urgent ones?": {"sql": "SELECT 3", "rows": [["3"]]},
}


def test_load_followup_chains():
    c01, c02 = load_questions(FOLLOWUPS)
    assert c01.is_chain and c01.type == bm.FOLLOWUP_TYPE and len(c01.turns) == 3
    assert c01.expected_sql is None and c01.has_expectation and c01.turns[2].expected_answer == [[1995, 20], [1996, 30]]
    tq = bm.turn_questions(c01)
    assert [t.id for t in tq] == ["c01.t1", "c01.t2", "c01.t3"] and all(t.split == "tuning" for t in tq)
    assert c02.turns[1].expected_sql == "SELECT 3" and not load_questions(QUESTIONS)[0].is_chain


@pytest.mark.parametrize(
    "text, message",
    [
        ("- id: c\n  question: x\n  tags: [type:followup]\n  turns: [{question: a}]\n", "1 turns; expected 2-4"),
        (
            "- id: c\n  question: x\n  tags: [type:followup]\n  turns: [{question: a}, {question: b}, {question: c},"
            " {question: d}, {question: e}]\n",
            "5 turns",
        ),
        (
            "- id: c\n  question: x\n  expected_sql: SELECT 1\n  tags: [type:followup]\n"
            "  turns: [{question: a}, {question: b}]\n",
            "put expectations on its turns",
        ),
        ("- id: c\n  question: x\n  tags: [type:simple]\n  turns: [{question: a}, {question: b}]\n", "has turns"),
        (
            "- id: c\n  question: x\n  tags: [type:followup]\n  turns: [{question: a, sql: b}, {question: b}]\n",
            "turn 1",
        ),
        ("- id: c\n  question: x\n  tags: [type:followup]\n  turns: [{question: ''}, {question: b}]\n", "empty"),
        ("- id: q\n  question: x\n  benchmark_version: 2\n", "no version_reason"),
        ("- id: q\n  question: x\n  version_reason: fixed\n", "no benchmark_version"),
        ("- id: q\n  question: x\n  benchmark_version: 0\n", "integer >= 1"),
        ("- id: q\n  question: x\n  benchmark_version: two\n", "integer >= 1"),
    ],
)
def test_load_questions_rejects_bad_chains_and_versions(tmp_path, text, message):
    p = tmp_path / "q.yml"
    p.write_text(text)
    with pytest.raises(ValueError, match=re.escape(message)):
        load_questions(p)


def test_run_chain_asks_every_turn_in_one_conversation():
    c01 = load_questions(FOLLOWUPS)[0]
    ws = _ws(CHAIN_ANSWERS)
    c = bm.run_chain(SPACE, c01, ws, timeout_s=30)
    sends = [call for call in ws.genie.calls if call[0] in ("start", "message")]
    assert [s[0] for s in sends] == ["start", "message", "message"]
    assert all(s[2] == "c1" for s in sends[1:]) and c.conversation_id == "c1"
    assert [r.question_id for r in c.turns] == ["c01.t1", "c01.t2", "c01.t3"]
    assert [r.matches_expected for r in c.turns] == [True, True, True] and c.matches_expected is True
    assert all(r.conversation_id == "c1" for r in c.turns) and c.turns_correct == 3


def test_run_chain_scores_per_turn_and_per_chain():
    c01 = load_questions(FOLLOWUPS)[0]
    answers = dict(CHAIN_ANSWERS)
    # Theme 4: the France filter carried into the European turn.
    answers["Now the same for all European customers."] = {"sql": "SELECT 10", "rows": [["10"]]}
    c = bm.run_chain(SPACE, c01, _ws(answers))
    assert [r.matches_expected for r in c.turns] == [True, False, True] and c.matches_expected is False
    fu = bm.score_chains([c])
    assert fu["chains"] == {"n": 1, "correct": 0, "accuracy": 0.0}
    assert fu["turns"]["n"] == 3 and fu["turns"]["correct"] == 2


def test_run_chain_stops_when_a_turn_cannot_be_sent():
    c01 = load_questions(FOLLOWUPS)[0]
    answers = dict(CHAIN_ANSWERS)
    answers["Now the same for all European customers."] = {"raise": RuntimeError("boom")}
    ws = _ws(answers)
    c = bm.run_chain(SPACE, c01, ws)
    assert [r.matches_expected for r in c.turns] == [True, False, False]
    assert "boom" in c.turns[1].error and c.turns[2].error.startswith("not asked:") and "c01.t2" in c.error
    assert not any(call[0] in ("start", "message") and "order year" in str(call) for call in ws.genie.calls)
    with pytest.raises(ValueError, match="no turns"):
        bm.run_chain(SPACE, Question("q", "x"), ws)


def test_run_chains_with_expected_sql_and_skips_single_questions(questions):
    chains = load_questions(FOLLOWUPS)
    ws = NS(genie=FakeGenie({**CHAIN_ANSWERS, **GOOD_ANSWERS}), statement_execution=FakeStatements([["7"]]))
    out = bm.run_chains(SPACE, questions + chains, ws, warehouse_id="wh", max_workers=2)
    assert [c.question_id for c in out] == ["c01", "c02"]
    c02 = out[1]
    assert [r.matches_expected for r in c02.turns] == [True, False] and c02.split == "holdout"
    assert len(ws.statement_execution.calls) == 2
    assert bm.score_chains(out)["chains"] == {"n": 2, "correct": 1, "accuracy": 0.5}


TOKEN_CHAIN = """\
- id: c09
  question: Net revenue for France, then Europe
  tags: [type:followup]
  turns:
    - question: What was net revenue for France?
      expected_sql: SELECT MEASURE(`Net Revenue`) FROM ${target_catalog}.${target_schema}.mv_rev WHERE c = 'FR'
    - question: Now the same for all European customers.
      expected_sql: SELECT MEASURE(`Net Revenue`) FROM ${target_catalog}.${target_schema}.mv_rev WHERE r = 'EUROPE'
"""
TOKEN_SINGLE = """\
- id: q09
  question: What is total net revenue?
  tags: [type:simple]
  expected_sql: SELECT MEASURE(`Net Revenue`) FROM ${target_catalog}.${target_schema}.mv_rev
"""


def _token_questions(tmp_path, text):
    p = tmp_path / "q.yml"
    p.write_text(text)
    return load_questions(p)


def test_render_questions_resolves_chain_turns_from_a_params_file(tmp_path):
    (chain,) = _token_questions(tmp_path, TOKEN_CHAIN)
    params = tmp_path / "resolved_target.json"
    params.write_text(json.dumps({"target_catalog": "cat", "target_schema": "sch", "warehouse_id": "wh"}))
    (out,) = bm.render_questions([chain], params)
    assert [t.expected_sql.split(" FROM ")[1].split()[0] for t in out.turns] == ["cat.sch.mv_rev"] * 2
    assert "${target_catalog}" in chain.turns[0].expected_sql  # the input stays tokenized


def test_render_questions_accepts_bundle_variable_names_and_untokenized_sql(tmp_path, questions):
    (single,) = _token_questions(tmp_path, TOKEN_SINGLE)
    (out,) = bm.render_questions([single], {"catalog": "c", "schema": "s"})
    assert out.expected_sql.endswith("FROM c.s.mv_rev")
    assert bm.render_questions(questions, None) == questions  # nothing to resolve: no params needed


def test_render_questions_without_params_or_with_unsafe_values_names_the_question(tmp_path):
    qs = _token_questions(tmp_path, TOKEN_CHAIN)
    with pytest.raises(ValueError, match=r"1 question\(s\) have tokenized expected_sql \(c09\); pass params"):
        bm.render_questions(qs, None)
    with pytest.raises(ValueError, match=r"'c09': unsafe parameter value"):
        bm.render_questions(qs, {"target_catalog": "cat; DROP TABLE x", "target_schema": "sch"})
    with pytest.raises(ValueError, match=r"'c09': unresolved parameter\(s\): \$\{target_schema\}"):
        bm.render_questions(qs, {"target_catalog": "cat"})


def test_run_chains_never_sends_tokenized_sql_to_the_warehouse(tmp_path):
    chains = _token_questions(tmp_path, TOKEN_CHAIN)
    ws = NS(genie=FakeGenie(CHAIN_ANSWERS), statement_execution=FakeStatements([["10"]]))
    (c,) = bm.run_chains(SPACE, chains, ws, warehouse_id="wh", params={"target_catalog": "cat", "target_schema": "sch"})
    sent = [stmt for stmt, _, _ in ws.statement_execution.calls]
    assert len(sent) == 2 and all("${" not in s and "cat.sch.mv_rev" in s for s in sent)
    assert [r.matches_expected for r in c.turns] == [True, False] and [r.error for r in c.turns] == [None, None]


def test_run_chains_and_run_benchmark_with_tokens_and_no_params_fail_before_asking(tmp_path):
    ws = NS(genie=FakeGenie({**CHAIN_ANSWERS, **GOOD_ANSWERS}), statement_execution=FakeStatements([["10"]]))
    with pytest.raises(ValueError, match="pass params"):
        bm.run_chains(SPACE, _token_questions(tmp_path, TOKEN_CHAIN), ws, warehouse_id="wh")
    with pytest.raises(ValueError, match="pass params"):
        bm.run_benchmark(SPACE, _token_questions(tmp_path, TOKEN_SINGLE), ws, warehouse_id="wh")
    with pytest.raises(ValueError, match="pass params"):
        bm.run_chain(SPACE, _token_questions(tmp_path, TOKEN_CHAIN)[0], ws, warehouse_id="wh")
    assert ws.genie.calls == [] and ws.statement_execution.calls == []
    # without a warehouse nothing is executed, so tokens are fine
    assert len(bm.run_chains(SPACE, _token_questions(tmp_path, TOKEN_CHAIN), ws)) == 1


def test_run_benchmark_resolves_tokens_with_params(tmp_path):
    ws = NS(genie=FakeGenie(GOOD_ANSWERS), statement_execution=FakeStatements([["1000.50"]]))
    (r,) = bm.run_benchmark(
        SPACE, _token_questions(tmp_path, TOKEN_SINGLE), ws, warehouse_id="wh", params={"catalog": "c", "schema": "s"}
    )
    assert r.matches_expected is True and ws.statement_execution.calls[0][0].endswith("FROM c.s.mv_rev")


def test_chains_stay_outside_the_gate(questions):
    chains = load_questions(FOLLOWUPS)
    ws = _ws({**GOOD_ANSWERS, **CHAIN_ANSWERS})
    alone = score(run_benchmark(SPACE, questions, _ws(GOOD_ANSWERS), max_workers=1))
    results = run_benchmark(SPACE, questions + chains, ws, max_workers=1)
    assert [r.question_id for r in results] == [q.id for q in questions]
    assert score(results).accuracy == alone.accuracy
    assert not any(call[0] == "message" for call in ws.genie.calls)
    assert to_space_benchmarks([questions[2], *chains]) == to_space_benchmarks([questions[2]])


def test_coverage_counts_chains_apart():
    base = coverage(_set(), MV_DIR)
    chains = load_questions(FOLLOWUPS)
    rep = coverage(_set() + chains, MV_DIR)
    assert rep.ok, rep.problems
    assert rep.total == base.total and rep.per_view == base.per_view and rep.type_mix == base.type_mix
    assert rep.followup_chains == 2 and rep.followup_turns == 5 and "follow-up chains: 2 (5 turns" in rep.to_text()
    bad = Question(
        "c9",
        "x",
        tags=["type:followup", "view:mv_nope"],
        turns=[bm.Turn("a", expected_sql="SELECT 1"), bm.Turn("b")],
    )
    problems = coverage(_set() + [bad], MV_DIR).problems
    assert any("follow-up turn(s) without expected_sql: c9.t2" in p for p in problems)
    assert any("unknown views: c9:mv_nope" in p for p in problems)


def test_write_iteration_md_reports_followups_and_defects_apart(tmp_path):
    hist = _hist([60.0])
    qs = [Question("t1", "a", split="tuning"), Question("t2", "b", split="tuning", benchmark_defect="empty answer")]
    results = [
        Result("t1", "real miss", matches_expected=False, split="tuning"),
        Result("t2", "suspect miss", matches_expected=False, split="tuning"),
    ]
    c01 = load_questions(FOLLOWUPS)[0]
    answers = dict(CHAIN_ANSWERS)
    answers["Split that by order year."] = {"sql": "SELECT 1", "rows": [["1"]]}
    chains = [bm.run_chain(SPACE, c01, _ws(answers))]
    text = write_iteration_md(tmp_path / "1.md", hist[-1], results=results, questions=qs, chains=chains).read_text()
    failures = text.split("## Tuning failures", 1)[1].split("## Unit mismatches", 1)[0]
    assert "| t1 | real miss |" in failures and "t2" not in failures and "| no_sql | 1 |" in failures
    defects = text.split("## Suspected benchmark defects", 1)[1]
    assert "* t2: suspect miss (reason: empty answer)" in defects
    fu = text.split("## Follow-up chains", 1)[1].split("## Tuning failures", 1)[0]
    assert "outside the tuning gate" in fu and "| Chains correct | 0.0% (0/1) |" in fu
    assert "| Turns correct | 66.7% (2/3) |" in fu and "| c01 | c01.t3 |" in fu
    assert "| Tuning accuracy | 60.0% (600/1000) |" in text


# ---------------------------------------------------------------------------
# Benchmark versions and suspected defects (B39)
# ---------------------------------------------------------------------------


def _vhist(versions, tuning):
    hist = _hist(tuning)
    for h, v in zip(hist, versions, strict=True):
        h["benchmark_version"] = v
    return hist


def test_asymptote_restarts_its_window_on_a_new_benchmark_version():
    v1 = asymptote(_vhist([1, 1, 1, 1], [60.0, 69.2, 70.0, 70.4]))
    assert v1["reached"] and v1["benchmark_version"] == 1 and not v1["window_restarted"]
    state = asymptote(_vhist([1, 1, 1, 1, 2], [60.0, 69.2, 70.0, 70.4, 66.0]))
    assert not state["reached"] and state["window_restarted"] and state["benchmark_version"] == 2
    assert "benchmark version 2 restarted the window" in state["reason"] and state["fix_iterations"] == 4
    assert state["last_deltas_pp"] == [] and state["holdout_gap_pp"] == 0.0
    state = asymptote(_vhist([1, 1, 1, 1, 2, 2, 2], [60.0, 69.2, 70.0, 70.4, 66.0, 66.5, 66.9]))
    assert state["reached"] and state["last_deltas_pp"] == [0.5, 0.4]
    # Missing benchmark_version is version 1: old histories behave as before.
    assert asymptote(_hist([60.0, 69.2, 70.0, 70.4]))["window_restarted"] is False


def test_history_entry_records_version_and_followup_apart():
    s = score([Result("a", "a", matches_expected=True, split="tuning")])
    fu = {"chains": {"n": 2, "correct": 1, "accuracy": 0.5}, "turns": {"n": 5, "correct": 4, "accuracy": 0.8}}
    entry = history_entry(3, "v2 baseline", s, benchmark_version=2, followup=fu)
    assert entry["benchmark_version"] == 2 and entry["followup"] == fu and entry["tuning"]["accuracy"] == 1.0
    assert history_entry(0, "b", s)["benchmark_version"] == 1 and "followup" not in history_entry(0, "b", s)


def test_benchmark_version_and_frozen_changes(tmp_path):
    v1 = tmp_path / "v1.yml"
    v1.write_text("- id: a\n  question: one\n  expected_sql: SELECT 1\n- id: b\n  question: two\n")
    before = load_questions(v1)
    assert bm.benchmark_version(before) == 1 and bm.benchmark_version([]) == 1
    assert bm.frozen_changes(before, load_questions(v1)) == []
    edited = tmp_path / "edited.yml"
    edited.write_text("- id: a\n  question: one, reworded\n  expected_sql: SELECT 1\n- id: b\n  question: two\n")
    assert bm.frozen_changes(before, load_questions(edited)) == ["a"]
    versioned = tmp_path / "versioned.yml"
    versioned.write_text(
        "- id: a\n  question: one, reworded\n  expected_sql: SELECT 1\n  benchmark_version: 2\n"
        "  version_reason: ambiguous wording\n"
        "- id: b\n  question: two\n  benchmark_defect: suspect\n  tags: [extra]\n"
        "- id: c\n  question: new\n  benchmark_version: 2\n  version_reason: coverage\n"
    )
    after = load_questions(versioned)
    assert bm.benchmark_version(after) == 2 and bm.frozen_changes(before, after) == []
    assert after[0].version_reason == "ambiguous wording"
    added = tmp_path / "added.yml"
    added.write_text("- id: a\n  question: one\n  expected_sql: SELECT 1\n- id: z\n  question: new\n")
    assert bm.frozen_changes(before, load_questions(added)) == ["b", "z"]  # b removed, z added at version 1


def test_benchmark_defects_and_review_point():
    qs = [Question(f"q{i:02d}", "x", split="tuning") for i in range(40)] + [Question("h", "x", split="holdout")]
    assert bm.benchmark_defects(qs) == {} and not bm.defect_review_due(qs)
    qs[0].benchmark_defect = "empty expected answer"
    qs[1].benchmark_defect = "ambiguous"
    assert bm.benchmark_defects(qs) == {"q00": "empty expected answer", "q01": "ambiguous"}
    assert not bm.defect_review_due(qs)  # 2/40 = 5%, not above
    qs[2].benchmark_defect = "wrong join"
    assert bm.defect_review_due(qs) and not bm.defect_review_due(qs, share=0.1)
    assert not bm.defect_review_due([Question("h", "x", split="holdout", benchmark_defect="x")])


# --------------------------------------------------------------------------- cross_view category (B24)

from genie_ontology_modeled_knowledge_sdk import relationships as rel_mod  # noqa: E402

ROUTING = FIXTURES / "routing.yml"
KPI_DASHBOARD = FIXTURES / "kpi_dashboard.json"
BACKLOG = FIXTURES / "local_mv_backlog.md"
RELATIONSHIPS = FIXTURES / "relationships.yml"


def test_is_cross_view_by_type_or_two_views():
    assert bm.is_cross_view(["type:cross_view", "view:a"])
    assert bm.is_cross_view(["type:simple", "view:a", "view:B"])
    assert not bm.is_cross_view(["type:simple", "view:a", "view:A"])
    assert not bm.is_cross_view([])


def test_cross_view_is_scored_separately_in_the_tuning_report(tmp_path):
    results = [
        Result("s1", "s", matches_expected=True, split="tuning", tags=["type:simple", "view:a"]),
        Result("x1", "x", matches_expected=True, split="tuning", tags=["type:cross_view", "view:a", "view:b"]),
        Result("x2", "x", matches_expected=False, split="tuning", tags=["type:breakdown", "view:a", "view:b"]),
        Result("x3", "x", matches_expected=True, split="holdout", tags=["type:cross_view"]),
    ]
    s = score(results)
    assert s.tuning == {"n": 3, "correct": 2, "accuracy": 2 / 3}  # still inside the gated accuracy
    assert s.cross_view["all"] == {"n": 3, "correct": 2, "accuracy": 2 / 3}
    assert s.cross_view["tuning"] == {"n": 2, "correct": 1, "accuracy": 0.5}
    assert s.cross_view["holdout"]["n"] == 1
    entry = history_entry(1, "plan 1", s)
    assert entry["cross_view"]["tuning"]["correct"] == 1
    assert "cross_view" not in history_entry(0, "b", score([results[0]]))
    md = write_iteration_md(tmp_path / "1.md", entry, results=results).read_text()
    assert "| Cross-view accuracy, tuning (scored separately) | 50.0% (1/2) |" in md
    assert "Cross-view accuracy" in write_results_md(s, results, tmp_path / "r.md").read_text()


# --------------------------------------------------------------------------- query-time joins (B24)


def _infos():
    mk = rel_mod.MetricViewInfo
    return {
        "mv_orders": mk("mv_orders", fields=frozenset({"Region", "Order Key"}), measures=frozenset({"Net Revenue"})),
        "mv_supply": mk("mv_supply", fields=frozenset({"Region"}), measures=frozenset({"Supply Cost"})),
        "mv_lines": mk("mv_lines", fields=frozenset({"Order Key"}), measures=frozenset({"Qty"}), has_one_to_many=True),
    }


def test_query_time_join_examples_skip_one_to_many_and_disabled():
    exs = {e.relationship: e for e in bm.query_time_join_examples(rel_mod.load(RELATIONSHIPS), _infos())}
    ok = exs["orders_to_supply_by_region"]
    assert ok.sql and ok.skipped is None and ok.keys == [("Region", "Region")]
    assert "MEASURE(`Net Revenue`)" in ok.sql and "MEASURE(`Supply Cost`)" in ok.sql
    assert "${target_catalog}.${target_schema}.`mv_orders`" in ok.sql and "f.`Region` = t.`Region`" in ok.sql
    assert ok.question == "What are Net Revenue and Supply Cost by Region?"
    otm = exs["orders_to_lines_by_order"]
    assert otm.sql is None and "one_to_many" in otm.skipped and "mv_lines" in otm.skipped
    assert exs["supply_to_orders_no_qtj"].sql is None and "query_time_join" in exs["supply_to_orders_no_qtj"].skipped
    # No example SQL reads a one_to_many view.
    assert all("mv_lines" not in (e.sql or "") for e in exs.values())
    assert bm.check_query_time_join_sql(exs.values(), _infos()) == []


def test_query_time_join_guard_refuses_one_to_many_input():
    bad = bm.JoinExample("r", "mv_orders", "mv_lines", question="q?", sql="SELECT MEASURE(`Qty`) FROM x.`mv_lines`")
    nomeasure = bm.JoinExample("n", "mv_orders", "mv_supply", question="q2?", sql="SELECT 1")
    problems = bm.check_query_time_join_sql([bad, nomeasure], _infos())
    assert any("r: reads one_to_many" in p for p in problems) and any("MEASURE()" in p for p in problems)
    with pytest.raises(ValueError, match="one_to_many"):
        bm.to_space_example_sqls([bad], _infos())


def test_to_space_example_sqls_feed_the_geniespace():
    exs = bm.query_time_join_examples(rel_mod.load(RELATIONSHIPS), _infos())
    entries = bm.to_space_example_sqls(exs, _infos())
    assert len(entries) == 1 and entries[0]["question"].startswith("What are Net Revenue")
    assert isinstance(entries[0]["sql"], list) and entries[0]["sql"][0].startswith("SELECT f.`Region`")


def test_query_time_joins_preview_is_always_written(tmp_path):
    p = bm.write_query_time_joins_md(tmp_path, [], "shop")
    assert p == tmp_path / bm.QUERY_TIME_JOINS_PREVIEW
    text = p.read_text()
    assert "_No relationships._" in text and "Beta (DBR 19+)" in text and "MEASURE()" in text
    exs = bm.query_time_join_examples(rel_mod.load(RELATIONSHIPS), _infos())
    text = bm.write_query_time_joins_md(tmp_path, exs, "shop").read_text()
    assert "## orders_to_supply_by_region" in text and "```sql" in text and "`type:cross_view`" in text
    assert "skipped: mv_lines has one_to_many" in text and "## orders_to_lines_by_order" not in text


# --------------------------------------------------------------------------- KPI agreement (B28)


class KpiStatements:
    """Rows by SQL substring (first match wins)."""

    def __init__(self, by_substring, fail=None):
        self.by_substring, self.fail, self.calls = by_substring, fail, []

    def execute_statement(self, statement, warehouse_id, **kw):
        self.calls.append((statement, warehouse_id, kw))
        if self.fail and self.fail in statement:
            return _stmt([], state="FAILED", error="boom")
        rows = next(r for s, r in self.by_substring.items() if s in statement)
        return _stmt(rows, columns=("value",))


KPI_QUESTIONS = [
    Question("k1", "What is total net revenue?", tags=["type:simple", "tile:kpi_net_revenue"]),
    Question("k2", "What is the return share in Asia?", tags=["type:ratio", "tile:kpi_return_share"]),
]


def _kpi_ws(return_share_answer="0.25", fail=None):
    answers = {
        "What is total net revenue?": {"sql": "SELECT 1", "rows": [["1000.50"]]},
        "What is the return share in Asia?": {"sql": "SELECT 2", "rows": [[return_share_answer]]},
    }
    stmts = KpiStatements({"dash_return_share": [["0.25"]], "net_revenue": [["1000.5"]]}, fail=fail)
    return NS(genie=FakeGenie(answers), statement_execution=stmts)


def test_kpi_tiles_reads_counters_via_dataset_queries():
    tiles = bm.kpi_tiles(KPI_DASHBOARD, {"target_catalog": "cat", "target_schema": "sch"})
    assert [t.name for t in tiles] == ["kpi_net_revenue", "kpi_return_share"]  # the bar chart is not a KPI
    assert tiles[0].sql.startswith("SELECT SUM(`net_revenue`) AS `value` FROM (")
    assert "cat.sch.mv_orders" in tiles[0].sql
    assert tiles[0].local_measures == [] and tiles[1].local_measures == ["dash_return_share"]
    assert "= 'ASIA'" in tiles[1].sql  # parameter default filled by dashboard.dataset_queries


def test_kpi_agreement_rate_without_tiles_is_not_tested():
    assert bm.kpi_agreement_rate(0, []) is None  # not 1.0: no counter tiles means nothing was compared


def test_kpi_agreement_all_tiles_match():
    ws = _kpi_ws()
    mismatches = bm.kpi_agreement(KPI_DASHBOARD, SPACE, ws, warehouse_id="wh-1", questions=KPI_QUESTIONS)
    assert mismatches == []
    assert bm.kpi_agreement_rate(2, mismatches) == 1.0 >= bm.KPI_AGREEMENT_TARGET
    assert {c[1] for c in ws.genie.calls if c[0] == "start"} == {SPACE}  # only the SDK's own agent is asked
    assert all(c[1] == "wh-1" for c in ws.statement_execution.calls)


def test_kpi_agreement_lists_mismatch_with_both_values_and_backlog_row():
    ws = _kpi_ws(return_share_answer="25")
    mismatches = bm.kpi_agreement(
        KPI_DASHBOARD, SPACE, ws, warehouse_id="wh-1", questions=KPI_QUESTIONS, backlog_path=BACKLOG
    )
    assert len(mismatches) == 1
    m = mismatches[0]
    assert (m.tile, m.question_id, m.dashboard_value, m.agent_value) == ("kpi_return_share", "k2", "0.25", "25")
    assert m.local_measures == ["dash_return_share"] and m.backlog_row == "docs/recommendations/local_mv_backlog.md:5"
    assert bm.kpi_agreement_rate(2, mismatches) == 0.5 < bm.KPI_AGREEMENT_TARGET


def test_kpi_agreement_records_missing_question_and_failed_tile_query():
    ws = _kpi_ws(fail="SUM(`net_revenue`)")
    mismatches = bm.kpi_agreement(KPI_DASHBOARD, SPACE, ws, warehouse_id="wh-1", questions=KPI_QUESTIONS[1:])
    by_tile = {m.tile: m for m in mismatches}
    assert by_tile["kpi_net_revenue"].error == "no benchmark question tagged tile:kpi_net_revenue"
    assert "kpi_return_share" not in by_tile  # matched
    ws = _kpi_ws(fail="SUM(`net_revenue`)")
    failed = bm.kpi_agreement(KPI_DASHBOARD, SPACE, ws, warehouse_id="wh-1", questions=KPI_QUESTIONS)
    assert [m.tile for m in failed] == ["kpi_net_revenue"] and failed[0].error.startswith("tile query failed")


def test_kpi_agreement_never_asks_the_dashboard_genie():
    d = json.loads(KPI_DASHBOARD.read_text())
    ws = _kpi_ws()
    with pytest.raises(ValueError, match="D6"):
        bm.kpi_agreement(
            d, "dash-genie", ws, warehouse_id="wh", questions=KPI_QUESTIONS, dashboard_genie_space_id="dash-genie"
        )
    d["uiSettings"] = {"genieSpace": {"isEnabled": True, "spaceId": "linked-genie"}}
    with pytest.raises(ValueError, match="D6"):
        bm.kpi_agreement(d, "linked-genie", ws, warehouse_id="wh", questions=KPI_QUESTIONS)
    assert ws.genie.calls == []


# --------------------------------------------------------------------------- routing category (B32)

SUBAGENTS = {"sales_agent": "space-sales", "procurement_agent": "space-proc"}


class RoutingGenie(FakeGenie):
    """FakeGenie whose answers may carry ``subagents`` (space ids) on the message."""

    def _message(self, content, n, conversation_id):
        msg = super()._message(content, n, conversation_id)
        a = self.answers[content]
        if "subagents" in a:
            msg.subagents = [NS(space_id=s) for s in a["subagents"]]
        return msg


def test_load_routing_questions_and_kinds():
    qs = load_questions(ROUTING)
    assert [q.routing_kind for q in qs] == ["single", "multi", "negative", "single"]
    assert qs[1].expected_subagents == ["sales_agent", "procurement_agent"] and qs[2].is_routing
    assert not Question("a", "b").is_routing and Question("a", "b").routing_kind is None
    assert bm.routing_coverage(qs, SUBAGENTS) == []
    problems = bm.routing_coverage(qs[:1] + [Question("z", "q")], ["other"])
    assert "z: not a routing question (no expected_subagents)" in problems
    assert "no multi routing question" in problems and "no negative routing question" in problems
    assert "r001: unknown subagent 'sales_agent'" in problems


@pytest.mark.parametrize(
    "text, message",
    [
        ("- id: a\n  question: q\n  expected_subagents: [x, x]\n", "duplicates"),
        ("- id: a\n  question: q\n  expected_subagents: {x: 1}\n", "list of subagent names"),
    ],
)
def test_load_questions_rejects_bad_expected_subagents(tmp_path, text, message):
    p = tmp_path / "r.yml"
    p.write_text(text)
    with pytest.raises(ValueError, match=message):
        load_questions(p)


def test_routing_questions_stay_outside_the_gated_set():
    routing = load_questions(ROUTING)
    plain = Question("p1", "How much?", expected_sql="SELECT 1", tags=["type:simple"])
    assert [b["id"] for b in bm.to_space_benchmarks([plain, *routing])["questions"]] == [
        bm.to_space_benchmarks([plain])["questions"][0]["id"]
    ]
    ws = _ws({"How much?": {"sql": "SELECT 1", "rows": [["1"]]}}, [])
    assert [r.question_id for r in bm.run_benchmark(SPACE, [plain, *routing], ws, max_workers=1)] == ["p1"]
    assert not bm.defect_review_due(routing)


def test_run_routing_needs_agent_mode():
    ws = NS(genie=RoutingGenie({}), statement_execution=FakeStatements([]))
    with pytest.raises(ValueError, match="Chat mode ignores subagents"):
        bm.run_routing(SPACE, load_questions(ROUTING), ws, subagents=SUBAGENTS, mode="chat")
    with pytest.raises(ValueError, match="unknown subagent"):
        bm.run_routing(SPACE, load_questions(ROUTING), ws, subagents={"sales_agent": "s"})
    assert ws.genie.calls == []


def test_routing_failures_are_tracked_apart_from_sql_failures(tmp_path):
    answers = {
        # right subagent, wrong number: an SQL failure, not a routing failure
        "What is total net revenue in 1995?": {"sql": "S", "rows": [["999"]], "subagents": ["space-sales"]},
        # needs two subagents, got one: a routing failure
        "Compare revenue with supplier cost by region.": {"sql": "S", "rows": [["42"]], "subagents": ["space-sales"]},
        # negative question routed to a subagent
        "What is the weather tomorrow?": {"text": "I cannot answer that.", "subagents": ["space-proc"]},
        # routing not shown in the response
        "How many suppliers are there?": {"sql": "S", "rows": [["7"]]},
    }
    ws = NS(genie=RoutingGenie(answers), statement_execution=FakeStatements([]))
    rs = bm.run_routing(SPACE, load_questions(ROUTING), ws, subagents=SUBAGENTS, max_workers=1)
    by_id = {r.question_id: r for r in rs}
    assert all(c[1] == SPACE for c in ws.genie.calls if c[0] == "start")  # asked of the parent
    assert by_id["r001"].routing_ok and by_id["r001"].routing_failure is None
    assert by_id["r001"].sql_failure == "wrong_answer"
    assert by_id["r002"].routing_failure == "missed_subagent" and by_id["r002"].sql_failure is None
    assert by_id["r003"].routing_failure == "routed_negative"
    assert by_id["r004"].routed is None and by_id["r004"].routing_failure == "not_observed"
    s = bm.score_routing(rs)
    assert s["routing"] == {"n": 3, "correct": 1, "accuracy": 1 / 3}
    assert s["sql"] == {"n": 1, "correct": 0, "accuracy": 0.0}
    assert s["by_kind"]["multi"] == {"n": 1, "correct": 0, "accuracy": 0.0}
    assert s["routing_failures"] == {"not_observed": 1, "missed_subagent": 1, "extra_subagent": 0, "routed_negative": 1}
    assert s["sql_failures"]["wrong_answer"] == 1 and sum(s["sql_failures"].values()) == 1
    entry = history_entry(2, "plan 2", score([]), routing=s)
    assert entry["routing"]["routing"]["correct"] == 1 and entry["tuning"]["n"] == 0  # outside the gate
    md = write_iteration_md(tmp_path / "2.md", entry, routing=rs).read_text()
    assert "## Routing (Agent mode)" in md and "| Routing failures: missed_subagent | 1 |" in md
    assert "metric views, then subagent titles, descriptions and guidance, then parent instructions" in md
    assert "| r002 |" in md and "| r004 |" not in md  # holdout rows are not listed


def test_routed_subagents_extract_and_negative_routing():
    assert bm.routed_subagents(NS(attachments=[]), SUBAGENTS) is None
    assert bm.routed_subagents(NS(subagents=[]), SUBAGENTS) == []
    msg = {"research": [{"subagent": {"title": "procurement_agent"}}, {"subagent_space_id": "space-sales"}]}
    assert bm.routed_subagents(msg, SUBAGENTS) == ["procurement_agent", "sales_agent"]
    r = bm.RoutingResult("n", "q", "negative", [], [], Result("n", "q"))
    assert r.routing_ok and r.routing_failure is None and r.sql_failure is None
    extra = bm.RoutingResult("e", "q", "single", ["a"], ["a", "b"], Result("e", "q"))
    assert extra.routing_failure == "extra_subagent"
    assert bm.ROUTING_TUNING_ORDER == ("metric_views", "subagent_metadata", "parent_instructions")


# --- execution_mode (build 3) -------------------------------------------------


@pytest.mark.parametrize(
    ("mode", "api_value"),
    [("agent", "AGENT"), ("flash", "FLASH"), ("Chat", "CHAT"), ("GENIE_EVAL_EXECUTION_MODE_FLASH", "FLASH")],
)
def test_run_eval_sends_the_execution_mode(no_sleep, mode, api_value):
    qs = load_question_set(QUESTION_SET)
    api = FakeApi(qs, throttle_first_get=False)
    run = run_eval(SPACE, NS(api_client=api), questions=qs, execution_mode=mode)
    assert api.calls[0][2] == {"execution_mode": f"GENIE_EVAL_EXECUTION_MODE_{api_value}"}
    assert run.execution_mode == api_value.lower()


def test_run_eval_defaults_to_chat_mode_and_none_uses_the_server_default(no_sleep):
    qs = load_question_set(QUESTION_SET)
    api = FakeApi(qs, throttle_first_get=False)
    # The eval-runs API runs Chat only (Agent and Flash are refused), so Chat is the default.
    assert DEFAULT_EXECUTION_MODE == "chat" and EXECUTION_MODES == ("agent", "flash", "chat")
    assert run_eval(SPACE, NS(api_client=api), questions=qs).execution_mode == "chat"
    assert api.calls[0][2] == {"execution_mode": "GENIE_EVAL_EXECUTION_MODE_CHAT"}
    api2 = FakeApi(qs, throttle_first_get=False)
    assert run_eval(SPACE, NS(api_client=api2), questions=qs, execution_mode=None).execution_mode is None
    assert api2.calls[0][2] == {}


def test_run_eval_rejects_an_unknown_mode_before_starting_a_run():
    api = FakeApi(load_question_set(QUESTION_SET), throttle_first_get=False)
    with pytest.raises(ValueError, match="execution_mode"):
        run_eval(SPACE, NS(api_client=api), execution_mode="turbo")
    assert api.calls == []


def test_history_entry_records_the_execution_mode():
    s = score([])
    assert history_entry(5, "iteration_05", s, execution_mode="flash")["execution_mode"] == "flash"
    assert "execution_mode" not in history_entry(5, "iteration_05", s)
