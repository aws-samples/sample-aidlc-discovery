# Writing the frame templates from the team's design

The frame templates give each surface's view its look: the device frame, and the CSS every screen uses in that view. The prototype is only as convincing as its look: when it looks and feels like the product the team ships, the team and its personas react to the idea instead of to an unfamiliar design. Write every frame template from the team's design in either of these cases:

- **The team gave a design you can read.** The `Design:` line of `PROJECT.md`, from the kickoff page: screenshots or design files in `discovery/design/`, or links to Figma, a design system, or a brand guide. Also `design_standards`: design standards, CSS or design tokens, or a description of the look in the team's own words. A visual direction you proposed yourself in the screen plan is not the team's design.
- **The current-product map shows the product's look:** its colors, type, and components. A map that lists only folders, routes, or APIs shows no look; say so in `PROJECT.md`.

Otherwise, use the shell's presets for a phone and a desktop browser (see `html-prototype.md`), and write a frame template for any other device in the presets' neutral look, with the device rules below.

## Read the team's look first

Before writing CSS, read what the team gave, and the current product's look where the working folder has it:

- The files in `discovery/design/`: screenshots of the current product, exports of the design, a style guide. From screenshots, take the colors, type, spacing, corner radius, shadows, navigation, components, density, icon style, and wording.
- `design_standards`: a design system file, CSS, design tokens, a brand guide, or a description.
- The links on the `Design:` line of `PROJECT.md`. Setup opened them and recorded which could be read; read those again. For a link marked not opened, use what the team has saved in `discovery/design/` since. If there is still nothing for it, ask the team once to save screenshots or an export there, or to describe the look. Open a link only with a tool that can read it (a Figma tool, or a browser that reaches the page). Never guess a design from a link's address or a file's name.
- The current-product map, when there is one: the product's screens and components.

When the design covers only some of the surfaces, such as the app but not the website, give the others the same colors, type, components, and wording, laid out for their own devices. Where the kickoff page says which source is for which surface, use each for its own. Update the `Design:` line in `PROJECT.md` for each source you read now. When there is no design you could read and the current-product map shows no look, there is none to follow: keep the presets, and say so. In an unattended run, do not ask; record it in `PROJECT.md` under `## Unattended choices`.

Write down, in one short list for the team, under `## Look` in `prototype/notes.md`, what you took from each source: the palette, the type, the components, the navigation pattern, and the wording style. Where a source is silent, choose what fits the rest, and say so.

## Write the frame templates

```html
<template data-frame="mobile" data-width="390" data-height="800">
  <style>
    :host { --brand: #c8102e; --ink: #14171a; --paper: #fafafa; }
    .device { width: 100%; height: 100%; border-radius: 40px; padding: 10px; background: #111; }
    .app { height: 100%; display: flex; flex-direction: column; background: var(--paper); color: var(--ink); }
    .bar { ... } .body { flex: 1; overflow: auto; ... }
    .tile { ... } .tile:focus-visible { outline: 2px solid var(--brand); }
  </style>
  <div class="device"><div class="app"><div class="bar">Example Store</div><div class="body" data-screen-slot></div></div></div>
</template>
```

Write one frame template per surface in `<div id="frames">`, in place of the presets, with `data-frame` set to the surface's id in the settings. Keep the ids from v1 on: the views and links such as `v2.html#/app` use them.

Follow the rules for every frame template in `html-prototype.md`: they hold for a look written from the team's design as for a preset. Writing from the team's design also needs these:

- **Size.** Choose `data-width` and `data-height` as the product is used: a phone, a laptop's browser window, a kiosk's screen. Draw the bezel inside that box too: give the outer element padding or a border, never a `box-shadow` spread or an `outline` outside it.
- **The slot.** Exactly one element has `data-screen-slot`: the shell puts each screen there. Give it, or the element around it, `overflow: auto` when a screen can be longer than the frame.
- **The device.** Draw the frame in CSS: the bezel and a status bar for a phone, a browser's window controls and address bar (`data-url`) for the desktop, the housing and a large touch screen for a kiosk, and the product's own header and navigation inside it. You may start from the preset's frame; the product's own CSS and components come from the team's design.
- **The team's CSS.** Write all of a frame's CSS in its template's `<style>`. A team's CSS cannot be pasted in unchanged: move its variables from `:root` to `:host`, move its rules on `html` and `body` to `:host` or to the frame's outer element, and leave out its `@media` rules on the window's width (`width`, `min-width`, `max-width`, or a range such as `width <= 900px`). Write the narrow layout in a phone's frame and the wide one in a desktop browser's frame instead. Style the elements the screens use, by class or by element, as the team's product does: its buttons, cards, lists, tabs, tables, forms, and navigation.
- **Fonts.** Name the team's fonts with fallbacks, for example `font-family: "Amazon Ember", "Helvetica Neue", Arial, sans-serif;`: the computer that opens the file shows the named font when it has it, and the fallback when it does not.
- **Text in the frame.** Write the frame's own text (a header, a menu, a footer) as the team's design shows it; text the design does not give is in the project language.
- **Logos and icons.** Draw them as inline SVG or CSS.

## Check it with the team

In Step 2, show each surface's view next to what the look came from (the screenshots, the design standards, or the current-product map), and ask once: does this look and feel like your product? Fix what the team names in the frame templates of v1, not the colors one by one. Later changes of look go into a new version; the screens and the flow stay the same.
