"""Jobs API 2.2 paging and reset, against a fake Jobs service that behaves like 2.2.

The fake returns at most 100 elements per paged array and a root next_page_token,
and (like the real service) rejects 2.1 calls for jobs with more than 100 tasks.
"""

import copy
import json

import pytest

import jobs_api

PAGE = 100


class FakeJobs:
    def __init__(self, job_id=42, n_tasks=128, n_clusters=0, n_params=3, settings_extra=None):
        self.job_id = job_id
        self.settings = {
            "name": "build",
            "format": "MULTI_TASK",
            "edit_mode": "EDITABLE",
            "deployment": {"kind": "BUNDLE"},
            "tags": {"purpose": "build-waves"},
            "tasks": [{"task_key": f"t{i:03d}"} for i in range(n_tasks)],
            "job_clusters": [{"job_cluster_key": f"c{i}"} for i in range(n_clusters)],
            "parameters": [{"name": f"p{i}", "default": ""} for i in range(n_params)],
            **(settings_extra or {}),
        }
        self.run = {
            "run_id": 7,
            "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"},
            "tasks": [{"task_key": f"r{i:03d}", "run_id": 1000 + i} for i in range(n_tasks)],
        }
        self.calls = []

    @staticmethod
    def _page(obj: dict, fields, page: int) -> dict:
        out = copy.deepcopy(obj)
        more = False
        for f in fields:
            items = obj.get(f)
            if items is None:
                continue
            out[f] = items[page * PAGE:(page + 1) * PAGE]
            more = more or len(items) > (page + 1) * PAGE
        return out, more

    def do(self, method, path, query=None, body=None):
        self.calls.append((method, path, copy.deepcopy(query), copy.deepcopy(body)))
        if path.startswith("/api/2.1/") and len(self.settings["tasks"]) > PAGE:
            raise RuntimeError("InvalidParameterValue: Resources with more than 100 tasks can only be "
                               "handled by API 2.2 and above.")
        assert path.startswith("/api/2.2/jobs/"), path
        page = int((query or {}).get("page_token", "0").removeprefix("tok") or 0)
        if path.endswith("/jobs/get"):
            assert str(query["job_id"]) == str(self.job_id)
            settings, more = self._page(self.settings, jobs_api.PAGED_JOB_SETTINGS_FIELDS, page)
            resp = {"job_id": self.job_id, "settings": settings}
        elif path.endswith("/jobs/runs/get"):
            resp, more = self._page(self.run, jobs_api.PAGED_RUN_FIELDS, page)
        elif path.endswith("/jobs/reset"):
            assert body["job_id"] == self.job_id
            self.settings = copy.deepcopy(body["new_settings"])
            return {}
        else:
            raise AssertionError(f"unexpected {method} {path}")
        if more:
            resp["next_page_token"] = f"tok{page + 1}"
        return resp


def test_2_1_rejects_big_job():
    """The failure the setup job hit: 2.1 refuses a job with 128 tasks."""
    fake = FakeJobs(n_tasks=128)
    with pytest.raises(RuntimeError, match="more than 100 tasks"):
        fake.do("GET", "/api/2.1/jobs/get", query={"job_id": "42"})


def test_get_job_follows_next_page_token():
    fake = FakeJobs(n_tasks=250, n_clusters=130, n_params=3)
    job = jobs_api.get_job(fake, 42)
    s = job["settings"]
    assert [t["task_key"] for t in s["tasks"]] == [f"t{i:03d}" for i in range(250)]
    assert len(s["job_clusters"]) == 130
    assert len(s["parameters"]) == 3  # not duplicated by later (empty) pages
    assert "next_page_token" not in job
    gets = [c for c in fake.calls if c[1].endswith("/jobs/get")]
    assert [c[2].get("page_token") for c in gets] == [None, "tok1", "tok2"]
    assert all(c[1].startswith("/api/2.2/") for c in fake.calls)


def test_get_job_single_page_makes_one_call():
    fake = FakeJobs(n_tasks=28)
    assert len(jobs_api.get_job_tasks(fake, 42)) == 28
    assert len(fake.calls) == 1


def test_get_run_follows_next_page_token():
    fake = FakeJobs(n_tasks=128)
    run = jobs_api.get_run(fake, 7)
    assert len(run["tasks"]) == 128
    assert run["tasks"][-1]["task_key"] == "r127"


def test_repeated_page_token_raises():
    class Loop:
        def do(self, method, path, query=None, body=None):
            return {"settings": {"tasks": [{"task_key": "a"}]}, "next_page_token": "same"}

    with pytest.raises(RuntimeError, match="repeated"):
        jobs_api.get_job(Loop(), 1)


def test_reset_big_job_keeps_every_task_and_other_settings():
    """Reset a job that already has > 100 tasks (and > 100 job clusters) with a > 100 task graph."""
    fake = FakeJobs(n_tasks=128, n_clusters=120, n_params=2)
    new_tasks = [{"task_key": f"w4-{i}_x{j}"} for i in range(30) for j in range(4)]  # 120 tasks
    params = [{"name": "branch", "default": "b"}]
    sent = jobs_api.reset_job_tasks(fake, 42, new_tasks, parameters=params)

    reset_calls = [c for c in fake.calls if c[1].endswith("/jobs/reset")]
    assert len(reset_calls) == 1 and reset_calls[0][1] == "/api/2.2/jobs/reset"
    body = reset_calls[0][3]
    assert body["job_id"] == 42
    assert len(body["new_settings"]["tasks"]) == 120
    # Settings that were only complete after paging survive the reset.
    assert len(body["new_settings"]["job_clusters"]) == 120
    assert body["new_settings"]["parameters"] == params
    assert body["new_settings"]["tags"] == {"purpose": "build-waves"}
    for k in jobs_api.RESET_DROP_KEYS:
        assert k not in body["new_settings"]
    assert sent == body["new_settings"]

    # Paged read-back returns exactly the new graph.
    assert [t["task_key"] for t in jobs_api.get_job_tasks(fake, 42)] == [t["task_key"] for t in new_tasks]


def test_reset_without_parameters_keeps_existing_parameters():
    fake = FakeJobs(n_tasks=5, n_params=2)
    jobs_api.reset_job_tasks(fake, 42, [{"task_key": "a"}])
    assert [p["name"] for p in fake.settings["parameters"]] == ["p0", "p1"]


def test_reset_max_concurrent_runs_is_only_raised():
    """Session jobs (item 7 / P1): setup raises max_concurrent_runs to the largest wave concurrency,
    never lowers a value set by hand, and leaves it alone when not given."""
    fake = FakeJobs(n_tasks=2, settings_extra={"max_concurrent_runs": 5})
    jobs_api.reset_job_tasks(fake, 42, [{"task_key": "a"}], max_concurrent_runs=20)
    assert fake.settings["max_concurrent_runs"] == 20
    fake.settings["max_concurrent_runs"] = 50
    jobs_api.reset_job_tasks(fake, 42, [{"task_key": "a"}], max_concurrent_runs=20)
    assert fake.settings["max_concurrent_runs"] == 50
    jobs_api.reset_job_tasks(fake, 42, [{"task_key": "a"}])
    assert fake.settings["max_concurrent_runs"] == 50
    assert jobs_api.build_reset_settings({"settings": {}}, [], max_concurrent_runs=3)["max_concurrent_runs"] == 3
    assert "max_concurrent_runs" not in jobs_api.build_reset_settings({"settings": {}}, [])


def test_iter_genie_configuration_ids_includes_for_each_and_late_tasks():
    fake = FakeJobs(n_tasks=0)
    fake.settings["tasks"] = [{"task_key": f"n{i}", "notebook_task": {}} for i in range(110)] + [
        {"task_key": "late_integrate", "genie_task": {"configuration_id": "cfg/integrator"}},
        {"task_key": "late_sessions", "for_each_task": {"task": {"genie_task": {"configuration_id": "cfg/runner"}}}},
    ]
    ids = set(jobs_api.iter_genie_configuration_ids(jobs_api.get_job_tasks(fake, 42)))
    assert ids == {"cfg/integrator", "cfg/runner"}


class FakeRunsList:
    """runs/list like 2.2: at most `limit` runs per page, newest first, a root next_page_token."""

    def __init__(self, n_runs, token_loop=False):
        self.runs = [{"run_id": 1000 - i, "job_id": 42} for i in range(n_runs)]
        self.token_loop = token_loop
        self.calls = []

    def do(self, method, path, query=None, body=None):
        self.calls.append((method, path, dict(query or {})))
        assert method == "GET" and path == "/api/2.2/jobs/runs/list", path
        assert query["job_id"] == "42"
        limit = int(query["limit"])
        assert limit <= 25
        page = int(str(query.get("page_token", "p0")).removeprefix("p"))
        out = {"runs": self.runs[page * limit:(page + 1) * limit]}
        if self.token_loop:
            out["next_page_token"] = "p0"
        elif (page + 1) * limit < len(self.runs):
            out["next_page_token"] = f"p{page + 1}"
        return out


def test_list_runs_follows_every_page():
    fake = FakeRunsList(60)
    runs = jobs_api.list_runs(fake, 42)
    assert [r["run_id"] for r in runs] == [1000 - i for i in range(60)]
    assert [c[2].get("page_token") for c in fake.calls] == [None, "p1", "p2"]
    assert all(c[2]["limit"] == 25 for c in fake.calls)


def test_list_runs_empty_job_and_single_page():
    assert jobs_api.list_runs(FakeRunsList(0), 42) == []
    fake = FakeRunsList(25)
    assert len(jobs_api.list_runs(fake, 42)) == 25 and len(fake.calls) == 1


def test_list_runs_max_runs_stops_early_and_passes_query():
    fake = FakeRunsList(100)
    runs = jobs_api.list_runs(fake, 42, max_runs=30, active_only=False, start_time_from=5)
    assert len(runs) == 30 and len(fake.calls) == 2
    assert fake.calls[0][2]["active_only"] == "false" and fake.calls[0][2]["start_time_from"] == 5


def test_list_runs_repeated_token_raises():
    with pytest.raises(RuntimeError, match="repeated"):
        jobs_api.list_runs(FakeRunsList(10, token_loop=True), 42)


# --- prior_setup_configuration_ids: reuse automations after bundle deploy reset the jobs ---

IDS_NEW = {"runner": "genie_code/tree/2/scheduled_insights/bbb", "integrator": "genie_code/tree/3/scheduled_insights/ccc"}
IDS_OLD = {"runner": "genie_code/tree/1/scheduled_insights/aaa"}


class FakeSetupRuns:
    """runs/list (completed setup runs, newest first), runs/get (one setup task per run) and
    runs/get-output (the setup notebook's exit JSON)."""

    def __init__(self, runs, fail_output=()):
        self.runs = runs  # [(run_id, result_state, configuration_ids or None)]
        self.fail_output = set(fail_output)
        self.calls = []

    def do(self, method, path, query=None, body=None):
        self.calls.append((method, path, dict(query or {})))
        if path.endswith("/runs/list"):
            assert query["completed_only"] == "true"
            return {"runs": [{"run_id": r, "state": {"result_state": s}} for r, s, _ in self.runs]}
        if path.endswith("/runs/get"):
            return {"tasks": [{"task_key": "setup", "run_id": int(query["run_id"]) * 10}]}
        if path.endswith("/runs/get-output"):
            rid = int(query["run_id"]) // 10
            if rid in self.fail_output:
                raise RuntimeError("output expired")
            ids = next(i for r, _, i in self.runs if r == rid)
            return {"notebook_output": {"result": json.dumps({"configuration_ids": ids} if ids is not None else {})}}
        raise AssertionError(path)


def test_prior_setup_ids_newest_successful_run():
    fake = FakeSetupRuns([(3, "FAILED", None), (2, "SUCCESS", IDS_NEW), (1, "SUCCESS", IDS_OLD)])
    assert jobs_api.prior_setup_configuration_ids(fake, 99) == IDS_NEW
    assert fake.calls[0][2]["job_id"] == "99"


def test_prior_setup_ids_skips_unreadable_or_empty_runs():
    fake = FakeSetupRuns([(3, "SUCCESS", None), (2, "SUCCESS", IDS_NEW), (1, "SUCCESS", IDS_OLD)], fail_output={2})
    assert jobs_api.prior_setup_configuration_ids(fake, 99) == IDS_OLD


def test_prior_setup_ids_drops_empty_names():
    fake = FakeSetupRuns([(1, "SUCCESS", {"runner": "", "smoke": None, "integrator": "genie_code/tree/3/scheduled_insights/ccc"})])
    assert jobs_api.prior_setup_configuration_ids(fake, 99) == {"integrator": "genie_code/tree/3/scheduled_insights/ccc"}


def test_prior_setup_ids_none_found():
    assert jobs_api.prior_setup_configuration_ids(FakeSetupRuns([]), 99) == {}
    assert jobs_api.prior_setup_configuration_ids(FakeSetupRuns([(1, "FAILED", IDS_NEW)]), 99) == {}
    assert jobs_api.prior_setup_configuration_ids(FakeSetupRuns([(1, "SUCCESS", IDS_NEW)]), "") == {}


def test_prior_setup_ids_list_error_is_empty():
    class Broken:
        def do(self, *a, **k):
            raise RuntimeError("403")
    assert jobs_api.prior_setup_configuration_ids(Broken(), 99) == {}


def test_setup_notebook_reuses_prior_setup_automations():
    """The setup notebook adds the previous run's automations to the reuse candidates before it
    GETs them, so a redeploy (jobs reset to placeholders) does not create new automations."""
    import pathlib
    nb = json.loads((pathlib.Path(__file__).parents[1] / "src/notebooks/setup_build_waves_job.ipynb").read_text())
    src = next("".join(c["source"]) for c in nb["cells"] if "_job_automation_names = set()" in "".join(c["source"]))
    prior = src.index("jobs_api.prior_setup_configuration_ids(w.api_client, setup_job_id)")
    assert src.index("_job_automation_names = set()") < prior < src.index("_job_automation_names.update(_prior_ids.values())")
    assert prior < src.index("for _name in _job_automation_names - set(_job_automations_by_name):")
