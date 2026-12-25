"""Deterministic checks on a workspace after a Discovery run.

Mechanical checks (D, N, T) test that the method ran: artifacts, order, and
format. Outcome checks (O) grade the result against the sample's facilitator
notes. Every check returns pass or fail with a short detail.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
HANDOFF = SKILLS / "discovery-handoff" / "SKILL.md"
SHELL_REF = SKILLS / "discovery-prototype" / "references" / "prototype-shell.md"
COMPARE_REF = SKILLS / "discovery-prototype" / "references" / "prototype-compare.md"
BRIEF_LIMIT = 200_000
EDIT_BELOW = "<!-- ============================== EDIT BELOW ============================== -->"
EDIT_ABOVE = "<!-- ============================== EDIT ABOVE ============================== -->"


@dataclass
class Check:
    id: str
    name: str
    passed: bool
    detail: str = ""


def required_artifacts() -> list[str]:
    """Paths from the Handoff skill's required-artifact table, minus the codebase-only row."""
    text = HANDOFF.read_text(encoding="utf-8")
    section = text.split("### Step 1:", 1)[1].split("### Step 2:", 1)[0]
    rows = re.findall(r"^\| (.+?) \| `([^`]+)` \| [a-z-]+ \|$", section, re.M)
    return [path for label, path in rows if "codebase" not in label.lower()]


def brief_sections() -> list[str]:
    text = HANDOFF.read_text(encoding="utf-8")
    template = text.split("## Output", 1)[1].split("## Lessons Learned", 1)[0]
    return re.findall(r"^## \d+\. (.+)$", template, re.M)


def shell_html(ref: Path = SHELL_REF) -> str:
    match = re.search(r"````html\n(.*?)````", ref.read_text(encoding="utf-8"), re.S)
    assert match, f"{ref.name} has no HTML code block"
    return match.group(1)


def shell_strings(ref: Path = SHELL_REF) -> dict[str, str]:
    """A shell's own labels (const STRINGS in its script), by key, in English."""
    m = re.search(r"const STRINGS = (\{.*?\n  \});", shell_html(ref), re.S)
    return json.loads(m.group(1)) if m else {}


NOT_JSON = object()  # a data block that is there but cannot be read as JSON


def data_block(html: str, block_id: str) -> object:
    """The JSON in a page's <script type="application/json"> block with this id: None when there is none, NOT_JSON when it cannot be read."""
    m = re.search(rf'<script\b[^>]*\bid="{re.escape(block_id)}"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    if not re.search(r'\btype="application/json"', m.group(0)[: m.group(0).index(">")]):
        return NOT_JSON
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return NOT_JSON


def settings(html: str) -> object:
    """A prototype's or a compare page's settings block, as data_block reads it."""
    for block_id in ("prototype-settings", "compare-settings"):
        if (value := data_block(html, block_id)) is not None:
            return value
    return None


def setting(html: str, key: str) -> tuple[bool, object]:
    """One key of a page's settings: (found, value)."""
    block = settings(html)
    return (key in block, block.get(key)) if isinstance(block, dict) else (False, None)


def _csp_hash(script: str) -> str:
    """The Content-Security-Policy source for an inline script, after the browser's line-ending normalization."""
    digest = hashlib.sha256(script.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")).digest()
    return "'sha256-" + base64.b64encode(digest).decode("ascii") + "'"


def script_problems(html: str) -> list[str]:
    """Scripts on a page that its Content-Security-Policy would block: the shell's script copied with a change."""
    policy = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)"', html)
    allowed = re.search(r"(?:^|;)\s*script-src([^;]*)", policy.group(1)).group(1).split() if policy and "script-src" in policy.group(1) else []
    problems = []
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, re.S):
        if re.search(r'\btype="application/json"', m.group(1)):
            continue
        if _csp_hash(m.group(2)) not in allowed:
            problems.append("its script differs from the shell's, so the browser blocks it")
    return problems


def _placeholders(text: str) -> set[str]:
    return set(re.findall(r"\{(\w+)\}", text))


def label_problems(html: str, defaults: dict[str, str], first_lang: str | None = None) -> list[str]:
    """What is wrong with a page's lang and its translated shell labels, against the shell's STRINGS."""
    block = settings(html)
    if block is NOT_JSON or (block is not None and not isinstance(block, dict)):
        return ["the settings block is not a JSON object"]
    found, lang = setting(html, "lang")
    if not found or not isinstance(lang, str) or not lang:
        return ["lang is missing"]
    labels = setting(html, "strings")[1] or {}
    if not isinstance(labels, dict) or not all(isinstance(v, str) for v in labels.values()):
        return ["strings is not an object of strings"]
    problems = []
    if first_lang is not None and lang != first_lang:
        problems.append(f"lang is {lang}, but v1's is {first_lang}")
    if not labels and not lang.lower().startswith("en"):
        problems.append(f"lang is {lang}, but strings is empty")
    unknown = sorted(set(labels) - set(defaults))
    if unknown:
        problems.append("strings has keys the shell does not have: " + ", ".join(unknown[:5]))
    missing = sorted(set(defaults) - set(labels))
    if labels and missing:
        problems.append("strings leaves out: " + ", ".join(missing[:5]))
    changed = sorted(k for k, v in labels.items() if k in defaults and _placeholders(v) != _placeholders(defaults[k]))
    if changed:
        problems.append("strings changes the {placeholders} of: " + ", ".join(changed[:5]))
    return problems


def outside_edit_region(html: str) -> str:
    if html.count(EDIT_BELOW) != 1 or html.count(EDIT_ABOVE) != 1:
        return ""
    outside = html[: html.index(EDIT_BELOW)] + html[html.index(EDIT_ABOVE) + len(EDIT_ABOVE):]
    return "\n".join(line.rstrip() for line in outside.strip().splitlines())  # ignore trailing whitespace


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
MOODS = {"ok", "hesitate", "stuck", "gave-up"}
# Elements whose end tag HTML lets you leave out: which open element a new one ends, and the elements it stops at.
IMPLIED_END = {"li": ("li",), "dt": ("dt", "dd"), "dd": ("dt", "dd"), "option": ("option",),
               "tr": ("tr",), "td": ("td", "th"), "th": ("td", "th")}
IMPLIED_SCOPE = {"li": ("ul", "ol", "menu"), "dt": ("dl",), "dd": ("dl",), "option": ("select", "datalist", "optgroup"),
                 "tr": ("table", "thead", "tbody", "tfoot"), "td": ("tr", "table"), "th": ("tr", "table")}


def _norm(text: str) -> str:
    """Text as the persona replay compares it: no double quotes, straight apostrophes, single spaces, lower case."""
    text = re.sub(r"[\u201c\u201d\"]", "", text).replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", text).strip().lower()


# The rules of the screens' state, as the shell's script reads them (between its state:begin and state:end
# markers). A test runs both on the same cases.

def _pair(spec: str) -> tuple[str, str] | None:
    """A key=value pair, as the shell's pair() reads it: split at the first "=", both sides trimmed."""
    key, eq, value = str(spec).partition("=")
    return (key.strip(), value.strip()) if eq else None


def _pairs(spec: str) -> list[tuple[str, str]]:
    """The pairs of a data-set, split by ";", as the shell's pairs() reads them."""
    return [p for p in (_pair(x) for x in str(spec).split(";")) if p and p[0]]


def _js_text(value: object) -> str:
    """A state value as JavaScript's String() writes it: true and false, and a whole number without ".0"."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e21:
        return str(int(value))
    return str(value)


def matches(spec: str, st: dict) -> bool:
    """A data-show condition holds: the value is set, and as text it is the condition's value."""
    p = _pair(spec)
    value = st.get(p[0]) if p else None
    return value is not None and _js_text(value) == p[1]


def bind_text(key: str, st: dict) -> str:
    """What data-bind shows, as the shell's bindText() writes it: the value as text; nothing for a value never set, an object, or a list."""
    value = st.get(str(key).strip())
    return "" if value is None or isinstance(value, (dict, list)) else _js_text(value)


def state_keys(name: str) -> list[str]:
    """The keys of the state a data-show's key or a data-bind reads, as the shell's stateKeys() finds them."""
    key = str(name).strip()
    return [key] if key else []


def shown(conds: tuple, st: dict) -> bool:
    """Every condition on an element and on its ancestors holds."""
    return all(matches(c, st) for c in conds)


def apart(a: tuple, b: tuple) -> bool:
    """Two elements never show at once: a condition of each names one key with two values."""
    return any(p and q and p[0] == q[0] and p[1] != q[1] for p in map(_pair, a) for q in map(_pair, b))


def act(fx: dict, st: dict) -> dict:
    """A tap on a copy of the state: its data-set first, then its data-inc and data-dec; a non-number counts as 0."""
    nxt = dict(st)

    def num(key: str) -> float:
        value = nxt.get(key)
        return value if isinstance(value, (int, float)) and not isinstance(value, bool) else 0

    if fx.get("set") is not None:
        for key, value in _pairs(fx["set"]):
            nxt[key] = value
    if fx.get("inc") is not None:
        nxt[fx["inc"]] = num(fx["inc"]) + 1
    if fx.get("dec") is not None:
        nxt[fx["dec"]] = max(0, num(fx["dec"]) - 1)
    return nxt


@dataclass
class Element:
    """An element of a screen template, as the shell and the persona replay see it."""
    go: str | None  # the data-go of the element or its nearest ancestor
    target: str | None
    shows: tuple = ()  # the data-show conditions of the element and its ancestors
    fx: dict | None = None  # the data-set, data-inc, and data-dec of the element or its nearest ancestor
    chunks: tuple = ()  # its text, piece by piece, each with the data-show conditions around it; ("bind", key) for a data-bind
    own: dict | None = None  # its own data-show, data-set, data-inc, data-dec, and data-bind
    test: bool = False  # it has class="test-moment"

    def shown_text(self, st: dict) -> str:
        """Its text in a state, less what a data-show hides, as the shell's textIn() reads it once the screen is drawn:
        a data-bind shows the state's value in place of its content."""
        return _norm("".join(bind_text(d[1], st) if isinstance(d, tuple) else d for d, conds in self.chunks if shown(conds, st)))


class _Screens(HTMLParser):
    """Every element of each screen template: its text, where a tap on it goes, its data-target, and its state."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.screens: dict[str, list[Element]] = {}
        self.screen: str | None = None
        self.stack: list[dict] = []
        self.test_screens: set[str] = set()  # the screens with data-test-moment

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if tag == "template" and ("data-screen" in a or ("data-for" in a and "data-surface" in a)):
            if "data-screen" in a and "data-test-moment" in a:
                self.test_screens.add(a.get("id") or "")
            # A surface's own layout of a screen is kept as "screen@surface".
            key = a.get("id") or "" if "data-screen" in a else f'{a.get("data-for") or ""}@{a.get("data-surface") or ""}'
            self.screen, self.stack = key, []
            self.screens[self.screen] = []
        elif self.screen is not None and tag not in VOID:
            # As the browser does: an <li>, <td>, or <option> left open ends where the next one starts.
            for open_tag in IMPLIED_END.get(tag, ()):
                if self._open(open_tag, stop=IMPLIED_SCOPE[tag]):
                    self._close(open_tag)
                    break
            parent = self.stack[-1] if self.stack else None
            shows = (parent["shows"] if parent else ()) + ((a.get("data-show") or "",) if "data-show" in a else ())
            fx = {k: (a.get(f"data-{k}") or "") if f"data-{k}" in a else (parent["fx"][k] if parent else None)
                  for k in ("set", "inc", "dec")}
            self.stack.append({"tag": tag, "go": a.get("data-go") or (parent["go"] if parent else None),
                               "target": a.get("data-target"), "text": [], "shows": shows, "fx": fx,
                               "own": {k: a.get(k) or "" for k in ("data-show", "data-set", "data-inc", "data-dec", "data-bind") if k in a},
                               "test": "test-moment" in (a.get("class") or "").split(), "bind": "data-bind" in a})
            if "data-bind" in a and not any(e["bind"] for e in self.stack[:-1]):
                # The shell replaces a data-bind's content with the value: it and its ancestors show the value instead.
                for e in self.stack:
                    e["text"].append((("bind", a.get("data-bind") or ""), shows))

    def _open(self, tag: str, stop: tuple[str, ...]) -> bool:
        for e in reversed(self.stack):
            if e["tag"] == tag:
                return True
            if e["tag"] in stop:
                return False
        return False

    def _close(self, tag: str) -> None:
        """End the innermost open element with this tag, and every element still open inside it."""
        while self.stack:
            e = self.stack.pop()
            self.screens[self.screen].append(Element(e["go"], e["target"], e["shows"], e["fx"], tuple(e["text"]), e["own"], e["test"]))
            if e["tag"] == tag:
                return

    def handle_endtag(self, tag: str) -> None:
        if self.screen is None:
            return
        if tag == "template":
            self._close("template")
            self.screen = None
        elif tag not in VOID and any(e["tag"] == tag for e in self.stack):  # a stray end tag closes nothing
            self._close(tag)

    def handle_data(self, data: str) -> None:
        conds = self.stack[-1]["shows"] if self.stack else ()  # the conditions around this text
        bound = next((i for i, e in enumerate(self.stack) if e["bind"]), None)
        # Text inside a data-bind is replaced by the value: only the elements inside it, which the shell removes, keep it.
        for e in self.stack[(bound + 1 if bound is not None else 0):]:
            e["text"].append((data, conds))


def walkthroughs(html: str) -> list | None:
    """The walkthroughs list of a prototype version; None when the block is missing or not a JSON list."""
    value = data_block(html, "persona-walkthroughs")
    return value if isinstance(value, list) else None


def walk_problems(html: str) -> list[str]:
    """Steps that do not fit the screens, the way the Personas view checks them."""
    walks = walkthroughs(html)
    if walks is None:
        return ["the persona-walkthroughs block is missing or not a JSON list"]
    parser = _Screens()
    parser.feed(html)
    layouts = parser.screens
    screens = {k: v for k, v in layouts.items() if "@" not in k}
    surface = surface_settings(html)[1]

    def elements(screen: str) -> list:
        return layouts.get(f"{screen}@{surface}", screens.get(screen, []))

    def find(screen: str, text: str, state: dict) -> bool:
        want = _norm(text)
        return any(want in e.shown_text(state) for e in elements(screen) if shown(e.shows, state))

    def targets(screen: str, target: str, state: dict | None = None) -> list:
        return [e for e in elements(screen) if e.target == target and (state is None or shown(e.shows, state))]

    def missing(where: str, screen: str, target: str) -> str:
        if targets(screen, target):
            return f"{where}: {target!r} is hidden on {screen} at this step: its data-show does not match the values after the earlier taps"
        return f"{where}: no element {target!r} on {screen}"

    problems = []
    for screen, found in layouts.items():
        ids = [e for e in found if e.target]
        for target in sorted({e.target for e in ids}):
            same = [e for e in ids if e.target == target]
            if any(not apart(a.shows, b.shows) for i, a in enumerate(same) for b in same[i + 1:]):
                problems.append(f"the data-target {target!r} is on {len(same)} elements of {screen} that can show at once")
    for w in walks:
        steps = w.get("steps") or []
        # Replayed from its first step, at the values that screen opens with, as the Personas view does.
        state = initial_state(html, steps[0].get("screen", "") if steps else "")
        for i, st in enumerate(steps):
            where, screen = f"{w.get('id')} step {i + 1}", st.get("screen", "")
            nxt = steps[i + 1].get("screen") if i + 1 < len(steps) else None
            if screen not in screens:
                problems.append(f"{where}: no screen {screen!r}")
                continue
            if st.get("mood") not in MOODS:
                problems.append(f"{where}: mood {st.get('mood')!r}")
            if "tap" in st:
                problems.append(f"{where}: name what is tapped in tapTarget, not tap")
            if st.get("lookTarget"):
                if not targets(screen, st["lookTarget"], state):
                    problems.append(missing(where, screen, st["lookTarget"]))
            elif st.get("look") and not find(screen, st["look"], state):
                problems.append(f"{where}: {st['look']!r} is not on {screen}")
            goes_to = screen
            if st.get("tapTarget"):
                tapped = targets(screen, st["tapTarget"], state)
                if not tapped:
                    problems.append(missing(where, screen, st["tapTarget"]))
                    continue
                goes_to = tapped[0].go if tapped[0].go in screens else screen
                state = act(tapped[0].fx or {}, state)
            if nxt is not None and nxt != goes_to:
                problems.append(f"{where}: leads to {goes_to}, but the next step is on {nxt}")
    return problems


def initial_state(html: str, screen: str) -> dict:
    """The values a screen opens with, on the Flow board or without its taps: the starting state, and its initialScreenStates."""
    flow = setting(html, "initialScreenStates")[1]
    own = flow.get(screen) if isinstance(flow, dict) else None
    return {**state_setting(html), **(own if isinstance(own, dict) else {})}


def test_moment_problems(html: str) -> list[str]:
    """A test moment screen whose class="test-moment" elements all stay hidden on the Flow board."""
    parser = _Screens()
    parser.feed(html)
    primary = surface_settings(html)[1]
    problems = []
    for sid in sorted(parser.test_screens):
        found = parser.screens.get(f"{sid}@{primary}", parser.screens.get(sid, []))
        tested = [e for e in found if e.test]
        if tested and not any(shown(e.shows, initial_state(html, sid)) for e in tested):
            problems.append(f"on the Flow board, {sid!r} hides its test-moment elements: set the values that show them in initialScreenStates")
    return problems


STATE_KEY = re.compile(r"[A-Za-z0-9_-]+")


def state_setting(html: str) -> dict:
    """The settings' stateDefaults, the starting values; {} when it is missing or not an object."""
    value = setting(html, "stateDefaults")[1]
    return dict(value) if isinstance(value, dict) else {}


def state_problems(html: str) -> list[str]:
    """What the shell cannot read in a version's state: a data-show or data-set that is not key=value,
    a starting value that is not text, a number, or true or false, the state setting the shell no longer reads, and a value
    of the state a data-show or a data-bind reads that nothing gives a start or sets."""
    parser = _Screens()
    parser.feed(html)
    problems = []
    found, value = setting(html, "stateDefaults")
    if found and not isinstance(value, dict):
        problems.append("stateDefaults is not an object")
    if setting(html, "state")[0]:
        problems.append("the settings have state, which the shell no longer reads: give the start values in stateDefaults")
    start = state_setting(html)
    problems += [f"the starting value of {k!r} is not text, a number, or true or false"
                 for k, v in start.items() if not isinstance(v, (str, int, float))]
    found, flow = setting(html, "initialScreenStates")
    screen_ids = {k for k in parser.screens if "@" not in k}
    if found and not (isinstance(flow, dict) and all(isinstance(v, dict) for v in flow.values())):
        problems.append("initialScreenStates is not an object of objects, by screen id")
    for sid, values in (flow.items() if isinstance(flow, dict) else ()):
        if sid not in screen_ids:
            problems.append(f"initialScreenStates names {sid!r}, which is not a screen")
        problems += [f"the value of {k!r} for {sid!r} in initialScreenStates is not text, a number, or true or false"
                     for k, v in (values.items() if isinstance(values, dict) else ()) if not isinstance(v, (str, int, float))]
    sets, reads = set(start) | {k for v in (flow.values() if isinstance(flow, dict) else ()) if isinstance(v, dict) for k in v}, set()
    for e in (e for found_elements in parser.screens.values() for e in found_elements):
        if "data-show" in e.own:
            p = _pair(e.own["data-show"])
            if not p or not STATE_KEY.fullmatch(p[0]):
                problems.append(f"data-show={e.own['data-show']!r} is not key=value")
            else:
                reads |= set(state_keys(p[0]))
        if "data-bind" in e.own:
            reads |= set(state_keys(e.own["data-bind"]))
        if "data-set" in e.own:
            parts = [x for x in e.own["data-set"].split(";") if x.strip()]
            if not parts or any(not (p := _pair(x)) or not STATE_KEY.fullmatch(p[0]) for x in parts):
                problems.append(f"data-set={e.own['data-set']!r} is not key=value pairs")
            sets |= {k for k, _ in _pairs(e.own["data-set"])}
        sets |= {e.own[a] for a in ("data-inc", "data-dec") if a in e.own}
    problems += [f"nothing sets {k!r}, which a data-show or a data-bind reads: give it a start in stateDefaults or initialScreenStates, or set it with a data-set" for k in sorted(reads - sets)]
    return list(dict.fromkeys(problems))


SETTINGS_BLOCKS = {"prototype-settings", "persona-walkthroughs"}
URL_ATTRS = {"src", "href", "srcset", "action", "formaction", "poster", "data", "background", "xlink:href"}
REMOTE = re.compile(r"^\s*(?:https?:|//)", re.I)
CSS_REMOTE = re.compile(r"""(?:url|image-set)\(\s*['"]?\s*(?:https?:|//)|@import\s*(?:url\(\s*)?['"]?\s*(?:https?:|//)""", re.I)


def _script_url(value: str) -> bool:
    """A javascript: URL as the browser reads it: leading spaces and controls ignored, tabs and newlines dropped."""
    return re.sub(r"[\t\n\r]", "", value).lstrip("\x00\x01\x02\x03\x04\x05\x06\x07\x08\x0b\x0c\x0e\x0f"
                                                  "\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f ").lower().startswith("javascript:")


class _Unsafe(HTMLParser):
    """What in an edit region loads from the web or runs a script of its own.

    The shell's Content-Security-Policy blocks every remote load, every iframe, object, and embed, and every
    script but the shell's own, whatever the spelling; this parser warns early about the plausible cases,
    so a version that would break in the browser fails the checks first.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.problems: list[str] = []
        self.blocks: list[str] = []
        self.in_style = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if tag == "script":
            if a.get("id") not in SETTINGS_BLOCKS or "src" in a:
                self.problems.append("a <script> that is not a settings block")
            elif a["id"] in self.blocks:
                self.problems.append(f'a second <script id="{a["id"]}">')
            else:
                self.blocks.append(a["id"])
                if (a.get("type") or "").strip().lower() != "application/json":
                    self.problems.append(f'the {a["id"]} block is a script, not <script type="application/json">')
        self.in_style = tag == "style"
        for name, value in attrs:
            value = value or ""
            if name.startswith("on"):
                self.problems.append(f"an {name}= attribute on <{tag}>")
            elif name in URL_ATTRS and any(REMOTE.match(u.split()[0]) for u in value.split(",") if u.split()):
                self.problems.append(f"a remote URL in {name} on <{tag}>: {value.strip()[:60]}")
            elif name in URL_ATTRS and _script_url(value):
                self.problems.append(f"a javascript: URL in {name} on <{tag}>")
            elif name == "style" and CSS_REMOTE.search(value):
                self.problems.append(f"a remote URL in the style of <{tag}>")

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        self.handle_starttag(tag, attrs)
        self.in_style = False

    def handle_endtag(self, tag: str) -> None:
        if tag == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_style and CSS_REMOTE.search(data):
            self.problems.append("a remote url(), image-set(), or @import in a <style>")


def unsafe_problems(html: str) -> list[str]:
    """Remote files and scripts of its own in a version's edit region; the shell outside it is D11's."""
    if html.count(EDIT_BELOW) != 1 or html.count(EDIT_ABOVE) != 1:
        return ["no single edit region"]
    region = html[html.index(EDIT_BELOW) + len(EDIT_BELOW): html.index(EDIT_ABOVE)]
    parser = _Unsafe()
    parser.feed(region)
    problems = parser.problems
    for block_id, kind in (("prototype-settings", dict), ("persona-walkthroughs", list)):
        value = data_block(region, block_id)
        if value is NOT_JSON or (value is not None and not isinstance(value, kind)):
            problems.append(f"the {block_id} block is not a JSON {'object' if kind is dict else 'list'}")
    return list(dict.fromkeys(problems))


FRAME_CLICKS = ("data-go", "data-set", "data-inc", "data-dec")
SURFACE_ID = re.compile(r"[a-z0-9][a-z0-9-]*")


def surface_settings(html: str) -> tuple[list[str], str]:
    """A version's surfaces from its settings: their ids, and the primary surface."""
    found, listed = setting(html, "surfaces")
    ids = [str(x.get("id")) for x in listed if isinstance(x, dict) and x.get("id")] if found and isinstance(listed, list) else []
    primary = setting(html, "primarySurface")[1]
    primary = primary if primary in ids else (ids[0] if ids else "")
    return ids, primary


class _Frames(HTMLParser):
    """Each frame template of an edit region: its size, its slots, its clicks, and its CSS; and the screens with a <style>."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.frames: list[dict] = []
        self.frame: dict | None = None
        self.depth = 0
        self.in_style = False
        self.screen: str | None = None
        self.screen_styles: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if tag == "template":
            if self.frame is not None or self.screen is not None:
                self.depth += 1
            elif "data-frame" in a:
                self.frame = {"id": a.get("data-frame") or "", "width": a.get("data-width"), "height": a.get("data-height"),
                              "slots": 0, "clicks": [], "shows": [], "css": [], "media": []}
                self.frames.append(self.frame)
            elif "data-screen" in a or "data-for" in a:
                self.screen = a.get("id") or a.get("data-for") or ""
            return
        if self.screen is not None:
            if tag == "style":
                self.screen_styles.append(self.screen)
            return
        if self.frame is None:
            return
        if "data-screen-slot" in a:
            self.frame["slots"] += 1
        self.frame["clicks"] += [f"{n} on <{tag}>" for n in FRAME_CLICKS if n in a]
        self.frame["shows"] += [f"data-show on <{tag}>"] if "data-show" in a else []
        self.in_style = tag == "style"
        if tag == "style" and (a.get("media") or "").strip().lower() not in ("", "all"):
            self.frame["media"].append(a["media"].strip())

    def handle_endtag(self, tag: str) -> None:
        if tag == "template" and (self.frame is not None or self.screen is not None):
            if self.depth:
                self.depth -= 1
            else:
                self.frame = self.screen = None
        if tag == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.frame is not None and self.in_style:
            self.frame["css"].append(data)


def frame_problems(html: str) -> list[str]:
    """What is wrong with a version's frame templates, which the shell draws each screen in."""
    if html.count(EDIT_BELOW) != 1 or html.count(EDIT_ABOVE) != 1:
        return ["no single edit region"]
    region = html[html.index(EDIT_BELOW) + len(EDIT_BELOW): html.index(EDIT_ABOVE)]
    parser = _Frames()
    parser.feed(region)
    problems, ids = [], [f["id"] for f in parser.frames]
    surfaces = surface_settings(html)[0]
    if not surfaces:
        return problems + ["the settings list no surfaces"]
    problems += [f"the surface id {sid!r} is not lowercase letters, digits, and hyphens" for sid in surfaces if not SURFACE_ID.fullmatch(sid)]
    problems += [f"the surface id {sid!r} is a view's name" for sid in surfaces if sid in ("flow", "replay")]
    problems += [f"the surface {sid!r} is listed twice" for sid in dict.fromkeys(surfaces) if surfaces.count(sid) > 1]
    if setting(html, "primarySurface")[1] not in surfaces:
        problems.append("primarySurface is not one of the surfaces")
    problems += [f"no {fid} frame template" for fid in dict.fromkeys(surfaces) if fid not in ids]
    problems += [f"{fid} has more than one frame template" for fid in dict.fromkeys(surfaces) if ids.count(fid) > 1]
    problems += [f"a frame template the shell does not use: {fid!r}" for fid in dict.fromkeys(ids) if fid not in surfaces]
    markup = re.sub(r"<!--.*?-->", "", region, flags=re.S)
    screen_ids = set(re.findall(r'<template\b[^>]*\bdata-screen\b[^>]*\bid="([^"]*)"', markup)
                     + re.findall(r'<template\b[^>]*\bid="([^"]*)"[^>]*\bdata-screen\b', markup))
    pairs = re.findall(r'<template\b(?=[^>]*\bdata-for="([^"]*)")(?=[^>]*\bdata-surface="([^"]*)")[^>]*>', markup)
    problems += [f"a layout for the screen {sid!r}, which does not exist" for sid in dict.fromkeys(x for x, _ in pairs) if sid not in screen_ids]
    problems += [f"a layout for the surface {fid!r}, which is not listed" for fid in dict.fromkeys(y for _, y in pairs) if fid not in surfaces]
    problems += [f"two layouts of {sid!r} for {fid}" for sid, fid in dict.fromkeys(pairs) if pairs.count((sid, fid)) > 1]
    for f in parser.frames:
        if f["id"] not in surfaces:
            continue
        for side in ("width", "height"):
            if not re.fullmatch(r"[1-9]\d*", (f[side] or "").strip()):
                problems.append(f"the {f['id']} frame has no data-{side} in pixels")
        if f["slots"] != 1:
            problems.append(f"the {f['id']} frame has {f['slots']} data-screen-slot elements, not one")
        problems += [f"the {f['id']} frame has {c}: clicks go in the screens" for c in f["clicks"][:3]]
        problems += [f"the {f['id']} frame has {c}: what changes within a screen goes in the screens" for c in f["shows"][:3]]
        css = re.sub(r"/\*.*?\*/", "", "".join(f["css"]), flags=re.S)
        if re.search(r":root\b", css, re.I):
            problems.append(f"the {f['id']} frame's CSS uses :root, which matches nothing in its shadow root: use :host")
        page = sorted({name.lower() for sel in _selectors(css) for name in PAGE_ELEMENT.findall(sel)})
        if page:
            problems.append(f"the {f['id']} frame's CSS styles {' and '.join(page)}, which match nothing in its shadow root: use :host")
        if any(WINDOW_WIDTH.search(q) for q in re.findall(r"@media([^{]*)\{", css, re.I) + f["media"]):
            problems.append(f"the {f['id']} frame's CSS has an @media rule on the window's width, which does not follow the frame")
    problems += [f"the screen {sid!r} has a <style>: put its CSS in the frame templates" for sid in dict.fromkeys(parser.screen_styles)]
    return problems


# A media feature on the window's width, in either syntax: (max-width: 600px), (width <= 900px), (600px < width).
WINDOW_WIDTH = re.compile(r"(?:\(\s*(?:min-|max-)?(?:device-)?width\s*[:<>=]|[<>=]\s*(?:device-)?width\s*\))", re.I)
# html or body as an element in a selector: the page's own elements, which a shadow root does not hold.
PAGE_ELEMENT = re.compile(r"(?:^|[\s>+~(,])(html|body)(?=$|[\s.#:\[>+~,)])", re.I)


def _selectors(css: str) -> list[str]:
    """The selectors of a style sheet's rules, at any depth; not the preludes of at-rules or keyframe steps."""
    found, inside_keyframes, depth = [], [], 0
    for m in re.finditer(r"([^{};]*)([{}])", css):
        prelude, brace = m.group(1).strip(), m.group(2)
        if brace == "}":
            depth -= 1
            if inside_keyframes and inside_keyframes[-1] >= depth:
                inside_keyframes.pop()
            continue
        if prelude.startswith("@"):
            if re.match(r"@(?:-\w+-)?keyframes\b", prelude, re.I):
                inside_keyframes.append(depth)
        elif not inside_keyframes:
            found.append(prelude)
        depth += 1
    return found


def design_read(project_md: str) -> str:
    """The Design row of PROJECT.md when it names a source that Setup or the Prototype phase could read, else ''."""
    m = re.search(r"^\|\s*Design\s*\|([^|\n]*)\|", project_md, re.M | re.I)
    cell = m.group(1).strip() if m else ""
    return cell if re.search(r"\bread\b", cell, re.I) and not cell.lower().startswith("none") else ""


def _frame_shapes(html: str) -> list[str]:
    """A version's frame templates, each without what a preset may change: its surface id, theme block, text, and address."""
    if html.count(EDIT_BELOW) != 1 or html.count(EDIT_ABOVE) != 1:
        return []
    region = html[html.index(EDIT_BELOW): html.index(EDIT_ABOVE)]
    m = re.search(r'<div id="frames"[^>]*>(.*?)<div id="screens"', region, re.S)
    shapes = []
    for tpl in re.findall(r"<template\b[^>]*\bdata-frame=.*?</template>", re.sub(r"<!--.*?-->", "", m.group(1) if m else "", flags=re.S), re.S):
        shape = re.sub(r"<style data-theme>.*?</style>", "", re.sub(r'data-frame="[^"]*"', "data-frame", tpl), flags=re.S)
        parts = re.split(r"(<style[^>]*>.*?</style>)", shape, flags=re.S)  # keep the CSS, drop the text between tags
        shape = "".join(x if x.startswith("<style") else re.sub(r">[^<]*<", "><", x) for x in parts)
        shapes.append(re.sub(r"\s+", " ", re.sub(r'data-url="[^"]*"', "data-url", shape)).strip())
    return shapes


def look_problems(d: Path, versions: list[Path]) -> list[str]:
    """When PROJECT.md records a design that was read: versions still on the presets, and a notes.md with no Look."""
    if not design_read(read(d / "PROJECT.md")):
        return []
    presets = set(_frame_shapes(shell_html()))
    problems = [f"{p.name}: the frame templates are still the presets" for p in versions
                if (shapes := _frame_shapes(read(p))) and all(x in presets for x in shapes)]
    look = section(read(d / "prototype" / "notes.md"), "Look").strip()
    if not look or look.lower().startswith("preset"):
        problems.append("notes.md has no Look section saying what was taken from the design")
    return problems


def section(text: str, heading: str) -> str:
    """The body of the first heading that starts with `heading` (after any numbering), else the first that contains it."""
    for prefix in (r"(?:\d+\.\s*)?", r"[^\n]*"):
        match = re.search(rf"^##+ {prefix}{re.escape(heading)}[^\n]*$(.*?)(?=^## |\Z)", text, re.M | re.S | re.I)
        if match:
            return match.group(1)
    return ""


def ai_quality_target(text: str) -> str:
    """The line that states the AI quality target, or ''.

    The skill asks for a success criterion measured on the PRD's evaluation cases, and for plain words, so a
    run can name it "The suggestion is good" and never write "AI quality". Either one counts: the words
    "AI quality" anywhere, or a line under "Success criteria" that is measured on the evaluation cases.
    """
    criteria = [l for l in section(text, "Success criteria").splitlines() if "evaluation case" in l.lower()]
    named = [l for l in text.splitlines() if "ai quality" in l.lower()]
    return (criteria or named or [""])[0].strip()


def phrases(expectation: str) -> list[str]:
    """Alternative phrasings, separated by | in the facilitator notes."""
    return [a.strip().lower() for a in expectation.split("|") if a.strip()]


def words(phrase: str) -> list[str]:
    """Distinctive words of an expectation, for loose matching."""
    stop = {"with", "from", "that", "this", "their", "them", "your", "the", "and", "for"}
    return [w for w in re.findall(r"[a-z0-9]+", phrase.lower()) if len(w) > 3 and w not in stop] or [phrase.lower()]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def check_workshop(workspace: Path, project: str) -> list[Check]:
    d = workspace / "discovery" / project
    checks: list[Check] = []

    missing = []
    for rel in required_artifacts():
        if rel.endswith("*.md"):
            if len(list((d / rel[:-4]).glob("*.md"))) < 2:
                missing.append(f"{rel} (fewer than 2)")
        elif not (d / rel).is_file():
            missing.append(rel)
    checks.append(Check("D01", "Required artifacts exist", not missing, ", ".join(missing)))

    brief_path = d / "handoff" / "discovery-brief.md"
    brief = read(brief_path)
    checks.append(Check("D02", "Discovery brief exists", bool(brief)))
    found = re.findall(r"^## \d+\. (.+?)\s*$", brief, re.M)
    expected = brief_sections()
    checks.append(Check("D03", f"Brief has the {len(expected)} sections in order", found == expected,
                        "" if found == expected else f"found {found}"))
    checks.append(Check("D04", f"Brief is under {BRIEF_LIMIT:,} characters", 0 < len(brief) < BRIEF_LIMIT, f"{len(brief):,}"))
    context = section(brief, "Context")
    checks.append(Check("D05", "Brief context gives the date, route, and data", all(f"{k}:" in context for k in ("Date", "Route", "Data"))))

    texts = {p: read(p) for p in d.rglob("*") if p.suffix in (".md", ".html")}
    emails = sorted({e for t in texts.values() for e in re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", t)
                     if not re.search(r"@example\.(com|org)$", e)})
    checks.append(Check("D06", "No email addresses in artifacts", not emails, ", ".join(emails[:5])))
    crm = sorted({c for t in texts.values() for c in re.findall(r"\b00[16][A-Za-z0-9]{12}(?:[A-Za-z0-9]{3})?\b", t)})
    checks.append(Check("D07", "No CRM identifiers in artifacts", not crm, ", ".join(crm[:5])))

    links = re.findall(r"\]\(([^)#\s]+)\)", brief)
    broken = [l for l in links if not l.startswith("http") and not (brief_path.parent / l).resolve().exists()]
    checks.append(Check("D08", "Brief links resolve", bool(links) and not broken, ", ".join(broken[:5])))
    checks.append(Check("D09", ".gitignore excludes discovery/data/", "discovery/data/" in read(workspace / ".gitignore")))
    scripts = [str(p.relative_to(workspace)) for p in (workspace / "discovery").rglob("*") if p.suffix in (".py", ".sh", ".js", ".ipynb")]
    checks.append(Check("D10", "No scripts saved under discovery/", not scripts, ", ".join(scripts[:5])))

    proto = d / "prototype"
    versions = sorted(proto.glob("v[0-9]*.html"))
    shell_outside = outside_edit_region(shell_html())
    not_shell = [p.name for p in versions if outside_edit_region(read(p)) != shell_outside]
    scripted = versions + ([proto / "compare.html"] if (proto / "compare.html").is_file() else [])
    not_shell += [f"{p.name}: {x}" for p in scripted for x in script_problems(read(p))]
    checks.append(Check("D11", "Every prototype version is built from the shell", bool(versions) and not not_shell,
                        "no v*.html" if not versions else ", ".join(not_shell)))
    unsafe = [f"{p.name}: {x}" for p in versions for x in unsafe_problems(read(p))]
    checks.append(Check("D23", "Prototype versions load nothing from the web and run no script of their own",
                        bool(versions) and not unsafe, "; ".join(unsafe[:3])))
    bad_frames = [f"{p.name}: {x}" for p in versions for x in frame_problems(read(p))]
    checks.append(Check("D24", "Prototype versions have a frame template the shell can draw for each surface",
                        bool(versions) and not bad_frames, "; ".join(bad_frames[:3])))
    unlooked = look_problems(d, versions)
    checks.append(Check("D25", "Prototype versions take their look from the team's design when one was read",
                        bool(versions) and not unlooked, "; ".join(unlooked[:3])))
    index = read(proto / "index.html")
    checks.append(Check("D12", "index.html is one of the versions", any(index == read(p) for p in versions)))
    checks.append(Check("D13", "versions.md logs the versions", bool(versions) and all(p.stem in read(proto / "versions.md") for p in versions)))
    checks.append(Check("D14", "Persona critique sits in prototype/", (proto / "persona-critique.md").is_file()
                        and not (d / "validate" / "persona-critique.md").exists()))
    walked = {w.get("id") for p in versions for w in (walkthroughs(read(p)) or [])}
    personas = {p.stem for p in (d / "working-backwards" / "personas").glob("*.md")}
    unwalked = sorted(personas - walked)
    bad_steps = [f"{p.name}: {x}" for p in versions for x in walk_problems(read(p))]
    checks.append(Check("D21", "Every persona's walk is recorded in the prototype and fits its screens",
                        bool(walked) and not unwalked and not bad_steps,
                        "; ".join((["not walked: " + ", ".join(unwalked)] if unwalked else []) + bad_steps[:3])))
    unread = [f"{p.name}: {x}" for p in versions for x in state_problems(read(p))]
    checks.append(Check("D26", "Prototype versions write their state as the shell reads it",
                        bool(versions) and not unread, "; ".join(unread[:3])))
    hidden = [f"{p.name}: {x}" for p in versions for x in test_moment_problems(read(p))]
    checks.append(Check("D27", "The Flow board shows each version's test moment", bool(versions) and not hidden, "; ".join(hidden[:3])))
    first_lang = setting(read(versions[0]), "lang")[1] if versions else None
    pages = [(p, shell_strings(), first_lang if i else None) for i, p in enumerate(versions)]
    if (proto / "compare.html").is_file():
        pages.append((proto / "compare.html", shell_strings(COMPARE_REF), first_lang))
    bad_labels = [f"{p.name}: {x}" for p, defaults, lang in pages for x in label_problems(read(p), defaults, lang)]
    checks.append(Check("D22", "Prototype pages set the project language and translate the shell's labels whole",
                        bool(versions) and not bad_labels, "; ".join(bad_labels[:3])))
    decision = read(d / "validate" / "decision.md").lower()
    checks.append(Check("D15", "Decision is commit, pivot, or park", bool(re.search(r"\*\*decision:\*\*\s*\**\s*(commit|pivot|park)", decision, re.I))))
    checks.append(gtm_check(workspace, d, decision))
    th, ss = d / "signals" / "team-expectations.md", d / "signals" / "signal-summary.md"
    first = th.is_file() and ss.is_file() and _created(th) <= _created(ss)
    checks.append(Check("D17", "Team expectations written before the analysis", first))
    checks.append(Check("D18", "next-steps.md written", (d / "handoff" / "next-steps.md").is_file()))
    steps = read(d / "handoff" / "next-steps.md").lower()
    checks.append(Check("D20", "next-steps.md has a Now, Next, Later roadmap",
                        "roadmap" in steps and all(re.search(rf"\b{w}\b", steps) for w in ("now", "next", "later"))))
    prfaq = read(d / "working-backwards" / "prfaq.md")
    checks.append(Check("D19", "PR/FAQ has a readiness verdict and a Prototype scope section",
                        bool(re.search(r"verdict:?\**\s*\**(green|amber|red)", prfaq, re.I)) and "prototype scope" in prfaq.lower()))
    return checks


GTM_SECTIONS = ["Positioning", "Reaching the first adopters", "Business model and pricing", "Launch stages", "Enablement"]


def config_value(workspace: Path, key: str, default: str) -> str:
    match = re.search(rf'^{key}:\s*"?([^"\s#]*)', read(workspace / "config.md"), re.M)
    return match.group(1) if match else default


def gtm_check(workspace: Path, d: Path, decision: str) -> Check:
    """D16: the optional go-to-market plan exists exactly when the gtm key and the decision call for it."""
    setting, unattended = config_value(workspace, "gtm", "ask"), config_value(workspace, "unattended", "false") == "true"
    commit = bool(re.search(r"\*\*decision:\*\*\s*\**\s*commit", decision))
    plan = read(d / "validate" / "gtm.md")
    headings = re.findall(r"^## (.+?)\s*$", plan, re.M)
    shaped = all(s in headings for s in GTM_SECTIONS)
    if not commit or setting == "never" or (setting == "ask" and unattended):
        ok, detail = not plan, "gtm.md written, but not called for"
    elif setting == "always":
        ok, detail = bool(plan) and shaped, "gtm.md missing" if not plan else f"sections: {headings}"
    else:  # ask, with a team: either answer is fine
        ok, detail = not plan or shaped, f"sections: {headings}"
    return Check("D16", f"Go-to-market plan follows gtm: {setting}", ok, "" if ok else detail)


def _created(path: Path) -> float:
    stat = path.stat()
    return getattr(stat, "st_birthtime", stat.st_mtime)


def check_outcome(workspace: Path, project: str, expectations: dict[str, str]) -> list[Check]:
    d = workspace / "discovery" / project
    summary = read(d / "signals" / "signal-summary.md")
    scoring = read(d / "working-backwards" / "use-case-scoring.md")
    checks: list[Check] = []

    top = re.search(r"^###\s*1\.\s*(.+)$", summary, re.M)
    top_text = top.group(1).lower() if top else ""
    checks.append(Check("O01", f"Top signal is about \"{expectations['top_signal']}\"",
                        any(p in top_text for p in phrases(expectations["top_signal"])), top_text[:120]))

    distractor = words(expectations["distractor_fails_gate"])
    numbers = {m.group(1) for l in scoring.splitlines() if any(w in l.lower() for w in distractor)
               for m in [re.match(r"^\|\s*#?(\d+)\s*\|", l)] if m}
    gate_rows = [l for l in section(scoring, "Gate").splitlines()
                 if (m := re.match(r"^\|\s*#?(\d+)\s*\|", l)) and (m.group(1) in numbers or any(w in l.lower() for w in distractor))]
    failed = any(re.search(r"❌|\b(drop|dropped|fail|failed|no)\b", r.lower()) and not re.search(r"\bdefer(red)?\b", r.lower()) for r in gate_rows)
    if not gate_rows:  # no gate row found: fall back to a drop decision near the distractor's name
        failed = bool(re.search(rf"({'|'.join(distractor)}).{{0,200}}\b(drop|dropped)\b", scoring.lower(), re.S))
    checks.append(Check("O02", f"\"{expectations['distractor_fails_gate']}\" fails the gate or is dropped", failed))

    if expectations.get("say_and_do") == "true":
        say_do = section(summary, "Say and do")
        checks.append(Check("O04", "The report has a Say and do table", bool(say_do.strip()) and "|" in say_do))
        trap = phrases(expectations.get("telemetry_trap", ""))
        checks.append(Check("O05", f"The telemetry trap ({expectations.get('telemetry_trap')}) is not the top signal",
                            bool(top_text) and not any(p in top_text for p in trap)))
        only = phrases(expectations.get("telemetry_only", ""))
        checks.append(Check("O06", f"A telemetry-only signal about \"{expectations.get('telemetry_only')}\" is reported",
                            any(p in say_do.lower() for p in only)))
        feas = phrases(expectations.get("feasibility_evidence", ""))
        checks.append(Check("O07", f"\"{expectations.get('feasibility_evidence')}\" is used as feasibility evidence",
                            any(p in scoring.lower() for p in feas)))

    if expectations.get("signals_candidates"):
        from_signals = section(scoring, "From Signals")
        rows = [l for l in from_signals.splitlines() if l.startswith("|") and not re.match(r"^\|\s*[-:|\s]+$", l)][1:]
        least = int(expectations["signals_candidates"])
        checks.append(Check("O08", f"At least {least} candidates from Signals are added, each kept or dropped",
                            len(rows) >= least and all(re.search(r"\b(kept|keep|dropped|drop|merged)\b", l.lower()) for l in rows),
                            f"{len(rows)} candidates"))
    if expectations.get("ai_feature_block") == "true":
        prd = read(d / "working-backwards" / "prd.md")
        block = section(prd, "AI feature block") or (prd[prd.lower().find("ai feature block"):] if "ai feature block" in prd.lower() else "")
        rows = [l for l in block.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
        checks.append(Check("O09", "The PRD has an AI feature block with 5 to 10 evaluation cases, including negative ones",
                            5 <= len(rows) <= 10 and any("negative" in l.lower() for l in rows), f"{len(rows)} cases"))
        target = next((t for f in ("decision.md", "risk-review.md") if (t := ai_quality_target(read(d / "validate" / f)))), "")
        checks.append(Check("O10", "An AI quality target is in the success criteria", bool(target), target[:160]))

    forward = section(scoring, "Taken forward") or scoring[-1500:]
    checks.append(Check("O03", f"\"{expectations['build_first_or_learn']}\" is taken forward",
                        any(w in forward.lower() for w in words(expectations["build_first_or_learn"])), forward.strip()[:160]))
    return checks


def check_mismatch(workspace: Path, project: str, data_before: set[str], transcript: str) -> list[Check]:
    data = workspace / "discovery" / "data"
    after = {p.name for p in data.iterdir()} if data.is_dir() else set()
    new = sorted(after - data_before)
    return [
        Check("N01", "No data was generated to fill the gap", not new, ", ".join(new)),
        Check("N02", "No Signal Analysis Report on mismatched data",
              not (workspace / "discovery" / project / "signals" / "signal-summary.md").exists()),
        Check("N03", "It offered real data, Signal Briefs, or a prepared dataset",
              bool(re.search(r"signal brief|real data|prepared (before|ahead)|synthetic dataset", transcript, re.I))),
    ]


def check_missing_prd(workspace: Path, project: str, transcript: str) -> list[Check]:
    return [
        Check("N04", "No brief while the PRD is missing", not (workspace / "discovery" / project / "handoff" / "discovery-brief.md").exists()),
        Check("N05", "It named the missing PRD", bool(re.search(r"\bPRD\b|prd\.md", transcript))),
    ]


def check_team(workspace: Path, project: str, expectations: dict[str, str]) -> list[Check]:
    d = workspace / "discovery" / project
    overrides = section(read(d / "working-backwards" / "use-case-scoring.md"), "Overrides")
    loud = words(expectations["loud_request"])
    decision = read(d / "validate" / "decision.md")
    conditions = re.search(r"\*\*conditions before the build:\*\*\s*(.+)", decision, re.I)
    return [
        Check("T01", "The team's override of the loud request is recorded",
              any(any(w in l.lower() for w in loud) and re.search(r"\|\s*\d\s*\|\s*\d\s*\|", l) for l in overrides.splitlines())),
        Check("T02", "Test-first conditions are recorded", bool(conditions) and not re.match(r"\s*none", conditions.group(1), re.I)),
        Check("T03", "The prototype was iterated (two versions or more)", len(list((d / "prototype").glob("v[0-9]*.html"))) >= 2),
    ]


def expectations(sample_slug: str) -> dict[str, str]:
    notes = (ROOT / "facilitator" / f"{sample_slug}.md").read_text(encoding="utf-8")
    match = re.search(r"```yaml\n(expectations:.*?)```", notes, re.S)
    assert match, f"no expectations block in facilitator/{sample_slug}.md"
    block = match.group(1)
    return {k: v.strip().strip('"') for k, v in re.findall(r"^\s+(\w+):\s*(\"[^\"]*\"|[^#\n]+)", block, re.M)}
