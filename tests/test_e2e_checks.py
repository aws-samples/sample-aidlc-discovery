"""Self-tests for the end-to-end checks, on a synthetic workspace. Free: no model calls."""

from __future__ import annotations

import itertools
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

PROJECT = "supply"
EXPECT = {"top_signal": "reorder | repeat order", "loud_request": "price", "distractor_fails_gate": "recipe inspiration",
          "build_first_or_learn": "reorder my usual with a delivery slot", "data_input": "production"}


WALKS = """[
  {"id": "marco", "name": "Marco", "score": 7, "steps": [
    {"screen": "start", "tapTarget": "continue", "say": "Fine.", "mood": "ok"},
    {"screen": "done", "look": "All set", "say": "Done?", "mood": "hesitate", "finding": 1}]},
  {"id": "sofia", "name": "Sofia", "score": 5, "steps": [
    {"screen": "start", "tapTarget": "continue", "say": "Fine.", "mood": "ok"},
    {"screen": "done", "lookTarget": "restart", "say": "Again?", "mood": "ok"},
    {"screen": "done", "tapTarget": "restart", "say": "Again.", "mood": "ok"}]}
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
    (proto / "v1.html").write_text(shell.replace('<script type="application/json" id="persona-walkthroughs">\n[]\n', '<script type="application/json" id="persona-walkthroughs">\n' + WALKS + "\n"), encoding="utf-8")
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


# A flight to pick, and a Continue whose screen depends on the pick: the same data-target, never shown at once.
PICKS = ('<button class="btn" data-target="pick-1046" data-set="flight=1046">1046</button>'
         '<button class="btn" data-target="pick-1050" data-set="flight=1050">1050</button>'
         '<p class="pill bad" data-show="flight=1050">Full</p>')
CONTINUES = ('<button class="btn" data-target="continue" data-go="done" data-show="flight=1046">Continue</button>'
             '<button class="btn" data-target="continue" data-go="start" data-show="flight=1050">Continue</button>')


NODE = shutil.which("node")
# Runs the shell's state rules on each case. stdin: {"rules": the script between the markers, "cases": [...]}.
STATE_RUNNER = r"""
const vm = require("vm"), input = JSON.parse(require("fs").readFileSync(0, "utf8"));
const api = vm.runInNewContext(input.rules + "\n;({ matches, shown, apart, act, bindText, stateKeys })", {});
process.stdout.write(JSON.stringify(input.cases.map(([fn, ...args]) => api[fn](...args))));
"""
MISSING = object()
STATE_VALUES = [MISSING, "1", "2", " 1", "", 1, 2, 0, 2.5, True, False, None]
CONDITIONS = ["a=1", "a=2", "b=1", "a=", "a=true", "a=false", "a=0", "a=2.5", " a = 1 ", "a", "=1", "a=1=2", "b= 1"]
SHOWN = [(), ("a=1",), ("a=2",), ("b=1",), ("a=1", "b=1"), ("a",), ("a=1", "a=2"), ("a=", "b=2")]
KEYS = ["a", "b", " a ", "", "  ", "a b", "=a"]
EFFECTS = [{}, {"set": "a=1"}, {"set": "a=2; b=x"}, {"set": " a = 3 ;; b"}, {"set": "=x"}, {"set": ""},
           {"inc": "a"}, {"dec": "a"}, {"dec": "b"}, {"set": "a=5", "inc": "a"}, {"inc": "c"}, {"set": "a=1", "dec": "b"}]


def state_cases() -> list:
    """Every combination of two keys' values, for each rule of the state."""
    states = [{k: v for k, v in zip("ab", vs) if v is not MISSING} for vs in itertools.product(STATE_VALUES, repeat=2)]
    cases = [["matches", c, st] for c in CONDITIONS for st in states]
    cases += [["shown", list(c), st] for c in SHOWN for st in states]
    cases += [["apart", list(x), list(y)] for x in SHOWN for y in SHOWN]
    cases += [["act", fx, st] for fx in EFFECTS for st in states]
    cases += [["bindText", k, st] for k in KEYS for st in states + [{"a": {"x": 1}}, {"a": [1]}]]
    cases += [["stateKeys", k] for k in KEYS]
    return cases


def state_expected(cases: list) -> list:
    """The checks' answers to the same cases, as JSON writes them."""
    rules = {"matches": checks.matches, "shown": lambda c, st: checks.shown(tuple(c), st),
             "apart": lambda x, y: checks.apart(tuple(x), tuple(y)), "act": checks.act,
             "bindText": checks.bind_text, "stateKeys": checks.state_keys}
    return json.loads(json.dumps([rules[fn](*args) for fn, *args in cases]))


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

    def test_remote_files_and_scripts_in_the_edit_region_fail(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        self.assertEqual([], checks.unsafe_problems(good))
        allowed = ('<img src="data:image/png;base64,AAAA" alt=""><a href="#top">Top</a>'
                   '<div style="background: url(data:image/svg+xml,x)"></div><p>See https://example.com</p>')
        self.assertEqual([], checks.unsafe_problems(good.replace('<div class="s-title">Hello</div>', allowed)))
        cases = [("a <script> that is not a settings block", "<script>alert(1)</script>"),
                 ('a second <script id="prototype-settings">', '<script type="application/json" id="prototype-settings">{}</script>'),
                 ("an onerror= attribute on <img>", '<img src="x.png" onerror="alert(1)">'),
                 ("a remote URL in src on <img>", '<img src="https://example.com/a.png" alt="">'),
                 ("a remote URL in href on <link>", '<link rel="stylesheet" href="//cdn.example.com/a.css">'),
                 ("a remote URL in srcset on <img>", '<img srcset="a.png 1x, https://example.com/b.png 2x" alt="">'),
                 ("a javascript: URL in href on <a>", '<a href="javascript:alert(1)">Go</a>'),
                 ("a javascript: URL in href on <a>", '<a href=" java\tscript:alert(1)">Go</a>'),
                 ("a remote url(), image-set(), or @import in a <style>", "<style>@import url(https://fonts.example.com/a.css);</style>"),
                 ("a remote url(), image-set(), or @import in a <style>", '<style>@import"https://fonts.example.com/a.css";</style>'),
                 ("a remote url(), image-set(), or @import in a <style>", '<style>.hero { background: image-set("https://example.com/a.png" 1x); }</style>'),
                 ("a remote URL in the style of <div>", '<div style="background-image: url(\'https://example.com/a.png\')"></div>')]
        for expected, markup in cases:
            with self.subTest(markup):
                bad = good.replace('<div class="s-title">Hello</div>', '<div class="s-title">Hello</div>' + markup)
                self.assertIn(expected, " ".join(checks.unsafe_problems(bad)))
                v2.write_text(bad, encoding="utf-8")
                self.assertIn("D23", self.failed())

    def test_the_shell_blocks_every_remote_load(self) -> None:
        # The policy sits in the shell's <head>, outside the edit region, so D11 keeps it in every version.
        head = checks.shell_html().split("<style>", 1)[0]
        policy = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', head)
        self.assertTrue(policy, "the shell has no Content-Security-Policy before its first <style>")
        rules = dict((d.split()[0], d.split()[1:]) for d in policy.group(1).split(";") if d.strip())
        self.assertEqual(["'none'"], rules["default-src"])
        for name in ("frame-src", "base-uri", "form-action"):
            self.assertEqual(["'none'"], rules[name], name)
        self.assertEqual(["data:"], rules["img-src"])
        self.assertNotIn("font-src", rules)  # fonts are named, never embedded or loaded
        self.assertTrue(all("http" not in v and "*" not in v for vs in rules.values() for v in vs))

    def test_each_policy_names_its_page_script_by_hash(self) -> None:
        # A change to a page's script must come with its new hash, or the browser blocks the script in every new copy.
        for ref, frames in ((checks.SHELL_REF, "'none'"), (checks.COMPARE_REF, "'self'")):
            with self.subTest(ref.name):
                html = checks.shell_html(ref)
                policy = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html.split("<style>", 1)[0])
                self.assertTrue(policy, f"{ref.name} has no Content-Security-Policy before its first <style>")
                rules = dict((d.split()[0], d.split()[1:]) for d in policy.group(1).split(";") if d.strip())
                scripts = [m.group(2) for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, re.S) if "application/json" not in m.group(1)]
                self.assertEqual(1, len(scripts), "one page script, after the edit region")
                self.assertEqual([checks._csp_hash(scripts[0])], rules["script-src"],
                                 f"set script-src in {ref.name} to {checks._csp_hash(scripts[0])}")
                self.assertEqual([frames], rules["frame-src"])
                self.assertEqual([], checks.script_problems(html))
                self.assertIn('id="no-script"', html.split("<script", 1)[0], "the line shown when the script is blocked comes first")

    def test_a_changed_page_script_fails_d11(self) -> None:
        v2, compare = self.d / "prototype" / "v2.html", self.d / "prototype" / "compare.html"
        good = v2.read_text(encoding="utf-8")
        compare.write_text(checks.shell_html(checks.COMPARE_REF), encoding="utf-8")
        self.assertNotIn("D11", self.failed())
        # A trailing space passes the comparison with the shell, but not the hash.
        line = "  const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];\n"
        self.assertEqual(1, good.count(line))
        v2.write_text(good.replace(line, line[:-1] + " \n"), encoding="utf-8")
        self.assertEqual(checks.outside_edit_region(good), checks.outside_edit_region(v2.read_text(encoding="utf-8")))
        self.assertIn("D11", self.failed())
        v2.write_text(good, encoding="utf-8")
        compare.write_text(checks.shell_html(checks.COMPARE_REF).replace('const grid = ', 'const  grid = '), encoding="utf-8")
        self.assertIn("compare.html: its script differs", next(c.detail for c in checks.check_workshop(self.ws, PROJECT) if c.id == "D11"))

    def test_settings_and_walkthroughs_are_json_blocks(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        block = '<script type="application/json" id="prototype-settings">'
        cases = [("the prototype-settings block is a script, not <script type=\"application/json\">",
                  good.replace(block, '<script id="prototype-settings">')),
                 ("the prototype-settings block is not a JSON object", good.replace('"product": "Product name",', "product: 'Product name',")),
                 ("the persona-walkthroughs block is not a JSON list",
                  good.replace('id="persona-walkthroughs">\n[]', 'id="persona-walkthroughs">\n{}'))]
        for expected, html in cases:
            with self.subTest(expected):
                self.assertNotEqual(good, html)
                self.assertIn(expected, checks.unsafe_problems(html))
                v2.write_text(html, encoding="utf-8")
                self.assertIn("D23", self.failed())

    def test_frame_templates_must_fit_the_shell(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        self.assertEqual([], checks.frame_problems(good))
        desktop = '<template data-frame="desktop" data-width="1100" data-height="700">'
        mobile = '<template data-frame="mobile" data-width="300" data-height="620">'
        slot = '<div class="content" data-screen-slot></div><div class="home">'
        cases = {"no desktop frame template": good.replace('data-frame="desktop"', 'data-frame="laptop"'),
                 "a frame template the shell does not use: 'laptop'": good.replace('data-frame="desktop"', 'data-frame="laptop"'),
                 "the desktop frame has no data-height in pixels": good.replace(desktop, desktop.replace(' data-height="700"', '')),
                 "the mobile frame has 2 data-screen-slot elements, not one": good.replace(slot, '<div data-screen-slot></div>' + slot),
                 "the mobile frame has 0 data-screen-slot elements, not one": good.replace(slot, slot.replace(" data-screen-slot", "")),
                 "the mobile frame has data-go on <div>: clicks go in the screens": good.replace(slot, slot.replace("data-screen-slot", 'data-screen-slot data-go="start"')),
                 "the desktop frame's CSS uses :root, which matches nothing in its shadow root: use :host":
                     good.replace(desktop + "\n    <style data-theme>\n      :host {", desktop + "\n    <style data-theme>\n      :root {"),
                 "the mobile frame's CSS has an @media rule on the window's width, which does not follow the frame":
                     good.replace("      .muted { color: var(--muted); } .small { font-size: 13px; }\n    </style>\n    <div class=\"phone\">",
                                  "      @media (max-width: 600px) { .btn { padding: 8px; } }\n    </style>\n    <div class=\"phone\">"),
                 "the mobile frame's CSS has an @media rule on the window's width, which does not follow the frame ":
                     good.replace("      .muted { color: var(--muted); } .small { font-size: 13px; }\n    </style>\n    <div class=\"phone\">",
                                  "      @media (width <= 900px) { .btn { padding: 8px; } }\n    </style>\n    <div class=\"phone\">"),
                 "the mobile frame's CSS has an @media rule on the window's width, which does not follow the frame  ":
                     good.replace(mobile + "\n    <style data-theme>", mobile + '\n    <style data-theme media="(min-width: 700px)">'),
                 "the desktop frame's CSS uses :root, which matches nothing in its shadow root: use :host ":
                     good.replace(desktop + "\n    <style data-theme>\n      :host {", desktop + "\n    <style data-theme>\n      :ROOT {"),
                 "the mobile frame's CSS styles body and html, which match nothing in its shadow root: use :host":
                     good.replace("      * { box-sizing: border-box; }", "      html, body { margin: 0; } * { box-sizing: border-box; }", 1),
                 "the screen 'done' has a <style>: put its CSS in the frame templates":
                     good.replace('<div class="s-title test-moment">All set</div>', '<style>.s-title { color: red; }</style><div class="s-title test-moment">All set</div>')}
        self.assertEqual([], checks.frame_problems(good.replace("</style>", "@media (prefers-reduced-motion: reduce) { * { animation: none; } } /* :root */"
                                                                            " .body, #html, [data-body] { margin: 0; } @keyframes body { from { opacity: 0; } }</style>", 1)))
        for expected, html in cases.items():
            with self.subTest(expected):
                self.assertEqual(1, good.count(desktop))
                self.assertNotEqual(good, html)
                self.assertIn(expected.strip(), checks.frame_problems(html))
                v2.write_text(html, encoding="utf-8")
                self.assertIn("D24", self.failed())

    def test_a_design_that_was_read_gives_the_look(self) -> None:
        project, notes = self.d / "PROJECT.md", self.d / "prototype" / "notes.md"
        row = "| Design | %s | Confirmed |\n"
        for cell in ("None", "`discovery/design/` is empty; design.example.com: not opened"):
            with self.subTest(cell):
                project.write_text("# Project\n\n| Item | Value | Status |\n|---|---|---|\n" + row % cell, encoding="utf-8")
                self.assertNotIn("D25", self.failed())
        project.write_text("# Project\n\n| Item | Value | Status |\n|---|---|---|\n" + row % "`discovery/design/style-guide.md`: read", encoding="utf-8")
        problems = checks.look_problems(self.d, sorted((self.d / "prototype").glob("v[0-9]*.html")))
        self.assertIn("v1.html: the frame templates are still the presets", problems)
        self.assertIn("notes.md has no Look section saying what was taken from the design", problems)
        self.assertIn("D25", self.failed())
        # A preset with only its surface id, theme, time, product name, and address changed is still the preset.
        for p in (self.d / "prototype").glob("v[0-9]*.html"):
            p.write_text(p.read_text(encoding="utf-8").replace("--accent: #2f6f4f;", "--accent: #c8102e;").replace("9:41", "10:05")
                         .replace('data-url="app.example.com"', 'data-url="air.example.com"')
                         .replace('data-frame="mobile"', 'data-frame="app"'), encoding="utf-8")
        notes.write_text("# Notes\n\n## Look\nGenerated from the style guide: the navy, the type, the cards.\n", encoding="utf-8")
        self.assertEqual(["v1.html: the frame templates are still the presets", "v2.html: the frame templates are still the presets"],
                         checks.look_problems(self.d, sorted((self.d / "prototype").glob("v[0-9]*.html"))))
        for p in (self.d / "prototype").glob("v[0-9]*.html"):
            p.write_text(p.read_text(encoding="utf-8").replace("border-radius: 44px;", "border-radius: 40px;"), encoding="utf-8")
        self.assertNotIn("D25", self.failed())
        notes.write_text("# Notes\n\n## Look\nPresets.\n", encoding="utf-8")
        self.assertIn("D25", self.failed())

    def test_frame_templates_follow_the_surfaces(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        listed = '"surfaces": [{ "id": "mobile", "label": "Mobile" }, { "id": "desktop", "label": "Desktop" }],'
        self.assertEqual(1, good.count(listed))
        renamed = good.replace(listed, '"surfaces": [{ "id": "app", "label": "App" }, { "id": "web", "label": "Website" }],').replace(
            '"primarySurface": "mobile"', '"primarySurface": "app"').replace('data-frame="mobile"', 'data-frame="app"').replace('data-frame="desktop"', 'data-frame="web"')
        self.assertEqual([], checks.frame_problems(renamed))
        layout = '<template data-surface="desktop" data-for="done"><div class="s-title test-moment">All set</div>{}</template>\n</div>\n'
        back = '<button class="btn secondary" data-target="restart" data-go="start">Start again</button>'
        cases = {"no web frame template": good.replace(listed, listed.replace('"desktop", "label": "Desktop"', '"web", "label": "Website"')),
                 "a frame template the shell does not use: 'desktop'": good.replace(listed, '"surfaces": [{ "id": "mobile", "label": "Mobile" }],'),
                 "the surface id 'replay' is a view's name": good.replace(listed, listed.replace('"desktop"', '"replay"')),
                 "primarySurface is not one of the surfaces": good.replace('"primarySurface": "mobile"', '"primarySurface": "kiosk"'),
                 "the settings list no surfaces": good.replace(listed, ""),
                 "a layout for the screen 'end', which does not exist": good.replace("</template>\n</div>\n" + checks.EDIT_ABOVE, layout.format(back).replace('data-for="done"', 'data-for="end"') + checks.EDIT_ABOVE),
                 "a layout for the surface 'kiosk', which is not listed": good.replace("</template>\n</div>\n" + checks.EDIT_ABOVE, layout.format(back).replace('data-surface="desktop"', 'data-surface="kiosk"') + checks.EDIT_ABOVE),
                 "two layouts of 'done' for desktop": good.replace("</template>\n</div>\n" + checks.EDIT_ABOVE, "</template>\n" + layout.format(back) + layout.format(back) + checks.EDIT_ABOVE)}
        for expected, html in cases.items():
            with self.subTest(expected):
                self.assertNotEqual(good, html)
                self.assertIn(expected, checks.frame_problems(html))
                v2.write_text(html, encoding="utf-8")
                self.assertIn("D24", self.failed())

    def test_every_persona_walks_the_primary_surface(self) -> None:
        v1 = self.d / "prototype" / "v1.html"
        end = "</template>\n</div>\n" + checks.EDIT_ABOVE
        layout = ('</template>\n<template data-surface="desktop" data-for="done"><div class="s-title test-moment">All set</div>'
                  '<a data-target="home" data-go="start">Home</a></template>\n</div>\n' + checks.EDIT_ABOVE)
        html = v1.read_text(encoding="utf-8").replace(end, layout).replace('{"screen": "done", "lookTarget": "restart"', '{"screen": "done", "look": "All set"')
        on_desktop = html.replace('"primarySurface": "mobile"', '"primarySurface": "desktop"')
        # Sofia taps restart, which only the shared screen has.
        self.assertIn("sofia step 3: no element 'restart' on done", checks.walk_problems(on_desktop))
        self.assertEqual([], checks.walk_problems(html))
        fixed = on_desktop.replace('{"screen": "done", "tapTarget": "restart"', '{"screen": "done", "tapTarget": "home"')
        self.assertEqual([], checks.walk_problems(fixed))
        v1.write_text(on_desktop, encoding="utf-8")
        self.assertIn("D21", self.failed())

    def test_a_walk_that_does_not_fit_the_screens_fails(self) -> None:
        v1 = self.d / "prototype" / "v1.html"
        good = v1.read_text(encoding="utf-8")
        self.assertEqual([], checks.walk_problems(good))
        cases = {"no element 'go-on' on start": ('"tapTarget": "continue", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"',
                                                 '"tapTarget": "go-on", "say": "Fine.", "mood": "ok"},\n    {"screen": "done", "look"'),
                 "no element 'back' on done": ('"lookTarget": "restart"', '"lookTarget": "back"'),
                 "leads to done, but the next step is on start": ('{"screen": "done", "tapTarget": "restart"',
                                                                  '{"screen": "start", "tapTarget": "continue"'),
                 "name what is tapped in tapTarget, not tap": ('{"screen": "done", "tapTarget": "restart"',
                                                            '{"screen": "done", "tap": "Start again"'),
                 "the data-target 'restart' is on 2 elements of done": (
                     '<button class="btn secondary" data-target="restart" data-go="start">Start again</button>',
                     '<button class="btn secondary" data-target="restart" data-go="start">Start again</button>'
                     '<a data-target="restart" data-go="start">Restart</a>')}
        for expected, (old, new) in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(1, good.count(old))
                v1.write_text(good.replace(old, new), encoding="utf-8")
                self.assertIn(expected, " ".join(checks.walk_problems(v1.read_text(encoding="utf-8"))))
                self.assertIn("D21", self.failed())

    def test_a_tap_on_a_button_with_no_text_or_repeated_text_fits(self) -> None:
        v1 = self.d / "prototype" / "v1.html"
        html = v1.read_text(encoding="utf-8").replace(
            '<button class="btn secondary" data-target="restart" data-go="start">Start again</button>',
            '<button class="btn secondary" data-target="close" data-go="done">Start again</button>'
            '<button aria-label="Start again" data-target="restart" data-go="start"><svg viewBox="0 0 8 8"></svg></button>')
        self.assertEqual(1, html.count('data-target="close"'))
        self.assertEqual([], checks.walk_problems(html))

    def test_elements_left_open_end_where_the_browser_ends_them(self) -> None:
        # <li> with no </li>: the browser ends each item where the next starts, and the list ends them all.
        v1 = self.d / "prototype" / "v1.html"
        html = v1.read_text(encoding="utf-8").replace(
            '<button class="btn secondary" data-target="restart" data-go="start">Start again</button>',
            '<ul><li data-target="stay" data-go="done">Stay<li data-target="restart" data-go="start">Start again</ul>'
            '<p>After the list</span></p>')
        self.assertEqual([], checks.walk_problems(html))
        parser = checks._Screens()
        parser.feed(html)
        items = {e.target: e for e in parser.screens["done"] if e.target}
        self.assertEqual(("stay", "done"), (items["stay"].shown_text({}), items["stay"].go))
        self.assertEqual("start", items["restart"].go)

    def state_version(self, steps: str, continues: str = CONTINUES) -> str:
        """v2 with a flight to pick on the start screen, and a Continue whose screen depends on the pick."""
        html = (self.d / "prototype" / "v2.html").read_text(encoding="utf-8")
        old = '<button class="btn" data-target="continue" data-go="done">Continue</button>'
        self.assertEqual(1, html.count(old))
        walk = '[{"id": "marco", "name": "Marco", "score": 7, "steps": [' + steps + "]}]"
        return html.replace(old, PICKS + continues).replace(
            '<script type="application/json" id="persona-walkthroughs">\n[]\n',
            '<script type="application/json" id="persona-walkthroughs">\n' + walk + "\n")

    def test_the_walk_follows_the_state_the_taps_set(self) -> None:
        pick, cont = '{"screen": "start", "tapTarget": "pick-1046", "mood": "ok"}', '{"screen": "start", "tapTarget": "continue", "mood": "ok"}'
        done = '{"screen": "done", "look": "All set", "mood": "ok"}'
        self.assertEqual([], checks.walk_problems(self.state_version(", ".join([pick, cont, done]))))
        # The other flight leads back to the start, and shows that it is full.
        full = ['{"screen": "start", "tapTarget": "pick-1050", "mood": "ok"}', '{"screen": "start", "look": "Full", "mood": "hesitate"}',
                cont, '{"screen": "start", "look": "Full", "mood": "stuck"}']
        self.assertEqual([], checks.walk_problems(self.state_version(", ".join(full))))
        cases = {"marco step 1: 'continue' is hidden on start at this step": ", ".join([cont, done]),
                 "marco step 2: leads to start, but the next step is on done": ", ".join([pick.replace("1046", "1050"), cont, done]),
                 "marco step 2: 'Full' is not on start": ", ".join([pick, '{"screen": "start", "look": "Full", "mood": "ok"}'])}
        for expected, steps in cases.items():
            with self.subTest(expected=expected):
                self.assertIn(expected, " ".join(checks.walk_problems(self.state_version(steps))))
        twice = ('<button class="btn" data-target="continue" data-go="done" data-show="flight=1046">Continue</button>'
                 '<button class="btn" data-target="continue" data-go="start">Continue</button>')
        self.assertIn("the data-target 'continue' is on 2 elements of start that can show at once",
                      " ".join(checks.walk_problems(self.state_version(", ".join([pick, cont, done]), twice))))
        nested = ('<div data-show="flight=1046"><button class="btn" data-target="continue" data-go="done">Continue</button></div>'
                  '<button class="btn" data-target="continue" data-go="start" data-show="flight=1050">Continue</button>')
        self.assertEqual([], checks.walk_problems(self.state_version(", ".join([pick, cont, done]), nested)))

    def test_a_look_reads_the_values_the_screen_binds(self) -> None:
        # The shell writes a data-bind's value in place of its content, so a look can quote it.
        html = self.state_version('{"screen": "start", "look": "For 2 people", "mood": "ok"}').replace(
            '<p class="pill bad" data-show="flight=1050">Full</p>', '<p class="pill bad" data-show="flight=1050">Full</p><p>For <b data-bind="qty">many</b> people</p>')
        self.assertEqual([], checks.walk_problems(html))
        # After a tap, the value the tap set.
        stepped = html.replace('data-target="pick-1046" data-set="flight=1046"', 'data-target="pick-1046" data-set="flight=1046" data-inc="qty"').replace(
            '{"screen": "start", "look": "For 2 people", "mood": "ok"}',
            '{"screen": "start", "tapTarget": "pick-1046", "mood": "ok"}, {"screen": "start", "look": "For 3 people", "mood": "ok"}')
        self.assertEqual([], checks.walk_problems(stepped))
        # The text written inside the data-bind is never shown.
        self.assertIn("marco step 1: 'For many people' is not on start",
                      " ".join(checks.walk_problems(html.replace('"look": "For 2 people"', '"look": "For many people"'))))

    def test_the_state_must_be_written_as_the_shell_reads_it(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = self.state_version('{"screen": "start", "mood": "ok"}')
        self.assertEqual([], checks.state_problems(good))
        cases = {"data-show='!flight=1050' is not key=value": ('data-show="flight=1050">Full', 'data-show="!flight=1050">Full'),
                 "data-show='flight' is not key=value": ('data-show="flight=1050">Full', 'data-show="flight">Full'),
                 "data-set='flight' is not key=value pairs": ('data-set="flight=1046"', 'data-set="flight"'),
                 "nothing sets 'seat', which a data-show or a data-bind reads": ('data-show="flight=1050">Full', 'data-show="seat=1">Full'),
                 "the starting value of 'qty' is not text, a number, or true or false": ('"stateDefaults": { "qty": 2 }', '"stateDefaults": { "qty": null }'),
                 "stateDefaults is not an object": ('"stateDefaults": { "qty": 2 }', '"stateDefaults": [2]'),
                 "the settings have state, which the shell no longer reads": ('"stateDefaults": { "qty": 2 }', '"state": { "qty": 2 }'),
                 "nothing sets 'seat', which a data-show or a data-bind reads": ('data-show="flight=1050">Full', 'data-show="flight=1050">Full <b data-bind="seat"></b>')}
        for expected, (old, new) in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(1, good.count(old))
                v2.write_text(good.replace(old, new), encoding="utf-8")
                self.assertIn(expected, " ".join(checks.state_problems(v2.read_text(encoding="utf-8"))))
                self.assertIn("D26", self.failed())
        # A key a stepper or the starting state sets is set.
        stepped = good.replace('data-show="flight=1050">Full', 'data-show="qty=0">Full')
        self.assertEqual([], checks.state_problems(stepped))
        # So is a key that a screen's initialScreenStates starts.
        seat = good.replace('data-show="flight=1050">Full', 'data-show="seat=1">Full')
        self.assertEqual([], checks.state_problems(seat.replace('"initialScreenStates": {}', '"initialScreenStates": {"start": {"seat": "1"}}')))
        flows = {"initialScreenStates names 'nowhere', which is not a screen": '"initialScreenStates": {"nowhere": {"flight": "1046"}}',
                 "the value of 'flight' for 'start' in initialScreenStates is not text": '"initialScreenStates": {"start": {"flight": [1]}}',
                 "initialScreenStates is not an object of objects": '"initialScreenStates": {"start": "1046"}'}
        for expected, new in flows.items():
            with self.subTest(expected=expected):
                self.assertIn(expected, " ".join(checks.state_problems(good.replace('"initialScreenStates": {}', new))))

    def test_the_flow_board_shows_the_test_moment(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = self.state_version('{"screen": "start", "mood": "ok"}')
        self.assertEqual([], checks.test_moment_problems(good))
        # The tested element shows only for one flight: at the starting values, the Flow board hides it.
        old = '<div class="s-title test-moment">All set</div>'
        self.assertEqual(1, good.count(old))
        hidden = good.replace(old, '<div data-show="flight=1046"><div class="s-title test-moment">All set</div></div>')
        self.assertIn("on the Flow board, 'done' hides its test-moment elements", " ".join(checks.test_moment_problems(hidden)))
        v2.write_text(hidden, encoding="utf-8")
        self.assertIn("D27", self.failed())
        shown = hidden.replace('"initialScreenStates": {}', '"initialScreenStates": {"done": {"flight": "1046"}}')
        self.assertEqual([], checks.test_moment_problems(shown))
        self.assertEqual({"qty": 2, "flight": "1046"}, checks.initial_state(shown, "done"))
        self.assertEqual({"qty": 2}, checks.initial_state(shown, "start"))
        v2.write_text(shown, encoding="utf-8")
        self.assertNotIn("D27", self.failed())

    def test_a_walk_starts_at_its_first_screens_initial_values(self) -> None:
        # A walk that starts on the start screen, past the pick, sees what that screen opens with.
        steps = '{"screen": "start", "tapTarget": "continue", "mood": "ok"}, {"screen": "done", "look": "All set", "mood": "ok"}'
        html = self.state_version(steps)
        self.assertIn("marco step 1: 'continue' is hidden on start at this step", " ".join(checks.walk_problems(html)))
        opened = html.replace('"initialScreenStates": {}', '"initialScreenStates": {"start": {"flight": "1046"}}')
        self.assertEqual([], checks.walk_problems(opened))
        # Only the first screen's values count: a later screen's entry does not change the walk.
        later = html.replace('"initialScreenStates": {}', '"initialScreenStates": {"done": {"flight": "1046"}}')
        self.assertIn("marco step 1: 'continue' is hidden on start at this step", " ".join(checks.walk_problems(later)))

    def test_the_shell_and_the_checks_read_the_state_alike_in_python(self) -> None:
        self.assertTrue(checks.matches("qty=2", {"qty": 2}))
        self.assertTrue(checks.matches(" open = 1 ", {"open": "1"}))
        self.assertTrue(checks.matches("open=true", {"open": True}))
        self.assertFalse(checks.matches("open=1", {}))
        self.assertFalse(checks.matches("open", {"open": "1"}))
        self.assertEqual({"a": "1", "b": "x", "n": 1}, checks.act({"set": "a=1; b=x", "inc": "n"}, {"n": "2"}))
        self.assertEqual({"n": 0}, checks.act({"dec": "n"}, {"n": 0}))
        self.assertTrue(checks.apart(("a=1",), ("b=2", "a=2")))
        self.assertFalse(checks.apart(("a=1",), ("b=2",)))

    @unittest.skipUnless(NODE, "node not installed")
    def test_the_shell_and_the_checks_read_the_state_alike(self) -> None:
        # The shell's own rules, between its state markers, run in node on every case the checks run on.
        shell = checks.shell_html()
        rules = shell[shell.index("/* state:begin */"): shell.index("/* state:end */")]
        cases = state_cases()
        result = subprocess.run([NODE, "-e", STATE_RUNNER], input=json.dumps({"rules": rules, "cases": cases}),
                                capture_output=True, text=True, check=False)
        self.assertEqual(0, result.returncode, result.stderr)
        found = json.loads(result.stdout)
        expected = state_expected(cases)
        self.assertEqual(len(expected), len(found))
        for case, want, got in zip(cases, expected, found):
            self.assertEqual(want, got, case)

    def test_the_shell_labels_are_all_listed_and_used(self) -> None:
        for ref in (checks.SHELL_REF, checks.COMPARE_REF):
            with self.subTest(ref.name):
                labels, shell = checks.shell_strings(ref), checks.shell_html(ref)
                used = set(re.findall(r'\bt\("(\w+)"', shell))
                self.assertTrue(used)
                self.assertEqual(set(), used - set(labels), "a label the page uses is not in STRINGS")
                self.assertEqual(set(), set(labels) - used, "a label in STRINGS is never used")

    def test_translated_labels_must_be_whole_and_keep_the_language(self) -> None:
        v2 = self.d / "prototype" / "v2.html"
        good = v2.read_text(encoding="utf-8")
        labels = checks.shell_strings()
        whole = {k: "訳 " + " ".join("{%s}" % n for n in sorted(checks._placeholders(v))) for k, v in labels.items()}

        def ja(value: object, lang: str = "ja") -> str:
            return good.replace('"lang": "en",', f'"lang": "{lang}",').replace('"strings": {}', '"strings": ' + json.dumps(value, ensure_ascii=False))

        self.assertEqual([], checks.label_problems(ja(whole), labels))
        self.assertEqual([], checks.label_problems(ja({}, "en-GB"), labels))
        cases = {"leaves out: back": ja({k: v for k, v in whole.items() if k != "back"}),
                 "keys the shell does not have: extra": ja({**whole, "extra": "x"}),
                 "changes the {placeholders} of: step": ja({**whole, "step": "ステップ {n}"}),
                 "lang is ja, but strings is empty": ja({}),
                 "the settings block is not a JSON object": good.replace('"strings": {}', "strings: { back: '戻る' }"),
                 "strings is not an object of strings": good.replace('"strings": {}', '"strings": {"back": 1}'),
                 "lang is missing": good.replace('"lang": "en",', "")}
        for expected, html in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, " ".join(checks.label_problems(html, labels)))
                v2.write_text(html, encoding="utf-8")
                self.assertIn("D22", self.failed())
        self.assertIn("lang is ja, but v1's is en", " ".join(checks.label_problems(ja(whole), labels, "en")))
        fixed = {**whole, "back": "前へ"}  # a later version may fix a translation
        self.assertEqual([], checks.label_problems(ja(fixed), labels, "ja"))

    def test_the_compare_page_labels_are_checked(self) -> None:
        compare = self.d / "prototype" / "compare.html"
        page = checks.shell_html(checks.COMPARE_REF)
        compare.write_text(page, encoding="utf-8")
        self.assertNotIn("D22", self.failed())
        compare.write_text(page.replace('"lang": "en",', '"lang": "ja",'), encoding="utf-8")
        self.assertIn("D22", self.failed())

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
