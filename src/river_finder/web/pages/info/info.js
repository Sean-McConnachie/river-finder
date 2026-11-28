/* Info page (#info): what River Finder is, how it works, where the data comes from, current state.
   Also shows a short welcome dialog on a browser's first visit (and again when INFO_VERSION changes).
   Owner: core (beads rf-aq6.6). */
(() => {
  "use strict";
  const RF = window.RF, { el, fmt } = RF.util;
  const INFO_VERSION = "2026-11-28";   // the welcome (with the disclaimer) shows again when this changes
  const REPO = "https://github.com/Sean-McConnachie/river-finder";

  const link = (href, text) => el("a", { href, target: "_blank", rel: "noopener" }, text);

  function section(title, ...body) {
    const id = `info-${title.toLowerCase().replace(/[^a-z]+/g, "-")}`;
    return el("section", { class: "info-section", "aria-labelledby": id }, el("h2", { id, text: title }), ...body);
  }

  function glance() {
    const regions = RF.data.regions(), models = RF.models.list();
    const guide = regions.filter((r) => !/reference/i.test(r.group || "")).length, refs = regions.length - guide;
    const reaches = regions.reduce((t, r) => t + (r.segments || 0), 0);
    const items = [
      ["Regions in this build", regions.length ? `${guide} river-guide regions${refs ? `, ${refs} reference areas` : ""}` : "none (no data)"],
      ["Reaches shown", reaches ? fmt.int(reaches) : "–"],
      ["Known sections", "339 (guide research, Nov 2026)"],
      ["Models", models.length ? `${models.length} (in use: ${RF.models.get(RF.state.model)?.title || RF.state.model || "–"})` : "none in this build"],
    ];
    return el("dl", { class: "info-glance" }, ...items.flatMap(([k, v]) => [el("div", {}, el("dt", { text: k }), el("dd", { text: v }))]));
  }

  function modelTable() {
    const ev = RF.models.evaluations?.evaluations || [];
    const rows = ev.filter((e) => e.split === "guides-v1" && e.coords === "any");
    if (!rows.length) return el("p", { class: "rf-note", text: "No model evaluations in this build." });
    const tb = el("tbody");
    rows.forEach((e) => tb.append(el("tr", {},
      el("td", {}, el("strong", { text: RF.models.get(e.model)?.title || e.model })),
      el("td", { class: "n", text: e.auc.toFixed(2) }), el("td", { class: "n", text: e.auc_size_matched.toFixed(2) }),
      el("td", { class: "n", text: `${Math.round(e.recall_top10 * 100)}%` }))));
    return el("div", { class: "rf-tablewrap" }, el("table", { class: "rf-table" },
      el("thead", {}, el("tr", {}, el("th", { text: "Model" }), el("th", { class: "n", text: "AUC" }), el("th", { class: "n", text: "Size-matched AUC" }),
        el("th", { class: "n", text: "Top-10% recall" }))), tb));
  }

  const STEPS = [
    ["Terrain", "LINZ elevation models: the national 1 m LiDAR DEM, resampled to 2 m, wherever LiDAR exists (88% of the river length); the 8 m contour DEM elsewhere."],
    ["Flow", "Every cell drains to its steepest neighbour (Priority-Flood, D8, flat resolution), in 32 km tiles joined across their edges and through lakes. Summing upstream cells gives the catchment area of every point, checked against NIWA's REC2."],
    ["Reaches", "Channels are cut into reaches of about 250 m, each with gradient, steepest 50 m, catchment area, mean annual flood, height-to-area, channel shape from 1 m cross-sections and geology."],
    ["Scores", "Models trained on the known guide sections score every reach as a national percentile. Rivers held out of training measure how well each model generalises."],
    ["Runs", "Consecutive high-scoring reaches join into runs. Runs not in any guide are the leads to look at."],
  ];

  function render(root) {
    const C = RF.config;
    root.replaceChildren(el("div", { class: "rf-doc info-doc" },
      el("header", { class: "info-hero" },
        el("span", { class: "rf-eyebrow", text: "About" }),
        el("h1", { text: "River Finder" }),
        el("p", { class: "info-lede", text: "Finds steep, runnable whitewater in New Zealand that is not in any guidebook, from terrain, flood statistics and geology, using the rivers already in the guides as the reference." }),
        el("div", { class: "rf-row" },
          el("button", { type: "button", class: "rf-btn rf-btn--primary", onclick: () => RF.go("map") }, "Open the map"),
          el("button", { type: "button", class: "rf-btn", onclick: () => RF.go("top") }, "See top rivers")),
        glance()),
      RF.safety.block("full", { class: "info-safety-block" }),
      section("How it works", el("ol", { class: "info-steps" },
        ...STEPS.map(([t, d]) => el("li", {}, el("strong", { text: t }), el("span", { text: d }))))),
      section("Using the app",
        el("ul", { class: "info-list" },
          el("li", {}, el("strong", { text: "Map: " }), "pick a base map (terrain, satellite, catchment area) and switch layers on and off: known rivers by grade, predicted runs by score, the LINZ river network, live rain, gauges, waterfalls, roads and tracks. Tap anything for its details."),
          el("li", {}, el("strong", { text: "Top rivers: " }), "the best-scoring runs for the current model, each one a tap away on the map."),
          el("li", {}, el("strong", { text: "Models: " }), "which model is in use, how each does on rivers it never saw, and the run-finder settings."))),
      section("Current state",
        el("p", { class: "rf-note", html: `Models are tested on 49 guide rivers held out of training. <b>Flood size alone</b> already ranks guide rivers high (AUC 0.92 against every reach of 2 km² or more), so the <b>size-matched AUC</b>, which compares each test reach only with reaches of similar flood size, is the number that shows real terrain skill (0.5 = chance).` }),
        modelTable(),
        el("ul", { class: "info-list" },
          el("li", { text: "Catchment areas: 89% of reaches of 5 km² or more, and 92% of those of 20 km² or more, within 10% of NIWA REC2 (median difference 1.2%)." }),
          el("li", { text: "Known sections: 339 from the guide research; 301 take-outs were inferred from directions, so section extents are approximate." }),
          el("li", { text: "Waterfalls: OpenStreetMap coverage is patchy. No mapped waterfall does not mean no waterfall." }),
          el("li", { text: "Flow: mean annual flood is a statistic, not live flow. Gauge links point to the sources; live readings are planned." }),
          el("li", { text: "Rain: live upstream rain per river comes from the ECMWF weather model every hour, not from rain gauges (no gauge correction yet). The past windows end a few hours before now; every view gives its times." }))),
      section("Data sources and licences",
        el("p", { class: "rf-note", text: "River Finder is built from these data. Each row gives the credit its licence asks for; the map names the ones in view (the (i) button on small screens)." }),
        RF.credits.table(), RF.credits.notes()),
      el("footer", { class: "info-foot rf-note" },
        "Built ", el("span", { class: "num", text: C.built || "–" }), C.commit ? [" from ", link(`${REPO}/commit/${C.commit}`, C.commit)] : "",
        ` · ${C.target === "artifact" ? "claude.ai artifact" : "standalone site"} · `, link(REPO, "Source code"))));
  }

  function welcome() {
    const { el: e } = RF.util;
    const body = e("div", { class: "rf-stack info-welcome" },
      e("p", { text: "River Finder looks for steep, runnable whitewater in New Zealand that is not in the guides, using terrain, flood statistics and the known runs." }),
      e("ul", { class: "info-list" },
        e("li", { text: "Map: switch base maps and layers, tap a river for gradient, flow, profile and links." }),
        e("li", { text: "Top rivers: the best-scoring runs for the current model." }),
        e("li", { text: "Models: what each model learned and how well it does." })),
      RF.safety.block("full"));
    RF.dialog({
      title: "Welcome to River Finder", label: "Welcome", body,
      actions: [{ label: "Read the overview", onclick: () => RF.go("info") }, { label: "I understand: explore the map", primary: true, onclick: () => RF.go("map") }],
    });
  }

  RF.on("ready", () => {
    if (RF.store.get("info-seen") === INFO_VERSION) return;
    RF.store.set("info-seen", INFO_VERSION);
    if (RF.state.page !== "info") welcome();
  });

  RF.page("info", {
    title: "Info",
    mount(root) { render(root); RF.on("model", () => render(root)); },
  });
  RF.info = { welcome, version: INFO_VERSION };
})();
