"""Tests for the pipeline-run kit template (templates/run/).

Renders the ``{{...}}`` tokens with sample values, then checks the manifest with
genie-build-waves' ``validate_manifest`` and a few structural rules of its own.

genie-build-waves is looked up in ``$GENIE_BUILD_WAVES_DIR`` first, then as a
``genie-build-waves`` folder next to the SDK root or any of its parents. When it
cannot be found, only the validate_manifest test is skipped (with a reason).
"""

from __future__ import annotations

import importlib
import json
import os
import re
import sys
from pathlib import Path

import pytest

SDK_ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = SDK_ROOT / "templates" / "run"
SAMPLE_VALUES = {
    "project_name": "sample_project",
    "domain_name": "sample_domain",
    "bundle_target": "dev",
    "branch": "genie-build-sample_project",
    "sdk_version": "0.1.0",
}
TOKEN_RE = re.compile(r"\{\{\s*(\w+)\s*\}\}")
KIT_FILES = ["waves.json", "INDEX.md", "PROJECT_MEMORY.md", "README.md"]
GIT_WRITE_RE = re.compile(r"\bgit\s+(checkout|commit|push|merge|rebase|reset|stash|switch|pull)\b", re.IGNORECASE)
# Workspace-specific identifiers that must never appear in the kit.
WORKSPACE_ID_RES = [
    re.compile(r"https?://[\w.-]*(cloud\.databricks\.com|azuredatabricks\.net|gcp\.databricks\.com)"),
    re.compile(r"/Workspace/Users/"),
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    re.compile(r"\b[0-9a-f]{16}\b"),  # warehouse-id shaped hex
]


def render(text: str, values: dict[str, str] = SAMPLE_VALUES) -> str:
    return TOKEN_RE.sub(lambda m: values.get(m.group(1), m.group(0)), text)


def plan_paths() -> list[Path]:
    return sorted((RUN_DIR / "plans").glob("*.md"))


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads(render((RUN_DIR / "waves.json").read_text()))


def _find_build_waves() -> Path | None:
    env = os.environ.get("GENIE_BUILD_WAVES_DIR")
    candidates = [Path(env)] if env else []
    candidates += [p / "genie-build-waves" for p in [SDK_ROOT, *SDK_ROOT.parents]]
    for c in candidates:
        if (c / "src" / "notebooks" / "waves_manifest.py").is_file():
            return c
    return None


def test_template_files_exist():
    for name in KIT_FILES:
        assert (RUN_DIR / name).is_file(), name
    assert plan_paths(), "templates/run/plans/ has no plans"


def test_only_known_tokens_and_all_rendered():
    files = [RUN_DIR / n for n in KIT_FILES] + plan_paths()
    for f in files:
        text = f.read_text()
        unknown = set(TOKEN_RE.findall(text)) - set(SAMPLE_VALUES)
        assert not unknown, f"{f.name}: unknown tokens {sorted(unknown)}"
        assert "{{" not in render(text), f"{f.name}: token left after render"


def _waves_manifest_module():
    gbw = _find_build_waves()
    if gbw is None:
        pytest.skip("genie-build-waves not found (set GENIE_BUILD_WAVES_DIR or place it next to the SDK)")
    sys.path.insert(0, str(gbw / "src" / "notebooks"))
    try:
        return importlib.import_module("waves_manifest"), importlib.import_module("authorizations")
    finally:
        sys.path.pop(0)


def test_validate_manifest_zero_errors(manifest):
    wm, auth = _waves_manifest_module()
    errors, warnings = wm.validate_manifest(manifest)
    assert errors == [], errors
    assert warnings == [], warnings
    a_errors, a_warnings = auth.validate_authorizations(manifest)
    assert a_errors == [] and a_warnings == [], (a_errors, a_warnings)
    n = wm.job_task_count(manifest)
    print("job_task_count:", n)
    assert n < 1000


def _structural_problems(m: dict) -> list[str]:
    """Run-kit rules beyond validate_manifest (build-1 R3). Empty = ok."""
    problems = []
    br = m.get("branch")
    if not isinstance(br, str) or not br.strip() or br.strip() in ("main", "master"):
        problems.append("top-level branch missing or main/master")
    pol = (m.get("authorization_policy") or {}).get("monitor_may_authorize") or []
    if {(e.get("action"), e.get("scope")) for e in pol} < {
        (a, "owned_assets") for a in ("jobs.run_now", "bundle.deploy", "volume.write", "workspace.write")
    }:
        problems.append("authorization_policy.monitor_may_authorize incomplete")
    sessions = [(w, s) for w in m.get("waves") or [] for s in w.get("sessions") or []]
    for _w, s in sessions:
        auths = s.get("authorizations") or []
        sid = s.get("session_id")
        if s.get("allow_deploy"):
            deploy = [a["target"] for a in auths if a.get("action") == "bundle.deploy"]
            if not any(t.startswith("bundle:ontology-") for t in deploy):
                problems.append(f"session {sid}: allow_deploy without bundle.deploy naming a project bundle")
            if "setup_project.deploy_guard" not in (s.get("scope") or ""):
                problems.append(f"session {sid}: allow_deploy without the setup_project.deploy_guard step (B7)")
        targets = [a.get("target") for a in auths]
        if any(t not in (s.get("owned_assets") or []) for t in targets):
            problems.append(f"session {sid}: authorization target not in owned_assets")
        if "register_metric_views" in (s.get("scope") or "") and not any(
            a.get("action") == "jobs.run_now" for a in auths
        ):
            problems.append(f"session {sid}: runs register_metric_views without jobs.run_now")
    pages = [s for _, s in sessions if s.get("plan_file") == "plans/07_uc_pages.md"]
    pages_waves = [w for w, s in sessions if s in pages]
    if not pages or not any(
        "pages_domain_id" in p.get("title", "") for w in pages_waves for p in w.get("manual_prereqs") or []
    ):
        problems.append("Pages wave has no pages_domain_id manual_prereqs")
    iters = [w for w in m.get("waves") or [] if "Tuning Iteration" in w.get("name", "")]
    mandatory = [w for w in iters if "mandatory" in w["name"]]
    if len(mandatory) < 3:
        problems.append("fewer than 3 mandatory tuning iteration waves")
    if not iters or "asymptote" not in (iters[-1].get("required_checks") or []):
        problems.append("last tuning iteration wave has no asymptote required check")
    return problems


def test_run_kit_structure(manifest):
    assert _structural_problems(manifest) == []


@pytest.mark.parametrize("breakage", ["no_branch", "deploy_without_bundle_deploy", "deploy_without_guard"])
def test_broken_copy_fails(manifest, breakage):
    import copy

    broken = copy.deepcopy(manifest)
    if breakage == "no_branch":
        del broken["branch"]
    else:
        s = next(s for w in broken["waves"] for s in w["sessions"] if s.get("allow_deploy"))
        if breakage == "deploy_without_bundle_deploy":
            s["authorizations"] = [a for a in s["authorizations"] if a["action"] != "bundle.deploy"]
        else:
            s["scope"] = s["scope"].replace("setup_project.deploy_guard", "a pre-deploy check")
    assert _structural_problems(broken), breakage


# Wave ids before build 2, in run order. Ids are append-only (build-2 B17-B29 wave mapping):
# new waves take a letter suffix (4b) or an id after 14, and existing ids never change.
BUILD_1_WAVE_IDS = [str(i) for i in range(15)]


def test_wave_ids_append_only(manifest):
    ids = [w["wave_id"] for w in manifest["waves"]]
    assert [i for i in ids if i in BUILD_1_WAVE_IDS] == BUILD_1_WAVE_IDS
    assert ids[-2:] == ["15", "16"]
    assert ids.index("4b") == ids.index("4") + 1
    for new in set(ids) - set(BUILD_1_WAVE_IDS):
        assert re.fullmatch(r"\d+[a-z]?", new) and (new[-1].isalpha() or int(new) > 14), new


def test_build2_sessions_wired(manifest):
    where = {s["session_id"]: (w["wave_id"], s["plan_file"]) for w in manifest["waves"] for s in w["sessions"]}
    assert where["07b"] == ("4", "plans/07b_wikis.md")
    assert where["08b"] == ("4", "plans/08b_dashboard_curation.md")
    # 08c reads session 08's agent plans, so it runs in the wave after 4 (a same-wave depends_on warns).
    assert where["08c"] == ("4b", "plans/08c_router_curation.md")
    assert where["19"] == ("15", "plans/19_preview_recommendations.md")
    # D16: the cross-domain router comes after the domain agents deploy (wave 5).
    assert where["20"] == ("16", "plans/20_cross_domain_router.md")
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    assert by_id["4"]["concurrency"] == 4
    agents = next(s for s in by_id["5"]["sessions"] if s["session_id"] == "09")
    assert {"08", "08b", "08c"} <= set(agents["depends_on"])


def test_build2_gate_checks(manifest):
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    expected = {
        "2": {"mv_dry_run"},
        "3": {"relationships"},
        "4": {"pages_data_usage", "dashboard_file"},
        "4b": {"router_plan"},
        "5": {"dashboard_probe", "subagent_grants"},
        "6": {"routing_benchmark", "kpi_agreement"},
        "14": {"kpi_agreement"},
        "15": {"preview_report"},
        "16": {"router_plan", "subagent_grants"},
    }
    for wid in ["8", "9", "10", "11", "12", "13"]:
        expected[wid] = {"benchmark_frozen"}
    for wid, checks in expected.items():
        wave = by_id[wid]
        assert checks <= set(wave.get("required_checks", [])), wid
        for c in checks:
            assert any(f"check '{c}'" in g for g in wave["gate"]), (wid, c)
    # B39 owner request point: the first tuning wave lists the benchmark review.
    assert any(p["session_id"] == "P-benchmark-review" for p in by_id["8"].get("manual_prereqs", []))


def test_preview_sessions_gated_on_mode(manifest):
    """Per-feature sessions resolve their mode first; off ends the session with a note (no-op pass)."""
    scopes = {s["session_id"]: s["scope"] for w in manifest["waves"] for s in w["sessions"]}
    for sid in ["06", "07", "07b", "08b", "08c", "19", "20"]:
        assert "off" in scopes[sid], sid


def test_deploying_plans_name_deploy_guard(manifest):
    """Gate check run_kit_plans: every plan a deploying session runs names the B7 guard."""
    plans = {s["plan_file"] for w in manifest["waves"] for s in w["sessions"] if s.get("allow_deploy")}
    assert plans
    for p in sorted(plans):
        assert "setup_project.deploy_guard" in (RUN_DIR / p).read_text(), p


def test_tuning_and_report_waves(manifest):
    names = [w["name"] for w in manifest["waves"]]
    assert any(n.startswith("Benchmark Authoring") for n in names)
    assert any(n.startswith("Benchmark Baseline") for n in names)
    assert sum("conditional" in n for n in names) == 3
    last_tuning = max(i for i, n in enumerate(names) if "Tuning Iteration" in n)
    assert names[last_tuning + 1 :] == [
        "Independent Report Simulation",
        "Preview Recommendations",
        "Cross-domain Router",
    ]
    checks = {c for w in manifest["waves"] for c in w.get("required_checks", [])}
    assert {"benchmark_coverage", "asymptote", "report_simulation", "preview_report"} <= checks


def test_asymptote_gate_has_owner_acceptance_path(manifest):
    """An exhausted tuning curve can be accepted by the owner through a committed file, not a status note.

    P1-6 bakehouse run 409860738864401: the owner accepted the curve, but the wave 13 gate recomputes
    benchmark.asymptote and had no accept path, so the build could not reach wave 14.
    """
    wave = next(w for w in manifest["waves"] if "asymptote" in w.get("required_checks", []))
    line = next(g for g in wave["gate"] if "check 'asymptote'" in g)
    assert "docs/tuning/owner_acceptance.md" in line
    plan = (RUN_DIR / "plans" / "12_tuning_iteration.md").read_text()
    assert "docs/tuning/owner_acceptance.md" in plan and "never writes that file" in plan


def test_coverage_is_a_tuning_target(manifest):
    """Build 2 observations 33 and 35: coverage gaps are listed at wave 6 and closed during tuning.

    A frozen benchmark copied from another child cannot cover renamed or added fields at wave 6, and
    tuning adds fields of its own, so wave 6 lists gaps, tuning closes them under one rule, and the
    last tuning wave requires them closed.
    """
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    cov = next(g for g in by_id["6"]["gate"] if "check 'benchmark_coverage'" in g)
    assert "docs/tuning/coverage_gaps.md" in cov and "not a wave 6 blocker" in cov
    s10c = next(s for s in by_id["6"]["sessions"] if s["session_id"] == "10c")
    assert "docs/tuning/coverage_gaps.md" in s10c["owned_paths"]
    last = next(w for w in manifest["waves"] if "asymptote" in w.get("required_checks", []))
    assert "coverage_closed" in last["required_checks"]
    assert any("check 'coverage_closed'" in g for g in last["gate"])
    for wid in ["8", "9", "10", "11", "12", "13"]:
        frozen = next(g for g in by_id[wid]["gate"] if "check 'benchmark_frozen'" in g)
        assert "tuning split of docs/tuning/splits.json" in frozen, wid
        assert "none in iteration 6" in frozen, wid
    for wid in ["11", "12", "13"]:
        it = next(g for g in by_id[wid]["gate"] if f"check 'iteration_0{int(wid) - 7}'" in g)
        assert "coverage_gaps.md lists no gaps" in it, wid
    plan12 = (RUN_DIR / "plans" / "12_tuning_iteration.md").read_text()
    for needle in [
        "Coverage rule",
        "tuning split of `docs/tuning/splits.json`",
        "none in iteration 6",
        "Identifier dimensions",
        "separately",
    ]:
        assert needle in plan12, needle
    plan10 = (RUN_DIR / "plans" / "10_benchmark_authoring.md").read_text()
    assert "tags are not frozen edits" in plan10 and "never adds questions at a new version" in plan10


_BARE_SKIP_RE = re.compile(r"\bskip (without|when|in off|with a note)\b|\bskip note\b")


def test_not_triggered_required_checks_report_pass(manifest):
    """Build 2 observation 31: the gate accepts only 'pass' for a required check, so a check whose
    condition is not triggered reports pass with detail 'not triggered: <reason>', never 'skip'."""
    for w in manifest["waves"]:
        for g in w["gate"]:
            if not any(f"check '{c}'" in g for c in w.get("required_checks", [])):
                continue
            if _BARE_SKIP_RE.search(g):
                assert "report result 'pass' with detail 'not triggered" in g, (w["wave_id"], g[:120])
                assert "never 'skipped'" in g, (w["wave_id"], g[:120])


def test_deploy_freshness_accepts_no_op(manifest):
    """Build 2 observation 32: a no-op deploy of unchanged resources is fresh when this run's
    bundle plan lists them unchanged; the probes still run in this run."""
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    fresh = [g for g in by_id["5"]["gate"] if "deployed after this build run started" in g]
    assert len(fresh) == 1
    dash = next(g for g in by_id["5"]["gate"] if "check 'dashboard_probe'" in g)
    for line in [*fresh, dash]:
        assert "unchanged in this run's bundle plan" in line, line[:120]
        assert "in this run" in line
    plan09 = (RUN_DIR / "plans" / "09_agent_deployment.md").read_text()
    assert plan09.count("fresh: unchanged in this run's bundle plan") == 2


def _plan_owned_paths(text: str) -> list[str]:
    start = text.find("## Owned Paths")
    if start < 0:
        return []
    section = text[start + len("## Owned Paths") :]
    end = section.find("\n## ")
    section = section if end < 0 else section[:end]
    return [p for p in re.findall(r"`([^`]+)`", section) if " " not in p and not p.startswith("#")]


def _covered(path: str, patterns: list[str]) -> bool:
    import fnmatch

    for pat in patterns:
        if path == pat or fnmatch.fnmatch(path, pat):
            return True
        if pat.endswith("/**") and path.startswith(pat[:-2]):
            return True
    return False


def test_plan_owned_paths_are_in_manifest(manifest):
    """Build 2 observation 28: every path a plan lists under Owned Paths is owned in waves.json by a
    session that runs that plan (an unowned path is an ownership violation at the gate)."""
    owned: dict[str, list[str]] = {}
    for w in manifest["waves"]:
        for s in w["sessions"]:
            owned.setdefault(s["plan_file"], []).extend(s.get("owned_paths", []))
    missing = []
    for plan_file, patterns in owned.items():
        for path in _plan_owned_paths((RUN_DIR / plan_file).read_text()):
            if not _covered(path, patterns):
                missing.append(f"{plan_file}: {path}")
    assert missing == []


def test_dashboard_wiring_is_owned(manifest):
    """Build 2 observations 15, 30 and 36: session 08b owns resource AND included sync exclude;
    the wave 4 gate and deployment plan check both, with no owner sync prerequisite."""
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    s08 = next(s for s in by_id["4"]["sessions"] if s["session_id"] == "08")
    s08b = next(s for s in by_id["4"]["sessions"] if s["session_id"] == "08b")
    assert "ontology-genie-agents/resources/dashboards.yml" in s08b["owned_paths"]
    assert not any(_covered("ontology-genie-agents/resources/dashboards.yml", [p]) for p in s08["owned_paths"])
    assert "dashboard.bundle_resource" in s08b["scope"]
    dash = next(g for g in by_id["4"]["gate"] if "check 'dashboard_file'" in g)
    assert "resources/dashboards.yml" in dash and "bundle_resource" in dash
    assert "dashboard.SYNC_EXCLUDE" in s08b["scope"]
    assert "../**/*.lvdash.json" in s08b["scope"]
    assert "dashboard.SYNC_EXCLUDE" in dash and "merged sync.exclude" in dash
    assert not any(p["session_id"] == "P-dashboard-sync" for p in by_id["5"].get("manual_prereqs", []))
    plan08b = (RUN_DIR / "plans" / "08b_dashboard_curation.md").read_text()
    assert "dashboard.bundle_resource" in plan08b and "dashboard.SYNC_EXCLUDE" in plan08b
    assert "../**/*.lvdash.json" in plan08b and "no active sync mapping" in plan08b
    plan09 = (RUN_DIR / "plans" / "09_agent_deployment.md").read_text()
    assert "Dashboard wiring check" in plan09 and "merged `sync.exclude`" in plan09
    assert "After rendering (task 1)" in plan09
    assert "P-dashboard-sync" not in json.dumps(manifest) + plan08b + plan09


def test_metric_view_deploys_share_relationship_args(manifest):
    """Build 2 observation 29: every deploy of ontology-metric-views takes
    setup_project.metric_views_deploy_args, and no plan types the variable itself."""
    for f in plan_paths():
        assert "--var enable_mv_relationships" not in f.read_text(), f.name
    for name in ["06_metric_view_registration.md", "12_tuning_iteration.md"]:
        assert "setup_project.metric_views_deploy_args('.')" in (RUN_DIR / "plans" / name).read_text(), name
    s06 = next(s for w in manifest["waves"] for s in w["sessions"] if s["session_id"] == "06")
    assert "metric_views_deploy_args" in s06["scope"]


def test_registration_wave_has_wheel_prereq(manifest):
    reg = next(w for w in manifest["waves"] if w["name"] == "Metric View Registration")
    assert any(p["session_id"] == "P-wheel" and "0.1.0" in p["title"] for p in reg["manual_prereqs"])


def test_no_vendored_paths_in_kit():
    # Gate check run_kit_no_vendored_paths: the vendored copy is only mentioned for vendor=True.
    for f in [RUN_DIR / n for n in KIT_FILES] + plan_paths():
        for line in f.read_text().splitlines():
            assert "PYTHONPATH=" not in line, f"{f.name}: {line}"
            assert "sys.path" not in line, f"{f.name}: {line}"
            if "_vendored" in line:
                assert "vendor=True" in line, f"{f.name}: {line}"


def test_every_plan_file_exists(manifest):
    # plans_dir is docs/plans in the project; scaffold copies templates/run/* there.
    assert manifest["plans_dir"] == "docs/plans"
    for wave in manifest["waves"]:
        for s in wave["sessions"]:
            assert (RUN_DIR / s["plan_file"]).is_file(), s["plan_file"]


def test_every_plan_is_referenced(manifest):
    referenced = {s["plan_file"] for w in manifest["waves"] for s in w["sessions"]}
    on_disk = {f"plans/{p.name}" for p in plan_paths()}
    assert on_disk == referenced


def _prefix(glob: str) -> str:
    """Literal prefix of a glob (up to the first wildcard)."""
    return re.split(r"[*?\[]", glob, maxsplit=1)[0]


def _overlap(a: str, b: str) -> bool:
    pa, pb = _prefix(a), _prefix(b)
    return pa.startswith(pb) or pb.startswith(pa)


def test_owned_paths_disjoint_within_each_wave(manifest):
    for wave in manifest["waves"]:
        owned = [(s["session_id"], g) for s in wave["sessions"] for g in s.get("owned_paths", [])]
        for i, (sa, ga) in enumerate(owned):
            for sb, gb in owned[i + 1 :]:
                if sa != sb:
                    assert not _overlap(ga, gb), f"wave {wave['wave_id']}: {sa} {ga} overlaps {sb} {gb}"


def test_edit_sessions_have_owned_paths(manifest):
    for wave in manifest["waves"]:
        for s in wave["sessions"]:
            if s.get("mode", "edit") in ("edit", "converge"):
                assert s.get("owned_paths"), s["session_id"]


def test_discovery_wave_is_parallel(manifest):
    disc = [w for w in manifest["waves"] if {"02", "03", "04"} <= {s["session_id"] for s in w["sessions"]}]
    assert len(disc) == 1, "research, context and EDA must share one wave"


def test_single_deployer_per_wave(manifest):
    for wave in manifest["waves"]:
        deployers = [s for s in wave["sessions"] if s.get("allow_deploy") or s.get("mode") == "converge"]
        if deployers:
            assert len(wave["sessions"]) == 1, wave["wave_id"]


def test_required_checks_and_bundle_validation(manifest):
    by_id = {w["wave_id"]: w for w in manifest["waves"]}
    checks = {c for w in manifest["waves"] for c in w.get("required_checks", [])}
    assert {"registration_job", "mv_smoke", "resolved_target", "agent_probe", "baseline_results"} <= checks
    assert {"relationships", "dashboard_file", "dashboard_probe", "subagent_grants", "router_plan"} <= checks
    assert {"routing_benchmark", "kpi_agreement", "preview_report", "mv_dry_run", "pages_data_usage"} <= checks
    # The agents bundle has no agents/*.geniespace.json until wave 4 (session 08), so it
    # cannot render or validate in waves 2-3 (bakehouse child build, run 531733719859424).
    for wid in ["2", "3"]:
        roots = {vb["root"] for vb in by_id[wid].get("validate_bundles", [])}
        assert roots == {"ontology-metric-views"}, wid
    for wid in ["4", "4b", "5", "7", "8", "9", "10", "11", "12", "13", "16"]:
        roots = {vb["root"] for vb in by_id[wid].get("validate_bundles", [])}
        assert roots == {"ontology-metric-views", "ontology-genie-agents"}, wid


def test_agents_bundle_validated_only_after_agent_files_exist(manifest):
    """No wave before the one whose sessions write agents/*.geniespace.json may validate the agents bundle."""
    first_writer = None
    for i, w in enumerate(manifest["waves"]):
        if any("ontology-genie-agents/agents/" in p for s in w.get("sessions", []) for p in s.get("owned_paths", [])):
            first_writer = i
            break
    assert first_writer is not None
    for w in manifest["waves"][:first_writer]:
        roots = {vb["root"] for vb in w.get("validate_bundles", [])}
        assert "ontology-genie-agents" not in roots, w["wave_id"]


def test_context_files(manifest):
    assert manifest["context_files"] == ["sdk_config.json", "PROJECT_MEMORY.md", "docs/inputs_report.md"]
    assert manifest["workflow"]["mode"] == "hybrid"


def test_no_git_write_commands_in_kit():
    for f in [RUN_DIR / n for n in KIT_FILES] + plan_paths():
        m = GIT_WRITE_RE.search(f.read_text())
        assert m is None, f"{f.name}: contains '{m.group(0)}'"


def test_no_workspace_identifiers_in_kit():
    for f in [RUN_DIR / n for n in KIT_FILES] + plan_paths():
        text = f.read_text()
        for rx in WORKSPACE_ID_RES:
            m = rx.search(text)
            assert m is None, f"{f.name}: workspace-specific value '{m.group(0)}'"


def test_plans_have_planner_sections():
    sections = ["## Scope", "## Context", "## Tasks", "## Acceptance Criteria", "## Owned Paths", "## Dependencies"]
    for p in plan_paths():
        text = p.read_text()
        for sec in sections:
            assert sec in text, f"{p.name}: missing {sec}"


def _scaffold(tmp_path, cfg, **kw):
    from genie_ontology_modeled_knowledge_sdk.scaffold import scaffold_project

    target = tmp_path / "proj"
    scaffold_project(cfg, target, SDK_ROOT, **kw)
    return target, json.loads((target / "docs" / "plans" / "waves.json").read_text())


def test_scaffold_renders_branch_and_sdk_version(tmp_path, tpch_config):
    from genie_ontology_modeled_knowledge_sdk.scaffold import _sdk_version

    target, m = _scaffold(tmp_path, tpch_config, branch="genie-build-tpch")
    assert m["branch"] == "genie-build-tpch"
    text = (target / "docs" / "plans" / "waves.json").read_text()
    assert "{{" not in text and _sdk_version(SDK_ROOT) in text
    assert json.loads((target / "sdk_config.json").read_text())["sdk_distribution"] == "wheel"
    assert _structural_problems(m) == []


def test_scaffolded_kit_validates(tmp_path, tpch_config):
    _, m = _scaffold(tmp_path, tpch_config)
    wm, auth = _waves_manifest_module()
    assert wm.validate_manifest(m) == ([], [])
    assert auth.validate_authorizations(m) == ([], [])


def test_scaffold_vendor_drops_wheel_prereq(tmp_path, tpch_config):
    target, m = _scaffold(tmp_path, tpch_config, vendor=True)
    prereqs = [p for w in m["waves"] for p in w.get("manual_prereqs") or []]
    assert not any(p["session_id"] == "P-wheel" for p in prereqs)
    assert any("pages_domain_id" in p["title"] for p in prereqs)
    assert json.loads((target / "sdk_config.json").read_text())["sdk_distribution"] == "vendored"


@pytest.mark.parametrize("branch", ["main", "master"])
def test_scaffold_rejects_main_branch(tmp_path, tpch_config, branch):
    from genie_ontology_modeled_knowledge_sdk.scaffold import scaffold_project

    with pytest.raises(ValueError):
        scaffold_project(tpch_config, tmp_path / "p", SDK_ROOT, branch=branch)


def test_config_run_kit_keys(tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_from_dict, validate_config

    d = {**tpch_config, "pages_domain_id": "dom-1", "pages_status": "DRAFT", "sdk_distribution": "wheel"}
    assert validate_config(d) == []
    assert config_from_dict(d).to_dict()["pages_domain_id"] == "dom-1"
    assert validate_config({**tpch_config, "pages_status": "LIVE"})
    assert validate_config({**tpch_config, "sdk_distribution": "pip"})
