/* RF.credits and RF.safety: every data source with its licence and the credit that licence asks for, and the safety
   disclaimer, in one place. The Info page lists the sources in full, the map's attribution names the ones in view
   (RF.credits.map), and the welcome dialog, river cards, river details and Top rivers carry the disclaimer.
   Licences were checked on 2026-11-28 against each provider's own record (docs/data-sources.md "Licences").
   Owner: core. */
(() => {
  "use strict";
  const RF = window.RF, { el } = RF.util;
  const a = (href, text) => `<a href="${href}" target="_blank" rel="noopener">${text}</a>`;

  const LICENCES = {
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY-NC 4.0": "https://creativecommons.org/licenses/by-nc/4.0/",
    "CC BY-NC-SA 4.0": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
    "CC BY-SA 3.0 NZ": "https://creativecommons.org/licenses/by-sa/3.0/nz/",
    "ODbL 1.0": "https://opendatacommons.org/licenses/odbl/1-0/",
  };

  // data: what it is (linked to href); credit: the attribution its licence or owner asks for; use: what River Finder
  // does with it (and how it was changed); licence: a key of LICENCES or plain text.
  const SOURCES = [
    { id: "lidar", data: "New Zealand LiDAR 1 m DEM (national mosaic, surveys 2008-2026)", href: "https://registry.opendata.aws/nz-elevation/",
      credit: "Elevation © Toitū Te Whenua Land Information New Zealand (LINZ), CC BY 4.0.",
      use: "Resampled to 2 m for flow routing: the river lines, catchment areas, gradients, cross-sections and terrain shading.", licence: "CC BY 4.0" },
    { id: "dem8", data: "New Zealand Contour-Interpolated 8 m DEM", href: "https://registry.opendata.aws/nz-elevation/",
      credit: "8 m DEM by Geographx from LINZ Topo50 contours; © Toitū Te Whenua LINZ, CC BY 4.0.",
      use: "Fills the places with no LiDAR (about 12 % of the river length).", licence: "CC BY 4.0" },
    { id: "basemaps", data: "LINZ Basemaps: NZ Topo50 maps and aerial photos", href: "https://basemaps.linz.govt.nz/",
      credit: "LINZ CC BY 4.0 (Toitū Te Whenua LINZ Basemaps).",
      use: "Topographic and Aerial base maps (standalone site).", licence: "CC BY 4.0" },
    { id: "imagery", data: "LINZ aerial imagery catalogue (nz-imagery)", href: "https://registry.opendata.aws/nz-imagery/",
      credit: "Imagery metadata © Toitū Te Whenua LINZ, CC BY 4.0.",
      use: "The survey, pixel size and capture years named on river cards.", licence: "CC BY 4.0" },
    { id: "linz-rivers", data: "NZ River Name Lines (Pilot), LDS layer 103632", href: "https://data.linz.govt.nz/layer/103632-nz-river-name-lines-pilot/",
      credit: "Sourced from the LINZ Data Service and licensed for reuse under CC BY 4.0.",
      use: "River names, and the LINZ river lines layer on the map.", licence: "CC BY 4.0" },
    { id: "eox", data: "EOxCloudless 2025 (Sentinel-2 cloudless)", href: "https://cloudless.eox.at",
      credit: "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025).",
      use: "Satellite base map (10 m).", licence: "CC BY-NC-SA 4.0" },
    { id: "rec2", data: "River Environment Classification (REC2) and NZ River Names REC2", href: "https://niwa.co.nz/freshwater/river-environment-classification-2",
      credit: "REC2 © NIWA 2019 and River Names REC2 © NIWA 2021 (now Earth Sciences New Zealand), CC BY-NC 4.0.",
      use: "Names where LINZ has none, the check of every catchment area, and links across tile edges.", licence: "CC BY-NC 4.0" },
    { id: "floods", data: "NZ River Flood Statistics (Henderson and Collins 2018; HIRDS v3 return periods)",
      href: "https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Flood_Statistics_Henderson_Collins_V2_REC1_Layer_WFL1/FeatureServer/0",
      credit: "Flood statistics © NIWA 2016 (now Earth Sciences New Zealand), CC BY-NC 4.0. NIWA accepts no liability arising from their use.",
      use: "Mean annual, 10-year and 100-year floods, moved from REC1 onto the River Finder reaches: the flow measure and model features.",
      licence: "CC BY-NC 4.0" },
    { id: "flow-gauges", data: "At-site flood statistics at flow recorders",
      href: "https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Flood_Statistics_Henderson_Collins_V2_FlowGauges_Layer_WFL2/FeatureServer/0",
      credit: "Flow sites © NIWA 2016 (now Earth Sciences New Zealand), CC BY-NC 4.0.", use: "River gauges layer.", licence: "CC BY-NC 4.0" },
    { id: "cliflo", data: "CliFlo rain stations", href: "https://data.niwa.co.nz/",
      credit: "Rain station list © NIWA (now Earth Sciences New Zealand). No reuse licence is stated for it: check with Earth Sciences New Zealand before reusing it.",
      use: "Rain gauges layer (station locations only).", licence: "© NIWA, no licence stated" },
    { id: "catchments", data: "NZ Large Catchments", href: "https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Large_Catchments/FeatureServer/0",
      credit: "© NIWA (now Earth Sciences New Zealand), CC BY 4.0.", use: "Groups rivers into catchments when the models are tested.", licence: "CC BY 4.0" },
    { id: "councils", data: "Regional Council Boundaries (generalised)", href: "https://datafinder.stats.govt.nz/",
      credit: "© Stats NZ, CC BY 4.0.", use: "Regions for rain scaling and the region of each river.", licence: "CC BY 4.0" },
    { id: "geology", data: "Geological Map of New Zealand 1:250 000, 4th ed. (2023)", href: "https://doi.org/10.21420/5XTJ-5718",
      credit: "© GNS Science 2023 (now Earth Sciences New Zealand), CC BY 4.0. Heron, D.W. (custodian) 2023: Geological Map of New Zealand 1:250 000 (4th ed.) [digital data]. GNS Science.",
      use: "Rock type of each river bed, its valley walls and its catchment (the Rock block in river details), and model features (rock strength, karst).", licence: "CC BY 4.0" },
    { id: "ecmwf", data: "ECMWF IFS open data, hourly", href: "https://www.ecmwf.int/en/forecasts/datasets/open-data",
      credit: "Rain: © European Centre for Medium-Range Weather Forecasts (ECMWF), CC BY 4.0; weather data by Open-Meteo.com (CC BY 4.0). Modified: regridded and summed over each river's catchment.",
      use: "Live rain over each catchment and the rain map, past and next 1 to 24 h (model, not gauged; standalone site).", licence: "CC BY 4.0" },
    { id: "osm", data: "OpenStreetMap, via Overture Maps", href: "https://www.openstreetmap.org/copyright",
      credit: "© OpenStreetMap contributors, Overture Maps Foundation. OpenStreetMap data are available under the Open Database License (ODbL).",
      use: "Waterfalls, rapids, roads and tracks, distances to roads, and dam and weir positions.", licence: "ODbL 1.0" },
    { id: "riverguide", data: "NZ RiverGuide (Whitewater NZ)", href: "https://www.riverguide.co.nz/",
      credit: "Credits: WWNZ and Graham Charles (NZ Whitewater 4th Edition 2006). CC BY-SA 3.0 NZ.",
      use: "Known sections, grades and descriptions: the map's known rivers and the models' training and test labels. Our adapted section data are shared under the same licence.",
      licence: "CC BY-SA 3.0 NZ" },
    { id: "other-guides", data: "packraftingtrips.nz, FurtherFaster, Ruahine Whitewater Club, DOC and others", href: "https://www.packraftingtrips.nz/",
      credit: "Original text and images © their owners; not reproduced here.",
      use: "More sections: short summaries in our own words, with links to the originals.", licence: "Owners' copyright (linked only)" },
    { id: "hydro", data: "Electricity Authority Hydrological Modelling Dataset, Report 4 (WSP, 2025)",
      href: "https://www.emi.ea.govt.nz/Environment/Datasets/HydrologicalModellingDataset",
      credit: "© Electricity Authority, CC BY 4.0.", use: "Hydro schemes: which reaches are diverted, regulated or drowned.", licence: "CC BY 4.0" },
  ];
  const SOFTWARE = [
    ["MapLibre GL JS 4.7", "https://maplibre.org/", "BSD-3-Clause", "https://github.com/maplibre/maplibre-gl-js/blob/main/LICENSE.txt"],
    ["Noto Sans (map labels)", "https://fonts.google.com/noto/specimen/Noto+Sans", "SIL Open Font License 1.1", "https://openfontlicense.org/"],
  ];

  const licenceLink = (lic) => (LICENCES[lic] ? el("a", { href: LICENCES[lic], target: "_blank", rel: "noopener" }, lic) : el("span", { text: lic }));

  // map attribution (HTML). base: always shown; by source kind: added to the map sources that draw it, so MapLibre
  // shows them only while a layer of that source is visible.
  const MAP = {
    base: [
      `<a href="#info">Leads only, not safety advice</a>`,
      `Elevation ${a("https://registry.opendata.aws/nz-elevation/", "LINZ")} CC BY 4.0`,
      `Flood statistics, REC2 ${a("https://niwa.co.nz/", "NIWA")} CC BY-NC 4.0`,
      `Geology ${a("https://doi.org/10.21420/5XTJ-5718", "© GNS Science 2023")} CC BY 4.0`,
      `Guides ${a("https://www.riverguide.co.nz/", "NZ RiverGuide")} (WWNZ, Graham Charles) CC BY-SA 3.0 NZ`,
      `<a href="#info">All sources and licences</a>`,
    ],
    linzRivers: `Rivers ${a("https://data.linz.govt.nz/layer/103632-nz-river-name-lines-pilot/", "LINZ Data Service")} CC BY 4.0`,
    osm: `${a("https://www.openstreetmap.org/copyright", "© OpenStreetMap contributors")} (ODbL), Overture Maps Foundation`,
    gauges: `Gauges ${a("https://niwa.co.nz/", "© NIWA")} (flow sites CC BY-NC 4.0)`,
    rain: `Rain ${a("https://www.ecmwf.int/en/forecasts/datasets/open-data", "© ECMWF")} CC BY 4.0, weather data by ${a("https://open-meteo.com/", "Open-Meteo.com")}`,
    satellite: `Satellite ${a("https://cloudless.eox.at", "EOxCloudless 2025")} by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025) ${a(LICENCES["CC BY-NC-SA 4.0"], "CC BY-NC-SA 4.0")}`,
  };

  function table() {
    const tb = el("tbody");
    SOURCES.forEach((s) => tb.append(el("tr", { id: `credit-${s.id}` },
      el("td", {}, el("a", { href: s.href, target: "_blank", rel: "noopener" }, s.data)),
      el("td", { text: s.credit }), el("td", { text: s.use }), el("td", {}, licenceLink(s.licence)))));
    return el("div", { class: "rf-tablewrap" }, el("table", { class: "rf-table info-sources" },
      el("thead", {}, el("tr", {}, ...["Data", "Credit", "Used for", "Licence"].map((h) => el("th", { text: h })))), tb));
  }

  function notes() {
    return el("ul", { class: "info-list" },
      el("li", { text: "Non-commercial: the NIWA flood statistics and REC2 (CC BY-NC 4.0) and the EOX satellite map (CC BY-NC-SA 4.0) may only be used non-commercially, so River Finder, its scores and its data are free and for non-commercial use only." }),
      el("li", { text: "ShareAlike: section data adapted from the NZ RiverGuide are shared under CC BY-SA 3.0 NZ (labels/guide_research.json in the source code)." }),
      el("li", { text: "Changes: River Finder resamples, routes, joins and summarises these data; the scores, river lines and catchment areas are its own derived results, not the providers'." }),
      el("li", { text: "No endorsement: no data provider endorses River Finder or checked its results. The providers give their data without warranty." }),
      el("li", {}, "Software: ", ...SOFTWARE.flatMap(([n, h, l, lh], i) => [i ? "; " : "", el("a", { href: h, target: "_blank", rel: "noopener" }, n), " (",
        el("a", { href: lh, target: "_blank", rel: "noopener" }, l), ")"]), "."));
  }

  // ---------- the safety disclaimer ----------
  const SAFETY = {
    title: "Leads only. Not safety advice.",
    lead: "River Finder suggests rivers to look into, from terrain, flood statistics and the rivers already in the guides. It does not say that any river is safe, runnable or open to the public.",
    points: [
      "Judging whether a river can be paddled safely needs expert whitewater knowledge and judgement. Get it from experienced paddlers, guidebooks and people who know the river.",
      "Scout every rapid you cannot see to the bottom of. Check the flow and the forecast on the day; rivers rise fast.",
      "Expect hazards the data cannot show: logs and strainers, sieves, undercuts, waterfalls, rockfall, slips and changes after floods. A missing waterfall on the map does not mean there is none.",
      "Check access, land ownership and permission before crossing private land, and paddle with others.",
      "The data and models contain errors: river lines, gradients, flows and scores can be wrong or out of date.",
    ],
    liability: "River Finder is provided free, as is, with no warranty of any kind. You use it entirely at your own risk. River Finder, its authors and its data providers take no responsibility and accept no liability for any injury, death, loss or damage arising from the use of this site or its data.",
    short: "Leads only: expert knowledge is needed to judge whether a river is safe to paddle. Use at your own risk; River Finder accepts no responsibility for injury or death.",
  };

  /** The disclaimer as an element. kind "full" (Info page, welcome) or "short" (cards, details, Top rivers). */
  function safetyBlock(kind = "short", opts = {}) {
    if (kind === "short") {
      return el("p", { class: `rf-safety rf-safety--short ${opts.class || ""}`, role: "note" },
        el("strong", { text: "Leads only. " }), "Expert knowledge is needed to judge whether a river is safe to paddle. Use at your own risk: River Finder accepts no responsibility for injury or death. ",
        opts.link === false ? "" : el("a", { href: "#info", onclick: (e) => { e.preventDefault(); RF.detail?.close?.(); RF.go("info"); } }, "Disclaimer"));
    }
    return el("aside", { class: `rf-safety rf-safety--full ${opts.class || ""}`, role: "note", "aria-label": "Safety and disclaimer" },
      el("strong", { class: "rf-safety-title", text: SAFETY.title }),
      el("p", { text: SAFETY.lead }),
      el("ul", {}, ...SAFETY.points.map((p) => el("li", { text: p }))),
      el("p", { class: "rf-safety-liability" }, el("strong", { text: "No responsibility. " }), SAFETY.liability));
  }

  RF.credits = { SOURCES, LICENCES, SOFTWARE, map: MAP, table, notes };
  RF.safety = { ...SAFETY, block: safetyBlock };
})();
