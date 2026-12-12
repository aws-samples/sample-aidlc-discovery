## Running in your tool

This build of the skill is for any assistant that can read and write files in a working folder and run `python3`. The modules are written for several harnesses; this section says how their steps work here. It applies in every phase.

**Tools.** Where a module names a tool: your file tools read a file, write a new one, and change part of one; your search tools find text and files in the working folder; `python3` in the shell does counts, aggregation, and weighted scores. Use the tools in your own tool list: their names depend on the tool you run in. If you cannot read a PDF or Word file with your file tools, extract its text with `python3` first; if that fails, tell the team which files you could not read and ask for a text or CSV export. Never guess what a file says. Every artifact is a file. When a module says to copy a template exactly (the prototype shell, `compare.html`), do not retype it: extract the code block from the reference file with `python3`, write it to the new file, then change only the marked region. Check that everything outside the markers is unchanged. Copy a surface preset from `surface-presets.md` the same way: extract its code block with `python3`, put it in the version's marked region, and change only its `<style data-theme>` block.

**The working folder** is the folder the user opened or named for this work. Save `discovery/` there, never in a temporary or scratch folder, which the team does not see and may lose. If you cannot tell which folder it is, ask once before Setup. Keep scripts out of `discovery/`: run Python inline (`python3 - <<'EOF'`) or save the script in a temporary folder. Never delete a file in `discovery/`; a superseded file stays.

**This skill's folder** is the folder that holds this `SKILL.md`. Every `modules/...` and `references/...` path in this skill and its modules is relative to it. These files ship with the skill; they are not in the working folder.

**Asking the team.** Each round appears in chat in the format in "Asking the team". If your tool can show answer buttons or question cards, also put the questions that have a small set of answers there, with the recommended answer first. Questions that need free text stay in chat. In unattended runs, show no buttons.

**Lookups in parallel.** Where "Asking the team" says to dispatch a sub-agent, do so only if your tool has sub-agents: give it the file paths and the one fact to find, and ask the rest of the round meanwhile. Otherwise look the fact up yourself before you ask.

**Showing a file to the team.** The journey app, prototypes, `compare.html`, and survey pages are HTML files that need no server. If your tool has a file preview, open the file there. Otherwise give the team the file's path in one line and ask them to open it in a browser. A page never reloads by itself: at every checkpoint, show it again or tell the team to reload it.

**The journey app** (see `references/journey-app.md`) works the same way here, with three differences:

1. Never copy the shell by hand. Set `SHELL` in the update to `references/journey-shell.md` in this skill's folder, and the update writes `journey.html` from it when the file is missing or changed. `PROJECT` is the project folder.
2. Show it as "Showing a file to the team" says, after Setup and at every checkpoint.
3. Before an update at the end of a phase, keep `PROJECT.md`'s `## Phase status` current, in the format in Output: the progress board's table with its Key artifact column, and the three lists. The app reads them from there; the chat alone does not reach it.

**Prototypes.** Show every new version as "Showing a file to the team" says, then update the journey app, which holds every version, clickable in place. The shell works as it is: never edit it to make it fit.

**Unattended runs** follow the same steps without buttons and without showing files: update the journey app at the end of every phase.

