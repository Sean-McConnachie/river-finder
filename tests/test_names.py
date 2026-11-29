"""River-name folding and normalisation (rf-hyg.13 step 2): Unicode names fold to the same key, the NZ word lists
equal the lists ``models.py`` used to hard-code, ASCII names normalise as before, and German and Czech profiles drop
their own kind and fork words."""

import re

import pytest

from river_finder import country
from river_finder import names as N
from river_finder.models import norm_river, river_side, same_side
from river_finder.research import _norm, guide_region

PROFILE = """
[country]
id = "{id}"
name = "{id}"
crs = "EPSG:{epsg}"
crs_name = "x"
vertical_datum = "x"

[country.bbox_wgs84]
land = [5.0, 47.0, 19.0, 55.0]

[sea]
max_z = 3.0
tidal_max_m = 0.5
"""
GERMAN = """
[names]
kind = ["fluss", "bach", "ache", "achen", "graben"]
side = ["weiße", "weißer", "weißes", "schwarze", "schwarzer", "schwarzes", "rote", "roter", "rotes", "große",
        "großer", "großes", "kleine", "kleiner", "kleines", "obere", "oberer", "untere", "unterer"]
qualifier = []
branch = []
"""
CZECH = """
[names]
kind = ["řeka", "říčka", "potok", "potůček", "strouha"]
side = ["divoká", "divoký", "divoké", "tichá", "tichý", "tiché", "teplá", "teplý", "teplé", "studená", "studený",
        "studené", "bílá", "bílý", "bílé", "černá", "černý", "černé", "velká", "velký", "velké", "malá", "malý", "malé"]
qualifier = ["horní", "dolní"]
branch = []
"""


@pytest.fixture
def nz(monkeypatch):
    monkeypatch.delenv(country.COUNTRY_ENV, raising=False)


def _profile(monkeypatch, tmp_path, cid, epsg, names):
    p = tmp_path / f"{cid}.toml"
    p.write_text(PROFILE.format(id=cid, epsg=epsg) + names)
    monkeypatch.setenv(country.COUNTRY_ENV, str(p))


@pytest.fixture
def germany(monkeypatch, tmp_path):
    _profile(monkeypatch, tmp_path, "de", 25832, GERMAN)


@pytest.fixture
def czechia(monkeypatch, tmp_path):
    _profile(monkeypatch, tmp_path, "cz", 5514, CZECH)


# models.norm_river / river_side / the section-title fork rule before rf-hyg.13 (ASCII and macrons only)
_KIND = r"river|stream|creek|burn|r|str|ck|awa|the"
_SIDE = ("north", "south", "east", "west", "left", "right", "middle")
_ALIASES = {"manganui a te ao": "manganui o te ao", "routeburn": "route", "tauwharenikau": "tauherenikau",
            "hangatuha": "stony"}


def _old_plain(name):
    s = str(name or "").lower()
    for a, b in zip("āēīōū", "aeiou", strict=True):
        s = s.replace(a, b)
    return s


def _old_norm(name):
    s = re.sub(r"[^a-z ]", " ", re.sub(r"\([^)]*\)", " ", _old_plain(name)))
    out = re.sub(rf"\b({_KIND}|branch|true|upper|lower|{'|'.join(_SIDE)})\b", " ", s)
    if not out.strip():
        kept = re.sub(rf"\b({_KIND})\b", " ", s)
        out = kept if kept.strip() else s
    out = re.sub(r"\s+", " ", out).strip()
    return _ALIASES.get(out, out)


def _old_side(name):
    return " ".join(sorted({w for w in re.sub(r"[^a-z ]", " ", _old_plain(name)).split() if w in _SIDE}))


def _old_title(title):
    m = re.search(rf"\b({'|'.join(_SIDE)})\s+(?:branch|fork)\b", _old_plain(title))
    return m.group(1) if m else ""


NZ_NAMES = ["Kaituna River", "Kaitūna R.", "Ōhau River", "Ōtaki River", "Whanganui River",
            "Matukituki River East Branch", "Matukituki River (West)", "North Branch Temple Stream",
            "Temple Stream South Branch", "Branch River",
            "Burn Creek", "North River", "Route Burn", "Routeburn River", "Manganui-o-te-ao River", "Manganui-a-te-ao",
            "Hangatuha (Stony River)", "O'Leary Creek", "St. Clair Stream", "Stream 2", "the Awa", "True Left Branch",
            "Upper Kaituna", "North East Gorge Stream", "Avon River/Ōtakaro", "Hāpuku River", "Mōtū River", "",
            None, "  Wairoa   River ", "Grey River/Māwheranui", "Te Awa-a-Tāne", "ĀWAKINO RIVER",
            "Westland Creek", "West Branch Waikaia", "North Branch (Johnson Hut to Forks)", "north-branch x"]


def test_fold():
    assert N.plain("Ōtaki River") == "otaki river" and N.plain("O\u0304hau") == "ohau"   # composed or not
    assert N.fold("Úpa") == "upa" and N.fold("Große Mühl") == "grosse muhl"
    assert N.fold("Weiße Elster") == "weisse elster"
    assert N.fold("Łaba, Ærø, Œuvre, Øresund, STRAẞE") == "laba aero oeuvre oresund strasse"
    assert N.fold("Kaitūna R.") == "kaituna r" and N.fold("Manganui-o-te-ao", keep="-") == "manganui-o-te-ao"
    assert N.fold("Bílá Opava 2") == "bila opava"   # digits go, as before
    assert N.slug("Hawke's Bay", drop="'") == "hawkes-bay" and N.slug("Baden-Württemberg") == "baden-wurttemberg"
    assert N.slug("Ústecký kraj", sep="_") == "ustecky_kraj" and N.slug("ōtorohanga-2021-0.1m", keep=".") == \
        "otorohanga-2021-0.1m"


def test_nz_word_lists_equal_the_old_lists(nz):
    w = N.words()
    assert w.kind == set(_KIND.split("|")) and w.side == set(_SIDE)
    assert w.qualifier == {"branch", "true", "upper", "lower"} and w.branch == {"branch", "fork"}
    assert w.aliases == _ALIASES


def test_nz_names_normalise_as_before(nz):
    for name in NZ_NAMES:
        assert norm_river(name) == _old_norm(name), name
        assert river_side(name) == _old_side(name), name
        assert N.title_side(name) == _old_title(name), name
    assert norm_river("Ōhau River") == norm_river("Ohau Stream") == norm_river("O\u0304hau River") == "ohau"
    # letters the old normaliser dropped (it kept only a-z and the five macron vowels)
    assert _old_norm("Úpa") == "pa" and norm_river("Úpa") == "upa"
    assert _old_norm("Große Mühl") == "gro e m hl" and norm_river("Große Mühl") == "grosse muhl"
    assert norm_river("Weiße Elster") == "weisse elster" and river_side("Weiße Elster") == ""   # NZ words only


def test_region_names(nz):
    assert _norm("Manawatū-Whanganui") == "manawatu-whanganui" and _norm("Hawke’s Bay") == "hawke s bay"
    assert guide_region("Manawatū-Whanganui") == "Manawatu" and guide_region("Upper Waikato") == "Waikato"


def test_german_names(germany):
    assert country.country_id() == "de"
    assert norm_river("Weiße Elster") == norm_river("Weisse Elster") == "elster"
    assert river_side("Weiße Elster") == "weisse" and river_side("Schwarze Elster") == "schwarze"
    assert not same_side("weisse", [river_side("Schwarze Elster")])[0]   # another river, not this one's fork
    assert norm_river("Große Mühl") == "muhl" and river_side("Große Mühl") == "grosse"
    assert norm_river("Weißer Regen") == "regen" and river_side("Weißer Regen") == "weisser"
    assert norm_river("Berchtesgadener Ache") == "berchtesgadener" and norm_river("Weißbach") == "weissbach"
    assert norm_river("Obere Argen") == "argen" and river_side("Untere Argen") == "untere"
    assert norm_river("Kaituna River") == "kaituna river"    # no NZ words or aliases in this profile
    assert norm_river("Routeburn") == "routeburn"
    assert N.title_side("Weißer Regen Arm") == ""            # no branch words


def test_czech_names(czechia):
    assert norm_river("Úpa") == "upa" and norm_river("Velká Úpa") == norm_river("Malá Úpa") == "upa"
    assert river_side("Velká Úpa") == "velka" and river_side("Malá Úpa") == "mala"
    assert norm_river("Divoká Orlice") == "orlice" and river_side("Tichá Orlice") == "ticha"
    assert norm_river("Teplá Vltava") == norm_river("Studená Vltava") == "vltava"
    assert norm_river("řeka Jizera") == "jizera" and norm_river("Horní Vltava") == "vltava"
    assert norm_river("Černý potok") == "cerny"              # nothing but such words: the fork word stays


def test_bad_word_lists(monkeypatch, tmp_path):
    _profile(monkeypatch, tmp_path, "de", 25832, GERMAN.replace('kind = ["fluss"', 'kind = ["kleine bach", "fluss"'))
    with pytest.raises(country.CountryError, match="single words"):
        norm_river("Isar")
