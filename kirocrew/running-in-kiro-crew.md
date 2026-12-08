## Running in Kiro Crew

This build of the skill runs in Kiro Crew, from a chat in its dashboard. The modules are written for several harnesses; this section says how their steps work here. It applies in every phase.

**Tools.** Where a module names a tool: your file tools read a file, write a new one, and change part of one; `python3` in the shell does counts, aggregation, and weighted scores, and `grep` in the shell searches the working folder. The names of the file tools depend on the agent harness the chat runs on, so use the ones in your tool list. Every artifact is a file. When a module says to copy a template exactly (the prototype shell, `compare.html`), do not retype it: extract the code block from the reference file with `python3` in the shell, write it to the new file, then change only the marked region. Check that everything outside the markers is unchanged.

**The working folder** is the chat's project folder, the one the session context names as the active project. Save `discovery/` there. Never save it under `$KIROCREW_SCRATCH` or `/tmp`: Kiro Crew reclaims the scratch folder when the session's processes end, and a session restart can end them, so the team would lose its artifacts. If the chat has no project folder, or the user wants Discovery somewhere else, ask once for the folder before Setup. Keep scripts out of `discovery/`: run Python inline (`python3 - <<'EOF'`) or save the script under `$KIROCREW_SCRATCH`. Never delete a file in `discovery/`; a superseded file stays.

**This skill's folder** is the folder that holds this `SKILL.md`. The skills index at the start of the session gives its path, usually `~/.kiro/crew/skills/aidlc-discovery/`. Every `modules/...` and `references/...` path in this skill and its modules is relative to it. These files ship with the skill; they are not in the working folder.

**Asking the team.** Each round appears in chat in the format in "Asking the team", as the record. When the round has questions with a small set of answers, end the message with the dashboard's answer buttons, an `[OPTIONS: ...]` line, with the recommended answer first, and each label in the team's voice, short enough to read as one line ("Yes, keep these four", not "Should we keep them?"). A label is sent alone, so each one says the whole answer: for a round of several questions, offer "Yes to all" as the first option and one option per question the team is most likely to change. Questions that need free text, such as the team's expectations before Signals, stay in chat without buttons. In unattended runs, show no buttons.

**Lookups in parallel.** Where "Asking the team" says to dispatch a sub-agent, use Kiro Crew's `spawn_run` with the file paths and the one fact to find, and ask the rest of the round meanwhile. With a small dataset, read it yourself instead.

**Showing HTML files.** The journey app, prototypes, `compare.html`, and survey pages are files the team opens in the side panel's **Preview** tab:

1. Serve the project folder on a loopback port that is not the dashboard's own, with an explicit bind address: `python3 -m http.server [port] --bind 127.0.0.1 --directory discovery/{{project}}`. Pick the port per project: if a server you started for this project still answers, reuse it; otherwise take a free port, starting from 8765, and never one that serves another folder (an earlier project's server can still hold 8765). Name the unit after the project and the port, and write the port in `PROJECT.md` so a resumed session finds it. Start it so it outlives your turn (on Linux, `systemd-run --user`); a process started with `nohup` or `&` stops when the runtime restarts. Before each checkpoint, check that it still answers, and start it again if it does not.
2. Put the Preview marker on its own line in your reply, once the server answers: `<!-- kirocrew:preview url="http://127.0.0.1:[port]/journey.html?v=[step]" -->`. The Preview tab shows a **Load preview** card; tell the team to choose it. The first time, the tab asks to allow the address once.
3. The Preview tab ignores a URL it has already shown. At every checkpoint, change the `?v=` value (for example `?v=signals-step6`), so the card offers the latest version. For a prototype, point at the view: `prototype/v2.html#/flow`, or `#/replay` after the persona critique.
4. The Preview tab opens loopback addresses on the computer the dashboard runs in. When the team opens the dashboard from another computer, for example a laptop connected to a remote development machine, the address only works after the team forwards the port, for example `ssh -N -o ExitOnForwardFailure=yes -L [port]:127.0.0.1:[port] [host]`, with the port the server uses. Say so in one line when the card shows "cannot reach the preview server" and the server answers on your side. If forwarding is not possible, send the file with `file_send`: it opens in any browser, because the journey app and the prototypes need no server.

**The journey app** (see `references/journey-app.md`) works the same way here, with three differences:

1. Never copy the shell by hand. Set `SHELL` in the update to `references/journey-shell.md` in this skill's folder, and the update writes `journey.html` from it when the file is missing or changed. `PROJECT` is the project folder.
2. Show it as "Showing HTML files" says, after Setup and at every checkpoint. It never reloads by itself, so the team's view changes only when it loads the card.
3. Before an update at the end of a phase, keep `PROJECT.md`'s `## Phase status` current, in the format in Output: the progress board's table with its Key artifact column, and the three lists. The app reads them from there; the chat alone does not reach it.

**Prototypes.** Show every new version as "Showing HTML files" says, then update the journey app, which holds every version, clickable in place. The shell works in the Preview tab as it is: never edit it to make it fit.

**Resuming.** A dashboard chat can restart, and the conversation then continues from a summary. After a restart, read `PROJECT.md` and its `Now:` line before you write anything, check the preview server, and continue from the step it names, as "Start or resume" says.

**Unattended runs** follow the same steps without buttons and without the Preview marker: update the journey app at the end of every phase.
