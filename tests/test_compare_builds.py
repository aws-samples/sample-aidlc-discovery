"""Checks for scripts/compare_builds.py, which proves a build change leaves the output as it was."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import compare_builds  # noqa: E402


def in_git() -> bool:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, check=False).returncode == 0


class CompareTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base, self.head = Path(self.tmp.name) / "base", Path(self.tmp.name) / "head"
        for folder in (self.base, self.head):
            (folder / "modules").mkdir(parents=True)
            (folder / "SKILL.md").write_text("one\ntwo\n", encoding="utf-8")
            (folder / "modules" / "a.md").write_text("same\n", encoding="utf-8")

    def test_identical_folders_report_nothing(self) -> None:
        self.assertEqual(compare_builds.compare(self.base, self.head), [])

    def test_a_changed_file_shows_its_lines(self) -> None:
        (self.head / "SKILL.md").write_text("one\nTWO\n", encoding="utf-8")
        report = compare_builds.compare(self.base, self.head)
        self.assertEqual(report[0], "changed  SKILL.md")
        self.assertIn("    -two", report)
        self.assertIn("    +TWO", report)

    def test_a_one_byte_change_counts(self) -> None:
        (self.head / "modules" / "a.md").write_text("same\n\n", encoding="utf-8")
        self.assertEqual(compare_builds.compare(self.base, self.head)[0], "changed  modules/a.md")

    def test_added_and_removed_files_are_named(self) -> None:
        (self.head / "modules" / "a.md").unlink()
        (self.head / "modules" / "b.md").write_text("new\n", encoding="utf-8")
        self.assertEqual(compare_builds.compare(self.base, self.head), ["removed  modules/a.md", "added    modules/b.md"])

    def test_a_changed_binary_file_is_named_without_lines(self) -> None:
        (self.base / "logo.png").write_bytes(b"\xff\x00")
        (self.head / "logo.png").write_bytes(b"\xff\x01")
        self.assertEqual(compare_builds.compare(self.base, self.head), ["changed  logo.png"])


class ContentChangesTests(unittest.TestCase):
    def test_build_code_and_tests_are_not_content(self) -> None:
        status = ("M\tscripts/build.py\nA\ttests/test_x.py\nM\tTESTING.md\nM\t.github/workflows/tests.yml\n"
                  "M\tharnesses/cowork/harness.py\nA\tharnesses/generic/harness.py\n")
        self.assertEqual(compare_builds.content_changes(status), [])

    def test_skills_sections_and_bundled_files_are_content(self) -> None:
        status = "M\tskills/discovery-handoff/SKILL.md\nM\tharnesses/cowork/section.md\nM\tREADME.md\nM\tscripts/build.py\n"
        self.assertEqual(compare_builds.content_changes(status),
                         ["skills/discovery-handoff/SKILL.md", "harnesses/cowork/section.md", "README.md"])

    def test_a_pure_move_is_not_an_edit_but_a_move_with_changes_is(self) -> None:
        moved = "R100\tskills/a/SKILL.md\tskills/b/SKILL.md\n"
        self.assertEqual(compare_builds.content_changes(moved), [])
        self.assertEqual(compare_builds.content_changes("R087\tskills/a/SKILL.md\tskills/b/SKILL.md\n"),
                         ["skills/a/SKILL.md", "skills/b/SKILL.md"])


@unittest.skipUnless(in_git(), "needs the git history")
class CompareTreesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.work = Path(cls.tmp.name)
        cls.tree = compare_builds.export("HEAD", cls.work / "tree")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_every_target_is_built(self) -> None:
        self.assertIn("quick", compare_builds.targets(self.tree))

    def test_two_builds_of_one_commit_are_identical(self) -> None:
        result = compare_builds.compare_trees(self.tree, self.tree, self.work / "same")
        self.assertEqual(sorted(result), sorted(compare_builds.targets(self.tree)))
        for target, report in result.items():
            self.assertEqual(report, [], f"{target} is not the same on a second build")

    def test_a_change_in_a_skill_is_found_in_every_target(self) -> None:
        changed = compare_builds.export("HEAD", self.work / "changed")
        with (changed / "skills" / "discovery-handoff" / "SKILL.md").open("a", encoding="utf-8") as skill:
            skill.write("\nOne more line.\n")
        result = compare_builds.compare_trees(self.tree, changed, self.work / "differs")
        for target in compare_builds.targets(self.tree):
            changed_files = [line for line in result[target] if not line.startswith("    ")]
            self.assertEqual(len(changed_files), 1, target)
            self.assertTrue(changed_files[0].endswith("modules/discovery-handoff.md"), target)
            self.assertIn("    +One more line.", result[target])

    def test_an_unknown_base_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            compare_builds.export("no-such-ref", self.work / "missing")


if __name__ == "__main__":
    unittest.main()
