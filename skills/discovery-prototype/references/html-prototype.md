# HTML prototype

## Purpose

Turn the PRD, the PR/FAQ, and the riskiest assumption into a prototype that looks and behaves like the team's real product: a user flow of several screens, shown on each surface the product reaches its customers through (the app on a phone, the website in a desktop browser, a kiosk), that people can click through. It is still one self-contained `index.html` file, so anyone can open it in a browser and share it, with no build and no server.

## Start from the shell

Every version starts as a copy of `prototype-shell.md`. The shell is the prototype's frame: the top bar, the views, the screen list, routing, steppers, and the test moment toggle. You fill only the region between its `EDIT BELOW` and `EDIT ABOVE` markers: the settings, the two frame templates, and the screens. The persona critique later fills in the walkthroughs, in the same region. The rest of this page describes what the finished file does and how to write good screens.

## What the file contains

The file opens on a top bar with the product name and its views:

1. **Flow.** A design board: every screen of the core flow side by side in the primary surface's frames, in order, each with a step number, a short title, and an arrow to the next. This is the view people look at first and screenshot for the readout.
2. **One view per surface,** named by its `label` in the settings, such as App and Website. Each shows the surface's frame with the live, clickable prototype, beside the screen list. Clicking moves between screens exactly as the flow describes, the same flow on every surface.
3. **Personas.** Shown once the persona critique has walked the version: pick a persona and replay their walk, step by step or with Play, on the real screens of the primary surface. Each step marks what they tap and says where it leads, or that nothing happens, with what they think and their mood. The shell provides it; the critique fills in the `persona-walkthroughs` block.

A **Show test moment** toggle highlights the screen and element where the riskiest assumption is tested, with a one-line note on what the team wants to learn there.

## The screens

- **One screen per step of the core flow,** usually 4 to 8: entry point, the main task in its steps, confirmation, and the main unhappy path (an error, a late or missing state). Every P0 requirement appears on at least one screen.
- **Real states.** Empty, loading, success, and one failure state for the step the riskiest assumption depends on.
- **Navigation that works.** Buttons, tabs, and back links move between screens with hash routes (`#/screen-id`), and small state survives navigation, for example a changed quantity or a chosen slot.
- **Views in the address.** Opening the file with `#/flow` or `#/` and a surface's id, such as `#/app`, shows that view, so `compare.html` can show each version on its Flow view.
- **Realistic content** from the personas and the signals: real-looking product names, prices, times, and the persona's name. Never placeholder text.

## Surfaces and their frame templates

The settings list the **surfaces** from the screen plan: each with an `id` (lowercase letters, digits, and hyphens, such as `app` or `web`) and a `label`, its tab's name in the project language. `primarySurface` is the one the Flow board shows and every persona walks; set both in v1, and keep them in later versions. The look of the screens lives in one **frame template** per surface in the edit region: `<template data-frame="app">`, with the surface's id. Each holds the frame, the CSS every screen uses in that view, and one element with `data-screen-slot`, where the shell puts each screen. The shell draws each frame in a shadow root of its own: its CSS applies only inside the frame, it never changes the shell's top bar or tabs, and the shell's CSS never reaches it. Every view uses them: the Flow board shows the primary surface's frame, each surface's view its own, and the persona replay the primary surface's.

When the team gave a design, or the current-product map shows the product's look, write every frame template from it with `frame-template.md`, even for a phone or a desktop browser, so the prototype looks like the team's product. Otherwise, use the **Mobile and Desktop presets** the shell comes with, a phone and a desktop browser: set each one's `data-frame` to the id of the surface it draws, and remove a preset no surface uses. A surface on another device, such as a kiosk or a car's screen, gets a frame template written with `frame-template.md`, in the presets' neutral look. With a preset:

- **Change only these:** its `<style data-theme>` block, to adjust the colors and fonts, for example `:host { --accent: #1f5fa8; }`; the time in the phone's status bar; the product name in the browser's site header; and the address in `data-url`. Leave the rest of the preset as it is.
- **Use its building blocks:** `s-title`, `s-sub`, `card`, `row`, `pill ok|warn|bad`, `btn`, `btn secondary`, `stepper`, `muted`, `small`.
- **Its own rules:** one neutral palette with a single accent color; a serif for headings and a system sans for body, from local font stacks; one primary action per screen, generous white space, clear headings, a consistent icon style (inline SVG); tap targets of at least 44 pixels.

Every frame template, a preset or not:

- **CSS variables on `:host`, never on `:root`,** no rules on `html` or `body`, and no `@media` rules or `<style media>` on the window's width, in either syntax (`max-width: 600px`, `width <= 900px`): in a shadow root, `:root`, `html`, and `body` match nothing, and a width query follows the browser window, not the frame.
- **Size.** `data-width` and `data-height` are the frame's full size in pixels. The shell scales the frame down to fit the window, down to half size, so draw it at full size and draw everything inside that box.
- **No clicks in the frame.** `data-go`, `data-set`, `data-show`, `data-inc`, and `data-dec` go in the screens, never in the frame template: the persona replay looks for what a persona taps only in the screens. Navigation the product shows on every screen, such as a tab bar, goes into each screen template. Keep it where the product shows it while the rest of the screen scrolls, for example with `position: sticky`, so a long screen never pushes it out of the frame.
- **Reserved.** Never style the class `test-moment`: the shell highlights it, and marks the persona's taps, on top of the design.
- **Accessible:** text contrast of at least 4.5:1, visible focus (`:focus-visible`), readable at 100% zoom, and an `aria-label` on every icon with no text. Where the team's product follows a stricter standard, follow it.
- **Calm motion only:** short fades or slides, respecting `prefers-reduced-motion`.

<!--only:quick-->In AWS Quick, also follow the bundled `html_design` skill's design principles where they do not conflict with the team's design.
<!--/only-->
## Technical rules

- **One file:** HTML and CSS inline, with no build step. Load nothing from the web: no `http:`, `https:`, or `//` URL in `src`, `href`, CSS `url()`, or `@import`, even in a link the screen shows. Images are inline SVG, CSS, or `data:` URLs, and fonts are named in local font stacks, never embedded. The prototype then works offline and sends nothing to another server. The shell's Content-Security-Policy makes the browser block anything loaded from the web, and every iframe, object, and embed, so such a file simply does not show.
- **No script of your own:** the shell's script is the only code, and the shell's Content-Security-Policy lets the browser run only that script, by its hash. The edit region has no `<script>` besides the two JSON blocks, `prototype-settings` and `persona-walkthroughs`, no `on...=` attribute such as `onclick`, and no `javascript:` URL: the browser blocks them all, and the shell's `data-go`, `data-set`, `data-inc`, and `data-dec` make the screens clickable. Copy the shell's script exactly: with one character changed, the browser blocks it, and the page shows only a line asking to copy the shell again.
- **No backend:** all data is sample content written into the screens; the settings hold only where the state starts (see **The state** below).
- **Works offline,** in Chrome, Edge, Safari, and Firefox, and on a phone browser.
- **Size:** keep it under about 200 KB.

## Writing screens for the shell

- One `<template data-screen id="..." data-title="..." data-caption="...">` per step, in flow order. The title is the step name on the Flow board; the caption is one line on what the step proves.
- Use the classes the frame templates style; with a preset, its building blocks. A screen has no `<style>` of its own: its CSS goes in the frame templates.
- Link screens with `data-go="next-screen-id"` on any button or card.
- **The state** is the set of named values the screens read, such as `plan` or `qty`. Each value is text, a number, or true or false; a stepper's value is a number, such as `2`, never `"2"`. A value the state has never been given matches nothing.
  - **Where it starts.** A screen opened without the taps that lead to it starts with the settings' `stateDefaults`, with that screen's entry in `initialScreenStates` on top. That is each screen on the Flow board, a screen picked from the screen list, opened from the address, or reloaded in a surface's view, and the first step of a persona's walk. In `stateDefaults`, give a start to every value a screen reads before a tap sets it, such as a stepper's count, or a choice the product makes in advance. In `initialScreenStates`, for a screen that shows something else once a choice is made, write the values of the main path, such as `"confirm": { "plan": "plus" }`. Always do so for the test moment screen when its `class="test-moment"` element shows only after a choice, so the Flow board shows what the prototype tests.
  - **What changes it.** Only these, on a button or card the persona taps:
    - `data-set="key=value"` sets a value; several values: `data-set="menu=open; tab=fees"`.
    - `data-inc="key"` and `data-dec="key"` count a value up and down, as a stepper does.

    With a `data-go` too, the tap changes the state first, then goes to the screen. A `data-go` alone leaves the state as it is. The values stay on the next screens.
  - **What reads it.** `data-show="key=value"` shows an element only while that value matches, compared as text, so `qty=2` matches the stepper's 2. `data-bind="key"` shows a value as the element's text.
- **What changes within a screen stays in that screen.** A menu that opens, a panel, a choice that changes where a button leads, or a navigation bar on one surface next to a menu button on another is part of one screen, never a screen of its own: a tap changes the state, and `data-show` shows the part for it. For another value, add another element with its own `data-show`: a confirm button that leads to a failure screen only for one plan is two buttons, `data-show="plan=basic"` with `data-go="failed"` and `data-show="plan=plus"` with `data-go="confirm"`.
- Give every element with `data-go`, `data-set`, `data-inc`, or `data-dec` a `data-target`: a short id, such as `continue` or `choose-1046`, that no other element on its screen has. The persona critique records each tap by it, so a tap is found even on a button with no text, such as an icon, or with the same text as another, such as a Select button on every card. Give one also to an element with no text that a persona may look at. Two elements may share an id only when they never show at once, such as the two confirm buttons above.
- Steppers: `<span class="stepper"><button data-dec="key">−</button><b data-bind="key"></b><button data-inc="key">+</button></span>`.
- Mark the screen under test with `data-test-moment`, and the element under test with `class="test-moment"`.
- A screen shows on every surface. A surface that needs its own layout of a screen, such as columns in a desktop browser, gets `<template data-surface="web" data-for="same-id">`.
- **The settings** are JSON, with double-quoted keys and strings and no comments: the comment above the block says what each key holds. Set `lang` to the project language as a language tag, such as `en` or `ja`. A block that is not valid JSON shows a line naming it instead of the prototype.
- **The shell's labels.** The tabs, buttons, and notes the shell draws around the screens, such as Flow, The flow, Play, and Show test moment, are in English in the shell's `STRINGS` list. When the project language is not English, copy every key of that list into the settings' `strings`, and translate its value, keeping each `{placeholder}`, such as `{n}`, as it is; the words around a placeholder may move to fit the language. Where a label names another one, as `flowTestMoment` names the Show test moment toggle and `flowPersonas` the Personas tab, use your translation of that label. Keep the "Replay check" messages in English: they are not in `STRINGS`. A later version keeps v1's `lang`, and copies its `strings` unless a label needs a better translation; it also translates any key of `STRINGS` that v1's `strings` lack.

## Flow

1. **Plan the screens with the team** (Step 1 of the skill): the flow, one line per screen, and the test moment.
2. **Generate** the whole file.
3. **Check it** against the quality bar below, and fix what fails before showing it.
4. **Save** it as the next version, `discovery/[project]/prototype/v[N].html`, never over an earlier one, copy it to `prototype/index.html`, <!--slot:html-prototype-preview-->and open it for a live preview (Quick: `open_in_session_tab`; other tools: open the file in a browser).<!--/slot-->

## Quality bar

| Check | Must |
|-------|:----:|
| One self-contained file: no remote URL, and no script, `on...=` attribute, or `javascript:` URL in the edit region; the settings and the walkthroughs are valid JSON | Yes |
| The Flow view and every surface's view work, and open from `#/flow` and `#/` with each surface's id | Yes |
| Every surface has a frame template | Yes |
| Every P0 requirement appears on a screen | Yes |
| Every screen is reachable by clicking, and back works | Yes |
| Every clickable element has a `data-target` no other element shown with it has | Yes |
| What changes within a screen is a `data-set` and a `data-show` in that screen, not a screen of its own; every value of the state a screen reads has a start or a tap that sets it | Yes |
| The Flow board shows the test moment's `class="test-moment"` element, with `initialScreenStates` when it needs a choice | Yes |
| The test moment is on the core flow, and every screen before it is a step of the main task, with no detour | Yes |
| Realistic content, no placeholder text | Yes |
| `lang` is the project language, and in a project language other than English, `strings` translates every key of the shell's `STRINGS` | Yes |
| The look follows the team's design or its current product, and the team confirmed it, when there is one | Yes |
| Every frame template has its size and one `data-screen-slot`, no clicks or `data-show`, no `:root`, `html`, or `body` rules, and no window-width `@media`; no screen has a `<style>` | Yes |
| Text contrast of at least 4.5:1 and visible focus, on every surface | Yes |
| A preset's own rules (one accent color, 44-pixel tap targets) | With a preset |
