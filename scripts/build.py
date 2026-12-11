"""Bundle the separate skills under skills/ into one installable AWS Quick skill.

The repository keeps one folder per skill, so each job is easy to edit and test.
Installed, they become a single skill, `aidlc-discovery`: the entry skill's
SKILL.md plus a module per job under modules/, loaded only when its step runs.

Usage: python3 scripts/build.py [output_dir]                    AWS Quick (default: dist/quick/aidlc-discovery)
       python3 scripts/build.py --target NAME [output_dir]      one harness (default: dist/NAME/aidlc-discovery)
       python3 scripts/build.py --all                           every harness, each in its default folder
       --release                                                a release build: no development stamp

A build from anything but a clean checkout of the release tag says so at the end of the
skill's description, for example "Development build f149ce5 of 3.0.0.", so `List my skills`
shows which build is installed. The version fields stay X.Y.Z.

Each harness is a folder under harnesses/, and the build knows a harness only from that folder:

  harness.py   its name, the format and the archive it installs from, how it loads a module,
               its tool names, and its wording for each slot in skills/
  section.md   optional: the "Running in ..." section, added before "## Shared rules"

Where the wording in skills/ depends on the harness, two markers say so. Neither reaches a build.

  <!--slot:ID-->text<!--/slot-->        a slot: each harness gives its own wording for ID in REWRITES,
                                        or None to keep the text. The text is AWS Quick's wording.
  <!--only:quick-->text<!--/only-->     text for the named harnesses only (a list with commas):
                                        every other build leaves it out.

The skills are written in AWS Quick's words, so harnesses/quick/ rewords nothing. The build fails
when a harness has no wording for a slot, or has wording for a slot that skills/ no longer has. To add a
harness, add a folder: this file names none, apart from AWS Quick as the default target.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ENTRY = "aidlc-discovery"
PACKAGE_FILES = ["plugin.json", "mcps.json", "tasks.json", "LICENSE", "README.md"]
REPO_URL = "https://github.com/aws-samples/sample-aidlc-discovery/blob/main/"
HARNESSES = ROOT / "harnesses"
FORMATS = ("quick-plugin", "agent-skill")


@dataclass(frozen=True)
class Harness:
    key: str                         # the folder name, and the --target value
    name: str                        # as people say it, for messages
    format: str                      # "quick-plugin": a plugin folder that holds the skill; "agent-skill": the skill folder itself
    archive: str                     # the extension of the packaged file
    routing: str                     # how the entry skill tells the assistant to load a module
    tools: dict[str, str]            # tool name in skills/ -> its name here
    repeats: str                     # a name that replacing tools can repeat in a list
    rewrites: dict[str, str | None] | None  # slot id -> wording here, or None to keep the text; None when skills/ is already in this harness's words
    section: Path | None             # the "Running in ..." section


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(f"aidlc_harness_{path.parent.name}_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SLOT = re.compile(r"<!--slot:([a-z0-9-]+)-->(.*?)<!--/slot-->", re.S)
ONLY = re.compile(r"<!--only:([a-z0-9,-]+)-->(.*?)<!--/only-->", re.S)
MARKER = re.compile(r"<!--/?(?:slot|only)\b[^>]*-->")


def source_slots(skills: Path = SKILLS) -> dict[str, list[tuple[str, str]]]:
    """Every slot in skills/: its id, and each place it is used as (file, the wording there)."""
    slots: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(skills.rglob("*.md")):
        for match in SLOT.finditer(path.read_text(encoding="utf-8")):
            slots.setdefault(match.group(1), []).append((path.relative_to(skills).as_posix(), match.group(2)))
    return slots


def resolve(text: str, harness: Harness, where: str = "") -> str:
    """A built file without its markers: this harness's wording in each slot, and only the parts meant for it."""
    text = ONLY.sub(lambda m: m.group(2) if harness.key in m.group(1).split(",") else "", text)
    def wording(match: re.Match) -> str:
        own = None if harness.rewrites is None else harness.rewrites[match.group(1)]
        return match.group(2) if own is None else own
    text = SLOT.sub(wording, text)
    stray = MARKER.search(text)
    if stray:
        raise ValueError(f"{harness.name} build: {where} has a marker without its pair, or one inside another: {stray.group(0)}")
    return text


def load_harnesses(folder: Path = HARNESSES, slots=None) -> dict[str, Harness]:
    """Every harness, read from harnesses/.

    Fails when a harness has no wording for a slot in skills/, or has wording for one that is gone.
    """
    slots = source_slots() if slots is None else slots
    harnesses = {}
    for path in sorted(folder.glob("*/harness.py")):
        key, m = path.parent.name, load_module(path)
        where = f"harnesses/{key}/harness.py"
        if m.FORMAT not in FORMATS:
            raise ValueError(f"{where}: FORMAT is {m.FORMAT!r}: use one of {', '.join(FORMATS)}")
        if m.REWRITES is not None:
            missing = [i for i in slots if i not in m.REWRITES]
            unknown = [i for i in m.REWRITES if i not in slots]
            if missing:
                raise ValueError(f"{where} has no wording for: {', '.join(missing)}. Add it to REWRITES.")
            if unknown:
                raise ValueError(f"{where} has wording for a slot that is not in skills/: {', '.join(unknown)}")
        section = path.parent / "section.md"
        harnesses[key] = Harness(key, m.NAME, m.FORMAT, m.ARCHIVE, m.ROUTING, dict(m.TOOLS), m.REPEATS,
                                 None if m.REWRITES is None else dict(m.REWRITES), section if section.is_file() else None)
    return harnesses


SLOTS = source_slots()
HARNESS = load_harnesses(slots=SLOTS)
TARGETS = tuple(HARNESS)


def absolute_links(markdown: str) -> str:
    """Point the README's relative links at the repository: the bundle holds only the skill."""
    return re.sub(r"\]\((?!https?:|mailto:|#)([^)\s]+)\)", lambda m: f"]({REPO_URL}{m.group(1)})", markdown)

# One line per module for the routing table and the bundled description.
MODULES = {
    "discovery-signals": ("Signals", "analyze customer feedback, Signal Briefs, or a synthetic dataset"),
    "discovery-personas": ("Working Backwards, Prototype", "generate personas, run a persona critique, panel, or role-play"),
    "discovery-use-case-scoring": ("Working Backwards, Validate", "score and prioritize 3 to 5 use cases"),
    "discovery-working-backwards": ("Working Backwards", "write or challenge a PR/FAQ and PRD, name the riskiest assumption"),
    "discovery-prototype": ("Prototype", "build and iterate a clickable prototype"),
    "discovery-validate": ("Validate", "run the four risks, a pre-mortem, success criteria, and the decision"),
    "discovery-handoff": ("Handoff", "write the Discovery brief and next steps"),
    "discovery-signal-brief": ("Before Discovery", "write anonymized Signal Briefs"),
    "discovery-survey": ("After Discovery", "survey real users on open hypotheses"),
    "discovery-gtm": ("Validate, optional", "draft the optional go-to-market plan after a commit decision"),
    "discovery-competitors": ("Before Discovery (experimental)", "research competitors and alternatives for the team's problems, with public evidence"),
}


def split(text: str) -> tuple[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        raise ValueError("missing frontmatter")
    return match.group(1), match.group(2)


def field(frontmatter: str, key: str) -> str:
    match = re.search(rf"^{re.escape(key)}:\s*(.*)$", frontmatter, re.M)
    return match.group(1).strip() if match else ""


def block(frontmatter: str, key: str) -> list[str]:
    """Indented lines that belong to a top-level list key, such as patterns: or inputs:."""
    lines = frontmatter.splitlines()
    out, inside = [], False
    for line in lines:
        if re.match(rf"^{re.escape(key)}:\s*$", line):
            inside = True
            continue
        if inside:
            if line.startswith(" "):
                out.append(line)
            else:
                break
    return out


def pattern_entries(frontmatter: str) -> list[str]:
    """Each pattern with its confidence line, kept together as one entry."""
    entries: list[str] = []
    for line in block(frontmatter, "patterns"):
        if line.lstrip().startswith("- "):
            entries.append(line)
        elif entries:
            entries[-1] += "\n" + line
    return entries


def inline_list(value: str) -> list[str]:
    return [v.strip() for v in value.strip("[]").split(",") if v.strip()]


def inputs_as_markdown(frontmatter: str) -> str:
    rows, current = [], {}
    for line in block(frontmatter, "inputs"):
        name = re.match(r"^\s+- name:\s*(.+)$", line)
        if name:
            if current:
                rows.append(current)
            current = {"name": name.group(1).strip()}
            continue
        kv = re.match(r"^\s+([a-z_]+):\s*(.+)$", line)
        if kv and current:
            current[kv.group(1)] = kv.group(2).strip().strip('"')
    if current:
        rows.append(current)
    if not rows:
        return ""
    lines = ["**Inputs.** Take each from the context so far, or ask:", ""]
    for r in rows:
        extra = f" Default: `{r['default']}`." if "default" in r else ""
        lines.append(f"- `{{{{{r['name']}}}}}`: {r.get('description', '')}{extra}")
    return "\n".join(lines) + "\n\n"


def link_modules(body: str, modules: dict | None = None) -> str:
    """Point **discovery-x** mentions at their module file."""
    modules = MODULES if modules is None else modules
    return re.sub(
        r"\*\*(discovery-[a-z-]+)\*\*(?! \(`modules/)",
        lambda m: f"**{m.group(1)}** (`modules/{m.group(1)}.md`)" if m.group(1) in modules else m.group(0),
        body,
    )


def rewrite_paths(body: str, name: str) -> str:
    return re.sub(r"(?<![\w/.])(references|templates)/", rf"modules/{name}/\1/", body)


def dev_stamp(version: str) -> str:
    """'' for a clean checkout of the release tag; otherwise the commit, marked when there are uncommitted changes."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False).stdout.strip()
    sha = git("rev-parse", "--short", "HEAD")
    if not sha:
        return ""
    dirty = bool(git("status", "--porcelain", "--", ".", ":!dist", ":!.e2e", ":!.claude"))
    if not dirty and git("tag", "--points-at", "HEAD") and f"v{version}" in git("tag", "--points-at", "HEAD").split():
        return ""
    return f"Development build {sha}{' with local changes' if dirty else ''} of {version}."


def build(out: Path, target: str = "quick", stamp: str = "") -> Path:
    if target not in TARGETS:
        raise ValueError(f"unknown target {target!r}: use one of {', '.join(TARGETS)}")
    if out.exists():
        shutil.rmtree(out)
    harness, modules = HARNESS[target], MODULES
    if harness.format == "quick-plugin":
        skill_out = out / "skills" / ENTRY
        (skill_out / "modules").mkdir(parents=True)
        for f in PACKAGE_FILES:
            shutil.copy2(ROOT / f, out / f)
        readme = out / "README.md"
        readme.write_text(absolute_links(readme.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        skill_out = out
        (skill_out / "modules").mkdir(parents=True)
        shutil.copy2(ROOT / "LICENSE", skill_out / "LICENSE")

    entry_fm, entry_body = split((SKILLS / ENTRY / "SKILL.md").read_text(encoding="utf-8"))
    triggers = field(entry_fm, "trigger").strip('"').split()
    patterns = pattern_entries(entry_fm)
    tools = inline_list(field(entry_fm, "tools"))

    routing = ["## Modules", "", harness.routing, "",
               "| Module | Phase | Use it to |", "|--------|-------|-----------|"]

    for name, (phase, purpose) in modules.items():
        src = SKILLS / name
        fm, body = split((src / "SKILL.md").read_text(encoding="utf-8"))
        triggers += field(fm, "trigger").strip('"').split()
        patterns += pattern_entries(fm)
        tools += inline_list(field(fm, "tools"))
        routing.append(f"| `modules/{name}.md` | {phase} | {purpose} |")

        body = body.lstrip("\n")
        title, _, rest = body.partition("\n")
        module = f"{title}\n\n{inputs_as_markdown(fm)}{rest.lstrip()}"
        module = link_modules(rewrite_paths(module, name), modules)
        (skill_out / "modules" / f"{name}.md").write_text(module, encoding="utf-8")
        for sub in ("references", "templates"):
            if (src / sub).is_dir():
                shutil.copytree(src / sub, skill_out / "modules" / name / sub)

    for extra in (SKILLS / ENTRY).iterdir():
        if extra.name != "SKILL.md":
            (shutil.copytree if extra.is_dir() else shutil.copy2)(extra, skill_out / extra.name)

    def unique(seq: list[str]) -> list[str]:
        return list(dict.fromkeys(seq))

    purposes = "; ".join(p for _, p in modules.values())
    description = (
        "Runs AI-DLC Discovery end to end in five phases (Signals, Working Backwards, Prototype, "
        "Validate, Handoff), from customer feedback to a Discovery brief the team builds from. Use it to start or "
        f"continue Discovery, or for one job on its own: {purposes}."
    ) + (f" {stamp}" if stamp else "")
    # Keep the entry's frontmatter, minus the keys rebuilt from all skills.
    kept, skipping = [], False
    for line in entry_fm.splitlines():
        key = re.match(r"^([a-z_-]+):", line)
        if key:
            skipping = key.group(1) in ("description", "trigger", "patterns", "depends-on", "tools")
            if skipping:
                continue
        elif skipping and line.startswith(" "):
            continue
        kept.append(line)
    if harness.format == "quick-plugin":
        frontmatter = "\n".join(
            kept[:3]
            + [f'description: "{description}"', f'trigger: "{" ".join(unique(triggers))}"', "patterns:"]
            + unique(patterns)
            + kept[3:]
            + [f"tools: [{', '.join(unique(tools))}]"]
        )
    else:
        # Agent Skills frontmatter: name and description are what the harness reads.
        frontmatter = "\n".join([f"name: {ENTRY}", f'description: "{description}"', "license: MIT-0",
                                  "metadata:", f'  version: "{field(entry_fm, "version").strip(chr(34))}"',
                                  f"  harness: {target}"])

    body = link_modules(entry_body, modules)
    marker = "## Shared rules"
    extra = ""
    if harness.section:
        extra = harness.section.read_text(encoding="utf-8").rstrip() + "\n\n"
    body = body.replace(marker, "\n".join(routing) + "\n\n" + extra + marker, 1)
    (skill_out / "SKILL.md").write_text(f"---\n{frontmatter}\n---\n{body}", encoding="utf-8")
    adapt(skill_out, harness)
    return out


def adapt(skill: Path, harness: Harness) -> None:
    """Reword the built skill for a harness: its slots first, then its tool names, in every Markdown file."""
    repeated = re.compile(f"{re.escape(harness.repeats)}(, {re.escape(harness.repeats)})+") if harness.repeats else None
    for path in skill.rglob("*.md"):
        before = path.read_text(encoding="utf-8")
        text = resolve(before, harness, path.relative_to(skill).as_posix())
        for old, new in harness.tools.items():
            text = text.replace(old, new)
        if repeated:
            text = repeated.sub(harness.repeats, text)
        if text != before:
            path.write_text(text, encoding="utf-8")


def package(out: Path, target: str = "quick") -> Path:
    """Zip the built folder beside it, with the folder at the top, as the archive the harness installs from."""
    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    archive = out.parent / f"aidlc-discovery-{target}-v{version}.{HARNESS[target].archive}"
    archive.unlink(missing_ok=True)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, Path(ENTRY) / f.relative_to(out))
    return archive


def main(argv: list[str]) -> int:
    target, release, every = "quick", "--release" in argv, "--all" in argv
    argv = [a for a in argv if a not in ("--release", "--all")]
    if argv[:1] == ["--target"] and len(argv) > 1:
        target, argv = argv[1], argv[2:]
    if target not in TARGETS:
        print(f"Unknown target {target!r}: use one of {', '.join(TARGETS)}", file=sys.stderr)
        return 2
    if every and argv:
        print("--all builds every harness in its default folder: give no output folder", file=sys.stderr)
        return 2
    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    stamp = "" if release else dev_stamp(version)
    if stamp:
        print(stamp)
    for target in (TARGETS if every else (target,)):
        default = ROOT / "dist" / target / "aidlc-discovery"
        out = build((Path(argv[0]) if argv else default).resolve(), target, stamp)
        print(f"Built {out}")
        print(f"Packaged {package(out, target)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
