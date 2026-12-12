# Surface presets

Two ready-made frame templates for the prototype shell: **Mobile**, a phone, and **Desktop**, a browser window. Use a preset only when the team gave no design of its own and the surface fits it. When the team gave a design (design standards, CSS, screenshots, or a description of the look), generate the frame template with `surface-template.md` instead, even for a phone or a desktop browser.

## How to use a preset

1. Extract the preset's code block below with `python3`, as you do for the shell; do not retype it.
2. Put it inside `<div id="surfaces" hidden>` in the version's edit region, and add the surface to `PROTOTYPE.surfaces`: `{"id": "mobile", "label": "[the surface's name in the Surfaces table of PROJECT.md, in the project language]"}` or the same with `"id": "desktop"`. Keep these ids, so links such as `v2.html#/mobile` keep working.
3. Change only the `<style data-theme>` block of the preset, to adjust its look: set the preset's CSS variables there, for example `:host { --accent: #1f5fa8; }`. Leave the rest of the preset as it is.
4. Write each screen of the plan as a `<template data-screen="screen-id" data-surface="mobile">` (or `desktop`), with the preset's building blocks.

## Rules that belong to the presets

These rules hold when a preset is used. A generated frame template follows the team's design instead.

- **One neutral palette with a single accent color.** Serif headings (`--font-head`), a system sans for body (`--font-body`), local font stacks only.
- **The preset's building blocks:** `s-title`, `s-sub`, `card`, `row`, `pill ok|warn|bad`, `btn`, `btn secondary`, `stepper`, `muted`, `small`. Stepper: `<span class="stepper"><button data-target="less" data-dec="qty">−</button><b data-bind="qty"></b><button data-target="more" data-inc="qty">+</button></span>`.
- **Hierarchy and restraint:** one primary action per screen, generous white space, clear headings, a consistent icon style (inline SVG), and no more than one accent color.
- **Accessible:** text contrast of at least 4.5:1, click and tap targets of at least 44 pixels, visible focus, readable at 100% zoom, and calm motion that respects `prefers-reduced-motion`.
- **Desktop is designed for its width.** Do not stretch the phone layout to fill the browser window: lay the desktop screens out for a wide screen, for example in columns.

## Mobile

A phone, 300 by 620 pixels, with a status bar, a notch, and a home indicator. Change the time in the status bar to suit the persona's moment.

````html
<template data-surface="mobile" data-width="300" data-height="620">
  <style>
    :host {
      --bg: #f5f2ed; --panel: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
      --accent: #2f6f4f; --accent-ink: #ffffff; --danger: #b3261e; --warn: #9a6400;
      --radius: 14px; --space: 8px;
      --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
      --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    button { font: inherit; color: inherit; }
    .phone { width: 100%; height: 100%; background: #111; border-radius: 44px; padding: 12px; position: relative; color: var(--ink); font: 15px/1.45 var(--font-body); }
    .screen-area { width: 100%; height: 100%; background: var(--panel); border-radius: 34px; overflow: hidden; display: flex; flex-direction: column; position: relative; }
    .notch { position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 96px; height: 24px; background: #111; border-radius: 0 0 14px 14px; z-index: 2; }
    .statusbar { display: flex; justify-content: space-between; padding: 8px 22px 6px; font-size: 12px; font-weight: 600; }
    .statusbar span { min-width: 60px; } .statusbar span:last-child { text-align: right; }
    .content { flex: 1; overflow-y: auto; padding: 8px 20px 20px; }
    .home { position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%); width: 110px; height: 4px; background: var(--ink); opacity: .35; border-radius: 4px; }
    .s-title { font: 600 24px/1.2 var(--font-head); margin: 12px 0 6px; }
    .s-sub { color: var(--muted); margin: 0 0 16px; }
    .card { background: var(--bg); border-radius: var(--radius); padding: 14px 16px; margin: 0 0 10px; }
    .row { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); }
    .pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; background: var(--bg); color: var(--muted); }
    .pill.ok { background: #e3efe7; color: var(--accent); } .pill.warn { background: #f7ead3; color: var(--warn); } .pill.bad { background: #f6dedc; color: var(--danger); }
    .btn { display: block; width: 100%; padding: 14px; border: 0; border-radius: 12px; background: var(--accent); color: var(--accent-ink); font-weight: 600; cursor: pointer; text-align: center; margin-top: 12px; min-height: 44px; }
    .btn.secondary { background: transparent; color: var(--ink); border: 1px solid var(--line); }
    .stepper { display: inline-flex; align-items: center; gap: 10px; }
    .stepper button { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line); background: var(--panel); cursor: pointer; }
    [data-go], [data-set], [data-toggle] { cursor: pointer; }
    :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
    .muted { color: var(--muted); } .small { font-size: 13px; }
  </style>
  <style data-theme></style>
  <div class="phone"><div class="screen-area">
    <div class="notch"></div>
    <div class="statusbar"><span>9:41</span><span>●●● 5G ▮</span></div>
    <div class="content" data-screen-slot></div>
    <div class="home"></div>
  </div></div>
</template>
````

## Desktop

A browser window, 1100 by 720 pixels, with the window controls and an address bar. Change `data-url` to a plausible address for the product: the shell shows it with the screen id after it.

````html
<template data-surface="desktop" data-width="1100" data-height="720">
  <style>
    :host {
      --bg: #f5f2ed; --panel: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
      --accent: #2f6f4f; --accent-ink: #ffffff; --danger: #b3261e; --warn: #9a6400;
      --radius: 14px; --space: 8px;
      --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
      --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    button { font: inherit; color: inherit; }
    .browser { width: 100%; height: 100%; display: flex; flex-direction: column; background: var(--panel); border-radius: 12px; overflow: hidden; border: 1px solid var(--line); color: var(--ink); font: 15px/1.45 var(--font-body); }
    .chrome { display: flex; align-items: center; gap: 10px; padding: 10px 14px; background: #ece7df; border-bottom: 1px solid var(--line); }
    .dots span { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; }
    .dots span:nth-child(1) { background: #ec6a5e; } .dots span:nth-child(2) { background: #f4bf4f; } .dots span:nth-child(3) { background: #61c554; }
    .url { flex: 1; background: var(--panel); border-radius: 8px; padding: 6px 12px; font-size: 13px; color: var(--muted); }
    .content { flex: 1; overflow-y: auto; padding: 32px 40px; }
    .s-title { font: 600 24px/1.2 var(--font-head); margin: 12px 0 6px; }
    .s-sub { color: var(--muted); margin: 0 0 16px; }
    .card { background: var(--bg); border-radius: var(--radius); padding: 14px 16px; margin: 0 0 10px; }
    .row { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); }
    .pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; background: var(--bg); color: var(--muted); }
    .pill.ok { background: #e3efe7; color: var(--accent); } .pill.warn { background: #f7ead3; color: var(--warn); } .pill.bad { background: #f6dedc; color: var(--danger); }
    .btn { display: block; width: 100%; padding: 14px; border: 0; border-radius: 12px; background: var(--accent); color: var(--accent-ink); font-weight: 600; cursor: pointer; text-align: center; margin-top: 12px; min-height: 44px; }
    .btn.secondary { background: transparent; color: var(--ink); border: 1px solid var(--line); }
    .stepper { display: inline-flex; align-items: center; gap: 10px; }
    .stepper button { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line); background: var(--panel); cursor: pointer; }
    [data-go], [data-set], [data-toggle] { cursor: pointer; }
    :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
    .muted { color: var(--muted); } .small { font-size: 13px; }
  </style>
  <style data-theme></style>
  <div class="browser">
    <div class="chrome"><span class="dots"><span></span><span></span><span></span></span><span class="url" data-url="app.example.com"></span></div>
    <div class="content" data-screen-slot></div>
  </div>
</template>
````
