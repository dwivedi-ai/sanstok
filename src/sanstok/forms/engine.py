"""The only module that talks to Vidyut (`vidyut.prakriya`), which derives words by the rules of the Ashtadhyayi.

Everything here returns every spelling Vidyut derives, unranked. `finite` and `krdanta` choose, correct and rank.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from functools import lru_cache

from vidyut.prakriya import (Antargana, Dhatu, DhatuPada, Gana, Krt, Lakara, Pada, Prakriya, Pratipadika, Prayoga,
                             Purusha, Sanadi, Vacana, Vyakarana)

from .roots import Root

GANA = dict(enumerate((Gana.Bhvadi, Gana.Adadi, Gana.Juhotyadi, Gana.Divadi, Gana.Svadi, Gana.Tudadi, Gana.Rudhadi,
                       Gana.Tanadi, Gana.Kryadi, Gana.Curadi), 1))
GROUP = {"GawAdi": Antargana.Ghatadi, "kuwAdi": Antargana.Kutadi, "AsvadIya": Antargana.Asvadiya,
         "ADfzIya": Antargana.Adhrshiya, "AkusmIya": Antargana.Akusmiya}
LAKARA = {"lat": Lakara.Lat, "lan": Lakara.Lan, "lrt": Lakara.Lrt, "lot": Lakara.Lot, "vidhilin": Lakara.VidhiLin,
          "lit": Lakara.Lit, "lut": Lakara.Lut, "lun": Lakara.Lun, "lrn": Lakara.Lrn, "ashirlin": Lakara.AshirLin}
PERSON = {3: Purusha.Prathama, 2: Purusha.Madhyama, 1: Purusha.Uttama}      # keyed the Western way
NUMBER = {1: Vacana.Eka, 2: Vacana.Dvi, 3: Vacana.Bahu}
PADA = {"P": DhatuPada.Parasmaipada, "A": DhatuPada.Atmanepada}
DERIVED = {"": (), "causative": (Sanadi.Ric,), "desiderative": (Sanadi.san,), "intensive": (Sanadi.yaN,),
           "intensive P": (Sanadi.yaNluk,)}

# The 22 prefixes of 1.4.58-59, as Vidyut spells them.
UPASARGA = {"pra": "pra", "parA": "parA", "apa": "apa", "sam": "sam", "anu": "anu", "ava": "ava", "nis": "nis",
            "nir": "nir", "dus": "dus", "dur": "dur", "vi": "vi", "A": "AN", "AN": "AN", "ni": "ni", "aDi": "aDi",
            "api": "api", "ati": "ati", "su": "su", "ud": "ud", "ut": "ud", "aBi": "aBi", "prati": "prati",
            "pari": "pari", "upa": "upa"}

_PLAIN = Vyakarana(log_steps=False)
_LOGGED = Vyakarana(log_steps=True)
AUGMENTED = ("lan", "lun", "lrn")


@dataclass(frozen=True, slots=True)
class Verb:
    """A root with its prefixes, ready to be derived from."""
    root: Root
    prefixes: tuple[str, ...] = ()
    derived: str = ""

    @property
    def gati(self) -> tuple[str, ...]:
        """Leading words that behave like prefixes but are not: svI, alam, puras (1.4.60-79)."""
        n = next((i for i, p in enumerate(self.prefixes) if p in UPASARGA), len(self.prefixes))
        return self.prefixes[:n]

    @property
    def upasargas(self) -> tuple[str, ...]:
        return self.prefixes[len(self.gati):]


@lru_cache(maxsize=4096)
def dhatu(verb: Verb, with_gati: bool = True) -> Dhatu:
    prefixes = [UPASARGA.get(p, p) for p in (verb.prefixes if with_gati else verb.upasargas)]
    return Dhatu.mula(verb.root.upadesha, GANA[verb.root.gana], antargana=GROUP.get(verb.root.group),
                      prefixes=prefixes, sanadi=list(DERIVED[verb.derived]))


def _join_gati(gati: str, form: str) -> str:
    """alam + akarot -> alamakarot, svI + akarot -> svyakarot, puras + akarot -> puro'karot. Only before the augment."""
    if gati[-1] in "Ii":
        return gati[:-1] + "y" + form
    if gati[-1] in "Uu":
        return gati[:-1] + "v" + form
    if gati.endswith("as") and form[0] == "a":
        return gati[:-2] + "o'" + form[1:]
    if gati.endswith("as"):
        return gati[:-2] + "a " + form
    if gati.endswith(("is", "us")):
        return gati[:-1] + "r" + form
    if gati.endswith("t"):
        return gati[:-1] + "d" + form
    return gati + form


def _finite_args(verb: Verb, lakara: str, person: int, number: int, voice: str, pada: str, augment: bool) -> Pada:
    # The impersonal is always the "he" form of the passive. Vidyut's own Bhave misses -i in the aorist (aSAyi, 3.1.66).
    kind = Prayoga.Kartari if voice == "active" else Prayoga.Karmani
    split = bool(verb.gati) and augment and lakara in AUGMENTED     # the augment stands after the first word
    return Pada.Tinanta(dhatu=dhatu(verb, with_gati=not split), prayoga=kind, lakara=LAKARA[lakara],
                        purusha=PERSON[person], vacana=NUMBER[number], dhatu_pada=PADA[pada],
                        skip_at_agama=not augment)


def _unique(texts) -> tuple[str, ...]:
    """Without repeats, and without the voiced twin of a final stop: only the end of a sentence allows both (8.4.56)."""
    seen = dict.fromkeys(texts)
    twin = {"d": "t", "g": "k", "q": "w", "b": "p"}
    return tuple(t for t in seen if not (t[-1] in twin and t[:-1] + twin[t[-1]] in seen))


@lru_cache(maxsize=32768)
def finite(verb: Verb, lakara: str, person: int, number: int, voice: str = "active", pada: str = "P",
           augment: bool = True) -> tuple[str, ...]:
    texts = _unique(p.text for p in _PLAIN.derive(_finite_args(verb, lakara, person, number, voice, pada, augment)))
    texts = _with_n(verb, texts)
    if voice != "active" and (lakara, person, number) == ("lun", 3, 1):
        texts = tuple(t for t in texts if t.endswith("i"))         # 3.1.66 leaves no choice; Vidyut adds ajanizwa
    if verb.root.name == "vas" and lakara == "lan" and voice != "active" and augment:
        texts = tuple(re.sub("uz(?=y)", "Oz", t, count=1) for t in texts)      # Ozyata, 6.4.72; Vidyut has uzyata
    if voice == "active" and lakara in ("lat", "lan", "lot", "vidhilin"):
        texts = _bhramya(verb, texts)
    if verb.root.name == "ay" and verb.prefixes == ("parA",) and lakara in AUGMENTED and augment:
        texts += tuple("a" + t for t in texts)                     # apalAyata beside palAyata, Whitney 1087c
    if _needs_joining(verb, lakara):
        bare = finite(replace(verb, prefixes=()), lakara, person, number, voice, pada, augment)
        texts = _joined_again(replace(verb, prefixes=verb.upasargas) if augment and lakara in AUGMENTED else verb, bare, texts)
    if verb.gati and augment and lakara in AUGMENTED:
        for word in reversed(verb.gati):
            texts = tuple(_join_gati(word, t) for t in texts)
    return texts


def _bhramya(verb: Verb, texts: tuple[str, ...]) -> tuple[str, ...]:
    """Bram of class 1 may take -ya- (3.1.70); Vidyut then has Bramyati, people write BrAmyati (7.3.74; DCS 29:0),
    but Bramati more often (105)."""
    if verb.root.name != "Bram" or verb.root.gana != 1 or verb.derived:
        return texts
    return tuple(sorted((t.replace("Bramy", "BrAmy") for t in texts), key=lambda t: "BrAmy" in t))


@lru_cache(maxsize=4096)
def _both_voices(verb: Verb) -> Verb:
    """The same verb with its root marked as taking both voices."""
    u = re.sub(r"(?<=[AiIuUfF\\])[NY]$", "", verb.root.upadesha)
    vowel = re.fullmatch(r"(..+~)[\\^]?([a-zA-Z]*)", u)       # the marker sits on the last nasal vowel: gA\\Di~\\
    return replace(verb, root=replace(verb.root, upadesha=f"{vowel[1]}^{vowel[2]}" if vowel else u + "Y"))


# Endings of the present system on a stem in -a, taken from two model verbs.
_MODEL = {"P": Root("01.0381", "paWa~", 1, "", "paW", "", True, True, "", "", ""),
          "A": Root("01.1130", "qula\\Ba~\\z", 1, "", "laB", "", True, True, "", "", "")}
_THIRD = {"P": {"lat": "ati", "lan": "at", "lot": "atu", "vidhilin": "et"},
          "A": {"lat": "ate", "lan": "ata", "lot": "atAm", "vidhilin": "eta"}}


def withheld(verb: Verb, lakara: str, person: int, number: int, pada: str, augment: bool = True) -> tuple[str, ...]:
    """A form of the active in the voice that Vidyut does not give this root.

    First by marking the root for both voices. That can hide a special stem from Vidyut (dfS: paSya-), so the voice
    the root does have must come out unchanged; if it does not, the endings of a model verb are put on its stem.
    """
    own = "A" if pada == "P" else "P"
    known = finite(verb, lakara, 3, 1, "active", own, augment)
    both = _both_voices(verb)
    if finite(both, lakara, 3, 1, "active", own, augment) == known:
        found = finite(both, lakara, person, number, "active", pada, augment)
        if found:
            return found
    third = _THIRD[own].get(lakara)
    stems = [t[:-len(third)] for t in known if t.endswith(third)] if third else []
    endings = [t[3:] for t in finite(Verb(_MODEL[pada]), lakara, person, number, "active", pada, augment=False)]
    return tuple(natva(stem + ending) for stem in stems for ending in endings)


def natva(text: str) -> str:
    """n becomes R after r, f, z when only vowels, k- and p-sounds, y v h M stand between (8.4.1-2)."""
    return re.sub(r"(?<=[rfFz])([aAiIuUfFxeEoOkKgGNpPbBmyvhM]*)n(?=[aAiIuUfFeEoOnmyv])", r"\1R", text)


_STRONG = {"a": "A", "A": "A", "i": "e", "I": "e", "u": "o", "U": "o", "f": "Ar", "e": "E", "E": "E", "o": "O", "O": "O"}
_TELL = Root("02.0055", "KyA\\", 2, "", "KyA", "", True, True, "", "", "")
_DRINK = Root("01.1074", "pA\\", 1, "", "pA", "", True, True, "", "", "")


def before(verb: Verb) -> list[str]:
    """The prefixes joined to each other, as they stand before a consonant: saMpra-, sampra-."""
    return [t.removesuffix("pibati") for t in finite(replace(verb, root=_DRINK, derived=""), "lat", 3, 1)]


def _joined_again(verb: Verb, bare: tuple[str, ...], texts: tuple[str, ...]) -> tuple[str, ...]:
    """pra + UcuH = procuH, pra + uzita = prozita. When v or y of the root turns into a vowel after a prefix in -a,
    Vidyut joins them wrongly (pravucuH, pruzita); so we join the form without a prefix ourselves (6.1.87-88)."""
    starts = before(verb)
    if len(bare) * len(starts) != len(texts):
        return texts
    joined = [a[:-1] + _STRONG[b[0]] + b[1:] if b[0] in _STRONG else "" for b in bare for a in starts]
    return tuple(j or t for j, t in zip(joined, texts, strict=True))


def _with_n(verb: Verb, texts: tuple[str, ...]) -> tuple[str, ...]:
    """anu + A + gamayati = anvAgamayati. In causatives and other derived verbs Vidyut loses the n of anu and ni before
    the prefix A (avAgamayati, yAgamayati); in the plain verb it keeps it, so the right beginning is taken from there."""
    if not verb.derived or not any(a in ("anu", "ni") and b in ("A", "AN") for a, b in zip(verb.prefixes, verb.prefixes[1:])):
        return texts
    drink = replace(verb, root=_DRINK)
    lost = next(p.text for p in _PLAIN.derive(_finite_args(replace(drink, derived="causative"), "lat", 3, 1, "active", "P", True))).removesuffix("pAyayati")
    kept = finite(replace(drink, derived=""), "lat", 3, 1)[0].removesuffix("pibati")
    return tuple(kept + t[len(lost):] if t.startswith(lost) else t for t in texts)


def _needs_joining(verb: Verb, lakara: str = "") -> bool:
    weakened = (verb.root.name[0] in "vy" or verb.root.name == "brU"
                or (verb.root.name, lakara, verb.derived) == ("iz", "lit", ""))      # prezuH
    return bool(verb.upasargas) and verb.prefixes[-1][-1] in "aA" and weakened


def finite_history(verb: Verb, lakara: str, person: int, number: int, voice: str, pada: str) -> list[Prakriya]:
    """Every derivation with its steps, also in the voice that Vidyut withholds, where marking the root gives it."""
    return (_LOGGED.derive(_finite_args(verb, lakara, person, number, voice, pada, True))
            or _LOGGED.derive(_finite_args(_both_voices(verb), lakara, person, number, voice, pada, True)))


def root_before(verb: Verb, suffix: str) -> Verb:
    """KyA stands in for cakz before every suffix but those of the present: AKyAtum, 2.4.54. Vidyut has Acazwum."""
    return replace(verb, root=_TELL) if verb.root.name == "cakz" and suffix not in ("Satf", "SAnac") else verb


@lru_cache(maxsize=32768)
def krdanta(verb: Verb, suffix: str) -> tuple[str, ...]:
    """Stems (or indeclinables) made with a primary suffix, given by its name in Vidyut: kta, tumun, GaY."""
    verb = root_before(verb, suffix)
    texts = _with_n(verb, _unique(p.text for p in _PLAIN.derive(Pratipadika.krdanta(dhatu(verb), getattr(Krt, suffix)))))
    if _needs_joining(verb) and suffix != "ktvA":
        return _joined_again(verb, krdanta(replace(verb, prefixes=()), suffix), texts)
    if suffix == "Satf":
        return _bhramya(verb, texts)
    if verb.root.name == "vas" and suffix == "ktvA" and _needs_joining(verb):
        return tuple(re.sub(r"uz(?=ya$)", "oz", t) for t in texts)
    return texts


def krdanta_history(verb: Verb, suffix: str) -> list[Prakriya]:
    return _LOGGED.derive(Pratipadika.krdanta(dhatu(root_before(verb, suffix)), getattr(Krt, suffix)))
