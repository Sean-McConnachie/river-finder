"""The country profile (rf-hyg.13): working CRS, vertical datum, national WGS84 boxes, sea / tidal heights and the
words of river names (``[names]``, read by ``names.py``).

river-finder was built for New Zealand. The values it used to hard-code for it are in ``config/country.toml``;
``$RIVER_FINDER_COUNTRY`` points at another profile file for one process (relative to the repository root or
absolute), as ``$RIVER_FINDER_NZ`` does for the national data root (``national.root_setting``). The file is read
once per path. Modules that take the working CRS as a module constant (``CRS = country.crs()``) read it at import,
so set ``$RIVER_FINDER_COUNTRY`` before the process starts.

Adapters of New Zealand sources (LINZ, NIWA, GNS, Stats NZ, the nz-elevation bucket) keep their source's own CRS as
a constant (``NZTM``) and call :func:`require_crs` where their data meet working-CRS data, so a profile with another
working CRS fails there with :class:`CountryError` instead of mixing the two. :func:`require_nz` guards code that is
New Zealand-only for other reasons.
"""

from __future__ import annotations

import functools
import os
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]   # as regions.REPO_ROOT (regions imports this module)
COUNTRY_ENV = "RIVER_FINDER_COUNTRY"              # another profile file for one process
CONFIG = REPO_ROOT / "config" / "country.toml"    # the New Zealand profile
SEA_KEYS = ("max_z", "tidal_max_m")
NAME_KEYS = ("kind", "side", "qualifier", "branch")   # [names] word lists (names.py); [names.aliases] is optional


class CountryError(RuntimeError):
    """A profile that is missing or incomplete, or New Zealand-only code run under another country's profile."""


def profile_path() -> Path:
    """The profile file: ``$RIVER_FINDER_COUNTRY`` if set, else ``config/country.toml``."""
    env = os.environ.get(COUNTRY_ENV)
    if env:
        p = Path(env)
        return p if p.is_absolute() else REPO_ROOT / p
    return CONFIG


def epsg_code(crs: str | int) -> int:
    """The EPSG code of ``"EPSG:<code>"`` (any case) or of an int."""
    if isinstance(crs, int):
        return crs
    auth, _, code = str(crs).partition(":")
    if auth.strip().upper() != "EPSG" or not code.strip().isdigit():
        raise CountryError(f"not an EPSG CRS: {crs!r} (write it as \"EPSG:<code>\")")
    return int(code)


@functools.cache
def load(path: str) -> dict:
    """The profile file at ``path`` (a str: the cache key), checked; read once per path."""
    p = Path(path)
    if not p.exists():
        raise CountryError(f"country profile {p} not found (${COUNTRY_ENV} or config/country.toml)")
    with open(p, "rb") as fh:
        d = tomllib.load(fh)
    c, sea, names = d.get("country"), d.get("sea"), d.get("names")
    if not isinstance(c, dict) or not isinstance(sea, dict) or not isinstance(names, dict):
        raise CountryError(f"country profile {p}: needs a [country], a [sea] and a [names] table")
    missing = [k for k in ("id", "name", "crs", "crs_name", "vertical_datum", "bbox_wgs84") if k not in c]
    missing += [f"sea.{k}" for k in SEA_KEYS if k not in sea]
    missing += [f"names.{k}" for k in NAME_KEYS if k not in names]
    if missing:
        raise CountryError(f"country profile {p}: missing {', '.join(missing)}")
    for k in NAME_KEYS:
        if not (isinstance(names[k], list) and all(isinstance(w, str) for w in names[k])):
            raise CountryError(f"country profile {p}: names.{k} must be a list of words, got {names[k]!r}")
    aliases = names.get("aliases", {})
    if not (isinstance(aliases, dict) and all(isinstance(v, str) for v in aliases.values())):
        raise CountryError(f"country profile {p}: [names.aliases] must map names to names, got {aliases!r}")
    epsg_code(c["crs"])
    boxes = c["bbox_wgs84"]
    if not isinstance(boxes, dict) or not boxes:
        raise CountryError(f"country profile {p}: [country.bbox_wgs84] needs at least one named box")
    for k, b in boxes.items():
        if not (isinstance(b, list) and len(b) == 4 and b[0] < b[2] and b[1] < b[3]):
            raise CountryError(f"country profile {p}: bbox_wgs84.{k} must be [lon0, lat0, lon1, lat1], got {b!r}")
    return d


def profile() -> dict:
    """The whole profile (``[country]``, ``[sea]``, ``[names]``) as read from :func:`profile_path`."""
    return load(str(profile_path()))


def _c(key: str):
    return profile()["country"][key]


def country_id() -> str:
    """Short id of the profile's country (``"nz"``)."""
    return str(_c("id"))


def name() -> str:
    return str(_c("name"))


def is_nz() -> bool:
    return country_id() == "nz"


def crs() -> str:
    """The working CRS (``"EPSG:2193"``): rasters, reach lines and table coordinates are in it."""
    return str(_c("crs"))


def epsg() -> int:
    """EPSG code of the working CRS (2193)."""
    return epsg_code(crs())


def crs_name() -> str:
    """Short name of the working CRS (``"NZTM2000"``)."""
    return str(_c("crs_name"))


def vertical_datum() -> str:
    """Datum of every height (``"NZVD2016"``)."""
    return str(_c("vertical_datum"))


def bbox_wgs84(which: str = "land") -> tuple[float, float, float, float]:
    """A named national box ``(lon0, lat0, lon1, lat1)``: ``land``, ``points`` or ``broad`` (``config/country.toml``
    says what each is for)."""
    boxes = _c("bbox_wgs84")
    if which not in boxes:
        raise CountryError(f"country profile {profile_path()}: no bbox_wgs84.{which} (has {', '.join(boxes)})")
    return tuple(float(v) for v in boxes[which])


def sea(key: str) -> float:
    """A sea / tidal height (m, :func:`vertical_datum`): ``max_z`` or ``tidal_max_m``."""
    if key not in SEA_KEYS:
        raise KeyError(f"no sea threshold {key!r} (one of {', '.join(SEA_KEYS)})")
    return float(profile()["sea"][key])


def _where() -> str:
    return f"the country profile {profile_path()} ({country_id()}, working CRS {crs()})"


def require_crs(source_crs: str | int, what: str) -> None:
    """Raise :class:`CountryError` unless the working CRS is ``source_crs``, the CRS of ``what`` (a source whose
    coordinates generic code takes as working-CRS coordinates)."""
    if epsg_code(source_crs) != epsg():
        raise CountryError(f"{what} is in EPSG:{epsg_code(source_crs)}, but {_where()} differs: this New Zealand "
                           f"source cannot be mixed with it (rf-hyg.13; give the country its own adapter)")


def require_nz(what: str) -> None:
    """Raise :class:`CountryError` unless the profile is New Zealand's (``what``: the New Zealand-only step)."""
    if not is_nz():
        raise CountryError(f"{what} is New Zealand-only, but {_where()} is not New Zealand's (rf-hyg.13)")
