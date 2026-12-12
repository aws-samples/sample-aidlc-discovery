# Prototype compare page

`prototype/compare.html` starts as an exact copy of the HTML below. Copy the whole code block, then change only the `COMPARE` settings in the marked edit region near the end: the views (Flow, then each surface, with the ids and labels from `PROTOTYPE.surfaces`), one entry per version file, oldest first, `chosen` once Validate picks a version, and `lang` and `strings` as in the prototype's settings: the project language, and, when it is not English, every key of the page's `STRINGS` labels translated, with each `{placeholder}` kept. The view labels come from `views`: write Flow as the prototype's `strings` translates `flowTab` (or "Flow" in English), and each surface with its `label` from `PROTOTYPE.surfaces`.

````html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototype versions</title>
<!--
  AI-DLC Discovery prototype compare page.
  Copy this file to prototype/compare.html and edit ONLY the COMPARE settings in the
  marked edit region near the end: one entry per version file, oldest first.
-->
<style>
  :root { --bg: #f5f2ed; --panel: #fff; --ink: #1d1b18; --muted: #6b665e; --line: #e4ded4; --accent: #2f6f4f;
    --font-head: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
    --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 var(--font-body); }
  header { display: flex; align-items: center; gap: 16px; padding: 14px 24px; background: var(--panel); border-bottom: 1px solid var(--line); position: sticky; top: 0; }
  header h1 { margin: 0; font: 600 18px var(--font-head); }
  header .meta { color: var(--muted); font-size: 13px; }
  .views { margin-left: auto; display: flex; gap: 4px; background: var(--bg); padding: 4px; border-radius: 999px; }
  .views button { border: 0; background: transparent; padding: 6px 14px; border-radius: 999px; cursor: pointer; font: inherit; }
  .views button[aria-pressed="true"] { background: var(--panel); font-weight: 600; box-shadow: 0 1px 3px rgba(0,0,0,.12); }
  .grid { display: grid; gap: 20px; padding: 24px; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); }
  .col { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }
  .col.chosen { outline: 3px solid var(--accent); }
  .col header { position: static; border: 0; border-bottom: 1px solid var(--line); padding: 12px 16px; display: block; }
  .col h2 { margin: 0; font: 600 16px var(--font-head); }
  .col p { margin: 4px 0 0; color: var(--muted); font-size: 13px; }
  .col a { font-size: 13px; color: var(--accent); }
  iframe { border: 0; width: 100%; height: 720px; background: var(--bg); }
</style>
</head>
<body>
<header><h1 id="title"></h1><span class="meta" id="meta"></span>
  <div class="views" role="group" aria-label="Views">
  </div>
</header>
<div class="grid" id="grid"></div>

<!-- ============================== EDIT BELOW ============================== -->
<script id="compare-settings">
const COMPARE = {
  product: "Product name",
  chosen: "",   // the version chosen for the handoff, for example "v3"; empty until Validate
  views: [      // Flow first, then each surface: the ids and labels in PROTOTYPE.surfaces
    { id: "flow", label: "Flow" },
    { id: "mobile", label: "Mobile" },
    { id: "desktop", label: "Desktop" }
  ],
  versions: [
    { version: "v1", file: "v1.html", change: "First build from the screen plan" },
    { version: "v2", file: "v2.html", change: "What changed, and the finding behind it" }
  ],
  lang: "en",   // the project language, as in PROTOTYPE.lang
  strings: {}   // the page's own labels, when the project language is not English: every key of STRINGS below, translated, {placeholders} kept
};
</script>
<!-- ============================== EDIT ABOVE ============================== -->

<script>
(function () {
  const C = COMPARE, grid = document.getElementById("grid");
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // The page's own labels; COMPARE.strings replaces any of them, and {name} is filled in.
  const STRINGS = {
    "title": "{product}: prototype versions",
    "versions": "{n} versions",
    "chosenFor": "chosen for the handoff: {version}",
    "chosen": "chosen",
    "openAlone": "open alone",
    "views": "Views"
  };
  const t = (key, vars) => {
    const own = C.strings && typeof C.strings[key] === "string" ? C.strings[key] : STRINGS[key];
    return String(own == null ? key : own).replace(/\{(\w+)\}/g, (m, n) => (vars && vars[n] != null ? String(vars[n]) : m));
  };
  document.documentElement.lang = C.lang || "en";
  document.title = t("title", { product: C.product });
  document.getElementById("title").textContent = t("title", { product: C.product });
  document.getElementById("meta").textContent = [t("versions", { n: C.versions.length })]
    .concat(C.chosen ? [t("chosenFor", { version: C.chosen })] : []).join(" · ");
  document.querySelector(".views").setAttribute("aria-label", t("views"));
  const views = C.views && C.views.length ? C.views : [{ id: "flow", label: "Flow" }];
  const bar = document.querySelector(".views");
  views.forEach((x, i) => { const b = el("button", "", x.label || x.id); b.dataset.view = x.id; b.setAttribute("aria-pressed", String(i === 0)); bar.append(b); });
  const frames = C.versions.map((v) => {
    const col = el("section", "col" + (v.version === C.chosen ? " chosen" : "")), head = el("header");
    const h = el("h2", "", v.version + (v.version === C.chosen ? " · " + t("chosen") : "")), link = el("a", "", t("openAlone"));
    link.href = `${v.file}#/${views[0].id}`; link.target = "_blank";
    head.append(h, el("p", "", v.change), link);
    const frame = el("iframe"); frame.title = v.version; frame.loading = "lazy"; frame.src = `${v.file}#/${views[0].id}`;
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
