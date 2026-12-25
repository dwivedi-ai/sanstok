"""Which forms the words of the lessons have, and which of them a learner has met by a given lesson.

The forms come from vidyut-prakriya, an engine that applies Panini's rules; the lessons were not written from its output.
Only the present participles (gacCat, laBamAna, kriyamARa) and stems Vidyut cannot decline (Danus, diS) come from `sanstok.forms`.
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import re
from collections import defaultdict
from functools import lru_cache
from importlib.metadata import version
from itertools import chain
from pathlib import Path
from typing import NamedTuple

import yaml
from vidyut.prakriya import (Dhatu, DhatuPada, Gana, Krt, Lakara, Linga, Pada, Pratipadika, Prayoga, Purusha, Sanadi,
                             Vacana, Vibhakti, Vyakarana)

from sanstok import forms
from sanstok.contracts import NominalSpec, VerbSpec
from sanstok.paths import content_dir, data_dir

GENDER = {"m": Linga.Pum, "f": Linga.Stri, "n": Linga.Napumsaka}
CASE = dict(enumerate([Vibhakti.Prathama, Vibhakti.Dvitiya, Vibhakti.Trtiya, Vibhakti.Caturthi, Vibhakti.Panchami,
                       Vibhakti.Sasthi, Vibhakti.Saptami, Vibhakti.Sambodhana], 1))
NUMBER = {"s": Vacana.Eka, "d": Vacana.Dvi, "p": Vacana.Bahu}
PERSON = {1: Purusha.Uttama, 2: Purusha.Madhyama, 3: Purusha.Prathama}
TENSE = {"lat": Lakara.Lat, "lot": Lakara.Lot, "lan": Lakara.Lan, "vidhilin": Lakara.VidhiLin, "lrt": Lakara.Lrt}
CLASS = [Gana.Bhvadi, Gana.Adadi, Gana.Juhotyadi, Gana.Divadi, Gana.Svadi, Gana.Tudadi, Gana.Rudhadi, Gana.Tanadi,
         Gana.Kryadi, Gana.Curadi]
LATER = {Krt.tavya: "krt.tavya", Krt.anIyar: "krt.aniya", Krt.yat: "krt.ya-gerundive", Krt.Ryat: "krt.ya-gerundive",
         Krt.kyap: "krt.ya-gerundive"}
ONGOING = {"at": "krt.at", "ana": "krt.ana", "ya_passive": "krt.ya-passive"}      # gacCat, laBamAna, kriyamARa: from sanstok.forms
EASY_CLASSES = {1, 4, 6, 10}
_ENGINE = Vyakarana(log_steps=False)
PLAIN_I = {"lakzmI", "SrI", "strI", "DI", "hrI"}


class Use(NamedTuple):
    """One thing a form can be. `needs` are the skills a learner must have met to know it."""
    entry: str
    needs: frozenset[str]
    group: str = ""                               # "ta", "tva" ...: forms that must be shown once per verb


def _texts(arg) -> set[str]:
    return {tidy(p.text) for p in _ENGINE.derive(arg)}


def tidy(word: str) -> str:
    """The word as it stands alone: final s, r -> H; d -> t; anusvara before a stop -> its nasal."""
    word = re.sub("M$", "m", word)
    word = re.sub("[srz]$", "H", word)
    word = re.sub("d$", "t", word)
    for nasal, stops in (("N", "kKgG"), ("Y", "cCjJ"), ("R", "wWqQ"), ("n", "tTdD"), ("m", "pPbBm")):
        word = re.sub(f"M(?=[{stops}])", nasal, word)
    return word


def quick_yaml(path: Path):
    """The same result as yaml.safe_load, some ten times faster where the C library is there."""
    return yaml.load(path.read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))


@lru_cache(maxsize=None)
def lexicon() -> dict[str, dict]:
    """The core vocabulary in content/glosses; lexicon.yaml adds words and forms to it, and wins where they differ."""
    words = quick_yaml(Path(__file__).parent / "lexicon.yaml")
    for path in sorted((content_dir() / "glosses").glob("*.yaml")):
        for e in quick_yaml(path)["entries"]:
            words[e["id"]] = {k: e[k] for k in ("lemma", "nominal", "verb") if k in e} | words.get(e["id"], {})
    return words


def stem_class(stem: str, gender: str) -> str:
    if stem == "mahat" or stem.endswith(("vat", "mat")):
        return "stem.vat"
    for end, name in (("an", "an"), ("in", "in"), ("as", "as"), ("is", "is-us"), ("us", "is-us"), ("vas", "vas")):
        if stem.endswith(end):
            return f"stem.{name}"
    vowel = {"a": "a", "A": "aa", "i": "i", "I": "ii", "u": "u", "U": "uu"}.get(stem[-1])
    if stem[-1] == "f":
        return "stem.f"
    return f"stem.{vowel}-{gender}" if vowel else "stem.consonant"


def strong_vat(stem: str) -> dict[tuple[int, str], str]:
    """Masculine strong forms of -vat, -mat and mahat (notes 03, section 2.11); the engine cannot see them in the bare stem."""
    base, a = stem[:-2], "A" if stem == "mahat" else "a"
    return {(1, "s"): base + "An", (8, "s"): base + "an", (2, "s"): base + a + "ntam",
            **{(c, "d"): base + a + "ntO" for c in (1, 2, 8)}, **{(c, "p"): base + a + "ntaH" for c in (1, 8)}}


def _from_our_engine(entry: str, stem: str, gender: str, extra: frozenset[str]):
    """Stems that Vidyut cannot decline from the bare stem: Danus, havis, diS, samrAj, kaScit."""
    for table in forms.decline(NominalSpec(stem=stem, genders=[gender], pos="pron" if stem == "kaScit" else "n")):
        for cell in chain.from_iterable(table.cells):
            for form in cell.forms:
                where = f"case.{cell.features.case}.{'sdp'[cell.features.number - 1]}"
                yield tidy(form.text.slp1), Use(entry, extra | {where, stem_class(stem, gender)})


def _nominal(entry: str, stem: str, gender: str, extra: frozenset[str] = frozenset(), group: str = "", source=None):
    if source is None and not group and (stem.endswith(("is", "us")) or stem in ("diS", "samrAj", "kaScit")):
        yield from _from_our_engine(entry, stem, gender, extra)
        return
    feminine_suffix = gender == "f" and stem[-1] in "AI" and stem not in PLAIN_I
    base = source or (Pratipadika.nyap(stem) if feminine_suffix else Pratipadika.basic(stem))
    strong = strong_vat(stem) if gender == "m" and not source and stem_class(stem, "m") == "stem.vat" else {}
    for c, case in CASE.items():
        for n, number in NUMBER.items():
            for form in [strong[c, n]] if (c, n) in strong else _texts(Pada.Subanta(base, GENDER[gender], case, number)):
                yield form, Use(entry, extra | {f"case.{c}.{n}", stem_class(stem, gender)}, group)


TABLE_OF = {"etad": "pron.tad", "kim": "pron.kim", "Bavat": "stem.vat", "anya": "pron.sarva", "eka": "pron.sarva",
            "sva": "pron.sarva", "itara": "pron.sarva", "kaScit": "pron.indefinite", "kaScana": "pron.indefinite"}


def special(entry: str, use: Use) -> Use:
    """Pronouns and numerals are learnt table by table, not by the class of their stem."""
    stem, kind = entry.split(".")[:2]
    if kind == "pron":
        return Use(entry, frozenset({TABLE_OF.get(stem, f"pron.{stem}")}))
    if kind == "num":
        return Use(entry, frozenset({"num.1-10"}))
    return use


def dhatu(verb: dict) -> Dhatu:
    d = Dhatu.mula(verb["upadesha"], CLASS[verb["gana"] - 1])
    if verb.get("derived") == "causative":
        d = d.with_sanadi([Sanadi.Ric])
    return d.with_prefixes([{"A": "AN"}.get(p, p) for p in verb["prefixes"]]) if verb.get("prefixes") else d


def _verb(entry: str, verb: dict):
    root, gana = dhatu(verb), verb["gana"]
    own = frozenset() if gana in EASY_CLASSES or verb.get("derived") else frozenset({f"verb.gana{gana}"})
    for pada in verb.get("padas") or ["P"]:
        middle = frozenset({"verb.atmanepada"}) if pada == "A" else frozenset()
        for t, tense in TENSE.items():
            for p, person in PERSON.items():
                for n, number in NUMBER.items():
                    for form in _texts(Pada.Tinanta(
                            dhatu=root, prayoga=Prayoga.Kartari, lakara=tense, purusha=person, vacana=number,
                            dhatu_pada=DhatuPada.Atmanepada if pada == "A" else DhatuPada.Parasmaipada)):
                        needs = {f"tense.{t}.{p}.{n}"} | middle | (own if t != "lrt" else frozenset())
                        yield form, Use(entry, frozenset(needs), "lrt" if t == "lrt" else "")
    for t in ("lat", "lot", "lan", "vidhilin"):
        for p, person in PERSON.items():
            for n, number in NUMBER.items():
                for form in _texts(Pada.Tinanta(dhatu=root, prayoga=Prayoga.Karmani, lakara=TENSE[t], purusha=person, vacana=number)):
                    yield form, Use(entry, frozenset({f"tense.{t}.{p}.{n}", "voice.passive"}), "passive")
    for krt, name in LATER.items():
        for stem in _texts(Pratipadika.krdanta(root, krt)):
            for gender, ending in (("m", ""), ("n", ""), ("f", "A")):
                for form, use in _nominal(entry, stem[:-1] + ending if ending else stem, gender, frozenset({name}), name):
                    yield form, use
    for krt, name in ONGOING.items():
        for made in forms.participles(VerbSpec(**verb), krt):
            for table in forms.decline(made):
                for cell in (c for row in table.cells for c in row):
                    f = cell.features
                    for form in cell.forms:
                        yield tidy(form.text.slp1), Use(entry, frozenset({name, f"case.{f.case}.{'sdp'[f.number - 1]}"}), name)
    prefixed = bool(verb.get("prefixes"))
    for form in _texts(Pratipadika.krdanta(root, Krt.ktvA)):
        yield form, Use(entry, frozenset({"krt.ya" if prefixed else "krt.tva"}), "tva")
    for form in _texts(Pratipadika.krdanta(root, Krt.tumun)):
        yield form, Use(entry, frozenset({"krt.tum"}), "tum")
    for krt, name, stem in ((Krt.kta, "krt.ta", {"m": "a", "f": "A", "n": "a"}),
                            (Krt.ktavatu, "krt.tavat", {"m": "vat", "f": "I", "n": "vat"})):
        for gender in GENDER:
            for form, use in _nominal(entry, stem[gender], gender, frozenset({name}), "ta", Pratipadika.krdanta(root, krt)):
                if name == "krt.tavat" and any(n.startswith("case.1.") for n in use.needs):
                    use = Use(entry, frozenset(n for n in use.needs if not n.startswith("stem.")), "ta")
                yield form, use


@lru_cache(maxsize=None)
def forms_of(entry: str) -> dict[str, set[Use]]:
    word, out = lexicon()[entry], defaultdict(set)
    pairs = []
    if "verb" in word:
        pairs += _verb(entry, word["verb"])
    if "nominal" in word:
        spec = word["nominal"]
        only = {1: "s", 2: "d", 3: "p"}.get(spec.get("only_number"))
        for gender in spec["genders"]:
            stem = spec.get("feminine") or spec["stem"] if gender == "f" else spec["stem"]
            for form, use in _nominal(entry, stem, gender):
                if only and not any(n.startswith("case.") and n.endswith(only) for n in use.needs):
                    continue
                pairs.append((form, special(entry, use)))
    if word.get("lemma") and "verb" not in word and "nominal" not in word:
        pairs.append((tidy(word["lemma"]), Use(entry, frozenset())))
    for form in word.get("forms", []):            # forms the engine does not give, each with its source in lexicon.yaml
        pairs.append((tidy(form), special(entry, Use(entry, frozenset({"shown"})))))
    for form, use in pairs:
        out[form].add(use)
    return dict(out)


def all_uses(entries) -> dict[str, set[Use]]:
    """Form -> its uses, for these entries only."""
    wanted, out = frozenset(entries), {}
    for form, uses in every_use().items():
        if all(u.entry in wanted for u in uses):
            out[form] = uses
        elif some := {u for u in uses if u.entry in wanted}:
            out[form] = some
    return out


@lru_cache(maxsize=None)
def every_use() -> dict[str, set[Use]]:
    """The uses of all forms of the whole lexicon. Making them takes half a minute, so they are kept in data/cache under
    a name made from everything they depend on: the words, this file, the form engine's code and Vidyut's version."""
    key = hashlib.sha256(json.dumps(lexicon(), sort_keys=True).encode())
    code = Path(forms.__file__).parent.parent
    for path in (Path(__file__), *sorted(p for part in ("forms", "sandhi", "text", "contracts") for p in (code / part).rglob("*.py"))):
        key.update(path.read_bytes())
    key.update(version("vidyut").encode())
    kept = data_dir() / "cache" / "lesson_words" / f"{key.hexdigest()[:20]}.pickle"
    if kept.exists():
        return pickle.loads(kept.read_bytes())
    out: dict[str, set[Use]] = defaultdict(set)
    for e in lexicon():
        for form, uses in forms_of(e).items():
            out[form] |= uses
    kept.parent.mkdir(parents=True, exist_ok=True)
    fresh = kept.with_suffix(f".{os.getpid()}")
    fresh.write_bytes(pickle.dumps(dict(out)))
    fresh.replace(kept)
    for old in sorted(kept.parent.glob("*.pickle"), key=lambda p: p.stat().st_mtime)[:-3]:
        old.unlink(missing_ok=True)
    return dict(out)
