"""Checks that hold for every harness under harnesses/, so a new harness gets them without a test of its own."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402

# AWS Quick's tool names and Quick-only parts: none may reach another harness's build.
QUICK_ONLY = re.compile(r"file_read|file_write|run_python|file_rag_search|open_in_session_tab|session tab|"
                        r"html_design|team Space|discovery-team-space|\bQuick:")
HARNESS_PY = '''NAME = "Other"
FORMAT = "agent-skill"
ARCHIVE = "zip"
ROUTING = "Read the module."
TOOLS = {}
REPEATS = ""
REWRITES = %s
'''


class EveryHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.built = {key: build.build(Path(cls.tmp.name) / key / "aidlc-discovery", key) for key in build.TARGETS}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_the_harnesses_are_the_folders(self) -> None:
        folders = sorted(p.parent.name for p in (ROOT / "harnesses").glob("*/harness.py"))
        self.assertEqual(folders, sorted(build.TARGETS))
        self.assertIn("quick", build.TARGETS)  # the default target

    def test_the_build_script_names_no_harness_but_the_default(self) -> None:
        source = (ROOT / "scripts" / "build.py").read_text(encoding="utf-8")
        for key in build.TARGETS:
            if key != "quick":
                with self.subTest(harness=key):
                    self.assertNotIn(key, source)
        self.assertNotRegex(source, r"target\s*[!=]=")

    def test_only_quick_takes_the_skills_as_written(self) -> None:
        self.assertEqual([key for key, h in build.HARNESS.items() if h.rewrites is None], ["quick"])

    def test_every_sentence_has_wording_in_every_other_harness(self) -> None:
        for key, harness in build.HARNESS.items():
            if harness.rewrites is not None:
                with self.subTest(harness=key):
                    self.assertEqual(list(harness.rewrites), list(build.SENTENCES))

    def test_no_quick_tool_or_step_reaches_another_harness(self) -> None:
        for key, skill in self.built.items():
            if build.HARNESS[key].rewrites is None:
                continue
            for path in skill.rglob("*.md"):
                with self.subTest(harness=key, file=str(path.relative_to(skill))):
                    found = QUICK_ONLY.search(path.read_text(encoding="utf-8"))
                    self.assertIsNone(found, found and found.group(0))

    def test_every_source_sentence_is_gone_from_the_build(self) -> None:
        for key, skill in self.built.items():
            for rel, old, new in build.rewrites(key):
                if old not in new:
                    with self.subTest(harness=key, file=rel, text=old[:50]):
                        self.assertNotIn(old, (skill / rel).read_text(encoding="utf-8"))

    def test_the_section_comes_before_the_shared_rules(self) -> None:
        for key, skill in self.built.items():
            section = build.HARNESS[key].section
            if section:
                heading = section.read_text(encoding="utf-8").splitlines()[0]
                text = (skill / "SKILL.md").read_text(encoding="utf-8")
                with self.subTest(harness=key):
                    self.assertTrue(heading.startswith("## Running in "))
                    self.assertLess(text.index(heading), text.index("## Shared rules"))

    def test_the_archive_has_the_harness_extension(self) -> None:
        for key, skill in self.built.items():
            with self.subTest(harness=key):
                archive = build.package(skill, key)
                self.assertEqual(archive.suffix, "." + build.HARNESS[key].archive)
                self.assertIn(f"-{key}-v", archive.name)


class LoadHarnessesTests(unittest.TestCase):
    def folder(self, rewrites: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        (folder / "sentences.py").write_text('SENTENCES = {"a": ("SKILL.md", "one"), "b": ("SKILL.md", "two")}\n', encoding="utf-8")
        (folder / "other").mkdir()
        (folder / "other" / "harness.py").write_text(HARNESS_PY % rewrites, encoding="utf-8")
        return folder

    def test_a_complete_harness_loads(self) -> None:
        sentences, harnesses = build.load_harnesses(self.folder('{"a": "uno", "b": "dos"}'))
        self.assertEqual(list(sentences), ["a", "b"])
        self.assertEqual(harnesses["other"].rewrites, {"a": "uno", "b": "dos"})
        self.assertIsNone(harnesses["other"].section)

    def test_a_sentence_without_wording_stops_the_build(self) -> None:
        with self.assertRaisesRegex(ValueError, r"harnesses/other/harness\.py has no wording for: b"):
            build.load_harnesses(self.folder('{"a": "uno"}'))

    def test_wording_for_a_sentence_that_is_gone_stops_the_build(self) -> None:
        with self.assertRaisesRegex(ValueError, r"not in harnesses/sentences\.py: c"):
            build.load_harnesses(self.folder('{"a": "uno", "b": "dos", "c": "tres"}'))

    def test_a_harness_can_take_the_skills_as_written(self) -> None:
        self.assertIsNone(build.load_harnesses(self.folder("None"))[1]["other"].rewrites)

    def test_an_unknown_format_stops_the_build(self) -> None:
        folder = self.folder("None")
        harness = folder / "other" / "harness.py"
        harness.write_text(harness.read_text(encoding="utf-8").replace("agent-skill", "plugin"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "FORMAT is 'plugin'"):
            build.load_harnesses(folder)


class CliTests(unittest.TestCase):
    def test_all_takes_no_output_folder(self) -> None:
        self.assertEqual(build.main(["--all", "somewhere"]), 2)


if __name__ == "__main__":
    unittest.main()
