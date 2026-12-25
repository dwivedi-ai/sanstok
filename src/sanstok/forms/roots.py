"""The verb roots, and the choice between roots that look the same.

`hA` "leave" and `hA` "go forth" are two roots, and so are `yam`, `SAs`, `vid` ... `listings` returns them all,
the one a writer most likely means first; `resolve` picks the root that a `VerbSpec` describes.
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ..contracts import VerbSpec

TABLE = Path(__file__).with_name("roots.tsv")
COLUMNS = ["code", "upadesha", "gana", "group", "name", "alias", "object", "common", "standard", "artha", "hi", "en"]


class UnknownRoot(ValueError):
    """No root of the Dhatupatha fits the request."""


@dataclass(frozen=True)
class Root:
    code: str            # place in the Dhatupatha, "01.1137"
    upadesha: str        # accented spelling; decides the grammar
    gana: int
    group: str           # sub-class that changes the forms: GawAdi, kuwAdi ...
    name: str            # gam
    alias: str           # another spelling in use: masj for majj
    takes_object: bool   # transitive
    common: bool
    artha: str           # meaning as the Dhatupatha gives it, in Sanskrit
    hi: str
    en: str


# Same-looking roots of one class. The first listing in the Dhatupatha is not always the word people mean.
# "note 04" is docs/research_notes/How to write correct Sanskrit/04_finite_verb.md.
PREFERRED: dict[tuple[str, int], tuple[str, str]] = {
    ("hA", 3): ("03.0009", "jahAti 'leaves', not jihIte 'goes forth': note 04 §1, class 3"),
    ("yam", 1): ("01.1139", "yacCati, 7.3.77; yamati belongs to a listing made for the causative only"),
    ("SAs", 2): ("02.0070", "SAsti 'teaches, rules', not ASAste 'wishes': note 04 §1, class 2"),
    ("i", 2): ("02.0040", "eti 'goes': note 04 §1, class 2"),
    ("vid", 2): ("02.0059", "vetti 'knows': note 04 §1, class 2"),
    ("ji", 1): ("01.1096", "'conquers' takes an object; 01.0642 'thrives' does not. Same forms"),
    ("smf", 1): ("01.1082", "'remembers', causative smArayati; 01.0919 is 'longs for', smarayati"),
    ("siD", 1): ("01.0050", "gives sidDa, nizidDa (7.2.44, 7.2.15); 01.0049 gives siDita"),
    ("kzam", 4): ("04.0103", "kzAmyati, 7.3.74"),
    ("mil", 6): ("06.0165", "'meets'"),
    ("nud", 6): ("06.0002", "both voices"),
    ("SF", 9): ("09.0021", "SfRAti, 7.3.80"),
    ("SaMs", 1): ("01.0829", "SaMsati 'praises'; 01.0716 is only A-SaMsate 'hopes'"),
    ("ej", 1): ("01.0267", "ejati 'stirs'"),
    ("manT", 1): ("01.0048", "'churns', passive maTyate"),
    ("lamb", 1): ("01.0439", "'hangs down'"),
    ("sramB", 1): ("01.0861", "'trusts'"),
    ("maRq", 1): ("01.0361", "maRqati 'adorns'"),
    ("muRq", 1): ("01.0369", "muRqati 'shaves'"),
    ("kfp", 1): ("01.0866", "kalpate 'is fit'"),
    ("SuB", 1): ("01.0853", "SoBate 'shines'"),
    ("svid", 4): ("04.0085", "svidyati 'sweats', ani\\w"),
    ("puz", 4): ("04.0079", "puzyati 'thrives', 3.1.55"),
}

# With this prefix next to the root, another listing is meant.
PREFERRED_WITH_PREFIX: dict[tuple[str, int, str], tuple[str, str]] = {
    ("i", 2, "aDi"): ("02.0041", "aDIte 'studies': 2.4.45 and note 04 §1; 'remembers' is aDyeti, 02.0042"),
    ("SAs", 2, "A"): ("02.0012", "ASAste 'hopes, blesses'"),
    ("SaMs", 1, "A"): ("01.0716", "ASaMsate 'hopes'"),
    ("hA", 3, "ud"): ("03.0008", "ujjihIte 'rises'"),
}


# Other books put these roots in another class than the Dhatupatha does. (name, class) -> code.
LISTED_ELSEWHERE: dict[tuple[str, int], str] = {
    ("Sru", 5): "01.1092",     # SfRoti: class 1 with the stem of class 5, 3.1.74
    ("paS", 4): "01.1143",     # paSyati is the present stem of dfS, 7.3.78
    ("dfS", 4): "01.1143",
}


def _plain(upadesha: str) -> str:
    return re.sub(r"[\\^]", "", upadesha)


@lru_cache(maxsize=1)
def _rows() -> tuple[tuple[Root, bool], ...]:
    with TABLE.open(newline="") as f:
        return tuple((Root(r["code"], r["upadesha"], int(r["gana"]), r["group"], r["name"], r["alias"], r["object"] in "SD",
                           r["common"] == "1", r["artha"], r["hi"], r["en"]), r["standard"] == "1")
                     for r in csv.DictReader(f, delimiter="\t"))


@lru_cache(maxsize=1)
def _index() -> dict[str, list[Root]]:
    out: dict[str, list[Root]] = defaultdict(list)
    rows = sorted(_rows(), key=lambda x: (not x[0].common, not x[1]))
    for root, _ in rows:
        for name in dict.fromkeys((root.name, root.alias or root.name)):
            out[name].append(root)
    for (name, _), (code, _why) in PREFERRED.items():
        out[name].sort(key=lambda r: r.code != code)
    return dict(out)


@lru_cache(maxsize=1)
def _by_upadesha() -> dict[tuple[str, int], list[Root]]:
    out: dict[tuple[str, int], list[Root]] = defaultdict(list)
    for root, _ in _rows():
        for key in dict.fromkeys((root.upadesha, _plain(root.upadesha))):
            out[key, root.gana].append(root)
    return dict(out)


@lru_cache(maxsize=1)
def _by_code() -> dict[str, Root]:
    return {root.code: root for root, _ in _rows()}


def _spellings(name: str) -> list[str]:
    """The root as other books spell it: gA for gE, hvA for hve, tf for tF, pracC for praC, kxp for kfp."""
    out = [name]
    if name.endswith("A"):
        out += [name[:-1] + v for v in "Eeo"]
    if name.endswith("f"):
        out.append(name[:-1] + "F")
    out += [name.replace("cC", "C"), name.replace("x", "f"), re.sub(r"M(?=[SszzhH])", "n", name),
            re.sub(r"[nm](?=[Szsh])", "M", name)]
    if name[0] == "R":
        out.append("n" + name[1:])
    if name[0] == "z":
        out.append("s" + name[1:])
    return list(dict.fromkeys(out))


def listings(name: str, gana: int | None = None) -> list[Root]:
    """All roots spelled so, the likeliest first. Accepts the usual variant spellings."""
    for spelling in _spellings(name):
        found = [r for r in _index().get(spelling, []) if gana is None or r.gana == gana]
        if found:
            return found
    return []


@lru_cache(maxsize=16384)
def _resolve(name: str, gana: int, upadesha: str, prefix: str, padas: tuple[str, ...]) -> Root:
    if upadesha:
        exact = _by_upadesha().get((upadesha, gana)) or _by_upadesha().get((_plain(upadesha), gana))
        if exact:                             # SAsu~ is also the plain spelling of another root, SAsu~\: the exact one first
            exact = sorted(exact, key=lambda r: r.upadesha != upadesha)
            return next((r for r in exact if r.name in _spellings(name)), exact[0])
    found = listings(name, gana)
    if (name, gana) in LISTED_ELSEWHERE:
        found = [_by_code()[LISTED_ELSEWHERE[name, gana]]]
    if not found and gana == 4 and name[-1] in "AEe":
        # gAyati, DyAyati: Western books list these as gA, DyA, class 4.
        found = [r for v in "Eeo" for r in listings(name[:-1] + v, 1)]
    if not found:
        raise UnknownRoot(f"no root {name!r} in class {gana}")
    special = PREFERRED_WITH_PREFIX.get((found[0].name, gana, prefix))
    if special:
        found = sorted(found, key=lambda r: r.code != special[0])
    if padas and len(found) > 1:
        from .voice import own_padas
        fits = [r for r in found if set(padas) <= set(own_padas(r))]
        found = fits or found
    return found[0]


def resolve(spec: VerbSpec) -> Root:
    return _resolve(spec.root, spec.gana, spec.upadesha, spec.prefixes[-1] if spec.prefixes else "", tuple(spec.padas))
