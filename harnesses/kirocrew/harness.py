"""Kiro Crew: the skill folder itself, unzipped into ~/.kiro/crew/skills/. section.md is "Running in Kiro Crew".

The names of the file tools depend on the chat's agent harness, so this build names what each tool does.
"""

NAME = "Kiro Crew"
FORMAT = "agent-skill"
ARCHIVE = "zip"

# How the entry skill tells the assistant to load a module.
ROUTING = "Each job lives in its own module, a companion file of this skill. Before you start any phase or job, read its module with your file tools from this skill's folder (see \"Running in Kiro Crew\" below), for example `modules/discovery-signals.md` in that folder, and follow it from the top. Never do a phase's work without its module loaded. Read a module's `references/` files the same way, only when the module says so. These files ship with the skill; they are not in the user's folders, so do not search the user's folders for them. When the user asks for one job on its own, read just that module, and \"Running in Kiro Crew\" below."

# The name of each tool, replaced in every Markdown file after the sentences below.
TOOLS = {
    "`file_read_pdf`": "your file tools",
    "`file_read_docx`": "your file tools",
    "`file_rag_search`": "`grep` in the shell",
    "`file_read`": "your file tools",
    "`file_write`": "your file tools",
    "`run_python`": "`python3` in the shell",
    "`open_in_session_tab`": "the Preview tab",
}
# Replacing tool names can repeat one in a list ("X, X"): it is written once.
REPEATS = "your file tools"

# This harness's wording for each sentence in harnesses/sentences.py.
REWRITES = {
    "answer-buttons": "- In Kiro Crew, also end the round with answer buttons, with the recommended answer first (see \"Running in Kiro Crew\"). The chat text still uses the format above.",
    "journey-create-shell": "1. Set `SHELL` in the update, as \"Running in Kiro Crew\" says: the update writes `journey.html` from the shell.",
    "journey-open": "3. Show it in the Preview tab (see \"Running in Kiro Crew\"). Then tell",
    "journey-checkpoint": "At a checkpoint, also offer `journey.html` again in the Preview tab with a new `?v=` value, so the team can load the new version.",
    "journey-shell-again": "If it stops with \"copy the shell again\", check that `SHELL` points at `references/journey-shell.md` in this skill's folder, then run the update again.",
    "config-data-location": "# Where it is: a folder relative to the working folder.",
    "prototype-tools": "your file tools, then the Preview tab",
    "prototype-build-shown": "; the build offered in the Preview tab",
    "prototype-flow-view": "Then offer it in the Preview tab on the **Flow** view (`v1.html#/flow`) and update the journey app (see \"Running in Kiro Crew\" in the entry skill), so the team sees the whole journey before clicking through it.",
    "prototype-codebase-offer": "It is never started without the team asking.",
    "html-prototype-design-skill": "",
    "html-prototype-preview": "and offer it in the Preview tab (see \"Running in Kiro Crew\" in the entry skill).",
    "codebase-prototype-no-repository": "",
    "product-map-greenfield": "(greenfield).",
    "signals-data-location": "a folder relative",
    "signals-read-tools": "your file tools, and `grep` in the shell",
    "signals-product-map-skipped": " It never blocks Discovery.",
    "signal-brief-sources": "a folder or files the team names",
    "signal-brief-own-tool": "in its own Kiro Crew, Cowork, or AWS Quick,",
    "handoff-runs-aidlc": "This skill does not run AI-DLC from Kiro Crew:",
    "survey-dashboard-open": "(Kiro Crew: offer it in the Preview tab; see \"Running in Kiro Crew\" in the entry skill)",
    "survey-tools": "your file tools, then the Preview tab",
}
