"""Deterministic checks on a workspace after a Discovery run.

Mechanical checks (D, N, T) test that the method ran: artifacts, order, and
format. Outcome checks (O) grade the result against the sample's facilitator
notes. Every check returns pass or fail with a short detail.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
HANDOFF = SKILLS / "discovery-handoff" / "SKILL.md"
SHELL_REF = SKILLS / "discovery-prototype" / "references" / "prototype-shell.md"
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


def shell_html() -> str:
    match = re.search(r"````html\n(.*?)````", SHELL_REF.read_text(encoding="utf-8"), re.S)
    assert match, "prototype-shell.md has no HTML code block"
    return match.group(1)


def shell_strings() -> dict[str, str]:
    """The shell's own labels (const STRINGS in its script), by key, in English."""
    m = re.search(r"const STRINGS = (\{.*?\n  \});", shell_html(), re.S)
    return json.loads(m.group(1)) if m else {}


def _placeholders(text: str) -> set[str]:
    return set(re.findall(r"\{(\w+)\}", text))


def strings_problems(s: dict) -> list[str]:
    """What is wrong with the translated shell labels of one version's settings."""
    labels, lang = s.get("strings"), str(s.get("lang") or "en").lower()
    if not labels and lang != "en" and not lang.startswith("en-"):
        return [f"lang is {s.get('lang')!r}, but strings does not translate the shell's labels"]
    if labels is None:
        return []
    if not isinstance(labels, dict) or not all(isinstance(v, str) for v in labels.values()):
        return ["strings is not an object of strings"]
    defaults, problems = shell_strings(), []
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


def _norm(text: str) -> str:
    """Text as the persona replay compares it: no double quotes, straight apostrophes, single spaces, lower case."""
    text = re.sub(r"[\u201c\u201d\"]", "", text).replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", text).strip().lower()


ACTIONS = ("data-go", "data-set", "data-toggle", "data-inc", "data-dec")


@dataclass
class Element:
    text: str
    target: str | None
    go: str | None
    effect: tuple
    classes: tuple
    shows: tuple = ()  # the data-show conditions of the element and its ancestors
    reads: tuple = ()  # the keys its data-show, data-current, and data-bind read
    chunks: tuple = ()  # its text, piece by piece, each with the data-show conditions around it

    def shown_text(self, st: dict) -> str:
        """The element's text that the state st shows, as the replay reads it."""
        return _norm("".join(t for t, conds in self.chunks if all(_matches(c, st) for c in conds)))


def _truthy(v) -> bool:
    return not (v is None or v is False or v == "" or v == 0 or v == "0" or v == "false")


_MISSING = object()


def _js_str(v) -> str:
    """A state value as JavaScript's String() writes it, so that a condition compares as the shell does."""
    if v is _MISSING:
        return "undefined"
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _js_num(v) -> float | int:
    """A state value as the shell's Number(v) || 0 reads it."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        return v
    try:
        n = float(str(v).strip()) if v is not None and str(v).strip() else 0
    except ValueError:
        return 0
    return int(n) if n == n and n.is_integer() else (n if n == n else 0)


def _cond(spec: str) -> tuple[bool, str, str | None]:
    """A data-show or data-current condition, as the shell reads it: (negated, key, value or None)."""
    spec = spec.strip()
    neg = spec.startswith("!")
    rest = spec[1:].strip() if neg else spec
    key, eq, value = rest.partition("=")
    return neg, key.strip(), value.strip() if eq else None


def _clash(a: str, b: str) -> bool:
    """Two conditions that can never hold at once, as the shell's clash() reads them."""
    (xn, xk, xv), (yn, yk, yv) = _cond(a), _cond(b)
    if xk != yk:
        return False
    if not xn and not yn and xv is not None and yv is not None:
        return xv != yv
    if xn != yn and xv == yv:
        return True
    neg_value, pos_value = (xv, yv) if xn else (yv, xv)
    # a missing or null key is falsy, yet reads as "undefined" or "null"
    return xn != yn and neg_value is None and _truthy(pos_value) and pos_value not in ("null", "undefined")


def _exclusive(a: tuple, b: tuple) -> bool:
    """Two elements' data-show conditions (their own and their ancestors') never all hold at once."""
    return any(_clash(x, y) for x in a for y in b)


def _matches(spec: str, st: dict) -> bool:
    neg, key, value = _cond(spec)
    hit = _truthy(st.get(key)) if value is None else _js_str(st.get(key, _MISSING)) == value
    return hit != neg


def _act(effect: tuple, st: dict) -> None:
    """Apply a clicked element's data-set, data-toggle, data-inc, and data-dec to the state, as the shell does."""
    for k, v in effect:
        if k == "data-set":
            for pair in v.split(";"):
                key, eq, value = pair.partition("=")
                if eq and key:  # as the shell: any text before the "=", even blank
                    st[key.strip()] = value.strip()
        elif k == "data-toggle":
            st[v] = not _truthy(st.get(v))
        elif k == "data-inc":
            st[v] = _js_num(st.get(v)) + 1
        elif k == "data-dec":
            st[v] = max(0, _js_num(st.get(v)) - 1)


def _set_keys(effect: tuple) -> set[str]:
    keys = set()
    for k, v in effect:
        if k == "data-set":
            keys |= {p.partition("=")[0].strip() for p in v.split(";") if "=" in p and p.partition("=")[0].strip()}
        elif k in ("data-toggle", "data-inc", "data-dec"):
            keys.add(v.strip())
    return keys


def _reads(a: dict) -> tuple:
    """The keys an element's data-show, data-current, and data-bind read."""
    reads = tuple(_cond(a[k])[1] for k in ("data-show", "data-current") if a.get(k) is not None)
    return reads + ((a["data-bind"].strip(),) if a.get("data-bind") is not None else ())


class _Screens(HTMLParser):
    """Every element of each screen template, by (screen, surface); the attributes and the CSS of each frame template."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.screens: dict[tuple[str, str], list[Element]] = {}
        self.styles: dict[str, str] = {}
        self.frames: dict[str, list[dict]] = {}  # the attributes of every element in each frame template
        self.key: tuple[str, str] | None = None
        self.surface: str | None = None
        self.in_style = False
        self.stack: list[dict] = []

    def _element(self, a: dict, text: list) -> Element:
        shows = tuple(x["a"]["data-show"] for x in self.stack if x["a"].get("data-show") is not None)
        return Element(
            text=_norm("".join(t for t, _ in text) or a.get("aria-label") or ""), target=a.get("data-target"),
            go=a.get("data-go"), effect=tuple((k, a[k]) for k in ACTIONS if k in a),
            classes=tuple((a.get("class") or "").split()), shows=shows, reads=_reads(a), chunks=tuple(text))

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = {k: (v if v is not None else "") for k, v in attrs}
        if tag == "template" and "data-screen" in a:
            self.key, self.stack = (a.get("data-screen") or "", a.get("data-surface") or ""), []
            self.screens[self.key] = []
        elif tag == "template" and "data-surface" in a:
            self.surface = a["data-surface"] or ""
            self.styles.setdefault(self.surface, "")
            self.frames.setdefault(self.surface, [])
        elif tag == "style" and (self.key or self.surface is not None):
            self.in_style = True
        elif self.key is not None and tag in VOID:
            # A void element (an input, an image) has no end tag: record it now, inside its ancestors' conditions.
            self.stack.append({"a": a, "text": []})
            self.screens[self.key].append(self._element(a, []))
            self.stack.pop()
        elif self.key is not None:
            self.stack.append({"a": a, "text": []})
        elif self.surface is not None:
            self.frames[self.surface].append(a)

    def handle_endtag(self, tag: str) -> None:
        if tag == "style":
            self.in_style = False
        elif tag == "template":
            self.key, self.surface = None, None
        elif self.key is not None and tag not in VOID and self.stack:
            e = self.stack[-1]
            element = self._element(e["a"], e["text"])
            self.stack.pop()
            self.screens[self.key].append(element)

    def handle_data(self, data: str) -> None:
        if self.in_style:
            if self.surface is not None:
                self.styles[self.surface] += data
            elif self.key is not None:
                self.styles.setdefault("screen:" + "/".join(self.key), "")
                self.styles["screen:" + "/".join(self.key)] += data
            return
        conds = tuple(x["a"]["data-show"] for x in self.stack if x["a"].get("data-show") is not None)
        for e in self.stack:
            e["text"].append((data, conds))


def settings(html: str) -> dict | None:
    """The PROTOTYPE settings of a prototype version; None when the block is missing or not JSON."""
    m = re.search(r'<script id="prototype-settings">\s*const PROTOTYPE\s*=\s*(.*?);?\s*</script>', html, re.S)
    try:
        value = json.loads(m.group(1)) if m else None
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def walkthroughs(html: str) -> list | None:
    """The WALKTHROUGHS list of a prototype version; None when the block is missing or not JSON."""
    m = re.search(r'<script id="persona-walkthroughs">\s*const WALKTHROUGHS\s*=\s*(.*?);?\s*</script>', html, re.S)
    try:
        return json.loads(m.group(1)) if m else None
    except json.JSONDecodeError:
        return None


def _parse(html: str) -> _Screens:
    parser = _Screens()
    parser.feed(html)
    return parser


def _surface_ids(s: dict) -> list[str]:
    return [v.get("id") for v in s.get("surfaces") or [] if isinstance(v, dict)]


def walk_problems(html: str) -> list[str]:
    """Steps that do not fit the screens of the persona's surface, the way the Personas view checks them."""
    walks, s = walkthroughs(html), settings(html)
    if walks is None:
        return ["the persona-walkthroughs block is missing or not JSON"]
    if s is None:
        return ["the prototype-settings block is missing or not JSON"]
    screens = _parse(html).screens
    flow = {x.get("id") for x in s.get("flow") or [] if isinstance(x, dict)}
    surfaces = _surface_ids(s)
    primary = s.get("primarySurface") if s.get("primarySurface") in surfaces else (surfaces[0] if surfaces else "")

    def visible(e: Element, state: dict) -> bool:
        return all(_matches(c, state) for c in e.shows)

    def find(elements: list[Element], text: str, state: dict) -> bool:
        """Whether the screen shows the text in this state: only visible elements and their visible text."""
        # without spaces, as the shell compares: a card's lines are separate elements with no space between them
        want = re.sub(r"\s", "", _norm(text))
        shown = [re.sub(r"\s", "", e.shown_text(state)) for e in elements if visible(e, state)]
        return any(t == want for t in shown) or any(want in t for t in shown)

    problems = []
    for w in walks:
        steps = w.get("steps") or []
        surface = (s.get("personaSurfaces") or {}).get(w.get("id"), primary)
        if surface not in surfaces:
            problems.append(f"{w.get('id')}: no surface {surface!r}")
            continue
        state = dict(s.get("state") or {})  # the state before each step, as the replay draws it
        for i, st in enumerate(steps):
            where, screen = f"{w.get('id')} step {i + 1}", st.get("screen", "")
            nxt = steps[i + 1].get("screen") if i + 1 < len(steps) else None
            if screen not in flow or (screen, surface) not in screens:
                problems.append(f"{where}: no screen {screen!r} in {surface}")
                continue
            elements = screens[(screen, surface)]
            if st.get("mood") not in MOODS:
                problems.append(f"{where}: mood {st.get('mood')!r}")
            if "tap" in st:
                problems.append(f"{where}: 'tap' is from the earlier shell; record the clicked element as 'target'")
            if st.get("look") and not st.get("lookTarget") and not find(elements, st["look"], state):
                problems.append(f"{where}: {st['look']!r} is not on {screen} in {surface}")
            looked = [e for e in elements if st.get("lookTarget") and e.target == st["lookTarget"]]
            looked.sort(key=lambda e: not visible(e, state))  # an id may appear once per state: take the shown one
            if st.get("lookTarget") and not looked:
                problems.append(f"{where}: no element {st['lookTarget']!r} on {screen} in {surface}")
            elif looked and not visible(looked[0], state):
                problems.append(f"{where}: {st['lookTarget']!r} is hidden at this step on {screen} in {surface}")
            goes_to = screen
            if st.get("target"):
                hit = sorted((e for e in elements if e.target == st["target"]), key=lambda e: not visible(e, state))
                if not hit:
                    problems.append(f"{where}: no element {st['target']!r} on {screen} in {surface}")
                    continue
                if not visible(hit[0], state):
                    problems.append(f"{where}: {st['target']!r} is hidden at this step on {screen} in {surface}")
                _act(hit[0].effect, state)
                goes_to = hit[0].go if hit[0].go in flow else screen
            if nxt is not None and nxt != goes_to:
                problems.append(f"{where}: leads to {goes_to}, but the next step is on {nxt}")
    return problems


def surface_problems(html: str, first: dict | None = None) -> tuple[list[str], list[str]]:
    """What breaks the surface rules in one version, and notes that do not fail it.

    Every surface has a template for every screen; every clickable element has a data-target; from each
    screen every surface goes to the same screens; the test moment screen marks at least one element
    in every surface; every persona walks a surface that exists; no CSS styles the class test-moment; a frame
    template has no interactions; every template is for a screen in flow and a surface; every data-go leads to
    a screen in flow; no condition reads a key that nothing sets; and the surfaces and which persona walks
    which are those of v1 (``first``).
    """
    s = settings(html)
    if s is None:
        return ["the prototype-settings block is missing or not JSON"], []
    parsed = _parse(html)
    flow = [x.get("id") for x in s.get("flow") or [] if isinstance(x, dict)]
    surfaces = _surface_ids(s)
    problems, notes = [], []
    if not flow:
        problems.append("no screens in flow")
    if not surfaces:
        problems.append("no surfaces")
    reserved = [v for v in surfaces if v in ("flow", "replay")]
    if reserved:
        problems.append("reserved surface id: " + ", ".join(reserved))
    if s.get("primarySurface") not in surfaces:
        problems.append(f"primary surface {s.get('primarySurface')!r} is not a surface")
    missing_frames = [v for v in surfaces if v not in parsed.styles]
    if missing_frames:
        problems.append("no frame template: " + ", ".join(missing_frames))
    stray_frames = [v for v in parsed.styles if not v.startswith("screen:") and v not in surfaces]
    if stray_frames:
        problems.append("frame template for a surface not in surfaces: " + ", ".join(stray_frames))
    stray = [f"{sc}/{v}" for sc, v in parsed.screens if sc not in flow or v not in surfaces]
    if stray:
        problems.append("screen template for a screen not in flow or a surface not in surfaces: " + ", ".join(stray[:3]))
    acting = sorted(v for v, attrs in parsed.frames.items() if any(k in a for a in attrs for k in ACTIONS))
    if acting:
        problems.append("frame template with data-go, data-set, data-toggle, data-inc, or data-dec "
                        "(put interactions in the screens): " + ", ".join(acting))
    for persona, v in (s.get("personaSurfaces") or {}).items():
        if v not in surfaces:
            problems.append(f"{persona} walks {v!r}, which is not a surface")
    styled = sorted(k for k, css in parsed.styles.items() if "test-moment" in css)
    if styled:
        problems.append("CSS styles the reserved class test-moment: " + ", ".join(styled))
    elements_all = [e for elements in parsed.screens.values() for e in elements]
    # Per surface: a key a surface reads must be in state or set by a click in that surface's own screens.
    for v in sorted({sv for _, sv in parsed.screens} | set(parsed.frames)):
        own = [e for (_, sv), elements in parsed.screens.items() if sv == v for e in elements]
        known = set(s.get("state") or {}) | {k for e in own for k in _set_keys(e.effect)}
        reads = {k for e in own for k in e.reads} | {k for a in parsed.frames.get(v, []) for k in _reads(a)}
        unset = sorted(reads - known)
        if unset:
            problems.append(f"in {v}, data-show, data-current, or data-bind reads a key that nothing in {v} sets: " + ", ".join(unset[:5]))
    tm = (s.get("testMoment") or {}).get("screen")
    if tm not in flow:
        problems.append(f"test moment screen {tm!r} is not in flow")
    for screen in flow:
        goes: dict[str, set] = {}
        for v in surfaces:
            elements = parsed.screens.get((screen, v))
            if elements is None:
                problems.append(f"no {screen!r} screen in {v}")
                continue
            clickable = [e for e in elements if e.effect]
            unnamed = [e.text or "(no text)" for e in clickable if not e.target]
            if unnamed:
                problems.append(f"{screen} in {v}: clickable without data-target: " + ", ".join(unnamed[:3]))
            dangling = sorted({e.go for e in elements if e.go is not None and e.go not in flow})
            if dangling:
                problems.append(f"{screen} in {v}: data-go to a screen not in flow: " + ", ".join(dangling))
            named = [e.target for e in elements if e.target]  # clickable or looked at: lookTarget names one element too
            for t in sorted({t for t in named if named.count(t) > 1}):
                copies = [e for e in elements if e.target == t]
                pairs = [(a, b) for i, a in enumerate(copies) for b in copies[i + 1:]]
                if any(not _exclusive(a.shows, b.shows) for a, b in pairs):
                    problems.append(f"{screen} in {v}: the data-target {t!r} is on two elements that can show at once")
            goes[v] = {e.go for e in elements if e.go is not None}
            marked = any("test-moment" in e.classes for e in elements)
            if screen == tm and not marked:
                problems.append(f"{screen} in {v}: no class=\"test-moment\" element on the test moment screen")
            elif screen != tm and marked:
                notes.append(f"{screen} in {v} marks test-moment, but it is not the test moment screen")
        # The surfaces share one flow: from each screen, every surface goes to the same screens. How a surface
        # gets there (which elements, in which states) and what else its clicks change may differ.
        every = set().union(*goes.values()) if goes else set()
        differ = sorted(g for g in every if any(g not in x for x in goes.values()))
        if differ:
            where = "; ".join(f"{g} only from {', '.join(v for v, x in goes.items() if g in x)}" for g in differ[:3])
            problems.append(f"{screen}: the surfaces do not go to the same screens ({where})")
    problems += strings_problems(s)
    if first is not None:
        if (first.get("strings"), first.get("lang")) != (s.get("strings"), s.get("lang")):
            problems.append("the shell's labels (strings or lang) differ from v1")
        if _surface_ids(first) != surfaces:
            problems.append("the surfaces differ from v1")
        if (first.get("personaSurfaces") or {}) != (s.get("personaSurfaces") or {}):
            problems.append("which persona walks which surface differs from v1")
    return problems, notes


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
    checks.append(Check("D11", "Every prototype version is built from the shell", bool(versions) and not not_shell,
                        "no v*.html" if not versions else ", ".join(not_shell)))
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
    first = settings(read(versions[0])) if versions else None
    found = [(p.name, surface_problems(read(p), first)) for p in versions]
    var_bad = [f"{name}: {x}" for name, (bad, _) in found for x in bad]
    var_notes = [f"{name}: {x}" for name, (_, note) in found for x in note]
    checks.append(Check("D22", "Every version keeps v1's surfaces, and every surface has the same screens and flow",
                        bool(versions) and not var_bad, "; ".join(var_bad[:3] or var_notes[:2])))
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
