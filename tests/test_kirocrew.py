"""Checks for the Kiro Crew build (scripts/build.py --target kirocrew)."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402

# Names and steps that belong to another harness's build.
OTHER_HARNESS = re.compile(r"file_read|file_write|run_python|file_rag_search|open_in_session_tab|session tab|"
                           r"html_design|team Space|discovery-team-space|\bQuick:|AskUserQuestion|present_files|"
                           r"create_artifact|update_artifact|CLAUDE_SKILL_DIR|Running in Cowork")


class KiroCrewBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.skill = build.build(Path(cls.tmp.name) / "aidlc-discovery", "kirocrew")
        cls.text = (cls.skill / "SKILL.md").read_text(encoding="utf-8")
        cls.frontmatter = cls.text.split("---")[1]

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_frontmatter_is_agent_skills(self) -> None:
        keys = re.findall(r"(?m)^([a-z_-]+):", self.frontmatter)
        self.assertEqual(["name", "description", "license", "metadata"], keys)
        self.assertRegex(self.frontmatter, r"(?m)^name: aidlc-discovery$")
        self.assertRegex(self.frontmatter, r"(?m)^  harness: kirocrew$")
        description = re.search(r'(?m)^description: "(.*)"$', self.frontmatter).group(1)
        self.assertLessEqual(len(description), 1024)

    def test_other_harness_parts_are_gone(self) -> None:
        self.assertFalse((self.skill / "modules" / "discovery-team-space.md").exists())
        for path in self.skill.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(self.skill))):
                found = OTHER_HARNESS.search(text)
                self.assertIsNone(found, found and found.group(0))

    def test_every_module_path_resolves(self) -> None:
        for path in self.skill.rglob("*.md"):
            for ref in re.findall(r"`((?:modules|references)/[^`\s]+)`", path.read_text(encoding="utf-8")):
                if ref.endswith("...") or "[" in ref:
                    continue
                ref = ref.split("#")[0]
                with self.subTest(file=str(path.relative_to(self.skill)), ref=ref):
                    self.assertTrue((self.skill / ref).exists())

    def test_kiro_crew_section_and_journey_app_ship(self) -> None:
        self.assertIn("## Running in Kiro Crew", self.text)
        self.assertLess(self.text.index("## Running in Kiro Crew"), self.text.index("## Shared rules"))
        for term in ("$KIROCREW_SCRATCH", "kirocrew:preview", "--bind 127.0.0.1", "?v=", "[OPTIONS: ...]",
                     "file_send", "spawn_run"):
            self.assertIn(term, self.text)
        for ref in ("journey-app.md", "journey-shell.md"):
            self.assertTrue((self.skill / "references" / ref).is_file())
        self.assertLess(len(self.text.splitlines()), 500)

    def test_discovery_is_never_saved_in_scratch(self) -> None:
        # Kiro Crew reclaims the scratch folder when a session's processes end.
        section = self.text[self.text.index("## Running in Kiro Crew"):self.text.index("## Shared rules")]
        self.assertIn("Never save it under `$KIROCREW_SCRATCH`", section)
        self.assertIn("project folder", section)

    def test_preview_server_binds_to_loopback(self) -> None:
        section = self.text[self.text.index("## Running in Kiro Crew"):self.text.index("## Shared rules")]
        for command in re.findall(r"`(python3 -m http\.server[^`]*)`", section):
            with self.subTest(command=command):
                self.assertIn("--bind 127.0.0.1", command)
        for url in re.findall(r'kirocrew:preview url="([^"]+)"', section):
            with self.subTest(url=url):
                self.assertTrue(url.startswith("http://127.0.0.1:"))

    def test_every_rewrite_applies(self) -> None:
        for rel, old, new in build.KIROCREW_REWRITES:
            with self.subTest(file=rel, text=old[:50]):
                text = (self.skill / rel).read_text(encoding="utf-8")
                self.assertNotIn(old, text)
                if new and len(new) > 20:
                    self.assertIn(new, text)

    def test_rewrites_cover_the_same_sentences_as_cowork(self) -> None:
        # A source sentence adapted for Cowork is adapted for Kiro Crew too.
        self.assertEqual([(rel, old) for rel, old, _ in build.COWORK_REWRITES],
                         [(rel, old) for rel, old, _ in build.KIROCREW_REWRITES])

    def test_zip_package(self) -> None:
        archive = build.package(self.skill, "kirocrew")
        self.assertEqual(".zip", archive.suffix)
        self.assertIn("kirocrew", archive.name)
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
        self.assertIn("aidlc-discovery/SKILL.md", names)
        self.assertIn("aidlc-discovery/references/journey-shell.md", names)
        self.assertTrue(all(n.startswith("aidlc-discovery/") for n in names))

    def test_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "aidlc-discovery"
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"), "--target", "kirocrew", str(out)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertTrue((out / "SKILL.md").is_file())
            self.assertTrue(list(Path(tmp).glob("aidlc-discovery-kirocrew-v*.zip")))


if __name__ == "__main__":
    unittest.main()
