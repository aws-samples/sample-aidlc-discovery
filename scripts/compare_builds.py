"""Check that a change to the build leaves every build's output as it was.

Builds every target twice, from a base commit and from the working tree, and compares the
two outputs byte for byte. Use it when you change scripts/build.py or how the harnesses are
organized, and the skills each build produces must not change.

Usage: python3 scripts/compare_builds.py [--base REF] [--allow-content-changes]   REF defaults to origin/main

Exit code 0 when every build is identical, 1 when one differs, 2 when the base cannot be read.
With --allow-content-changes, as CI runs it, a difference is reported but passes when the change
edits the content the builds are made from (is_content below): then the output is meant to change.
A file that only moved, with the same bytes, does not count as edited.
Both builds are release builds, so the development stamp does not count as a difference.
The packaged archives are not compared: a zip holds the time it was written.
"""

from __future__ import annotations

import difflib
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIFF_LINES = 40
# What the builds are made from, apart from the build code. A change here is meant to change the output.
# A harness's section.md is content too. Its harness.py is not: it is checked like build code, so
# rewording a harness on purpose needs the pull request's `output-change` label (see tests.yml).
CONTENT = ("skills/", "README.md", "LICENSE", "plugin.json", "mcps.json", "tasks.json")


def is_content(path: str) -> bool:
    return path.startswith(CONTENT) or (path.startswith("harnesses/") and path.endswith(".md"))


def export(ref: str, into: Path) -> Path:
    """The repository at a commit, in a folder of its own. The working tree is not touched."""
    archive = subprocess.run(["git", "archive", "--format=tar", ref], cwd=ROOT, capture_output=True, check=False)
    if archive.returncode != 0:
        raise ValueError(f"cannot read {ref!r}: {archive.stderr.decode().strip()}")
    into.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        try:
            tar.extractall(into, filter="data")
        except TypeError:  # Python before 3.12 has no filter
            tar.extractall(into)
    return into


def targets(tree: Path) -> list[str]:
    """The build targets a tree knows, asked from its own build.py."""
    code = "import build; print(' '.join(build.TARGETS))"
    result = subprocess.run([sys.executable, "-c", code], cwd=tree / "scripts", capture_output=True, text=True, check=True)
    return result.stdout.split()


def build_all(tree: Path, out: Path) -> dict[str, Path]:
    """A release build of every target of a tree, each in out/<target>/aidlc-discovery."""
    built = {}
    for target in targets(tree):
        folder = out / target / "aidlc-discovery"
        subprocess.run([sys.executable, str(tree / "scripts" / "build.py"), "--target", target, str(folder), "--release"],
                       capture_output=True, text=True, check=True)
        built[target] = folder
    return built


def files(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def compare(base: Path, head: Path) -> list[str]:
    """One line per file that differs between two built folders, with the changed lines of a text file."""
    before, after = files(base), files(head)
    report = []
    for name in sorted(before.keys() | after.keys()):
        if name not in after:
            report.append(f"removed  {name}")
        elif name not in before:
            report.append(f"added    {name}")
        elif before[name] != after[name]:
            report.append(f"changed  {name}")
            try:
                old, new = before[name].decode("utf-8").splitlines(), after[name].decode("utf-8").splitlines()
            except UnicodeDecodeError:
                continue
            lines = list(difflib.unified_diff(old, new, "base", "working tree", lineterm="", n=0))[2:]
            report += [f"    {line}" for line in lines[:DIFF_LINES]]
            if len(lines) > DIFF_LINES:
                report.append(f"    ... {len(lines) - DIFF_LINES} more lines")
    return report


def compare_trees(base_tree: Path, head_tree: Path, work: Path) -> dict[str, list[str]]:
    """The report for every target. A target only one tree has is reported, not compared."""
    base, head = build_all(base_tree, work / "base-out"), build_all(head_tree, work / "head-out")
    result = {}
    for target in sorted(base.keys() | head.keys()):
        if target not in head:
            result[target] = ["removed  the whole target"]
        elif target not in base:
            result[target] = ["new target: nothing to compare with"]
        else:
            result[target] = compare(base[target], head[target])
    return result


def content_changes(name_status: str) -> list[str]:
    """The content files a change edits, from `git diff --name-status -M100%`. A pure move is not an edit."""
    edited = []
    for line in name_status.splitlines():
        status, *paths = line.split("\t")
        if status == "R100":
            continue
        edited += [p for p in paths if is_content(p)]
    return edited


def edited_content(ref: str) -> list[str]:
    diff = subprocess.run(["git", "diff", "--name-status", "-M100%", ref], cwd=ROOT, capture_output=True, text=True, check=True)
    return content_changes(diff.stdout)


def main(argv: list[str]) -> int:
    ref, allow = "origin/main", "--allow-content-changes" in argv
    argv = [a for a in argv if a != "--allow-content-changes"]
    if argv[:1] == ["--base"] and len(argv) == 2:
        ref = argv[1]
    elif argv:
        print("Usage: " + __doc__.split("Usage: ")[1].splitlines()[0], file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        try:
            base_tree = export(ref, work / "base")
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        result = compare_trees(base_tree, ROOT, work)
    differs = False
    for target, report in result.items():
        new = report[:1] == ["new target: nothing to compare with"]
        differs = differs or (bool(report) and not new)
        print(f"{target}: {'identical' if not report else report[0] if new else 'differs'}")
        if report and not new:
            print("\n".join(f"  {line}" for line in report))
    print(f"Compared the working tree with {ref}.")
    if not differs:
        return 0
    edited = edited_content(ref) if allow else []
    if edited:
        print(f"The output differs, and this change edits the content the builds are made from ({len(edited)} "
              f"file{'s' if len(edited) > 1 else ''}, for example {edited[0]}). Check that the differences are the ones you meant.")
        return 0
    if allow:
        print("The output differs, but this change edits no skill, section, or bundled file. "
              "A change to the build code or to a harness.py must leave every build as it was.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
