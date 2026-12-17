---
name: discovery-prototype
display_name: "AI-DLC Discovery: Prototype"
icon: "🔨"
description: "Prototype phase of AI-DLC Discovery: builds a polished, clickable prototype of the core user flow, with several screens shown on a phone and in a desktop browser, in one self-contained HTML file, aimed at the riskiest assumption, then gets the persona critique and iterates with the team. Use when the user wants to build, change, or share a prototype, mockup, or click-dummy for a Discovery use case."
trigger: "prototype click-dummy mockup"
patterns:
  - pattern: '(?i)\b(?:build|create|generate|make|update|iterate)\b.{0,15}?\b(?:prototype|click-?dummy|mock-?up)\b'
    confidence: 0.90
inputs:
  - name: project
    description: "Project folder name under discovery/."
    type: string
    required: true
  - name: use_case
    description: "The selected use case."
    type: string
    required: true
  - name: design_standards
    description: "Optional: the team's design, as files in the working folder (a design system, CSS or design tokens, a brand guide, screenshots of the current product) or a description of the look."
    type: string
    required: false
depends-on: [discovery-personas]
tools: [file_read, file_write, open_in_session_tab]
version: "3.2.1"
license: MIT-0
---

# AI-DLC Discovery: Prototype

## Overview

A prototype gives the team and its personas something to react to, which teaches more than another document. This skill turns the PRD into a prototype that looks like the team's real product: the core user flow as several screens, shown side by side on a flow board, clickable on a phone, and laid out for a desktop browser. It is one self-contained HTML file with no dependencies, built so the riskiest assumption can be tested in it. The team clicks through it as its main persona would, the personas critique it in their own voices, and the team changes it at least once before Validate tries to break it.

## Workflow

### Step 1: Plan the screens
- **Mode**: `agentic`
- **Input**: `prd.md`, `prfaq.md`, `riskiest-assumption.md`, the personas, the `## Surfaces` table of `PROJECT.md`
- **Output**: A screen plan and its surfaces, shown to the team
- **Validate**: The team confirms the plan, and one screen is marked as the test moment for the riskiest assumption
- **On failure**: If the PRD has no P0 features, return to **discovery-working-backwards**

Plan the core user flow as 4 to 8 screens: the entry point, the steps of the main task, the confirmation, and the main unhappy path. For each screen, give one line: what the persona sees and does, and which P0 requirement it carries. Mark the test moment, where the riskiest assumption becomes visible. When the PRD has an AI feature block, the screens that show the AI feature use its sample outputs, word for word, labelled as sample output from the first-draft prompt, so the team and the persona critique react to real AI output. Include at least one edge or negative case on screen. When the Signal Analysis Report has telemetry, name the journey step the test moment is meant to change (for example, the step where most sessions leave for Contact us). Name the surfaces: one per row of the `## Surfaces` table that a persona uses, and the primary surface, the one the main persona uses, which the Flow board shows and every persona walks. When the table says "Not given", or `PROJECT.md` has no `## Surfaces` table, propose them from the personas' devices, or a phone app and a desktop website when the personas name none, and write the table once the team confirms. A surface with no screen of its own, such as email or a phone line, is shown as the screen the team picks, such as the email in a mail app. For the look, name what you will take it from: the `Design:` line of `PROJECT.md` (files in `discovery/design/`, links), `{{design_standards}}`, or the current-product map; when there is none, propose a visual direction in one line for the presets (for example "warm neutrals, serif headings, one green accent"). Ask the team to confirm, cut, or add. A focused flow that tests the assumption beats a complete app.

### Step 2: Build
- **Mode**: `agentic`
- **Tool**: `file_write`, then `open_in_session_tab`
- **Input**: The confirmed screen list and surfaces; `{{design_standards}}` if given
- **Output**: `discovery/{{project}}/prototype/v1.html`, copied to `prototype/index.html`; `prototype/versions.md` and `prototype/notes.md`<!--slot:prototype-build-shown-->; the build open in a session tab<!--/slot-->
- **Validate**: Every must-have below is present, and every item on the quality bar in `references/html-prototype.md` passes
- **On failure**: If a must-have is missing, the shell was edited outside the markers; start again from a fresh copy of the shell

Build every version from the shell, never from scratch and never by editing an earlier version's layout:

1. Load `references/prototype-shell.md` and `references/html-prototype.md` with `file_read`, and `references/frame-template.md` when the look comes from the team's design or the current-product map, or a surface is not a phone or a desktop browser. The shell is the single HTML code block in `prototype-shell.md`; copy all of it.
2. Write the new version as an exact copy of that code block, changing **only** the region between the `EDIT BELOW` and `EDIT ABOVE` markers: the settings, as JSON (product, version, tagline, test moment, where the state starts, the surfaces, the primary surface, the project language, and, in a project language other than English, the shell's labels translated), one frame template per surface (see `references/html-prototype.md`), and one `<template data-screen>` per planned screen, 4 to 8, which every surface shows, plus a `<template data-surface data-for>` for a surface that needs its own layout of a screen. Leave the walkthroughs block as `[]`: the persona critique fills it in.
3. Keep everything outside the markers exactly as it is in the shell, the script to the character: the browser runs it only when it matches the hash in the shell's policy. The shell already provides the Flow view, a view per surface, the Personas view, the screen list, the routes (`#/flow`, `#/surface-id/screen-id`, `#/replay/persona-id/step`), steppers, the Show test moment toggle, and the persona replay. Those are what make it a professional prototype, so never remove or rebuild them.

Put the design into the screens: the persona's real content, the states, one failure state, and the element under test marked with `class="test-moment"` on the screen that has `data-test-moment`. What changes within a screen, such as a menu that opens or a choice that changes where a button leads, stays in that screen with `data-set` and `data-show` (see `references/html-prototype.md`), so the flow keeps one screen per step on every surface. Put the look in the frame templates: write them from the team's design with `references/frame-template.md`, or keep the presets and adjust only their `<style data-theme>` blocks (for example the accent color); never edit the shell's styles.

Write the first entry in `prototype/versions.md`, and the screens, core flow, and test moment in `prototype/notes.md`. <!--slot:prototype-flow-view-->Then open it on the **Flow** view (`v1.html#/flow`), so the team sees the whole journey before clicking through it.<!--/slot--> When the look comes from the team's design or the current-product map, then show each surface's view next to it, and ask once whether they look and feel like their product. Fix what the team names in the frame templates of `v1.html`, and say so in its row in `versions.md`: until the personas have walked it, v1 may change.

### Step 3: Team click-through
- **Mode**: `agentic`
- **Input**: The first build
- **Output**: The team's reactions
- **Validate**: The team walked the core flow and the test moment
- **On failure**: None

Show the Flow view, then ask the team to click through the core flow in the view of the surface the main persona uses. Ask: where would this person hesitate? Does the test moment make the riskiest assumption visible? Note the reactions; do not change the prototype yet.

### Step 4: Persona critique
- **Mode**: `agentic`
- **Input**: The first build, the personas, the riskiest assumption
- **Output**: `discovery/{{project}}/prototype/persona-critique.md`; the walkthroughs in the critiqued version (and in `index.html`, its copy)
- **Validate**: Every persona walked the flow on the real screens, step by step, and gave a day-one adoption score
- **On failure**: If the personas are missing, ask **discovery-personas** to generate them

Use **discovery-personas** in `critique` mode. Teams often find little to change on their own first click-through; the personas, each grounded in its customer quotes, usually find the problems that matter. Each persona's walk is recorded tap by tap in the version it critiques, so the team can watch it in the Personas view.

### Step 5: Iterate
- **Mode**: `agentic`
- **Input**: The team's reactions and the critique's findings
- **Output**: A new version, `prototype/v2.html` (then `v3.html`, and so on), copied to `prototype/index.html`; `prototype/versions.md` and `prototype/notes.md` updated; `prototype/compare.html`
- **Validate**: At least one new version, logged in `versions.md` with the finding or request behind each change; earlier versions untouched
- **On failure**: None

First open the critiqued version on the **Personas** view (`v[N].html#/replay`), the same way as the build in Step 2, and tell the team in one line: pick a persona, then press Play or step through. Each step shows the real screen, what the persona taps and where it leads, and what they think. Then show the critique's findings next to the team's own reactions, each with its link to the step where it shows, and ask which to fix now. Make the changes in plain language. A fix that promises a capability nobody has confirmed (holding seats, sending health or financial data by email or link, a real-time feed) is a question for the build, not a design detail: before adding it, tell the team what it depends on and who must confirm it. If they keep it, log it in `versions.md` as Needs evidence and list it in `notes.md` as a feasibility or compliance question for Validate. Record in the critique which findings were fixed and which were not, and why. Stop when the prototype is good enough to start a conversation, not when it is finished.

A new version starts with the walkthroughs block as `[]`: the walkthroughs belong to the version the personas walked. It keeps the surfaces and the primary surface as v1 set them. The team may change the look in any version, in the frame templates; such a change never changes the screens or the flow. When a change of look touches what the critique found (the test moment elements, how visible an element a persona missed is, contrast), list it in `notes.md` for the Validate re-walk.

Every build or iteration is a **new version file**. Never overwrite a version the personas have walked: the team may want to go back, and Validate picks one. Copy the latest to `index.html`, so links keep working, until the team picks another.

In `versions.md`, add one row per version: what changed, why (the critique finding, the team's reaction, or the request), and who asked. Say whether a change is to the look or to the screens. In `notes.md`, keep the screens, the core flow, and the test moment up to date for the current version. Handoff uses both for the brief's prototype section.

Once there are two versions or more, write `prototype/compare.html` from `references/prototype-compare.md`, changing only its JSON settings between the markers: one entry per version with its file and the change from `versions.md`, `chosen` once Validate picks one, and the surfaces, the language, and the labels as in the prototype. It shows the versions side by side on the Flow, Mobile, or Desktop view.

### Optional: In-codebase prototype
When the working folder is the product's own repository and the harness can run code, the team can ask for a disposable prototype in the real product: follow `references/codebase-prototype.md`. It is never <!--only:quick-->offered in AWS Quick, and never <!--/only-->started without the team asking.

## Output

- `prototype/v1.html`, `v2.html`, …: every version, never overwritten, each a single file with a Flow view and a view per surface, and a Personas view once the personas have walked it
- `prototype/index.html`: a copy of the current or chosen version
- `prototype/versions.md`: the version log
- `prototype/compare.html`: the versions side by side, once there are two or more
- `prototype/persona-critique.md`: written by **discovery-personas**, with which findings the iteration fixed
- `prototype/notes.md`:

```markdown
# Prototype notes: [use case]

## Screens
### [Screen name]
Purpose / main elements / actions

## Core flow
1. ...

## Test moment
Where the riskiest assumption is tested, and what the team expects to see.

## Surfaces
| Surface | Frame template |
|---------|----------------|
| [label] (`[id]`), primary | [Preset, or generated] |

## Look
Presets, or generated from [the sources read], with what was taken from each.

```

`prototype/versions.md`:

```markdown
# Prototype versions: [use case]
Current: v[N] | Chosen for the handoff: [v[N], or "not yet"]

| Version | Date | What changed | Why | Asked by |
|---------|------|--------------|-----|----------|
| v1 | ... | First build from the screen plan | - | - |
| v2 | ... | ... | Critique finding 1: ... | Team |
```

## Lessons Learned

### Do
- Mark the test moment before building.
- Run the persona critique before iterating; it finds what the team misses.
- Save every iteration as a new version, and log why it changed.
- Use realistic content from the personas and signals.
- Keep it to one file so anyone can open it.

### Don't
- Build every P1 feature; the prototype tests an idea, not a release.
- Stretch the phone layout to fill a desktop screen; design the desktop view for its width.
- Add a backend, logins, external libraries, files from the web, or scripts of your own.
- Polish before the first click-through.

### Common Failures
- **The prototype looks finished but tests nothing.** Go back to the test moment.
- **The team iterates on colors.** Ask what the persona would trip over instead.
- **The prototype does not look or feel like the team's product.** Its layout, navigation, components, or wording differ from what the team ships, so the team reacts to the look instead of the idea. Write the frame templates again from the team's design standards or screenshots; do not patch colors one by one, and do not change the flow to match the current product.
- **The file breaks after an edit.** Rewrite the affected screen rather than patching repeatedly.

### When to Ask the User
- Which screens to cut.
- Whether the test moment is right.
- What the look comes from, and whether the prototype looks like the product.
- When to stop iterating.
