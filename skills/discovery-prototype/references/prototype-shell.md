# Prototype shell

Every prototype version starts as an exact copy of the HTML below. Copy the whole code block into `prototype/v[N].html`, then change only the region between the `EDIT BELOW` and `EDIT ABOVE` markers near the end of the file: the settings, the persona walkthroughs, one frame template per surface, and the screen templates. Everything else stays exactly as it is, the shell's script to the character: the page's Content-Security-Policy runs it by its hash, so a changed script does not run, and the page shows only a line asking to copy the shell again. The shell provides the Flow view, one view per surface, the Personas view, the screen list, routing, steppers, the test moment toggle, and the persona replay. The frame templates come with the Mobile and Desktop presets: use them for a phone and a desktop browser when the team gave no design, or write each surface's frame template from the team's design with `frame-template.md`.

````html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-DlQZUuyYXTdnTZ2q+Nrp6ihkzEqQfLe3dLDd4Q23Vo0='; frame-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototype</title>
<!--
  AI-DLC Discovery prototype shell.
  Copy this file to prototype/v[N].html. Edit ONLY:
    1. the settings, as JSON, in the block with id "prototype-settings",
    2. the walkthroughs, as JSON, in the block with id "persona-walkthroughs"
       (empty in a new version; the persona critique fills it in),
    3. one frame template per surface inside the element with id "frames", and
    4. the screen templates inside the element with id "screens".
  Keep everything else as it is. The shell provides the Flow view, one view per
  surface, the Personas view, the screen list, navigation, steppers, the test moment toggle,
  and the persona replay.
  One self-contained file: no external requests. The Content-Security-Policy above makes
  the browser block every request to another server, and every iframe, object, and embed,
  and run no script but the shell's own, which it names by its hash: copy the script below
  exactly, or the browser blocks it too.
-->
<style>
  :root {
    --bg: #f5f2ed; --surface: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
    --accent: #2f6f4f; --accent-ink: #ffffff; --danger: #b3261e; --warn: #8a5a00;
    --radius: 14px; --space: 8px; --shadow: 0 10px 30px rgba(29, 27, 24, .12);
    --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
    --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 var(--font-body); }
  button { font: inherit; color: inherit; }
  .topbar { position: sticky; top: 0; z-index: 5; display: flex; flex-wrap: wrap; align-items: center; gap: calc(var(--space) * 2);
    padding: calc(var(--space) * 1.5) calc(var(--space) * 3); background: var(--surface); border-bottom: 1px solid var(--line); }
  .topbar h1 { margin: 0; font: 600 17px var(--font-head); }
  .topbar .meta { color: var(--muted); font-size: 13px; }
  .tabs { display: flex; flex-wrap: wrap; gap: 4px; margin-left: auto; background: var(--bg); padding: 4px; border-radius: 999px; }
  .tabs a { padding: 6px 14px; border-radius: 999px; color: var(--ink); text-decoration: none; font-size: 14px; }
  .tabs a[aria-current="page"] { background: var(--surface); box-shadow: 0 1px 3px rgba(0,0,0,.12); font-weight: 600; }
  .tabs a[hidden] { display: none; }
  .toggle { display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--muted); cursor: pointer; }
  main { padding: calc(var(--space) * 4) calc(var(--space) * 3); }
  .view { display: none; } .view.active { display: block; }
  .intro { max-width: 760px; margin: 0 auto calc(var(--space) * 4); text-align: center; }
  .intro h2 { font: 600 30px/1.2 var(--font-head); margin: 0 0 8px; }
  .intro p { color: var(--muted); margin: 0; }
  .vhost { filter: drop-shadow(0 10px 24px rgba(29, 27, 24, .14)); }  /* follows the frame's own shape */

  /* Flow board */
  .flow { display: flex; gap: 28px; overflow-x: auto; padding: 8px 8px 32px; align-items: flex-start; }
  .step { display: flex; flex-direction: column; gap: 12px; align-items: center; flex: 0 0 auto; }
  .caption b { display: block; font: 600 15px var(--font-head); }
  .caption span { color: var(--muted); font-size: 13px; }
  .arrow { align-self: center; color: var(--muted); font-size: 26px; }

  /* Mobile and Desktop views: the screen list on the left, the frame on the right */
  .v-stage { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 32px; align-items: start; }
  .v-frame { display: flex; justify-content: safe center; min-width: 0; }
  .side h3 { font: 600 20px var(--font-head); margin: 0 0 6px; }
  .side ol { list-style: none; margin: 0; padding: 0; }
  .side ol a { display: block; padding: 8px 10px; border-radius: 8px; color: var(--muted); text-decoration: none; font-size: 14px; }
  .side ol a[aria-current="page"] { background: var(--surface); color: var(--ink); font-weight: 600; }
  @media (max-width: 760px) {
    .v-stage { grid-template-columns: minmax(0, 1fr); }
    .side ol { display: flex; flex-wrap: wrap; gap: 4px; }
  }

  /* Test moment */
  .tm-note { display: none; margin-top: 12px; padding: 10px 12px; border-radius: 10px; background: #f7ead3; color: var(--warn); font-size: 13px; max-width: 300px; }
  .tm-on .tm-note { display: block; }

  /* Persona replay */
  /* The personas, the frame, and the panel side by side; in a narrower window the personas go
     above in one row, with the panel on the left of the frame; the personas and the frame each
     scroll sideways on their own, so the panel stays in view */
  .rp-stage { display: grid; grid-template-columns: 220px minmax(0, 1fr) 320px; grid-template-areas: "people frame side";
    gap: 32px; align-items: start; }
  .rp-stage .rp-people { grid-area: people; } .rp-stage .rp-side { grid-area: side; }
  #rp-frame { grid-area: frame; display: flex; justify-content: safe center; min-width: 0; }
  @media (max-width: 1100px) {
    .rp-stage { grid-template-columns: 280px minmax(0, 1fr); grid-template-areas: "people people" "side frame"; gap: 24px; }
    .rp-stage .rp-people { flex-direction: row; width: auto; min-width: 0; overflow-x: auto; padding: 2px 2px 8px; }
    .rp-stage .rp-person { flex: 0 0 220px; }
    #rp-frame { overflow-x: auto; padding-bottom: 24px; }  /* room for the frame's shadow */
  }
  .rp-ok { --rp: #2e7d4f; } .rp-warn { --rp: #965a00; } .rp-bad { --rp: #c0392b; }  /* fixed, so moods read the same in every look */
  .rp-people { display: flex; flex-direction: column; gap: 8px; width: 220px; }
  .rp-person { display: flex; flex-direction: column; gap: 2px; text-align: left; padding: 10px 12px; border-radius: 12px;
    border: 1px solid var(--line); background: var(--surface); cursor: pointer; }
  .rp-person[aria-pressed="true"] { border-color: var(--ink); box-shadow: 0 1px 3px rgba(0,0,0,.12); }
  .rp-side { max-width: 320px; }
  .rp-side h3 { font: 600 20px var(--font-head); margin: 0 0 2px; } .rp-side p { margin: 0; }
  .rp-bubble { background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--rp); border-radius: var(--radius);
    padding: 14px 16px; box-shadow: var(--shadow); margin: 12px 0; }
  .rp-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .rp-mood { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; color: #fff; background: var(--rp); }
  .rp-side .rp-say { font: 17px/1.4 var(--font-head); margin: 10px 0 8px; }
  .rp-tap.dead { color: var(--danger); font-weight: 600; }
  .rp-finding { margin-top: 6px; color: var(--muted); }
  .rp-check { margin-top: 8px; padding: 6px 8px; border-radius: 8px; background: #f6dedc; color: var(--danger); }
  .rp-controls { display: flex; gap: 8px; }
  .rp-controls button { flex: 1; min-height: 44px; border-radius: 10px; border: 1px solid var(--line); background: var(--surface); cursor: pointer; }
  .rp-controls button:disabled { opacity: .4; cursor: default; }
  .rp-side ol.rp-steps { list-style: none; padding: 0; margin: 12px 0; }
  .rp-steps button { display: flex; gap: 8px; width: 100%; text-align: left; padding: 6px 8px; border: 0; background: none;
    border-radius: 8px; cursor: pointer; color: var(--muted); font-size: 13px; }
  .rp-steps button[aria-current="step"] { background: var(--surface); color: var(--ink); font-weight: 600; }
  .rp-dot { flex: 0 0 auto; width: 10px; height: 10px; border-radius: 50%; margin-top: 5px; background: var(--rp); }
  .small { font-size: 13px; } .muted { color: var(--muted); }
  .no-script { margin: 24px; padding: 14px 16px; border-radius: 10px; background: #f6dedc; color: var(--danger); font-weight: 600; }
</style>
</head>
<body>
<p class="no-script" id="no-script">The prototype's script did not run: copy the shell again.</p>
<header class="topbar">
  <h1 id="product"></h1><span class="meta" id="meta"></span>
  <nav class="tabs" aria-label="Views">
    <a href="#/flow" data-view="flow">Flow</a><a href="#/replay" data-view="replay" id="tab-replay" hidden>Personas</a>
  </nav>
  <label class="toggle"><input type="checkbox" id="tm"> <span id="tm-label">Show test moment</span></label>
</header>
<main>
  <section class="view" id="view-flow">
    <div class="intro"><h2 id="flow-title"></h2><p id="flow-sub"></p></div>
    <div class="flow" id="flow"></div>
  </section>
  <section class="view" id="view-device"><div class="v-stage">
    <aside class="side"><h3 id="steps-title">The flow</h3><ol id="screen-list"></ol><div class="tm-note"></div></aside>
    <div class="v-frame" id="v-frame"></div>
  </div></section>
  <section class="view" id="view-replay"><div class="rp-stage">
    <div class="rp-people" id="rp-people" aria-label="Personas"></div>
    <div id="rp-frame"></div>
    <aside class="rp-side">
      <div id="rp-who"></div>
      <div class="rp-bubble" id="rp-bubble" aria-live="polite"></div>
      <div class="rp-controls"><button id="rp-prev">← Back</button><button id="rp-play">Play</button><button id="rp-next">Next →</button></div>
      <ol class="rp-steps" id="rp-steps"></ol>
      <p class="small muted" id="rp-note">A replay of the persona critique on the real screens. Synthetic personas, not customers.</p>
    </aside>
  </div></section>
</main>

<!-- ============================== EDIT BELOW ============================== -->
<!--
  Settings, as JSON (double-quoted keys and strings, no comments):
    product:     the product name, shown in the top bar
    version:     this version, such as "v1"
    tagline:     one line from the PR/FAQ, shown above the Flow board
    testMoment:  what the team wants to learn on the highlighted screen
    stateDefaults: the state's starting values on every screen, by key (the state: see the
                 comment above the screens)
    initialScreenStates: by screen id, the values on top of stateDefaults that a screen's state
                 starts with, such as "choose": { "plan": "plus" }
    surfaces:    the surfaces, one view each, in the order of their tabs: an id (lowercase letters,
                 digits, and hyphens; not flow or replay) and a label, its tab's name in the
                 project language; each id has a frame template below
    primarySurface: the surface the Flow board shows and every persona walks
    lang:        the project language, as a language tag, such as "en" or "ja"
    strings:     in a project language other than English, the shell's labels: every key of
                 const STRINGS in the script below, translated; keep each {placeholder}
-->
<script type="application/json" id="prototype-settings">
{
  "product": "Product name",
  "version": "v1",
  "tagline": "One line from the PR/FAQ: who it is for and what it does.",
  "testMoment": "What the team wants to learn on the highlighted screen.",
  "stateDefaults": { "qty": 2 },
  "initialScreenStates": {},
  "surfaces": [{ "id": "mobile", "label": "Mobile" }, { "id": "desktop", "label": "Desktop" }],
  "primarySurface": "mobile",
  "lang": "en",
  "strings": {}
}
</script>
<!--
  Persona walkthroughs: [] in a new version. The persona critique writes them into the
  version it critiques, as a JSON list (double-quoted keys and strings), one entry per persona,
  with the steps in the order the persona took them:
    {"id": "sam", "name": "Sam Okafor", "role": "Shop owner",
     "context": "Between customers, phone in one hand", "score": 7, "steps": [
      {"screen": "start", "tapTarget": "continue", "say": "Quick enough.", "mood": "ok"},
      {"screen": "done", "look": "All set", "say": "All set? Where is my order number?", "mood": "hesitate", "finding": 2}]}
  id: the persona's file name without .md. screen: a screen id. tapTarget: the data-target of the
  button or card the persona taps on that screen; leave it out when they only look, or stop.
  look: text on the screen they read or look for; lookTarget instead: the data-target of an
  element they look at, such as an icon with no text. mood: ok, hesitate, stuck, or gave-up.
  finding: the number of the finding in the critique's table. The Personas view replays every
  step on the real screen of the primary surface, in the state the earlier taps set, shows where
  each tap leads, and flags a step that does not fit.
-->
<script type="application/json" id="persona-walkthroughs">
[]
</script>
<!--
  Frame templates: one <template data-frame="[surface id]"> per surface in the settings,
  each with data-width and data-height, the frame's full size in pixels. Each holds its own
  <style> (CSS variables on :host, never :root; no html or body rules; no @media on the window's width), the frame
  (the phone, the browser window), and one element with data-screen-slot, where the shell puts
  each screen. Its CSS applies only inside its frames: the shell's CSS never reaches it, and it
  never changes the shell. An element with data-url="app.example.com" shows that address with
  the screen id after it. No scripts, and no data-go, data-set, data-show, data-inc, or data-dec:
  clicks and what they change go in the screens. Never style the class test-moment: the shell
  highlights it.
  These are the Mobile and Desktop presets, a phone and a desktop browser. With no design from
  the team, use them for such surfaces: set data-frame to the surface's id, and change only their
  <style data-theme> blocks, the time in the status bar, the product name in the site header, and
  the data-url address. Remove a preset no surface uses. With a design, or for another device,
  write the surface's frame template with frame-template.md.
-->
<div id="frames" hidden>
  <template data-frame="mobile" data-width="300" data-height="620">
    <style data-theme>
      :host {
        --bg: #f5f2ed; --surface: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
        --accent: #2f6f4f; --accent-ink: #ffffff; --danger: #b3261e; --warn: #8a5a00; --radius: 14px;
        --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
        --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      }
    </style>
    <style>
      * { box-sizing: border-box; }
      button { font: inherit; color: inherit; }
      .phone { width: 100%; height: 100%; background: #111; border-radius: 44px; padding: 12px; position: relative; color: var(--ink); font: 15px/1.45 var(--font-body); }
      .screen-area { width: 100%; height: 100%; background: var(--surface); border-radius: 34px; overflow: hidden; display: flex; flex-direction: column; position: relative; }
      .notch { position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 96px; height: 24px; background: #111; border-radius: 0 0 14px 14px; z-index: 2; }
      .statusbar { display: flex; justify-content: space-between; padding: 8px 22px 6px; font-size: 12px; font-weight: 600; }
      .statusbar span:first-child { min-width: 60px; } .statusbar span:last-child { min-width: 60px; text-align: right; }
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
      .stepper button { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line); background: var(--surface); cursor: pointer; }
      [data-go] { cursor: pointer; }
      :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
      .muted { color: var(--muted); } .small { font-size: 13px; }
    </style>
    <div class="phone"><div class="screen-area"><div class="notch"></div><div class="statusbar"><span>9:41</span><span>●●● 5G ▮</span></div><div class="content" data-screen-slot></div><div class="home"></div></div></div>
  </template>
  <template data-frame="desktop" data-width="1100" data-height="700">
    <style data-theme>
      :host {
        --bg: #f5f2ed; --surface: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
        --accent: #2f6f4f; --accent-ink: #ffffff; --danger: #b3261e; --warn: #8a5a00; --radius: 14px;
        --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
        --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      }
    </style>
    <style>
      * { box-sizing: border-box; }
      button { font: inherit; color: inherit; }
      .browser { width: 100%; height: 100%; display: flex; flex-direction: column; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; color: var(--ink); font: 15px/1.45 var(--font-body); }
      .chrome { display: flex; align-items: center; gap: 10px; padding: 10px 14px; background: #ece7df; border-bottom: 1px solid var(--line); }
      .dots span { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; }
      .dots span:nth-child(1) { background: #ec6a5e; } .dots span:nth-child(2) { background: #f4bf4f; } .dots span:nth-child(3) { background: #61c554; }
      .url { flex: 1; background: var(--surface); border-radius: 8px; padding: 6px 12px; font-size: 13px; color: var(--muted); }
      .page { flex: 1; overflow-y: auto; }
      .site { padding: 16px 40px; border-bottom: 1px solid var(--line); font: 600 16px var(--font-head); }
      .content { padding: 32px 40px; max-width: 760px; }
      .s-title { font: 600 24px/1.2 var(--font-head); margin: 12px 0 6px; }
      .s-sub { color: var(--muted); margin: 0 0 16px; }
      .card { background: var(--bg); border-radius: var(--radius); padding: 14px 16px; margin: 0 0 10px; }
      .row { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); }
      .pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; background: var(--bg); color: var(--muted); }
      .pill.ok { background: #e3efe7; color: var(--accent); } .pill.warn { background: #f7ead3; color: var(--warn); } .pill.bad { background: #f6dedc; color: var(--danger); }
      .btn { display: block; width: 100%; padding: 14px; border: 0; border-radius: 12px; background: var(--accent); color: var(--accent-ink); font-weight: 600; cursor: pointer; text-align: center; margin-top: 12px; min-height: 44px; }
      .btn.secondary { background: transparent; color: var(--ink); border: 1px solid var(--line); }
      .stepper { display: inline-flex; align-items: center; gap: 10px; }
      .stepper button { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line); background: var(--surface); cursor: pointer; }
      [data-go] { cursor: pointer; }
      :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
      .muted { color: var(--muted); } .small { font-size: 13px; }
    </style>
    <div class="browser"><div class="chrome"><span class="dots"><span></span><span></span><span></span></span><span class="url" data-url="app.example.com"></span></div>
      <div class="page"><div class="site">Product name</div><div class="content" data-screen-slot></div></div></div>
  </template>
</div>
<!--
  Screens: one <template data-screen> per step of the flow, in order, 4 to 8 of them.
  Attributes: id, data-title, data-caption, and data-test-moment on the screen that tests
  the riskiest assumption. Every surface shows these screens. A surface that needs its own layout
  of a screen gets <template data-surface="[surface id]" data-for="[screen id]">: it replaces
  the screen in that surface's view.
  Navigate with data-go="screen-id".
  The state: the named values the screens read, each text, a number, or true or false (a
  stepper's value is a number, such as 2, never "2"); a value never given matches nothing.
  - Where it starts: a screen opened without the taps that lead to it (on the Flow board,
    from the screen list, the address, or a reload, and at a walk's first step) starts with
    stateDefaults, with its entry in initialScreenStates on top. In stateDefaults, give a
    start to every value a screen reads before a tap sets it. In initialScreenStates, write
    the main path's values for a screen that shows something else once a choice is made,
    and always for the test moment screen when its tested element shows only after a choice.
  - What changes it: only these, on a tapped element. With a data-go too, they act first; a
    data-go alone leaves the state as it is. The values stay on the next screens.
      data-set="key=value"   sets a value; several: "menu=open; tab=fees"
      data-inc="key"         counts a value up (a stepper)
      data-dec="key"         counts a value down (a stepper)
  - What reads it:
      data-show="key=value"  shown only while that value matches, as text: qty=2 matches 2
      data-bind="key"        shows a value as its text
  What changes within a screen stays in it: a tap changes the state, and data-show shows the part
  for it; for another value, add another element with its own data-show.
  Give every element with data-go, data-set, data-inc, or data-dec a data-target, a short id that
  no other element on its screen has, such as data-target="continue": the persona replay finds
  a tap by it, also on a button with no text or with the same text as another. Two elements may
  share an id only when they never show at once, such as data-show="plan=basic" and
  data-show="plan=plus". Mark the tested element with class="test-moment".
  Use the classes the frame templates style; a screen has no <style>. The presets' building blocks: s-title, s-sub,
  card, row, pill ok|warn|bad, btn, btn secondary, stepper, muted, small. Stepper example:
    <span class="stepper"><button data-target="fewer" data-dec="qty">−</button><b data-bind="qty"></b><button data-target="more" data-inc="qty">+</button></span>
-->
<div id="screens" hidden>
  <template data-screen id="start" data-title="Start" data-caption="Where the persona begins">
    <div class="s-title">Hello</div>
    <p class="s-sub">Replace with the first screen.</p>
    <button class="btn" data-target="continue" data-go="done">Continue</button>
  </template>
  <template data-screen id="done" data-title="Done" data-caption="The confirmation" data-test-moment>
    <div class="s-title test-moment">All set</div>
    <button class="btn secondary" data-target="restart" data-go="start">Start again</button>
  </template>
</div>
<!-- ============================== EDIT ABOVE ============================== -->

<script>
(function () {
  const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
  // The settings and the walkthroughs are JSON blocks, which the browser never runs. A block that
  // cannot be read is named in the line the page shows until this script starts.
  function data(id, kind) {
    const block = document.getElementById(id);
    if (!block) throw new Error(`There is no ${id} block.`);
    let value;
    try { value = JSON.parse(block.textContent); } catch (e) { throw new Error(`The ${id} block is not valid JSON: ${e.message}`); }
    if (kind === "list" ? !Array.isArray(value) : !value || typeof value !== "object" || Array.isArray(value)) {
      throw new Error(`The ${id} block is not a JSON ${kind === "list" ? "list" : "object"}.`);
    }
    return value;
  }
  let P, W;
  try { P = data("prototype-settings", "object"); W = data("persona-walkthroughs", "list"); }
  catch (e) { $("#no-script").textContent = e.message; return; }
  $("#no-script").remove();

  /* state:begin */
  // The rules of the screens' state. The checks follow the same rules, and a test runs both on the same cases.
  // A data-show condition is key=value; a data-set is one or more key=value pairs, split by ";".
  const pair = (spec) => { const s = String(spec), i = s.indexOf("="); return i < 0 ? null : [s.slice(0, i).trim(), s.slice(i + 1).trim()]; };
  const pairs = (spec) => String(spec).split(";").map(pair).filter((p) => p && p[0]);
  // A condition compares a value as text, so the number 2 matches qty=2; a value never set matches nothing.
  const valueOf = (st, k) => (Object.prototype.hasOwnProperty.call(st, k) ? st[k] : null);
  const matches = (spec, st) => { const p = pair(spec), v = p && valueOf(st, p[0]); return v != null && String(v) === p[1]; };
  // What data-bind shows: the value as text; nothing for a value never set, an object, or a list.
  const bindText = (key, st) => { const v = valueOf(st, String(key).trim()); return v == null || typeof v === "object" ? "" : String(v); };
  // The keys of the state a data-show's key or a data-bind reads.
  const stateKeys = (name) => { const k = String(name).trim(); return k ? [k] : []; };
  // An element shows when every condition on it and on its ancestors holds.
  const shown = (conds, st) => conds.every((c) => matches(c, st));
  // Two elements never show at once when a condition of one and a condition of the other name one key with two values.
  const apart = (a, b) => a.some((x) => b.some((y) => { const p = pair(x), q = pair(y); return !!p && !!q && p[0] === q[0] && p[1] !== q[1]; }));
  // A click on a copy of the state: its data-set first, then its data-inc and data-dec; a value that is not a number counts as 0.
  function act(fx, st) {
    const next = Object.assign({}, st), num = (k) => { const v = valueOf(next, k); return typeof v === "number" ? v : 0; };
    if (fx.set != null) pairs(fx.set).forEach(([k, v]) => (next[k] = v));
    if (fx.inc != null) next[fx.inc] = num(fx.inc) + 1;
    if (fx.dec != null) next[fx.dec] = Math.max(0, num(fx.dec) - 1);
    return next;
  }
  /* state:end */

  const START = Object.assign({}, P.stateDefaults && typeof P.stateDefaults === "object" ? P.stateDefaults : {});
  // The values a screen opens with, on the Flow board or without its taps: the starting values, and its initialScreenStates.
  const INITIAL = P.initialScreenStates && typeof P.initialScreenStates === "object" ? P.initialScreenStates : {};
  const initialState = (id) => Object.assign({}, START, INITIAL[id] && typeof INITIAL[id] === "object" ? INITIAL[id] : {});
  let state = Object.assign({}, START);
  const screens = $$("#screens template[data-screen]").map((t) => ({
    id: t.id, title: t.dataset.title || t.id, caption: t.dataset.caption || "", test: t.hasAttribute("data-test-moment"), tpl: t,
    layouts: Object.fromEntries($$("#screens template[data-for][data-surface]").filter((x) => x.dataset.for === t.id).map((x) => [x.dataset.surface, x]))
  }));
  const byId = Object.fromEntries(screens.map((s) => [s.id, s]));
  const FRAMES = Object.fromEntries($$("#frames template[data-frame]").map((x) => [x.dataset.frame, x]));
  // The surfaces, one view each; without the setting, one per frame template.
  const surfaces = (Array.isArray(P.surfaces) && P.surfaces.length ? P.surfaces : Object.keys(FRAMES).map((id) => ({ id })))
    .filter((x) => x && x.id && !["flow", "replay"].includes(x.id)).map((x) => ({ id: String(x.id), label: String(x.label || x.id) }));
  const isSurface = (id) => surfaces.some((x) => x.id === id);
  const primary = isSurface(P.primarySurface) ? P.primarySurface : surfaces[0] ? surfaces[0].id : "mobile";
  const labelOf = (id) => (surfaces.find((x) => x.id === id) || { label: id }).label;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // An element's data-show conditions, its own and its ancestors' within its screen; what a click on it does.
  const conds = (e) => { const out = []; for (let n = e; n && n.nodeType === 1; n = n.parentElement) if (n.hasAttribute("data-show")) out.push(n.getAttribute("data-show")); return out; };
  const visible = (e, st) => shown(conds(e), st);
  const effects = (e) => {
    const near = (a) => { const n = e.closest(`[${a}]`); return n ? n.getAttribute(a) : null; };
    return { set: near("data-set"), inc: near("data-inc"), dec: near("data-dec") };
  };
  const acts = (fx) => fx.set != null || fx.inc != null || fx.dec != null;
  // Draw a screen in a state: hide what does not match, and fill in the values.
  function paint(root, st) {
    root.querySelectorAll("[data-show]").forEach((b) => b.toggleAttribute("data-shell-hidden", !matches(b.getAttribute("data-show"), st)));
    root.querySelectorAll("[data-bind]").forEach((b) => (b.textContent = bindText(b.dataset.bind, st)));
  }
  // The values of the state a data-show or a data-bind reads that nothing gives a start or sets.
  const setKeys = new Set(Object.keys(START).concat(...Object.values(INITIAL).map((x) => (x && typeof x === "object" ? Object.keys(x) : []))));
  const shows = new Set();
  $$("#screens template").forEach((tp) => tp.content.querySelectorAll("[data-set], [data-inc], [data-dec], [data-show], [data-bind]").forEach((e) => {
    if (e.hasAttribute("data-set")) pairs(e.getAttribute("data-set")).forEach(([k]) => setKeys.add(k));
    ["data-inc", "data-dec"].forEach((a) => e.hasAttribute(a) && setKeys.add(e.getAttribute(a)));
    if (e.hasAttribute("data-show")) { const p = pair(e.getAttribute("data-show")); stateKeys(p ? p[0] : e.getAttribute("data-show")).forEach((k) => shows.add(k)); }
    if (e.hasAttribute("data-bind")) stateKeys(e.getAttribute("data-bind")).forEach((k) => shows.add(k));
  }));
  const unset = [...shows].filter((k) => !setKeys.has(k));

  // The shell's own labels. The settings' strings replace any of them, in the project language;
  // {name} is filled in. The Replay check messages stay in English.
  const STRINGS = {
    "title": "{product}: prototype {version}",
    "meta": "{version} · prototype on fictional data",
    "views": "Views",
    "flowTab": "Flow",
    "personasTab": "Personas",
    "showTestMoment": "Show test moment",
    "flowScreens": "{n} screens",
    "flowTestMoment": "tick \"Show test moment\" to see what this prototype tests",
    "flowPersonas": "open Personas to watch {n} personas walk through it",
    "testMoment": "Test moment: {note}",
    "screenList": "The flow",
    "personas": "Personas",
    "back": "← Back",
    "play": "Play",
    "pause": "Pause",
    "next": "Next →",
    "moodOk": "Fine",
    "moodHesitate": "Hesitates",
    "moodStuck": "Stuck",
    "moodGaveUp": "Gives up",
    "dayOne": "Day one: {score}/10",
    "stuckCount": "{n} stuck",
    "neverStuck": "never stuck",
    "step": "Step {n} of {total} · {screen}",
    "say": "“{say}”",
    "taps": "Taps “{label}”: {result}.",
    "goesTo": "goes to {screen}",
    "changesNumber": "changes the number",
    "changesScreen": "changes what the screen shows",
    "deadTap": "nothing happens, it is not linked to a screen",
    "looksOnly": "Looks, does not tap.",
    "stopsHere": "Stops here.",
    "finding": "Finding {n} in the persona critique",
    "stepTaps": "{n}. {screen}: taps “{label}”",
    "stepLooks": "{n}. {screen}: looks at “{look}”",
    "stepStops": "{n}. {screen}: stops",
    "replayNote": "A replay of the persona critique on the real screens. Synthetic personas, not customers."
  };
  const t = (key, vars) => {
    const own = P.strings && typeof P.strings[key] === "string" ? P.strings[key] : STRINGS[key];
    return String(own == null ? key : own).replace(/\{(\w+)\}/g, (m, n) => (vars && vars[n] != null ? String(vars[n]) : m));
  };

  document.documentElement.lang = P.lang || "en";
  document.title = t("title", { product: P.product, version: P.version });
  $("#product").textContent = P.product;
  $("#meta").textContent = t("meta", { version: P.version });
  $(".tabs").setAttribute("aria-label", t("views"));
  $('.tabs a[data-view="flow"]').textContent = t("flowTab");
  $("#tab-replay").before(...surfaces.map((x) => { const a = el("a", "", x.label); a.href = `#/${x.id}`; a.dataset.view = x.id; return a; }));
  $("#tab-replay").textContent = t("personasTab");
  $("#tm-label").textContent = t("showTestMoment");
  $("#steps-title").textContent = t("screenList");
  $("#rp-people").setAttribute("aria-label", t("personas"));
  $("#rp-prev").textContent = t("back"); $("#rp-next").textContent = t("next"); $("#rp-play").textContent = t("play");
  $("#rp-note").textContent = t("replayNote");
  $("#flow-title").textContent = P.tagline;
  $("#tab-replay").hidden = !W.length;
  $("#flow-sub").textContent = [t("flowScreens", { n: screens.length }), t("flowTestMoment")]
    .concat(W.length ? [t("flowPersonas", { n: W.length })] : []).join(" · ");
  $$(".tm-note").forEach((n) => (n.textContent = t("testMoment", { note: P.testMoment })));

  // One frame: the frame template and one screen, in a shadow root of their own, scaled to fit.
  // The frame template's CSS applies only inside it, and the shell's CSS does not reach it.
  const INNER = `
    /* The host clips at the scaled size, so a frame's own :host radius would cut its corners */
    :host { display: block; position: relative; flex: 0 0 auto; overflow: hidden; border-radius: 0 !important; }
    .vp-scale { position: absolute; top: 0; left: 0; transform-origin: 0 0; }
    [data-shell-hidden] { display: none !important; }  /* a data-show that does not match; a frame's CSS cannot show it */
    .vp-missing { padding: 16px; color: #b3261e; background: #fff; font: 13px/1.4 system-ui, sans-serif; }
    :host([data-tm]) .test-moment { outline: 3px dashed #8a5a00 !important; outline-offset: 4px; border-radius: 8px; }
    .rp-target, .rp-look { position: relative; outline: 3px solid var(--rp, #2e7d4f) !important; outline-offset: 3px; border-radius: 10px; }
    .rp-look { outline-style: dashed !important; }
    .rp-target::after { content: ""; position: absolute; left: 50%; top: 50%; width: 30px; height: 30px; margin: -15px 0 0 -15px;
      border-radius: 50%; background: rgba(255,255,255,.18); border: 2px solid #fff; box-shadow: 0 0 0 2px var(--rp, #2e7d4f); pointer-events: none; }
    :host([data-still]) [data-screen-slot] { pointer-events: none; }
    @media (prefers-reduced-motion: no-preference) {
      :host([data-live]) [data-screen-slot] > * { animation: vp-fade .18s ease-out; }
      .rp-target::after { animation: rp-tap 1.4s ease-out infinite; }
    }
    @keyframes vp-fade { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
    @keyframes rp-tap { 0%, 100% { transform: scale(.7); opacity: 1; } 60% { transform: scale(1.35); opacity: .25; } }`;
  const size = (fid) => ({ w: Number(FRAMES[fid] && FRAMES[fid].dataset.width) || 300, h: Number(FRAMES[fid] && FRAMES[fid].dataset.height) || 620 });
  const layout = (s, fid) => s.layouts[fid] || s.tpl;  // a surface's own layout of a screen, else the shared one
  function scaleHost(host) {
    const { w, h } = size(host.dataset.frame), s = Math.max(0.1, Math.min(1, host.fit ? host.fit(w, h) : 1));
    host.style.width = Math.round(w * s) + "px"; host.style.height = Math.round(h * s) + "px";
    host.shadowRoot.querySelector(".vp-scale").style.transform = `scale(${s})`;
    host.scale = s;
    if (host.caption) host.caption.style.width = host.style.width;
  }
  // The height left in the window below an element's top, keeping `below` pixels free under the frame.
  const room = (box, below) => window.innerHeight - (box.getBoundingClientRect().top + window.scrollY) - below;
  // Fit the window's height, never below half size, so the text stays readable and the page scrolls instead.
  const fitHeight = (box, below) => (w, h) => Math.max(0.5, Math.min(1, room(box, below) / h));
  // Fit the box's width and the window's height below its top, never below half size: the page scrolls instead.
  const fitBox = (box) => (w, h) => Math.max(0.5, Math.min(1, box.clientWidth / w, room(box, 24) / h));
  function mount(fid, s, opts) {
    const { w, h } = size(fid), tpl = FRAMES[fid], screen = layout(s, fid);
    const host = el("div", "vhost " + (opts.ring || "")), root = host.attachShadow({ mode: "open" }), box = el("div", "vp-scale");
    box.style.width = w + "px"; box.style.height = h + "px";
    if (tpl) box.append(tpl.content.cloneNode(true));
    const slot = box.querySelector("[data-screen-slot]");
    const missing = !tpl ? `There is no ${fid} frame template.` : !slot ? `The ${fid} frame has no data-screen-slot.` : "";
    if (missing) (slot || box).append(el("div", "vp-missing", missing)); else slot.append(screen.content.cloneNode(true));
    box.querySelectorAll("[data-url]").forEach((u) => (u.textContent = "https://" + String(u.dataset.url).replace(/\/?$/, "/") + s.id));
    const css = el("style"); css.textContent = INNER;
    root.append(box, css);
    // Enter in a form field submits the form, which would reload the page and lose the persona's
    // state. A submit event does not leave the shadow root, so each frame stops its own.
    root.addEventListener("submit", (e) => e.preventDefault());
    host.dataset.frame = fid; host.dataset.screen = s.id; host.fit = opts.fit;
    host.toggleAttribute("data-live", !!opts.live); host.toggleAttribute("data-still", !opts.live);
    host.toggleAttribute("data-tm", document.body.classList.contains("tm-on"));
    scaleHost(host);
    paint(root, opts.state || state);
    return host;
  }

  const flow = $("#flow");
  screens.forEach((s, i) => {
    const step = el("div", "step"), cap = el("div", "caption"), host = mount(primary, s, { fit: fitHeight(flow, 96), state: initialState(s.id) });
    host.caption = cap; cap.style.width = host.style.width;
    cap.append(el("b", "", `${i + 1}. ${s.title}`), el("span", "", s.caption));
    step.append(host, cap); flow.append(step);
    if (i < screens.length - 1) { const a = el("div", "arrow", "→"); a.setAttribute("aria-hidden", "true"); flow.append(a); }
  });

  function drawDevice(fid, s) {
    $("#screen-list").replaceChildren(...screens.map((x, i) => {
      const li = el("li"), a = el("a", "", `${i + 1}. ${x.title}`);
      a.href = `#/${fid}/${x.id}`; a.dataset.nav = x.id; if (x.id === s.id) a.setAttribute("aria-current", "page");
      li.append(a); return li;
    }));
    const frame = $("#v-frame");
    // Fit the width beside the screen list and the window's height below the frame's top;
    // below half size the frame stays at half and the page scrolls, so the text stays readable.
    frame.replaceChildren(mount(fid, s, { live: true, fit: (w, h) => Math.max(Math.min(frame.clientWidth / w, room(frame, 24) / h), Math.min(0.5, frame.clientWidth / w)) }));
  }
  let current = { view: "flow", id: screens[0] && screens[0].id };
  let rp = { p: 0, s: 0 }, timer = null;
  function setAddress() {
    const tail = current.view === "flow" ? "" : current.view === "replay" ? `/${W[rp.p].id || rp.p + 1}/${rp.s + 1}` : "/" + current.id;
    // Some viewers (sandboxed frames) block address changes; the prototype works without them.
    try { history.replaceState(null, "", `#/${current.view}${tail}`); } catch (e) { /* ignore */ }
  }

  // Persona replay: each persona's walk through the flow, recorded by the persona critique.
  const MOOD = { ok: [t("moodOk"), "rp-ok"], hesitate: [t("moodHesitate"), "rp-warn"], stuck: [t("moodStuck"), "rp-bad"], "gave-up": [t("moodGaveUp"), "rp-bad"] };
  const mood = (m) => MOOD[m] || MOOD.ok;
  const title = (id) => (byId[id] || { title: id }).title;
  const norm = (t) => String(t || "").replace(/[“”"]/g, "").replace(/[‘’]/g, "'").replace(/\s+/g, " ").trim().toLowerCase();
  // The text an element shows in a state: its text, less what a data-show hides.
  function textIn(e, st) {
    const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), out = [];
    for (let n = walk.nextNode(); n; n = walk.nextNode()) if (visible(n.parentElement, st)) out.push(n.data);
    return out.join("");
  }
  function findText(root, text, st) {
    // The innermost shown element that shows the text: exact match first, then one that contains it.
    const want = norm(text), all = [...root.querySelectorAll("*")].filter((e) => visible(e, st));
    if (!want) return null;
    const exact = all.filter((e) => norm(textIn(e, st)) === want);
    const pool = exact.length ? exact : all.filter((e) => norm(textIn(e, st)).includes(want));
    return pool.find((e) => !pool.some((o) => o !== e && e.contains(o))) || null;
  }
  // An element's name in the replay: its aria-label or its text, else its data-target.
  const nameOf = (e) => (e.getAttribute("aria-label") || e.textContent || "").replace(/\s+/g, " ").trim() || e.dataset.target;
  const targets = (root, id) => [...root.querySelectorAll(`[data-target="${CSS.escape(String(id))}"]`)];
  // The elements with a data-target that show in a state.
  const shownTargets = (root, id, st) => targets(root, id).filter((e) => visible(e, st));
  const nameIn = (screen, id, fid, st) => { const e = byId[screen] && shownTargets(layout(byId[screen], fid).content, id, st)[0]; return e ? nameOf(e) : id; };
  function tapResult(e) {
    const go = e.closest("[data-go]");
    if (go && byId[go.dataset.go]) return { to: go.dataset.go, text: t("goesTo", { screen: title(go.dataset.go) }) };
    if (e.closest("[data-set]")) return { text: t("changesScreen") };
    if (e.closest("[data-inc], [data-dec]")) return { text: t("changesNumber") };
    return { dead: true, text: t("deadTap") };
  }
  // The state before each step of a walk: the values its first screen opens with, changed by each tap before it.
  function walkStates(w, fid) {
    const out = [], first = (w.steps || [])[0];
    let st = initialState(first && byId[first.screen] ? first.screen : "");
    (w.steps || []).forEach((x) => {
      out.push(st);
      const s = byId[x.screen], tap = s && x.tapTarget ? shownTargets(layout(s, fid).content, x.tapTarget, st)[0] : null;
      if (tap) st = act(effects(tap), st);
    });
    return out;
  }
  function scrollTo(root, focus, scale) {
    let box = focus.parentElement;
    while (box && box !== root && !(box.scrollHeight > box.clientHeight && /auto|scroll/.test(getComputedStyle(box).overflowY))) box = box.parentElement;
    if (!box || box === root) return;
    const off = (focus.getBoundingClientRect().top - box.getBoundingClientRect().top) / (scale || 1);
    box.scrollTop += off - box.clientHeight / 3;
  }
  function stopPlay() { clearInterval(timer); timer = null; $("#rp-play").textContent = t("play"); }
  function showStep() {
    const w = W[rp.p], list = w.steps || [];
    rp.s = Math.min(Math.max(rp.s, 0), Math.max(list.length - 1, 0));
    const st = list[rp.s] || {}, next = list[rp.s + 1], s = byId[st.screen] || screens[0], [label, ring] = mood(st.mood);
    current.id = s.id;
    $("#rp-people").replaceChildren(...W.map((x, i) => {
      const b = el("button", "rp-person"), stops = (x.steps || []).filter((y) => y.mood === "stuck" || y.mood === "gave-up").length;
      b.dataset.rp = i; b.setAttribute("aria-pressed", String(i === rp.p));
      b.append(el("b", "", x.name), el("span", "small muted", x.role || ""),
        el("span", "small", t("dayOne", { score: x.score != null ? x.score : "–" }) + " · " + (stops ? t("stuckCount", { n: stops }) : t("neverStuck"))));
      return b;
    }));
    const fid = primary, states = walkStates(w, fid), now = states[rp.s] || START;
    const host = mount(fid, s, { ring, fit: fitBox($("#rp-frame")), state: now });
    $("#rp-frame").replaceChildren(host);
    const root = host.shadowRoot, c = root.querySelector("[data-screen-slot]") || root, checks = [];
    const tapAll = st.tapTarget ? shownTargets(c, st.tapTarget, now) : [], tap = tapAll[0] || null;
    const lookAll = st.lookTarget ? shownTargets(c, st.lookTarget, now) : [], lookHit = st.lookTarget ? null : st.look ? findText(c, st.look, now) : null;
    // An element that is on the screen, but that a data-show hides at this step.
    const hidden = (id) => !!id && !shownTargets(c, id, now).length && targets(c, id).length > 0;
    const look = st.lookTarget ? lookAll[0] || null : lookHit && (lookHit.closest(".card, .row, .btn, p") || lookHit);
    if (look && look !== tap) look.classList.add("rp-look");
    if (tap) tap.classList.add("rp-target");
    const focus = tap || look;
    if (focus) scrollTo(root, focus, host.scale);

    const meta = el("div", "rp-meta");
    meta.append(el("span", "rp-mood", label), el("span", "small muted", t("step", { n: rp.s + 1, total: list.length, screen: s.title })));
    const parts = [meta, el("p", "rp-say", st.say ? t("say", { say: st.say }) : "")];
    if (!byId[st.screen]) checks.push(`There is no screen “${st.screen}”.`);
    if (st.tap) checks.push("A step names what is tapped in tapTarget, not tap.");
    if (st.lookTarget && !look) checks.push(hidden(st.lookTarget) ? `“${st.lookTarget}” is hidden at this step: its data-show does not match the values after the earlier taps.` : `There is no element “${st.lookTarget}” on this screen.`);
    else if (st.look && !look) checks.push(`“${st.look}” is not on this screen.`);
    if (st.tapTarget && !tap) checks.push(hidden(st.tapTarget) ? `“${st.tapTarget}” is hidden at this step: its data-show does not match the values after the earlier taps.` : `There is no element “${st.tapTarget}” on this screen.`);
    [[st.tapTarget, tapAll], [st.lookTarget, lookAll]].forEach(([id, all]) => {
      if (all.length > 1) checks.push(`The data-target “${id}” is on ${all.length} elements shown on this screen. Give each element its own id, or show them for different values.`);
    });
    if (unset.length) checks.push(`Nothing sets ${unset.join(", ")}, which a data-show or a data-bind reads: give it a start in stateDefaults or initialScreenStates, or set it with a data-set.`);
    if (tap) {
      const r = tapResult(tap);
      parts.push(el("div", "small rp-tap" + (r.dead ? " dead" : ""), t("taps", { label: nameOf(tap), result: r.text })));
      if (next && r.to && next.screen !== r.to) checks.push(`This tap goes to ${title(r.to)}, but the next step is on ${title(next.screen)}.`);
      if (next && r.dead && next.screen !== s.id) checks.push(`This tap leads nowhere, but the next step is on ${title(next.screen)}.`);
    } else if (!st.tapTarget) {
      parts.push(el("div", "small rp-tap", next ? t("looksOnly") : t("stopsHere")));
      if (next && next.screen !== s.id) checks.push(`Nothing is tapped, but the next step is on ${title(next.screen)}.`);
    }
    if (st.finding) parts.push(el("div", "small rp-finding", t("finding", { n: st.finding })));
    if (checks.length) parts.push(el("div", "small rp-check", "Replay check: " + checks.join(" ")));
    $("#rp-bubble").className = "rp-bubble " + ring;
    $("#rp-bubble").replaceChildren(...parts);
    $("#rp-who").replaceChildren(el("h3", "", w.name), el("p", "small muted", [w.role, w.context, labelOf(fid)].filter(Boolean).join(" · ")));
    $("#rp-steps").replaceChildren(...list.map((x, i) => {
      const li = el("li"), b = el("button", mood(x.mood)[1]);
      b.dataset.rpStep = i; if (i === rp.s) b.setAttribute("aria-current", "step");
      b.append(el("span", "rp-dot"), el("span", "", x.tapTarget ? t("stepTaps", { n: i + 1, screen: title(x.screen), label: nameIn(x.screen, x.tapTarget, fid, states[i]) })
        : x.lookTarget || x.look ? t("stepLooks", { n: i + 1, screen: title(x.screen), look: x.lookTarget ? nameIn(x.screen, x.lookTarget, fid, states[i]) : x.look }) : t("stepStops", { n: i + 1, screen: title(x.screen) })));
      li.append(b); return li;
    }));
    $("#rp-prev").disabled = rp.s === 0; $("#rp-next").disabled = rp.s >= list.length - 1;
    setAddress();
  }
  const stepBy = (d) => { rp.s += d; showStep(); };
  $("#rp-prev").addEventListener("click", () => { stopPlay(); stepBy(-1); });
  $("#rp-next").addEventListener("click", () => { stopPlay(); stepBy(1); });
  $("#rp-play").addEventListener("click", () => {
    if (timer) return stopPlay();
    if (rp.s >= (W[rp.p].steps || []).length - 1) { rp.s = 0; showStep(); }
    $("#rp-play").textContent = t("pause");
    timer = setInterval(() => (rp.s >= (W[rp.p].steps || []).length - 1 ? stopPlay() : stepBy(1)), 3500);
  });
  document.addEventListener("keydown", (e) => {
    if (current.view !== "replay" || e.target.closest("input, textarea")) return;
    if (e.key === "ArrowRight") { stopPlay(); stepBy(1); }
    if (e.key === "ArrowLeft") { stopPlay(); stepBy(-1); }
  });

  function render(view, id) {
    if (view === "replay" && !W.length) view = "flow";
    if (view === "replay") {
      const [pid, n] = String(id || "").split("/");
      let i = W.findIndex((w) => w.id === pid);
      if (i < 0 && /^\d+$/.test(pid)) i = Math.min(+pid, W.length) - 1;
      if (i >= 0) rp = { p: i, s: (parseInt(n, 10) || 1) - 1 };
    } else stopPlay();
    const s = byId[id] || byId[current.id] || screens[0];
    current = { view, id: s.id };
    const section = isSurface(view) ? "device" : view;
    $$(".view").forEach((v) => v.classList.toggle("active", v.id === "view-" + section));
    $$(".tabs a").forEach((a) => a.setAttribute("aria-current", a.dataset.view === view ? "page" : "false"));
    if (section === "device") drawDevice(view, s);
    if (view === "flow") $$("#flow .vhost").forEach(scaleHost);  // drawn while hidden: fit it now it shows
    if (view === "replay") showStep();
    setAddress();
  }
  // Opening a screen without the taps that lead to it, from the screen list, the address, or a
  // reload: a surface's view starts at the values the Flow board shows that screen with.
  function openAt(view, id) {
    if (isSurface(view)) state = initialState((byId[id] || byId[current.id] || screens[0]).id);
    render(view, id);
  }
  function fromAddress() {
    const parts = (location.hash || "").split("/");
    const view = parts[1] === "replay" || isSurface(parts[1]) ? parts[1] : "flow";
    return { view, id: view === "replay" ? parts.slice(2).join("/") : parts[2] };
  }
  document.addEventListener("click", (e) => {
    const path = e.composedPath(), host = path.find((n) => n.classList && n.classList.contains("vhost"));
    if (host) {
      const inside = path.slice(0, path.indexOf(host)), is = (n, sel) => n.nodeType === 1 && n.matches(sel);
      // A link or a form button in a screen would leave the view or reload the page: only data-go, data-set, and the steppers act.
      if (inside.some((n) => is(n, "a[href]") || (n.form && is(n, "button:not([type=button]):not([type=reset]), input[type=submit], input[type=image]")))) e.preventDefault();
      if (!host.hasAttribute("data-live")) return;
      // The tap sets its values first, then goes to its screen; the persona replay and the checks do the same.
      const target = inside.find((n) => n.nodeType === 1), go = inside.find((n) => is(n, "[data-go]")), fx = target ? effects(target) : {};
      if (acts(fx)) state = act(fx, state);
      if (go) { e.preventDefault(); render(current.view, go.dataset.go); window.scrollTo(0, 0); return; }
      if (acts(fx)) paint(host.shadowRoot, state);
      return;
    }
    const tab = e.target.closest(".tabs a[data-view]"), nav = e.target.closest("#screen-list a[data-nav]");
    const person = e.target.closest("[data-rp]"), jump = e.target.closest("[data-rp-step]");
    if (tab) { e.preventDefault(); render(tab.dataset.view, current.id); window.scrollTo(0, 0); return; }
    if (nav) { e.preventDefault(); openAt(current.view, nav.dataset.nav); return; }
    if (person) { stopPlay(); rp = { p: +person.dataset.rp, s: 0 }; showStep(); return; }
    if (jump) { stopPlay(); rp.s = +jump.dataset.rpStep; showStep(); return; }
  });
  $("#tm").addEventListener("change", (e) => {
    document.body.classList.toggle("tm-on", e.target.checked);
    $$(".vhost").forEach((h) => h.toggleAttribute("data-tm", e.target.checked));
  });
  window.addEventListener("hashchange", () => { const a = fromAddress(); openAt(a.view, a.id); });
  // On resize, only the frames' scale changes, once per drawn frame, so a frame keeps its scroll position.
  let resizing = false;
  window.addEventListener("resize", () => {
    if (resizing) return;
    resizing = true;
    requestAnimationFrame(() => { resizing = false; $$(".view.active .vhost").forEach(scaleHost); });
  });
  const start = fromAddress();
  openAt(start.view, start.id);
})();
</script>
</body>
</html>
````
