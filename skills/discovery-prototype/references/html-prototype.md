# HTML prototype

## Purpose

Turn the PRD, the PR/FAQ, and the riskiest assumption into a prototype that looks and behaves like the team's real product: a user flow of several screens that people can click through, shown in each surface the use case needs (a phone, a desktop browser, a kiosk, a tablet in a shop). It is still one self-contained file, so anyone can open it in a browser and share it, with no build and no server.

## Start from the shell

Every version starts as a copy of `prototype-shell.md`. The shell is the prototype's frame: the top bar, the views, the screen list, routing, the interactions, the test moment toggle, and the persona replay. You fill only the region between its `EDIT BELOW` and `EDIT ABOVE` markers: the settings, one frame template per surface, and the screens. The persona critique later fills in the walkthroughs, in the same region. The rest of this page describes what the finished file does and how to write good surfaces and screens.

## Surfaces

A **surface** is a screen the product offers its customers: the phone app, the website on a laptop, a kiosk in a shop, the screen in a car. Customers use a surface on a **device**. When the product looks different on two devices, such as a website on a phone and on a laptop, those are two surfaces. A surface with no screen of its own, such as an email, a text message, or a phone line, can be a surface too: decide with the team how the prototype shows it as a screen, such as the email in a mail app, the text message on a phone's lock screen, or the call as the menu the caller hears. In the prototype, a surface is the same screens and the same flow with that surface's look. Every surface has the same screens, the same flow, and the same test moment screen, and from each screen it goes to the same screens; the content, the layout, and the clickable elements of a screen may differ between surfaces. Write what differs in `notes.md`, keeping apart a different sample (another booking, another customer) and a feature only one surface has. A surface is never a different app for a different role: a seller's admin screens for a shopper's feature are a different flow, and do not fit in one prototype.

Choose the surfaces from the `## Surfaces` table of `PROJECT.md`, which comes from the kickoff page, keeping each row the use case's users use and leaving out a row only other people use; without it, from the personas (their `devices` and the context in which they would use it) and the PRD. When nothing says which ones, use Mobile and Desktop, with Mobile as the primary surface. Each surface gets a **frame template**:

- **A preset,** from `surface-presets.md`, when no surface has a design from the team, the current-product map shows no look, and the surface is a phone (Mobile) or a desktop browser (Desktop).
- **A generated frame template,** from `surface-template.md`, when the team gave a design you can read for any surface (the Design column of the `## Surfaces` table in `PROJECT.md`, the design for every surface, design standards, CSS, screenshots, or a description of the look), or when the current-product map shows the product's look, even for a phone or a desktop browser, and for any other device. A surface with no design of its own takes the look of the others' designs, so every surface looks like the same product.

The **primary surface** is the one the Flow view shows. Each persona walks one surface, set in `personaSurfaces`. The surfaces and which persona uses which are fixed from v1; later versions may change a surface's look, never its screens or its flow.

## What the file contains

The file opens on a top bar with the product name and these views:

1. **Flow.** A design board: every screen of the core flow side by side in the primary surface's frame, in order, each with a step number, a short title, and an arrow to the next. This is the view people look at first and screenshot for the readout.
2. **One view per surface.** The live, clickable prototype in that surface's frame, with the list of screens on its left. Clicking moves between screens exactly as the flow describes.
3. **Personas.** Shown once the persona critique has walked the version: pick a persona and replay their walk, step by step or with Play, on the real screens of their surface. Each step marks what they click and says where it leads, or that nothing happens, with what they think and their mood. The shell provides it; the critique fills in the `WALKTHROUGHS` list.

A **Show test moment** toggle highlights the elements where the riskiest assumption is tested, in every view, with a one-line note under the top bar on what the team wants to learn there.

## The screens

- **One screen per step of the core flow,** usually 4 to 8: entry point, the main task in its steps, confirmation, and the main unhappy path (an error, a late or missing state). Every P0 requirement appears on at least one screen.
- **Real states.** Empty, loading, success, and one failure state for the step the riskiest assumption depends on.
- **Navigation that works.** Buttons, cards, tabs, and back links move between screens and change what a screen shows, and small state survives navigation, for example a changed quantity or a chosen slot.
- **Views in the address.** Opening the file with `#/flow`, `#/[surface id]`, or `#/[surface id]/[screen id]` shows that view, so `compare.html` can show each version on the same view.
- **Realistic content** from the personas and the signals: real-looking product names, prices, times, and the persona's name. Never placeholder text.

## Technical rules

- **One file:** HTML, CSS, and JavaScript inline. No CDN, no external fonts or images, no build step. Images are inline SVG or CSS. Fonts are named, with fallbacks, and never embedded.
- **No backend:** all data is hard-coded sample content.
- **No scripts of your own:** the shell's interactions are the only behavior. A frame template or a screen holds HTML and CSS only.
- **Works offline,** in Chrome, Edge, Safari, and Firefox.
- **Size:** there is no fixed limit, but keep it lean: `journey.html` holds every version in full, so it grows with each version.

## Writing the edit region

**Settings.** `PROTOTYPE` is JSON (double-quoted keys and strings, no comments): `product`, `version`, `tagline`; `flow`, the screens in order with an `id`, a `title` (the step name on the Flow board), and a `caption` (one line on what the step proves); `surfaces`, each with an `id` and a `label`; `primarySurface`; `personaSurfaces`, the persona id to the surface id; `testMoment`, with the one `screen` that tests the riskiest assumption and a `note` on what the team wants to learn there; `state`, the starting values for the interactions; `lang`, the project language as a language tag, such as `en` or `ja`; and, when the project language is not English, `strings`. A surface id is lower-case letters, digits, and hyphens, never `flow` or `replay`. Write the texts people read in the project language: each surface's `label`, named as in the Surfaces table of `PROJECT.md` when the surface comes from it, each screen's `title` and `caption`, the `tagline`, and the test moment's `note`.

**The shell's labels.** The tabs, buttons, and notes the shell draws around the screens, such as Flow, The flow, Play, and Show test moment, are in English in the shell's `STRINGS` list. When the project language is not English, copy every key of that list into `strings` and translate its value, keeping each `{placeholder}`, such as `{n}`, as it is; the words around a placeholder may move to fit the language. Where a label names another one, as `flowTestMoment` names the Show test moment toggle and `flowPersonas` the Personas tab, use your translation of that label. Keep the "Replay check" and "Prototype check" messages in English: they are not in `STRINGS`. A later version copies `strings` from v1 unchanged.

**Frame templates.** One `<template data-surface="id" data-width="px" data-height="px">` per surface, inside `<div id="surfaces" hidden>`. It holds the surface's `<style>`, the frame, and one element with `data-screen-slot`, where the shell puts each screen. Its CSS applies only inside that surface's frames, so define the surface's CSS variables on `:host`. It has no clickable elements: put navigation the product shows on every screen, such as a tab bar, in each screen template. An element with `data-url="app.example.com"` shows that address with the screen id after it.

**Screens.** One `<template data-screen="screen-id" data-surface="surface-id">` for every screen in `flow` and every surface, inside `<div id="screens" hidden>`. Write each screen for its surface's width and context: do not stretch a phone layout across a desktop window. Every surface has the same screens and the same flow; never change the flow for the persona who walks a surface. The content of a screen may differ between surfaces.

**Interactions.** Give every element the persona can click a `data-target` that names it. From each screen, every surface goes to the same screens (`data-go`). Everything else may differ between surfaces: which elements lead there and how many, in which states they show, and what they change in the state (`data-set`, `data-toggle`, `data-inc`, `data-dec`). Give the same id to the elements that do the same thing in every surface, so the walks read alike; an element only one surface has gets its own id. Two elements with a `data-target` that can show at the same time never share an id, whether they are clicked or only looked at (`lookTarget`): the walk records which one the persona chose. A message row and a button that open the same message, for example, get two ids. An id appears more than once on a screen only for copies of one element that never show at once, each under a `data-show` on the same key with a different value, such as a list written once under `data-show="sort=price"` and once under `data-show="sort=time"`, or a Confirm button written once under `data-show="!pick=late"` and once under `data-show="pick=late"` that goes to the failure screen. The walk and the replay take the copy the state shows. Never use the `id` attribute in a screen: the Flow board shows each screen more than once.

| Attribute | What it does |
|-----------|--------------|
| `data-go="screen-id"` | Goes to that screen |
| `data-set="key=value"` | Sets a value; several: `"tab=fees; open=1"` |
| `data-toggle="key"` | Switches a value between on and off |
| `data-inc="key"`, `data-dec="key"` | Adds or takes one; `data-bind="key"` shows the number |
| `data-show="key=value"`, `data-show="key"`, and either with `!` in front, such as `data-show="!key=value"` | Shown only when the value matches; with `!`, only when it does not. Every key must be in `state` or in a `data-set`; the shell shows a "Prototype check" line for a key that nothing sets |
| `data-current="key=value"` | Marks the selected tab or option with `aria-current` |

The prototype is a design mockup clicked with a mouse: there is no typing, and a form field shows a sample value. An icon with no text gets an `aria-label` that says what it means.

**Test moment.** Mark each element to highlight with `class="test-moment"`, on the test moment screen in every surface. There may be several, and their number may differ between surfaces. Never style the class `test-moment` yourself: the shell draws the highlight.

<!--only:quick-->In AWS Quick, when you generate a frame template, also follow the bundled `html_design` skill's design principles where they do not conflict with the team's design.
<!--/only-->
## Flow

1. **Plan the screens and the surfaces with the team** (Step 1 of the skill): the flow, one line per screen, the test moment, the surfaces, the primary surface, and which persona uses which.
2. **Write** the frame templates (a preset or a generated one per surface), the settings, and every screen in every surface.
3. **Check it** against the quality bar below, and fix what fails before showing it.
4. **Save** it as the next version, `discovery/[project]/prototype/v[N].html`, never over a version the personas have walked (only v1 changes before its critique, in the look check), copy it to `prototype/index.html`, <!--slot:html-prototype-preview-->and open it for a live preview (Quick: `open_in_session_tab`; other tools: open the file in a browser).<!--/slot-->

## Quality bar

| Check | Must |
|-------|:----:|
| One self-contained file, no external requests | Yes |
| Flow and every surface's view work, and open from their addresses | Yes |
| Every screen has a template in every surface | Yes |
| Every P0 requirement appears on a screen | Yes |
| In every surface, every screen is reachable by clicking, and back works | Yes |
| Every clickable element has a `data-target`, and from each screen every surface goes to the same screens | Yes |
| In every surface, the test moment screen has at least one `class="test-moment"` element | Yes |
| The test moment is on the core flow, and every screen before it is a step of the main task, with no detour | Yes |
| Realistic content, no placeholder text | Yes |
| `lang` is the project language, and in a project language other than English, `strings` translates every key of the shell's `STRINGS` | Yes |
| The look follows the team's design or its current product, and the team confirmed it | Yes |
| A preset's own rules (contrast, 44-pixel targets, one accent color) | With a preset |
