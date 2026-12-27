"""Judge pip check by the dependency tree of the course.

The venv is made with --system-site-packages, so pip check also reports conflicts among Ubuntu apt packages
(for example apt yt-dlp 2024.04 wants websockets>=12 while apt websockets is 10.4).
Such conflicts do not matter for the course: they are warnings. Only conflicts that affect the course are errors.

ERROR: a package inside the dependency tree of the course is broken, or a conflict involves a package in the venv
WARN:  a conflict among apt packages outside the dependency tree, or pip check output that cannot be parsed

    python scripts/check_pip_deps.py requirements-mobile-openarm.txt requirements-lecture.txt

Exit code 0 = passed, 1 = error. doctor.py uses check() too.
"""
import importlib.metadata as md
import re
import subprocess
import sys

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.\-]*")
CONFLICT = re.compile(r"(\S+) \S+ (?:has requirement|requires) ([A-Za-z0-9_.\-]+)")


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def requirement_names(paths):
    names = set()
    for path in paths:
        for line in open(path, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            if line and not line.startswith("-"):
                names.add(norm(NAME.match(line)[0]))
    return names


def closure(roots, dists):
    seen, stack = set(), list(roots)
    while stack:
        name = stack.pop()
        if name in seen or name not in dists:
            continue
        seen.add(name)
        for req in dists[name].requires or []:
            if not re.search(r"extra\s*==", req):
                stack.append(norm(NAME.match(req)[0]))
    return seen


def check(req_files, out=print):
    """Return (errors, warnings) as lists of pip check lines."""
    dists = {}
    for d in md.distributions():
        name = d.metadata["Name"]
        if name:  # skip distributions with broken metadata
            dists.setdefault(norm(name), d)
    used = closure(requirement_names(req_files), dists)

    def in_venv(name):
        d = dists.get(name)
        return d is not None and str(d.locate_file("")).startswith(sys.prefix)

    proc = subprocess.run([sys.executable, "-m", "pip", "check"], capture_output=True, text=True)
    errors, warnings = [], []
    lines = [l for l in proc.stdout.splitlines() if l.strip() and not l.startswith("No broken requirements")]
    if proc.returncode != 0 and not lines:
        # pip check itself failed (no output): nothing can be judged, so it is an error.
        errors.append("pip check failed to run: " + (proc.stderr.strip() or f"exit {proc.returncode}"))
        out("ERROR:", errors[-1])
    for line in lines:
        m = CONFLICT.match(line)
        if not m:
            warnings.append(line)
            out("WARN (pip check output that cannot be parsed):", line)
            continue
        requirer, required = norm(m[1]), norm(m[2])
        if requirer in used or in_venv(requirer) or in_venv(required):
            errors.append(line)
            out("ERROR:", line)
        else:
            warnings.append(line)
            out("WARN (conflict among apt packages outside the dependency tree, ignored):", line)
    return errors, warnings


def main():
    errors, _ = check(sys.argv[1:])
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
