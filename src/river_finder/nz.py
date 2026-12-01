"""The national tile grid, the REC2 border helpers of the 1 m tile job and the national GIS export.

The country is cut into tiles on one NZTM grid from (``X0``, ``Y0``): 32 km ``q`` tiles (``q10y14``) for the 1 m LiDAR
rebuild (``nz1m.py``) and, before it, 64 km ``x`` tiles (``x05y07``) for the 8 m scan, whose ids the gids of the 8 m
tables and the benchmarks still use. Each tile has a 3 km halo. A tile's reaches get global ids ``tile.index *
SEG_BASE + local id``.

Rivers that enter a tile's box from outside get their upstream area from REC2 (``inflow_points``), and the box edge is
an outlet only where a REC2 reach leaves it (``border_exits``, ``border_outlets``); the 1 m tile job and its outlet
check use both.

``export_gis`` writes ``<root>/gis/``: a GeoPackage of the scored reaches and runs and VRT mosaics of the tiles'
rasters. The 8 m scan's tile run, merge and relink (``nz tiles``, ``nz relink``) were retired in rf-ek5; the last
version is in the commit before rf-ek5.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from shapely.geometry import LineString, Point, box

from . import country
from .areacode import CODE_LOG_MIN, CODE_STEP
from .national import merged_gids, nz_dir
from .regions import Region

RES = 8.0
TILE = 64_000.0
HALO = 3_000.0
X0, Y0 = 1_072_000.0, 4_736_000.0  # grid origin (NZTM); tiles cover x0 + i*TILE ...
NX, NY = 16, 23
DEM_8M = "new-zealand/new-zealand-contour/dem_8m/2193"   # NZ source: nz-elevation collection, NZTM2000 (stac.NZTM)
CRS, EPSG = country.crs(), country.epsg()   # the working CRS (config/country.toml)
SEG_BASE = 1_000_000  # global segment id = tile_index * SEG_BASE + local seg_id


Q_TILE = 32_000.0   # the 1 m LiDAR rebuild's tiles (lidarspec.TILE_M): ``q{ix}y{iy}``, a quarter of a 64 km tile
Q_INDEX0 = 10_000   # their tile index starts here (lidarspec.TILE_INDEX0), so 1 m gids never equal 8 m gids

# the area code's colour ramp in QGIS (area_code.qml): km2 stops
RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
STOPS = [0.1, 0.3, 1, 3, 10, 100, 1000]  # km2


@dataclass(frozen=True)
class Tile:
    """A national tile: 64 km (``x05y07``, the 8 m scan) or 32 km (``q10y14``, the 1 m rebuild) on the grid from
    (``X0``, ``Y0``), with a 3 km halo."""
    ix: int
    iy: int
    size: float = TILE

    @property
    def prefix(self) -> str:
        return "x" if self.size == TILE else "q"

    @property
    def id(self) -> str:
        return f"{self.prefix}{self.ix:02d}y{self.iy:02d}"

    @property
    def index(self) -> int:
        """``gid // SEG_BASE`` of the tile's reaches."""
        return self.iy * 100 + self.ix + (0 if self.size == TILE else Q_INDEX0)

    @property
    def core(self) -> tuple[float, float, float, float]:
        x, y = X0 + self.ix * self.size, Y0 + self.iy * self.size
        return (x, y, x + self.size, y + self.size)

    @property
    def box(self) -> tuple[float, float, float, float]:
        x0, y0, x1, y1 = self.core
        return (x0 - HALO, y0 - HALO, x1 + HALO, y1 + HALO)

    def dir(self) -> Path:
        d = nz_dir() / "tiles" / self.id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def region(self) -> Region:
        t = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)
        bb = t.transform_bounds(*self.box, densify_pts=21)
        return Region(name=f"nz_{self.id}", description="national tile", role="search", bbox_wgs84=tuple(bb),
                      dem_coarse=DEM_8M, routing_res=RES, nztm_box=self.box, root=self.dir())

    @staticmethod
    def parse(s: str) -> Tile:
        """``x05y07`` (64 km) or ``q10y14`` (32 km)."""
        if s[:1] not in ("x", "q") or len(s) != 6 or s[3] != "y":
            raise ValueError(f"not a tile id: {s!r} (x05y07 or q10y14)")
        return Tile(int(s[1:3]), int(s[4:6]), TILE if s[0] == "x" else Q_TILE)

    @staticmethod
    def of_index(k: int) -> Tile:
        """The tile of a tile index (``gid // SEG_BASE``)."""
        return Tile((k - Q_INDEX0) % 100, (k - Q_INDEX0) // 100, Q_TILE) if k >= Q_INDEX0 else Tile(k % 100, k // 100)


# --- inflows from REC2 ----------------------------------------------------------------------------
def inflow_points(rec2: gpd.GeoDataFrame, bb, inset_m: float = 160.0) -> list[tuple[float, float, float, int]]:
    """(x, y, area_km2, nzsegment) where REC2 reaches enter the box from outside.

    The area at the crossing is the reach's cumulative area minus the share of its own local
    catchment that lies inside the box (by length). The point is moved ``inset_m`` along the reach
    into the box so it lands on a well-defined channel.
    """
    x0, y0, x1, y1 = bb
    poly = box(*bb)
    ux, uy = rec2["upcoordX"].to_numpy(), rec2["upcoordY"].to_numpy()
    dx, dy = rec2["downcoordX"].to_numpy(), rec2["downcoordY"].to_numpy()
    up_in = (ux > x0) & (ux < x1) & (uy > y0) & (uy < y1)
    dn_in = (dx > x0) & (dx < x1) & (dy > y0) & (dy < y1)
    out = []
    for i in np.flatnonzero(dn_in & ~up_in):
        r = rec2.iloc[i]
        line = r.geometry
        if line is None or line.is_empty:
            continue
        if line.geom_type == "MultiLineString":
            line = max(line.geoms, key=lambda g: g.length)
        inside = line.intersection(poly)
        if inside.is_empty:
            continue
        parts = list(inside.geoms) if hasattr(inside, "geoms") else [inside]
        down = Point(dx[i], dy[i])
        part = min(parts, key=lambda p: p.distance(down))
        if part.geom_type != "LineString" or part.length < 1:
            continue
        a, b = Point(part.coords[0]), Point(part.coords[-1])
        if a.distance(down) < b.distance(down):  # orient from the boundary towards the down end
            part = LineString(part.coords[::-1])
        frac_in = min(1.0, inside.length / max(line.length, 1e-9))
        area = float(r["cum_area_km2"]) - float(r["cat_area_km2"]) * frac_in
        if area <= 0:
            continue
        p = part.interpolate(min(inset_m, part.length * 0.5))
        out.append((p.x, p.y, area, int(r["nzsegment"])))
    return out


def border_exits(rec2: gpd.GeoDataFrame, bb, transform, shape, half_cells: int = 12) -> list[tuple[int, float,
                                                                                                    np.ndarray]]:
    """The REC2 reaches that start inside the box and leave it, each with its outlet cells: ``(nzsegment,
    cum_area_km2, flat indices of the grid-border cells within half_cells of where the reach crosses the box
    edge)``. ``border_outlets`` is the union of their cells."""
    x0, y0, x1, y1 = bb
    ring = box(*bb).boundary
    ux, uy = rec2["upcoordX"].to_numpy(), rec2["upcoordY"].to_numpy()
    dx, dy = rec2["downcoordX"].to_numpy(), rec2["downcoordY"].to_numpy()
    up_in = (ux > x0) & (ux < x1) & (uy > y0) & (uy < y1)
    dn_in = (dx > x0) & (dx < x1) & (dy > y0) & (dy < y1)
    seg = rec2["nzsegment"].to_numpy() if "nzsegment" in rec2 else np.arange(len(rec2))
    cum = rec2["cum_area_km2"].to_numpy(float) if "cum_area_km2" in rec2 else np.full(len(rec2), np.nan)
    nr, nc = shape
    out = []
    for i in np.flatnonzero(up_in & ~dn_in):
        geom = rec2.geometry.iloc[i]
        if geom is None or geom.is_empty:
            continue
        hit = geom.intersection(ring)
        pts = [hit] if hit.geom_type == "Point" else list(getattr(hit, "geoms", []))
        cells = []
        for p in pts:
            if p.geom_type != "Point":
                continue
            r, c = rasterio.transform.rowcol(transform, p.x, p.y)
            r, c = min(max(r, 0), nr - 1), min(max(c, 0), nc - 1)
            h = half_cells
            cs = np.arange(max(0, c - h), min(nc, c + h + 1), dtype=np.int64)
            rs = np.arange(max(0, r - h), min(nr, r + h + 1), dtype=np.int64)
            if abs(p.y - y1) < 1:
                cells.append(cs)
            if abs(p.y - y0) < 1:
                cells.append((nr - 1) * nc + cs)
            if abs(p.x - x0) < 1:
                cells.append(rs * nc)
            if abs(p.x - x1) < 1:
                cells.append(rs * nc + nc - 1)
        if cells:
            out.append((int(seg[i]), float(cum[i]), np.unique(np.concatenate(cells))))
    return out


def border_outlets(rec2: gpd.GeoDataFrame, bb, transform, shape, half_cells: int = 12, exclude=()) -> np.ndarray:
    """2-D bool mask of grid-border cells that may act as outlets: within ``half_cells`` of where a
    REC2 reach leaves the box. Elsewhere the box edge is not an outlet, so a lake or flat valley
    that touches the edge still drains to its real exit instead of out of the nearest edge. The exits whose
    ``nzsegment`` is in ``exclude`` are no outlet (``nz1m.outlet_check``: a small exit that takes a big REC2
    inflow out of the box far from where REC2 takes it, rf-lxa.15)."""
    seed = np.zeros(shape, dtype=bool)
    flat = seed.ravel()
    skip = {int(s) for s in exclude}
    for s, _, cells in border_exits(rec2, bb, transform, shape, half_cells):
        if s not in skip:
            flat[cells] = True
    return seed


# --- GIS export -----------------------------------------------------------------------------------
def _vrt(paths: list[Path], out: Path, band_type: str, nodata, resampling: str = "nearest") -> None:
    """A GDAL VRT mosaic of same-resolution NZTM tiles (QGIS opens it like one raster). Overlapping tiles (the 1 m
    rebuild's rasters over each tile's box) are drawn with their no-data cells transparent."""
    infos = []
    for p in paths:
        with rasterio.open(p) as ds:
            infos.append((p, ds.bounds, ds.width, ds.height, ds.res[0]))
    res = infos[0][4]
    x0 = min(i[1].left for i in infos)
    y1 = max(i[1].top for i in infos)
    x1 = max(i[1].right for i in infos)
    y0 = min(i[1].bottom for i in infos)
    W, H = round((x1 - x0) / res), round((y1 - y0) / res)
    srs = rasterio.crs.CRS.from_epsg(EPSG).to_wkt().replace("&", "&amp;").replace('"', "&quot;")
    bb = [i[1] for i in infos]
    overlap = any(a.left < b.right and b.left < a.right and a.bottom < b.top and b.bottom < a.top
                  for k, a in enumerate(bb) for b in bb[k + 1:])
    kind = "ComplexSource" if overlap else "SimpleSource"   # tiles overlap: no data must not paint over data
    nd = f"\n      <NODATA>{nodata}</NODATA>" if kind == "ComplexSource" else ""
    src = []
    for p, b, w, h, _ in infos:
        xo, yo = round((b.left - x0) / res), round((y1 - b.top) / res)
        src.append(f"""    <{kind} resampling="{resampling}">
      <SourceFilename relativeToVRT="1">{os.path.relpath(p, out.parent)}</SourceFilename>
      <SourceBand>1</SourceBand>
      <SrcRect xOff="0" yOff="0" xSize="{w}" ySize="{h}" />
      <DstRect xOff="{xo}" yOff="{yo}" xSize="{w}" ySize="{h}" />{nd}
    </{kind}>""")
    out.write_text(f"""<VRTDataset rasterXSize="{W}" rasterYSize="{H}">
  <SRS>{srs}</SRS>
  <GeoTransform>{x0}, {res}, 0, {y1}, 0, {-res}</GeoTransform>
  <VRTRasterBand dataType="{band_type}" band="1">
    <NoDataValue>{nodata}</NoDataValue>
{chr(10).join(src)}
  </VRTRasterBand>
</VRTDataset>
""")


def _area_code_qml() -> str:
    items = []
    for v, c in zip(STOPS, RAMP, strict=True):
        code = 2 + (math.log10(v) - CODE_LOG_MIN) / CODE_STEP
        items.append(f'<item alpha="230" value="{code:.1f}" label="{v} km²" color="{c}"/>')
    return f"""<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.34.0" styleCategories="AllStyleCategories">
  <pipe>
    <rasterrenderer type="singlebandpseudocolor" band="1" opacity="1" alphaBand="-1">
      <rastershader>
        <colorrampshader colorRampType="INTERPOLATED" classificationMode="1" clip="1">
          <item alpha="0" value="1" label="&lt; 2e-5 km²" color="#cde2fb"/>
          {chr(10).join(items)}
        </colorrampshader>
      </rastershader>
    </rasterrenderer>
  </pipe>
</qgis>
"""


def truncation_rasters(out: Path, log=print) -> list[Path]:
    """The 1 m rebuild's truncation mask per tile (``<out>/<tile>.tif``, 10 m, uint8: 1 the cell's local catchment
    reach is ``truncated``, 0 not, 255 no reach), painted from ``network.parquet`` through
    ``local_catchment_core.tif``. Cells of a gid the merge dropped take the reach that took it
    (``national.merged_gids``)."""
    tab = pd.read_parquet(nz_dir() / "network.parquet", columns=["gid", "truncated"])
    gid_s = np.sort(tab["gid"].to_numpy(np.int64))
    tr_s = tab.set_index("gid")["truncated"].reindex(gid_s).to_numpy(bool)
    gmap = merged_gids()
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for src in sorted((nz_dir() / "tiles").glob("*/local_catchment_core.tif")):
        with rasterio.open(src) as ds:
            lc, prof = gmap(ds.read(1)), ds.profile
        k = np.clip(np.searchsorted(gid_s, lc), 0, max(len(gid_s) - 1, 0))
        hit = (lc >= 0) & (gid_s[k] == lc) if len(gid_s) else np.zeros(lc.shape, bool)
        m = np.where(hit, tr_s[k].astype(np.uint8), 255).astype(np.uint8) if len(gid_s) else np.full(lc.shape, 255,
                                                                                                    np.uint8)
        prof.update(dtype="uint8", nodata=255, compress="deflate", tiled=True, blockxsize=512, blockysize=512)
        p = out / f"{src.parent.name}.tif"
        with rasterio.open(p, "w", **prof) as ds:
            ds.write(m, 1)
        paths.append(p)
    log(f"truncation mask: {len(paths)} tiles -> {out}")
    return paths


def local_catchment_rasters(out: Path, log=print) -> list[Path]:
    """The tiles' ``local_catchment_core.tif`` for the GIS mosaic, with the gids the 1 m merge dropped replaced by
    the gid that took them (``national.merged_gids``): a tile that holds one is written to ``<out>/<tile>.tif``
    (the same grid and profile); the others are used as they are (all of them for a merge before rf-lxa.12)."""
    gmap = merged_gids()
    paths = sorted((nz_dir() / "tiles").glob("*/local_catchment_core.tif"))
    if not gmap:
        return paths
    res, n = [], 0
    for src in paths:
        with rasterio.open(src) as ds:
            lc, tags = ds.read(1), ds.tags()
            prof = dict(ds.profile, compress="deflate", predictor=2, tiled=True, blockxsize=512, blockysize=512)
        m = gmap(lc)
        if m is lc:
            res.append(src)
            continue
        out.mkdir(parents=True, exist_ok=True)
        p = out / f"{src.parent.name}.tif"
        with rasterio.open(p, "w", **prof) as dst:
            dst.write(m.astype(prof["dtype"]), 1)
            dst.update_tags(**tags, dropped_gids_mapped="merge.json zero_length.merged (rf-lxa.13)")
        res.append(p)
        n += 1
    log(f"local catchments: {n} of {len(paths)} tiles hold gids the merge dropped ({len(gmap)}): mapped -> {out}")
    return res


def export_gis(log=print) -> Path:
    """``<root>/gis/``: GeoPackage (segments >= 1 km2, runs, region filters) and VRT mosaics of the 1 m rebuild's
    tiles; the truncation mask is painted from the reaches' ``truncated`` (``truncation_rasters``)."""
    from .national import is_1m, region_filters

    if not is_1m():
        raise SystemExit(f"nz export: {nz_dir()} holds no network.parquet (the 1 m rebuild's merge); the 8 m scan's "
                         "export was retired in rf-ek5")
    out = nz_dir() / "gis"
    out.mkdir(exist_ok=True)
    gpkg = out / "river_finder_nz.gpkg"
    gpkg.unlink(missing_ok=True)
    region_filters().to_file(gpkg, layer="guide_regions", driver="GPKG")
    runs = []
    for d in sorted((nz_dir() / "regions").glob("*/")):
        if (d / "segments_scored.gpkg").exists():
            g = gpd.read_file(d / "segments_scored.gpkg")
            g = g[g["area_km2"] >= 1.0]
            g.to_file(gpkg, layer="reach_segments", driver="GPKG", mode="a" if gpkg.exists() else "w")
        if (d / "runs.geojson").exists():
            runs.append(gpd.read_file(d / "runs.geojson").to_crs(EPSG))
    if runs:
        pd.concat(runs, ignore_index=True).pipe(gpd.GeoDataFrame, crs=CRS).to_file(gpkg, layer="runs",
                                                                                          driver="GPKG")
    root = nz_dir() / "tiles"
    for name, typ, nodata, rs in (("area_code", "Byte", 0, "nearest"), ("hillshade_24m", "Byte", 0, "average"),
                                  ("truncated_core", "Byte", 255, "nearest"),
                                  ("local_catchment_core", "Int64", -1, "nearest")):
        if name == "truncated_core":
            paths = truncation_rasters(out / "truncated", log=log)
        elif name == "local_catchment_core":
            paths = local_catchment_rasters(out / "local_catchment", log=log)
        else:
            paths = sorted(root.glob(f"*/{name}.tif"))
        if paths:
            _vrt(paths, out / f"{name}.vrt", typ, nodata, rs)
    (out / "area_code.qml").write_text(_area_code_qml())
    res = "10 m (from the 2 m routing of the 1 m LiDAR rebuild)"
    (out / "README.txt").write_text(
        f"river-finder national GIS export. {country.crs_name()} ({CRS}). Open the .vrt files in QGIS; they\n"
        "read the per-tile GeoTIFFs in ../tiles/ (keep the folder layout).\n\n"
        f"area_code.vrt        {res} catchment area as a code: 0 sea, 2..255 = log10(km2) from 2e-5 to 30 000 km2\n"
        f"                     (area = 10 ** ({CODE_LOG_MIN:.4f} + (code - 2) * {CODE_STEP:.6f}));\n"
        "                     styled by area_code.qml\n"
        "hillshade_24m.vrt    hillshade\n"
        "truncated_core.vrt   1 = catchment reaches a tile edge without a REC2 inflow\n"
        "local_catchment_core.vrt  global id (gid) of the reach segment each cell first drains into (1 m: the\n"
        "                     tiles that held a reach the merge dropped are read from local_catchment/)\n"
        "river_finder_nz.gpkg layers: guide_regions, reach_segments (>= 1 km2, all features and\n"
        "                     scores, gid / region), runs (default run-finder settings)\n"
        "../candidates.csv    candidate runs not on known rivers, all regions\n")
    log(f"GIS export -> {out}")
    return out
