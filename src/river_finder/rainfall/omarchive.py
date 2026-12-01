"""Open-Meteo's ECMWF IFS time-series archive (rf-t26.22): the third reader of ``rain scale``'s cell store.

What it reads
-------------
``s3://openmeteo/data/ecmwf_ifs/precipitation/chunk_<n>.om`` (CC-BY 4.0, the bucket of the
``openmeteo-s3`` reader, ``[ecmwf] openmeteo_url``): Open-Meteo's ``ecmwf_ifs`` ``precipitation``
(the rain of the preceding hour, mm) on the native O1280 grid, kept as one hourly series per grid
point. Each file holds ``chunk_time_length`` (504) hours of every point, shape ``(1, 6 599 680, 504)``,
compressed in chunks of 6 points x 504 hours (~860 MB per file). The value at index ``i`` of chunk
``n`` is the rain of the hour ending ``504 n + i`` hours after the epoch (the store's hour index).
``data/ecmwf_ifs/static/meta.json`` gives the chunk length, the time step (3600 s), the grid
(``crs_wkt``: O1280) and the newest run written (``last_run_initialisation_time``); all are checked.
Files run without a gap from chunk 921 (2022-12-15) to the newest run's forecast; 2017-2022 is in
yearly files, which this reader does not read (an hour there stays missing).

Each new run overwrites the hours it forecasts, so a past hour holds the newest run's value: leads
1-6 of the run before it, which is the observed proxy's rule (:func:`.ecmwf.obs_plan`, with
``[ecmwf] obs_leads`` from 1). Checked with this reader on 2026-12-01 against the live cell store:
its 36,855 ``openmeteo-s3`` cell-hours exactly (max difference 0.000 mm), archive / GRIB 0.9964 on
its 99,225 ``ecmwf-s3`` cell-hours (``docs/rainfall-scaling.md``, "The archive reader"). An hour after the newest
run's lead 6 (``last_run_initialisation_time + 6 h``) is a forecast that a later run will
overwrite: :meth:`ArchiveReader.settled_until` is the newest hour this reader gives.

How it is read
--------------
Only the O1280 points that the bilinear stencils of the requested 0.1° cells need
(:meth:`.ecmwf.OctahedralGrid.bilinear`, the matrix ``openmeteo-s3`` uses; 522 points for the 189
gauge cells), chunk file by chunk file. Sorted points at most ``gap`` (24) points apart are read
as one run of points, all 504 hours (a compressed chunk holds them all anyway), through
:class:`.fetch.RangeFile`: ~14 MB in ~64 range requests and ~28 s per file for the gauge cells, ~16 MB of
memory (the bytes read and 2 MB of values). A chunk file that does not exist leaves its hours missing.

How the cell store records it
-----------------------------
The archive is one series, not a set of runs: its values go into the store with ``src`` = its
reader code, ``run_hour = -1`` and ``lead = -1`` (the store's "not known"). :func:`.scaling.fill_ecmwf`
first fills from the run-based readers (``openmeteo-s3``, ``ecmwf-s3``) by the observed proxy's
rule, then lets the archive fill only the cell-hours that are still empty and not after
:meth:`ArchiveReader.settled_until`. The archive never replaces a value; a run-based reader that
has an hour later replaces the archive's value (its ``run_hour`` -1 is older than any run), checked
for the hours within ``scaling.SERIES_RECHECK_H`` (48 h) of the fill's last hour only.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from datetime import UTC, datetime

import numpy as np
import scipy.sparse as sp

from .ecmwf import RUN_EVERY, OctahedralGrid
from .fetch import Bucket, NotFound, RangeFile
from .grid import GridSpec, floor_hour, hour_index, hour_time

ARCHIVE_READERS = ("openmeteo-archive",)   # readers of [scaling.ecmwf] that give a series, not runs
ARCHIVE_PREFIX = "data/ecmwf_ifs/"
VARIABLE = "precipitation"
CHUNK_HOURS = 504          # hours per chunk file (meta.json chunk_time_length)
FALLBACK_SETTLE_H = 24     # without meta.json: hours older than now - 24 h count as settled


def point_runs(points: np.ndarray, gap: int = 24) -> list[tuple[int, int]]:
    """Half-open runs ``[a, b)`` covering the sorted ``points``, merging points up to ``gap`` apart."""
    pts = np.asarray(points, dtype=np.int64)
    if not pts.size:
        return []
    cut = np.flatnonzero(np.diff(pts) > gap)
    starts = np.concatenate([[0], cut + 1])
    ends = np.concatenate([cut, [pts.size - 1]])
    return [(int(pts[s]), int(pts[e]) + 1) for s, e in zip(starts, ends, strict=True)]


def _label(h: int) -> str:
    return hour_time(int(h)).strftime("%Y-%m-%d %H:00Z")


class ArchiveReader:
    """Hourly mm at chosen cells of ``grid`` from Open-Meteo's ``ecmwf_ifs`` time-series archive."""

    name = "openmeteo-archive"
    series = True          # one series, not runs: :func:`.scaling.fill_ecmwf` uses it for the gaps only
    cache_write = False    # no decoded-field cache (set by make_readers for every reader)

    def __init__(self, grid: GridSpec, bucket: Bucket, ogrid: OctahedralGrid | None = None,
                 prefix: str = ARCHIVE_PREFIX, gap: int = 24, clock=None, log=None):
        self.grid, self.bucket, self.prefix, self.gap = grid, bucket, prefix, int(gap)
        self.ogrid = ogrid or OctahedralGrid(1280)
        self.i0, self.i1, self.M = self.ogrid.bilinear(grid)
        self.clock = clock or (lambda: datetime.now(UTC))
        self.log = log or (lambda m: None)
        self._meta: dict | None = None
        self.read_log: list[dict] = []   # one entry per chunk file read

    # --- what the archive says about itself --------------------------------------------------------
    def leads(self, run) -> tuple[int, ...]:
        """No runs (so :func:`.scaling.ecmwf_pick` passes it over)."""
        return ()

    def key(self, n: int) -> str:
        return f"{self.prefix}{VARIABLE}/chunk_{int(n)}.om"

    @property
    def meta(self) -> dict:
        """``static/meta.json``, checked ({} when the bucket does not have it)."""
        if self._meta is None:
            try:
                m = json.loads(self.bucket.get(f"{self.prefix}static/meta.json"))
            except NotFound:
                self.log(f"  {self.name}: no {self.prefix}static/meta.json; assuming {CHUNK_HOURS} h per chunk and "
                         f"hours up to {FALLBACK_SETTLE_H} h before now as settled")
                m = {}
            if m:
                if int(m.get("temporal_resolution_seconds", 3600)) != 3600:
                    raise ValueError(f"{self.name}: time step {m['temporal_resolution_seconds']} s, expected hourly")
                if "crs_wkt" in m and f"O{self.ogrid.n}" not in str(m["crs_wkt"]):
                    raise ValueError(f"{self.name}: archive grid is not O{self.ogrid.n}")
                if int(m.get("chunk_time_length", CHUNK_HOURS)) < 1:
                    raise ValueError(f"{self.name}: chunk_time_length {m['chunk_time_length']}")
            self._meta = m
        return self._meta

    @property
    def chunk_hours(self) -> int:
        return int(self.meta.get("chunk_time_length", CHUNK_HOURS))

    def chunk_of(self, h) -> tuple[np.ndarray, np.ndarray]:
        """(chunk number, index in the chunk) of hour(s) ``h`` (hour ending, hours since the epoch)."""
        return np.divmod(np.asarray(h, dtype=np.int64), self.chunk_hours)

    def settled_until(self) -> int:
        """The newest hour whose archive value is final: lead 6 of the newest run written
        (``last_run_initialisation_time``); without meta.json, ``FALLBACK_SETTLE_H`` before now."""
        t = self.meta.get("last_run_initialisation_time")
        if t is None:
            return hour_index(floor_hour(self.clock())) - FALLBACK_SETTLE_H
        return hour_index(floor_hour(datetime.fromtimestamp(int(t), UTC))) + RUN_EVERY

    # --- reading ---------------------------------------------------------------------------------------
    def stencil(self, cells) -> tuple[np.ndarray, sp.csr_matrix]:
        """(sorted global O1280 point indices, weights (cells, points)) of the bilinear stencils of ``cells``."""
        cells = np.asarray(cells, dtype=np.int64)
        if np.any((cells < 0) | (cells >= self.grid.size)):
            raise ValueError("cells outside the grid")
        mc = self.M[cells]
        need = np.unique(mc.indices)
        return need.astype(np.int64) + self.i0, mc[:, need].tocsr()

    def read_points(self, n: int, points: np.ndarray) -> np.ndarray | None:
        """``precipitation`` of chunk ``n`` at the sorted global ``points``: (points, chunk_hours) mm, NaN where the
        archive has no value; None when the chunk file does not exist."""
        import omfiles

        pts = np.asarray(points, dtype=np.int64)
        key = self.key(n)
        http = self.bucket.http
        b0, q0, t0 = http.stats.bytes, http.stats.requests, time.monotonic()
        try:
            f = RangeFile(self.bucket, key)
        except NotFound:
            self.log(f"  {self.name}: no {key}: hours {_label(n * self.chunk_hours)} .. "
                     f"{_label((n + 1) * self.chunk_hours - 1)} stay missing")
            self.read_log.append({"chunk": int(n), "found": False})
            return None
        r = omfiles.OmFileReader.from_fsspec(f, key)
        T = self.chunk_hours
        try:
            shape = tuple(int(s) for s in r.shape)
            if len(shape) < 2 or shape[-2:] != (self.ogrid.size, T) or int(np.prod(shape[:-2])) != 1:
                raise ValueError(f"{key}: shape {shape}, expected (1, {self.ogrid.size}, {T}) (O{self.ogrid.n}, "
                                 f"{T} h)")
            lead = (0,) * (len(shape) - 2)
            out = np.full((pts.size, T), np.nan, np.float64)
            runs = point_runs(pts, self.gap)
            for a, b in runs:
                v = np.asarray(r[lead + (slice(a, b), slice(None))], dtype=np.float64).reshape(b - a, T)
                k0, k1 = np.searchsorted(pts, [a, b])
                out[k0:k1] = v[pts[k0:k1] - a]
        finally:
            r.close()
        if np.any(out < -1e-6):
            raise ValueError(f"{key}: negative precipitation")
        rec = {"chunk": int(n), "found": True, "first": _label(n * T), "last": _label((n + 1) * T - 1),
               "points": int(pts.size), "runs": len(runs), "bytes": http.stats.bytes - b0,
               "requests": http.stats.requests - q0, "seconds": round(time.monotonic() - t0, 1),
               "nan_point_hours": int(np.isnan(out).sum())}
        self.read_log.append(rec)
        self.log(f"  {self.name} {key}: {rec['points']} points in {rec['runs']} runs, {rec['bytes'] / 1e6:.1f} MB in "
                 f"{rec['requests']} requests, {rec['seconds']} s")
        return out

    def blocks(self, cells, hours) -> Iterator[tuple[np.ndarray, np.ndarray]]:
        """Per chunk file: (positions in ``hours``, mm (those hours, ``cells``) float32, NaN where missing)."""
        hours = np.asarray(hours, dtype=np.int64)
        cells = np.asarray(cells, dtype=np.int64)
        if not hours.size or not cells.size:
            return
        pts, w = self.stencil(cells)
        chunk, idx = self.chunk_of(hours)
        for n in np.unique(chunk):
            rows = np.flatnonzero(chunk == n)
            vals = self.read_points(int(n), pts)
            if vals is None:
                yield rows, np.full((rows.size, cells.size), np.nan, np.float32)
                continue
            yield rows, np.asarray((w @ vals[:, idx[rows]]).T, dtype=np.float32)

    def values(self, cells, hours) -> np.ndarray:
        """mm (``hours``, ``cells``) float32, NaN where the archive has no value."""
        hours = np.asarray(hours, dtype=np.int64)
        out = np.full((hours.size, np.size(cells)), np.nan, np.float32)
        for rows, mm in self.blocks(cells, hours):
            out[rows] = mm
        return out
