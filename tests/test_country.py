"""Country profile (rf-hyg.13): the NZ defaults equal the constants they replace, ``$RIVER_FINDER_COUNTRY`` points
at another profile, and New Zealand adapters refuse a profile with another working CRS."""

import math

import pytest

from river_finder import country

GERMANY = """
[country]
id = "de"
name = "Germany (Bavaria pilot)"
crs = "EPSG:25832"
crs_name = "ETRS89 / UTM 32N"
vertical_datum = "DHHN2016"

[country.bbox_wgs84]
land = [5.8, 47.2, 15.1, 55.1]
points = [5.0, 47.0, 16.0, 55.5]
broad = [5.0, 46.0, 16.0, 56.0]

[sea]
max_z = 3.0
tidal_max_m = 0.5

[names]
kind = ["fluss", "bach", "ache", "achen", "graben"]
side = ["weiße", "weißer", "schwarze", "schwarzer", "große", "großer", "kleine", "kleiner", "obere", "untere"]
qualifier = []
branch = []
"""


@pytest.fixture
def nz(monkeypatch):
    monkeypatch.delenv(country.COUNTRY_ENV, raising=False)


@pytest.fixture
def germany(monkeypatch, tmp_path):
    p = tmp_path / "de.toml"
    p.write_text(GERMANY)
    monkeypatch.setenv(country.COUNTRY_ENV, str(p))
    return p


def test_defaults_equal_the_old_constants(nz):
    assert country.profile_path() == country.CONFIG
    assert country.country_id() == "nz" and country.is_nz()
    assert country.crs() == "EPSG:2193" and country.epsg() == 2193
    assert country.crs_name() == "NZTM2000" and country.vertical_datum() == "NZVD2016"
    assert country.bbox_wgs84() == country.bbox_wgs84("land") == (166.0, -47.6, 179.0, -34.0)
    assert country.bbox_wgs84("points") == (165.0, -53.0, 185.0, -29.0)
    assert country.bbox_wgs84("broad") == (160.0, -56.0, 190.0, -28.0)
    assert country.sea("max_z") == 10.0 and country.sea("tidal_max_m") == 1.0
    assert all(type(country.sea(k)) is float for k in country.SEA_KEYS)
    country.require_crs("EPSG:2193", "x")
    country.require_crs(2193, "x")
    country.require_nz("x")


def test_module_constants_unchanged():
    """The constants modules read from the profile at import (tests run with the NZ profile)."""
    from river_finder import external, nz, nz1m, regions, stac

    assert (nz1m.SEA_MAX_Z, nz1m.TIDAL_MAX_M) == (10.0, 1.0)
    assert external.NZ_BBOX == (166.0, -47.6, 179.0, -34.0) and external.EPSG == 2193
    assert regions.CRS == nz.CRS == nz1m.CRS == "EPSG:2193" and nz.EPSG == 2193
    assert stac.NZTM == "EPSG:2193"


def _old_lonlat(a, b):
    """research._lonlat before rf-hyg.13."""
    def is_lat(v):
        return -53.0 <= v <= -29.0

    def is_lon(v):
        return 165.0 <= v <= 180.0 or -180.0 <= v <= -175.0

    if is_lon(a) and is_lat(b):
        return (a, b)
    if is_lat(a) and is_lon(b):
        return (b, a)
    return None


def _old_nz_lonlat(lat, lon):
    """rainfall.hilltop._nz_lonlat before rf-hyg.13."""
    if math.isfinite(lat) and math.isfinite(lon):
        lon = lon % 360.0
        if -56.0 <= lat <= -28.0 and 160.0 <= lon <= 190.0:
            return lat, lon
    return math.nan, math.nan


EDGES = [-185.0, -180.0, -179.9, -176.5, -175.0, -174.9, -56.0, -53.0, -52.9, -47.6, -41.3, -29.0, -28.9, -28.0,
         0.0, 160.0, 164.9, 165.0, 172.6, 179.9, 180.0, 185.0, 190.0, 190.1, 360.0 + 172.6, math.nan]


def test_coordinate_checks_unchanged(nz):
    from river_finder.rainfall.hilltop import _nz_lonlat
    from river_finder.research import _lonlat, parse_point

    for a in EDGES:
        for b in EDGES:
            assert _lonlat(a, b) == _old_lonlat(a, b), (a, b)
            new, old = _nz_lonlat(a, b), _old_nz_lonlat(a, b)
            assert new == old or (math.isnan(new[0]) and math.isnan(old[0])), (a, b)
    assert parse_point("37.5 S, 175.9 E") == (175.9, -37.5)
    assert parse_point([-176.5, -44.0]) == (-176.5, -44.0)   # Chatham Islands
    assert parse_point({"lat": 48.1, "lon": 11.6}) is None    # Munich: not in the NZ box


def test_override_reads_another_profile(germany):
    assert country.profile_path() == germany
    assert country.country_id() == "de" and not country.is_nz()
    assert country.crs() == "EPSG:25832" and country.epsg() == 25832
    assert country.vertical_datum() == "DHHN2016"
    assert country.bbox_wgs84("land") == (5.8, 47.2, 15.1, 55.1)
    assert country.sea("max_z") == 3.0 and country.sea("tidal_max_m") == 0.5

    from river_finder.research import _lonlat

    assert _lonlat(48.1, 11.6) == (11.6, 48.1)
    assert _lonlat(172.6, -41.3) is None


def test_relative_override_is_from_the_repo_root(monkeypatch):
    monkeypatch.setenv(country.COUNTRY_ENV, "config/country.toml")
    assert country.profile_path() == country.CONFIG
    assert country.is_nz()


def test_nz_adapters_refuse_another_working_crs(germany, tmp_path):
    """Each check runs before any request, so nothing here touches the network."""
    from river_finder import context, lidarpipe, linz, national, nz1m, rec2, stac, webdata

    with pytest.raises(country.CountryError, match="EPSG:2193.*EPSG:25832"):
        stac.mosaic("new-zealand/new-zealand-contour/dem_8m/2193", (172, -42, 173, -41), (0, 0, 8, 8), 8.0,
                    tmp_path / "x.tif", tmp_path)
    calls = [
        lambda: linz.wfs_features(linz.RIVER_NAME_LINES, (0, 0, 1, 1)),
        lambda: national.fetch_layer(national.REC2, national.REC2_FIELDS),
        lambda: national.region_filters(tmp_path),
        lambda: context.fetch_geology((172, -42, 173, -41), tmp_path),
        lambda: context.fetch_flood((172, -42, 173, -41), tmp_path),
        lambda: rec2.fetch_region((172, -42, 173, -41), tmp_path),
        lambda: nz1m.fetch_dem8((0, 0, 8000, 8000), tmp_path),
        lambda: lidarpipe.mosaic_sheets((0, 0, 8000, 8000), tmp_path),
    ]
    for call in calls:
        with pytest.raises(country.CountryError, match="cannot be mixed"):
            call()
    with pytest.raises(country.CountryError, match="New Zealand-only"):
        webdata.write_aerial(tmp_path)


def test_bad_profiles_fail_loudly(monkeypatch, tmp_path):
    monkeypatch.setenv(country.COUNTRY_ENV, str(tmp_path / "missing.toml"))
    with pytest.raises(country.CountryError, match="not found"):
        country.crs()
    p = tmp_path / "nosea.toml"
    p.write_text(GERMANY.split("[sea]")[0])
    monkeypatch.setenv(country.COUNTRY_ENV, str(p))
    with pytest.raises(country.CountryError, match=r"\[sea\]"):
        country.crs()
    p.write_text(GERMANY.split("[names]")[0])
    with pytest.raises(country.CountryError, match=r"\[names\]"):
        country.crs()
    p.write_text(GERMANY.replace('branch = []', ''))
    with pytest.raises(country.CountryError, match="missing names.branch"):
        country.crs()
    p.write_text(GERMANY.replace('branch = []', 'branch = "arm"'))
    with pytest.raises(country.CountryError, match="names.branch must be a list"):
        country.crs()
    p = tmp_path / "noeps.toml"
    p.write_text(GERMANY.replace('crs = "EPSG:25832"', 'crs = "UTM32"').replace("tidal_max_m = 0.5", ""))
    monkeypatch.setenv(country.COUNTRY_ENV, str(p))
    with pytest.raises(country.CountryError, match="missing sea.tidal_max_m"):
        country.crs()
    p.write_text(GERMANY.replace('crs = "EPSG:25832"', 'crs = "UTM32"'))   # a failed read is not cached
    with pytest.raises(country.CountryError, match="not an EPSG CRS"):
        country.crs()
    monkeypatch.delenv(country.COUNTRY_ENV)
    with pytest.raises(country.CountryError, match="no bbox_wgs84.coast"):
        country.bbox_wgs84("coast")
    with pytest.raises(KeyError):
        country.sea("tide")
