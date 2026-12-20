"""Is the status folder git-ignored? (build-2 observation 16, setup check next to backlog item 33.)

Status files under `<build_root>/<status_dir>/` are per run and never committed (README step 5,
`manifest-schema.md`). When no `.gitignore` covers them, every run's files show as untracked and
any `git add -A` commits them. Setup cannot run `git check-ignore` in a workspace Git folder, so
this module applies the `.gitignore` rules itself. Pure functions; the setup notebook reads the
files.

Supported: blank and `#` lines, `!` negation, trailing `/` (directories only), leading or middle
`/` (anchored to the `.gitignore`'s folder), `*`, `?`, `**`, and `[...]` classes. As in Git, a
path is ignored when it or a parent folder is ignored, and the last matching rule wins, with
deeper `.gitignore` files after shallower ones. Not read: `.git/info/exclude` and the global
excludes file, which a workspace Git folder does not use.
"""

import posixpath
import re


def _glob_regex(pattern: str) -> str:
    out, i = [], 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out.append("/.*")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif c == "*":
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "[" and "]" in pattern[i + 1:]:
            j = pattern.index("]", i + 1)
            body = pattern[i + 1:j]
            if body.startswith("!"):
                body = "^" + body[1:]
            out.append(f"[{body}]")
            i = j + 1
        elif c == "\\" and i + 1 < len(pattern):
            out.append(re.escape(pattern[i + 1]))
            i += 2
        else:
            out.append(re.escape(c))
            i += 1
    return "".join(out)


def parse_rules(text: str) -> list[dict]:
    """Rules of one `.gitignore`, in order: {line, negate, dir_only, anchored, regex}."""
    rules = []
    for raw in (text or "").splitlines():
        line = raw.rstrip()
        if not line or line.startswith("#"):
            continue
        pat, negate = line, False
        if pat.startswith("!"):
            pat, negate = pat[1:], True
        elif pat.startswith("\\!") or pat.startswith("\\#"):
            pat = pat[1:]
        dir_only = pat.endswith("/")
        pat = pat.rstrip("/")
        if not pat:
            continue
        anchored = "/" in pat
        pat = pat.lstrip("/")
        rules.append({"line": raw.strip(), "negate": negate, "dir_only": dir_only, "anchored": anchored,
                      "regex": re.compile(_glob_regex(pat) + r"\Z")})
    return rules


def _match(rule: dict, rel: str, is_dir: bool) -> bool:
    if rule["dir_only"] and not is_dir:
        return False
    target = rel if rule["anchored"] else posixpath.basename(rel)
    return bool(rule["regex"].match(target))


def ignore_rule(path: str, gitignores: dict, is_dir: bool = True):
    """The rule that ignores `path`, or None when it is not ignored.

    `path` is relative to the Git folder root ('/'-separated). `gitignores` maps the folder of
    each `.gitignore` (relative to the root, '' for the root) to its text. Returns
    {"gitignore": "<folder>/.gitignore", "line": <rule>, "path": <ignored prefix>}.
    """
    parts = [p for p in posixpath.normpath(path).split("/") if p not in ("", ".")]
    parsed = {d.strip("/"): parse_rules(t) for d, t in (gitignores or {}).items()}
    for k in range(1, len(parts) + 1):
        prefix = "/".join(parts[:k])
        prefix_is_dir = is_dir or k < len(parts)
        verdict = None
        for folder in sorted(parsed, key=lambda d: (d.count("/") + (1 if d else 0), d)):
            if folder and not (prefix == folder or prefix.startswith(folder + "/")):
                continue
            if prefix == folder:
                continue  # a .gitignore never matches its own folder
            rel = prefix[len(folder) + 1:] if folder else prefix
            for rule in parsed[folder]:
                if _match(rule, rel, prefix_is_dir):
                    verdict = None if rule["negate"] else {
                        "gitignore": posixpath.join(folder, ".gitignore") if folder else ".gitignore",
                        "line": rule["line"], "path": prefix}
        if verdict:
            return verdict  # Git does not look inside an ignored folder
    return None


def gitignore_folders(path: str) -> list[str]:
    """Folders (relative to the Git root, '' first) whose `.gitignore` can apply to `path`."""
    parts = [p for p in posixpath.normpath(path).split("/") if p not in ("", ".")]
    return ["/".join(parts[:k]) for k in range(len(parts))]


def status_dir_check(git_root: str, build_root: str, status_dir: str, gitignores: dict) -> dict:
    """Setup's result for the status folder: {ok, path, rule} or {ok: False, path, action}."""
    rel_root = posixpath.relpath(posixpath.normpath(build_root), posixpath.normpath(git_root))
    if rel_root.startswith(".."):
        return {"ok": False, "path": status_dir, "action": f"build_root {build_root} is not inside the Git folder {git_root}"}
    rel = posixpath.normpath(posixpath.join("" if rel_root == "." else rel_root, status_dir or ".build-status"))
    rule = ignore_rule(rel, gitignores, is_dir=True)
    if rule:
        return {"ok": True, "path": rel, "rule": rule}
    where = posixpath.join("" if rel_root == "." else rel_root, ".gitignore")
    return {"ok": False, "path": rel, "action": (
        f"{rel}/ is not git-ignored: status files would show as untracked and `git add -A` would commit "
        f"them. Add a line `{(status_dir or '.build-status').rstrip('/')}/` to {where} (in the Git folder "
        f"{git_root}) and commit it")}
