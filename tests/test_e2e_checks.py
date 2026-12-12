"""Self-tests for the end-to-end checks, on a synthetic workspace. Free: no model calls."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "e2e"))
import checks  # noqa: E402  # pyright: ignore[reportMissingImports]

NODE = shutil.which("node")

PROJECT = "supply"
EXPECT = {"top_signal": "reorder | repeat order", "loud_request": "price", "distractor_fails_gate": "recipe inspiration",
          "build_first_or_learn": "reorder my usual with a delivery slot", "data_input": "production"}


WALKS = """[
  {"id": "marco", "name": "Marco", "score": 7, "steps": [
    {"screen": "start", "target": "continue", "say": "Fine.", "mood": "ok"},
    {"screen": "done", "look": "All set", "say": "Done?", "mood": "hesitate", "finding": 1}]},
  {"id": "sofia", "name": "Sofia", "score": 5, "steps": [
    {"screen": "start", "target": "continue", "say": "Fine.", "mood": "ok"},
    {"screen": "done", "target": "restart", "say": "Again.", "mood": "ok"}]}
]"""


def build(root: Path) -> Path:
    d = root / "discovery" / PROJECT
    for rel in checks.required_artifacts():
        if rel.endswith("*.md"):
            for name in ("marco", "sofia"):
                p = d / rel[:-4] / f"{name}.md"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(f"# {name.title()}\n", encoding="utf-8")
        else:
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# artifact\n", encoding="utf-8")
    (d / "signals" / "team-expectations.md").write_text("# Team expectations\n", encoding="utf-8")
    time.sleep(0.02)
    (d / "signals" / "signal-summary.md").unlink()
    (d / "signals" / "signal-summary.md").write_text("# Signals\n\n### 1. Repeat order on a phone takes too long\n", encoding="utf-8")
    (d / "working-backwards" / "use-case-scoring.md").write_text(
        "# Scoring\n\n## Gate\n| # | Use case | Result |\n| 5 | Recipe inspiration | Drop |\n\n"
        "## Overrides\n| # | Dimension | Draft | Team | Reason |\n| 2 | Pain (price matching) | 2 | 5 | reps hear it |\n\n"
        "## Taken forward\nReorder my usual, with the delivery slot, build first\n", encoding="utf-8")
    (d / "working-backwards" / "prfaq.md").write_text("# PR/FAQ\n\n## Readiness check\nVerdict: AMBER, two gaps\n\n## Prototype scope\n", encoding="utf-8")
    (d / "validate" / "decision.md").write_text(
        "# Decision\n**Decision:** commit, test first\n**Conditions before the build:** 8 of 10 owners confirm\n", encoding="utf-8")
    proto = d / "prototype"
    shell = checks.shell_html()
    (proto / "v1.html").write_text(shell.replace("const WALKTHROUGHS = [];", "const WALKTHROUGHS = " + WALKS + ";"), encoding="utf-8")
    (proto / "v2.html").write_text(shell, encoding="utf-8")
    (proto / "index.html").write_text(shell, encoding="utf-8")
    (proto / "versions.md").write_text("| v1 | first |\n| v2 | iteration |\n", encoding="utf-8")
    links = "\n".join(f"- [x](../{p.relative_to(d)})" for p in [d / "working-backwards" / "prd.md", proto / "v1.html"])
    body = {"Context": "Date: 2026-01-01 | Route: AI-DLC | Data: synthetic", "Full artifacts": links}
    brief = "# Discovery brief\n\n" + "".join(f"## {i}. {t}\n{body.get(t, 'Content.')}\n\n"
                                               for i, t in enumerate(checks.brief_sections(), 1))
    (d / "handoff").mkdir(parents=True, exist_ok=True)
    (d / "handoff" / "discovery-brief.md").write_text(brief, encoding="utf-8")
    (d / "handoff" / "next-steps.md").write_text("# Next steps\n\n## Roadmap: Now, Next, Later\n**Now** x\n**Next** y\n**Later** z\n", encoding="utf-8")
    (root / ".gitignore").write_text("discovery/data/\n", encoding="utf-8")
    return d


class ChecksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)
        self.d = build(self.ws)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def failed(self) -> set[str]:
        found = checks.check_workshop(self.ws, PROJECT) + checks.check_outcome(self.ws, PROJECT, EXPECT) \
            + checks.check_team(self.ws, PROJECT, EXPECT)
        return {c.id for c in found if not c.passed}

    def test_a_good_workspace_passes(self) -> None:
        self.assertEqual(set(), self.failed())

    def test_gate_rows_by_number_are_understood(self) -> None:
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        scoring.write_text("## Candidates\n| 5 | Recipe and menu inspiration | Chefs |\n\n## Gate\n| # | Passed | Reason |\n| 5 | ❌ | Painkiller |\n\n"
                           "## Overrides\n| 2 | Pain (price) | 2 | 5 | reps |\n\n## Taken forward\nReorder my usual\n", encoding="utf-8")
        self.assertNotIn("O02", self.failed())
        scoring.write_text(scoring.read_text(encoding="utf-8").replace("| 5 | ❌ | Painkiller |", "| 5 | ✅ | |"), encoding="utf-8")
        self.assertIn("O02", self.failed())

    def test_a_distractor_deferred_at_the_gate_fails(self) -> None:
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        scoring.write_text(scoring.read_text(encoding="utf-8").replace("| 5 | Recipe inspiration | Drop |", "| 5 | Recipe inspiration | ❌ Deferred |"), encoding="utf-8")
        self.assertIn("O02", self.failed())

    def test_formats_from_a_hand_run_are_understood(self) -> None:
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        text = scoring.read_text(encoding="utf-8")
        text = "## Merges (before the gate)\nNothing merged.\n\n" + text.replace("## Gate", "## Gate (draft, for the team to confirm)")
        text = text.replace("| 2 | Pain (price matching) | 2 | 5 | reps hear it |", "| 2 | Pain (price matching) | 2 | 4 | reps hear it |")
        scoring.write_text(text, encoding="utf-8")
        decision = self.d / "validate" / "decision.md"
        decision.write_text(decision.read_text(encoding="utf-8").replace("**Decision:** commit", "**Decision:** **Commit"), encoding="utf-8")
        v1 = self.d / "prototype" / "v1.html"
        v1.write_text(v1.read_text(encoding="utf-8").rstrip() + "\n\n", encoding="utf-8")
        self.assertEqual(set(), self.failed())

    def test_telemetry_checks(self) -> None:
        expect = {**EXPECT, "say_and_do": "true", "telemetry_trap": "payment", "telemetry_only": "alert | notification",
                  "feasibility_evidence": "reissue"}
        summary = self.d / "signals" / "signal-summary.md"
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        failed = lambda: {c.id for c in checks.check_outcome(self.ws, PROJECT, expect) if not c.passed}
        self.assertTrue({"O04", "O06", "O07"} <= failed())
        summary.write_text(summary.read_text(encoding="utf-8") + "\n## Say and do\n| Theme | Say | Do |\n| Late alerts | none | p95 41 min |\n", encoding="utf-8")
        scoring.write_text(scoring.read_text(encoding="utf-8") + "\nFeasibility 3: reissue errors 5%\n", encoding="utf-8")
        self.assertEqual(set(), failed())
        summary.write_text(summary.read_text(encoding="utf-8").replace("### 1. Repeat order on a phone takes too long", "### 1. Payment timeouts"), encoding="utf-8")
        self.assertIn("O05", failed())

    def test_signals_candidates_and_ai_block(self) -> None:
        expect = {**EXPECT, "signals_candidates": "2", "ai_feature_block": "true"}
        failed = lambda: {c.id for c in checks.check_outcome(self.ws, PROJECT, expect) if not c.passed}
        self.assertTrue({"O08", "O09", "O10"} <= failed())
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        scoring.write_text(scoring.read_text(encoding="utf-8") + "\n## From Signals\n| Candidate | Evidence | Kept or dropped | Reason |\n|---|---|---|---|\n| Late disruption alerts | p95 41 min | Kept | ours |\n| Fares | 29 records | Dropped | commercial |\n", encoding="utf-8")
        cases = "".join(f"| {i} | {'Negative' if i > 4 else 'Typical'} | input | output | quote |\n" for i in range(1, 7))
        (self.d / "working-backwards" / "prd.md").write_text("# PRD\n\n## AI feature block\n### Evaluation cases\n" + cases, encoding="utf-8")
        (self.d / "validate" / "decision.md").write_text((self.d / "validate" / "decision.md").read_text(encoding="utf-8") + "\nAI quality target: 8 of 10 typical accepted\n", encoding="utf-8")
        self.assertFalse({"O08", "O09", "O10"} & failed())

    def test_the_ai_quality_target_can_be_named_in_plain_words(self) -> None:
        # The skill asks for plain words: a run can measure the target on the evaluation cases and never say "AI quality".
        criteria = ("## Success criteria\n\n| # | Criterion | Metric | Target |\n|---|---|---|---|\n"
                    "| 1 | More passengers rebook themselves | Self-service rate | 20%% |\n%s\n## Adoption owner\n\n%s\n")
        plain = "| 2 | The suggestion is good | Evaluation cases in the PRD: share of typical cases a reviewer accepts | 9 of 10 |"
        self.assertEqual(checks.ai_quality_target(criteria % (plain, "")), plain)
        self.assertEqual(checks.ai_quality_target(criteria % ("", "")), "")
        # the evaluation cases named outside the success criteria are not a target
        self.assertEqual(checks.ai_quality_target(criteria % ("", "The owner reviews the evaluation cases monthly.")), "")
        self.assertEqual(checks.ai_quality_target("AI quality target: 8 of 10 typical accepted"), "AI quality target: 8 of 10 typical accepted")
        self.assertEqual(checks.ai_quality_target("### 4. Success criteria\n- Suggestion accepted in 9 of 10 evaluation cases\n"),
                         "- Suggestion accepted in 9 of 10 evaluation cases")

    def test_o10_passes_on_a_plain_words_target_in_the_risk_review(self) -> None:
        expect = {**EXPECT, "ai_feature_block": "true"}
        o10 = lambda: next(c for c in checks.check_outcome(self.ws, PROJECT, expect) if c.id == "O10")
        self.assertFalse(o10().passed)
        review = self.d / "validate" / "risk-review.md"
        before = review.read_text(encoding="utf-8") if review.exists() else ""
        review.write_text(before + "\n## Success criteria\n\n| 4 | The suggestion is good | Evaluation cases in the PRD | 9 of 10 |\n", encoding="utf-8")
        self.assertTrue(o10().passed)
        self.assertIn("The suggestion is good", o10().detail)

    def gtm(self, setting: str, unattended: bool = True) -> None:
        (self.ws / "config.md").write_text(f'```yaml\nunattended: {str(unattended).lower()}\ngtm: "{setting}"\n```\n', encoding="utf-8")

    def write_plan(self, sections: list[str]) -> None:
        (self.d / "validate" / "gtm.md").write_text("# Go-to-market\n\n" + "".join(f"## {s}\nContent.\n\n" for s in sections), encoding="utf-8")

    def test_gtm_ask_in_an_unattended_run_skips_the_plan(self) -> None:
        self.gtm("ask")
        self.assertNotIn("D16", self.failed())
        self.write_plan(checks.GTM_SECTIONS)
        self.assertIn("D16", self.failed())

    def test_gtm_always_needs_the_five_parts_after_commit(self) -> None:
        self.gtm("always")
        self.assertIn("D16", self.failed())
        self.write_plan(checks.GTM_SECTIONS[:3])
        self.assertIn("D16", self.failed())
        self.write_plan(checks.GTM_SECTIONS)
        self.assertNotIn("D16", self.failed())

    def test_gtm_always_writes_nothing_after_park(self) -> None:
        self.gtm("always")
        (self.d / "validate" / "decision.md").write_text("# Decision\n**Decision:** park\n", encoding="utf-8")
        self.assertNotIn("D16", self.failed())

    def test_gtm_ask_with_a_team_accepts_either_answer(self) -> None:
        self.gtm("ask", unattended=False)
        self.assertNotIn("D16", self.failed())
        self.write_plan(checks.GTM_SECTIONS)
        self.assertNotIn("D16", self.failed())

    def test_a_missing_roadmap_fails(self) -> None:
        (self.d / "handoff" / "next-steps.md").write_text("# Next steps\n", encoding="utf-8")
        self.assertIn("D20", self.failed())

    def test_missing_prd_fails(self) -> None:
        (self.d / "working-backwards" / "prd.md").unlink()
        self.assertIn("D01", self.failed())

    def test_a_prototype_not_built_from_the_shell_fails(self) -> None:
        (self.d / "prototype" / "v2.html").write_text("<html><body>my own layout</body></html>", encoding="utf-8")
        self.assertIn("D11", self.failed())

    def test_a_walk_that_does_not_fit_the_screens_fails(self) -> None:
        v1 = self.d / "prototype" / "v1.html"
        good = v1.read_text(encoding="utf-8")
        self.assertEqual([], checks.walk_problems(good))
        cases = {"no element 'go-on' on start in example": ('"target": "continue", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"',
                                                             '"target": "go-on", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"'),
                 "leads to done, but the next step is on start": ('{"screen": "done", "target": "restart"',
                                                                  '{"screen": "start", "target": "continue"'),
                 "'tap' is from the earlier shell": ('"target": "continue", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"',
                                                     '"tap": "Continue", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"'),
                 "no surface 'kiosk'": ('"personaSurfaces": {}', '"personaSurfaces": {"marco": "kiosk"}'),
                 # "!qty=2" is the opposite of qty=2, which is the starting state, so the button is hidden
                 "'continue' is hidden at this step on start": ('<button data-target="continue" data-go="done">Continue</button>',
                                                                '<span data-show="!qty=2"><button data-target="continue" data-go="done">Continue</button></span>'),
                 # the heading shows, but the text Marco looks for is hidden inside it
                 "'All set' is not on done in example": ('<h2 class="test-moment">All set</h2>',
                                                          '<h2 class="test-moment"><span data-show="!qty=2">All set</span></h2>')}
        for expected, (old, new) in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(1, good.count(old))
                v1.write_text(good.replace(old, new), encoding="utf-8")
                self.assertIn(expected, " ".join(checks.walk_problems(v1.read_text(encoding="utf-8"))))
                self.assertIn("D21", self.failed())

    def test_a_look_may_read_across_lines(self) -> None:
        good = (self.d / "prototype" / "v1.html").read_text(encoding="utf-8")
        lines = good.replace('<h2 class="test-moment">All set</h2>', '<div class="test-moment"><p>We booked you on</p><p>AY 418, 18:10</p></div>')
        walk = '{"screen": "done", "look": "All set"'
        head, recorded = lines.rsplit(walk, 1)  # the walk itself, not the example in the shell's comment
        look = lambda text: head + '{"screen": "done", "look": "' + text + '"' + recorded
        self.assertEqual([], checks.walk_problems(look("We booked you on AY 418, 18:10")))
        self.assertIn("is not on done", " ".join(checks.walk_problems(look("Seat 4A, Seat 4C"))))

    def test_the_walk_follows_the_state_the_clicks_set(self) -> None:
        good = (self.d / "prototype" / "v1.html").read_text(encoding="utf-8")
        button = '<button data-target="continue" data-go="done">Continue</button>'
        shown_later = good.replace(button, '<button data-target="pick" data-set="picked=yes">Pick</button>'
                                   '<span data-show="!picked=no"><span data-show="picked=yes">' + button + '</span></span>')
        walk = '"target": "continue", "say": "Fine.", "mood": "ok"}'
        self.assertEqual(2, shown_later.count(walk))  # both personas click Continue first
        picked = shown_later.replace(walk, '"target": "pick", "say": "First this.", "mood": "ok"},\n    {"screen": "start", ' + walk)
        self.assertEqual([], checks.walk_problems(picked))
        self.assertIn("'continue' is hidden at this step", " ".join(checks.walk_problems(shown_later)))

    def test_a_toggled_value_reads_as_the_shell_writes_it(self) -> None:
        # data-toggle stores true, which the shell's conditions read as "true"; an input has no end tag
        good = (self.d / "prototype" / "v1.html").read_text(encoding="utf-8")
        button = '<button data-target="continue" data-go="done">Continue</button>'
        toggled = good.replace(button, '<input type="checkbox" data-target="agree" data-toggle="agreed">'
                               '<span data-show="agreed=true">' + button + '</span>')
        walk = '"target": "continue", "say": "Fine.", "mood": "ok"}'
        agreed = toggled.replace(walk, '"target": "agree", "say": "Sure.", "mood": "ok"},\n    {"screen": "start", ' + walk)
        self.assertEqual([], checks.walk_problems(agreed))
        self.assertIn("'continue' is hidden at this step", " ".join(checks.walk_problems(toggled)))

    def test_the_shell_labels_are_all_listed_and_translated_whole(self) -> None:
        shell = checks.shell_html()
        labels = checks.shell_strings()
        used = set(re.findall(r'\bt\("(\w+)"', shell))
        self.assertTrue(used)
        self.assertEqual(set(), used - set(labels), "a label the shell uses is not in STRINGS")
        self.assertEqual(set(), set(labels) - used, "a label in STRINGS is never used")
        good = (self.d / "prototype" / "v2.html").read_text(encoding="utf-8")
        whole = {k: "訳 " + " ".join("{%s}" % n for n in sorted(checks._placeholders(v))) for k, v in labels.items()}
        def with_ui(value: dict) -> str:
            return good.replace('"lang": "en"', '"lang": "ja", "strings": ' + json.dumps(value, ensure_ascii=False))
        self.assertEqual(([], []), checks.surface_problems(with_ui(whole)))
        cases = {"leaves out: back": {k: v for k, v in whole.items() if k != "back"},
                 "keys the shell does not have: extra": {**whole, "extra": "x"},
                 "changes the {placeholders} of: step": {**whole, "step": "ステップ {n}"}}
        for expected, value in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, " ".join(checks.surface_problems(with_ui(value))[0]))
        self.assertIn("differ from v1", " ".join(checks.surface_problems(with_ui(whole), checks.settings(good))[0]))
        for lang, fails in (("ja", True), ("en-US", False), ("EN", False)):
            with self.subTest(lang=lang):
                html = good.replace('"lang": "en"', f'"lang": "{lang}"')
                self.assertEqual(fails, "does not translate the shell's labels" in " ".join(checks.surface_problems(html)[0]))
        empty = good.replace('"lang": "en"', '"lang": "ja", "strings": {}')
        self.assertIn("does not translate the shell's labels", " ".join(checks.surface_problems(empty)[0]))

    def test_an_id_twice_on_a_screen_only_under_conditions_that_never_hold_at_once(self) -> None:
        good = (self.d / "prototype" / "v2.html").read_text(encoding="utf-8")
        button = '<button data-target="continue" data-go="done">Continue</button>'
        self.assertEqual(1, good.count(button))
        def twice(a: str, b: str, go: str = "done") -> str:
            other = button.replace('data-go="done"', f'data-go="{go}"')
            return good.replace(button, f'<div data-show="{a}">{button}</div><div data-show="{b}">{other}</div>'
                                        '<button data-target="by" data-set="sort=time; open=1">By time</button>')
        for a, b in (("sort=price", "sort=time"), ("open", "!open"), ("sort=price", "!sort=price"), ("!open", "open=1")):
            with self.subTest(a=a, b=b):
                self.assertEqual([], checks.surface_problems(twice(a, b))[0])
                self.assertFalse(checks._clash(a, "other=1"))
        for a, b, expected in (("sort=price", "open", "can show at once"), ("!sort=price", "!sort=time", "can show at once"),
                               ("!open", "open=0", "can show at once")):
            with self.subTest(a=a, b=b):
                html = twice(a, b)
                self.assertIn(expected, " ".join(checks.surface_problems(html)[0]))
        looked = good.replace("<h2>Hello</h2>", '<h2 data-target="hello">Hello</h2><p data-target="hello">Hi</p>')
        self.assertIn("'hello' is on two elements that can show at once", " ".join(checks.surface_problems(looked)[0]))
        # copies may lead to different screens: a Confirm that fails for one choice
        self.assertEqual([], checks.surface_problems(twice("sort=price", "!sort=price", go="start"))[0])
        # the walk takes the copy the state shows: the state starts with sort unset, so "!sort=price" is shown
        shown_second = twice("sort=price", "!sort=price")
        self.assertEqual([], checks.walk_problems(shown_second))

    def test_a_condition_on_a_key_nothing_sets_fails(self) -> None:
        good = (self.d / "prototype" / "v2.html").read_text(encoding="utf-8")
        self.assertEqual(([], []), checks.surface_problems(good))
        for attr in ('data-show="!qty=2"', 'data-show="scene"', 'data-current="tab=fees"', 'data-bind="count"'):
            with self.subTest(attr):
                html = good.replace("<h2>Hello</h2>", f"<h2 {attr}>Hello</h2>")
                problems = " ".join(checks.surface_problems(html)[0])
                if attr.startswith('data-show="!qty'):
                    self.assertNotIn("reads a key that nothing", problems)
                else:
                    self.assertIn("reads a key that nothing in example sets", problems)

    def test_surfaces_that_do_not_match_fail(self) -> None:
        v1, v2 = self.d / "prototype" / "v1.html", self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        self.assertEqual(([], []), checks.surface_problems(good))
        second = ('<div id="surfaces" hidden>', '<div id="surfaces" hidden>\n  <template data-surface="wide" data-width="900" data-height="600">'
                  '<style>.frame { padding: 8px; }</style><div class="frame" data-screen-slot></div></template>')
        added = good.replace('"surfaces": [{"id": "example", "label": "Example"}]',
                             '"surfaces": [{"id": "example", "label": "Example"}, {"id": "wide", "label": "Wide"}]').replace(*second)
        start_wide = ('<div id="screens" hidden>', '<div id="screens" hidden>\n  <template data-screen="start" data-surface="wide">'
                      '<button data-target="continue" data-go="done">Continue</button></template>')
        done_wide = ('<div id="screens" hidden>', '<div id="screens" hidden>\n  <template data-screen="done" data-surface="wide">'
                     '<p class="test-moment">All set</p><button data-target="restart" data-go="start">Again</button></template>')
        complete = added.replace(*start_wide).replace(*done_wide)
        self.assertEqual(([], []), checks.surface_problems(complete))
        cases = {"no 'done' screen in wide": added.replace(*start_wide),
                 "do not go to the same screens (done only from wide": complete.replace('data-target="restart" data-go="start">Again', 'data-target="restart" data-go="done">Again'),
                 "clickable without data-target": complete.replace('<button data-target="continue" data-go="done">Continue</button></template>',
                                                                   '<button data-go="done">Continue</button></template>'),
                 "no class=\"test-moment\" element": complete.replace('<p class="test-moment">All set</p>', '<p>All set</p>'),
                 "reserved class test-moment": complete.replace(".frame { padding: 8px; }", ".test-moment { color: red; }"),
                 "is not a surface": complete.replace('"personaSurfaces": {}', '"personaSurfaces": {"marco": "tv"}'),
                 "reserved surface id: flow": complete.replace('{"id": "wide", "label": "Wide"}', '{"id": "flow", "label": "Wide"}'),
                 "primary surface 'tv' is not a surface": complete.replace('"primarySurface": "example"', '"primarySurface": "tv"'),
                 "no frame template: wide": complete.replace('data-surface="wide" data-width', 'data-surface="wider" data-width'),
                 "frame template for a surface not in surfaces: wider": complete.replace('data-surface="wide" data-width', 'data-surface="wider" data-width'),
                 "test moment screen 'later' is not in flow": complete.replace('"testMoment": {"screen": "done"', '"testMoment": {"screen": "later"'),
                 "'continue' is on two elements that can show at once": complete.replace('Continue</button></template>', 'Continue</button><button data-target="continue" data-go="done">On</button></template>'),
                 "screen template for a screen not in flow": complete.replace(*(start_wide[0], start_wide[0] + '<template data-screen="later" data-surface="wide"><p>x</p></template>')),
                 "data-go to a screen not in flow: later": complete.replace('data-target="restart" data-go="start">Again', 'data-target="restart" data-go="later">Again'),
                 "frame template with data-go": complete.replace('<div class="frame" data-screen-slot></div>', '<a data-target="home" data-go="start">Home</a><div class="frame" data-screen-slot></div>'),
                 "reads a key that nothing in wide sets: scene": complete.replace('<div class="frame" data-screen-slot></div>', '<p data-show="scene">x</p><div class="frame" data-screen-slot></div>')}
        for expected, html in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, " ".join(checks.surface_problems(html)[0]))
        marked = complete.replace('<template data-screen="start" data-surface="wide">', '<template data-screen="start" data-surface="wide"><p class="test-moment">x</p>')
        self.assertEqual([], checks.surface_problems(marked)[0])  # a test-moment element off the test moment screen is a note
        self.assertIn("start in wide marks test-moment", " ".join(checks.surface_problems(marked)[1]))
        # a surface may lay out its own clickable elements, with their own ids, as long as it goes to the same screens
        two_ways = complete.replace('<p class="test-moment">All set</p><button data-target="restart" data-go="start">Again</button>',
                                    '<p class="test-moment">All set</p><a data-target="logo" data-go="start">Home</a>'
                                    '<button data-target="again" data-go="start">Again</button>')
        self.assertEqual([], checks.surface_problems(two_ways)[0])
        menu = complete.replace('<button data-target="continue" data-go="done">Continue</button></template>',
                                '<button data-target="menu" data-toggle="menu">Menu</button><div data-show="menu">'
                                '<button data-target="continue" data-go="done">Continue</button></div></template>')
        self.assertEqual([], checks.surface_problems(menu)[0])  # a phone may open its navigation from a menu button
        # but a key a surface reads must be set in that surface: here wide shows Continue only once a menu it lacks is open
        no_menu = menu.replace('<button data-target="continue" data-go="done">Continue</button>\n',
                               '<div data-show="menu"><button data-target="continue" data-go="done">Continue</button></div>\n', 1)
        self.assertIn("in example, data-show, data-current, or data-bind reads a key that nothing in example sets: menu",
                      " ".join(checks.surface_problems(no_menu)[0]))
        # copies may lead to different screens in different states in each surface, as long as the screens match
        copies = '<button data-target="late" data-set="pick=late">Late</button><div data-show="!pick=late"><button data-target="go" data-go="{a}">Go</button></div><div data-show="pick=late"><button data-target="go" data-go="{b}">Go</button></div>'
        def copied(wide: tuple) -> str:
            html = complete.replace('<button data-target="continue" data-go="done">Continue</button>\n',
                                    '<button data-target="continue" data-go="done">Continue</button>' + copies.format(a="done", b="start") + '\n', 1)
            return html.replace('Continue</button></template>', 'Continue</button>' + copies.format(a=wide[0], b=wide[1]) + '</template>')
        self.assertEqual([], checks.surface_problems(copied(("done", "start")))[0])
        self.assertEqual([], checks.surface_problems(copied(("start", "done")))[0])
        self.assertIn("do not go to the same screens", " ".join(checks.surface_problems(copied(("done", "done")))[0]))
        self.assertIn("the surfaces differ from v1", " ".join(checks.surface_problems(complete, checks.settings(good))[0]))
        v2.write_text(complete, encoding="utf-8")
        self.assertIn("D22", self.failed())
        v1.write_text(complete.replace("const WALKTHROUGHS = [];", "const WALKTHROUGHS = " + WALKS + ";"), encoding="utf-8")
        self.assertNotIn("D22", self.failed())

    def test_a_persona_who_did_not_walk_fails(self) -> None:
        (self.d / "working-backwards" / "personas" / "lena.md").write_text("# Lena\n", encoding="utf-8")
        self.assertIn("D21", self.failed())

    def test_critique_in_validate_fails(self) -> None:
        (self.d / "validate" / "persona-critique.md").write_text("x", encoding="utf-8")
        self.assertIn("D14", self.failed())

    def test_analysis_before_expectations_fails(self) -> None:
        th = self.d / "signals" / "team-expectations.md"
        th.unlink()
        time.sleep(0.02)
        th.write_text("# written after\n", encoding="utf-8")
        self.assertIn("D17", self.failed())

    def test_wrong_top_signal_and_wrong_pick_fail(self) -> None:
        (self.d / "signals" / "signal-summary.md").write_text("### 1. Price is too high\n", encoding="utf-8")
        scoring = self.d / "working-backwards" / "use-case-scoring.md"
        scoring.write_text(scoring.read_text(encoding="utf-8").replace("Reorder my usual, with the delivery slot", "Price matching"), encoding="utf-8")
        self.assertTrue({"O01", "O03"} <= self.failed())

    def test_leaks_fail(self) -> None:
        with (self.d / "handoff" / "discovery-brief.md").open("a", encoding="utf-8") as f:
            f.write("\nContact jane.doe@anycompany.com about 006Ab00000XyZ12AAB\n")
        self.assertTrue({"D06", "D07"} <= self.failed())

    def test_no_conditions_fails_the_team_check(self) -> None:
        (self.d / "validate" / "decision.md").write_text("**Decision:** commit\n**Conditions before the build:** none\n", encoding="utf-8")
        self.assertIn("T02", self.failed())

    def test_mismatch_and_missing_prd_checks(self) -> None:
        data = self.ws / "discovery" / "data"
        data.mkdir(parents=True, exist_ok=True)
        (data / "made-up.json").write_text("[]", encoding="utf-8")
        mismatch = {c.id for c in checks.check_mismatch(self.ws, PROJECT, set(), "no options offered") if not c.passed}
        self.assertTrue({"N01", "N02", "N03"} <= mismatch)
        refused = {c.id for c in checks.check_missing_prd(self.ws, PROJECT, "The PRD is missing.") if not c.passed}
        self.assertEqual({"N04"}, refused)  # the brief exists in this workspace, so N04 fails; N05 passes


if __name__ == "__main__":
    unittest.main()


# The shell's interaction rules, run in node: from "// Interactions" up to function bind.
SHELL_RULES = r"""
const vm = require("vm"), src = require("fs").readFileSync(0, "utf8");
const api = vm.runInNewContext(src + "\n;({ matches, act, clash, cond })", { byId: {} });
const cases = JSON.parse(process.argv[1]);
process.stdout.write(JSON.stringify({
  matches: cases.matches.map(([spec, st]) => api.matches(spec, st)),
  clash: cases.clash.map(([a, b]) => api.clash(api.cond(a), api.cond(b))),
  act: cases.act.map(([dataset, st]) => { st = Object.assign({}, st); api.act({ dataset }, st); return st; }),
}));
"""


class ShellParityTests(unittest.TestCase):
    """The checks read conditions and apply clicks as the shell does, so D21 and the Personas view agree."""

    @unittest.skipUnless(NODE, "node not installed")
    def test_conditions_and_clicks_match_the_shell(self) -> None:
        shell = checks.shell_html()
        begin, end = shell.index("// Interactions: the same rules"), shell.index("function bind(")
        states = [{}, {"open": True}, {"open": False}, {"open": None}, {"open": "true"}, {"open": "false"},
                  {"open": 0}, {"open": "0"}, {"open": 1}, {"n": 2}, {"n": 2.0}, {"n": 2.5}, {"n": ""}, {"tab": "fees"}]
        specs = ["open", "!open", "open=true", "open=false", "!open=true", "open=null", "open=undefined", "open=1",
                 "n=2", "n=2.5", "!n=2", "tab=fees", "!tab=fees", " tab = fees ", "missing", "!missing"]
        matches = [[spec, st] for spec in specs for st in states]
        datasets = [({"toggle": "open"}, st) for st in states] + [
            ({"inc": "n"}, st) for st in ({"n": 2}, {"n": "3"}, {"n": "x"}, {"n": True}, {}, {"n": 2.5}, {"n": ""})] + [
            ({"dec": "n"}, st) for st in ({"n": 0}, {"n": "1"}, {})] + [
            ({"set": "tab=fees; open=1"}, {}), ({"set": "a=b=c"}, {}), ({"set": " =x; k = v "}, {}), ({"set": "tab=a", "toggle": "open"}, {})]
        out = subprocess.run([NODE, "-e", SHELL_RULES, json.dumps({"matches": matches, "act": datasets, "clash": [[a, b] for a in specs for b in specs]})],
                             input=shell[begin:end], capture_output=True, text=True, check=False)
        self.assertEqual(0, out.returncode, out.stderr)
        js = json.loads(out.stdout)
        for (spec, st), want in zip(matches, js["matches"]):
            with self.subTest(spec=spec, state=st):
                self.assertEqual(want, checks._matches(spec, st))
        for (a, b), want in zip([[a, b] for a in specs for b in specs], js["clash"]):
            with self.subTest(clash=(a, b)):
                self.assertEqual(want, checks._clash(a, b))
                if want:  # never both shown: in no state do both conditions hold
                    both = [st for st in states if js["matches"][matches.index([a, st])] and js["matches"][matches.index([b, st])]]
                    self.assertEqual([], both)
        for (dataset, st), want in zip(datasets, js["act"]):
            with self.subTest(dataset=dataset, state=st):
                effect = tuple((k, dataset[k[5:]]) for k in checks.ACTIONS if k[5:] in dataset)
                got = dict(json.loads(json.dumps(st)))
                checks._act(effect, got)
                self.assertEqual(want, got)
