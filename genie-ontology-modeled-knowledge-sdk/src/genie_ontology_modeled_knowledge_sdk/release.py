"""Release checks for the SDK wheel and the published skills (build-2 B1, B14, B16).

Public API:

* ``wheel_manifest(wheel_path) -> dict[str, str]`` - ``{archive path: sha256}`` for every file
  in the wheel except its ``*.dist-info/`` metadata
* ``src_manifest(src_dir) -> dict[str, str]`` - the same map for a source tree (``src/``)
* ``compare_wheel_to_src(wheel_path, src_dir) -> list[str]`` - ``missing in wheel``, ``extra in
  wheel`` and ``changed`` files; an empty list means the wheel matches ``src/``
* ``wheel_entry_manifest(wheel_path) -> dict[str, str]`` - the same map for every wheel entry,
  ``*.dist-info/`` included
* ``wheel_content_diff(published_wheel, candidate_wheel) -> list[str]`` - content differences
  between two wheels (entry names and per-entry sha256); the ``sdk_release`` immutability check:
  identical contents count as already published, byte differences alone (zip timestamps) are
  ignored
* ``skills_hashes(skills_dir) -> dict[str, dict[str, str]]`` - ``{skill folder: {file: sha256}}``
* ``compare_published_skills(client, schema, skills_dir, ...) -> list[str]`` - every published
  skill in ``<catalog>.<schema>`` against ``skills/<folder>/`` (missing skill, missing, changed
  or extra file, and the ``VERSION`` stamp when ``sdk_version`` is given)
* ``version_bump_needed(changed_paths, old_version, new_version) -> bool`` - the pure rule
* ``needs_version_bump(base_ref, head_ref, version_files) -> bool`` - the rule on ``git diff``
  between two refs: true when ``src/``, ``skills/`` or ``templates/`` changed and no version
  file's version did (B14: skills and templates are released content like ``src/``)
* ``release_verdict_errors(verdict, required_waves) -> list[str]`` - the B16 rule on a
  genie-build-waves ``build_verdict.json``: passed, every required wave ``pass``, none disabled

CLI: ``python -m genie_ontology_modeled_knowledge_sdk.release compare-wheel | needs-bump |
check-verdict`` (exit 1 on any difference). Only ``compare_published_skills`` calls the
workspace, through an injected ``WorkspaceClient`` so tests pass a fake.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tomllib
import zipfile
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any

from genie_ontology_modeled_knowledge_sdk import skills_publish as sp

__all__ = [
    "RELEASED_DIRS",
    "DEFAULT_VERSION_FILES",
    "wheel_manifest",
    "src_manifest",
    "compare_wheel_to_src",
    "wheel_entry_manifest",
    "wheel_content_diff",
    "skills_hashes",
    "compare_published_skills",
    "version_bump_needed",
    "needs_version_bump",
    "release_verdict_errors",
]

# Folders (relative to the SDK root) whose changes ship to consumers and need a new version.
RELEASED_DIRS = ("src/", "skills/", "templates/")
DEFAULT_VERSION_FILES = ("pyproject.toml",)
_SKIP_DIRS = {"__pycache__", ".ipynb_checkpoints", ".mypy_cache", ".pytest_cache"}
_SKIP_FILES = {".DS_Store"}
_SKIP_SUFFIXES = (".pyc", ".pyo")

GitRunner = Callable[[str, list[str]], str]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _diff(
    expected: Mapping[str, str], actual: Mapping[str, str], missing: str, extra: str, prefix: str = ""
) -> list[str]:
    out = [f"{prefix}{missing}: {p}" for p in sorted(set(expected) - set(actual))]
    out += [f"{prefix}{extra}: {p}" for p in sorted(set(actual) - set(expected))]
    out += [f"{prefix}changed: {p}" for p in sorted(set(expected) & set(actual)) if expected[p] != actual[p]]
    return out


# --- wheel content (B1 item 2) -------------------------------------------------------------


def wheel_manifest(wheel_path: str | Path) -> dict[str, str]:
    """``{archive path: sha256}`` of the wheel's package files (``*.dist-info/`` excluded)."""
    out: dict[str, str] = {}
    with zipfile.ZipFile(wheel_path) as zf:
        for info in zf.infolist():
            if info.is_dir() or info.filename.split("/", 1)[0].endswith(".dist-info"):
                continue
            out[info.filename] = _sha256(zf.read(info))
    return out


def src_manifest(src_dir: str | Path) -> dict[str, str]:
    """``{path relative to src_dir: sha256}``, skipping caches, bytecode and ``*.egg-info``."""
    root = Path(src_dir)
    out: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS and not d.endswith(".egg-info"))
        for name in sorted(filenames):
            if name in _SKIP_FILES or name.endswith(_SKIP_SUFFIXES):
                continue
            path = Path(dirpath) / name
            out[path.relative_to(root).as_posix()] = _sha256(path.read_bytes())
    return out


def compare_wheel_to_src(wheel_path: str | Path, src_dir: str | Path) -> list[str]:
    """Differences between the wheel and ``src_dir`` (empty when every file matches)."""
    return _diff(src_manifest(src_dir), wheel_manifest(wheel_path), "missing in wheel", "extra in wheel")


def wheel_entry_manifest(wheel_path: str | Path) -> dict[str, str]:
    """``{archive path: sha256}`` of every wheel entry (``*.dist-info/`` included, no directories)."""
    out: dict[str, str] = {}
    with zipfile.ZipFile(wheel_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            out[info.filename] = _sha256(zf.read(info))
    return out


def wheel_content_diff(published_wheel: str | Path, candidate_wheel: str | Path) -> list[str]:
    """Content differences between two wheels (empty when every entry matches).

    The immutability check of ``sdk_release``: a rebuild is not byte-identical to the published
    wheel (zip entry timestamps differ even with a fixed ``SOURCE_DATE_EPOCH`` when the
    published wheel predates that fix), so the check compares entry names and per-entry sha256
    instead of the whole-file hash. Identical contents count as already published; any content
    difference still fails the run. ``published_wheel`` is the release copy in the volume's
    ``releases/<version>/``, ``candidate_wheel`` the wheel the deploy uploaded to ``.internal/``.
    """
    return _diff(
        wheel_entry_manifest(published_wheel),
        wheel_entry_manifest(candidate_wheel),
        "only in published wheel",
        "only in new wheel",
    )


# --- published skills (B1 item 3, B14) -----------------------------------------------------


def skills_hashes(skills_dir: str | Path) -> dict[str, dict[str, str]]:
    """``{skill folder: {file: sha256}}`` for every folder of ``skills_dir`` with a ``SKILL.md``.

    Hashes the UTF-8 text the publisher uploads (``skills_publish.read_skill_files``).
    """
    root = Path(skills_dir)
    return {
        d.name: {rel: _sha256(text.encode("utf-8")) for rel, text in sp.read_skill_files(d).items()}
        for d in sorted(root.iterdir())
        if d.is_dir() and (d / "SKILL.md").is_file()
    }


def compare_published_skills(
    client: Any,
    schema: str,
    skills_dir: str | Path,
    *,
    mapping: Iterable[sp.SkillTarget] | None = None,
    sdk_version: str | None = None,
) -> list[str]:
    """Differences between the skills published in ``schema`` (``<catalog>.<schema>``) and ``skills_dir``.

    ``mapping`` (from ``skills_publish.load_mapping``) names the skills to check; without it every
    local skill folder is checked under the id ``<folder with - replaced by _>``. The ``VERSION``
    stamp written by ``skills_publish.publish`` is not a repo file: it is excluded from the file
    comparison and, when ``sdk_version`` is given, must equal it. Published files that the repo no
    longer has are reported as ``extra published file`` (the publisher leaves them in place).
    """
    catalog, _, sch = schema.partition(".")
    if not catalog or not sch or "." in sch:
        raise ValueError(f"schema must be '<catalog>.<schema>', got {schema!r}")
    local = skills_hashes(skills_dir)
    targets = (
        list(mapping)
        if mapping is not None
        else [sp.SkillTarget(folder=f, catalog=catalog, schema=sch, skill_id=f.replace("-", "_")) for f in local]
    )
    problems: list[str] = []
    for t in targets:
        files = local.get(t.folder)
        if files is None:
            problems.append(f"{t.fqn}: no local skill folder {t.folder}")
            continue
        remote = sp.published_files(client, t)
        if remote is None:
            problems.append(f"{t.fqn}: not published")
            continue
        stamp = remote.pop(sp.VERSION_FILE, None)
        remote_hashes = {rel: _sha256(text.encode("utf-8")) for rel, text in remote.items()}
        problems += _diff(files, remote_hashes, "missing published file", "extra published file", f"{t.fqn}: ")
        if sdk_version is not None:
            if stamp is None:
                problems.append(f"{t.fqn}: no {sp.VERSION_FILE} stamp")
            elif stamp.strip() != sdk_version:
                problems.append(f"{t.fqn}: {sp.VERSION_FILE} is {stamp.strip()!r}, expected {sdk_version!r}")
    return problems


# --- version bump (B14) --------------------------------------------------------------------


def version_bump_needed(changed_paths: Iterable[str], old_version: Any, new_version: Any) -> bool:
    """True when a released folder (``src/``, ``skills/``, ``templates/``) changed but the version did not."""
    touched = any(p.replace("\\", "/").startswith(RELEASED_DIRS) for p in changed_paths)
    return touched and old_version == new_version


def _git(repo_dir: str, args: list[str]) -> str:
    return subprocess.run(["git", *args], cwd=repo_dir, capture_output=True, text=True, check=True).stdout


def _version_at(git: GitRunner, repo_dir: str, ref: str, path: str) -> str | None:
    """Version in ``path`` at ``ref`` (``[project] version`` for TOML, else the stripped text)."""
    try:
        text = git(repo_dir, ["show", f"{ref}:./{path}"])
    except subprocess.CalledProcessError:
        return None  # file absent at that ref
    if path.endswith(".toml"):
        return str(tomllib.loads(text).get("project", {}).get("version") or "") or None
    return text.strip() or None


def needs_version_bump(
    base_ref: str,
    head_ref: str,
    version_files: Iterable[str] = DEFAULT_VERSION_FILES,
    *,
    repo_dir: str | Path = ".",
    run: GitRunner | None = None,
) -> bool:
    """Apply ``version_bump_needed`` to ``git diff base_ref head_ref`` inside ``repo_dir``.

    ``repo_dir`` is the SDK root (paths are taken relative to it, so it can sit in a monorepo).
    ``version_files`` are relative to it too; any of them changing its version counts as a bump.
    ``run`` replaces the git call in tests.
    """
    git = run or _git
    cwd = str(repo_dir)
    changed = git(cwd, ["diff", "--name-only", "--relative", base_ref, head_ref]).splitlines()
    files = list(version_files)
    old = tuple(_version_at(git, cwd, base_ref, f) for f in files)
    new = tuple(_version_at(git, cwd, head_ref, f) for f in files)
    return version_bump_needed(changed, old, new)


# --- release verdict (B16) -----------------------------------------------------------------


def _wave_id(entry: Any) -> str:
    return str(entry.get("wave") or entry.get("wave_id") or "") if isinstance(entry, Mapping) else str(entry)


def release_verdict_errors(verdict: Mapping[str, Any], required_waves: Iterable[str]) -> list[str]:
    """Why ``verdict`` (a ``build_verdict.json``) cannot back a release; empty when it can.

    B16: one verification run on the release commit must evaluate every wave. The verdict must
    have ``passed`` true, no ``disabled`` waves, and ``result`` ``pass`` for each required wave.
    """
    errors: list[str] = []
    if verdict.get("passed") is not True:
        errors.append("verdict did not pass")
    disabled = [_wave_id(w) for w in verdict.get("disabled") or []]
    if disabled:
        errors.append(f"disabled waves: {', '.join(disabled)} (a release needs one run that checks every wave)")
    results = {_wave_id(w): str(w.get("result", "")) for w in verdict.get("waves") or [] if isinstance(w, Mapping)}
    for wave in required_waves:
        result = results.get(wave)
        if result is None:
            errors.append(f"wave {wave}: not in the verdict")
        elif result != "pass":
            errors.append(f"wave {wave}: result {result!r}")
    return errors


# --- CLI -----------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="SDK release checks (exit 1 on any difference).")
    sub = p.add_subparsers(dest="cmd", required=True)
    cw = sub.add_parser("compare-wheel", help="compare a built wheel with src/")
    cw.add_argument("--wheel", required=True)
    cw.add_argument("--src", default="src")
    nb = sub.add_parser("needs-bump", help="fail when src/, skills/ or templates/ changed without a version bump")
    nb.add_argument("--base", required=True, help="base ref, e.g. the merge base with the target branch")
    nb.add_argument("--head", default="HEAD")
    nb.add_argument("--version-file", action="append", dest="version_files", help="default: pyproject.toml")
    nb.add_argument("--repo-dir", default=".", help="SDK root (default: current directory)")
    cv = sub.add_parser("check-verdict", help="B16 rule on a build_verdict.json")
    cv.add_argument("--verdict", required=True)
    cv.add_argument("--wave", action="append", dest="waves", default=[], help="required wave id (repeat)")
    a = p.parse_args(argv)

    if a.cmd == "compare-wheel":
        problems = compare_wheel_to_src(a.wheel, a.src)
        print(json.dumps({"wheel": str(a.wheel), "differences": problems}, indent=2))
        return 1 if problems else 0
    if a.cmd == "needs-bump":
        files = a.version_files or list(DEFAULT_VERSION_FILES)
        needed = needs_version_bump(a.base, a.head, files, repo_dir=a.repo_dir)
        print(json.dumps({"base": a.base, "head": a.head, "version_files": files, "needs_version_bump": needed}))
        if needed:
            print(
                "src/, skills/ or templates/ changed without a version bump: bump [project] version in "
                "pyproject.toml and add a CHANGELOG.md entry",
                file=sys.stderr,
            )
        return 1 if needed else 0
    verdict = json.loads(Path(a.verdict).read_text(encoding="utf-8"))
    errors = release_verdict_errors(verdict, a.waves)
    print(json.dumps({"verdict": str(a.verdict), "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
