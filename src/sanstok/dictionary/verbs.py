"""Which root, class and prefixes a dictionary verb has.

The corpus word list prints `Agam` with a list of classes that were seen in the texts, `darSay` as a verb of
class 10, `cikIrz` without its root. Here each becomes a `VerbKey`: root, class, prefixes and derived kind,
with the root as the Dhatupatha has it, because only then can the form engine conjugate it.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path

from vidyut.prakriya import Dhatu, DhatuPada, Gana, Lakara, Pada, Prayoga, Purusha, Sanadi, Vacana, Vyakarana

from ..contracts import VerbSpec
from . import keys
from .prefixes import canonical, split_group, spellings, usual
from .records import Row, VerbKey

GANA = {1: Gana.Bhvadi, 2: Gana.Adadi, 3: Gana.Juhotyadi, 4: Gana.Divadi, 5: Gana.Svadi, 6: Gana.Tudadi, 7: Gana.Rudhadi,
        8: Gana.Tanadi, 9: Gana.Kryadi, 10: Gana.Curadi}
_DERIVED = {"causative": Sanadi.Ric, "desiderative": Sanadi.san, "intensive": Sanadi.yaN}
# Present stems that the sources list as roots of their own (7.3.78, 2.4.42, 3.4.84).
SUPPLETIVE = {"vip": ("vep", 1), "paS": ("dfS", 1), "Bfjj": ("Brajj", 6), "daB": ("damB", 5), "uJ": ("ujJ", 6), "spfD": ("sparD", 1), "zWIv": ("zWiv", 1), "nizWIv": ("zWiv", 1), "svaj": ("svaYj", 1),
              "kzan": ("kzaR", 8), "sIv": ("siv", 4), "dIv": ("div", 4), "vaD": ("han", 2),
              "ah": ("brU", 2), "Ah": ("brU", 2), "yacC": ("dA", 1), "piv": ("pA", 1), "pib": ("pA", 1),
              "tizW": ("sTA", 1), "jiGr": ("GrA", 1), "Dam": ("DmA", 1), "sId": ("sad", 1), "gacC": ("gam", 1)}
# The Kashika on 1.3.51: gF of class 9 "sing" is not used with ava; avagirate is gF of class 6.
NOT_USED = {("gF", 9, ("ava",)): 6}
# With a prefix sfj is of class 6 (utsfjati). Its class 4 is what the passive looks like: utsfjyate.
WITH_PREFIX = {("sfj", 4): 6}
# Slips of the word list (dudukz is no form of duh, 8.2.37 asks for duDukz), and the long vowel of the epics (6.4.92 asks for Bramayati).
SLIPS = {"samAdis": "samAdiS", "dudukz": "duDukz", "aBizekay": "aBizecay",
         "samSozay": "saMSozay", "viCAyay": "vicCAyay"}
LISTED_AS = {**SLIPS, "BrAmay": "Bramay"}
# Derived stems that two roots share. The meanings in the word list decide: "make a metal digest", "filter, melt", "tear asunder",
# "cause to reach", "make win", "wish to be released", "wish to speak". Only aDyApay "teach" is from i (6.1.48), like jApay from ji.
STEMS = {"jAray": VerbKey("jF", 9, (), "causative"), "gAlay": VerbKey("gal", 10), "dAray": VerbKey("dF", 9, (), "causative"),
         "Apay": VerbKey("Ap", 5, (), "causative"), "jApay": VerbKey("ji", 1, (), "causative"),
         "mumukz": VerbKey("muc", 6, (), "desiderative"), "vivakz": VerbKey("vac", 2, (), "desiderative")}
# Verbs spelled alike that the word list tells apart by the class alone: gA of class 3 is "go", else "sing". AgAt "came" is the
# aorist of i (2.4.45), and only there does the form engine make it. vas of class 6 is ucCati "to dawn", which the Dhatupatha lists as uC.
BY_CLASS = {("gA", 3): ("i", 2), ("vas", 6): ("ucC", 6)}
# Class 10 as the gana-sutra "pratipadikad dhatvarthe" has it; the prefix is not printed in the word list.
WHOLE = {"AkarRay": VerbKey("karR", 10, ("A",)), "BIzay": VerbKey("BI", 3, (), "causative")}    # BIzayate: 7.3.40
# Roots whose plain meaning is always expressed with the desiderative suffix: cikitsati, jugupsate (3.1.5-6).
ALWAYS_SAN = {"kit", "gup", "tij", "mAn", "baD"}


@dataclass(slots=True)
class Listing:
    """One root of the Dhatupatha."""
    code: str
    root: str
    gana: int
    upadesha: str
    common: bool
    padas: tuple[str, ...]
    en: str
    hi: str
    terms: frozenset[str] = field(default=frozenset())


def _terms(text: str) -> frozenset[str]:
    skip = {"to", "or", "a", "the", "be", "of", "in", "for", "with", "by", "on", "into", "etc", "and", "make", "become"}
    return frozenset(w for w in re.findall(r"[a-z]+", text.lower()) if w not in skip and len(w) > 1)


def _variants(name: str) -> set[str]:
    """Other spellings of a root in the corpus and in Wiktionary: gA for gE, hvA for hve, tf for tF, pracC for praC."""
    out = {name}
    if name[-1] in "eEo" and len(name) > 1:
        out.add(name[:-1] + "A")
    if name[-1] == "F":
        out.add(name[:-1] + "f")
    if name.endswith("C"):
        out.add(name[:-1] + "cC")
    out |= {n.replace("x", "f") for n in out}
    out |= {keys.fold(n) for n in out if n[-1] not in "srm"}
    if name.startswith("R"):
        out.add("n" + name[1:])
    return out


def _by_number() -> dict[str, tuple[VerbKey, str]]:
    """number in the word list -> root and class that the texts ask for, and the spelling in the Dhatupatha; root "" if that lacks it.
    Prefixes stand there only where the word list forgets them."""
    text = files(f"{__package__}.sources").joinpath("verb_classes.tsv").read_text(encoding="utf-8")
    out: dict[str, tuple[VerbKey, str]] = {}
    for line in text.splitlines():
        if line and line[0] != "#":
            ref, _, named, upadesha, _ = line.split("\t")
            word, _, gana = named.partition(".v")
            *prefixes, root = word.split("-")
            out[ref] = VerbKey(root, int(gana or 0), tuple(prefixes)), upadesha
    return out


class Roots:
    def __init__(self, dhatu_rows: Iterable[Row], dhatupatha: Path):
        spelled = dict(line.split("\t")[:2] for line in dhatupatha.read_text(encoding="utf-8").splitlines()[1:] if "\t" in line)
        self.listings: list[Listing] = []
        self.by_name: dict[str, list[Listing]] = defaultdict(list)
        for row in dhatu_rows:
            if not row.lemma or row.verb is None or not spelled.get(row.ref, "-").strip("-"):
                continue
            sense = row.senses[0] if row.senses else None
            one = Listing(row.ref, row.verb.root, row.verb.gana, spelled[row.ref], bool(row.count), row.padas, sense.en if sense else "",
                          sense.hi if sense else "", _terms(sense.en) if sense else frozenset())
            self.listings.append(one)
            for name in _variants(one.root):
                self.by_name[name].append(one)
        self.weight: dict[tuple[str, int], int] = defaultdict(int)       # corpus use of the bare root, for its prefix verbs
        self.known: dict[str, VerbKey] = {}         # present stems of our own words: pAlay -> pAl class 10
        self.settled = _by_number()                 # rows of the corpus list whose class was read from their forms
        self.core: dict[tuple[str, int], set[str]] = defaultdict(set)     # roots of our own words, with the spellings of the Dhatupatha
        self.stems = self._derived_stems()
        self._add_engine_stems()
        self._bases = self._index_bases()
        self._order = {one.code: i for i, one in enumerate(self.listings)}

    def _derived_stems(self) -> dict[str, list[tuple[Listing, str]]]:
        """darSay -> dfS causative, cintay -> cint class 10, cikIrz -> kf desiderative."""
        grammar = Vyakarana()
        out: dict[str, list[tuple[Listing, str]]] = defaultdict(list)

        def add(one: Listing, dhatu: Dhatu, derived: str) -> None:
            for pada in (DhatuPada.Parasmaipada, DhatuPada.Atmanepada):
                goal = Pada.Tinanta(dhatu, Prayoga.Kartari, Lakara.Lat, Purusha.Prathama, Vacana.Eka, dhatu_pada=pada)
                for p in grammar.derive(goal):
                    stem = re.sub(r"a(?:ti|te)$", "", p.text)
                    if one.gana == 10 and not stem.endswith("ay"):
                        continue
                    if stem != p.text and (one, derived) not in out[stem]:
                        out[stem].append((one, derived))
                        if derived == "intensive" and stem.endswith("y"):
                            out[stem[:-1]].append((one, derived))

        for one in self.listings:
            base = Dhatu.mula(one.upadesha, GANA[one.gana])
            if one.gana == 10:
                add(one, base, "")
            else:
                for derived, suffix in _DERIVED.items():
                    add(one, base.with_sanadi([suffix]), derived)
                if one.root in ALWAYS_SAN and one.gana == 1:
                    add(one, base, "")
        return dict(out)

    def _add_engine_stems(self) -> None:
        """Stems that our form engine knows and the bare derivation misses: praTay (short vowel, mit roots), gopAy from gup (3.1.28)."""
        try:
            from ..forms import conjugate_cell
        except ImportError:
            return
        for one in self.listings:
            for derived in ("causative", "") if one.gana != 10 else ("",):
                try:
                    made = conjugate_cell(VerbSpec(root=one.root, gana=one.gana, upadesha=one.upadesha, derived=derived), "lat", 3, 1)
                except (ValueError, KeyError):
                    continue
                for form in made:
                    stem = re.sub(r"a?t[ie]$", "", form.text.slp1)
                    if stem.endswith("ay" if derived or one.gana == 10 else "Ay") and stem != one.root \
                            and (one, derived) not in self.stems.get(stem, []):
                        self.stems.setdefault(stem, []).append((one, derived))

    def _index_bases(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = defaultdict(list)
        for name in {*self.by_name, *self.stems, *SUPPLETIVE}:
            out["" if len(name) <= 2 else _tail(name)].append(name)
        return dict(out)

    def options(self, base: str) -> list[tuple[Listing, str]]:
        base = base.replace("x", "f")
        found = [(one, "") for one in self.by_name.get(base, [])] + self.stems.get(base, [])
        if base in SUPPLETIVE:
            root, gana = SUPPLETIVE[base]
            found = [(one, "") for one in self.by_name[root] if one.gana == gana] + found
        return found

    def strip(self, word: str, prefixes: tuple[str, ...]) -> list[str]:
        """The bases that give this word with these prefixes."""
        word = word.replace("x", "f")
        folded, room = keys.fold(word), len(word) - sum(map(len, prefixes))
        end = _END.get(word[-1], word[-1])
        candidates = [b for b in self._bases.get(_tail(word), []) + self._bases.get("", [])
                      if -2 <= room - len(b) <= 2 and _END.get(b[-1], b[-1]) == end]
        return [b for b in candidates if any(s == word or keys.fold(s) == folded for s in spellings(prefixes, b))]

    def is_ours(self, one: Listing) -> bool:
        """varR "describe" (varRa) is ours, its twin varR "send" (varRa~) is not."""
        ours = self.core.get((one.root, one.gana))
        if not ours:
            return False
        twins = {x.upadesha for x in self.by_name[one.root] if x.gana == one.gana}
        return one.upadesha in ours or not ours & twins

    def choose(self, options: list[tuple[Listing, str]], classes: set[int], meaning: frozenset[str], strong: frozenset[str],
               ay: bool, prefixed: bool) -> tuple[Listing, str] | None:
        """The likeliest root. A class seen in the texts counts most with prefixes, the meaning counts most without."""
        if not options:
            return None

        def score(option: tuple[Listing, str]) -> tuple[float, int]:
            one, derived = option
            used = self.weight.get((one.root, one.gana), 0)
            ours = self.is_ours(one)
            s = 0.8 * one.common + 1.2 * ours + min(0.6, used / 50) * prefixed
            if derived:
                s += 1.2 * (derived == "causative" and (used > 0 or one.common)) - 1.5 * (derived != "causative")
            else:
                s += min(3.0, len(one.terms & meaning) + 1.5 * len(one.terms & strong)) * (0.5 if ay else 1.0)
                s += (2.0 if prefixed else 1.0) * (one.gana in classes) * (not ay)
                s -= 2.0 * (one.gana == 10 and not ay)
            return s, -self._order[one.code]

        return max(options, key=score)


# Prefixes change a short root at its end as well: upa + i = upe.
_END = {"i": "i", "I": "i", "e": "i", "E": "i", "u": "u", "U": "u", "o": "u", "O": "u", "R": "n", "z": "s", "w": "t", "W": "T", "x": "f",
        "F": "f"}


def _tail(name: str) -> str:
    return name[-2:].translate(str.maketrans("RzwW", "nstT"))


def classes(grammar: str) -> set[int]:
    return {int(n) for n in re.findall(r"\b(10|[1-9])\b", grammar)}


@dataclass(slots=True)
class Outcome:
    key: VerbKey | None
    listing: Listing | None = None
    why: str = ""                       # when no root was found


def prefixes_of(row: Row) -> tuple[tuple[str, ...], str]:
    """The prefixes of a row and its spelling with them alone. The word list counts the s of saMskf and the length of parIvf as part of the prefix."""
    if not row.parts:
        return (), row.lemma
    part = row.parts[0]
    if found := split_group(part):
        return found, row.lemma
    rest = row.lemma[len(part):]
    # upaskf of class 8 stays: "to add, to prepare" keeps its s (6.1.139) and its own cases (2.3.53), upakf is "to help".
    if part[-1] in "sz" and rest[:1] == "k" and (part != "upas" or 6 in classes(row.klass)) and (found := split_group(part[:-1])):
        return found, part[:-1] + rest
    if part in ("parI", "pratI"):
        return (part[:-1] + "i",), part[:-1] + "i" + rest
    return (canonical(part),), row.lemma


def headword(key: VerbKey, row: Row, listing: Listing | None = None) -> str:
    """Prefix and root, as our own words have it (prArT, uttF, Ahve), whatever stem the source prints (prArTay, uttf, AhvA)."""
    if key.derived:
        return SLIPS.get(row.lemma, row.lemma)
    if not key.prefixes:
        return key.root
    if "parA" in key.prefixes and key.root == "ay":              # palAy: nobody would look for parAy
        return row.lemma
    lemma, options = prefixes_of(row)[1], spellings(key.prefixes, key.root)
    for written in (row.lemma, lemma):                            # parizkf, with its s, before parikf
        if written in options:
            return written
    for size in range(len(lemma) - 1, 0, -1):                     # the joint as the source writes it, with the root behind it
        if lemma[:size] + key.root[1:] in options and _END.get(lemma[size - 1], lemma[size - 1]) == _END.get(key.root[0], key.root[0]):
            return lemma[:size] + key.root[1:]
    return usual(key.prefixes, key.root, listing.upadesha if listing else "")


def resolve(row: Row, roots: Roots) -> Outcome:
    """The root of one verb of the corpus word list."""
    prefixes, spelled = prefixes_of(row)
    if settled := roots.settled.get(row.ref):
        key, upadesha = settled
        if not key.root:
            return Outcome(None, why="root not in the Dhatupatha")
        one = next(x for x in roots.by_name[key.root] if (x.gana, x.upadesha) == (key.gana, upadesha))
        return Outcome(key._replace(prefixes=prefixes or key.prefixes, derived="causative" if row.lemma.endswith("ay") else ""), one)
    if (known := roots.known.get(row.lemma)):
        return Outcome(known)
    if row.lemma in WHOLE:
        return Outcome(WHOLE[row.lemma])
    lemma = LISTED_AS.get(spelled, spelled)
    if row.lemma.endswith("palAy"):                            # parA + ay, 8.2.19: r becomes l
        before = split_group(row.lemma[:-5]) if len(row.lemma) > 5 else ()
        return Outcome(VerbKey("ay", 1, (*(before or ()), "parA")))
    bases = roots.strip(lemma, prefixes) if prefixes else [lemma]
    for b in bases:
        if b == "Apay" and prefixes[-1:] == ("aDi",):
            continue
        if (known := STEMS.get(b) or roots.known.get(b)) and not known.prefixes:
            return Outcome(known._replace(prefixes=prefixes))
        only = BY_CLASS.get((b, *classes(row.klass))) if len(classes(row.klass)) == 1 else None
        if only and (one := next((x for x in roots.by_name[only[0]] if (x.root, x.gana) == only), None)):
            return Outcome(VerbKey(one.root, one.gana, prefixes), one)
    options = [o for b in bases for o in roots.options(b)]
    if prefixes and prefixes[-1] == "Srat":          # Srad stands with DA alone; by its letters SradDA could be hA
        options = [o for o in options if o[0].root == "DA"]
    if "Denom" in row.klass:                                   # so marked, but cUrRay is class 10 and jiGAMs a desiderative
        meaning = _terms(" ".join(s.en for s in row.senses))   # gopAy "to protect" is gup; gopAy "to act the cowherd" is not
        options = [o for o in options if o[0].gana == 10 or o[1] in ("desiderative", "intensive") or o[0].terms & meaning]
    wanted = "desiderative" if "Desid" in row.klass else "intensive" if "Int" in row.klass else ""
    if wanted:
        options = [o for o in options if o[1] == wanted or o[0].root in ALWAYS_SAN]
    best = roots.choose(options, classes(row.klass), _terms(" ".join(s.en for s in row.senses)),
                        _terms(" ".join(s.en for s in row.senses[:2])), row.lemma.endswith("ay"), bool(prefixes))
    if best is None and not prefixes and "Denom" not in row.klass:
        prefixes, best = _hidden_prefix(row, roots)
    if best is None:
        return Outcome(None, why="made from a noun" if "Denom" in row.klass else
                       "desiderative or intensive not found" if wanted else "root not in the Dhatupatha")
    one, derived = best
    gana = NOT_USED.get((one.root, one.gana, prefixes)) or (WITH_PREFIX.get((one.root, one.gana)) if prefixes else None) or one.gana
    if gana != one.gana:
        one = next(x for x in roots.by_name[one.root] if x.gana == gana)
    return Outcome(VerbKey(one.root, one.gana, prefixes, derived), one)


def _hidden_prefix(row: Row, roots: Roots) -> tuple[tuple[str, ...], tuple[Listing, str] | None]:
    """The word list forgets the prefix of some verbs: tiroDA, avazwamB. Accepted only where the meaning fits or the root is common."""
    meaning = _terms(" ".join(s.en for s in row.senses))
    for cut in range(len(row.lemma) - 2, 1, -1):
        prefixes = split_group(row.lemma[:cut])
        if not prefixes:
            continue
        options = [o for b in roots.strip(row.lemma, prefixes) if len(b) > 1 for o in roots.options(b) if o[1] in ("", "causative")]
        best = roots.choose(options, classes(row.klass), meaning, meaning, row.lemma.endswith("ay"), True)
        if best and (best[0].common or best[0].terms & meaning):
            return prefixes, best
    return (), None
