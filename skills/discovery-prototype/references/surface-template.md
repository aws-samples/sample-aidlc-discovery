# Generating a frame template

A frame template gives a surface its look: the device frame, and the CSS that every screen of that surface uses. The prototype is only as convincing as its look: when it looks and feels like the product the team ships, the team and its personas react to the idea instead of to an unfamiliar design. Generate a frame template in either of these cases:

- **The team gave a design you can read, for this surface or for another one.** The Design column of the `## Surfaces` table in `PROJECT.md` and its design for every surface, from the kickoff page: screenshots or design files in `discovery/design/`, or links to Figma, a design system, or a brand guide. Also design standards, CSS or design tokens, or a description of the look in the team's own words. Generate the frame template from it even when the surface is a phone or a desktop browser, where a preset would fit. A visual direction you proposed yourself in the screen plan is not the team's design.
- **The current-product map shows the product's look:** its colors, type, and components. A map that lists only folders, routes, or APIs shows no look; say so in `PROJECT.md`.
- **No preset fits the surface,** for example a tablet, a kiosk, a point-of-sale terminal, a car screen, a television, or a surface with no screen of its own, such as an email or a phone line, shown the way the team chose (an email in a mail app, the call as the menu the caller hears).

Otherwise, use a preset from `surface-presets.md`.

## Read the team's look first

Before writing CSS, read what the team gave, and the current product's look where the working folder has it:

- The files in `discovery/design/`: screenshots of the current product, exports of the design, a style guide. From screenshots, take the colors, type, spacing, corner radius, shadows, navigation, components, density, icon style, and wording.
- `design_standards`: a design system file, CSS, design tokens, a brand guide, or a description.
- The links in `PROJECT.md`, for this surface and for every surface. Setup opened them and recorded which could be read; read those again. For a link marked not opened, use what the team has saved in `discovery/design/` since. If there is still nothing for it, ask the team once to save screenshots or an export there, or to describe the look. Open a link only with a tool that can read it (a Figma tool, or a browser that reaches the page). Never guess a design from a link's address or a file's name.
- The current-product map, when there is one: the product's screens and components.

Read this surface's design first, then the design for every surface. A surface with no design of its own takes the look of the other surfaces' designs: the same colors, type, components, and wording, laid out for its own device. Update the record in `PROJECT.md` for each source you read now. When no surface has a design you could read and the current-product map shows no look, there is none to follow: use the presets, and say so. In an unattended run, do not ask; record it in `PROJECT.md` under `## Unattended choices`.

Write down, in one short list for the team, what you took from each source: the palette, the type, the components, the navigation pattern, and the wording style. Where a source is silent, choose what fits the rest, and say so.

## Write the frame template

```html
<template data-surface="kiosk" data-width="1024" data-height="768">
  <style>
    :host { --brand: #c8102e; --ink: #14171a; --paper: #fafafa; }
    .kiosk { width: 100%; height: 100%; ... }
    .bar { ... } .body { overflow: auto; ... }
    .tile { ... } .tile[aria-current] { border-color: var(--brand); }
  </style>
  <div class="kiosk"><div class="bar">Example Store</div><div class="body" data-screen-slot></div></div>
</template>
```

- **Size.** `data-width` and `data-height` are the frame's size in pixels, the device included. The shell scales the frame down to fit each view, so draw it at full size. The shell shows only what is inside that box, so draw everything inside it, the device's bezel included: give the outer element padding or a border for the bezel, never a `box-shadow` spread or an `outline` outside it.
- **The slot.** Exactly one element has `data-screen-slot`: the shell puts each screen there. Give it `overflow: auto` when a screen can be longer than the frame.
- **The device.** Draw the frame in CSS: the bezel, a status bar, a browser's window controls and address bar (`data-url`), a kiosk's header. For a phone or a desktop browser, you may start from the preset's frame; the product's own CSS and components come from the team's design.
- **The CSS.** Write all of the surface's CSS in the template's `<style>`, and define its CSS variables on `:host`. It applies only inside this surface's frames: it cannot change the shell, and the shell's CSS does not reach it. Style the elements the screens use, by class or by element, as the team's product does: its buttons, cards, lists, tabs, tables, forms, and navigation. Style `[aria-current]` for the selected tab or option, and `:focus-visible`.
- **Fonts.** Name the team's fonts with fallbacks, for example `font-family: "Amazon Ember", "Helvetica Neue", Arial, sans-serif;`. Never embed a font: the computer that opens the file shows the named font when it has it, and the fallback when it does not.
- **Text in the frame.** Write the frame's own text (a header, a menu, a footer) as the team's design shows it; text the design does not give is in the project language.
- **Images.** No external images. Draw logos and icons as inline SVG or CSS. Give every icon with no text an `aria-label` in the screens.
- **No scripts, and no clicks in the frame.** The shell's interactions (`data-go`, `data-set`, `data-toggle`, `data-show`, `data-current`, `data-inc`, `data-dec`, `data-bind`) are the only behavior, and the clicks among them (`data-go`, `data-set`, `data-toggle`, `data-inc`, `data-dec`) go in the screens, never in the frame template: the persona replay and the checks look for clickable elements only in the screens. Navigation the product shows on every screen, such as a tab bar, goes into each screen template, with the same `data-target` on every screen.
- **Reserved.** Never style the class `test-moment`, and never use the attributes the shell sets (`data-shell-hidden`, `data-live`, `data-still`, `data-tm`): the shell draws the test moment highlight and the replay marks on top of the design.
- **Accessibility.** Follow the standard the team's product follows. With no standard, keep text readable against its background and make the focus visible.

## Check it with the team

In Step 2, show the surface's view next to what the look came from (the screenshots, the design standards, or the current-product map), and ask once: does this look and feel like your product? Fix what the team names in the frame template of v1, not the colors one by one. Later changes of look go into a new version; the screens, the flow, and the clickable elements stay the same.
