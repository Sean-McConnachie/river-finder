"""Name folding and river-name normalisation for joins (rf-hyg.13 step 2).

Reach names (REC2, LINZ), guide names (``labels/``) and hydro scheme names (``config/hydro.toml``) meet by
normalised name. :func:`plain` folds a name to lowercase Latin letters without diacritics (Unicode NFKD, combining
marks stripped, then ``FOLD``: ß -> ss, æ -> ae, ø -> o, œ -> oe, ł -> l, ...), so "Ōhau" and "Ohau", "Úpa" and
"Upa", "Große Mühl" and "Grosse Muhl" are the same name; punctuation is left alone. :func:`fold` then turns every
character that is not a letter into a space ("Manganui-o-te-ao" -> "manganui o te ao"); :func:`slug` makes an
ASCII id ("Hawke's Bay" -> "hawkes-bay"). Display names are never folded: only the matching keys are.

:func:`norm_river` (``models.norm_river``) then drops the words of the country profile's ``[names]`` table
(``config/country.toml``): the kind of water (``kind``: river, stream, creek, awa; Fluss, Bach; řeka, potok), the
fork words (``side``: north, south, left; Weiße, Große; Divoká, Teplá), which :func:`river_side` keeps, and other
qualifiers (``qualifier``: branch, upper, lower). ``[names.aliases]`` maps guide spellings to the reference
network's. The word lists are read once per profile path; their words are folded as names are, so a profile writes
them with their diacritics ("Weiße", "řeka").
"""

from __future__ import annotations

import functools
import re
import unicodedata
from dataclasses import dataclass

from . import country

# Latin letters that NFKD does not decompose, and their ASCII spelling (lowercase and capital)
FOLD = {"ß": "ss", "ẞ": "ss", "æ": "ae", "Æ": "ae", "ø": "o", "Ø": "o", "œ": "oe", "Œ": "oe", "ł": "l", "Ł": "l",
        "đ": "d", "Đ": "d", "ð": "d", "Ð": "d", "þ": "th", "Þ": "th", "ı": "i", "ħ": "h", "Ħ": "h", "ŧ": "t",
        "Ŧ": "t"}
_FOLD_TABLE = str.maketrans(FOLD)
_LETTER = ("Ll", "Lu", "Lt", "Lo")   # not Lm (modifier letters such as the ʻokina): those are punctuation here


def plain(text) -> str:
    """``text`` lowercased, with diacritics stripped (NFKD, combining marks dropped) and ``FOLD`` applied:
    'Ōtaki' -> 'otaki', 'Große Mühl' -> 'grosse muhl', 'Úpa' -> 'upa'. Punctuation and digits are kept.
    ASCII text only changes case."""
    s = str(text)
    if s.isascii():
        return s.lower()
    s = unicodedata.normalize("NFKD", s.translate(_FOLD_TABLE))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower().translate(_FOLD_TABLE)


def fold(text, keep: str = "") -> str:
    """:func:`plain`, then every character that is not a letter (or in ``keep``) becomes a space and spaces are
    collapsed: 'Kaitūna R.' -> 'kaituna r', 'Weiße Elster' -> 'weisse elster'. Digits go too, as in the
    ASCII-only normaliser this replaces. Letters of other scripts are kept (lowercased)."""
    s = plain(text)
    if s.isascii():
        out = re.sub(rf"[^a-z{re.escape(keep)}]", " ", s)
    else:
        out = "".join(ch if ch in keep or unicodedata.category(ch) in _LETTER else " " for ch in s)
    return " ".join(out.split())


def slug(text, sep: str = "-", keep: str = "", drop: str = "") -> str:
    """An ASCII id: :func:`plain`, the characters of ``drop`` removed, every run of characters other than
    ``a-z0-9`` (and ``keep``) -> ``sep``, stripped of ``sep`` at the ends. ``slug("Hawke's Bay", drop="'")`` ->
    'hawkes-bay', ``slug("Baden-Württemberg")`` -> 'baden-wurttemberg'. ASCII text slugs as before rf-hyg.13."""
    s = plain(text)
    for ch in drop:
        s = s.replace(ch, "")
    return re.sub(rf"[^a-z0-9{re.escape(keep)}]+", sep, s).strip(sep)


@dataclass(frozen=True)
class Words:
    """The profile's ``[names]`` table, folded (:func:`fold`)."""
    kind: frozenset
    side: frozenset
    qualifier: frozenset
    branch: frozenset
    aliases: dict
    title: re.Pattern | None   # a side word followed by a branch word, in a section title (:func:`title_side`)

    @property
    def dropped(self) -> frozenset:
        return self.kind | self.side | self.qualifier


@functools.cache
def _words(path: str) -> Words:
    t = country.load(path)["names"]
    sets = {k: frozenset(fold(w) for w in t[k] if fold(w)) for k in country.NAME_KEYS}
    for k, ws in sets.items():
        bad = [w for w in ws if " " in w]
        if bad:
            raise country.CountryError(f"country profile {path}: names.{k} must be single words, got {bad}")
    aliases = {fold(a): fold(b) for a, b in (t.get("aliases") or {}).items()}
    title = None
    if sets["side"] and sets["branch"]:
        alt = lambda ws: "|".join(re.escape(w) for w in sorted(ws, key=lambda w: (-len(w), w)))  # noqa: E731
        title = re.compile(rf"\b({alt(sets['side'])})\s+(?:{alt(sets['branch'])})\b")
    return Words(**sets, aliases=aliases, title=title)


def words() -> Words:
    """The word lists of the current country profile (``country.profile_path``), folded."""
    return _words(str(country.profile_path()))


def norm_river(name) -> str:
    """'Kaituna River' / 'kaituna' / 'Kaitūna R.' -> 'kaituna' (for matching guide names to the reference network).
    :func:`fold` after dropping parentheses, then drops the kind of water and the fork and qualifier words of the
    profile ('Matukituki River East Branch' -> 'matukituki'; the fork is :func:`river_side`); keeps them when the
    name is nothing else ('Branch River' -> 'branch', 'Burn Creek' -> 'burn creek'). Guide spellings that the
    reference network writes differently map to its spelling (``[names.aliases]``: 'Routeburn River' -> 'route',
    as REC2's 'Route Burn')."""
    w = words()
    parts = fold(re.sub(r"\([^)]*\)", " ", plain(name or ""))).split()
    out = [p for p in parts if p not in w.dropped]
    if not out:   # nothing but such words ('Branch River', 'North Stream', 'Burn Creek')
        out = [p for p in parts if p not in w.kind] or parts
    s = " ".join(out)
    return w.aliases.get(s, s)


def river_side(name) -> str:
    """The fork words of a river name, which :func:`norm_river` drops: 'Matukituki River East Branch' and
    'Matukituki River (East)' -> 'east', 'North Branch Temple Stream' -> 'north', 'Kaituna River' -> ''."""
    side = words().side
    return " ".join(sorted({p for p in fold(name or "").split() if p in side}))


def title_side(title) -> str:
    """The fork a section title names with a side word and a branch word ('West Branch Waikaia' -> 'west',
    'North Branch (Johnson Hut to Forks)' -> 'north'), '' none."""
    pat = words().title
    m = pat.search(plain(title or "")) if pat is not None else None
    return m.group(1) if m else ""
