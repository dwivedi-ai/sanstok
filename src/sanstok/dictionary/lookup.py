"""Which words could this form belong to? First the index of forms our own engine made, then Vidyut's Kosha.

This proposes and never judges: the Kosha accepts some wrong forms and lacks some right ones, so every analysis
says where it comes from.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from functools import lru_cache
from typing import Any

from .. import paths
from ..contracts import Analysis, Features, VerbSpec, sa
from ..text import normalize
from . import derived, keys, store

_KRT = {"kta": "ta", "ktavatu": "tavat", "tavya": "tavya", "tavyat": "tavya", "anIyar": "aniya", "yat": "ya_gerundive", "Ryat": "ya_gerundive",
        "kyap": "ya_gerundive", "ktvA": "tva", "lyap": "ya_absolutive", "tumun": "tum", "lyuw": "ana_noun", "ktin": "ti_noun",
        "GaY": "a_noun", "tfc": "tr", "Rvul": "aka", "Rini": "in_agent"}
_BEFORE_STOP = re.compile(r"[NYRnm](?=[kKgGcCjJwWqQtTdDpPbB])")
_INDECLINABLE = {"tva", "ya_absolutive", "tum"}
_LINGA = {"Pum": "m", "Stri": "f", "Napumsaka": "n"}
_VIBHAKTI = {"Prathama": 1, "Dvitiya": 2, "Trtiya": 3, "Caturthi": 4, "Panchami": 5, "Sasthi": 6, "Saptami": 7, "Sambodhana": 8}
_VACANA = {"Eka": 1, "Dvi": 2, "Bahu": 3}
_PURUSHA = {"Prathama": 3, "Madhyama": 2, "Uttama": 1}
_LAKARA = {"Lat": "lat", "Lan": "lan", "Lrt": "lrt", "Lot": "lot", "VidhiLin": "vidhilin", "Lit": "lit", "Lut": "lut", "Lun": "lun",
           "Lrn": "lrn", "AshirLin": "ashirlin"}
_SANADI = {"Ric": "causative", "san": "desiderative", "yaN": "intensive"}
_CASE_PRIOR = {1: 1.0, 2: 0.9, 3: 0.7, 6: 0.7, 7: 0.65, 5: 0.5, 4: 0.5, 8: 0.35}


def prior(f: Features) -> float:
    """How likely this place in the table is before we know the sentence: 0..1. Nominative before vocative, singular before dual."""
    p = 1.0
    if f.case:
        p *= _CASE_PRIOR[f.case]
    if f.number == 2:
        p *= 0.5
    if f.person and f.person != 3:
        p *= 0.8
    if f.lakara in ("lit", "lut", "lun", "lrn", "ashirlin"):
        p *= 0.6
    if f.voice and f.voice != "active":
        p *= 0.8
    return p


@lru_cache(maxsize=8192)
def _feature(stamp: Any, f: int) -> Features:
    row = store.connection().execute("SELECT body FROM feature WHERE f = ?", (f,)).fetchone()
    return Features(**json.loads(row[0]))


def feature(f: int) -> Features:
    store.connection()
    return _feature(store.stamp(), f)


def _own(word: str) -> Iterator[Analysis]:
    rows = store.connection().execute(
        "SELECT entry.id, entry.lemma, entry.pop, entry.pos, entry.body, form.f FROM form JOIN entry ON entry.n = form.n WHERE form.word = ?", (word,))
    for entry_id, lemma, pop, pos, body, f in rows.fetchall():
        features = feature(f)
        verb = json.loads(body).get("verb") if pos == "v" else None
        yield Analysis(lemma=sa(lemma), entry_id=entry_id, features=features, verb=VerbSpec(**verb) if verb else None,
                       score=round(0.5 * pop + 0.5 * prior(features), 4), source="forms")


# ---------------------------------------------------------------- Vidyut's Kosha

@lru_cache(maxsize=1)
def _kosha() -> Any:
    from vidyut.kosha import Kosha
    return Kosha(str(paths.need("vidyut/kosha")))


def _kosha_spellings(word: str) -> list[str]:
    """The Kosha stores words with final s or r and with m, never visarga or final anusvara."""
    nasal = [word, _BEFORE_STOP.sub("M", word)]                   # saNkzepa is filed under saMkzepa
    if word.endswith("H"):
        nasal = [w[:-1] + end for w in nasal for end in "sr"]
    return list(dict.fromkeys(nasal))


def _name(value: Any) -> str:
    return value.name if value is not None else ""


def _verb(d: Any) -> tuple[int, str, str, float, dict[str, Any], str] | None:
    """Our entry for a root of the Kosha. A causative without an entry of its own belongs to the plain verb."""
    dhatu = d.dhatu
    kinds = [_SANADI[n] for s in dhatu.sanadi if (n := _name(s)) in _SANADI]
    if len(kinds) > 1:
        return None
    derived = kinds[0] if kinds else ""
    prefixes = ["A" if p == "AN" else p for p in dhatu.prefixes]
    for kind in dict.fromkeys((derived, "")):
        row = store.connection().execute(
            "SELECT entry.n, id, lemma, pop, body FROM verb_key JOIN entry ON entry.n = verb_key.n WHERE key = ?",
            (store.verb_key(dhatu.aupadeshika, int(dhatu.gana) + 1, prefixes, kind),)).fetchone()
        if row:
            n, entry_id, lemma, pop, body = row
            return n, entry_id, lemma, pop if kind == derived else pop * 0.8, json.loads(body)["verb"] | {"derived": derived}, derived
    return None


def _nominal_entries(stem: str, gender: str) -> list[tuple[int, str, str, float]]:
    out = []
    for n, entry_id, lemma, pop, pos, body in store.connection().execute(
            "SELECT n, id, lemma, pop, pos, body FROM entry WHERE fold = ? AND pos NOT IN ('v', 'ind') ORDER BY pop DESC", (keys.fold(stem),)):
        nominal = json.loads(body).get("nominal")
        if lemma == stem and nominal and (not gender or gender in nominal["genders"]):
            out.append((n, entry_id, lemma, pop))
    return out


def _kosha_analyses(word: str) -> Iterator[tuple[int, float, Analysis]]:
    seen = set()
    for spelled in _kosha_spellings(word):
        for e in _kosha().get(spelled):
            for n, pop, found in _read(e):
                key = (n, found.features.model_dump_json())
                if key not in seen:
                    seen.add(key)
                    yield n, pop, found


def _read(e: Any) -> Iterator[tuple[int, float, Analysis]]:
    number = _VACANA.get(_name(e.vacana))
    if type(e).__name__.endswith("Tinanta"):
        lakara = _LAKARA.get(_name(e.lakara))
        if lakara and (hit := _verb(e.dhatu_entry)):
            voice = {"Karmani": "passive", "Bhave": "impersonal"}.get(_name(e.prayoga), "active")
            yield _verbal(hit, Features(pos="v", number=number, person=_PURUSHA[_name(e.purusha)], lakara=lakara, voice=voice, derived=hit[5]))
        return
    stem = e.pratipadika_entry
    gender, case = _LINGA.get(_name(e.linga)), _VIBHAKTI.get(_name(e.vibhakti))
    if type(stem).__name__.endswith("Krdanta"):
        krt = _participle(stem)
        if krt is None or (hit := _verb(stem.dhatu_entry)) is None:
            return
        if krt in _INDECLINABLE:
            yield _verbal(hit, Features(pos="ind", krt=krt, derived=hit[5]))
        else:
            yield _verbal(hit, Features(pos="adj", krt=krt, gender=gender, case=case, number=number, derived=hit[5]))
        return
    if e.is_avyaya:
        for n, entry_id, lemma, pop in store.connection().execute("SELECT n, id, lemma, pop FROM entry WHERE fold = ? AND pos = 'ind'", (keys.fold(stem.lemma),)):
            yield n, pop, _plain(entry_id, lemma, pop, Features(pos="ind"))
        return
    for n, entry_id, lemma, pop in _nominal_entries(stem.lemma, gender or ""):
        yield n, pop, _plain(entry_id, lemma, pop, Features(pos=entry_id.split(".")[1], gender=gender, case=case, number=number))


def _plain(entry_id: str, lemma: str, pop: float, features: Features) -> Analysis:
    return Analysis(lemma=sa(lemma), entry_id=entry_id, features=features, score=round(0.45 * pop + 0.35 * prior(features), 4), source="kosha")


def _participle(stem: Any) -> str | None:
    krt, lakara = _name(stem.krt), _name(stem.lakara)
    if krt == "Satf":
        return "syat" if lakara == "Lrt" else "at"
    if krt == "SAnac":
        if lakara == "Lrt":
            return "syamana"
        return "ya_passive" if _name(stem.prayoga) == "Karmani" else "ana"
    if krt == "ktvA" and stem.dhatu_entry.dhatu.prefixes:              # 7.1.37: with a prefix, -tvA becomes -ya
        return "ya_absolutive"
    return _KRT.get(krt)


def _verbal(hit: tuple[int, str, str, float, dict[str, Any], str], features: Features) -> tuple[int, float, Analysis]:
    n, entry_id, lemma, pop, verb, _ = hit
    return n, pop, Analysis(lemma=sa(lemma), entry_id=entry_id, features=features, verb=VerbSpec(**verb),
                            score=round(0.45 * pop + 0.35 * prior(features), 4), source="kosha")


def kosha_numbers(word: str) -> list[tuple[int, float, Features]]:
    return [(n, pop, a.features) for n, pop, a in _kosha_analyses(normalize(word))]


def lookup_form(slp1_word: str) -> list[Analysis]:
    """Every word that has this form, the likeliest first. Forms of our own making come first, the Kosha's after them.

    A word that nobody lists but the grammar makes from a listed one (sundaratA, viSAlatara) has its own stem as `lemma` and the
    word it is made from as `entry_id`."""
    word = keys.plain_after_r(normalize(slp1_word))
    own = sorted(_own(word), key=lambda a: -a.score)
    known = {(a.entry_id, a.features.model_copy(update={"pada": None}).model_dump_json()) for a in own}
    named = {a.entry_id for a in own}
    more = [a for _, _, a in _kosha_analyses(word)
            if a.entry_id not in named and (a.entry_id, a.features.model_dump_json()) not in known]
    return own + sorted(more, key=lambda a: -a.score) or [a for _, _, a in derived.made_from(word)]
