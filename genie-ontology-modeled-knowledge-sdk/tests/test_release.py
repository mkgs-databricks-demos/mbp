"""release.py (plan build-2/50): wheel content, published skill hashes, version bump, B16 verdict."""

from __future__ import annotations

import io
import json
import shutil
import subprocess
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from genie_ontology_modeled_knowledge_sdk import release
from genie_ontology_modeled_knowledge_sdk import skills_publish as sp

PKG = "genie_ontology_modeled_knowledge_sdk"


# --- fixtures ------------------------------------------------------------------------------


def _src(tmp_path: Path) -> Path:
    src = tmp_path / "src"
    (src / PKG / "schemas").mkdir(parents=True)
    (src / PKG / "__init__.py").write_text("__version__ = '1'\n", encoding="utf-8")
    (src / PKG / "config.py").write_text("X = 1\n", encoding="utf-8")
    (src / PKG / "pages.py").write_text("Y = 2\n", encoding="utf-8")
    (src / PKG / "schemas" / "s.json").write_text("{}\n", encoding="utf-8")
    (src / PKG / "__pycache__").mkdir()
    (src / PKG / "__pycache__" / "config.cpython-311.pyc").write_bytes(b"\x00")
    (src / "x.egg-info").mkdir()
    (src / "x.egg-info" / "PKG-INFO").write_text("meta\n", encoding="utf-8")
    return src


def _wheel(tmp_path: Path, src: Path, *, drop: str = "", change: str = "", add: str = "") -> Path:
    """A wheel built from ``src`` (package files + dist-info), optionally altered."""
    path = tmp_path / "pkg-1-py3-none-any.whl"
    with zipfile.ZipFile(path, "w") as zf:
        for f in sorted((src / PKG).rglob("*")):
            rel = f.relative_to(src).as_posix()
            if f.is_dir() or "__pycache__" in rel or rel == drop:
                continue
            zf.writestr(rel, b"changed = True\n" if rel == change else f.read_bytes())
        if add:
            zf.writestr(add, b"old module\n")
        zf.writestr("pkg-1.dist-info/METADATA", b"Name: pkg\n")
        zf.writestr("pkg-1.dist-info/RECORD", b"")
    return path


def _wheel_at(tmp_path: Path, src: Path, name: str, date_time: tuple) -> Path:
    """The same wheel as ``_wheel`` but with fixed zip entry timestamps (a rebuild is not
    byte-identical to the published wheel: only the zip timestamps differ)."""
    path = tmp_path / name
    with zipfile.ZipFile(path, "w") as zf:
        for f in sorted((src / PKG).rglob("*")):
            rel = f.relative_to(src).as_posix()
            if f.is_dir() or "__pycache__" in rel:
                continue
            zf.writestr(zipfile.ZipInfo(rel, date_time=date_time), f.read_bytes())
        zf.writestr(zipfile.ZipInfo("pkg-1.dist-info/METADATA", date_time=date_time), b"Name: pkg\n")
        zf.writestr(zipfile.ZipInfo("pkg-1.dist-info/RECORD", date_time=date_time), b"")
    return path


class NotFound(Exception):
    pass


class FakeGateway:
    def __init__(self) -> None:
        self.skills: set[str] = set()

    def get_skill(self, name: str):
        if name not in self.skills:
            raise NotFound(name)
        return SimpleNamespace(name=name)

    def create_skill(self, parent: str, skill_id: str, skill):
        self.skills.add(f"skills/{parent.removeprefix('schemas/')}.{skill_id}")

    def finalize_skill(self, name: str):
        assert name in self.skills


class FakeFiles:
    def __init__(self) -> None:
        self.data: dict[str, bytes] = {}

    def upload(self, path: str, contents, overwrite: bool = False):
        self.data[path] = contents.read()

    def list_directory_contents(self, directory_path: str):
        d = directory_path.rstrip("/")
        keys = sorted(k for k in self.data if k.startswith(d + "/"))
        if not keys:
            raise NotFound(d)
        out, seen = [], set()
        for k in keys:
            rest = k[len(d) + 1 :].split("/")
            if len(rest) == 1:
                out.append(SimpleNamespace(path=k, is_directory=False))
            elif rest[0] not in seen:
                seen.add(rest[0])
                out.append(SimpleNamespace(path=f"{d}/{rest[0]}", is_directory=True))
        return iter(out)

    def download(self, file_path: str):
        return SimpleNamespace(contents=io.BytesIO(self.data[file_path]))


@pytest.fixture
def ws():
    return SimpleNamespace(ai_gateway=FakeGateway(), files=FakeFiles())


def _skills(tmp_path: Path) -> Path:
    root = tmp_path / "skills"
    for name in ("ontology-a", "ontology-b"):
        (root / name / "references").mkdir(parents=True)
        (root / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: d\n---\nbody\n", encoding="utf-8")
        (root / name / "references" / "r.md").write_text("ref\n", encoding="utf-8")
    (root / "not-a-skill").mkdir()
    return root


def _targets(skills: Path) -> list[sp.SkillTarget]:
    return [
        sp.SkillTarget(folder=d.name, catalog="cat", schema="sch", skill_id=d.name.replace("-", "_"))
        for d in sorted(skills.iterdir())
        if (d / "SKILL.md").is_file()
    ]


# --- wheel content -------------------------------------------------------------------------


def test_src_manifest_skips_caches_and_egg_info(tmp_path):
    assert sorted(release.src_manifest(_src(tmp_path))) == [
        f"{PKG}/__init__.py",
        f"{PKG}/config.py",
        f"{PKG}/pages.py",
        f"{PKG}/schemas/s.json",
    ]


def test_wheel_manifest_excludes_dist_info(tmp_path):
    src = _src(tmp_path)
    manifest = release.wheel_manifest(_wheel(tmp_path, src))
    assert not any(".dist-info/" in p for p in manifest)
    assert manifest == release.src_manifest(src)


def test_matching_wheel_has_no_differences(tmp_path):
    src = _src(tmp_path)
    assert release.compare_wheel_to_src(_wheel(tmp_path, src), src) == []


def test_rebuilt_wheel_with_different_zip_timestamps_is_already_published(tmp_path):
    """sdk_release immutability: a non-byte-identical rebuild of the same source passes."""
    src = _src(tmp_path)
    published = _wheel_at(tmp_path, src, "published.whl", (2026, 12, 1, 0, 0, 0))
    rebuilt = _wheel_at(tmp_path, src, "rebuilt.whl", (2026, 12, 23, 12, 0, 0))
    assert published.read_bytes() != rebuilt.read_bytes()  # a whole-file hash would fail
    assert release.wheel_content_diff(published, rebuilt) == []


def test_wheel_content_diff_reports_only_in_published_new_and_changed(tmp_path):
    src = _src(tmp_path)
    published = _wheel_at(tmp_path, src, "published.whl", (2026, 12, 1, 0, 0, 0))
    candidate = _wheel(
        tmp_path, src, drop=f"{PKG}/pages.py", change=f"{PKG}/config.py", add=f"{PKG}/removed_module.py"
    )
    assert release.wheel_content_diff(published, candidate) == [
        f"only in published wheel: {PKG}/pages.py",
        f"only in new wheel: {PKG}/removed_module.py",
        f"changed: {PKG}/config.py",
    ]


def test_wheel_from_an_older_tree_reports_changed_missing_and_extra(tmp_path):
    src = _src(tmp_path)
    wheel = _wheel(tmp_path, src, drop=f"{PKG}/pages.py", change=f"{PKG}/config.py", add=f"{PKG}/removed_module.py")
    assert release.compare_wheel_to_src(wheel, src) == [
        f"missing in wheel: {PKG}/pages.py",
        f"extra in wheel: {PKG}/removed_module.py",
        f"changed: {PKG}/config.py",
    ]


def test_cli_compare_wheel_exit_codes(tmp_path, capsys):
    src = _src(tmp_path)
    assert release.main(["compare-wheel", "--wheel", str(_wheel(tmp_path, src)), "--src", str(src)]) == 0
    assert json.loads(capsys.readouterr().out)["differences"] == []
    bad = _wheel(tmp_path, src, change=f"{PKG}/config.py")
    assert release.main(["compare-wheel", "--wheel", str(bad), "--src", str(src)]) == 1
    assert json.loads(capsys.readouterr().out)["differences"] == [f"changed: {PKG}/config.py"]


# --- published skills ----------------------------------------------------------------------


def test_skills_hashes_only_skill_folders(tmp_path):
    hashes = release.skills_hashes(_skills(tmp_path))
    assert sorted(hashes) == ["ontology-a", "ontology-b"]
    assert sorted(hashes["ontology-a"]) == ["SKILL.md", "references/r.md"]


def test_published_skills_match_after_publish(ws, tmp_path):
    skills = _skills(tmp_path)
    sp.publish(ws, skills, _targets(skills), sdk_version="0.2.0")
    assert release.compare_published_skills(ws, "cat.sch", skills) == []
    assert release.compare_published_skills(ws, "cat.sch", skills, sdk_version="0.2.0") == []
    assert release.compare_published_skills(ws, "cat.sch", skills, mapping=_targets(skills)[:1]) == []


def test_changed_skill_md_is_reported(ws, tmp_path):
    skills = _skills(tmp_path)
    sp.publish(ws, skills, _targets(skills))
    md = skills / "ontology-b" / "SKILL.md"
    md.write_text(md.read_text(encoding="utf-8") + "new rule\n", encoding="utf-8")
    assert release.compare_published_skills(ws, "cat.sch", skills) == ["cat.sch.ontology_b: changed: SKILL.md"]


def test_missing_extra_and_unpublished_are_reported(ws, tmp_path):
    skills = _skills(tmp_path)
    sp.publish(ws, skills, _targets(skills)[:1])
    (skills / "ontology-a" / "references" / "new.md").write_text("n\n", encoding="utf-8")
    ws.files.data["/Skills/cat/sch/ontology_a/references/old.md"] = b"o\n"
    assert release.compare_published_skills(ws, "cat.sch", skills) == [
        "cat.sch.ontology_a: missing published file: references/new.md",
        "cat.sch.ontology_a: extra published file: references/old.md",
        "cat.sch.ontology_b: not published",
    ]


def test_version_stamp_is_checked(ws, tmp_path):
    skills = _skills(tmp_path)
    sp.publish(ws, skills, _targets(skills), sdk_version="0.1.2")
    assert release.compare_published_skills(ws, "cat.sch", skills, sdk_version="0.2.0") == [
        "cat.sch.ontology_a: VERSION is '0.1.2', expected '0.2.0'",
        "cat.sch.ontology_b: VERSION is '0.1.2', expected '0.2.0'",
    ]
    del ws.files.data["/Skills/cat/sch/ontology_a/VERSION"]
    problems = release.compare_published_skills(ws, "cat.sch", skills, sdk_version="0.1.2")
    assert problems == ["cat.sch.ontology_a: no VERSION stamp"]


def test_compare_published_skills_needs_a_two_part_schema(ws, tmp_path):
    with pytest.raises(ValueError, match="<catalog>.<schema>"):
        release.compare_published_skills(ws, "sch", _skills(tmp_path))


# --- version bump --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("paths", "old", "new", "expected"),
    [
        (["skills/ontology-tuning/SKILL.md"], "0.1.2", "0.1.2", True),
        (["templates/run/waves.json"], "0.1.2", "0.1.2", True),
        (["src/genie_ontology_modeled_knowledge_sdk/pages.py"], "0.1.2", "0.1.2", True),
        (["skills/ontology-tuning/SKILL.md", "pyproject.toml"], "0.1.2", "0.2.0", False),
        (["docs/usage.md", "tests/test_pages.py", "examples/tpch/README.md"], "0.1.2", "0.1.2", False),
        ([], "0.1.2", "0.1.2", False),
    ],
)
def test_version_bump_needed(paths, old, new, expected):
    assert release.version_bump_needed(paths, old, new) is expected


def test_needs_version_bump_with_a_fake_git():
    pyproject = {"base": '[project]\nversion = "0.1.2"\n', "head": '[project]\nversion = "0.1.2"\n'}
    calls: list[list[str]] = []

    def run(cwd: str, args: list[str]) -> str:
        calls.append(args)
        if args[0] == "diff":
            return "skills/ontology-tuning/SKILL.md\n"
        return pyproject[args[1].split(":", 1)[0]]

    assert release.needs_version_bump("base", "head", run=run) is True
    assert calls[0] == ["diff", "--name-only", "--relative", "base", "head"]
    pyproject["head"] = '[project]\nversion = "0.2.0"\n'
    assert release.needs_version_bump("base", "head", run=run) is False


def _git(cwd: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.email=t@example.com", "-c", "user.name=t", "-c", "commit.gpgsign=false", *args]
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_needs_version_bump_on_a_real_repo_subfolder(tmp_path):
    # The SDK sits in a monorepo subfolder, as in CI.
    repo = tmp_path / "repo"
    sdk = repo / "sdk"
    (sdk / "skills" / "ontology-x").mkdir(parents=True)
    (sdk / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.0"\n', encoding="utf-8")
    (sdk / "skills" / "ontology-x" / "SKILL.md").write_text("v1\n", encoding="utf-8")
    (repo / "other.md").write_text("x\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")

    (sdk / "skills" / "ontology-x" / "SKILL.md").write_text("v2\n", encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "skill change, no bump")
    assert release.needs_version_bump(base, "HEAD", repo_dir=sdk) is True
    assert release.main(["needs-bump", "--base", base, "--repo-dir", str(sdk)]) == 1

    (sdk / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.1"\n', encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "bump")
    assert release.needs_version_bump(base, "HEAD", repo_dir=sdk) is False
    assert release.main(["needs-bump", "--base", base, "--repo-dir", str(sdk)]) == 0

    # A change outside the SDK folder never needs an SDK bump.
    head = _git(repo, "rev-parse", "HEAD")
    (repo / "other.md").write_text("y\n", encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "outside")
    assert release.needs_version_bump(head, "HEAD", repo_dir=sdk) is False


def test_ci_runs_the_version_bump_check():
    import yaml

    workflows = Path(__file__).resolve().parents[1] / "ci" / "github" / "workflows"
    path = workflows / "genie-ontology-modeled-knowledge-sdk-ci.yml"
    if not path.is_file():
        pytest.skip("staged CI workflow not in this copy (moved to <repo root>/.github/workflows/)")
    job = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]["version-bump"]
    assert job["steps"][0]["with"]["fetch-depth"] == 0
    assert any("release needs-bump" in str(s.get("run", "")) for s in job["steps"])


# --- release verdict (B16) -----------------------------------------------------------------


def _verdict(**overrides):
    verdict = {
        "passed": True,
        "disabled": [],
        "waves": [{"wave": "2-0", "result": "pass"}, {"wave": "2-1", "result": "pass"}],
    }
    verdict.update(overrides)
    return verdict


def test_full_passing_verdict_allows_a_release():
    assert release.release_verdict_errors(_verdict(), ["2-0", "2-1"]) == []


def test_verdict_with_a_disabled_wave_refuses_the_release():
    errors = release.release_verdict_errors(_verdict(disabled=["2-0"]), ["2-1"])
    assert errors and "disabled waves: 2-0" in errors[0]


def test_verdict_failures_are_listed():
    verdict = _verdict(passed=False, waves=[{"wave": "2-0", "result": "fail"}])
    assert release.release_verdict_errors(verdict, ["2-0", "2-1"]) == [
        "verdict did not pass",
        "wave 2-0: result 'fail'",
        "wave 2-1: not in the verdict",
    ]


def test_cli_check_verdict(tmp_path, capsys):
    path = tmp_path / "build_verdict.json"
    path.write_text(json.dumps(_verdict(disabled=[{"wave": "2-1"}])), encoding="utf-8")
    assert release.main(["check-verdict", "--verdict", str(path), "--wave", "2-0"]) == 1
    assert "disabled waves: 2-1" in json.loads(capsys.readouterr().out)["errors"][0]
