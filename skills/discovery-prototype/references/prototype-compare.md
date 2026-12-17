# Prototype compare page

`prototype/compare.html` starts as an exact copy of the HTML below. Copy the whole code block, then change only the settings in the marked edit region near the end, as JSON: one entry per version file, oldest first, `chosen` once Validate picks a version, `surfaces` as in the prototype's settings, and `lang` and `strings` as in the prototype's settings. In a project language other than English, `strings` translates every key of the page's `STRINGS` list, keeping each `{placeholder}`; write `flowTab` as the prototype's `strings` translates it, so the page names the views as the prototype does; each surface's button shows its `label`. Keep the page's script exactly as it is: its Content-Security-Policy runs it by its hash, so a changed script does not run, and the page shows only a line asking to copy it again.

````html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-HDL8cB4SI9tdwWklX3e8ZvxVKSvCLMkJ9coYoInh5uQ='; frame-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototype versions</title>
<!--
  AI-DLC Discovery prototype compare page.
  Copy this file to prototype/compare.html and edit ONLY the settings, as JSON, in the
  marked edit region near the end: one entry per version file, oldest first.
  The Content-Security-Policy above lets the page show only the version files next to it,
  and run no script but its own, which it names by its hash: copy the script exactly.
-->
<style>
  :root { --bg: #f5f2ed; --surface: #fff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4; --accent: #2f6f4f;
    --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
    --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 var(--font-body); }
  header { display: flex; align-items: center; gap: 16px; padding: 14px 24px; background: var(--surface); border-bottom: 1px solid var(--line); position: sticky; top: 0; }
  header h1 { margin: 0; font: 600 18px var(--font-head); }
  header .meta { color: var(--muted); font-size: 13px; }
  .views { margin-left: auto; display: flex; gap: 4px; background: var(--bg); padding: 4px; border-radius: 999px; }
  .views button { border: 0; background: transparent; padding: 6px 14px; border-radius: 999px; cursor: pointer; font: inherit; }
  .views button[aria-pressed="true"] { background: var(--surface); font-weight: 600; box-shadow: 0 1px 3px rgba(0,0,0,.12); }
  .grid { display: grid; gap: 20px; padding: 24px; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); }
  .col { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }
  .col.chosen { outline: 3px solid var(--accent); }
  .col header { position: static; border: 0; border-bottom: 1px solid var(--line); padding: 12px 16px; display: block; }
  .col h2 { margin: 0; font: 600 16px var(--font-head); }
  .col p { margin: 4px 0 0; color: var(--muted); font-size: 13px; }
  .col a { font-size: 13px; color: var(--accent); }
  iframe { border: 0; width: 100%; height: 720px; background: var(--bg); }
  .no-script { margin: 24px; padding: 14px 16px; border-radius: 10px; background: #f6dedc; color: #b3261e; font-weight: 600; }
</style>
</head>
<body>
<p class="no-script" id="no-script">The page's script did not run: copy the compare page again.</p>
<header><h1 id="title"></h1><span class="meta" id="meta"></span>
  <div class="views" role="group" aria-label="View">
    <button data-view="flow" aria-pressed="true">Flow</button>
  </div>
</header>
<div class="grid" id="grid"></div>

<!-- ============================== EDIT BELOW ============================== -->
<!--
  Settings, as JSON (double-quoted keys and strings, no comments):
    product:   the product name, shown in the title
    chosen:    the version chosen for the handoff, for example "v3"; empty until Validate
    versions:  one entry per version file, oldest first: its version, its file, and what changed
    surfaces:  the prototype's surfaces, as in its settings: one view button each
    lang:      the project language, as in the prototype's settings
    strings:   in a project language other than English, every key of STRINGS below, translated
-->
<script type="application/json" id="compare-settings">
{
  "product": "Product name",
  "chosen": "",
  "versions": [
    { "version": "v1", "file": "v1.html", "change": "First build from the screen plan" },
    { "version": "v2", "file": "v2.html", "change": "What changed, and the finding behind it" }
  ],
  "surfaces": [{ "id": "mobile", "label": "Mobile" }, { "id": "desktop", "label": "Desktop" }],
  "lang": "en",
  "strings": {}
}
</script>
<!-- ============================== EDIT ABOVE ============================== -->

<script>
(function () {
  const grid = document.getElementById("grid"), note = document.getElementById("no-script");
  // The settings are a JSON block, which the browser never runs; one that cannot be read is named.
  let C;
  try { C = JSON.parse(document.getElementById("compare-settings").textContent); }
  catch (e) { note.textContent = `The compare-settings block is not valid JSON: ${e.message}`; return; }
  if (!C || typeof C !== "object" || !Array.isArray(C.versions)) { note.textContent = "The compare-settings block is not a JSON object with a versions list."; return; }
  note.remove();
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // The page's own labels. The settings' strings replace any of them, in the project language; {name} is filled in.
  const STRINGS = {
    "title": "{product}: prototype versions",
    "versions": "{n} versions",
    "chosenFor": "chosen for the handoff: {version}",
    "chosen": "chosen",
    "openAlone": "open alone",
    "views": "View",
    "flowTab": "Flow"
  };
  const t = (key, vars) => {
    const own = C.strings && typeof C.strings[key] === "string" ? C.strings[key] : STRINGS[key];
    return String(own == null ? key : own).replace(/\{(\w+)\}/g, (m, n) => (vars && vars[n] != null ? String(vars[n]) : m));
  };
  const views = document.querySelector(".views");
  document.documentElement.lang = C.lang || "en";
  document.title = t("title", { product: C.product });
  document.getElementById("title").textContent = t("title", { product: C.product });
  document.getElementById("meta").textContent = [t("versions", { n: C.versions.length })]
    .concat(C.chosen ? [t("chosenFor", { version: C.chosen })] : []).join(" · ");
  views.setAttribute("aria-label", t("views"));
  views.querySelector('[data-view="flow"]').textContent = t("flowTab");
  (Array.isArray(C.surfaces) ? C.surfaces : []).forEach((x) => {
    const b = el("button", "", String(x.label || x.id)); b.dataset.view = String(x.id); b.setAttribute("aria-pressed", "false"); views.append(b);
  });
  const frames = C.versions.map((v) => {
    const col = el("section", "col" + (v.version === C.chosen ? " chosen" : "")), head = el("header");
    const h = el("h2", "", v.version + (v.version === C.chosen ? " · " + t("chosen") : "")), link = el("a", "", t("openAlone"));
    link.href = v.file + "#/flow"; link.target = "_blank";
    head.append(h, el("p", "", v.change), link);
    const frame = el("iframe"); frame.title = v.version; frame.loading = "lazy";
    frame.setAttribute("sandbox", "allow-scripts");  // before src: scripts only, in the version's own origin
    frame.src = v.file + "#/flow";
    col.append(head, frame); grid.append(col);
    return { v, frame, link };
  });
  document.querySelectorAll(".views button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".views button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    frames.forEach(({ v, frame, link }) => { frame.src = `${v.file}#/${b.dataset.view}`; link.href = frame.src; });
  }));
})();
</script>
</body>
</html>
````
