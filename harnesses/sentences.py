"""The sentences in skills/ whose wording depends on the harness, each stated once.

Each entry is an id, the file in the built skill, and the sentence as skills/ has it, which is
the wording for AWS Quick. Every other harness gives its own wording for every id, in REWRITES in
its harness.py. The build applies them in this order, and fails when a sentence is no longer in
its file, or when a harness has no wording for an id: a change to a source sentence cannot reach
a build unadapted.
"""

SENTENCES: dict[str, tuple[str, str]] = {
    "answer-buttons": (
        "SKILL.md",
        "- When the harness shows answer buttons (for example decision cards), make the recommended answer the first option. The chat text still uses the format above.",
    ),
    "journey-create-shell": (
        "references/journey-app.md",
        "1. Load `references/journey-shell.md` with `file_read`, and save its HTML code block to `discovery/{{project}}/journey.html` with `file_write`, exactly as it is. Never retype it from memory, shorten it, or reformat it.",
    ),
    "journey-open": (
        "references/journey-app.md",
        "3. Open `journey.html` with `open_in_session_tab`. Then tell",
    ),
    "journey-checkpoint": (
        "references/journey-app.md",
        "At a checkpoint, also open `journey.html` again with `open_in_session_tab`, so the session tab shows the new version.",
    ),
    "journey-shell-again": (
        "references/journey-app.md",
        "If it stops with \"copy the shell again\", do step 1 of \"Create it once\" again, then run the update again.",
    ),
    "config-data-location": (
        "config.default.md",
        "# Where it is: a folder relative to the working folder, or an AWS Quick Space name.",
    ),
    "prototype-tools": (
        "modules/discovery-prototype.md",
        "`file_write`, then `open_in_session_tab`",
    ),
    "prototype-build-shown": (
        "modules/discovery-prototype.md",
        "; the build open in a session tab",
    ),
    "prototype-flow-view": (
        "modules/discovery-prototype.md",
        "Then open it on the **Flow** view (`v1.html#/flow`), so the team sees the whole journey before clicking through it.",
    ),
    "prototype-codebase-offer": (
        "modules/discovery-prototype.md",
        "It is never offered in AWS Quick, and never started without the team asking.",
    ),
    "html-prototype-design-skill": (
        "modules/discovery-prototype/references/html-prototype.md",
        "In AWS Quick, also follow the bundled `html_design` skill's design principles where they apply.\n",
    ),
    "html-prototype-preview": (
        "modules/discovery-prototype/references/html-prototype.md",
        "and open it for a live preview (Quick: `open_in_session_tab`; other tools: open the file in a browser).",
    ),
    "codebase-prototype-no-repository": (
        "modules/discovery-prototype/references/codebase-prototype.md",
        "for AWS Quick (no repository), ",
    ),
    "product-map-greenfield": (
        "modules/discovery-signals/references/current-product-map.md",
        "(greenfield) or in AWS Quick.",
    ),
    "signals-data-location": (
        "modules/discovery-signals.md",
        "an AWS Quick Space name, or a folder relative",
    ),
    "signals-read-tools": (
        "modules/discovery-signals.md",
        "`file_rag_search` for a Space; `file_read` for a folder",
    ),
    "signals-product-map-skipped": (
        "modules/discovery-signals.md",
        " It never blocks Discovery, and in AWS Quick it is skipped.",
    ),
    "signal-brief-sources": (
        "modules/discovery-signal-brief.md",
        "a folder, a Space, or files the team names",
    ),
    "signal-brief-own-tool": (
        "modules/discovery-signal-brief.md",
        "in its own AWS Quick,",
    ),
    "handoff-runs-aidlc": (
        "modules/discovery-handoff.md",
        "AWS Quick does not run AI-DLC:",
    ),
    "survey-dashboard-open": (
        "modules/discovery-survey/references/results-dashboard.md",
        "(Quick: `open_in_session_tab`; Kiro/Claude Code: open it in the editor or browser)",
    ),
    "survey-tools": (
        "modules/discovery-survey.md",
        "`file_write`, `open_in_session_tab`",
    ),
}
