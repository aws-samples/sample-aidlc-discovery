# Prototype shell

Every prototype version starts as an exact copy of the HTML below. Copy the whole code block into `prototype/v[N].html`, then change only the region between the `EDIT BELOW` and `EDIT ABOVE` markers near the end of the file: the `PROTOTYPE` settings, the persona walkthroughs, one frame template per surface, and one screen template per screen and surface. Everything else stays exactly as it is: it provides the Flow view, one view per surface, the Personas view, the screen list, routing, the interactions, the test moment toggle, and the persona replay. The example in the edit region is a placeholder: replace it with the surfaces from `surface-presets.md` or `surface-template.md`, and the screens of the plan.

````html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototype</title>
<!--
  AI-DLC Discovery prototype shell.
  Copy this file to prototype/v[N].html. Edit ONLY the marked edit region near the end:
    1. the PROTOTYPE settings (script id "prototype-settings"),
    2. the WALKTHROUGHS list (script id "persona-walkthroughs"; empty in a new version,
       the persona critique fills it in),
    3. one frame template per surface, inside the element with id "surfaces", and
    4. one screen template per screen and surface, inside the element with id "screens".
  Keep everything else as it is. The shell provides the Flow view, one view per surface,
  the Personas view, the screen list, navigation, the interactions, the test moment toggle,
  and the persona replay. Each surface's CSS lives in its frame template and applies only
  inside that surface's frames.
  One self-contained file: no external requests.
-->
<style>
  :root {
    --bg: #f5f2ed; --panel: #ffffff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4;
    --accent: #2f6f4f; --danger: #b3261e; --warn: #9a6400;
    --radius: 14px; --space: 8px; --shadow: 0 10px 30px rgba(29, 27, 24, .12);
    --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
    --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 var(--font-body); }
  button { font: inherit; color: inherit; }
  .topbar { position: sticky; top: 0; z-index: 5; display: flex; align-items: center; gap: calc(var(--space) * 2); flex-wrap: wrap;
    padding: calc(var(--space) * 1.5) calc(var(--space) * 3); background: var(--panel); border-bottom: 1px solid var(--line); }
  .topbar h1 { margin: 0; font: 600 17px var(--font-head); }
  .topbar .meta { color: var(--muted); font-size: 13px; }
  .tabs { display: flex; flex-wrap: wrap; gap: 4px; margin-left: auto; background: var(--bg); padding: 4px; border-radius: 999px; }
  .tabs a { padding: 6px 14px; border-radius: 999px; color: var(--ink); text-decoration: none; font-size: 14px; }
  .tabs a[aria-current="page"] { background: var(--panel); box-shadow: 0 1px 3px rgba(0,0,0,.12); font-weight: 600; }
  .tabs a[hidden] { display: none; }
  .toggle { display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--muted); cursor: pointer; }
  .tm-banner { display: none; padding: 8px calc(var(--space) * 3); background: #f7ead3; color: var(--warn); font-size: 13px; border-bottom: 1px solid #ecd9b4; }
  .tm-on .tm-banner { display: block; }
  .proto-check { padding: 8px calc(var(--space) * 3); background: #f6dedc; color: var(--danger); font-size: 13px; border-bottom: 1px solid #ecc5c1; }
  main { padding: calc(var(--space) * 4) calc(var(--space) * 3); }
  .view { display: none; } .view.active { display: block; }
  .intro { max-width: 760px; margin: 0 auto calc(var(--space) * 4); text-align: center; }
  .intro h2 { font: 600 30px/1.2 var(--font-head); margin: 0 0 8px; }
  .intro p { color: var(--muted); margin: 0; }
  .vhost { filter: drop-shadow(0 10px 24px rgba(29, 27, 24, .14)); }  /* follows the frame's own shape */

  /* Flow board */
  .flow { display: flex; gap: 28px; overflow-x: auto; padding: 8px 8px 32px; align-items: flex-start; }
  .step { display: flex; flex-direction: column; gap: 12px; align-items: flex-start; flex: 0 0 auto; }
  .caption { min-width: 200px; }
  .caption b { display: block; font: 600 15px var(--font-head); }
  .caption span { color: var(--muted); font-size: 13px; }
  .arrow { align-self: center; color: var(--muted); font-size: 26px; }

  /* Surface view: the screen list on the left, the frame on the right */
  .v-stage { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 32px; align-items: start; }
  .v-frame { display: flex; justify-content: center; min-width: 0; }
  .screen-list h3 { font: 600 18px var(--font-head); margin: 0 0 8px; }
  .screen-list ol { list-style: none; margin: 0; padding: 0; }
  .screen-list a { display: block; padding: 8px 10px; border-radius: 8px; color: var(--muted); text-decoration: none; font-size: 14px; }
  .screen-list a[aria-current="page"] { background: var(--panel); color: var(--ink); font-weight: 600; }
  @media (max-width: 760px) {
    .v-stage { grid-template-columns: minmax(0, 1fr); }
    .screen-list ol { display: flex; flex-wrap: wrap; gap: 4px; }
  }

  /* Persona replay */
  .rp-ok { --rp: #2e7d4f; } .rp-warn { --rp: #965a00; } .rp-bad { --rp: #c0392b; }  /* fixed, so moods read the same in every surface */
  .rp-stage { display: grid; grid-template-columns: 220px minmax(0, 1fr) 320px; gap: 32px; align-items: start; }
  .rp-frame { display: flex; justify-content: center; min-width: 0; }
  @media (max-width: 1000px) { .rp-stage { grid-template-columns: minmax(0, 1fr); } }
  .rp-people { display: flex; flex-direction: column; gap: 8px; }
  .rp-person { display: flex; flex-direction: column; gap: 2px; text-align: left; padding: 10px 12px; border-radius: 12px;
    border: 1px solid var(--line); background: var(--panel); cursor: pointer; }
  .rp-person[aria-pressed="true"] { border-color: var(--ink); box-shadow: 0 1px 3px rgba(0,0,0,.12); }
  .rp-side h3 { font: 600 20px var(--font-head); margin: 0 0 2px; } .rp-side p { margin: 0; }
  .rp-bubble { background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--rp); border-radius: var(--radius);
    padding: 14px 16px; box-shadow: var(--shadow); margin: 12px 0; }
  .rp-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .rp-mood { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; color: #fff; background: var(--rp); }
  .rp-side .rp-say { font: 17px/1.4 var(--font-head); margin: 10px 0 8px; }
  .rp-tap.dead { color: var(--danger); font-weight: 600; }
  .rp-finding { margin-top: 6px; color: var(--muted); }
  .rp-check { margin-top: 8px; padding: 6px 8px; border-radius: 8px; background: #f6dedc; color: var(--danger); }
  .rp-controls { display: flex; gap: 8px; }
  .rp-controls button { flex: 1; min-height: 44px; border-radius: 10px; border: 1px solid var(--line); background: var(--panel); cursor: pointer; }
  .rp-controls button:disabled { opacity: .4; cursor: default; }
  ol.rp-steps { list-style: none; padding: 0; margin: 12px 0; }
  .rp-steps button { display: flex; gap: 8px; width: 100%; text-align: left; padding: 6px 8px; border: 0; background: none;
    border-radius: 8px; cursor: pointer; color: var(--muted); font-size: 13px; }
  .rp-steps button[aria-current="step"] { background: var(--panel); color: var(--ink); font-weight: 600; }
  .rp-dot { flex: 0 0 auto; width: 10px; height: 10px; border-radius: 50%; margin-top: 5px; background: var(--rp); }
  .muted { color: var(--muted); } .small { font-size: 13px; }
</style>
</head>
<body>
<header class="topbar">
  <h1 id="product"></h1><span class="meta" id="meta"></span>
  <nav class="tabs" id="tabs" aria-label="Views">
    <a href="#/flow" data-view="flow" id="tab-flow">Flow</a><a href="#/replay" data-view="replay" id="tab-replay" hidden>Personas</a>
  </nav>
  <label class="toggle"><input type="checkbox" id="tm"> <span id="tm-label">Show test moment</span></label>
</header>
<div class="tm-banner" id="tm-banner" role="note"></div>
<div class="proto-check" id="proto-check" role="note" hidden></div>
<main>
  <section class="view" id="view-flow">
    <div class="intro"><h2 id="flow-title"></h2><p id="flow-sub"></p></div>
    <div class="flow" id="flow"></div>
  </section>
  <section class="view" id="view-surface"><div class="v-stage">
    <nav class="screen-list" id="screen-nav" aria-label="Screens"><h3 id="screen-list-title">The flow</h3><ol id="screen-list"></ol></nav>
    <div class="v-frame" id="v-frame"></div>
  </div></section>
  <section class="view" id="view-replay"><div class="rp-stage">
    <div class="rp-people" id="rp-people" aria-label="Personas"></div>
    <div class="rp-frame" id="rp-frame"></div>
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
  PROTOTYPE settings, as JSON (double-quoted keys and strings, no comments):
    product, version, tagline: the top bar and the Flow heading.
    flow: the screens in flow order, shared by every surface: [{"id", "title", "caption"}].
    surfaces: the surfaces, each with a frame template below: [{"id", "label"}].
      An id is lower-case letters, digits, and hyphens, and is never "flow" or "replay".
    primarySurface: the surface the Flow view shows.
    personaSurfaces: which surface each persona uses, by persona id; fixed from v1.
    testMoment: {"screen": the one screen that tests the riskiest assumption, "note": what the
      team wants to learn there}. Mark the elements to highlight with class="test-moment".
    state: starting values for the interactions (data-bind, data-inc, data-set, data-show, ...).
    lang: the project language as a language tag, such as "en" or "ja".
    strings: the shell's own labels, when the project language is not English: every key of
      const STRINGS in the script below, translated. Keep each {placeholder} as it is. Leave strings
      out in English.
-->
<script id="prototype-settings">
const PROTOTYPE = {
  "product": "Product name",
  "version": "v1",
  "tagline": "One line from the PR/FAQ: who it is for and what it does.",
  "flow": [
    {"id": "start", "title": "Start", "caption": "Where the persona begins"},
    {"id": "done", "title": "Done", "caption": "The confirmation"}
  ],
  "surfaces": [{"id": "example", "label": "Example"}],
  "primarySurface": "example",
  "personaSurfaces": {},
  "testMoment": {"screen": "done", "note": "What the team wants to learn on the highlighted screen."},
  "state": {"qty": 2},
  "lang": "en"
};
</script>
<!--
  Persona walkthroughs: empty in a new version. The persona critique writes them into the
  version it critiques, as JSON (double-quoted keys and strings), one entry per persona, with
  the steps in the order the persona took them:
    {"id": "sam", "name": "Sam Okafor", "role": "Shop owner",
     "context": "Between customers, phone in one hand", "score": 7, "steps": [
      {"screen": "start", "target": "continue", "say": "Quick enough.", "mood": "ok"},
      {"screen": "done", "look": "All set", "say": "All set? Where is my order number?", "mood": "hesitate", "finding": 2}]}
  id: the persona's file name without .md. The persona walks the surface personaSurfaces
  gives it. screen: a screen id. target: the data-target of the element the persona clicks,
  on that screen in their surface; leave it out when they only look, or stop. look: text on
  the screen they read or look for; lookTarget: the data-target of an element they look at.
  mood: ok, hesitate, stuck, or gave-up. finding: the number of the finding in the critique's
  table. The Personas view replays every step in the persona's surface, shows where each
  click leads, and flags a step that does not fit.
-->
<script id="persona-walkthroughs">
const WALKTHROUGHS = [];
</script>
<!--
  Frame templates: one <template data-surface="id" data-width="px" data-height="px"> per
  surface. It holds the surface's <style> (define its CSS variables on :host), the frame
  (a phone, a browser window, a kiosk), and one element with data-screen-slot, where the shell
  puts the screen. An element with data-url="app.example.com" shows that address with the
  screen id after it. No scripts, and no interactions (data-go, data-set, data-toggle, data-inc,
  data-dec): they go in the screens. Never style the class test-moment: the shell highlights it.
-->
<div id="surfaces" hidden>
  <template data-surface="example" data-width="360" data-height="640">
    <style>
      :host { --accent: #2f6f4f; --ink: #1d1b18; --panel: #ffffff; --line: #e4ded4; }
      .frame { width: 100%; height: 100%; overflow: auto; padding: 24px; box-sizing: border-box; background: var(--panel);
        color: var(--ink); border: 1px solid var(--line); border-radius: 16px; font: 15px/1.45 system-ui, sans-serif; }
      button { display: block; width: 100%; margin-top: 12px; padding: 12px; border: 0; border-radius: 10px;
        background: var(--accent); color: #fff; font: inherit; cursor: pointer; }
    </style>
    <div class="frame" data-screen-slot></div>
  </template>
</div>
<!--
  Screen templates: one <template data-screen="screen-id" data-surface="surface-id"> for every
  screen in flow and every surface. Every surface has the same screens and the same flow: from
  each screen it goes to the same screens (data-go). The content and the elements may differ
  between surfaces. Give every element the persona can click a
  data-target, the same one for the same click in every surface. Interactions:
    data-go="screen-id"        go to that screen
    data-set="key=value"       set a value (several: "tab=fees; open=1")
    data-toggle="key"          switch a value between on and off
    data-inc="key" / data-dec="key", with data-bind="key" to show the number
    data-show="key=value" or data-show="key", or either with "!" in front (data-show="!key=value"):
      shown only when it matches. Every key must be in state or in a data-set.
    data-current="key=value"   aria-current="true" when it matches, for the selected tab or option
  An icon with no text gets an aria-label that says what it means.
-->
<div id="screens" hidden>
  <template data-screen="start" data-surface="example">
    <h2>Hello</h2>
    <p>Replace with the first screen.</p>
    <button data-target="continue" data-go="done">Continue</button>
  </template>
  <template data-screen="done" data-surface="example">
    <h2 class="test-moment">All set</h2>
    <button data-target="restart" data-go="start">Start again</button>
  </template>
</div>
<!-- ============================== EDIT ABOVE ============================== -->

<script>
(function () {
  const P = PROTOTYPE, W = typeof WALKTHROUGHS === "undefined" ? [] : WALKTHROUGHS;
  const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const q = (v) => (window.CSS && CSS.escape ? CSS.escape(String(v)) : String(v).replace(/["\\]/g, "\\$&"));
  const ACTIONS = ["data-go", "data-set", "data-toggle", "data-inc", "data-dec"];
  const RESERVED = ["flow", "replay"];

  // The shell's own labels. PROTOTYPE.strings replaces any of them, in the project language;
  // {name} is filled in. The check messages (Replay check, Prototype check) stay in English.
  const STRINGS = {
    "title": "{product}: prototype {version}",
    "meta": "{version} · prototype on fictional data",
    "views": "Views",
    "flowTab": "Flow",
    "personasTab": "Personas",
    "showTestMoment": "Show test moment",
    "testMoment": "Test moment, on {screen}: {note}",
    "flowSub": "{screens} screens · {surfaces}, shown here as {primary}",
    "surfaceOne": "1 surface",
    "surfaceMany": "{n} surfaces",
    "flowTestMoment": "tick \"Show test moment\" to see what this prototype tests",
    "flowPersonas": "open Personas to watch {n} personas walk through it",
    "screens": "Screens",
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
    "clicks": "Clicks “{label}”: {result}.",
    "goesTo": "goes to {screen}",
    "changesScreen": "changes what the screen shows",
    "changesNumber": "changes the number",
    "deadClick": "nothing happens, it is not linked to anything",
    "looksOnly": "Looks, does not click.",
    "stopsHere": "Stops here.",
    "say": "“{say}”",
    "finding": "Finding {n} in the persona critique",
    "stepClicks": "{n}. {screen}: clicks “{label}”",
    "stepLooks": "{n}. {screen}: looks at “{look}”",
    "stepStops": "{n}. {screen}: stops",
    "replayNote": "A replay of the persona critique on the real screens. Synthetic personas, not customers."
  };
  const t = (key, vars) => {
    const own = P.strings && typeof P.strings[key] === "string" ? P.strings[key] : STRINGS[key];
    return String(own == null ? key : own).replace(/\{(\w+)\}/g, (m, n) => (vars && vars[n] != null ? String(vars[n]) : m));
  };

  const surfaces = (P.surfaces || []).filter((v) => v && v.id && !RESERVED.includes(v.id)).map((v) => ({
    id: v.id, label: v.label || v.id, tpl: $(`#surfaces template[data-surface="${q(v.id)}"]`) }));
  const vById = Object.fromEntries(surfaces.map((v) => [v.id, v]));
  const primary = vById[P.primarySurface] || surfaces[0] || { id: "", label: "" };
  const screens = (P.flow || []).map((s) => ({ id: s.id, title: s.title || s.id, caption: s.caption || "" }));
  const byId = Object.fromEntries(screens.map((s) => [s.id, s]));
  const TM = P.testMoment || {};
  const state = Object.assign({}, P.state || {});
  const screenTpl = (vid, sid) => $(`#screens template[data-screen="${q(sid)}"][data-surface="${q(vid)}"]`);
  const title = (id) => (byId[id] || { title: id }).title;
  const surfaceOf = (w) => (P.personaSurfaces || {})[w.id] || primary.id;

  // Interactions: the same rules for live views and for the persona replay.
  const truthy = (v) => !(v === undefined || v === null || v === false || v === "" || v === 0 || v === "0" || v === "false");
  // A condition: "key=value", "key", or either with "!" in front for the opposite.
  const cond = (spec) => {
    spec = String(spec).trim();
    const not = spec[0] === "!", rest = not ? spec.slice(1).trim() : spec, i = rest.indexOf("=");
    return { not, key: (i < 0 ? rest : rest.slice(0, i)).trim(), value: i < 0 ? null : rest.slice(i + 1).trim() };
  };
  const matches = (spec, st) => {
    const c = cond(spec), hit = c.value === null ? truthy(st[c.key]) : String(st[c.key]) === c.value;
    return c.not ? !hit : hit;
  };
  // Two sets of conditions that can never hold at once, such as "sort=price" and "sort=time",
  // or "open" and "!open". An id may appear twice on a screen only under such conditions.
  const clash = (x, y) => x.key === y.key && (
    (!x.not && !y.not && x.value !== null && y.value !== null && x.value !== y.value)
    || (x.not !== y.not && x.value === y.value)
    // "!key" against "key=value": a missing or null key is falsy, yet reads as "undefined" or "null"
    || (x.not !== y.not && (x.not ? x : y).value === null && truthy((x.not ? y : x).value)
      && !["null", "undefined"].includes((x.not ? y : x).value)));
  const exclusive = (a, b) => a.some((x) => b.some((y) => clash(cond(x), cond(y))));
  function act(t, st) {
    const d = t.dataset;
    if (d.set) d.set.split(";").forEach((pair) => { const i = pair.indexOf("="); if (i > 0) st[pair.slice(0, i).trim()] = pair.slice(i + 1).trim(); });
    if (d.toggle) st[d.toggle] = !truthy(st[d.toggle]);
    if (d.inc) st[d.inc] = (Number(st[d.inc]) || 0) + 1;
    if (d.dec) st[d.dec] = Math.max(0, (Number(st[d.dec]) || 0) - 1);
    return d.go && byId[d.go] ? d.go : null;
  }
  function bind(root, st) {
    root.querySelectorAll("[data-bind]").forEach((b) => (b.textContent = st[b.dataset.bind] != null ? st[b.dataset.bind] : ""));
    root.querySelectorAll("[data-show]").forEach((b) => b.toggleAttribute("data-shell-hidden", !matches(b.dataset.show, st)));
    root.querySelectorAll("[data-current]").forEach((b) => (matches(b.dataset.current, st) ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")));
  }
  // The text inside an element that the state st shows (without st: that the drawn screen shows).
  const shownText = (e, st) => {
    if (!e) return "";
    let out = "";
    const walk = (n) => {
      if (n.nodeType === 3) { out += n.textContent; return; }
      if (n.nodeType !== 1 || n.tagName === "STYLE" || n.hasAttribute("data-shell-hidden")) return;
      if (st && n.dataset.show != null && !matches(n.dataset.show, st)) return;
      n.childNodes.forEach(walk);
    };
    e.childNodes.forEach(walk);
    return out.replace(/\s+/g, " ").trim();
  };
  // What an element says: its aria-label, or its shown text.
  const label = (e, st) => (e && e.getAttribute("aria-label")) || shownText(e, st);

  // One frame: the surface's frame template and the screen, in a shadow root of their own,
  // scaled to fit. The surface's CSS applies only inside it.
  const INNER = `
    /* The host clips at the scaled size, so a frame's own :host radius would cut its corners */
    :host { display: block; position: relative; flex: 0 0 auto; overflow: hidden; border-radius: 0 !important; }
    .vp-scale { position: absolute; top: 0; left: 0; transform-origin: 0 0; }
    [data-shell-hidden] { display: none !important; }
    .vp-missing { padding: 16px; color: #b3261e; background: #fff; font: 13px/1.4 system-ui, sans-serif; }
    :host([data-tm]) .test-moment { outline: 3px dashed #9a6400 !important; outline-offset: 4px; border-radius: 8px; }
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
  function size(vid) {
    const t = vById[vid] && vById[vid].tpl;
    return { w: Number(t && t.dataset.width) || 390, h: Number(t && t.dataset.height) || 760 };
  }
  function mount(vid, sid, opts) {
    const v = vById[vid], { w, h } = size(vid), s = Math.max(0.1, Math.min(1, opts.fit ? opts.fit(w, h) : 1));
    const host = el("div", "vhost"), root = host.attachShadow({ mode: "open" }), box = el("div", "vp-scale");
    host.style.width = Math.round(w * s) + "px"; host.style.height = Math.round(h * s) + "px";
    box.style.width = w + "px"; box.style.height = h + "px"; box.style.transform = `scale(${s})`;
    if (v && v.tpl) box.append(v.tpl.content.cloneNode(true));
    const slot = box.querySelector("[data-screen-slot]"), t = screenTpl(vid, sid);
    const missing = !v ? `There is no surface “${vid}”.` : !v.tpl ? `The ${v.label} surface has no frame template.`
      : !slot ? `The ${v.label} frame has no data-screen-slot.` : !t ? `There is no “${sid}” screen in the ${v.label} surface.` : "";
    if (missing) (slot || box).append(el("div", "vp-missing", missing)); else slot.append(t.content.cloneNode(true));
    box.querySelectorAll("[data-url]").forEach((u) => (u.textContent = "https://" + String(u.dataset.url).replace(/\/?$/, "/") + sid));
    const css = el("style"); css.textContent = INNER;
    root.append(box, css);
    host.dataset.surface = vid; host.dataset.screen = sid; host.scale = s;
    host.toggleAttribute("data-live", !!opts.live); host.toggleAttribute("data-still", !opts.live);
    host.toggleAttribute("data-tm", document.body.classList.contains("tm-on"));
    bind(root, opts.state || state);
    return host;
  }

  document.documentElement.lang = P.lang || "en";
  document.title = t("title", { product: P.product, version: P.version });
  $("#product").textContent = P.product;
  $("#meta").textContent = t("meta", { version: P.version });
  $("#tabs").setAttribute("aria-label", t("views"));
  $("#tab-flow").textContent = t("flowTab");
  $("#tab-replay").textContent = t("personasTab");
  $("#tm-label").textContent = t("showTestMoment");
  $("#screen-nav").setAttribute("aria-label", t("screens"));
  $("#screen-list-title").textContent = t("screenList");
  $("#rp-people").setAttribute("aria-label", t("personas"));
  $("#rp-prev").textContent = t("back"); $("#rp-next").textContent = t("next"); $("#rp-play").textContent = t("play");
  $("#rp-note").textContent = t("replayNote");
  $("#flow-title").textContent = P.tagline;
  $("#tab-replay").hidden = !W.length;
  surfaces.forEach((v) => { const a = el("a", "", v.label); a.href = `#/${v.id}`; a.dataset.view = v.id; $("#tab-replay").before(a); });
  $("#flow-sub").textContent = [t("flowSub", { screens: screens.length, primary: primary.label,
    surfaces: surfaces.length === 1 ? t("surfaceOne") : t("surfaceMany", { n: surfaces.length }) }), t("flowTestMoment")]
    .concat(W.length ? [t("flowPersonas", { n: W.length })] : []).join(" · ");
  $("#tm-banner").textContent = t("testMoment", { screen: title(TM.screen), note: TM.note || "" });

  // Prototype check: a condition on a key that nothing in its surface sets never changes, so it is a typo.
  (() => {
    const bad = new Set();
    [...new Set($$("#surfaces template, #screens template").map((t) => t.dataset.surface))].forEach((vid) => {
      const own = (sel) => $$(sel).filter((t) => t.dataset.surface === vid).flatMap((t) => [...t.content.querySelectorAll("*")]);
      const screensOf = own("#screens template"), all = screensOf.concat(own("#surfaces template"));
      const known = new Set(Object.keys(P.state || {}));
      screensOf.forEach((e) => {
        const d = e.dataset;
        if (d.set) d.set.split(";").forEach((pair) => { const i = pair.indexOf("="); if (i > 0) known.add(pair.slice(0, i).trim()); });
        [d.toggle, d.inc, d.dec].forEach((k) => k && known.add(k.trim()));
      });
      all.forEach((e) => ["show", "current", "bind"].forEach((a) => {
        const v = e.dataset[a];
        if (v != null && !known.has(a === "bind" ? v.trim() : cond(v).key)) bad.add(`data-${a}="${v}" in ${vid}`);
      }));
    });
    // The data-show conditions of an element and its ancestors.
    const shows = (e) => { const out = []; for (let n = e; n && n.dataset; n = n.parentElement) if (n.dataset.show != null) out.push(n.dataset.show); return out; };
    // An id twice on a screen: only for copies that are never shown at once.
    const twice = new Set();
    $$("#screens template").forEach((t) => {
      const byId = {};
      t.content.querySelectorAll("[data-target]").forEach((e) => (byId[e.dataset.target] = byId[e.dataset.target] || []).push(e));
      Object.entries(byId).forEach(([id, list]) => list.forEach((a, i) => list.slice(i + 1).forEach((b) => {
        if (!exclusive(shows(a), shows(b))) twice.add(`${id} on ${t.dataset.screen} in ${t.dataset.surface}`);
      })));
    });
    // The surfaces share one flow: from each screen, every surface goes to the same screens.
    const uneven = screens.filter((sc) => {
      const sets = surfaces.map((v) => { const t = screenTpl(v.id, sc.id); return t ? new Set([...t.content.querySelectorAll("[data-go]")].map((e) => e.dataset.go.trim())) : null; }).filter(Boolean);
      const all = new Set(sets.flatMap((x) => [...x]));
      return sets.some((x) => x.size !== all.size);
    }).map((sc) => sc.title);
    const lines = [];
    if (bad.size) lines.push(`nothing in the surface sets the key in ${[...bad].join(", ")}. Add it to PROTOTYPE.state or to a data-set in that surface.`);
    if (twice.size) lines.push(`the data-target ${[...twice].join(", ")} is on two elements that can show at once. Give each element its own id.`);
    if (uneven.length) lines.push(`the surfaces do not go to the same screens from ${uneven.join(", ")}. From each screen, every surface needs the same places to go.`);
    if (lines.length) {
      $("#proto-check").hidden = false;
      $("#proto-check").textContent = "Prototype check: " + lines.join(" ");
    }
  })();

  let current = { view: "flow", id: screens[0] && screens[0].id };
  let rp = { p: 0, s: 0 }, timer = null;
  const rpAddress = () => `${(W[rp.p] && W[rp.p].id) || rp.p + 1}/${rp.s + 1}`;
  function setAddress() {
    const tail = current.view === "flow" ? "" : current.view === "replay" ? "/" + rpAddress() : "/" + current.id;
    // Some viewers (sandboxed frames) block address changes; the prototype works without them.
    try { history.replaceState(null, "", `#/${current.view}${tail}`); } catch (e) { /* ignore */ }
  }

  function drawFlow() {
    const board = $("#flow"), items = [];
    screens.forEach((s, i) => {
      const step = el("div", "step"), cap = el("div", "caption"), host = mount(primary.id, s.id, { state: Object.assign({}, P.state || {}), fit: (w, h) => 560 / h });
      cap.style.width = host.style.width;
      cap.append(el("b", "", `${i + 1}. ${s.title}`), el("span", "", s.caption));
      step.append(host, cap); items.push(step);
      if (i < screens.length - 1) { const a = el("div", "arrow", "→"); a.setAttribute("aria-hidden", "true"); items.push(a); }
    });
    board.replaceChildren(...items);
  }
  function drawSurface(vid, sid) {
    $("#screen-list").replaceChildren(...screens.map((s, i) => {
      const li = el("li"), a = el("a", "", `${i + 1}. ${s.title}`);
      a.href = `#/${vid}/${s.id}`; a.dataset.nav = s.id; if (s.id === sid) a.setAttribute("aria-current", "page");
      li.append(a); return li;
    }));
    const frame = $("#v-frame");
    // Fit the width left of the screen list and the window's height below the frame's top;
    // below half size the frame stays at half and the page scrolls, so the text stays readable.
    const room = () => window.innerHeight - (frame.getBoundingClientRect().top + window.scrollY) - 24;
    frame.replaceChildren(mount(vid, sid, { live: true, fit: (w, h) => Math.max(Math.min(frame.clientWidth / w, room() / h), Math.min(0.5, frame.clientWidth / w)) }));
  }

  // Persona replay: each persona's walk, recorded by the persona critique, in the persona's surface.
  const MOOD = { ok: [t("moodOk"), "rp-ok"], hesitate: [t("moodHesitate"), "rp-warn"], stuck: [t("moodStuck"), "rp-bad"], "gave-up": [t("moodGaveUp"), "rp-bad"] };
  const mood = (m) => MOOD[m] || MOOD.ok;
  const norm = (t) => String(t || "").replace(/[“”"]/g, "").replace(/[‘’]/g, "'").replace(/\s+/g, " ").trim().toLowerCase();
  // The element with that id that the state shows: an id may appear more than once on a screen,
  // each copy under conditions that never hold at once. Without st, the one not hidden now.
  const shownIn = (e, st) => { for (let n = e; n && n.dataset; n = n.parentElement) if (n.dataset.show != null && !matches(n.dataset.show, st)) return false; return true; };
  const byTarget = (root, id, st) => {
    const all = root && id ? [...root.querySelectorAll(`[data-target="${q(id)}"]`)] : [];
    return all.find((e) => (st ? shownIn(e, st) : !e.closest("[data-shell-hidden]"))) || all[0] || null;
  };
  const inTemplate = (vid, sid, id, st) => { const t = screenTpl(vid, sid); return t ? byTarget(t.content, id, st) : null; };
  // Text is compared without spaces: a card's lines are separate elements with no space between
  // them in the page, and a persona reads them as one line.
  const squash = (t) => norm(t).replace(/\s/g, "");
  function findText(root, text) {
    // The innermost element that shows the text: exact match first, then one that contains it.
    const want = squash(text), all = [...root.querySelectorAll("*")].filter((e) => !e.closest("[data-shell-hidden], style"));
    if (!want) return null;
    const exact = all.filter((e) => squash(shownText(e)) === want);
    const pool = exact.length ? exact : all.filter((e) => squash(shownText(e)).includes(want));
    return pool.find((e) => !pool.some((o) => o !== e && e.contains(o))) || null;
  }
  function stateAt(w, upto) {
    const st = Object.assign({}, P.state || {}), vid = surfaceOf(w);
    (w.steps || []).slice(0, upto).forEach((x) => { const t = inTemplate(vid, x.screen, x.target, st); if (t) act(t, st); });
    return st;
  }
  function clickResult(e) {
    if (e.dataset.go && byId[e.dataset.go]) return { to: e.dataset.go, text: t("goesTo", { screen: title(e.dataset.go) }) };
    if (e.dataset.set || e.dataset.toggle) return { text: t("changesScreen") };
    if (e.dataset.inc || e.dataset.dec) return { text: t("changesNumber") };
    return { dead: true, text: t("deadClick") };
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
    const w = W[rp.p], list = w.steps || [], vid = surfaceOf(w);
    rp.s = Math.min(Math.max(rp.s, 0), Math.max(list.length - 1, 0));
    const st = list[rp.s] || {}, next = list[rp.s + 1], s = byId[st.screen] || screens[0], [moodLabel, ring] = mood(st.mood);
    current.id = s.id;
    $("#rp-people").replaceChildren(...W.map((x, i) => {
      const b = el("button", "rp-person"), stops = (x.steps || []).filter((y) => y.mood === "stuck" || y.mood === "gave-up").length;
      b.dataset.rp = i; b.setAttribute("aria-pressed", String(i === rp.p));
      b.append(el("b", "", x.name), el("span", "small muted", [x.role, (vById[surfaceOf(x)] || { label: surfaceOf(x) }).label].filter(Boolean).join(" · ")),
        el("span", "small", t("dayOne", { score: x.score != null ? x.score : "–" }) + " · " + (stops ? t("stuckCount", { n: stops }) : t("neverStuck"))));
      return b;
    }));
    const frame = $("#rp-frame");
    const host = mount(vid, s.id, { state: stateAt(w, rp.s), fit: (fw, fh) => Math.min(frame.clientWidth / fw, 680 / fh) });
    host.classList.add(ring);
    frame.className = "rp-frame " + ring;
    frame.replaceChildren(host);
    const root = host.shadowRoot, slot = root.querySelector("[data-screen-slot]") || root, checks = [];
    const tap = byTarget(slot, st.target);
    const look = st.lookTarget ? byTarget(slot, st.lookTarget) : st.look ? findText(slot, st.look) : null;
    if (look && look !== tap) look.classList.add("rp-look");
    if (tap) tap.classList.add("rp-target");
    const focus = tap || look;
    if (focus) scrollTo(root, focus, host.scale);

    const meta = el("div", "rp-meta");
    meta.append(el("span", "rp-mood", moodLabel), el("span", "small muted", t("step", { n: rp.s + 1, total: list.length, screen: s.title })));
    const parts = [meta, el("p", "rp-say", st.say ? t("say", { say: st.say }) : "")];
    if (!vById[vid]) checks.push(`There is no surface “${vid}” for this persona.`);
    if (!byId[st.screen]) checks.push(`There is no screen “${st.screen}”.`);
    if (st.look && !st.lookTarget && !look) checks.push(`“${st.look}” is not on this screen.`);
    if (st.lookTarget && !look) checks.push(`There is no element “${st.lookTarget}” on this screen.`);
    if (st.lookTarget && look && look.closest("[data-shell-hidden]")) checks.push(`“${label(look)}” is hidden at this step.`);
    if (st.target && !tap) checks.push(`There is no element “${st.target}” on this screen in the ${(vById[vid] || { label: vid }).label} surface.`);
    if (tap) {
      const r = clickResult(tap);
      if (tap.closest("[data-shell-hidden]")) checks.push(`“${label(tap)}” is hidden at this step.`);
      parts.push(el("div", "small rp-tap" + (r.dead ? " dead" : ""), t("clicks", { label: label(tap), result: r.text })));
      if (next && r.to && next.screen !== r.to) checks.push(`This click goes to ${title(r.to)}, but the next step is on ${title(next.screen)}.`);
      if (next && !r.to && next.screen !== s.id) checks.push(`This click stays on ${s.title}, but the next step is on ${title(next.screen)}.`);
    } else if (!st.target) {
      parts.push(el("div", "small rp-tap", next ? t("looksOnly") : t("stopsHere")));
      if (next && next.screen !== s.id) checks.push(`Nothing is clicked, but the next step is on ${title(next.screen)}.`);
    }
    if (st.finding) parts.push(el("div", "small rp-finding", t("finding", { n: st.finding })));
    if (checks.length) parts.push(el("div", "small rp-check", "Replay check: " + checks.join(" ")));
    $("#rp-bubble").className = "rp-bubble " + ring;
    $("#rp-bubble").replaceChildren(...parts);
    $("#rp-who").replaceChildren(el("h3", "", w.name), el("p", "small muted", [w.role, w.context].filter(Boolean).join(" · ")));
    $("#rp-steps").replaceChildren(...list.map((x, i) => {
      const li = el("li"), b = el("button", mood(x.mood)[1]), at = stateAt(w, i), tg = inTemplate(vid, x.screen, x.target, at);
      b.dataset.rpStep = i; if (i === rp.s) b.setAttribute("aria-current", "step");
      b.append(el("span", "rp-dot"), el("span", "", x.target ? t("stepClicks", { n: i + 1, screen: title(x.screen), label: label(tg, at) || x.target })
        : x.look ? t("stepLooks", { n: i + 1, screen: title(x.screen), look: x.look }) : t("stepStops", { n: i + 1, screen: title(x.screen) })));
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
    if (view !== "flow" && view !== "replay" && !vById[view]) view = "flow";
    if (view === "replay") {
      const [pid, n] = String(id || "").split("/");
      let i = W.findIndex((w) => w.id === pid);
      if (i < 0 && /^\d+$/.test(pid)) i = Math.min(+pid, W.length) - 1;
      if (i >= 0) rp = { p: i, s: (parseInt(n, 10) || 1) - 1 };
    } else stopPlay();
    const s = byId[id] || byId[current.id] || screens[0];
    current = { view, id: s && s.id };
    const section = view === "flow" || view === "replay" ? view : "surface";
    $$(".view").forEach((v) => v.classList.toggle("active", v.id === "view-" + section));
    $$(".tabs a").forEach((a) => a.setAttribute("aria-current", a.dataset.view === view ? "page" : "false"));
    if (view === "flow") drawFlow();
    else if (view === "replay") showStep();
    else if (s) drawSurface(view, s.id);
    setAddress();
  }
  function fromAddress() {
    const parts = (location.hash || "").split("/");
    const view = parts[1] === "flow" || parts[1] === "replay" || vById[parts[1]] ? parts[1] : "flow";
    return { view, id: view === "replay" ? parts.slice(2).join("/") : parts[2] };
  }
  document.addEventListener("click", (e) => {
    const path = e.composedPath(), host = path.find((n) => n.classList && n.classList.contains("vhost"));
    if (host) {
      const inside = path.slice(0, path.indexOf(host));
      // A link or a form button in a screen would leave the view or reload the page: only the interactions act.
      if (inside.some((n) => n.nodeType === 1 && (n.matches("a[href]") || (n.form && n.matches("button:not([type=button]):not([type=reset]), input[type=submit], input[type=image]"))))) e.preventDefault();
      if (!host.hasAttribute("data-live")) return;
      const t = inside.find((n) => n.nodeType === 1 && ACTIONS.some((a) => n.hasAttribute(a)));
      if (!t) return;
      e.preventDefault();
      const go = act(t, state);
      if (go) { render(current.view, go); window.scrollTo(0, 0); } else bind(host.shadowRoot, state);
      return;
    }
    const tab = e.target.closest(".tabs a[data-view]"), nav = e.target.closest("#screen-list a[data-nav]");
    const person = e.target.closest("[data-rp]"), jump = e.target.closest("[data-rp-step]");
    if (tab) { e.preventDefault(); render(tab.dataset.view, current.id); window.scrollTo(0, 0); return; }
    if (nav) { e.preventDefault(); render(current.view, nav.dataset.nav); return; }
    if (person) { stopPlay(); rp = { p: +person.dataset.rp, s: 0 }; showStep(); return; }
    if (jump) { stopPlay(); rp.s = +jump.dataset.rpStep; showStep(); return; }
  });
  $("#tm").addEventListener("change", (e) => {
    document.body.classList.toggle("tm-on", e.target.checked);
    $$(".vhost").forEach((h) => h.toggleAttribute("data-tm", e.target.checked));
  });
  window.addEventListener("hashchange", () => {
    const a = fromAddress(), here = current.view === "replay" ? rpAddress() : current.id;
    if (a.view !== current.view || (a.id && a.id !== here)) render(a.view, a.id);
  });
  let resizing = null;
  window.addEventListener("resize", () => { clearTimeout(resizing); resizing = setTimeout(() => render(current.view, current.view === "replay" ? rpAddress() : current.id), 150); });
  const start = fromAddress();
  render(start.view, start.id);
})();
</script>
</body>
</html>
````
