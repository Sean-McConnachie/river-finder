"""Open-Meteo time-series archive reader (rf-t26.22), without network: synthetic chunk files on a small octahedral
grid behind a fake HTTP. Chunk and hour indexing, the bilinear stencils, the meta.json checks, the reader's config
and construction, and that ``fill_ecmwf`` lets it fill only the cell-hours the run-based readers lack."""

from __future__ import annotations

import json
import urllib.error
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from river_finder.rainfall import GridSpec, hour_index, hour_time
from river_finder.rainfall import ecmwf as E
from river_finder.rainfall import omarchive as A
from river_finder.rainfall import scaling as S
from river_finder.rainfall.config import parse_config
from river_finder.rainfall.ecmwf import OctahedralGrid, Reader, floor_run
from river_finder.rainfall.fetch import Bucket, Http

WIN = GridSpec("ecmwf", lon0=170.0, lat0=-40.0, dlon=0.1, dlat=-0.1, nx=4, ny=3)
OG = OctahedralGrid(8)
OM = "https://fake-om/"
T = 24                                   # hours per chunk file in these tests (the archive: 504)
NOW = datetime(2026, 11, 22, 3, tzinfo=UTC)
NOW_H = hour_index(NOW)
LON = np.concatenate([np.arange(k) * 360.0 / k for k in OG.nlon])
LAT = np.repeat(OG.lat, OG.nlon)


def field(hours) -> np.ndarray:
    """mm at every O8 point (rows) and hour: linear in lon and lat (bilinear is exact on it), and marked by hour."""
    hours = np.asarray(hours)
    return 2.0 + 0.01 * LON[:, None] - 0.02 * LAT[:, None] + 0.1 * (hours[None, :] % 5)


def cell_value(cells, hours) -> np.ndarray:
    cells = np.asarray(cells)
    lon, lat = WIN.lons[cells % WIN.nx], WIN.lats[cells // WIN.nx]
    return 2.0 + 0.01 * lon[None, :] - 0.02 * lat[None, :] + 0.1 * (np.asarray(hours)[:, None] % 5)


class FakeHttp(Http):
    """Serves ``objects`` (full URL -> bytes) with byte ranges; records every URL asked for; URLs ending in one of
    ``fail`` always answer 503."""

    def __init__(self, objects: dict[str, bytes], fail=()):
        super().__init__(retries=0, backoff=0.0, sleep=lambda s: None)
        self.objects, self.calls, self.fail = objects, [], tuple(fail)

    def _once(self, url, headers):
        self.calls.append(url)
        if self.fail and url.endswith(self.fail):
            raise urllib.error.HTTPError(url, 503, "SlowDown", {}, None)
        if url not in self.objects:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        body, rng = self.objects[url], headers.get("Range")
        if not rng:
            return body, {}
        a, b = rng.split("=")[1].split("-")
        if a == "":
            a, b = max(0, len(body) - int(b)), len(body) - 1
        a, b = int(a), (int(b) if b else len(body) - 1)
        return body[a:b + 1], {"Content-Range": f"bytes {a}-{b}/{len(body)}"}

    def chunks(self) -> list[int]:
        return sorted({int(u.rsplit("_", 1)[1][:-3]) for u in self.calls if u.endswith(".om")})


def chunk_file(tmp_path, n: int, values=None, hours: int = T) -> bytes:
    """One archive chunk: ``precipitation`` (1, points, hours) as the root array, chunks of 6 points x hours."""
    import omfiles

    v = field(n * hours + np.arange(hours)) if values is None else values
    p = tmp_path / f"chunk_{n}_{hours}.om"
    wr = omfiles.OmFileWriter(str(p))
    a = wr.write_array(np.asarray(v, np.float32).reshape(1, OG.size, hours), chunks=[1, 6, hours],
                       scale_factor=1000.0, add_offset=0.0, compression="pfor_delta_2d", name="precipitation")
    wr.close(a)
    return p.read_bytes()


def meta(last_run: datetime, chunk=T, crs_n=8, step=3600) -> bytes:
    return json.dumps({"chunk_time_length": chunk, "temporal_resolution_seconds": step,
                       "crs_wkt": f"GEOGCRS[\"Reduced Gaussian Grid\", REMARK[\"Reduced Gaussian Grid O{crs_n}\"]]",
                       "last_run_initialisation_time": int(last_run.timestamp())}).encode()


def archive(tmp_path, chunks, last_run=NOW - timedelta(hours=9), **kw) -> dict[str, bytes]:
    objs = {OM + "data/ecmwf_ifs/static/meta.json": meta(floor_run(last_run), **kw)}
    for n in chunks:
        objs[OM + f"data/ecmwf_ifs/precipitation/chunk_{n}.om"] = chunk_file(tmp_path, n)
    return objs


def reader(objs, fail=(), **kw) -> tuple[A.ArchiveReader, FakeHttp]:
    http = FakeHttp(objs, fail)
    return A.ArchiveReader(WIN, Bucket([OM], http), ogrid=OG, **kw), http


# --- the reader ------------------------------------------------------------------------------------
def test_point_runs_merge_nearby_points():
    assert A.point_runs(np.array([3, 4, 5, 29, 30, 100]), gap=24) == [(3, 31), (100, 101)]   # 24 apart: merged
    assert A.point_runs(np.array([3, 4, 5, 29, 30, 100]), gap=23) == [(3, 6), (29, 31), (100, 101)]
    assert A.point_runs(np.array([7])) == [(7, 8)] and A.point_runs(np.array([], np.int64)) == []


def test_chunk_and_hour_indexing_stencils_and_values(tmp_path):
    n0 = (NOW_H - 30) // T
    rd, http = reader(archive(tmp_path, [n0 - 1, n0, n0 + 1, n0 + 2]))
    assert rd.chunk_hours == T and rd.leads(NOW) == ()
    h = np.array([n0 * T - 1, n0 * T, n0 * T + 5, (n0 + 1) * T + T - 1])
    c, i = rd.chunk_of(h)
    assert c.tolist() == [n0 - 1, n0, n0, n0 + 1] and i.tolist() == [T - 1, 0, 5, T - 1]
    # stencils: points inside the bracketing rows, weights summing to 1 per cell
    cells = np.array([0, 5, 11])
    pts, w = rd.stencil(cells)
    assert np.all(np.diff(pts) > 0) and pts.min() >= rd.i0 and pts.max() < rd.i1 and w.shape == (3, pts.size)
    assert np.allclose(np.asarray(w.sum(axis=1)).ravel(), 1.0)
    with pytest.raises(ValueError, match="outside"):
        rd.stencil([WIN.size])
    # values across a chunk boundary: hour index i of chunk n is the hour ending n * T + i
    hours = np.arange(n0 * T - 3, n0 * T + 4)
    v = rd.values(cells, hours)
    assert v.shape == (hours.size, 3) and np.allclose(v, cell_value(cells, hours), atol=2e-3)
    assert http.chunks() == [n0 - 1, n0]                              # only the chunks of those hours
    assert [r["points"] for r in rd.read_log] == [pts.size, pts.size]
    # a chunk file that does not exist: its hours stay NaN
    v = rd.values(cells, np.arange((n0 + 3) * T - 2, (n0 + 3) * T + 2))
    assert np.isfinite(v[:2]).all() and np.isnan(v[2:]).all()
    assert rd.read_log[-1] == {"chunk": n0 + 3, "found": False}


def test_settled_limit_and_meta_checks(tmp_path):
    last_run = datetime(2026, 11, 21, 12, tzinfo=UTC)
    rd, _ = reader(archive(tmp_path, [], last_run=last_run))
    assert rd.settled_until() == hour_index(last_run) + 6                 # lead 6 of the newest run written
    for kw, msg in (({"crs_n": 9}, "not O8"), ({"step": 10800}, "hourly")):
        rd, _ = reader(archive(tmp_path, [], **kw))
        with pytest.raises(ValueError, match=msg):
            rd.settled_until()
    # without meta.json: 504 h per chunk (the archive's), hours up to 24 h before now settled
    rd, _ = reader({}, clock=lambda: NOW + timedelta(minutes=20))
    assert rd.chunk_hours == A.CHUNK_HOURS == 504 and rd.settled_until() == NOW_H - 24
    assert [int(x) for x in rd.chunk_of(986 * 504 + 7)] == [986, 7]


def test_bad_chunk_files_are_refused(tmp_path):
    n = NOW_H // T
    objs = archive(tmp_path, [])
    key = OM + f"data/ecmwf_ifs/precipitation/chunk_{n}.om"
    objs[key] = chunk_file(tmp_path, n, values=field(np.arange(12)), hours=12)
    with pytest.raises(ValueError, match="shape"):
        reader(objs)[0].values([0], [n * T])
    bad = field(n * T + np.arange(T))
    bad[reader(objs)[0].stencil([0])[0][0], 0] = -1.0                     # a point the cell's stencil reads
    objs[key] = chunk_file(tmp_path, n, values=bad)
    with pytest.raises(ValueError, match="negative"):
        reader(objs)[0].values(np.arange(WIN.size), [n * T])


def test_config_and_make_readers(tmp_path, monkeypatch):
    base = {"observed": {"source": "ecmwf"}, "forecast": {"source": "ecmwf"}, "paths": {"nz_data": str(tmp_path)},
            "grids": {"ecmwf": {k: getattr(WIN, k) for k in ("lon0", "lat0", "dlon", "dlat", "nx", "ny")}}}

    def cfg(readers):
        return parse_config({**base, "scaling": {"ecmwf": {"readers": readers}}})

    c = cfg(["openmeteo-s3", "ecmwf-s3", "openmeteo-archive"])
    assert c.scaling.source("ecmwf").readers == ("openmeteo-s3", "ecmwf-s3", "openmeteo-archive")
    assert cfg(["openmeteo-archive"]).scaling.source("ecmwf").readers == ("openmeteo-archive",)
    with pytest.raises(ValueError, match="comes after"):
        cfg(["openmeteo-archive", "openmeteo-s3"])
    with pytest.raises(ValueError, match="distinct names"):
        cfg(["openmeteo-s3", "om-archive"])
    with pytest.raises(ValueError, match="ecmwf.reader"):                  # not a reader of the live path
        parse_config({**base, "ecmwf": {"reader": "openmeteo-archive"}})
    for mod in (A, E):                                                       # O1280 takes a second or two
        monkeypatch.setattr(mod, "OctahedralGrid", lambda n=1280: OG)
    rds = S.make_readers(c, ["openmeteo-s3", "openmeteo-archive"], http=Http(), log=lambda m: None)
    assert [r.name for r in rds] == ["openmeteo-s3", "openmeteo-archive"]
    assert isinstance(rds[1], A.ArchiveReader) and rds[1].series and rds[1].bucket.bases == [c.ecmwf.openmeteo_url]
    assert rds[0].bucket.http is rds[1].bucket.http


# --- the cell store: the archive fills gaps only -----------------------------------------------------
class RunReader(Reader):
    """Runs every 6 h from ``first_run`` to ``last_run`` with hourly leads 1..90; ``value`` mm everywhere; records
    every run it lists."""

    def __init__(self, name, first_run, last_run, value=1.0):
        self.name = name
        super().__init__(WIN)
        self.first_run, self.last_run, self.value, self.listed = first_run, last_run, value, []

    def _list_leads(self, run):
        self.listed.append(run)
        return tuple(range(1, 91)) if self.first_run <= run <= self.last_run else ()

    def hourly(self, run, lead):
        return np.full(WIN.shape, self.value, np.float32), "fake"


def test_fill_ecmwf_archive_fills_only_the_gaps(tmp_path):
    first, last = NOW_H - 10 * 24 + 1, NOW_H
    newest = floor_run(NOW - timedelta(hours=5))
    objs = archive(tmp_path, range((first - 30) // T, (last + 30) // T + 1))
    cells = [0, 5]
    s = S.CellStore.empty("ecmwf", WIN)
    s.ensure(cells, first, last)                       # a value of another run-based reader at one cell: kept
    run = hour_index(floor_run(hour_time(first + 2)))                    # the newest run for hour first + 3
    s.mm[3, 0], s.src[3, 0], s.run_hour[3, 0], s.lead[3, 0] = 9.0, s.reader_code("ecmwf-s3"), run, first + 3 - run
    om = RunReader("openmeteo-s3", floor_run(NOW - timedelta(days=3)), newest)
    arch, http = reader(objs)
    st = S.fill_ecmwf(s, [om, arch], cells, first, last, (1, 18), log=lambda m: None)
    reach = hour_index(floor_run(NOW - timedelta(days=3))) + 1             # first hour the run reader has
    old = np.arange(first, reach)
    assert st["no_run"] == [] and st["by_reader"] == {"openmeteo-s3": last - reach + 1, "openmeteo-archive": old.size}
    assert st["series"]["openmeteo-archive"]["cell_hours"] == 2 * old.size - 1
    code_om, code_ar = s.readers.index("openmeteo-s3") + 1, s.readers.index("openmeteo-archive") + 1
    t_old, t_new = old - s.first, np.arange(reach, last + 1) - s.first
    assert np.all(s.src[t_new] == code_om) and np.all(s.mm[t_new] == 1.0) and np.all(s.lead[t_new] >= 1)
    keep = np.ones((old.size, 2), bool)
    keep[3, 0] = False
    assert np.all(s.src[t_old][keep] == code_ar) and np.all(s.run_hour[t_old][keep] == -1)
    assert np.all(s.lead[t_old][keep] == -1)
    assert np.allclose(s.mm[t_old][keep], cell_value(cells, old)[keep], atol=2e-3)
    assert (s.mm[3, 0], s.readers[s.src[3, 0] - 1]) == (9.0, "ecmwf-s3")    # never overwritten
    assert http.chunks() == list(range(first // T, (reach - 1) // T + 1))   # only the chunks of the gap
    assert s.summary()["no_lead"] == 2 * old.size - 1

    # again with fresh readers: nothing is read, and archive hours older than 48 h before the last hour are not
    # asked of the run-based readers again
    om2, (arch2, http2) = RunReader("openmeteo-s3", floor_run(NOW - timedelta(days=3)), newest), reader(objs)
    st = S.fill_ecmwf(s, [om2, arch2], cells, first, last, (1, 18), log=lambda m: None)
    assert st["written"] == st["replaced"] == 0 and http2.chunks() == []
    assert min(om2.listed) >= hour_time(last - S.SERIES_RECHECK_H - 18)


def test_archive_waits_for_settled_hours_and_gives_way_to_a_late_run(tmp_path):
    first, last = NOW_H - 4 * 24 + 1, NOW_H
    newest = floor_run(NOW - timedelta(hours=5))
    late = newest - timedelta(hours=24)                                     # the run reader lacks the last 4 runs
    settled = floor_run(NOW - timedelta(hours=12))                          # the archive has one more run
    objs = archive(tmp_path, range(first // T, last // T + 1), last_run=settled)
    cells = [0, 5, 11]
    s = S.CellStore.empty("ecmwf", WIN)
    om = RunReader("openmeteo-s3", NOW - timedelta(days=10), late)
    arch, _ = reader(objs)
    st = S.fill_ecmwf(s, [om, arch], cells, first, last, (1, 18), log=lambda m: None)
    top = hour_index(settled) + 6
    gap = np.arange(hour_index(late) + 19, top + 1)                          # no run within 18 h; archive settled
    longer = np.arange(hour_index(late) + 7, hour_index(late) + 19)          # from the late run's leads 7-18
    rep = st["series"]["openmeteo-archive"]
    assert rep["hours"] == gap.size and rep["after_settled"] == last - top
    assert st["no_run"] == [S._hour(h) for h in range(top + 1, last + 1)]     # not settled: left empty
    assert np.isnan(s.values(cells, top + 1, last)).all()
    code_ar = s.readers.index("openmeteo-archive") + 1
    assert np.all(s.src[gap - s.first][:, s.col(cells)] == code_ar)
    # the late runs arrive: they replace the archive's hours (within 48 h of the last hour) and the long leads,
    # and fill the rest
    om2 = RunReader("openmeteo-s3", NOW - timedelta(days=10), newest, value=1.5)
    st = S.fill_ecmwf(s, [om2, reader(objs)[0]], cells, first, last, (1, 18), log=lambda m: None)
    assert st["replaced"] == longer.size + gap.size and st["written"] == last - top and st["no_run"] == []
    v = s.values(cells, longer[0], last)
    assert np.all(v == 1.5) and np.all(s.lead[gap - s.first][:, s.col(cells)] >= 1)
    assert s.summary()["by_reader"].get("openmeteo-archive", 0) == 0


def test_an_unreachable_archive_leaves_the_gaps_and_says_so(tmp_path):
    first, last = NOW_H - 5 * 24 + 1, NOW_H
    objs = archive(tmp_path, range(first // T, last // T + 1))
    second = f"chunk_{first // T + 1}.om"                                # the second file answers 503 only
    s = S.CellStore.empty("ecmwf", WIN)
    om = RunReader("openmeteo-s3", floor_run(NOW - timedelta(days=2)), floor_run(NOW - timedelta(hours=5)))
    arch, _ = reader(objs, fail=(second,))
    st = S.fill_ecmwf(s, [om, arch], [0, 5], first, last, (1, 18), log=lambda m: None)
    rep = st["series"]["openmeteo-archive"]
    assert "503" in rep["error"] and rep["hours"] == T - first % T          # the first file's hours are kept
    assert st["no_run"] and st["no_run"][0] == S._hour(first + rep["hours"])
    assert np.isfinite(s.values([0, 5], first, first + rep["hours"] - 1)).all()
    with pytest.raises(ValueError, match="shape"):                          # a malformed file is not a gap
        objs[OM + f"data/ecmwf_ifs/precipitation/{second}"] = chunk_file(tmp_path, first // T + 1,
                                                                          values=field(np.arange(12)), hours=12)
        S.fill_ecmwf(s, [om, reader(objs)[0]], [0, 5], first, last, (1, 18), log=lambda m: None)
