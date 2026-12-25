"""Forms of the words in content/glosses, made with Vidyut directly so that the check does not lean on our own engine."""

from __future__ import annotations

import json
from functools import lru_cache
from itertools import product
from typing import Any

from vidyut.kosha import Kosha
from vidyut.prakriya import (Dhatu, DhatuPada, Gana, Krt, Lakara, Linga, Pada, Pratipadika, Prayoga, Purusha, Sanadi, Vacana,
                             Vibhakti, Vyakarana)

from gloss_files import DATA, entries, fold

_V = Vyakarana(log_steps=False)
_K = Kosha(str(DATA / "vidyut/kosha"))
_GANA = [Gana.Bhvadi, Gana.Adadi, Gana.Juhotyadi, Gana.Divadi, Gana.Svadi, Gana.Tudadi, Gana.Rudhadi, Gana.Tanadi, Gana.Kryadi, Gana.Curadi]
_LINGA = {"m": Linga.Pum, "f": Linga.Stri, "n": Linga.Napumsaka}
_VACANA = [Vacana.Eka, Vacana.Dvi, Vacana.Bahu]
_PADA = {"P": DhatuPada.Parasmaipada, "A": DhatuPada.Atmanepada}
_LAKARA = [Lakara.Lat, Lakara.Lan, Lakara.Lot, Lakara.Lrt, Lakara.VidhiLin, Lakara.Lit]
_KRT = [Krt.kta, Krt.ktavatu, Krt.Satf, Krt.SAnac, Krt.tavya, Krt.anIyar, Krt.yat, Krt.Ryat]


_CVI = ("svI", "spazwI")


def _make(what: Any) -> set[str]:
    try:
        return {fold(p.text) for p in _V.derive(what)}
    except (ValueError, TypeError):
        return set()


def _dhatu(v: dict[str, Any]) -> Dhatu:
    d = Dhatu.mula(v["upadesha"], _GANA[v["gana"] - 1])
    if v.get("derived"):
        d = d.with_sanadi([{"causative": Sanadi.Ric, "desiderative": Sanadi.san}[v["derived"]]])
    prefixes = [{"A": "AN"}.get(p, p) for p in v["prefixes"] if p not in _CVI]
    return d.with_prefixes(prefixes) if prefixes else d


def _cvi(v: dict[str, Any]) -> str:
    """svI, spazwI: Vidyut knows them not as prefixes, and they stand before the form unchanged."""
    return "".join(p for p in v["prefixes"] if p in _CVI)


def _finite(v: dict[str, Any], lakara: Lakara, purusha: Purusha, vacana: Vacana, pada: str) -> set[str]:
    return _make(Pada.Tinanta(dhatu=_dhatu(v), prayoga=Prayoga.Kartari, lakara=lakara, purusha=purusha, vacana=vacana, dhatu_pada=_PADA[pada]))


def present(v: dict[str, Any]) -> set[str]:
    return {_cvi(v) + f for p in v["padas"] for f in _finite(v, Lakara.Lat, Purusha.Prathama, Vacana.Eka, p)}


def _cases(stem: Pratipadika, gender: str) -> set[str]:
    return set().union(*(_make(Pada.Subanta(stem, _LINGA[gender], c, n)) for c, n in product(Vibhakti.choices(), _VACANA)))


@lru_cache(None)
def _noun(stem: str, gender: str) -> set[str]:
    out = _cases(Pratipadika.basic(stem), gender)
    return out | _cases(Pratipadika.nyap(stem), gender) if gender == "f" and stem[-1] in "AI" else out


@lru_cache(None)
def _verb(key: str) -> set[str]:
    v = json.loads(key)
    persons = [Purusha.Prathama, Purusha.Madhyama, Purusha.Uttama]
    out = set().union(*(_finite(v, *x) for x in product(_LAKARA, persons, _VACANA, v["padas"])))
    for x in product(_LAKARA, persons, _VACANA):
        out |= _make(Pada.Tinanta(dhatu=_dhatu(v), prayoga=Prayoga.Karmani, lakara=x[0], purusha=x[1], vacana=x[2]))
    for k in (Krt.ktvA, Krt.tumun):
        out |= _make(Pratipadika.krdanta(_dhatu(v), k))
    for k, g in product(_KRT, _LINGA):
        out |= _cases(Pratipadika.krdanta(_dhatu(v), k), g)
    return out


def _final(w: str) -> str:
    return w[:-1] + "H" if w[-1] in "sr" else w                  # Svas, punar: SvaH, punaH


@lru_cache(None)
def _specs() -> tuple[set[tuple[str, str]], list[str], set[str]]:
    nouns: set[tuple[str, str]] = set()
    for e in entries():
        if n := e.get("nominal"):
            nouns |= {(n.get("feminine") or n["stem"] if g == "f" else n["stem"], g) for g in n["genders"]}
    return nouns, [json.dumps(e["verb"]) for e in entries() if "verb" in e], {_final(fold(e["lemma"])) for e in entries() if e["pos"] == "ind"}


def _in_kosha(w: str) -> bool:
    ends = {"H": ("s", "r"), "t": ("d",)}.get(w[-1], ())
    return bool(_K.get(w)) or any(_K.get(w[:-1] + e) for e in ends)


@lru_cache(None)
def known(word: str) -> bool:
    """`eka` is declined like a pronoun, which Vidyut does not do for the locative."""
    nouns, verbs, small = _specs()
    if word in small or word == "ekasmin" or _in_kosha(word):
        return True
    if any(word in _noun(s, g) for s, g in nouns if s[:2] == word[:2]):
        return True
    return any(word in _verb(v) for v in verbs)
