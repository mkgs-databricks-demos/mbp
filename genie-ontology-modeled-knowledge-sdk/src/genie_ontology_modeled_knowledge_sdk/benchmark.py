"""Genie Agent benchmark: question sets, coverage, splits, evaluation and scoring.

Used by the exhaustive tuning protocol (``docs/plans/build-1/INDEX.md``,
``skills/ontology-tuning``): 100-498 questions per agent covering every metric
view, a deterministic holdout split, Genie benchmark evaluation runs, an
accuracy history per tuning iteration and the asymptote stop rule. Questions
live in one folder per agent (``docs/tuning/benchmark/*.yml``, ids prefixed by
file)::

    - id: s001
      question: What was total net revenue in 1995?
      expected_sql: SELECT MEASURE(`Net Revenue`) FROM ${target_catalog}...
      expected_answer: 1234.56        # optional: scalar or list of rows
      tags: [type:simple, view:mv_sales, measure:Net Revenue, dimension:Order Year]
      split: holdout                  # optional; default from assign_splits

Tags of the form ``type:<t>``, ``view:<mv>``, ``measure:<m>`` (or
``measure:<mv>.<m>``) and ``dimension:<d>`` (or ``dimension:<mv>.<d>``) are
parsed into ``Question.type``, ``views``, ``measures`` and ``dimensions``;
other tags are kept as free labels. Types: ``QUESTION_TYPES``.

Public API:

* ``load_questions(path) -> list[Question]`` (one file),
  ``load_question_set(folder) -> list[Question]`` (every ``*.yml``/``*.yaml``,
  ids unique across files)
* ``coverage(questions, mv_yaml_paths) -> CoverageReport``; CLI
  ``python -m genie_ontology_modeled_knowledge_sdk.benchmark coverage
  <questions_dir> <metric_views_dir>`` exits 1 on problems
* ``assign_splits(questions, holdout=HOLDOUT_SHARE) -> {id: split}``
* ``to_space_benchmarks(questions) -> {"questions": [...]}``,
  ``benchmark_id(question_id)``
* ``run_eval(space_id, ws, question_ids=None, poll_s=10, timeout_s=None,
  questions=None, warehouse_id=None, row_cap=RERUN_ROW_CAP) -> EvalRun``;
  ``eval_timeout_s(n_questions) -> int`` sizes its default timeout
* ``run_benchmark(space_id, questions, ws, *, timeout_s=120,
  warehouse_id=None, max_workers=4, params=None) -> list[Result]`` (fallback)
* ``run_chains(space_id, questions, ws, *, timeout_s=120, warehouse_id=None,
  max_workers=4, params=None) -> list[ChainResult]``, ``score_chains(chains)``
* ``render_questions(questions, params) -> list[Question]``,
  ``target_params(params) -> dict | None``: resolve ``${target_catalog}`` /
  ``${target_schema}`` in ``expected_sql`` that this module runs itself
  (``run_chains``, ``run_benchmark``); ``params`` is a mapping or the path of
  ``docs/registration/resolved_target.json``, as for ``geniespace render --params``
* ``score(results, splits=None) -> Summary``,
  ``score_from_rows(generated_rows, expected_rows) -> (matches, unit_mismatch)``,
  ``failure_class(result) -> str | None``
* ``write_results_md(summary, results, path)``
* ``history_entry(...)``, ``append_history(path, entry)``,
  ``asymptote(history) -> dict``, ``write_iteration_md(path, entry, ...)``

Coverage rules
--------------

``coverage`` reports a problem when: fewer than ``MIN_QUESTIONS`` (100) or
more than ``MAX_QUESTIONS`` (498) questions; a metric view has fewer than
``MIN_PER_VIEW`` (12) questions; a measure or dimension of a metric view is
never tagged; fewer than ``MIN_CROSS_VIEW_SHARE`` (25%) of the questions are
tagged with two or more views; a type in ``QUESTION_TYPES`` is unused; a
question has no ``type:`` tag, an unknown type, view, measure or dimension, or
no ``expected_sql``. Metric view names are the YAML file stems; measures come
from ``measures``, dimensions from ``dimensions`` and ``fields``. An
unqualified ``measure:``/``dimension:`` tag credits every view of the question
that has it (every view, when the question has no ``view:`` tag).

Splits
------

``assign_splits`` puts a question in ``holdout`` when the first 8 bytes of
``sha256(id)`` read as a fraction of 2**64 are below ``holdout`` (0.2), else in
``tuning``; an explicit ``split:`` in the YAML wins. The split depends only on
the id, so it is stable across runs and machines. Tuning sessions read only
``tuning`` failures (``write_iteration_md`` never lists holdout failures).

Scoring definition
------------------

Each fallback question (``run_benchmark``) is asked once, in its own Genie
conversation (``ws.genie.start_conversation_and_wait``), at most
``max_workers`` at a time; HTTP 429 and 5xx responses are retried with
exponential backoff (``_with_backoff``). Per result:

* **sql_generated**: the answer has a query attachment with non-empty SQL.
* **sql_succeeded**: SQL was generated and its query result
  (``ws.genie.get_message_attachment_query_result``) has statement state
  ``SUCCEEDED``.
* **matches_expected**: ``None`` when the question has no expectation, or has
  only ``expected_sql`` and no ``warehouse_id`` was given (not evaluated).
  Otherwise ``False`` unless the SQL succeeded and:

  * ``expected_answer`` is a scalar: some cell of the first result row equals
    it;
  * ``expected_answer`` is a list: the result rows equal the expected rows as a
    multiset (row order ignored; a scalar list item is a one-column row);
  * ``expected_sql`` (evaluated on ``warehouse_id``): the result rows equal the
    expected query's rows as a multiset.

  When both are given, ``expected_answer`` is used. Values are compared after
  normalization: numbers with relative tolerance 1e-4 (absolute 1e-6), other
  values as trimmed, case-insensitive strings, ``NULL`` as ``None``.
* **unit_mismatch**: the result is not a match, but would be if the expected
  ratio were multiplied by 100 or divided by 100 (a 0-1 ratio returned as a
  percentage, or the reverse). Ratio expectations are: a scalar of a
  ``type:ratio`` question or any non-integral scalar; for row expectations, the
  non-integral numeric cells. A unit mismatch still counts as a miss.
* **needs_review** (evaluation runs only): Genie could not grade the answer;
  it counts as not matched and is listed in ``EvalRun.needs_review``.
* **basis** (``Result.basis``, one of ``BASES``): where the compared rows
  came from. ``eval``: the answer itself (the Genie query result in
  ``run_benchmark``; the ``sql_execution_result`` of the actual and expected
  responses in an evaluation run). ``rerun``: the evaluation result had no
  rows, so ``run_eval`` re-ran the generated and expected SQL on
  ``warehouse_id`` (at most ``RERUN_ROW_CAP`` rows each). ``none``: no rows
  were compared.
* **failure class** (``failure_class``, misses only, first that applies):
  ``unit_mismatch``, ``needs_review``, ``no_sql``, ``sql_failed``,
  ``wrong_answer`` (``FAILURE_CLASSES``). ``write_iteration_md`` counts them
  and lists unit mismatches in their own section.

Summary counts: ``total``, ``sql_generated``, ``sql_succeeded``,
``with_expectations`` (results whose ``matches_expected`` is not ``None``),
``matches_expected``, ``errors``, ``unit_mismatch``, ``needs_review``, and
``rows_basis`` (results per basis).

**accuracy** = ``matches_expected / with_expectations`` when
``with_expectations > 0`` (``accuracy_basis = "expected"``), else
``sql_succeeded / total`` (``accuracy_basis = "succeeded"``); 0.0 for an empty
run. The tuning gate is ``accuracy >= 0.70`` (``ACCURACY_GATE``). Per split,
``Summary.tuning`` and ``Summary.holdout`` are ``{n, correct, accuracy}`` over
the results with expectations in that split (``accuracy`` 0.0 when ``n`` is 0).

L200-H also scores *correct interpretation*; that needs a person or a judge,
so ``write_results_md`` leaves an empty ``Interpretation`` column for review.

Genie benchmark evaluation runs
-------------------------------

``to_space_benchmarks`` returns the serialized-space ``benchmarks`` section
that ``geniespace.build_space(..., benchmarks=...)`` accepts::

    {"questions": [{"id": benchmark_id(q.id), "question": [q.question],
                    "answer": [{"format": "SQL", "content": [<sql lines>]}]}]}

(shape from the Genie Agents API docs, which require exactly one ``SQL``
answer per benchmark question; not verified on an exported space because the
build-0 TPC-H agent has no benchmarks). ``expected_sql`` stays tokenized; the
render step resolves it. Every question needs ``expected_sql``; at most
``MAX_SPACE_BENCHMARKS`` (500) questions. ``benchmark_id`` is a stable
32-character hex id (uuid5 of the question id), so Genie results map back to
question ids.

``run_eval`` calls the eval-runs REST API through ``ws.api_client.do`` (the
SDK floor 0.45 has no wrapper): ``POST /api/2.0/genie/spaces/{id}/eval-runs``
(``benchmark_question_ids`` = ``benchmark_id`` of the given question ids, or
all), polls ``GET .../eval-runs/{run}`` with growing intervals until
``eval_run_status`` leaves ``NOT_STARTED``/``RUNNING``, then pages
``GET .../eval-runs/{run}/results`` (100 per page) and reads
``GET .../results/{result_id}`` for each. The run mode is ``execution_mode``
(``EXECUTION_MODES``, default ``chat``; ``None`` leaves it to the server, also Chat).
Per result: ``assessment`` is the verdict
(a reviewer's edit in the UI updates it; ``manual_assessment`` is only a
flag saying whether that happened, never a verdict); ``GOOD`` is a match,
``BAD`` a miss, ``NEEDS_REVIEW`` or no assessment a miss with
``needs_review``. The ``SQL`` actual response gives ``sql``; its
``sql_execution_result`` gives ``sql_succeeded``, columns and rows, compared
with the expected response's rows (``basis = "eval"``).

Row rescoring (B36). When either side has no rows (build 1: result details
often came back without them) and ``warehouse_id`` is given, the generated SQL
and the expected SQL (the expected response's SQL, else the question's
``expected_sql`` when it has no ``${...}`` tokens) are re-run on the warehouse
with ``row_limit = row_cap`` (``basis = "rerun"``). A side that reaches the
cap, or a rerun that fails, is not compared (``basis = "none"``, reason on
``Result.error``); generated SQL whose evaluation state is a failure is not
re-run. The rows set ``unit_mismatch`` on a miss; for a result Genie could not
grade (``NEEDS_REVIEW`` or no assessment) they also decide
``matches_expected`` and clear ``needs_review``. A ``GOOD`` / ``BAD``
assessment stays the verdict.

Timeout. The default ``timeout_s`` is ``eval_timeout_s(n)`` =
``max(EVAL_TIMEOUT_MIN_S, EVAL_TIMEOUT_PER_QUESTION_S * n)`` (30 minutes, 60 s
per question), with ``n`` the given question ids, else the given questions,
else the run's ``num_questions``; ``DEFAULT_EVAL_TIMEOUT_S`` when no count is
known. Plans and skills pass no smaller literal. A run that ends in any status
other than ``DONE`` raises ``RuntimeError``.

Stop rule (asymptote)
---------------------

``accuracy_history.json`` is a list of ``{iteration, label, eval_run_id,
started_at, tuning: {n, correct, accuracy}, holdout: {...}, changes}``;
iteration 0 is the baseline, iterations >= 1 are applied tuning plans.
``asymptote(history)`` is reached when at least ``MIN_FIX_ITERATIONS`` (3)
plans were applied, **and** the tuning-split accuracy gained less than
``ASYMPTOTE_DELTA_PP`` (1.0) percentage points in each of the last
``ASYMPTOTE_WINDOW`` (2) iterations or is 100%, **and** the latest holdout
accuracy is within ``HOLDOUT_TOLERANCE_PP`` (2.0) points of its best. When it
is not reached after ``MAX_FIX_ITERATIONS`` (6), ``exhausted`` is true.

Benchmark versions (B39). Each history entry carries ``benchmark_version``
(1 when missing). Only the entries of the latest version enter the window and
the holdout best, so the window restarts on a version change; plans applied
are counted over all versions (``MAX_FIX_ITERATIONS`` still caps the loop). A
question records the version it last changed in (``benchmark_version``, with a
``version_reason`` above 1); ``benchmark_version(questions)`` is the set's
version. ``frozen_changes(before, after)`` lists questions edited, removed or
added without a higher version (a tuning session must leave it empty).

Suspected defects (B39). A tuning session tags a question it believes is wrong
with ``benchmark_defect: <reason>`` and never edits it; tagging is not an edit.
``benchmark_defects(questions)`` maps ids to reasons, ``write_iteration_md``
lists tagged failures in their own section (not as tuning failures), and
``defect_review_due(questions)`` is true once tagged questions exceed
``DEFECT_REVIEW_SHARE`` (5%) of the tuning split: the point where the owner
(or a session with an explicit owner request) may accept corrections into a
new version.

Follow-up chains (B38)
----------------------

A question whose first type tag is ``type:followup`` is a chain of
``MIN_CHAIN_TURNS``-``MAX_CHAIN_TURNS`` (2-4) turns asked in one conversation::

    - id: c001
      question: Regional review, nation filter must not carry into a region turn
      tags: [type:followup, theme:regional_sales, view:mv_sales]
      turns:
        - question: Revenue for France in 1995?
          expected_sql: SELECT ...
        - question: Now the same for all European customers.
          expected_sql: SELECT ...

The chain keeps its expectations on its turns (``Turn``); ``question`` is the
chain's title. ``run_chain`` asks turn 1 with ``start_conversation_and_wait``
and later turns with ``create_message_and_wait`` in the same conversation;
each turn is judged like a single question (``Result`` id ``<chain id>.t<n>``).
A turn that cannot be sent stops the chain (later turns are misses, "not
asked"). ``score_chains`` reports the follow-up category per chain (every
turn right) and per turn. It is its own category, outside the tuning gate:
``score`` and the history's tuning accuracy never include chains. Coverage
counts chains separately (not in the question total, per-view or type
minimums) and needs ``expected_sql`` on every turn; ``to_space_benchmarks``,
``run_benchmark`` and ``run_eval`` skip chains.

Cross-view category (B24)
-------------------------

A result is cross-view when its first type tag is ``cross_view`` or it is
tagged with two or more views (``is_cross_view``). ``score`` also reports the
category on its own (``Summary.cross_view``: ``all``, ``tuning`` and
``holdout`` blocks); it stays inside the gated accuracy, and the tuning report
(``write_iteration_md``, ``history_entry``) shows it separately.
``query_time_join_examples`` renders one example query-time-join SQL and one
candidate benchmark question per relationship of ``relationships/<domain>.yml``;
``write_query_time_joins_md`` always writes ``docs/previews/query_time_joins.md``
and ``to_space_example_sqls`` gives the ``example_question_sqls`` entries that
``apply`` adds to the ``.geniespace.json``. Query-time joins are Beta (DBR 19+)
and read every measure with ``MEASURE()``. A relationship whose views have
``one_to_many`` YAML joins (or ``query_time_join: false``) gets no SQL, and
``check_query_time_join_sql`` refuses SQL that reads such a view.

KPI agreement (B28)
-------------------

``kpi_agreement(dashboard, agent, ws, ...)`` checks every KPI tile (a widget
whose ``widgetType`` is in ``KPI_WIDGET_TYPES``) of the draft dev dashboard
(D5): it runs the tile's query (the tile's field expression over its
dataset's SQL from ``dashboard.dataset_queries``) on the warehouse and asks
the benchmark question tagged ``tile:<widget name>`` of the SDK's own agent
(never the dashboard's auto-created Genie, D6: a linked Genie id refuses the
run). It returns one ``Mismatch`` per tile whose values differ (both values
kept) or that could not be compared. Tiles on local ``dash_`` measures are
checked too, and their mismatch links the ``local_mv_backlog.md`` row.
Target: ``kpi_agreement_rate`` >= ``KPI_AGREEMENT_TARGET`` (95%). Mismatches
are tuning inputs. A dashboard without counter tiles is not tested:
``kpi_agreement_rate`` returns ``None``, never a 100% agreement.

Routing category (B32 item 9)
-----------------------------

A routing question carries ``expected_subagents``: one name (``single``),
two or more (``multi``), or an empty list (``negative``: the parent answers
alone or declines). ``run_routing`` asks them of the parent agent in Agent
mode only (Chat mode ignores subagents, so ``mode="chat"`` raises), reads the
subagents that answered from the response (``routed_subagents``; ``None``
when the response does not show them) and judges the SQL like any question.
``score_routing`` keeps routing failures (``ROUTING_FAILURES``) apart from SQL
failures (``failure_class`` of a correctly routed question). Routing questions
live outside the gated question set and never enter ``score``. Tuning order
(``ROUTING_TUNING_ORDER``): metric views, then subagent titles, descriptions
and guidance, then parent instructions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
import time
import uuid
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, TypeVar

import yaml

from . import dashboard as dashboard_mod
from . import mv_yaml
from . import relationships as rel_mod

__all__ = [
    "ACCURACY_GATE",
    "ASYMPTOTE_DELTA_PP",
    "ASYMPTOTE_WINDOW",
    "BASES",
    "CROSS_VIEW_TYPE",
    "DEFAULT_EVAL_TIMEOUT_S",
    "DEFAULT_EXECUTION_MODE",
    "DEFECT_REVIEW_SHARE",
    "EVAL_TIMEOUT_MIN_S",
    "EVAL_TIMEOUT_PER_QUESTION_S",
    "EXECUTION_MODES",
    "FAILURE_CLASSES",
    "FOLLOWUP_TYPE",
    "HOLDOUT_SHARE",
    "HOLDOUT_TOLERANCE_PP",
    "KPI_AGREEMENT_TARGET",
    "KPI_WIDGET_TYPES",
    "MAX_CHAIN_TURNS",
    "MAX_FIX_ITERATIONS",
    "MAX_QUESTIONS",
    "MAX_SPACE_BENCHMARKS",
    "MIN_CHAIN_TURNS",
    "MIN_CROSS_VIEW_SHARE",
    "MIN_FIX_ITERATIONS",
    "MIN_PER_VIEW",
    "MIN_QUESTIONS",
    "QUERY_TIME_JOINS_PREVIEW",
    "QUESTION_TYPES",
    "RERUN_ROW_CAP",
    "ROUTING_FAILURES",
    "ROUTING_KINDS",
    "ROUTING_TUNING_ORDER",
    "SINGLE_TURN_TYPES",
    "SPLITS",
    "ChainResult",
    "CoverageReport",
    "EvalRun",
    "JoinExample",
    "KpiTile",
    "Mismatch",
    "Question",
    "Result",
    "RoutingResult",
    "Summary",
    "Turn",
    "append_history",
    "assign_splits",
    "asymptote",
    "benchmark_defects",
    "benchmark_id",
    "benchmark_version",
    "check_query_time_join_sql",
    "coverage",
    "defect_review_due",
    "eval_timeout_s",
    "failure_class",
    "frozen_changes",
    "history_entry",
    "is_cross_view",
    "kpi_agreement",
    "kpi_agreement_rate",
    "kpi_tiles",
    "load_question_set",
    "load_questions",
    "main",
    "query_time_join_examples",
    "render_query_time_joins_md",
    "routed_subagents",
    "routing_coverage",
    "run_benchmark",
    "run_chain",
    "run_chains",
    "run_eval",
    "run_routing",
    "score",
    "score_chains",
    "score_from_rows",
    "score_routing",
    "to_space_benchmarks",
    "to_space_example_sqls",
    "turn_questions",
    "write_iteration_md",
    "write_query_time_joins_md",
    "write_results_md",
]

ACCURACY_GATE = 0.70
REL_TOL = 1e-4
ABS_TOL = 1e-6

#: Exhaustive tuning protocol constants (docs/plans/build-1/INDEX.md).
MIN_QUESTIONS = 100
MAX_QUESTIONS = 498
MIN_PER_VIEW = 12
MIN_CROSS_VIEW_SHARE = 0.25
HOLDOUT_SHARE = 0.2
MIN_FIX_ITERATIONS = 3
ASYMPTOTE_DELTA_PP = 1.0
ASYMPTOTE_WINDOW = 2
HOLDOUT_TOLERANCE_PP = 2.0
MAX_FIX_ITERATIONS = 6
#: Genie allows up to 500 benchmark questions per agent.
MAX_SPACE_BENCHMARKS = 500

QUESTION_TYPES = ("simple", "breakdown", "time", "filter", "ratio", "synonym", "edge", "cross_view", "followup")
#: The multi-turn chain type (B38): one conversation, scored per turn and per chain, outside the gate.
FOLLOWUP_TYPE = "followup"
#: Questions across two or more metric views (B24): scored separately in the tuning report.
CROSS_VIEW_TYPE = "cross_view"
#: Single-question types; coverage needs each at least once.
SINGLE_TURN_TYPES = tuple(t for t in QUESTION_TYPES if t != FOLLOWUP_TYPE)
MIN_CHAIN_TURNS = 2
MAX_CHAIN_TURNS = 4
#: Suspected-defect share of the tuning split above which a benchmark version review is due (B39).
DEFECT_REVIEW_SHARE = 0.05
SPLITS = ("tuning", "holdout")
UNIT_FACTORS = (100.0, 0.01)

#: Retry policy for Genie API calls (HTTP 429 / 5xx).
RETRY_STATUS = frozenset({429, 500, 502, 503, 504})
MAX_RETRIES = 6
BACKOFF_BASE_S = 2.0
BACKOFF_MAX_S = 60.0
POLL_MAX_S = 60.0
EVAL_PAGE_SIZE = 100
EVAL_RUNNING = ("NOT_STARTED", "RUNNING")
#: Evaluation timeout (B36): max(EVAL_TIMEOUT_MIN_S, EVAL_TIMEOUT_PER_QUESTION_S x questions).
EVAL_TIMEOUT_MIN_S = 1800
EVAL_TIMEOUT_PER_QUESTION_S = 60
#: Only when the question count is unknown.
DEFAULT_EVAL_TIMEOUT_S = 7200
#: Rows fetched per statement when an evaluation result is re-run on the warehouse.
RERUN_ROW_CAP = 10_000
RERUN_WAIT_S = 50
#: Where compared rows came from (``Result.basis``).
BASES = ("eval", "rerun", "none")
#: Failure classes of a miss, in precedence order (``failure_class``).
FAILURE_CLASSES = ("unit_mismatch", "needs_review", "no_sql", "sql_failed", "wrong_answer")
#: Genie benchmark run modes (``run_eval(execution_mode=...)``): standard Agent mode, Flash
#: (Agent mode with less reasoning) and Chat (one SQL query). The eval-runs API runs Chat only
#: (2026-12-20: Agent and Flash are refused, "not yet supported"); Chat is also its default.
EXECUTION_MODES = ("agent", "flash", "chat")
DEFAULT_EXECUTION_MODE = "chat"

#: Routing benchmarks (B32 item 9): question kinds, routing failure classes and the tuning order.
ROUTING_MODE = "agent"
ROUTING_KINDS = ("single", "multi", "negative")
ROUTING_FAILURES = ("not_observed", "missed_subagent", "extra_subagent", "routed_negative")
ROUTING_TUNING_ORDER = ("metric_views", "subagent_metadata", "parent_instructions")

#: KPI agreement (B28): tile widget types and the share of tiles that must match.
KPI_WIDGET_TYPES = ("counter",)
KPI_AGREEMENT_TARGET = 0.95
TILE_TAG = "tile"

#: Query-time joins preview (B24), always written.
QUERY_TIME_JOINS_PREVIEW = "docs/previews/query_time_joins.md"
QUERY_TIME_JOIN_NOTE = (
    "Query-time joins between metric views are Beta (DBR 19+); every measure is read with MEASURE(). "
    "A metric view with one_to_many YAML joins is never a query-time-join input."
)
MV_TOKEN_PREFIX = "${target_catalog}.${target_schema}."

_BENCHMARK_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "genie-ontology-modeled-knowledge-sdk/benchmark")
_TAG_KEYS = ("type", "view", "measure", "dimension")
_QUESTION_KEYS = frozenset(
    {
        "id",
        "question",
        "expected_sql",
        "expected_answer",
        "tags",
        "split",
        "turns",
        "benchmark_defect",
        "benchmark_version",
        "version_reason",
        "expected_subagents",
    }
)
_TURN_KEYS = frozenset({"question", "expected_sql", "expected_answer"})

# Indirection so tests can run without real sleeps or jitter.
_sleep = time.sleep
_jitter = random.random

T = TypeVar("T")


@dataclass
class Turn:
    """One turn of a follow-up chain."""

    question: str
    expected_sql: str | None = None
    expected_answer: Any = None

    @property
    def has_expectation(self) -> bool:
        return self.expected_answer is not None or bool(self.expected_sql)


@dataclass
class Question:
    id: str
    question: str
    expected_sql: str | None = None
    expected_answer: Any = None
    tags: list[str] = field(default_factory=list)
    split: str | None = None
    turns: list[Turn] = field(default_factory=list)
    benchmark_defect: str | None = None
    benchmark_version: int | None = None
    version_reason: str | None = None
    #: Routing questions only: the subagents that must answer ([] = negative question).
    expected_subagents: list[str] | None = None

    @property
    def is_routing(self) -> bool:
        return self.expected_subagents is not None

    @property
    def routing_kind(self) -> str | None:
        """``single`` / ``multi`` / ``negative`` for a routing question, else ``None``."""
        if self.expected_subagents is None:
            return None
        n = len(self.expected_subagents)
        return "negative" if n == 0 else "single" if n == 1 else "multi"

    @property
    def tiles(self) -> list[str]:
        """Dashboard KPI tiles (widget names) this question checks (``tile:<name>`` tags)."""
        return self._tag_values(TILE_TAG)

    @property
    def has_expectation(self) -> bool:
        if self.turns:
            return any(t.has_expectation for t in self.turns)
        return self.expected_answer is not None or bool(self.expected_sql)

    @property
    def is_chain(self) -> bool:
        """True for a follow-up chain (first type tag ``followup``)."""
        return self.type == FOLLOWUP_TYPE

    def _tag_values(self, key: str) -> list[str]:
        out: list[str] = []
        for tag in self.tags:
            k, sep, value = tag.partition(":")
            if sep and k.strip().lower() == key and value.strip() and value.strip() not in out:
                out.append(value.strip())
        return out

    @property
    def type(self) -> str | None:
        values = self._tag_values("type")
        return values[0] if values else None

    @property
    def views(self) -> list[str]:
        return self._tag_values("view")

    @property
    def measures(self) -> list[str]:
        return self._tag_values("measure")

    @property
    def dimensions(self) -> list[str]:
        return self._tag_values("dimension")


def is_cross_view(tags: Iterable[str]) -> bool:
    """True when the first type tag is ``cross_view`` or two or more views are tagged."""
    q = Question(id="", question="", tags=[str(t) for t in tags])
    return q.type == CROSS_VIEW_TYPE or len({v.casefold() for v in q.views}) >= 2


@dataclass
class Result:
    question_id: str
    question: str
    status: str | None = None
    conversation_id: str | None = None
    message_id: str | None = None
    sql: str | None = None
    sql_generated: bool = False
    sql_succeeded: bool = False
    columns: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    text: str | None = None
    matches_expected: bool | None = None
    error: str | None = None
    elapsed_s: float = 0.0
    tags: list[str] = field(default_factory=list)
    split: str | None = None
    unit_mismatch: bool = False
    needs_review: bool = False
    assessment: str | None = None
    basis: str = "none"


def _split_block(n: int = 0, correct: int = 0) -> dict[str, Any]:
    return {"n": n, "correct": correct, "accuracy": (correct / n) if n else 0.0}


@dataclass
class Summary:
    total: int = 0
    sql_generated: int = 0
    sql_succeeded: int = 0
    with_expectations: int = 0
    matches_expected: int = 0
    errors: int = 0
    accuracy: float = 0.0
    accuracy_basis: str = "succeeded"
    unit_mismatch: int = 0
    needs_review: int = 0
    tuning: dict[str, Any] = field(default_factory=_split_block)
    holdout: dict[str, Any] = field(default_factory=_split_block)
    rows_basis: dict[str, int] = field(default_factory=lambda: dict.fromkeys(BASES, 0))
    #: Cross-view category (B24), inside the gate but reported apart: ``{all, tuning, holdout}`` blocks.
    cross_view: dict[str, dict[str, Any]] = field(default_factory=lambda: {k: _split_block() for k in ("all", *SPLITS)})

    @property
    def passes_gate(self) -> bool:
        return self.accuracy >= ACCURACY_GATE


# ---------------------------------------------------------------------------
# Questions
# ---------------------------------------------------------------------------


def load_questions(path: str | Path) -> list[Question]:
    """Load a YAML list of ``{id, question, expected_sql?, expected_answer?, tags, split?}``.

    A top-level mapping with a ``questions`` list is also accepted. Optional
    keys: ``turns`` (follow-up chains), ``benchmark_defect`` (reason),
    ``benchmark_version`` (int >= 1) and ``version_reason``. Raises
    ``ValueError`` for a missing/duplicate ``id``, an empty ``question``,
    unknown keys, a ``split`` other than ``tuning``/``holdout``, a
    ``type:followup`` question without 2-4 turns or with its own expectation,
    turns on another type, or a version above 1 without a reason.
    """
    p = Path(path)
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "questions" in data:
        data = data["questions"]
    if not isinstance(data, list):
        raise ValueError(f"{p}: expected a YAML list of questions")
    allowed = _QUESTION_KEYS
    out: list[Question] = []
    seen: set[str] = set()
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"{p}: item {i} must be a mapping")
        unknown = set(item) - allowed
        if unknown:
            raise ValueError(f"{p}: item {i} has unknown keys {sorted(unknown)}")
        qid = str(item.get("id") or "").strip()
        text = str(item.get("question") or "").strip()
        if not qid:
            raise ValueError(f"{p}: item {i} is missing 'id'")
        if qid in seen:
            raise ValueError(f"{p}: duplicate id '{qid}'")
        if not text:
            raise ValueError(f"{p}: '{qid}' has an empty question")
        tags = item.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        split = item.get("split")
        if split is not None:
            split = str(split).strip().lower()
            if split not in SPLITS:
                raise ValueError(f"{p}: '{qid}' has split {item.get('split')!r}; expected one of {list(SPLITS)}")
        seen.add(qid)
        q = Question(
            id=qid,
            question=text,
            expected_sql=(str(item["expected_sql"]).strip() or None) if item.get("expected_sql") else None,
            expected_answer=item.get("expected_answer"),
            tags=[str(t) for t in tags],
            split=split,
            turns=_parse_turns(p, qid, item.get("turns")),
            benchmark_defect=_opt_str(item.get("benchmark_defect")),
            benchmark_version=_parse_version(p, qid, item.get("benchmark_version")),
            version_reason=_opt_str(item.get("version_reason")),
            expected_subagents=_parse_subagents(p, qid, item),
        )
        _check_question(p, q)
        out.append(q)
    return out


def _opt_str(value: Any) -> str | None:
    return (str(value).strip() or None) if value is not None else None


def _parse_subagents(p: Path, qid: str, item: Mapping[str, Any]) -> list[str] | None:
    if "expected_subagents" not in item:
        return None
    raw = item["expected_subagents"]
    if raw is None:
        raw = []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list) or not all(isinstance(s, str) and s.strip() for s in raw):
        raise ValueError(f"{p}: '{qid}' expected_subagents must be a list of subagent names")
    names = [s.strip() for s in raw]
    if len(set(names)) != len(names):
        raise ValueError(f"{p}: '{qid}' expected_subagents has duplicates")
    return names


def _parse_version(p: Path, qid: str, value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{p}: '{qid}' benchmark_version must be an integer >= 1, got {value!r}")
    return value


def _parse_turns(p: Path, qid: str, raw: Any) -> list[Turn]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError(f"{p}: '{qid}' turns must be a list")
    out: list[Turn] = []
    for j, t in enumerate(raw, 1):
        if not isinstance(t, dict):
            raise ValueError(f"{p}: '{qid}' turn {j} must be a mapping")
        unknown = set(t) - _TURN_KEYS
        if unknown:
            raise ValueError(f"{p}: '{qid}' turn {j} has unknown keys {sorted(unknown)}")
        text = str(t.get("question") or "").strip()
        if not text:
            raise ValueError(f"{p}: '{qid}' turn {j} has an empty question")
        out.append(
            Turn(
                question=text,
                expected_sql=(str(t["expected_sql"]).strip() or None) if t.get("expected_sql") else None,
                expected_answer=t.get("expected_answer"),
            )
        )
    return out


def _check_question(p: Path, q: Question) -> None:
    if q.is_chain:
        if not MIN_CHAIN_TURNS <= len(q.turns) <= MAX_CHAIN_TURNS:
            raise ValueError(
                f"{p}: '{q.id}' is a followup chain with {len(q.turns)} turns; "
                f"expected {MIN_CHAIN_TURNS}-{MAX_CHAIN_TURNS}"
            )
        if q.expected_sql or q.expected_answer is not None:
            raise ValueError(f"{p}: '{q.id}' is a followup chain; put expectations on its turns")
    elif q.turns:
        raise ValueError(f"{p}: '{q.id}' has turns but its first type tag is not type:{FOLLOWUP_TYPE}")
    if q.is_chain and q.is_routing:
        raise ValueError(f"{p}: '{q.id}' is a followup chain; routing questions are single questions")
    if (q.benchmark_version or 1) > 1 and not q.version_reason:
        raise ValueError(f"{p}: '{q.id}' has benchmark_version {q.benchmark_version} but no version_reason")
    if q.version_reason and q.benchmark_version is None:
        raise ValueError(f"{p}: '{q.id}' has a version_reason but no benchmark_version")


def turn_questions(q: Question) -> list[Question]:
    """The turns of a follow-up chain as questions with ids ``<chain id>.t<n>`` (1-based)."""
    return [
        Question(
            id=f"{q.id}.t{i}",
            question=t.question,
            expected_sql=t.expected_sql,
            expected_answer=t.expected_answer,
            tags=list(q.tags),
            split=q.split,
        )
        for i, t in enumerate(q.turns, 1)
    ]


def benchmark_version(questions: Iterable[Question]) -> int:
    """The version of a question set: the highest ``benchmark_version`` (1 when none is set)."""
    return max((q.benchmark_version or 1 for q in questions), default=1)


def benchmark_defects(questions: Iterable[Question]) -> dict[str, str]:
    """``{id: reason}`` for questions tagged ``benchmark_defect`` (suspected defects, never tuned against)."""
    return {q.id: q.benchmark_defect for q in questions if q.benchmark_defect}


def defect_review_due(questions: Iterable[Question], *, share: float = DEFECT_REVIEW_SHARE) -> bool:
    """True when tagged defects exceed ``share`` of the tuning split (chains excluded): a version review is due."""
    tuning = [q for q in questions if q.split == "tuning" and not q.is_chain and not q.is_routing]
    if not tuning:
        return False
    return sum(1 for q in tuning if q.benchmark_defect) / len(tuning) > share


def _fingerprint(q: Question) -> str:
    body = {
        "question": q.question,
        "expected_sql": q.expected_sql,
        "expected_answer": q.expected_answer,
        "split": q.split,
        "turns": [asdict(t) for t in q.turns],
    }
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def frozen_changes(before: Iterable[Question], after: Iterable[Question]) -> list[str]:
    """Ids changed without a version bump between two loads of a benchmark (sorted).

    A question counts when it was removed, when its text, expectations, split or
    turns changed while its ``benchmark_version`` did not rise, or when it is new
    without a version above the old set's. Tags, ``benchmark_defect`` and
    ``version_reason`` are not edits. A tuning session must return ``[]``.
    """
    old = {q.id: q for q in before}
    new = {q.id: q for q in after}
    base = benchmark_version(old.values())
    out: list[str] = []
    for qid, q in old.items():
        n = new.get(qid)
        if n is None:
            out.append(qid)
        elif _fingerprint(n) != _fingerprint(q) and (n.benchmark_version or 1) <= (q.benchmark_version or 1):
            out.append(qid)
    out += [qid for qid, n in new.items() if qid not in old and (n.benchmark_version or 1) <= base]
    return sorted(out)


def load_question_set(folder: str | Path) -> list[Question]:
    """Load every ``*.yml`` / ``*.yaml`` file in ``folder`` (sorted by name, not recursive).

    Raises ``ValueError`` when the folder has no question files or an id
    appears in more than one file.
    """
    root = Path(folder)
    if not root.is_dir():
        raise ValueError(f"{root}: not a folder")
    files = sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower() in (".yml", ".yaml"))
    if not files:
        raise ValueError(f"{root}: no *.yml question files")
    out: list[Question] = []
    first_file: dict[str, Path] = {}
    for f in files:
        for q in load_questions(f):
            if q.id in first_file:
                raise ValueError(f"{f}: duplicate id '{q.id}' (also in {first_file[q.id].name})")
            first_file[q.id] = f
            out.append(q)
    return out


# ---------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------


@dataclass
class CoverageReport:
    """Coverage of a question set against metric views; see the module docstring."""

    total: int = 0
    per_view: dict[str, int] = field(default_factory=dict)
    per_measure: dict[str, int] = field(default_factory=dict)
    per_dimension: dict[str, int] = field(default_factory=dict)
    cross_view: int = 0
    cross_view_share: float = 0.0
    type_mix: dict[str, int] = field(default_factory=dict)
    followup_chains: int = 0
    followup_turns: int = 0
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["ok"] = self.ok
        return d

    def to_text(self) -> str:
        lines = [
            f"questions: {self.total}",
            f"cross-view: {self.cross_view} ({self.cross_view_share:.1%})",
            "types: " + ", ".join(f"{k}={v}" for k, v in sorted(self.type_mix.items())),
            f"follow-up chains: {self.followup_chains} ({self.followup_turns} turns; outside the totals)",
            "per view:",
        ]
        lines += [f"  {v}: {n}" for v, n in sorted(self.per_view.items())]
        lines.append("coverage: ok" if self.ok else f"coverage: {len(self.problems)} problem(s)")
        lines += [f"  PROBLEM: {p}" for p in self.problems]
        return "\n".join(lines)


def _columns(entries: Any) -> list[str]:
    out: list[str] = []
    for e in entries or []:
        if isinstance(e, Mapping) and e.get("name"):
            out.append(str(e["name"]))
    return out


def _load_views(mv_yaml_paths: str | Path | Iterable[str | Path]) -> dict[str, dict[str, list[str]]]:
    roots = [mv_yaml_paths] if isinstance(mv_yaml_paths, (str, Path)) else list(mv_yaml_paths)
    views: dict[str, dict[str, list[str]]] = {}
    for root in roots:
        for f in mv_yaml.iter_mv_files(root):
            doc = mv_yaml.load_mv(f)
            if f.stem in views:
                raise ValueError(f"{f}: duplicate metric view name '{f.stem}'")
            views[f.stem] = {
                "measures": _columns(doc.get("measures")),
                "dimensions": _columns(doc.get("dimensions")) + _columns(doc.get("fields")),
            }
    if not views:
        raise ValueError(f"no metric view YAML files under {roots}")
    return views


def _ids(ids: Sequence[str], limit: int = 10) -> str:
    shown = ", ".join(ids[:limit])
    return shown + (f", ... (+{len(ids) - limit})" if len(ids) > limit else "")


def coverage(questions: Iterable[Question], mv_yaml_paths: str | Path | Iterable[str | Path]) -> CoverageReport:
    """Count questions per metric view, measure, dimension and type; list problems.

    ``mv_yaml_paths`` is a metric view YAML file or folder, or a list of them.
    Follow-up chains are counted apart (``followup_chains``/``followup_turns``),
    not in the totals or minimums; their view tags must exist and every turn
    needs ``expected_sql``.
    """
    every = [q for q in questions if not q.is_routing]  # routing questions: routing_coverage
    chains = [q for q in every if q.is_chain]
    qs = [q for q in every if not q.is_chain]
    views = _load_views(mv_yaml_paths)
    by_fold = {v.casefold(): v for v in views}
    cols: dict[str, dict[str, dict[str, str]]] = {
        kind: {v: {c.casefold(): c for c in views[v][kind]} for v in views} for kind in ("measures", "dimensions")
    }
    rep = CoverageReport(total=len(qs), followup_chains=len(chains), followup_turns=sum(len(c.turns) for c in chains))
    rep.per_view = {v: 0 for v in sorted(views)}
    rep.per_measure = {f"{v}.{m}": 0 for v in sorted(views) for m in views[v]["measures"]}
    rep.per_dimension = {f"{v}.{d}": 0 for v in sorted(views) for d in views[v]["dimensions"]}
    counters = {"measures": rep.per_measure, "dimensions": rep.per_dimension}
    types: Counter[str] = Counter()
    no_type: list[str] = []
    no_sql: list[str] = []
    unknown: dict[str, list[str]] = {"type": [], "view": [], "measures": [], "dimensions": []}
    chain_no_sql = [f"{t.id}" for c in chains for t in turn_questions(c) if not t.expected_sql]
    unknown["view"] += [f"{c.id}:{v}" for c in chains for v in c.views if v.casefold() not in by_fold]

    for q in qs:
        qviews: list[str] = []
        for v in q.views:
            name = by_fold.get(v.casefold())
            if name is None:
                unknown["view"].append(f"{q.id}:{v}")
            elif name not in qviews:
                qviews.append(name)
        for v in qviews:
            rep.per_view[v] += 1
        if len(qviews) >= 2:
            rep.cross_view += 1
        t = q.type
        if t is None:
            no_type.append(q.id)
        else:
            types[t] += 1
            if t not in QUESTION_TYPES:
                unknown["type"].append(f"{q.id}:{t}")
        if not q.expected_sql:
            no_sql.append(q.id)
        for kind, names in (("measures", q.measures), ("dimensions", q.dimensions)):
            for name in names:
                credited = False
                view_part, dot, col_part = name.partition(".")
                if dot and view_part.casefold() in by_fold:
                    v = by_fold[view_part.casefold()]
                    c = cols[kind][v].get(col_part.casefold())
                    if c is not None:
                        counters[kind][f"{v}.{c}"] += 1
                        credited = True
                else:
                    for v in qviews or sorted(views):
                        c = cols[kind][v].get(name.casefold())
                        if c is not None:
                            counters[kind][f"{v}.{c}"] += 1
                            credited = True
                if not credited:
                    unknown[kind].append(f"{q.id}:{name}")

    rep.type_mix = dict(sorted(types.items()))
    rep.cross_view_share = rep.cross_view / rep.total if rep.total else 0.0
    problems = rep.problems
    if rep.total < MIN_QUESTIONS:
        problems.append(f"{rep.total} questions; need at least {MIN_QUESTIONS}")
    if rep.total > MAX_QUESTIONS:
        problems.append(f"{rep.total} questions; at most {MAX_QUESTIONS} allowed")
    for v, n in rep.per_view.items():
        if n < MIN_PER_VIEW:
            problems.append(f"metric view {v}: {n} questions; need at least {MIN_PER_VIEW}")
    for kind, counter in (("measures", rep.per_measure), ("dimensions", rep.per_dimension)):
        for v in sorted(views):
            missing = [k.split(".", 1)[1] for k, n in counter.items() if n == 0 and k.split(".", 1)[0] == v]
            if missing:
                problems.append(f"metric view {v}: {kind} never asked about: {_ids(missing)}")
    if rep.cross_view_share < MIN_CROSS_VIEW_SHARE:
        problems.append(
            f"cross-view share {rep.cross_view_share:.1%} ({rep.cross_view}/{rep.total}); "
            f"need at least {MIN_CROSS_VIEW_SHARE:.0%} of questions tagged with two or more views"
        )
    unused = [t for t in SINGLE_TURN_TYPES if types[t] == 0]
    if unused:
        problems.append(f"question types not used: {', '.join(unused)}")
    if no_type:
        problems.append(f"{len(no_type)} question(s) without a type: tag: {_ids(no_type)}")
    if no_sql:
        problems.append(f"{len(no_sql)} question(s) without expected_sql: {_ids(no_sql)}")
    if chain_no_sql:
        problems.append(f"{len(chain_no_sql)} follow-up turn(s) without expected_sql: {_ids(chain_no_sql)}")
    for key, label in (
        ("type", "unknown types"),
        ("view", "unknown views"),
        ("measures", "unknown measures"),
        ("dimensions", "unknown dimensions"),
    ):
        if unknown[key]:
            problems.append(f"{label}: {_ids(unknown[key])}")
    return rep


# ---------------------------------------------------------------------------
# Splits and space benchmarks
# ---------------------------------------------------------------------------


def _hash_share(question_id: str) -> float:
    digest = hashlib.sha256(question_id.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


def assign_splits(questions: Iterable[Question], holdout: float = HOLDOUT_SHARE) -> dict[str, str]:
    """Set ``Question.split`` (explicit YAML ``split`` wins) and return ``{id: split}``."""
    if not 0.0 <= holdout < 1.0:
        raise ValueError(f"holdout share must be in [0, 1), got {holdout}")
    out: dict[str, str] = {}
    for q in questions:
        if q.split is None:
            q.split = "holdout" if _hash_share(q.id) < holdout else "tuning"
        out[q.id] = q.split
    return out


def benchmark_id(question_id: str) -> str:
    """Stable 32-character lowercase hex Genie benchmark id for a question id."""
    return uuid.uuid5(_BENCHMARK_NAMESPACE, question_id).hex


def _sql_lines(sql: str) -> list[str]:
    return sql.splitlines(keepends=True) or [""]


def to_space_benchmarks(questions: Iterable[Question]) -> dict[str, Any]:
    """The serialized-space ``benchmarks`` section for ``geniespace.build_space``.

    Follow-up chains are skipped (a space benchmark is one question; use
    ``run_chains``). Raises ``ValueError`` above ``MAX_SPACE_BENCHMARKS``
    questions, on a duplicate id, or on a question without ``expected_sql``.
    """
    qs = [q for q in questions if not q.is_chain and not q.is_routing]
    if len(qs) > MAX_SPACE_BENCHMARKS:
        raise ValueError(f"{len(qs)} benchmark questions; Genie allows at most {MAX_SPACE_BENCHMARKS}")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for q in qs:
        if q.id in seen:
            raise ValueError(f"duplicate question id '{q.id}'")
        seen.add(q.id)
        if not q.expected_sql:
            raise ValueError(f"'{q.id}': a space benchmark needs expected_sql (its SQL answer)")
        items.append(
            {
                "id": benchmark_id(q.id),
                "question": [q.question],
                "answer": [{"format": "SQL", "content": _sql_lines(q.expected_sql)}],
            }
        )
    return {"questions": sorted(items, key=lambda i: i["id"])}


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------


def _norm(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s.upper() == "NULL" or s == "":
        return None if s.upper() == "NULL" else ""
    try:
        return float(s.replace(",", "")) if any(c.isdigit() for c in s) else s.casefold()
    except ValueError:
        return s.casefold()


def _eq(a: Any, b: Any) -> bool:
    a, b = _norm(a), _norm(b)
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL)
    return a == b


def _rows_equal(actual: list[list[Any]], expected: list[list[Any]]) -> bool:
    """Multiset row equality with tolerant cell comparison."""
    if len(actual) != len(expected):
        return False
    remaining = list(actual)
    for exp in expected:
        for i, act in enumerate(remaining):
            if len(act) == len(exp) and all(_eq(x, y) for x, y in zip(act, exp, strict=True)):
                del remaining[i]
                break
        else:
            return False
    return True


def _as_rows(expected: list[Any]) -> list[list[Any]]:
    return [list(r) if isinstance(r, (list, tuple)) else [r] for r in expected]


def _match_answer(rows: list[list[Any]], expected: Any) -> bool:
    if isinstance(expected, (list, tuple)):
        return _rows_equal(rows, _as_rows(list(expected)))
    return bool(rows) and any(_eq(cell, expected) for cell in rows[0])


def _fractional(value: Any) -> float | None:
    n = _norm(value)
    if isinstance(n, float) and math.isfinite(n) and not n.is_integer():
        return n
    return None


def _unit_mismatch(rows: list[list[Any]], expected: Any, *, ratio: bool = False) -> bool:
    """True when ``rows`` match ``expected`` with its ratio values x100 or /100."""
    if isinstance(expected, (list, tuple)):
        exp_rows = _as_rows(list(expected))
        if not any(_fractional(c) is not None for r in exp_rows for c in r):
            return False
        for f in UNIT_FACTORS:
            scaled = [[(x * f) if (x := _fractional(c)) is not None else c for c in r] for r in exp_rows]
            if _rows_equal(rows, scaled):
                return True
        return False
    n = _norm(expected)
    if not isinstance(n, float) or n == 0.0 or not rows:
        return False
    if not (ratio or not n.is_integer()):
        return False
    return any(_eq(cell, n * f) for f in UNIT_FACTORS for cell in rows[0])


def score_from_rows(generated_rows: Sequence[Any], expected_rows: Sequence[Any]) -> tuple[bool, bool]:
    """Compare result rows: ``(matches, unit_mismatch)``.

    ``matches`` is multiset row equality with the tolerant cell comparison;
    ``unit_mismatch`` is true for a miss that would match with the expected
    non-integral numbers x100 or /100. A scalar row item is a one-column row.
    """
    generated = _as_rows(list(generated_rows))
    expected = _as_rows(list(expected_rows))
    if _rows_equal(generated, expected):
        return True, False
    return False, _unit_mismatch(generated, expected)


# ---------------------------------------------------------------------------
# Retries
# ---------------------------------------------------------------------------

_RETRYABLE_NAMES = frozenset(
    {"TooManyRequests", "ResourceExhausted", "InternalError", "TemporarilyUnavailable", "ServiceUnavailable"}
)
_RETRYABLE_CODES = frozenset({"RESOURCE_EXHAUSTED", "TOO_MANY_REQUESTS", "TEMPORARILY_UNAVAILABLE", "INTERNAL_ERROR"})


def _status_code(e: BaseException) -> int | None:
    for holder in (e, getattr(e, "response", None)):
        for attr in ("status_code", "http_status", "status"):
            value = getattr(holder, attr, None)
            if isinstance(value, int) and not isinstance(value, bool):
                return value
    return None


def _is_retryable(e: BaseException) -> bool:
    code = _status_code(e)
    if code is not None:
        return code in RETRY_STATUS
    if type(e).__name__ in _RETRYABLE_NAMES:
        return True
    return str(getattr(e, "error_code", "") or "") in _RETRYABLE_CODES


def _with_backoff(
    fn: Callable[[], T],
    *,
    retries: int = MAX_RETRIES,
    base_s: float = BACKOFF_BASE_S,
    max_s: float = BACKOFF_MAX_S,
) -> T:
    """Call ``fn``; on HTTP 429/5xx wait ``base_s * 2**attempt`` (jittered, capped) and retry."""
    attempt = 0
    while True:
        try:
            return fn()
        except Exception as e:
            if attempt >= retries or not _is_retryable(e):
                raise
            delay = min(max_s, base_s * 2**attempt)
            _sleep(delay * (0.5 + 0.5 * _jitter()))
            attempt += 1


# ---------------------------------------------------------------------------
# Running (fallback: one conversation per question)
# ---------------------------------------------------------------------------


def _get(obj: Any, key: str) -> Any:
    if obj is None:
        return None
    if isinstance(obj, Mapping):
        return obj.get(key)
    return getattr(obj, key, None)


def _state(statement_response: Any) -> str | None:
    state = _get(_get(statement_response, "status"), "state")
    if state is None:
        return None
    return str(getattr(state, "value", state))


def _rows_and_columns(statement_response: Any) -> tuple[list[str], list[list[Any]]]:
    schema = _get(_get(statement_response, "manifest"), "schema")
    columns = [str(_get(c, "name")) for c in (_get(schema, "columns") or [])]
    rows = [list(r) for r in (_get(_get(statement_response, "result"), "data_array") or [])]
    return columns, rows


def _statement_error(statement_response: Any) -> str | None:
    err = _get(_get(statement_response, "status"), "error")
    return _get(err, "message") or (str(err) if err else None)


def _run_expected_sql(ws: Any, warehouse_id: str, sql: str, timeout_s: int) -> list[list[Any]]:
    resp = _with_backoff(
        lambda: ws.statement_execution.execute_statement(
            statement=sql,
            warehouse_id=warehouse_id,
            wait_timeout=f"{min(max(timeout_s, 5), 50)}s",
        )
    )
    if _state(resp) != "SUCCEEDED":
        raise RuntimeError(f"expected_sql did not succeed ({_state(resp)}): {_statement_error(resp)}")
    return _rows_and_columns(resp)[1]


def _run_sql(
    ws: Any, warehouse_id: str, sql: str, *, row_limit: int, wait_s: int = RERUN_WAIT_S
) -> tuple[list[str], list[list[Any]]]:
    """Run ``sql`` on ``warehouse_id`` returning at most ``row_limit`` rows; raise unless it ``SUCCEEDED``."""
    resp = _with_backoff(
        lambda: ws.statement_execution.execute_statement(
            statement=sql,
            warehouse_id=warehouse_id,
            wait_timeout=f"{min(max(wait_s, 5), 50)}s",
            row_limit=row_limit,
        )
    )
    if _state(resp) != "SUCCEEDED":
        raise RuntimeError(f"statement did not succeed ({_state(resp)}): {_statement_error(resp)}")
    return _rows_and_columns(resp)


def _send(space_id: str, ws: Any, conversation_id: str | None, content: str, timeout_s: int) -> Any:
    """Start a conversation (``conversation_id`` None) or add a message to one, and wait."""
    timeout = timedelta(seconds=timeout_s)
    if conversation_id is None:
        return _with_backoff(lambda: ws.genie.start_conversation_and_wait(space_id, content, timeout=timeout))
    return _with_backoff(lambda: ws.genie.create_message_and_wait(space_id, conversation_id, content, timeout=timeout))


def _expects(q: Question, warehouse_id: str | None) -> bool:
    return q.expected_answer is not None or bool(q.expected_sql and warehouse_id)


def _read_message(space_id: str, ws: Any, msg: Any, r: Result) -> None:
    """Fill ``r`` from a Genie message: ids, status, text and the first query attachment's rows."""
    r.conversation_id = getattr(msg, "conversation_id", None)
    r.message_id = getattr(msg, "message_id", None) or getattr(msg, "id", None)
    status = getattr(msg, "status", None)
    r.status = getattr(status, "value", status)
    msg_error = getattr(msg, "error", None)
    if msg_error:
        r.error = getattr(msg_error, "error", None) or str(msg_error)

    texts = []
    for att in getattr(msg, "attachments", None) or []:
        text = getattr(att, "text", None)
        if text is not None and getattr(text, "content", None):
            texts.append(text.content)
        query = getattr(att, "query", None)
        if query is None or r.sql_generated:
            continue
        sql = (getattr(query, "query", None) or "").strip()
        if not sql:
            continue
        r.sql, r.sql_generated = sql, True
        attachment_id = att.attachment_id

        def _query_result(aid: str = attachment_id) -> Any:
            return ws.genie.get_message_attachment_query_result(space_id, r.conversation_id, r.message_id, aid)

        qr = _with_backoff(_query_result)
        stmt = getattr(qr, "statement_response", None)
        if _state(stmt) == "SUCCEEDED":
            r.sql_succeeded = True
            r.columns, r.rows = _rows_and_columns(stmt)
        else:
            r.error = r.error or f"query state {_state(stmt)}: {_statement_error(stmt)}"
    r.text = "\n\n".join(texts) or None


def _judge(q: Question, r: Result, ws: Any, warehouse_id: str | None, timeout_s: int) -> None:
    """Set ``matches_expected``, ``unit_mismatch`` and ``basis`` on ``r`` from ``q``'s expectation."""
    if q.expected_answer is not None:
        r.matches_expected = r.sql_succeeded and _match_answer(r.rows, q.expected_answer)
        if r.sql_succeeded:
            r.basis = "eval"
        if r.sql_succeeded and not r.matches_expected:
            r.unit_mismatch = _unit_mismatch(r.rows, q.expected_answer, ratio=q.type == "ratio")
    elif q.expected_sql and warehouse_id:
        r.matches_expected = False
        if r.sql_succeeded:
            expected_rows = _run_expected_sql(ws, warehouse_id, q.expected_sql, timeout_s)
            r.matches_expected = _rows_equal(r.rows, expected_rows)
            r.basis = "eval"
            if not r.matches_expected:
                r.unit_mismatch = _unit_mismatch(r.rows, expected_rows)


def _ask(space_id: str, q: Question, ws: Any, timeout_s: int, warehouse_id: str | None) -> Result:
    r = Result(question_id=q.id, question=q.question, tags=list(q.tags), split=q.split)
    start = time.monotonic()
    try:
        _read_message(space_id, ws, _send(space_id, ws, None, q.question, timeout_s), r)
        _judge(q, r, ws, warehouse_id, timeout_s)
    except Exception as e:  # noqa: BLE001 - recorded on the result; one failing question must not stop the run
        r.error = f"{type(e).__name__}: {e}"
        if _expects(q, warehouse_id):
            r.matches_expected = bool(r.matches_expected)
    r.elapsed_s = round(time.monotonic() - start, 3)
    return r


@dataclass
class ChainResult:
    """A follow-up chain asked in one conversation; ``turns`` holds the per-turn results."""

    question_id: str
    question: str
    conversation_id: str | None = None
    turns: list[Result] = field(default_factory=list)
    error: str | None = None
    elapsed_s: float = 0.0
    tags: list[str] = field(default_factory=list)
    split: str | None = None

    @property
    def turns_correct(self) -> int:
        return sum(r.matches_expected is True for r in self.turns)

    @property
    def matches_expected(self) -> bool | None:
        """True when every judged turn matched; ``None`` when no turn was judged."""
        judged = [r.matches_expected for r in self.turns if r.matches_expected is not None]
        return all(judged) if judged else None


Params = Mapping[str, Any] | str | Path | None


def target_params(params: Params) -> dict[str, str] | None:
    """Token values for tokenized ``expected_sql`` (``${target_catalog}``, ``${target_schema}``).

    ``params`` is a mapping (token names, or a bundle ``variable-overrides.json``
    with ``catalog`` / ``schema``) or the path of such a JSON file, normally
    ``docs/registration/resolved_target.json``: the same input as
    ``geniespace render --params``. ``None`` stays ``None``.
    """
    if params is None:
        return None
    if isinstance(params, (str, Path)):
        loaded = json.loads(Path(params).read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise ValueError(f"{params}: must contain a JSON object")
        params = loaded
    from . import geniespace  # local import: only these helpers need it

    return geniespace.normalize_params(params)


def _has_tokens(q: Question) -> bool:
    return any("${" in (s or "") for s in (q.expected_sql, *(t.expected_sql for t in q.turns)))


def _render_sql(sql: str | None, params: Mapping[str, str]) -> str | None:
    return mv_yaml.substitute(sql, params) if sql and "${" in sql else sql


def render_questions(questions: Iterable[Question], params: Params) -> list[Question]:
    """Copies of ``questions`` with the tokens in ``expected_sql`` (chain turns included) resolved.

    Committed question sets stay tokenized (``${target_catalog}.${target_schema}.<view>``).
    Space benchmarks are resolved by ``geniespace render``; SQL that this module
    runs itself (``run_chains``, ``run_benchmark``) is resolved here. Raises
    ``ValueError`` naming the questions when SQL has tokens and ``params`` is
    ``None``, or when a token has no value or an unsafe one (``mv_yaml.substitute``),
    so tokenized SQL never reaches the warehouse and silently scores 0.
    """
    qs = list(questions)
    resolved = target_params(params)
    if resolved is None:
        tokenized = [q.id for q in qs if _has_tokens(q)]
        if tokenized:
            raise ValueError(
                f"{len(tokenized)} question(s) have tokenized expected_sql ({_ids(tokenized)}); "
                "pass params (e.g. docs/registration/resolved_target.json)"
            )
        return qs
    out: list[Question] = []
    for q in qs:
        try:
            out.append(
                replace(
                    q,
                    expected_sql=_render_sql(q.expected_sql, resolved),
                    turns=[replace(t, expected_sql=_render_sql(t.expected_sql, resolved)) for t in q.turns],
                )
            )
        except ValueError as e:
            raise ValueError(f"'{q.id}': {e}") from None
    return out


def run_chain(
    space_id: str,
    q: Question,
    ws: Any,
    *,
    timeout_s: int = 120,
    warehouse_id: str | None = None,
    params: Params = None,
) -> ChainResult:
    """Ask a follow-up chain's turns in one conversation and judge each turn.

    Turn 1 uses ``ws.genie.start_conversation_and_wait``, later turns
    ``ws.genie.create_message_and_wait`` on the same conversation. A turn that
    cannot be sent stops the chain: later turns are recorded "not asked" (a
    miss when they have an expectation). A failure while judging a turn is
    that turn's miss only. With ``warehouse_id``, tokenized ``expected_sql`` is
    resolved with ``params`` first (``render_questions``; raises without them).
    """
    if not q.turns:
        raise ValueError(f"'{q.id}' has no turns")
    if warehouse_id:
        q = render_questions([q], params)[0]
    c = ChainResult(question_id=q.id, question=q.question, tags=list(q.tags), split=q.split)
    start = time.monotonic()
    for tq in turn_questions(q):
        r = Result(question_id=tq.id, question=tq.question, tags=list(tq.tags), split=tq.split)
        t0 = time.monotonic()
        if c.error is not None:
            r.error = f"not asked: {c.error}"
            if _expects(tq, warehouse_id):
                r.matches_expected = False
            c.turns.append(r)
            continue
        try:
            _read_message(space_id, ws, _send(space_id, ws, c.conversation_id, tq.question, timeout_s), r)
            if c.conversation_id is None:
                if not r.conversation_id:
                    raise RuntimeError("Genie returned no conversation id")
                c.conversation_id = r.conversation_id
        except Exception as e:  # noqa: BLE001 - recorded; the chain stops, the run continues
            r.error = f"{type(e).__name__}: {e}"
            c.error = f"turn {tq.id} failed: {r.error}"
            if _expects(tq, warehouse_id):
                r.matches_expected = False
        else:
            try:
                _judge(tq, r, ws, warehouse_id, timeout_s)
            except Exception as e:  # noqa: BLE001 - a judging failure is this turn's miss only
                r.error = r.error or f"{type(e).__name__}: {e}"
                if _expects(tq, warehouse_id):
                    r.matches_expected = bool(r.matches_expected)
        r.elapsed_s = round(time.monotonic() - t0, 3)
        c.turns.append(r)
    c.elapsed_s = round(time.monotonic() - start, 3)
    return c


def run_chains(
    space_id: str,
    questions: Iterable[Question],
    ws: Any,
    *,
    timeout_s: int = 120,
    warehouse_id: str | None = None,
    max_workers: int = 4,
    params: Params = None,
) -> list[ChainResult]:
    """``run_chain`` for every follow-up chain in ``questions`` (other questions are skipped), in order.

    Chains run in parallel (at most ``max_workers``); the turns of a chain run in order.
    With ``warehouse_id``, every turn's tokenized ``expected_sql`` is resolved with
    ``params`` before the first chain is asked (``render_questions``): a set with
    tokens and no ``params`` raises ``ValueError`` instead of scoring every turn 0.
    """
    chains = [q for q in questions if q.is_chain]
    if warehouse_id:
        chains = render_questions(chains, params)

    def one(q: Question) -> ChainResult:
        return run_chain(space_id, q, ws, timeout_s=timeout_s, warehouse_id=warehouse_id)

    if max_workers <= 1 or len(chains) <= 1:
        return [one(q) for q in chains]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(one, chains))


def score_chains(chains: Iterable[ChainResult]) -> dict[str, Any]:
    """The follow-up category: ``{"chains": {n, correct, accuracy}, "turns": {...}}``.

    Only judged chains and turns count. A chain is correct when every judged
    turn is. Outside the tuning gate: never merged into ``score``.
    """
    cs = list(chains)
    judged = [c for c in cs if c.matches_expected is not None]
    turns = [r for c in cs for r in c.turns if r.matches_expected is not None]
    return {
        "chains": _split_block(len(judged), sum(c.matches_expected is True for c in judged)),
        "turns": _split_block(len(turns), sum(r.matches_expected is True for r in turns)),
    }


def run_benchmark(
    space_id: str,
    questions: Iterable[Question],
    ws: Any,
    *,
    timeout_s: int = 120,
    warehouse_id: str | None = None,
    max_workers: int = 4,
    params: Params = None,
) -> list[Result]:
    """Ask each question in a new conversation and capture SQL + result.

    ``ws`` is a ``databricks.sdk.WorkspaceClient`` (uses ``ws.genie`` and, for
    ``expected_sql`` with ``warehouse_id``, ``ws.statement_execution``). At most
    ``max_workers`` questions run at once (Genie API requests are rate-limited
    per workspace); HTTP 429/5xx are retried with exponential backoff and
    ``timeout_s`` bounds each question. Errors and timeouts are recorded on the
    ``Result`` (``error``) and the run continues. Results keep the question
    order. Only the first chunk of each query result is read. Follow-up
    chains are skipped (``run_chains``). With ``warehouse_id``, tokenized
    ``expected_sql`` is resolved with ``params`` first (``render_questions``;
    raises without them).
    """
    qs = [q for q in questions if not q.is_chain and not q.is_routing]
    if warehouse_id:
        qs = render_questions(qs, params)
    if max_workers <= 1 or len(qs) <= 1:
        return [_ask(space_id, q, ws, timeout_s, warehouse_id) for q in qs]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda q: _ask(space_id, q, ws, timeout_s, warehouse_id), qs))


# ---------------------------------------------------------------------------
# Genie benchmark evaluation runs
# ---------------------------------------------------------------------------


@dataclass
class EvalRun:
    """One Genie benchmark evaluation run and its per-question results."""

    space_id: str
    eval_run_id: str
    status: str | None = None
    num_questions: int | None = None
    num_done: int | None = None
    num_correct: int | None = None
    num_needs_review: int | None = None
    started_at: str | None = None
    execution_mode: str | None = None
    results: list[Result] = field(default_factory=list)
    needs_review: list[str] = field(default_factory=list)


def _api(ws: Any, method: str, path: str, *, body: Any = None, query: Any = None) -> dict[str, Any]:
    kwargs: dict[str, Any] = {}
    if body is not None:
        kwargs["body"] = body
    if query is not None:
        kwargs["query"] = query
    resp = _with_backoff(lambda: ws.api_client.do(method, path, **kwargs))
    return resp if isinstance(resp, dict) else {}


def _enum_value(value: Any) -> str | None:
    if value is None:
        return None
    return str(getattr(value, "value", value))


def _question_text(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        return "".join(str(v) for v in value).strip()
    return str(value or "").strip()


def _has_rows(statement_response: Any) -> bool:
    """True when a statement ``SUCCEEDED`` and carries a ``data_array`` (possibly empty)."""
    return (
        _state(statement_response) == "SUCCEEDED" and _get(_get(statement_response, "result"), "data_array") is not None
    )


def _rerun(
    r: Result,
    ws: Any,
    warehouse_id: str,
    sql: str,
    expected_sql: str,
    rows: tuple[list[list[Any]] | None, list[list[Any]] | None],
    row_cap: int,
) -> tuple[list[list[Any]], list[list[Any]]] | None:
    """Fill the missing side(s) of ``rows`` (generated, expected) from the warehouse; ``None`` if not comparable."""
    generated, expected = rows
    try:
        if generated is None:
            columns, generated = _run_sql(ws, warehouse_id, sql, row_limit=row_cap)
            r.sql_succeeded, r.columns, r.rows = True, columns, generated
        if expected is None:
            expected = _run_sql(ws, warehouse_id, expected_sql, row_limit=row_cap)[1]
    except Exception as e:  # noqa: BLE001 - recorded on the result; one failing rerun must not stop the run
        r.error = r.error or f"rerun failed: {type(e).__name__}: {e}"
        return None
    if len(generated) >= row_cap or len(expected) >= row_cap:
        r.error = r.error or f"rerun reached the row cap ({row_cap}); rows not compared"
        return None
    return generated, expected


def _eval_result(
    item: Mapping[str, Any],
    details: Mapping[str, Any],
    q: Question | None,
    *,
    ws: Any = None,
    warehouse_id: str | None = None,
    row_cap: int = RERUN_ROW_CAP,
) -> Result:
    bid = str(item.get("benchmark_question_id") or details.get("benchmark_question_id") or "")
    r = Result(
        question_id=q.id if q else bid,
        question=q.question if q else _question_text(item.get("question")),
        tags=list(q.tags) if q else [],
        split=q.split if q else None,
        status=_enum_value(details.get("eval_run_status") or item.get("status")),
    )
    # ``assessment`` is the verdict. ``manual_assessment`` only says whether a
    # reviewer set it (API: "Whether this evaluation was manually assessed").
    assessment: str | None = _enum_value(details.get("assessment"))
    r.assessment = assessment
    r.matches_expected = assessment == "GOOD"
    r.needs_review = assessment not in ("GOOD", "BAD")

    texts: list[str] = []
    actual_stmt: Any = None
    for resp in details.get("actual_response") or []:
        rtype = _enum_value(_get(resp, "response_type"))
        content = _get(resp, "response")
        if rtype == "SQL" and not r.sql_generated and content and str(content).strip():
            r.sql, r.sql_generated = str(content).strip(), True
            actual_stmt = _get(resp, "sql_execution_result")
            if _state(actual_stmt) == "SUCCEEDED":
                r.sql_succeeded = True
                r.columns, r.rows = _rows_and_columns(actual_stmt)
            elif actual_stmt is not None:
                r.error = f"query state {_state(actual_stmt)}: {_statement_error(actual_stmt)}"
        elif rtype == "TEXT" and content:
            texts.append(str(content))
    r.text = "\n\n".join(texts) or None

    expected_sql: str | None = None
    expected_rows: list[list[Any]] | None = None
    for resp in details.get("expected_response") or []:
        if _enum_value(_get(resp, "response_type")) == "TEXT":
            continue
        content = _get(resp, "response")
        if expected_sql is None and content and str(content).strip():
            expected_sql = str(content).strip()
        stmt = _get(resp, "sql_execution_result")
        if expected_rows is None and _has_rows(stmt):
            expected_rows = _rows_and_columns(stmt)[1]
    if expected_sql is None and q is not None and q.expected_sql and "${" not in q.expected_sql:
        expected_sql = q.expected_sql

    generated_rows = r.rows if _has_rows(actual_stmt) else None
    compared: tuple[list[list[Any]], list[list[Any]]] | None = None
    if generated_rows is not None and expected_rows is not None:
        compared, r.basis = (generated_rows, expected_rows), "eval"
    elif r.sql and _state(actual_stmt) in (None, "SUCCEEDED") and expected_sql and warehouse_id and ws is not None:
        compared = _rerun(r, ws, warehouse_id, r.sql, expected_sql, (generated_rows, expected_rows), row_cap)
        if compared is not None:
            r.basis = "rerun"
    if compared is not None:
        match, unit = score_from_rows(*compared)
        if r.needs_review:  # Genie could not grade it: the rows decide
            r.matches_expected, r.needs_review = match, False
        if not r.matches_expected:
            r.unit_mismatch = unit
    return r


def run_eval(
    space_id: str,
    ws: Any,
    question_ids: Iterable[str] | None = None,
    poll_s: float = 10,
    timeout_s: float | None = None,
    *,
    questions: Iterable[Question] | None = None,
    warehouse_id: str | None = None,
    row_cap: int = RERUN_ROW_CAP,
    execution_mode: str | None = DEFAULT_EXECUTION_MODE,
) -> EvalRun:
    """Run a Genie benchmark evaluation and return its results as ``Result`` objects.

    ``question_ids`` limits the run to those questions (their ``benchmark_id``
    must be in the agent's benchmarks, see ``to_space_benchmarks``); ``None``
    runs every benchmark. ``questions`` maps Genie benchmark ids back to
    question ids, tags and splits (unmapped results keep the Genie id).
    ``timeout_s`` defaults to ``eval_timeout_s`` of the question count.
    ``warehouse_id`` (with ``ws.statement_execution``) enables the row rerun
    for results without rows, at most ``row_cap`` rows per statement. Raises
    ``TimeoutError`` after ``timeout_s`` and ``RuntimeError`` when the run ends
    in a status other than ``DONE``. ``execution_mode`` is one of ``EXECUTION_MODES``
    (``chat`` by default, the only mode the eval-runs API runs today: it refuses ``agent`` and
    ``flash``; the API's ``GENIE_EVAL_EXECUTION_MODE_*`` names are accepted);
    ``None`` sends no mode, so the server default applies. An unknown mode raises
    ``ValueError`` before a run starts. See the module docstring for the mapping.
    """
    mode = _execution_mode(execution_mode)
    qs = list(questions or [])
    ids = list(question_ids) if question_ids is not None else None
    by_bid: dict[str, Question] = {}
    by_text: dict[str, Question] = {}
    for q in qs:
        by_bid[benchmark_id(q.id)] = q
        by_text.setdefault(q.question.casefold(), q)
    base = f"/api/2.0/genie/spaces/{space_id}/eval-runs"
    body: dict[str, Any] = {}
    if ids is not None:
        body["benchmark_question_ids"] = [benchmark_id(qid) for qid in ids]
    if mode is not None:
        body["execution_mode"] = f"GENIE_EVAL_EXECUTION_MODE_{mode.upper()}"
    started_at = datetime.now(UTC).isoformat(timespec="seconds")
    run = _api(ws, "POST", base, body=body)
    run_id = str(run.get("eval_run_id") or "")
    if not run_id:
        raise RuntimeError(f"eval run was not created for space {space_id}: {run}")

    if timeout_s is None:
        n = len(ids) if ids is not None else (len(qs) or int(run.get("num_questions") or 0))
        timeout_s = eval_timeout_s(n) if n else DEFAULT_EVAL_TIMEOUT_S
    deadline = time.monotonic() + timeout_s
    delay = max(float(poll_s), 0.0)
    while _enum_value(run.get("eval_run_status")) in (None, *EVAL_RUNNING):
        if time.monotonic() > deadline:
            raise TimeoutError(f"eval run {run_id} still {_enum_value(run.get('eval_run_status'))} after {timeout_s}s")
        _sleep(delay)
        delay = min(max(delay * 1.5, 1.0), POLL_MAX_S)
        run = _api(ws, "GET", f"{base}/{run_id}")
    status = _enum_value(run.get("eval_run_status"))
    if status != "DONE":
        raise RuntimeError(f"eval run {run_id} ended {status}")

    out = EvalRun(
        space_id=space_id,
        eval_run_id=run_id,
        status=status,
        num_questions=run.get("num_questions"),
        num_done=run.get("num_done"),
        num_correct=run.get("num_correct"),
        num_needs_review=run.get("num_needs_review"),
        started_at=started_at,
        execution_mode=_execution_mode(_enum_value(run.get("execution_mode")) or None) or mode,
    )
    token: str | None = None
    while True:
        query: dict[str, Any] = {"page_size": EVAL_PAGE_SIZE}
        if token:
            query["page_token"] = token
        page = _api(ws, "GET", f"{base}/{run_id}/results", query=query)
        for item in page.get("eval_results") or []:
            details = _api(ws, "GET", f"{base}/{run_id}/results/{item.get('result_id')}")
            bid = str(item.get("benchmark_question_id") or details.get("benchmark_question_id") or "")
            match = by_bid.get(bid) or by_text.get(_question_text(item.get("question")).casefold())
            r = _eval_result(item, details, match, ws=ws, warehouse_id=warehouse_id, row_cap=row_cap)
            out.results.append(r)
            if r.needs_review:
                out.needs_review.append(r.question_id)
        token = page.get("next_page_token") or None
        if not token:
            break
    return out


def _execution_mode(mode: str | None) -> str | None:
    """``mode`` as an ``EXECUTION_MODES`` entry (``None`` stays ``None``); raises ``ValueError`` otherwise."""
    if mode is None:
        return None
    m = str(mode).strip().lower().removeprefix("genie_eval_execution_mode_")
    if m not in EXECUTION_MODES:
        raise ValueError(f"execution_mode must be one of {EXECUTION_MODES} or None, got {mode!r}")
    return m


def eval_timeout_s(n_questions: int) -> int:
    """Evaluation-run timeout for ``n_questions``: ``max(EVAL_TIMEOUT_MIN_S, EVAL_TIMEOUT_PER_QUESTION_S * n)``."""
    return max(EVAL_TIMEOUT_MIN_S, EVAL_TIMEOUT_PER_QUESTION_S * max(int(n_questions), 0))


# ---------------------------------------------------------------------------
# Scoring and reporting
# ---------------------------------------------------------------------------


def failure_class(r: Result) -> str | None:
    """The ``FAILURE_CLASSES`` entry of a miss (first that applies); ``None`` unless ``matches_expected`` is False."""
    if r.matches_expected is not False:
        return None
    if r.unit_mismatch:
        return "unit_mismatch"
    if r.needs_review:
        return "needs_review"
    if not r.sql_generated:
        return "no_sql"
    if not r.sql_succeeded:
        return "sql_failed"
    return "wrong_answer"


def score(results: Iterable[Result], splits: Mapping[str, str] | None = None) -> Summary:
    """Summarize results; see the module docstring for the definition.

    ``splits`` (``{question_id: split}``, e.g. from ``assign_splits``)
    overrides ``Result.split`` for the per-split accuracy.
    """
    results = list(results)
    s = Summary(total=len(results))
    s.sql_generated = sum(r.sql_generated for r in results)
    s.sql_succeeded = sum(r.sql_succeeded for r in results)
    s.with_expectations = sum(r.matches_expected is not None for r in results)
    s.matches_expected = sum(r.matches_expected is True for r in results)
    s.errors = sum(r.error is not None for r in results)
    s.unit_mismatch = sum(r.unit_mismatch for r in results)
    s.needs_review = sum(r.needs_review for r in results)
    s.rows_basis = {b: sum(r.basis == b for r in results) for b in BASES}
    if s.with_expectations:
        s.accuracy, s.accuracy_basis = s.matches_expected / s.with_expectations, "expected"
    elif s.total:
        s.accuracy, s.accuracy_basis = s.sql_succeeded / s.total, "succeeded"
    for name in SPLITS:
        scored = [
            r for r in results if r.matches_expected is not None and (splits or {}).get(r.question_id, r.split) == name
        ]
        setattr(s, name, _split_block(len(scored), sum(r.matches_expected is True for r in scored)))
    cross = [r for r in results if r.matches_expected is not None and is_cross_view(r.tags)]
    s.cross_view = {"all": _split_block(len(cross), sum(r.matches_expected is True for r in cross))}
    for name in SPLITS:
        part = [r for r in cross if (splits or {}).get(r.question_id, r.split) == name]
        s.cross_view[name] = _split_block(len(part), sum(r.matches_expected is True for r in part))
    return s


def _cell(value: Any, limit: int = 120) -> str:
    text = "" if value is None else " ".join(str(value).split())
    if len(text) > limit:
        text = text[: limit - 3] + "..."
    return text.replace("|", "\\|")


def _yn(value: bool | None) -> str:
    return "n/a" if value is None else ("yes" if value else "no")


def _split_cell(block: Mapping[str, Any]) -> str:
    return f"{block['accuracy']:.1%} ({block['correct']}/{block['n']})"


def write_results_md(summary: Summary, results: Iterable[Result], path: str | Path) -> Path:
    """Write a markdown report (summary, per-question table, SQL details)."""
    results = list(results)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    gate = "pass" if summary.passes_gate else "fail"
    lines = [
        "# Benchmark results",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Questions | {summary.total} |",
        f"| SQL generated | {summary.sql_generated} |",
        f"| SQL succeeded | {summary.sql_succeeded} |",
        f"| With expectations | {summary.with_expectations} |",
        f"| Matches expected | {summary.matches_expected} |",
        f"| Errors | {summary.errors} |",
        f"| Unit mismatches | {summary.unit_mismatch} |",
        f"| Needs review | {summary.needs_review} |",
        f"| Row basis | {', '.join(f'{b} {summary.rows_basis.get(b, 0)}' for b in BASES)} |",
        f"| Accuracy | {summary.accuracy:.1%} ({summary.accuracy_basis}) |",
        f"| Tuning accuracy | {_split_cell(summary.tuning)} |",
        f"| Holdout accuracy | {_split_cell(summary.holdout)} |",
        f"| Cross-view accuracy | {_split_cell(summary.cross_view.get('all') or _split_block())} |",
        f"| Gate (>= {ACCURACY_GATE:.0%}) | {gate} |",
        "",
        "## Questions",
        "",
        "| ID | Question | Split | SQL generated | SQL succeeded | Matches expected | Unit mismatch "
        "| Basis | Interpretation | Tags | Error |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| {_cell(r.question_id)} | {_cell(r.question)} | {_cell(r.split)} | {_yn(r.sql_generated)} "
            f"| {_yn(r.sql_succeeded)} | {_yn(r.matches_expected)} | {_yn(r.unit_mismatch)} | {r.basis} |  "
            f"| {_cell(', '.join(r.tags))} | {_cell(r.error)} |"
        )
    lines += ["", "## SQL", ""]
    for r in results:
        lines += [f"### {r.question_id}", "", r.question, ""]
        if r.sql:
            lines += ["```sql", r.sql, "```", ""]
        else:
            lines += ["_No SQL generated._", ""]
        if r.sql_succeeded:
            lines += [f"Rows returned: {len(r.rows)}", ""]
    p.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# Accuracy history and the stop rule
# ---------------------------------------------------------------------------


def history_entry(
    iteration: int,
    label: str,
    summary: Summary,
    *,
    eval_run_id: str | None = None,
    started_at: str | None = None,
    changes: Sequence[Any] | None = None,
    benchmark_version: int = 1,
    followup: Mapping[str, Any] | None = None,
    routing: Mapping[str, Any] | None = None,
    execution_mode: str | None = None,
) -> dict[str, Any]:
    """An ``accuracy_history.json`` entry from a scored run.

    ``benchmark_version`` is the question set's version (``benchmark_version(questions)``);
    ``followup`` is ``score_chains`` output, recorded apart from the gated tuning/holdout accuracy.
    The cross-view category (``Summary.cross_view``) is recorded as ``cross_view``; ``routing``
    (``score_routing`` output) is recorded apart, never in the tuning accuracy.
    ``execution_mode`` (``EvalRun.execution_mode``) is recorded when given, so entries from
    different benchmark modes are never compared as one curve.
    """
    entry: dict[str, Any] = {
        "iteration": int(iteration),
        "label": label,
        "eval_run_id": eval_run_id,
        "started_at": started_at or datetime.now(UTC).isoformat(timespec="seconds"),
        "benchmark_version": int(benchmark_version),
        "tuning": dict(summary.tuning),
        "holdout": dict(summary.holdout),
        "changes": list(changes or []),
    }
    if execution_mode is not None:
        entry["execution_mode"] = _execution_mode(execution_mode)
    if followup is not None:
        entry["followup"] = {k: dict(v) for k, v in followup.items()}
    if summary.cross_view.get("all", {}).get("n"):
        entry["cross_view"] = {k: dict(v) for k, v in summary.cross_view.items()}
    if routing is not None:
        entry["routing"] = json.loads(json.dumps(routing))
    return entry


def append_history(path: str | Path, entry: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Append ``entry`` to the JSON history list at ``path`` (created if missing); return the history.

    Raises ``ValueError`` when ``entry`` lacks ``iteration``/``tuning``/``holdout``
    or its iteration is already recorded.
    """
    missing = [k for k in ("iteration", "tuning", "holdout") if k not in entry]
    if missing:
        raise ValueError(f"history entry is missing {missing}")
    p = Path(path)
    history = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    if not isinstance(history, list):
        raise ValueError(f"{p}: expected a JSON list")
    if any(int(h.get("iteration", -1)) == int(entry["iteration"]) for h in history):
        raise ValueError(f"{p}: iteration {entry['iteration']} is already recorded")
    history.append(dict(entry))
    history.sort(key=lambda h: int(h.get("iteration", 0)))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(history, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return history


def _pct(block: Any) -> float | None:
    if not isinstance(block, Mapping):
        return None
    acc = block.get("accuracy")
    if acc is None and block.get("n"):
        acc = block.get("correct", 0) / block["n"]
    return None if acc is None else round(float(acc) * 100.0, 4)


def asymptote(history: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Apply the stop rule (module docstring) to an accuracy history.

    Returns ``{reached, reason, fix_iterations, last_deltas_pp,
    holdout_gap_pp, exhausted, benchmark_version, window_restarted}``. Only
    entries of the latest ``benchmark_version`` (1 when missing) enter the
    window and the holdout best; ``window_restarted`` is true when older
    versions were left out. ``fix_iterations`` counts every version.
    """
    every = sorted(history, key=lambda h: int(h.get("iteration", 0)))
    fix_iterations = sum(int(h.get("iteration", 0)) >= 1 for h in every)
    version = max((int(h.get("benchmark_version") or 1) for h in every), default=1)
    entries = [h for h in every if int(h.get("benchmark_version") or 1) == version]
    restarted = len(entries) < len(every)
    tuning = [_pct(h.get("tuning")) for h in entries]
    deltas: list[float] = []
    if len(tuning) > ASYMPTOTE_WINDOW and all(t is not None for t in tuning[-ASYMPTOTE_WINDOW - 1 :]):
        window = [float(t) for t in tuning[-ASYMPTOTE_WINDOW - 1 :] if t is not None]
        deltas = [round(b - a, 4) for a, b in zip(window[:-1], window[1:], strict=True)]
    holdout = [p for p in (_pct(h.get("holdout")) for h in entries) if p is not None]
    gap = round(max(holdout) - holdout[-1], 4) if holdout else None
    out: dict[str, Any] = {
        "reached": False,
        "reason": "",
        "fix_iterations": fix_iterations,
        "last_deltas_pp": deltas,
        "holdout_gap_pp": gap,
        "exhausted": False,
        "benchmark_version": version,
        "window_restarted": restarted,
    }
    latest = tuning[-1] if tuning else None
    if fix_iterations < MIN_FIX_ITERATIONS:
        out["reason"] = f"{fix_iterations} tuning plan(s) applied; the stop rule needs at least {MIN_FIX_ITERATIONS}"
    elif restarted and len(deltas) < ASYMPTOTE_WINDOW and not (latest is not None and latest >= 100.0 - 1e-9):
        out["reason"] = (
            f"benchmark version {version} restarted the window: {len(entries)} iteration(s) on it; "
            f"the stop rule needs {ASYMPTOTE_WINDOW + 1}"
        )
    elif latest is None or gap is None:
        out["reason"] = "the latest iteration has no tuning or holdout accuracy"
    else:
        at_max = latest >= 100.0 - 1e-9
        flat = len(deltas) == ASYMPTOTE_WINDOW and all(d < ASYMPTOTE_DELTA_PP for d in deltas)
        if not (at_max or flat):
            out["reason"] = (
                f"tuning accuracy still improving: last {ASYMPTOTE_WINDOW} deltas {deltas} pp "
                f"(each must be < {ASYMPTOTE_DELTA_PP})"
            )
        elif gap > HOLDOUT_TOLERANCE_PP + 1e-9:
            out["reason"] = f"holdout accuracy is {gap} pp below its best (tolerance {HOLDOUT_TOLERANCE_PP})"
        else:
            out["reached"] = True
            plateau = (
                "tuning accuracy reached 100%"
                if at_max
                else f"tuning accuracy gained < {ASYMPTOTE_DELTA_PP} pp in each of the last "
                f"{ASYMPTOTE_WINDOW} iterations"
            )
            out["reason"] = f"{plateau}; holdout within {HOLDOUT_TOLERANCE_PP} pp of its best"
    if not out["reached"] and fix_iterations >= MAX_FIX_ITERATIONS:
        out["exhausted"] = True
        out["reason"] += f"; {fix_iterations} tuning plans applied without reaching the asymptote"
    return out


def write_iteration_md(
    path: str | Path,
    entry: Mapping[str, Any],
    *,
    state: Mapping[str, Any] | None = None,
    results: Iterable[Result] | None = None,
    plan_applied: str | None = None,
    next_plan: str | None = None,
    questions: Iterable[Question] | None = None,
    chains: Iterable[ChainResult] | None = None,
    routing: Iterable[RoutingResult] | None = None,
) -> Path:
    """Write ``iterations/<k>.md``: accuracy, changes, stop-rule state and tuning failures.

    Only ``tuning``-split failures are listed; holdout failures are counted,
    never shown (tuning sessions must not read them). Failures are counted per
    ``failure_class`` and unit mismatches get their own section. With
    ``questions``, failures of questions tagged ``benchmark_defect`` move to a
    "Suspected benchmark defects" section (never tuned against). With
    ``chains`` (``run_chains`` results), a "Follow-up chains" section reports
    the follow-up category apart from the gated accuracy (tuning-split turn
    failures listed). The entry's ``cross_view`` blocks get their own rows
    (B24). With ``routing`` (``run_routing`` results), a "Routing (Agent
    mode)" section reports routing failures apart from SQL failures (B32).
    """
    defects = benchmark_defects(questions or [])
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tuning, holdout = entry.get("tuning") or {}, entry.get("holdout") or {}

    def block(b: Mapping[str, Any]) -> str:
        pct = _pct(b)
        return "n/a" if pct is None else f"{pct:.1f}% ({b.get('correct', 0)}/{b.get('n', 0)})"

    lines = [
        f"# Tuning iteration {entry.get('iteration')}: {entry.get('label') or ''}".rstrip(),
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Eval run | {_cell(entry.get('eval_run_id'))} |",
        f"| Started | {_cell(entry.get('started_at'))} |",
        f"| Tuning accuracy | {block(tuning)} |",
        f"| Holdout accuracy | {block(holdout)} |",
    ]
    cross = entry.get("cross_view") or {}
    if cross:
        lines += [
            f"| Cross-view accuracy, tuning (scored separately) | {block(cross.get('tuning') or {})} |",
            f"| Cross-view accuracy, holdout (scored separately) | {block(cross.get('holdout') or {})} |",
        ]
    if plan_applied:
        lines.append(f"| Plan applied | {_cell(plan_applied)} |")
    if next_plan:
        lines.append(f"| Next plan | {_cell(next_plan)} |")
    if state is not None:
        lines += [
            f"| Asymptote reached | {_yn(bool(state.get('reached')))} |",
            f"| Stop rule | {_cell(state.get('reason'), limit=400)} |",
            f"| Last deltas (pp) | {_cell(state.get('last_deltas_pp'))} |",
            f"| Holdout gap (pp) | {_cell(state.get('holdout_gap_pp'))} |",
        ]
    lines += ["", "## Changes", ""]
    changes = list(entry.get("changes") or [])
    lines += [f"* {_cell(c, limit=400)}" for c in changes] or ["_None._"]
    if chains is not None:
        cs = list(chains)
        fu = score_chains(cs)
        lines += [
            "",
            "## Follow-up chains",
            "",
            "Own category, outside the tuning gate: not in the tuning or holdout accuracy above.",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Chains correct | {block(fu['chains'])} |",
            f"| Turns correct | {block(fu['turns'])} |",
            "",
            "| Chain | Turn | Question | Matches expected | Error |",
            "|---|---|---|---|---|",
        ]
        lines += [
            f"| {_cell(c.question_id)} | {_cell(r.question_id)} | {_cell(r.question)} "
            f"| {_yn(r.matches_expected)} | {_cell(r.error)} |"
            for c in cs
            if c.split != "holdout"
            for r in c.turns
            if r.matches_expected is False
        ]
    if routing is not None:
        rs = list(routing)
        sr = score_routing(rs)
        lines += [
            "",
            "## Routing (Agent mode)",
            "",
            "Own category, outside the tuning gate. Routing failures are counted apart from SQL failures. "
            "Tuning order: metric views, then subagent titles, descriptions and guidance, then parent instructions.",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Routing correct | {block(sr['routing'])} |",
            f"| SQL correct (correctly routed) | {block(sr['sql'])} |",
            *[f"| Routing, {k} | {block(sr['by_kind'][k])} |" for k in ROUTING_KINDS],
            *[f"| Routing failures: {k} | {sr['routing_failures'][k]} |" for k in ROUTING_FAILURES],
            *[f"| SQL failures: {k} | {sr['sql_failures'][k]} |" for k in FAILURE_CLASSES],
            "",
            "| ID | Question | Kind | Expected | Routed | Routing failure | SQL failure |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += [
            f"| {_cell(r.question_id)} | {_cell(r.question)} | {r.kind} | {_cell(', '.join(r.expected) or '-')} "
            f"| {_cell('?' if r.routed is None else ', '.join(r.routed) or '-')} | {r.routing_failure or ''} "
            f"| {r.sql_failure or ''} |"
            for r in rs
            if r.split != "holdout" and (r.routing_failure or r.sql_failure)
        ]
    if results is not None:
        missed = [r for r in results if r.split == "tuning" and r.matches_expected is False]
        failures = [r for r in missed if r.question_id not in defects]
        tagged = [r for r in missed if r.question_id in defects]
        classes = Counter(failure_class(r) for r in failures)
        lines += [
            "",
            "## Tuning failures",
            "",
            "Holdout failures are not listed.",
            "",
            "| Failure class | Count |",
            "|---|---|",
            *[f"| {c} | {classes.get(c, 0)} |" for c in FAILURE_CLASSES],
            "",
            "| ID | Question | Class | Basis | SQL succeeded | Unit mismatch | Needs review | Error |",
            "|---|---|---|---|---|---|---|---|",
        ]
        lines += [
            f"| {_cell(r.question_id)} | {_cell(r.question)} | {failure_class(r)} | {r.basis} "
            f"| {_yn(r.sql_succeeded)} | {_yn(r.unit_mismatch)} | {_yn(r.needs_review)} | {_cell(r.error)} |"
            for r in failures
        ]
        units = [r for r in failures if failure_class(r) == "unit_mismatch"]
        lines += [
            "",
            "## Unit mismatches",
            "",
            "Right number, wrong unit (a 0-1 ratio as a percentage, or the reverse): fix the measure `format` or "
            "comment (ladder step 4), not its semantics.",
            "",
        ]
        lines += [f"* {_cell(r.question_id)}: {_cell(r.question)} (basis {r.basis})" for r in units] or ["_None._"]
        if questions is not None:
            lines += [
                "",
                "## Suspected benchmark defects",
                "",
                "Tagged `benchmark_defect`: never tuned against; corrections need a new benchmark version.",
                "",
            ]
            lines += [
                f"* {_cell(r.question_id)}: {_cell(r.question)} (reason: {_cell(defects[r.question_id], limit=300)})"
                for r in tagged
            ] or ["_None._"]
    p.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# Query-time joins (B24)
# ---------------------------------------------------------------------------


@dataclass
class JoinExample:
    """One relationship's example query-time-join SQL and candidate benchmark question."""

    relationship: str
    from_view: str
    to_view: str
    question: str | None = None
    sql: str | None = None
    keys: list[tuple[str, str]] = field(default_factory=list)
    skipped: str | None = None


def _bq(name: str) -> str:
    return "`" + name.replace("`", "``") + "`"


def _mv_infos(metric_views: Any) -> dict[str, rel_mod.MetricViewInfo]:
    if isinstance(metric_views, (str, Path)):
        return rel_mod.load_metric_views(metric_views)
    if isinstance(metric_views, Mapping):
        return dict(metric_views)
    return {m.name: m for m in metric_views}


def _join_keys(rel: rel_mod.Relationship) -> list[tuple[str, str]] | None:
    if rel.using:
        return [(f, f) for f in rel.using]
    return rel_mod._equality_pairs(rel)


def _join_sql(rel: rel_mod.Relationship, keys: list[tuple[str, str]], m_from: str, m_to: str) -> str:
    to_alias = m_to if m_to != m_from else f"{m_to} ({rel.to_view})"

    def side(view: str, fields: list[str], measure: str) -> list[str]:
        cols = ", ".join(_bq(f) for f in fields)
        return [
            f"  SELECT {cols}, MEASURE({_bq(measure)}) AS {_bq(measure)}",
            f"  FROM {MV_TOKEN_PREFIX}{_bq(view)}",
            "  GROUP BY ALL",
        ]

    key_cols = ", ".join(f"f.{_bq(a)}" for a, _ in keys)
    on = " AND ".join(f"f.{_bq(a)} = t.{_bq(b)}" for a, b in keys)
    return "\n".join(
        [
            f"SELECT {key_cols}, f.{_bq(m_from)} AS {_bq(m_from)}, t.{_bq(m_to)} AS {_bq(to_alias)}",
            "FROM (",
            *side(rel.from_view, [a for a, _ in keys], m_from),
            ") AS f",
            "JOIN (",
            *side(rel.to_view, [b for _, b in keys], m_to),
            f") AS t ON {on}",
            "ORDER BY ALL",
        ]
    )


def query_time_join_examples(rs: rel_mod.RelationshipSet, metric_views: Any) -> list[JoinExample]:
    """One ``JoinExample`` per relationship (by name): example SQL and a candidate cross-view question.

    ``metric_views`` is a ``metric_views/`` folder, a ``{name: MetricViewInfo}`` mapping or
    ``MetricViewInfo`` objects. Each side is aggregated with ``MEASURE()`` over the join keys
    and the sides are joined on them (Beta, DBR 19+). No SQL (``skipped`` says why) for a
    relationship with ``query_time_join: false``, an unknown view, a view with ``one_to_many``
    YAML joins, a view without measures, or an ``on`` that is not a single equality.
    """
    infos = _mv_infos(metric_views)
    out: list[JoinExample] = []
    for rel in sorted(rs.relationships, key=lambda r: r.name):
        ex = JoinExample(rel.name, rel.from_view, rel.to_view)
        out.append(ex)
        if not rel.query_time_join:
            ex.skipped = "query_time_join is false"
            continue
        missing = [v for v in (rel.from_view, rel.to_view) if v not in infos]
        if missing:
            ex.skipped = f"unknown metric view {', '.join(missing)}"
            continue
        otm = [v for v in (rel.from_view, rel.to_view) if infos[v].has_one_to_many]
        if otm:
            ex.skipped = f"{', '.join(otm)} has one_to_many YAML joins (not a query-time-join input)"
            continue
        keys = _join_keys(rel)
        if not keys:
            ex.skipped = "'on' is not a single equality; write the example by hand"
            continue
        m_from, m_to = sorted(infos[rel.from_view].measures), sorted(infos[rel.to_view].measures)
        if not m_from or not m_to:
            ex.skipped = "a view has no measures"
            continue
        ex.keys = keys
        ex.sql = _join_sql(rel, keys, m_from[0], m_to[0])
        ex.question = f"What are {m_from[0]} and {m_to[0]} by {', '.join(a for a, _ in keys)}?"
    return out


def check_query_time_join_sql(examples: Iterable[JoinExample], metric_views: Any) -> list[str]:
    """Problems with example SQL: a ``one_to_many`` view read as an input, or no ``MEASURE()``."""
    infos = _mv_infos(metric_views)
    otm = {name for name, info in infos.items() if info.has_one_to_many}
    problems: list[str] = []
    for ex in examples:
        if not ex.sql:
            continue
        refs = {_bq(v) for v in otm if _bq(v) in ex.sql} | {v for v in (ex.from_view, ex.to_view) if v in otm}
        if refs:
            problems.append(f"{ex.relationship}: reads one_to_many metric view(s) {', '.join(sorted(refs))}")
        if "MEASURE(" not in ex.sql.upper():
            problems.append(f"{ex.relationship}: query-time joins read measures with MEASURE()")
    return problems


def to_space_example_sqls(examples: Iterable[JoinExample], metric_views: Any) -> list[dict[str, Any]]:
    """``{question, sql}`` entries for ``geniespace.build_space(example_sqls=...)`` (``apply`` only).

    Raises ``ValueError`` when ``check_query_time_join_sql`` reports a problem.
    """
    exs = list(examples)
    problems = check_query_time_join_sql(exs, metric_views)
    if problems:
        raise ValueError("; ".join(problems))
    return [{"question": ex.question, "sql": ex.sql.splitlines()} for ex in exs if ex.sql and ex.question]


def render_query_time_joins_md(examples: Iterable[JoinExample], domain: str | None = None) -> str:
    """Markdown for ``docs/previews/query_time_joins.md`` (written in every mode)."""
    exs = list(examples)
    title = f"# Query-time joins: {domain}" if domain else "# Query-time joins"
    lines = [
        title,
        "",
        QUERY_TIME_JOIN_NOTE,
        "",
        "Example SQL per relationship of `relationships/<domain>.yml`. In `apply` the examples are added to the "
        "agent's `.geniespace.json` (`example_question_sqls`); the candidate questions are `type:cross_view` "
        "benchmark questions, scored separately.",
        "",
    ]
    if not exs:
        return "\n".join([*lines, "_No relationships._", ""])
    lines += ["| Relationship | From | To | Candidate question | Status |", "|---|---|---|---|---|"]
    lines += [
        f"| {_cell(e.relationship)} | {_cell(e.from_view)} | {_cell(e.to_view)} | {_cell(e.question or '-')} "
        f"| {'example' if e.sql else 'skipped: ' + _cell(e.skipped, limit=200)} |"
        for e in exs
    ]
    for e in exs:
        if not e.sql:
            continue
        lines += [
            "",
            f"## {e.relationship}",
            "",
            f"Candidate benchmark question: {e.question}",
            f"Tags: `type:{CROSS_VIEW_TYPE}`, `view:{e.from_view}`, `view:{e.to_view}`",
            "",
            "```sql",
            e.sql,
            "```",
        ]
    return "\n".join(lines).rstrip() + "\n"


def write_query_time_joins_md(
    project_dir: str | Path, examples: Iterable[JoinExample], domain: str | None = None
) -> Path:
    """Write ``<project_dir>/docs/previews/query_time_joins.md`` (always, also with no relationships)."""
    p = Path(project_dir) / QUERY_TIME_JOINS_PREVIEW
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render_query_time_joins_md(examples, domain), encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# KPI agreement (B28)
# ---------------------------------------------------------------------------

_DASH_MEASURE_RE = re.compile(r"\b" + re.escape(dashboard_mod.DASH_PREFIX) + r"[A-Za-z0-9_]+")


@dataclass
class KpiTile:
    """A KPI widget of the dashboard and the SQL that computes its value."""

    name: str
    dataset: str
    expression: str
    sql: str
    title: str | None = None
    local_measures: list[str] = field(default_factory=list)


@dataclass
class Mismatch:
    """A KPI tile whose value differs from the agent's answer, or that could not be compared."""

    tile: str
    dataset: str
    question_id: str | None = None
    question: str | None = None
    dashboard_value: Any = None
    agent_value: Any = None
    error: str | None = None
    local_measures: list[str] = field(default_factory=list)
    backlog_row: str | None = None


def _load_dashboard(dashboard: Mapping[str, Any] | str | Path) -> Mapping[str, Any]:
    if isinstance(dashboard, Mapping):
        return dashboard
    data = json.loads(Path(dashboard).read_text(encoding="utf-8"))
    if not isinstance(data, Mapping):
        raise ValueError(f"{dashboard}: not a dashboard JSON object")
    return data


def _walk(obj: Any, path: str = "", depth: int = 0) -> Iterable[tuple[str, Any]]:
    """``(dotted key path, value)`` for every node of a JSON-like or SDK object tree (containers included)."""
    if depth > 10:
        return
    as_dict = getattr(obj, "as_dict", None)
    if callable(as_dict) and not isinstance(obj, Mapping):
        try:
            obj = as_dict()
        except Exception:  # noqa: BLE001 - fall back to attributes
            pass
    yield path, obj
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}", depth + 1)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _walk(v, path, depth + 1)
    elif hasattr(obj, "__dict__") and not isinstance(obj, (str, bytes, int, float, bool)):
        for k, v in vars(obj).items():
            yield from _walk(v, f"{path}.{k}", depth + 1)


def _linked_genie_ids(d: Mapping[str, Any]) -> set[str]:
    """String values under a ``genie`` key (at any depth) or a ``spaceId`` key in the dashboard JSON."""
    out: set[str] = set()
    for path, value in _walk(d):
        p = path.lower()
        if isinstance(value, str) and value and ("genie" in p or p.rsplit(".", 1)[-1] in ("spaceid", "space_id")):
            out.add(value)
    return out


def kpi_tiles(dashboard: Mapping[str, Any] | str | Path, params: Mapping[str, str] | None = None) -> list[KpiTile]:
    """KPI tiles (``KPI_WIDGET_TYPES`` widgets) with the SQL of their value.

    The SQL is the tile's value field expression (``encodings.value``, else its first field)
    over the dataset query from ``dashboard.dataset_queries`` (tokens substituted with
    ``params``, parameters at their defaults).
    """
    d = _load_dashboard(dashboard)
    queries = dict(dashboard_mod.dataset_queries(d, params))
    tiles: list[KpiTile] = []
    for page in d.get("pages") or []:
        for item in page.get("layout") or []:
            widget = item.get("widget") or {}
            spec = widget.get("spec") or {}
            if spec.get("widgetType") not in KPI_WIDGET_TYPES:
                continue
            query = ((widget.get("queries") or [{}])[0] or {}).get("query") or {}
            dataset = str(query.get("datasetName") or "")
            fields = {f.get("name"): f.get("expression") for f in query.get("fields") or [] if f.get("expression")}
            value_field = ((spec.get("encodings") or {}).get("value") or {}).get("fieldName")
            expression = fields.get(value_field) or next(iter(fields.values()), None)
            name = str(widget.get("name") or "")
            if not expression or dataset not in queries:
                raise ValueError(f"KPI tile '{name}' has no value expression or an unknown dataset '{dataset}'")
            ds_sql = queries[dataset].strip().rstrip(";")
            tiles.append(
                KpiTile(
                    name=name,
                    dataset=dataset,
                    expression=str(expression),
                    sql=f"SELECT {expression} AS `value` FROM (\n{ds_sql}\n) AS kpi",
                    title=(spec.get("frame") or {}).get("title"),
                    local_measures=sorted(set(_DASH_MEASURE_RE.findall(ds_sql + " " + str(expression)))),
                )
            )
    return tiles


def _backlog_row(backlog_path: str | Path | None, measures: Sequence[str]) -> str | None:
    if not measures:
        return None
    if backlog_path is not None and Path(backlog_path).is_file():
        for n, line in enumerate(Path(backlog_path).read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("|") and any(m in line for m in measures):
                return f"{dashboard_mod.LOCAL_MV_BACKLOG}:{n}"
    return f"{dashboard_mod.LOCAL_MV_BACKLOG} (no row for {', '.join(measures)})"


def kpi_agreement(
    dashboard: Mapping[str, Any] | str | Path,
    agent: str,
    ws: Any,
    *,
    warehouse_id: str,
    questions: Iterable[Question],
    params: Mapping[str, str] | None = None,
    dashboard_genie_space_id: str | None = None,
    backlog_path: str | Path | None = None,
    timeout_s: int = 120,
) -> list[Mismatch]:
    """Mismatches between each KPI tile of the draft dashboard and the agent's answer (B28).

    ``dashboard`` is the draft dev ``.lvdash.json`` (D5) or its parsed JSON; ``agent`` is the
    SDK's own agent space id. The dashboard's auto-created Genie is never asked (D6): ``agent``
    equal to ``dashboard_genie_space_id`` or to a Genie id linked in the dashboard raises
    ``ValueError``. For each tile the tile SQL runs on ``warehouse_id`` and the question tagged
    ``tile:<widget name>`` is asked of ``agent``; the answer matches when a cell of its first row
    equals the tile value (benchmark tolerance). A tile without a question, a failing tile query
    or an unanswered question is a mismatch with ``error`` set. Tiles on local ``dash_``
    measures carry ``local_measures`` and the ``backlog_row`` (``local_mv_backlog.md:<line>``).
    """
    d = _load_dashboard(dashboard)
    if not agent:
        raise ValueError("kpi_agreement needs the SDK agent's space id")
    if agent == dashboard_genie_space_id or agent in _linked_genie_ids(d):
        raise ValueError("kpi_agreement asks the SDK's own agent, never the dashboard's Genie space (D6)")
    by_tile: dict[str, Question] = {}
    for q in questions:
        for t in q.tiles:
            by_tile.setdefault(t, q)
    out: list[Mismatch] = []
    for tile in kpi_tiles(d, params):
        tq = by_tile.get(tile.name)
        m = Mismatch(tile=tile.name, dataset=tile.dataset, local_measures=list(tile.local_measures))
        m.backlog_row = _backlog_row(backlog_path, tile.local_measures)
        if tq is None:
            m.error = f"no benchmark question tagged {TILE_TAG}:{tile.name}"
            out.append(m)
            continue
        m.question_id, m.question = tq.id, tq.question
        try:
            rows = _run_sql(ws, warehouse_id, tile.sql, row_limit=2)[1]
        except Exception as e:  # noqa: BLE001 - recorded on the mismatch
            m.error = f"tile query failed: {type(e).__name__}: {e}"
            out.append(m)
            continue
        m.dashboard_value = rows[0][0] if rows and rows[0] else None
        ask = Question(tq.id, tq.question, expected_answer=m.dashboard_value, tags=list(tq.tags))
        r = _ask(agent, ask, ws, timeout_s, None)
        m.agent_value = r.rows[0][0] if r.rows and r.rows[0] else None
        if m.dashboard_value is None:
            m.error = "tile query returned no value"
        elif r.matches_expected is not True:
            m.error = r.error or (None if r.sql_succeeded else "agent returned no result rows")
        else:
            continue
        out.append(m)
    return out


def kpi_agreement_rate(n_tiles: int, mismatches: Sequence[Mismatch]) -> float | None:
    """Share of tiles that match; the target is ``KPI_AGREEMENT_TARGET``.

    ``None`` when the dashboard has no KPI (counter) tiles: KPI agreement was not tested, which
    is not the same as full agreement.
    """
    if n_tiles <= 0:
        return None
    return max(0.0, (n_tiles - len(mismatches)) / n_tiles)


# ---------------------------------------------------------------------------
# Routing benchmarks (B32 item 9)
# ---------------------------------------------------------------------------


@dataclass
class RoutingResult:
    """A routing question asked of the parent agent: subagents routed and the judged answer."""

    question_id: str
    question: str
    kind: str
    expected: list[str]
    routed: list[str] | None
    result: Result
    split: str | None = None

    @property
    def routing_ok(self) -> bool | None:
        """Routed set equals the expected set; ``None`` when routing was not observable."""
        return None if self.routed is None else set(self.routed) == set(self.expected)

    @property
    def routing_failure(self) -> str | None:
        if self.routed is None:
            return "not_observed"
        if self.routing_ok:
            return None
        if not self.expected:
            return "routed_negative"
        if set(self.expected) - set(self.routed):
            return "missed_subagent"
        return "extra_subagent"

    @property
    def sql_failure(self) -> str | None:
        """``failure_class`` of the answer, only for a correctly routed question."""
        return failure_class(self.result) if self.routing_ok else None


def routed_subagents(msg: Any, subagents: Mapping[str, str]) -> list[str] | None:
    """Subagents (names of ``subagents``: ``{name: space_id}``) that answered a parent's response.

    Looks for a subagent's space id or name in values under any key containing ``agent``, at
    any depth (for example ``subagents[].space_id``). ``None`` when the response has no such
    key (routing not observable); ``[]`` when it has one but names no subagent. The Genie
    API does not document where a response names its subagents; pass ``extract`` to
    ``run_routing`` once it does.
    """
    by_value = {v.casefold(): name for name, v in subagents.items() if v}
    by_value.update({name.casefold(): name for name in subagents})
    observed = False
    found: list[str] = []
    for path, value in _walk(msg):
        if "agent" not in path.lower():
            continue
        observed = True
        if isinstance(value, str) and value.casefold() in by_value:
            name = by_value[value.casefold()]
            if name not in found:
                found.append(name)
    return found if observed else None


def routing_coverage(questions: Iterable[Question], subagents: Iterable[str] | None = None) -> list[str]:
    """Problems with a routing set: a missing kind, non-routing questions or unknown subagents."""
    qs = list(questions)
    problems = [f"{q.id}: not a routing question (no expected_subagents)" for q in qs if not q.is_routing]
    kinds = Counter(q.routing_kind for q in qs if q.is_routing)
    problems += [f"no {k} routing question" for k in ROUTING_KINDS if not kinds.get(k)]
    if subagents is not None:
        known = set(subagents)
        problems += [
            f"{q.id}: unknown subagent '{s}'" for q in qs for s in q.expected_subagents or [] if s not in known
        ]
    return problems


def run_routing(
    space_id: str,
    questions: Iterable[Question],
    ws: Any,
    *,
    subagents: Mapping[str, str],
    mode: str = ROUTING_MODE,
    timeout_s: int = 120,
    warehouse_id: str | None = None,
    max_workers: int = 4,
    extract: Callable[[Any, Mapping[str, str]], list[str] | None] | None = None,
) -> list[RoutingResult]:
    """Ask routing questions of the parent agent ``space_id`` in Agent mode.

    ``subagents`` maps subagent names (as in ``expected_subagents``) to space ids. ``mode``
    other than ``"agent"`` raises ``ValueError`` (Chat mode ignores subagents). Each question
    starts its own conversation; the routed subagents come from ``extract`` (default
    ``routed_subagents``) and the answer is judged like a single question. Non-routing
    questions and unknown subagent names raise ``ValueError``.
    """
    if mode != ROUTING_MODE:
        raise ValueError(f"routing benchmarks run in Agent mode, got mode={mode!r}: Chat mode ignores subagents")
    qs = list(questions)
    problems = [p for p in routing_coverage(qs, subagents) if not p.startswith("no ")]
    if problems:
        raise ValueError("; ".join(problems))
    get_routed = extract or routed_subagents

    def one(q: Question) -> RoutingResult:
        r = Result(question_id=q.id, question=q.question, tags=list(q.tags), split=q.split)
        routed: list[str] | None = None
        start = time.monotonic()
        try:
            msg = _send(space_id, ws, None, q.question, timeout_s)
            _read_message(space_id, ws, msg, r)
            routed = get_routed(msg, subagents)
            _judge(q, r, ws, warehouse_id, timeout_s)
        except Exception as e:  # noqa: BLE001 - recorded on the result; the run continues
            r.error = f"{type(e).__name__}: {e}"
            if _expects(q, warehouse_id):
                r.matches_expected = bool(r.matches_expected)
        r.elapsed_s = round(time.monotonic() - start, 3)
        return RoutingResult(
            question_id=q.id,
            question=q.question,
            kind=q.routing_kind or "negative",
            expected=list(q.expected_subagents or []),
            routed=routed,
            result=r,
            split=q.split,
        )

    if max_workers <= 1 or len(qs) <= 1:
        return [one(q) for q in qs]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(one, qs))


def score_routing(results: Iterable[RoutingResult]) -> dict[str, Any]:
    """The routing category, routing failures apart from SQL failures.

    ``routing``: observed questions routed exactly as expected; ``by_kind``: the same per
    ``ROUTING_KINDS``; ``sql``: judged answers of correctly routed questions;
    ``routing_failures`` / ``sql_failures``: counts per ``ROUTING_FAILURES`` / ``FAILURE_CLASSES``.
    """
    rs = list(results)
    observed = [r for r in rs if r.routing_ok is not None]
    routed_ok = [r for r in observed if r.routing_ok and r.result.matches_expected is not None]
    by_kind = {
        k: _split_block(sum(r.kind == k for r in observed), sum(r.kind == k and r.routing_ok is True for r in observed))
        for k in ROUTING_KINDS
    }
    rf = Counter(r.routing_failure for r in rs if r.routing_failure)
    sf = Counter(r.sql_failure for r in rs if r.sql_failure)
    return {
        "routing": _split_block(len(observed), sum(r.routing_ok is True for r in observed)),
        "by_kind": by_kind,
        "sql": _split_block(len(routed_ok), sum(r.result.matches_expected is True for r in routed_ok)),
        "routing_failures": {k: rf.get(k, 0) for k in ROUTING_FAILURES},
        "sql_failures": {k: sf.get(k, 0) for k in FAILURE_CLASSES},
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m genie_ontology_modeled_knowledge_sdk.benchmark")
    sub = parser.add_subparsers(dest="command", required=True)
    cov = sub.add_parser("coverage", help="check a question set's coverage of the metric views")
    cov.add_argument("questions_dir")
    cov.add_argument("metric_views_dir")
    cov.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    try:
        report = coverage(load_question_set(args.questions_dir), args.metric_views_dir)
    except (OSError, ValueError, yaml.YAMLError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True) if args.json else report.to_text())
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
