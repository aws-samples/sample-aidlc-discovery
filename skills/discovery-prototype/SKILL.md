---
name: discovery-prototype
display_name: "AI-DLC Discovery: Prototype"
icon: "🔨"
description: "Prototype phase of AI-DLC Discovery: builds a polished, clickable prototype of the core user flow, with several screens shown in each surface the use case needs (a phone, a desktop browser, a kiosk) and in the look of the team's product, in one self-contained HTML file, aimed at the riskiest assumption, then gets the persona critique and iterates with the team. Use when the user wants to build, change, or share a prototype, mockup, or click-dummy for a Discovery use case."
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

A prototype gives the team and its personas something to react to, which teaches more than another document. This skill turns the PRD into a prototype that looks like the team's real product: the core user flow as several screens, shown side by side on a flow board and clickable in each surface the use case needs, such as a phone, a desktop browser, or a kiosk. It is one self-contained HTML file with no dependencies, built so the riskiest assumption can be tested in it. The team clicks through it as its main persona would, the personas critique it in their own voices, and the team changes it at least once before Validate tries to break it.

## Workflow

### Step 1: Plan the screens
- **Mode**: `agentic`
- **Input**: `prd.md`, `prfaq.md`, `riskiest-assumption.md`, the personas, the `## Surfaces` table of `PROJECT.md`
- **Output**: A screen plan, shown to the team
- **Validate**: The team confirms the plan, and one screen is marked as the test moment for the riskiest assumption
- **On failure**: If the PRD has no P0 features, return to **discovery-working-backwards**

Plan the core user flow as 4 to 8 screens: the entry point, the steps of the main task, the confirmation, and the main unhappy path. For each screen, give one line: what the persona sees and does, and which P0 requirement it carries. Mark the test moment, where the riskiest assumption becomes visible. When the PRD has an AI feature block, the screens that show the AI feature use its sample outputs, word for word, labelled as sample output from the first-draft prompt, so the team and the persona critique react to real AI output. Include at least one edge or negative case on screen. When the Signal Analysis Report has telemetry, name the journey step the test moment is meant to change (for example, the step where most sessions leave for Contact us). Then plan the **surfaces**: the screens the product offers its customers, each on the device they use it on (see `references/html-prototype.md`). Take them from the `## Surfaces` table of `PROJECT.md`, which comes from the kickoff page; without it, from the personas' `devices` and context and from the PRD. Keep each row the use case's users (the PRD's primary users and the personas) use, even when other people use it too, and leave out a row only other people use, with one line on why: a surface for another role's work is a different flow, not a surface. Every surface has the same screens, the same flow, and the same test moment screen, and from each screen it goes to the same screens; the content, the layout, and the clickable elements of a screen may differ between surfaces. For each surface, give one line: who uses it, why it is needed, and whether it uses a preset (Mobile or Desktop, from `references/surface-presets.md`, only when no surface has a design from the team and the current-product map shows no look) or a generated frame template (`references/surface-template.md`, whenever any surface has a design or the current-product map shows the product's look, and for any other device). A surface with no design of its own takes the look of the others' designs. For a surface with no screen of its own, such as an email or a phone line, decide with the team how the prototype shows it as a screen. Name the **primary surface**, which the Flow view shows, and which surface each persona walks: of the surfaces in the persona's `devices`, the one on which they would do this task. A persona who does not do the task themselves, such as a buyer or someone the users turn to for help, walks the surface of the end users that is closest to how that persona sees the product, and judges it from their own role. When nothing says which surfaces, use Mobile and Desktop, with Mobile as the primary surface. For the look, name what you will take it from: each surface's Design in `PROJECT.md` and the design for every surface (files in `discovery/design/`, links), `{{design_standards}}`, or the current-product map; when the team gave none, propose a visual direction in one line for the presets (for example "warm neutrals, serif headings, one green accent"). Ask the team to confirm, cut, or add. A focused flow that tests the assumption beats a complete app. The surfaces and which persona uses which are fixed from here on.

### Step 2: Build
- **Mode**: `agentic`
- **Tool**: `file_write`, then `open_in_session_tab`
- **Input**: The confirmed screen and surface plan; `{{design_standards}}` if given
- **Output**: `discovery/{{project}}/prototype/v1.html`, copied to `prototype/index.html`; `prototype/versions.md` and `prototype/notes.md`<!--slot:prototype-build-shown-->; the build open in a session tab<!--/slot-->
- **Validate**: Every must-have below is present, and every item on the quality bar in `references/html-prototype.md` passes
- **On failure**: If a must-have is missing, the shell was edited outside the markers; start again from a fresh copy of the shell

Build every version from the shell, never from scratch and never by editing an earlier version's layout:

1. Load `references/prototype-shell.md` and `references/html-prototype.md` with `file_read`, and `references/surface-presets.md` or `references/surface-template.md` for each surface. The shell is the single HTML code block in `prototype-shell.md`; copy all of it.
2. Write the new version as an exact copy of that code block, changing **only** the region between the `EDIT BELOW` and `EDIT ABOVE` markers, and replacing its example: the `PROTOTYPE` settings (product, version, tagline, the flow, the surfaces, the primary surface, which persona uses which, the test moment, starting state); one frame template per surface, a preset copied exactly or one generated from the team's design; and one screen template per planned screen, 4 to 8, in every surface. Leave `WALKTHROUGHS` empty: the persona critique fills it in.
3. Keep everything outside the markers exactly as it is in the shell. The shell already provides the Flow view, a view per surface with its screen list, the Personas view, the routes (`#/flow`, `#/[surface]/[screen]`, `#/replay/[persona]/[step]`), the interactions, the Show test moment toggle, and the persona replay. Those are what make it a professional prototype, so never remove or rebuild them.

Put the design into the screens: the persona's real content, the states, one failure state, and the elements under test marked with `class="test-moment"` on the test moment screen, in every surface. Give every clickable element a `data-target`, the same one for the same click in every surface. Every surface has the same screens and the same flow, and from each screen it goes to the same screens; never change the flow for the persona who walks a surface. The content and the elements on a screen may differ between surfaces. Put the look in each surface's frame template: with a preset, adjust it only in its `<style data-theme>` block; never edit the shell's styles.

Write the first entry in `prototype/versions.md`, and the screens, core flow, and test moment in `prototype/notes.md`. <!--slot:prototype-flow-view-->Then open it on the **Flow** view (`v1.html#/flow`), so the team sees the whole journey before clicking through it.<!--/slot--> When the look comes from the team's design or the current-product map, then show each surface's view (`v1.html#/[surface]`) next to it, and ask once whether it looks and feels like their product. Fix what the team names in the frame templates of `v1.html`, and say so in its row in `versions.md`: until the personas have walked it, v1 may change. Later changes of look go into a new version in Step 5.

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
- **Validate**: Every persona walked the flow on the real screens of their surface, step by step, and gave a day-one adoption score
- **On failure**: If the personas are missing, ask **discovery-personas** to generate them

Use **discovery-personas** in `critique` mode. Teams often find little to change on their own first click-through; the personas, each grounded in its customer quotes, usually find the problems that matter. Each persona walks the surface set for them, and their walk is recorded click by click in the version it critiques, so the team can watch it in the Personas view.

### Step 5: Iterate
- **Mode**: `agentic`
- **Input**: The team's reactions and the critique's findings
- **Output**: A new version, `prototype/v2.html` (then `v3.html`, and so on), copied to `prototype/index.html`; `prototype/versions.md` and `prototype/notes.md` updated; `prototype/compare.html`
- **Validate**: At least one new version, logged in `versions.md` with the finding or request behind each change; earlier versions untouched
- **On failure**: None

First open the critiqued version on the **Personas** view (`v[N].html#/replay`), the same way as the build in Step 2, and tell the team in one line: pick a persona, then press Play or step through. Each step shows the real screen in the persona's surface, what the persona clicks and where it leads, and what they think. Then show the critique's findings next to the team's own reactions, each with its link to the step where it shows, and ask which to fix now. Make the changes in plain language. A fix that promises a capability nobody has confirmed (holding seats, sending health or financial data by email or link, a real-time feed) is a question for the build, not a design detail: before adding it, tell the team what it depends on and who must confirm it. If they keep it, log it in `versions.md` as Needs evidence and list it in `notes.md` as a feasibility or compliance question for Validate. Record in the critique which findings were fixed and which were not, and why. Stop when the prototype is good enough to start a conversation, not when it is finished.

A new version starts with `WALKTHROUGHS` empty: the walkthroughs belong to the version the personas walked. It keeps the surfaces and which persona uses which, as v1 set them. The team may change a surface's look in any version, in its frame template; such a change never changes the screens, the flow, or the clickable elements. A change to the flow, or a screen added or removed, goes into every surface; a change to a screen's content may go into one surface only. A fix for a problem that only one surface's sample showed goes into every surface where the problem can happen; where another surface's sample never shows that case, say so in `notes.md`. In `versions.md`, say which surfaces each change went into, and keep What differs in `notes.md` current. When a change of look touches what the critique found (the test moment elements, how visible an element a persona missed is, contrast), list it in `notes.md` for the Validate re-walk.

Every iteration is a **new version file**. Never overwrite a version the personas have walked: the team may want to go back, and Validate picks one. The only change to a version before its critique is the look check on v1 in Step 2. Copy the latest to `index.html`, so links keep working, until the team picks another.

In `versions.md`, add one row per version: what changed, why (the critique finding, the team's reaction, or the request), and who asked. Say whether a change is to the look or to the screens. In `notes.md`, keep the screens, the core flow, and the test moment up to date for the current version. Handoff uses both for the brief's prototype section.

Once there are two versions or more, write `prototype/compare.html` from `references/prototype-compare.md`, changing only its `COMPARE` list between the markers: one entry per version with its file and the change from `versions.md`, and `chosen` once Validate picks one. Its view buttons are Flow and the surfaces, the same in every version. It shows the versions side by side on the view the team picks, each in its own look.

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
| Surface | Label | Frame template | For whom | Why | What differs |
|-----------|-------|----------------|----------|-----|--------------|
| mobile | Mobile | Preset / Generated from [source] | [personas] | ... | Sample: [the case this surface's sample data shows, if it differs]. Only here: [features or elements only this surface has, if any]. Or None |

Left out: [each row of the Surfaces table in `PROJECT.md` that is not a surface here, and why; or None]

## Primary surface
[surface id], shown on the Flow view

## Persona surfaces
| Persona | Surface |
|---------|-----------|
| [persona id] | [surface id] |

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
- Stretch a phone layout to fill a wide screen; design each surface's screens for its width.
- Use a surface for a different role's app; every surface has the same screens and flow.
- Add a backend, logins, or external libraries.
- Polish before the first click-through.

### Common Failures
- **The prototype looks finished but tests nothing.** Go back to the test moment.
- **The team iterates on colors.** Ask what the persona would trip over instead.
- **The prototype does not look or feel like the team's product.** Its layout, navigation, components, or wording differ from what the team ships, so the team reacts to the look instead of the idea. Generate the surface's template again from the team's design standards or screenshots; do not patch colors one by one, and do not change the flow to match the current product.
- **The file breaks after an edit.** Rewrite the affected screen rather than patching repeatedly.

### When to Ask the User
- Which screens to cut.
- Which surfaces the personas need, and what the look comes from.
- Whether the test moment is right.
- When to stop iterating.
