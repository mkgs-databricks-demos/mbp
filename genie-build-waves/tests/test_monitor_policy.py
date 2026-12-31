"""monitor_policy (C9, L300-01): validation messages, defaults, switches."""

from monitor_policy import V1_KINDS, effective_policy, summary_lines, validate_monitor_policy


def _m(policy, **extra):
    return {"authorization_policy": {"monitor_policy": policy}, **extra}


def test_absent_policy_is_level4():
    assert validate_monitor_policy({}) == ([], [])
    assert effective_policy({}) is None
    assert summary_lines({}) == ["monitor_policy: none (level 5 off; level 4 behaviour)"]


def test_unknown_keys_and_kinds():
    e, _ = validate_monitor_policy(_m({"foo": 1, "kinds": {"bar": {}, "default_after_hours": {}}}))
    assert "monitor_policy: unknown key foo" in e
    assert "monitor_policy.kinds: unknown kind bar" in e
    assert "monitor_policy.kinds: default_after_hours not available in v1" in e


def test_per_build_caps_and_gate():
    e, _ = validate_monitor_policy(_m({"kinds": {"choose_restart_point": {"per_build": 11, "gate": {"option_agreement": 2}}}}))
    assert "monitor_policy.kinds.choose_restart_point.per_build: must be 0-10" in e
    assert "monitor_policy.kinds.choose_restart_point.gate.option_agreement: must be 0-1" in e
    e, _ = validate_monitor_policy(_m({"spike_budget": 11, "classifier_confidence": 0.3}))
    assert "monitor_policy.spike_budget: must be 0-10" in e and "monitor_policy.classifier_confidence: must be 0.5-1.0" in e


def test_named_job_protected_and_required():
    m = _m({"kinds": {"run_named_job": {"jobs": ["prod: nightly"]}}},
           protected_resources=[{"type": "job", "name_pattern": "prod:*", "reason": "prod"}])
    e, _ = validate_monitor_policy(m)
    assert "monitor_policy.kinds.run_named_job.jobs: prod: nightly matches protected job prod:*" in e
    e, _ = validate_monitor_policy(_m({"kinds": {"run_named_job": {}}}))
    assert any(x.startswith("monitor_policy.kinds.run_named_job.jobs: required") for x in e)


def test_second_build_is_not_the_monitored_instance():
    m = _m({"kinds": {"second_build": {"instances": ["-mc4"]}}})
    e, _ = validate_monitor_policy(m, instance_suffix="-mc4")
    assert "monitor_policy.kinds.second_build.instances: -mc4 is the monitored instance" in e
    assert validate_monitor_policy(m, instance_suffix="-prod")[0] == []


def test_listed_paths_never_cover_plans_or_manifest():
    for g in ("docs/plans/**", "**", "waves.json"):
        e, _ = validate_monitor_policy(_m({"kinds": {"listed_path_fix": {"paths": [g]}}}))
        assert f"monitor_policy.kinds.listed_path_fix.paths: {g} covers plans or manifest" in e, g
    assert validate_monitor_policy(_m({"kinds": {"listed_path_fix": {"paths": ["src/**/*.py"]}}}))[0] == []


def test_live_runs_as_shadow_in_this_build():
    m = _m({"level5_mode": "live", "kinds": {"choose_restart_point": {"mode": "live"}}})
    e, w = validate_monitor_policy(m)
    assert e == [] and "monitor_policy.kinds.choose_restart_point: live not built: runs as shadow" in w
    eff = effective_policy(m)
    assert eff["kinds"]["choose_restart_point"]["mode"] == "shadow"
    assert eff["kinds"]["choose_restart_point"]["configured_mode"] == "live"


def test_master_switch_warning_and_defaults():
    m = _m({"kinds": {"choose_restart_point": {"mode": "live"}, "clear_owner_stop": {}}})
    _, w = validate_monitor_policy(m)
    assert "monitor_policy.level5_mode is shadow: 1 live kinds run as shadow" in w
    assert "monitor_policy.kinds.clear_owner_stop: no wave has preconditions, so this kind always escalates" in w
    eff = effective_policy(m)
    assert eff["kinds"]["clear_owner_stop"]["per_build"] == V1_KINDS["clear_owner_stop"]
    assert eff["kinds"]["clear_owner_stop"]["gate"]["min_decisions"] == 5
    assert eff["classifier_confidence"] == 0.8 and eff["level5_mode"] == "shadow"


def test_validate_manifest_includes_policy():
    from waves_manifest import validate_manifest
    errors, _ = validate_manifest({"branch": "f", "waves": [], **_m({"kinds": {"nope": {}}})})
    assert "monitor_policy.kinds: unknown kind nope" in errors
