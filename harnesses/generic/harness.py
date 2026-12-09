"""Generic: the skill folder itself, for a tool that has no harness of its own. section.md is "Running in your tool".

It names each tool by what it does, and assumes only that the assistant can read and write files in a
working folder and run python3. The end-to-end runs use this build (tests/e2e/run_e2e.py).
"""

NAME = "Generic"
FORMAT = "agent-skill"
ARCHIVE = "zip"

# How the entry skill tells the assistant to load a module.
ROUTING = "Each job lives in its own module, a companion file of this skill. Before you start any phase or job, read its module with your file tools from this skill's folder (see \"Running in your tool\" below), for example `modules/discovery-signals.md` in that folder, and follow it from the top. Never do a phase's work without its module loaded. Read a module's `references/` files the same way, only when the module says so. These files ship with the skill; they are not in the user's folders, so do not search the user's folders for them. When the user asks for one job on its own, read just that module, and \"Running in your tool\" below."

# The name of each tool, replaced in every Markdown file after the slots below.
TOOLS = {
    "`file_read_pdf`": "your file tools",
    "`file_read_docx`": "your file tools",
    "`file_rag_search`": "your search tools",
    "`file_read`": "your file tools",
    "`file_write`": "your file tools",
    "`run_python`": "`python3` in the shell",
    "`open_in_session_tab`": "your file preview",
    "`web_search`": "your web search tool",
    "`url_fetch`": "your web fetch tool",
}
# Replacing tool names can repeat one in a list ("X, X"): it is written once.
REPEATS = "your file tools"

# This harness's wording for each slot in skills/ (<!--slot:ID-->...<!--/slot-->). None keeps the wording in skills/.
REWRITES = {
    "answer-buttons": None,
    "journey-create-shell": "1. Set `SHELL` in the update, as \"Running in your tool\" says: the update writes `journey.html` from the shell.",
    "journey-open": "3. Show `journey.html` to the team (see \"Running in your tool\"). Then tell",
    "journey-checkpoint": "At a checkpoint, also show `journey.html` again, so the team sees the new version.",
    "journey-shell-again": "If it stops with \"copy the shell again\", check that `SHELL` points at `references/journey-shell.md` in this skill's folder, then run the update again.",
    "prototype-build-shown": "; the build shown to the team",
    "prototype-flow-view": "Then show it on the **Flow** view (`v1.html#/flow`) and update the journey app (see \"Running in your tool\" in the entry skill), so the team sees the whole journey before clicking through it.",
    "html-prototype-preview": "and show it to the team (see \"Running in your tool\" in the entry skill).",
    "signals-read-tools": "your file tools and your search tools",
    "signal-brief-own-tool": "in its own tool,",
    "handoff-runs-aidlc": "When the working folder is not the repository where the team will build,",
    "survey-dashboard-open": "(see \"Running in your tool\" in the entry skill)",
    "survey-tools": "your file tools, then your file preview or a browser",
}
