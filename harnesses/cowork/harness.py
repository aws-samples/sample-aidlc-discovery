"""Claude Cowork: the skill folder itself, installed from a .skill file. section.md is "Running in Cowork"."""

NAME = "Cowork"
FORMAT = "agent-skill"
ARCHIVE = "skill"

# How the entry skill tells the assistant to load a module.
ROUTING = "Each job lives in its own module, a companion file of this skill. Before you start any phase or job, read its module with `Read` at `${CLAUDE_SKILL_DIR}/` followed by its path, for example `${CLAUDE_SKILL_DIR}/modules/discovery-signals.md`, and follow it from the top. Never do a phase's work without its module loaded. Read a module's `references/` files the same way, only when the module says so. These files ship with the skill; they are not in the user's folders, so do not search the user's folders for them. When the user asks for one job on its own, read just that module, and \"Running in Cowork\" below."

# The name of each tool, replaced in every Markdown file after the sentences below.
TOOLS = {
    "`file_read_pdf`": "`Read`",
    "`file_read_docx`": "`Read`",
    "`file_rag_search`": "`Grep`",
    "`file_read`": "`Read`",
    "`file_write`": "`Write`",
    "`run_python`": "`python3` in the shell",
    "`open_in_session_tab`": "`present_files`",
}
# Replacing tool names can repeat one in a list ("X, X"): it is written once.
REPEATS = "`Read`"

# This harness's wording for each sentence in harnesses/sentences.py.
REWRITES = {
    "answer-buttons": "- In Cowork, also put the round on question cards, with the recommended answer as the first option (see \"Running in Cowork\"). The chat text still uses the format above.",
    "journey-create-shell": "1. Set `SHELL` in the update, as \"Running in Cowork\" says: the update writes `journey.html` from the shell.",
    "journey-open": "3. Show it with `present_files` (see \"Running in Cowork\"). Then tell",
    "journey-checkpoint": "At a checkpoint, also show `journey.html` again with `present_files`. Never publish it as an artifact: Cowork asks the user to approve every artifact call.",
    "journey-shell-again": "If it stops with \"copy the shell again\", check that `SHELL` points at this skill's `references/journey-shell.md`, then run the update again.",
    "config-data-location": "# Where it is: a folder relative to the working folder.",
    "prototype-tools": "`Write`, then `present_files`",
    "prototype-build-shown": "; the build shown with `present_files`",
    "prototype-flow-view": "Then show it with `present_files` and update the journey app (see \"Running in Cowork\" in the entry skill). It opens on the **Flow** view, so the team sees the whole journey before clicking through it.",
    "prototype-codebase-offer": "It is never started without the team asking.",
    "html-prototype-design-skill": "",
    "html-prototype-preview": "and show it with `present_files` (see \"Running in Cowork\" in the entry skill).",
    "codebase-prototype-no-repository": "",
    "product-map-greenfield": "(greenfield).",
    "signals-data-location": "a folder relative",
    "signals-read-tools": "`Read`, `Grep`, and `Glob`",
    "signals-product-map-skipped": " It never blocks Discovery.",
    "signal-brief-sources": "a folder or files the team names",
    "signal-brief-own-tool": "in its own Cowork or AWS Quick,",
    "handoff-runs-aidlc": "Cowork does not run AI-DLC:",
    "survey-dashboard-open": "(Cowork: show it with `present_files`; see \"Running in Cowork\" in the entry skill)",
    "survey-tools": "`Write`, then `present_files`",
}
