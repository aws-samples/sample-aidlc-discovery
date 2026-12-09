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
SLOTS = {"a": [("SKILL.md", "one")], "b": [("SKILL.md", "two")]}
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

    def test_every_slot_has_wording_in_every_other_harness(self) -> None:
        self.assertTrue(build.SLOTS)
        for key, harness in build.HARNESS.items():
            if harness.rewrites is not None:
                with self.subTest(harness=key):
                    self.assertEqual(sorted(harness.rewrites), sorted(build.SLOTS))

    def test_no_marker_reaches_a_build(self) -> None:
        for key, skill in self.built.items():
            for path in skill.rglob("*"):
                if path.is_file() and path.suffix in (".md", ".json", ".html"):
                    with self.subTest(harness=key, file=str(path.relative_to(skill))):
                        found = build.MARKER.search(path.read_text(encoding="utf-8"))
                        self.assertIsNone(found, found and found.group(0))

    def test_the_markers_are_only_in_markdown(self) -> None:
        # The build resolves markers in Markdown files only.
        for path in (ROOT / "skills").rglob("*"):
            if path.is_file() and path.suffix != ".md":
                with self.subTest(file=str(path.relative_to(ROOT))):
                    self.assertIsNone(build.MARKER.search(path.read_text(encoding="utf-8", errors="replace")))

    def test_only_blocks_name_a_harness(self) -> None:
        for path in (ROOT / "skills").rglob("*.md"):
            for match in build.ONLY.finditer(path.read_text(encoding="utf-8")):
                for key in match.group(1).split(","):
                    with self.subTest(file=str(path.relative_to(ROOT)), harness=key):
                        self.assertIn(key, build.TARGETS)

    def test_the_wording_is_in_the_build_and_the_source_wording_is_not(self) -> None:
        for key, skill in self.built.items():
            wording = build.HARNESS[key].rewrites
            if wording is None:
                continue
            text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(skill.rglob("*.md")))
            for slot, places in build.SLOTS.items():
                with self.subTest(harness=key, slot=slot):
                    if len(wording[slot]) > 20:
                        self.assertIn(wording[slot], text)
                    for _, source in places:
                        if source not in wording[slot]:
                            self.assertNotIn(source, text)

    def test_quick_keeps_the_wording_in_the_skills(self) -> None:
        text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(self.built["quick"].rglob("*.md")))
        for slot, places in build.SLOTS.items():
            for _, source in places:
                with self.subTest(slot=slot):
                    self.assertIn(source, text)
        self.assertIn(", or an AWS Quick Space name", text)  # an only:quick part

    def test_no_quick_tool_or_step_reaches_another_harness(self) -> None:
        for key, skill in self.built.items():
            if build.HARNESS[key].rewrites is None:
                continue
            for path in skill.rglob("*.md"):
                with self.subTest(harness=key, file=str(path.relative_to(skill))):
                    found = QUICK_ONLY.search(path.read_text(encoding="utf-8"))
                    self.assertIsNone(found, found and found.group(0))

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
        (folder / "other").mkdir()
        (folder / "other" / "harness.py").write_text(HARNESS_PY % rewrites, encoding="utf-8")
        return folder

    def test_a_complete_harness_loads(self) -> None:
        harnesses = build.load_harnesses(self.folder('{"a": "uno", "b": "dos"}'), SLOTS)
        self.assertEqual(harnesses["other"].rewrites, {"a": "uno", "b": "dos"})
        self.assertIsNone(harnesses["other"].section)

    def test_a_slot_without_wording_stops_the_build(self) -> None:
        with self.assertRaisesRegex(ValueError, r"harnesses/other/harness\.py has no wording for: b"):
            build.load_harnesses(self.folder('{"a": "uno"}'), SLOTS)

    def test_wording_for_a_slot_that_is_gone_stops_the_build(self) -> None:
        with self.assertRaisesRegex(ValueError, r"a slot that is not in skills/: c"):
            build.load_harnesses(self.folder('{"a": "uno", "b": "dos", "c": "tres"}'), SLOTS)

    def test_a_harness_can_take_the_skills_as_written(self) -> None:
        self.assertIsNone(build.load_harnesses(self.folder("None"), SLOTS)["other"].rewrites)

    def test_an_unknown_format_stops_the_build(self) -> None:
        folder = self.folder("None")
        harness = folder / "other" / "harness.py"
        harness.write_text(harness.read_text(encoding="utf-8").replace("agent-skill", "plugin"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "FORMAT is 'plugin'"):
            build.load_harnesses(folder, SLOTS)


class MarkerTests(unittest.TestCase):
    QUICK = build.Harness("quick", "AWS Quick", "quick-plugin", "zip", "", {}, "", None, None)
    OTHER = build.Harness("other", "Other", "agent-skill", "zip", "", {}, "", {"a": "uno", "b": ""}, None)
    TEXT = "Save it<!--only:quick--> in a Space<!--/only-->. <!--slot:a-->Open it.<!--/slot--><!--slot:b--> Twice.<!--/slot-->"

    def test_the_source_harness_keeps_the_text_and_loses_the_markers(self) -> None:
        self.assertEqual(build.resolve(self.TEXT, self.QUICK), "Save it in a Space. Open it. Twice.")

    def test_another_harness_gets_its_wording_and_loses_the_only_part(self) -> None:
        self.assertEqual(build.resolve(self.TEXT, self.OTHER), "Save it. uno")

    def test_only_takes_a_list_of_harnesses(self) -> None:
        text = "a<!--only:quick,other--> b<!--/only--><!--only:cowork--> c<!--/only-->"
        self.assertEqual(build.resolve(text, self.OTHER), "a b")

    def test_a_marker_can_span_lines(self) -> None:
        self.assertEqual(build.resolve("<!--only:quick-->one\n<!--/only-->two\n", self.OTHER), "two\n")

    def test_other_comments_are_left_alone(self) -> None:
        text = "<!-- ===== EDIT BELOW ===== -->\n<!--\nnotes\n-->"
        self.assertEqual(build.resolve(text, self.OTHER), text)

    def test_a_marker_without_its_pair_stops_the_build(self) -> None:
        for text in ("<!--slot:a-->Open it.", "Open it.<!--/only-->", "<!--slot:a--><!--slot:b-->x<!--/slot--><!--/slot-->"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "marker without its pair"):
                build.resolve(text, self.OTHER, "SKILL.md")

    def test_the_slots_are_read_from_the_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "x").mkdir()
            (Path(tmp) / "x" / "SKILL.md").write_text(self.TEXT, encoding="utf-8")
            self.assertEqual(build.source_slots(Path(tmp)), {"a": [("x/SKILL.md", "Open it.")], "b": [("x/SKILL.md", " Twice.")]})


class CliTests(unittest.TestCase):
    def test_all_takes_no_output_folder(self) -> None:
        self.assertEqual(build.main(["--all", "somewhere"]), 2)


if __name__ == "__main__":
    unittest.main()
