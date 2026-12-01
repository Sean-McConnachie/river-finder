"""Build the River Finder web app (Map, Top rivers, Models, Info) from ``src/river_finder/web/``.

The app is plain CSS and JavaScript with no bundler or npm step. ``render`` concatenates, in order:

- CSS: ``core/tokens.css``, ``core/base.css``, ``vendor/*.css``, then each page's ``pages/<id>/*.css``;
- JS: ``core/rf.js``, ``core/credits.js``, ``core/data.js``, ``core/rain.js``, ``core/runs.js``, ``core/area.js``,
  ``core/detail.js``, ``core/chart.js``, each page's ``pages/<id>/*.js`` (files in name order), then ``core/start.js``;

into ``web/shell.html`` together with the build payload (regions index, model registry) as JSON.
Pages are independent folders, so several people (or agents) can work on different pages at once;
the shared contract is ``window.RF`` (see ``web/README.md``).

``build`` writes two pages next to the region data files (from ``river-finder nz viewer``,
``models viewer`` and ``external attach``, default ``data/viewer_nz``), and cuts the viewport tiles (``webtiles``) the
site's map loads for whatever is in view when they are missing or stale:

- ``index.html``: standalone document for https://river-finder.jmcc.nz or local serving (LINZ Basemaps, live rain
  and the GoatCounter analytics enabled);
- ``artifact.html``: body-only fragment for a claude.ai artifact, whose host adds the document
  skeleton and blocks every external request (no tile servers, no live rain), so the page uses its own terrain.

Live rain (``core/rain.js``, bead rf-t26.10) is read at run time from ``RAIN_BASE``: the ``rain`` branch the
hourly job publishes (``rainfall/live.py``). ``--rain-base`` or ``$RIVER_FINDER_RAIN_BASE`` point the site at
another copy, e.g. ``python -m http.server`` over the output of ``river-finder rain publish`` (CORS needed
from another port); an empty value leaves live rain out.
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import time
from importlib import resources
from pathlib import Path

from .regions import REPO_ROOT

CORE_CSS = ("core/tokens.css", "core/base.css")
CORE_JS = ("core/rf.js", "core/credits.js", "core/data.js", "core/rain.js", "core/runs.js", "core/area.js",
           "core/detail.js", "core/chart.js")
START_JS = "core/start.js"
PAGES = ("map", "top", "models", "info")
# External scripts the page loads (artifact CSP: cdnjs and a few other CDNs only; exact versions).
# Their stylesheets cannot load from a CDN there, so they are vendored in web/vendor/ and inlined.
LIBS: tuple[str, ...] = ("https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/4.7.1/maplibre-gl.js",)
# Never linked in from the data folder: this build's pages, and the legacy Leaflet page (index.html,
# index_fragment.html) that data folders written before rf-aq6.18 still hold.
PAGE_FILES = ("index.html", "artifact.html", "index_fragment.html")
TARGETS = ("site", "artifact")
# Live rain files (index.json, <region>.bin.gz) published hourly by .github/workflows/rain.yml.
RAIN_BASE = "https://raw.githubusercontent.com/Sean-McConnachie/river-finder/rain/"
RAIN_ENV = "RIVER_FINDER_RAIN_BASE"
# Files only the artifact uses: page fragments (the ML page's) and the per-region satellite images
# (the site streams satellite tiles instead).
ARTIFACT_ONLY = ("_sat.jpg", "_fragment.html")
# Per-region files the site's map takes from the viewport tiles instead (tiles/, river_finder.webtiles): left out of the
# Pages site when it has tiles; the artifact (no tiles: one region at a time) still reads them.
TILED_ONLY_ARTIFACT = ("_linz.json", "_access.json")
TILES_DIR = "tiles"
# The branch `web pages --push` writes: https://river-finder.jmcc.nz deploys it (hostedslop apps/river-finder REF).
# gh-pages only holds the redirect stub (web/redirect/index.html) that sends the old GitHub Pages address there.
SITE_BRANCH = "site"


def web_root():
    return resources.files("river_finder").joinpath("web")


def _read(rel: str) -> str:
    return web_root().joinpath(rel).read_text(encoding="utf-8")


def _files(rel_dir: str, ext: str) -> list[str]:
    d = web_root().joinpath(rel_dir)
    if not d.is_dir():
        return []
    return sorted(f"{rel_dir}/{p.name}" for p in d.iterdir() if p.name.endswith(ext))


def css_files() -> list[str]:
    return [*CORE_CSS, *_files("vendor", ".css"), *(f for p in PAGES for f in _files(f"pages/{p}", ".css"))]


def js_files() -> list[str]:
    return [*CORE_JS, *(f for p in PAGES for f in _files(f"pages/{p}", ".js")), START_JS]


def _bundle(files: list[str], comment: tuple[str, str]) -> str:
    a, b = comment
    return "\n".join(f"{a} --- {f} --- {b}\n{_read(f)}" for f in files)


def model_summary() -> dict | None:
    """The pooled regression and run-finder defaults (``model.json``) the run finder starts from."""
    from .national import nz_dir

    for path in (nz_dir() / "model.json", REPO_ROOT / "data" / "model.json"):
        if path.exists():
            from .scoring import FEATURES

            m = json.loads(path.read_text())
            return {"coef": m["coef"], "holdout": m["holdout"], "lorocv": m["lorocv"], "run_params": m["run_params"],
                    "descriptions": m["feature_descriptions"],
                    "default_weights": {k: v[1] for k, v in FEATURES.items()}, "ha_defaults": m.get("ha_defaults", {})}
    return None


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True,
                              timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def rain_base(value: str | None = None) -> str:
    """The live-rain base URL for the site: ``value``, else ``$RIVER_FINDER_RAIN_BASE``, else ``RAIN_BASE``
    (always ending in "/"; empty: no live rain)."""
    v = value if value is not None else os.environ.get(RAIN_ENV, RAIN_BASE)
    v = v.strip()
    return v if not v or v.endswith("/") else v + "/"


def payload(index: list[dict], target: str, basemaps_key: str = "", rain: str = "", tiles: bool = False) -> dict:
    """Everything the page embeds as ``#rf-data``. ``rain``: live-rain base URL (site only); ``tiles``: the site loads
    rivers by viewport tile from ``tiles/`` (``river_finder.webtiles``; the artifact keeps one region at a time)."""
    from .models import list_cards, viewer_models

    return {
        "app": {"target": target, "built": time.strftime("%Y-%m-%d"), "commit": _commit(),
                "basemapsKey": basemaps_key if target == "site" else "",
                "rainBase": rain if target == "site" else ""},
        "regions": index,
        "tiles": {"base": f"{TILES_DIR}/"} if tiles and target == "site" else None,
        "model": model_summary(),
        "registry": viewer_models() if list_cards() else None,
    }


def render(data: dict) -> str:
    """The page body (no document skeleton) with CSS, JS and data inlined."""
    shell = _read("shell.html")
    css = _bundle(css_files(), ("/*", "*/"))
    js = _bundle(js_files(), ("/*", "*/"))
    libs = "\n".join(f'<script src="{u}"></script>' for u in LIBS)
    blob = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    for marker, value in (("/*%%CSS%%*/", css), ("<!--%%LIBS%%-->", libs), ("/*%%JS%%*/", js), ("%%DATA%%", blob)):
        if marker not in shell:
            raise ValueError(f"web/shell.html lost its {marker} marker")
        shell = shell.replace(marker, value, 1)
    return shell


ICON_FILES = ("favicon.svg", "favicon-32.png", "apple-touch-icon.png")   # web/icons: the logo (core/rf.js ICONS.logo)


# Analytics (site only, never the artifact): the hosted GoatCounter at stats.jmcc.nz (hostedslop docs/ANALYTICS.md).
# One dashboard serves several apps, so every path starts with the host. Only the page name of the hash is counted
# (#map, #top, #models, #info): the rest of it holds map views and drawn areas, which would fill the dashboard with
# one-off paths. count.js counts the first view itself (not on localhost or 127.x); GOATCOUNTER_PAGES counts each
# later page change (RF.on("page"): the router uses pushState, which fires no hashchange).
GOATCOUNTER = "https://stats.jmcc.nz"
GOATCOUNTER_HEAD = (
    "<script>\nwindow.goatcounter = { path: function (p) {\n"
    "  var pg = window.RF && window.RF.current && window.RF.current();\n"
    "  return location.host + p + (pg ? \"#\" + pg : \"\");\n} };\n</script>\n"
    f"<script data-goatcounter=\"{GOATCOUNTER}/count\" async src=\"{GOATCOUNTER}/count.js\"></script>\n")
GOATCOUNTER_PAGES = (
    "<script>\n(function () {\n"
    "  var RF = window.RF;\n  if (!RF || !RF.on) return;\n  var last = RF.current();\n"
    "  RF.on(\"page\", function (e) {\n    if (e.id === last) return;\n    last = e.id;\n"
    "    var gc = window.goatcounter;\n"
    "    if (gc && gc.count) gc.count({ path: location.host + location.pathname + \"#\" + e.id });\n  });\n"
    "})();\n</script>\n")


def document(body: str) -> str:
    """The standalone site's document skeleton, with the logo as its tab and home-screen icon (``ICON_FILES``) and the
    GoatCounter analytics (``GOATCOUNTER_HEAD``, ``GOATCOUNTER_PAGES``)."""
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
            "<link rel=\"icon\" href=\"favicon.svg\" type=\"image/svg+xml\">\n"
            "<link rel=\"icon\" href=\"favicon-32.png\" type=\"image/png\" sizes=\"32x32\">\n"
            "<link rel=\"apple-touch-icon\" href=\"apple-touch-icon.png\">\n"
            + GOATCOUNTER_HEAD + "</head>\n<body>\n" + body + "\n" + GOATCOUNTER_PAGES + "</body>\n</html>\n")


def write_icons(out_dir: Path) -> int:
    """Copy the site icons (``web/icons``) next to ``index.html``."""
    for name in ICON_FILES:
        shutil.copy2(web_root() / "icons" / name, out_dir / name)
    return len(ICON_FILES)


def write_static(out_dir: Path) -> int:
    """Map label glyphs (Noto Sans PBF ranges) as base64 text: the artifact host serves no raw binary,
    and the page fetches them lazily through a custom MapLibre protocol."""
    g = out_dir / "glyphs"
    g.mkdir(exist_ok=True)
    n = 0
    for p in web_root().joinpath("vendor/glyphs").iterdir():
        if p.name.endswith(".pbf"):
            (g / (p.name[:-4] + ".txt")).write_text(base64.b64encode(p.read_bytes()).decode("ascii"))
            n += 1
    return n


def _link_data(src: Path, dst: Path) -> int:
    """Hard-link (or copy) the region data files into ``dst``; returns how many. Files of ``dst`` that ``src``
    no longer has (an earlier build's: the 8 m cards' scores after the 1 m switch) are removed, so the Pages
    deploy (``stage_pages`` copies the whole folder) never ships them."""
    keep = {p.name for p in src.iterdir() if p.is_file()} | set(PAGE_FILES) | set(ICON_FILES)
    for q in dst.iterdir():
        if q.is_file() and q.name not in keep:
            q.unlink()
    n = 0
    for p in sorted(src.iterdir()):
        if not p.is_file() or p.name in PAGE_FILES:
            continue
        n += _link(p, dst / p.name)
    # the viewport tiles (tiles/): linked the same way; tiles of an earlier build are removed
    st, dt = src / TILES_DIR, dst / TILES_DIR
    if st.is_dir():
        dt.mkdir(exist_ok=True)
        names = {p.name for p in st.iterdir() if p.is_file()}
        for q in dt.iterdir():
            if q.is_file() and q.name not in names:
                q.unlink()
        for p in sorted(st.iterdir()):
            if p.is_file():
                n += _link(p, dt / p.name)
    elif dt.is_dir():
        shutil.rmtree(dt)
    return n


def _link(p: Path, q: Path) -> int:
    """Hard-link (or copy) one file; 1."""
    if q.exists() and q.stat().st_ino == p.stat().st_ino:
        return 1
    q.unlink(missing_ok=True)
    try:
        os.link(p, q)
    except OSError:
        shutil.copy2(p, q)
    return 1


def build(out_dir: Path, data_dir: Path | None = None, basemaps_key: str | None = None,
          rain: str | None = None, tiles: bool = True, log=print) -> dict:
    """Write ``index.html`` and ``artifact.html`` into ``out_dir`` with the data files of ``data_dir``.
    ``rain``: live-rain base URL for the site (default: ``rain_base()``; "" leaves it out). ``tiles``: cut the viewport
    tiles (``<data>/tiles/``, ``river_finder.webtiles``) when they are missing or older than the region files (about
    2 min nationally), so the site loads rivers by viewport; False leaves the site in the per-region mode."""
    out_dir.mkdir(parents=True, exist_ok=True)
    index: list[dict] = []
    files = 0
    tiled = False
    if data_dir is not None and (data_dir / "regions_index.json").exists():
        index = json.loads((data_dir / "regions_index.json").read_text())
        if tiles and any(e.get("src") for e in index):
            from . import webtiles

            if webtiles.stale(data_dir):
                log(f"web: cutting the viewport tiles into {data_dir / TILES_DIR} (river_finder.webtiles)")
                webtiles.build(data_dir, log=log)
            tiled = (data_dir / TILES_DIR / "index.json.gz").exists()
        if data_dir.resolve() != out_dir.resolve():
            files = _link_data(data_dir, out_dir)
    tiled = tiled and (out_dir / TILES_DIR / "index.json.gz").exists()
    write_static(out_dir)
    write_icons(out_dir)
    key = basemaps_key if basemaps_key is not None else os.environ.get("LINZ_BASEMAPS_KEY", "")
    site = out_dir / "index.html"
    site.write_text(document(render(payload(index, "site", key, rain_base(rain), tiles=tiled))), encoding="utf-8")
    art = out_dir / "artifact.html"
    art.write_text(render(payload(index, "artifact")), encoding="utf-8")
    return {"site": site, "artifact": art, "regions": len(index), "data_files": files, "tiled": tiled}


def serve(out_dir: Path, port: int = 8000) -> None:
    """Serve ``out_dir`` on http://localhost:<port>/ (for local testing)."""
    import functools
    import http.server

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out_dir))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"serving {out_dir} on http://localhost:{port}/", flush=True)
        httpd.serve_forever()


def stage_pages(out_dir: Path, stage: Path) -> Path:
    """Copy the standalone site (``index.html``, data files, glyphs, the viewport tiles; not ``artifact.html``, the
    artifact's satellite images or, when the site has tiles, the per-region LINZ and road files the tiles replace) into
    ``stage`` as a GitHub Pages tree (with ``.nojekyll``)."""
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    skip = ARTIFACT_ONLY + (TILED_ONLY_ARTIFACT if (out_dir / TILES_DIR / "index.json.gz").exists() else ())
    for p in out_dir.rglob("*"):
        rel = p.relative_to(out_dir)
        if p.is_dir() or rel.name in ("artifact.html", "index_fragment.html") or rel.name.endswith(skip):
            continue
        q = stage / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
    (stage / ".nojekyll").write_text("")
    return stage


def deploy_pages(out_dir: Path, stage: Path, remote_url: str, branch: str = SITE_BRANCH, push: bool = False) -> str:
    """Commit the staged site as a single orphan commit on ``branch``; push (force: the branch only
    ever holds the latest build) when ``push`` is set. Returns the commit id."""
    stage_pages(out_dir, stage)
    run = lambda *a: subprocess.run(["git", *a], cwd=stage, check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    run("init", "-q", "-b", branch)
    run("add", "-A")
    run("-c", "user.name=river-finder", "-c", "user.email=river-finder@users.noreply.github.com",
        "commit", "-q", "-m", f"Site build {time.strftime('%Y-%m-%d %H:%M')} from {_commit() or 'working tree'}")
    sha = run("rev-parse", "--short", "HEAD")
    if push:
        run("push", "-f", remote_url, f"HEAD:{branch}")
    return sha
