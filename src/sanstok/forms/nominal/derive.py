"""New stems from old: feminine, comparative, superlative, abstract noun, "having ...", ordinal.

Lists and rules: note 03, sections 5 and 8; note 05, sections 6 and 9; note 08, A3; and the gana lists
of ashtadhyayi.com. Where only usage decides (many -a stems), a noun gets no guess."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import pronouns
from .classes import PARTICIPLES, guess, split_compound, tidy
from .consonant_stems import cells as consonant_cells
from .numerals import is_ten
from .sounds import VOWELS, hard_n


@dataclass(frozen=True, slots=True)
class Derived:
    stem: str
    rule: str
    status: str = "usual"


# ------------------------------------------------------------------ feminine

_OWN_FEMININE = {"svasf", "mAtf", "duhitf", "nanAndf", "yAtf", "tisf", "catasf"}                 # 4.1.10

# Stems in -a that take -I. Rule -> words. Sources in note 03, section 5; gaurAdi and SArNgaravAdi lists.
_LONG_I: dict[str, tuple[str, ...]] = {
    "4.1.41": ("gOra", "sundara", "taruRa", "taluna", "maNgala", "kalmAza", "piNgala", "matsya", "manuzya", "haya",
               "gavaya", "mukaya", "hariRa", "nartaka", "gOtama", "pitAmaha", "mAtAmaha", "kadala", "nawa", "rajaka"),
    "4.1.73": ("brAhmaRa", "nara", "kAvya", "caRqAla"),
    "4.1.20": ("kumAra", "vaDUwa", "kiSora"),
    "4.1.63": ("vfzala", "siMha", "vyAGra", "mahiza", "mfga", "haMsa", "markawa", "rAkzasa", "Beka", "vAnara", "kAka",
               "sUkara", "kukkuwa", "mayUra", "gardaBa", "SfgAla", "aSura"),
    "4.1.48": ("gopa", "dAsa"),
    "4.1.15": ("deva", "dvaya", "traya", "putra", "dUta", "mAnuza", "pOtra", "dOhitra", "yAdfSa", "tAdfSa", "kIdfSa", "IdfSa", "etAdfSa",
               "sadfSa", "mAdfSa", "tvAdfSa", "mAgaDa", "BArgava", "SArada", "vEzRava", "SEva", "pArTiva", "itvara",
               "naSvara", "gatvara", "caturTa",
               # made from a noun with -a and a strong first vowel (aR, aY); -I by the same rule, and so in the texts
               "ANgirasa", "Arhata", "Artava", "Arza", "ArzaBa", "ASvina", "BAradvAja", "BOma", "CAndasa", "PAlguna",
               "SAbda", "SAkala", "SAkra", "SAkuna", "SAkvara", "SAmBava", "SArva", "SArIra", "SArvara", "SrAdDa", "SrAvaRa",
               "bAdara", "bArhadraTa", "bArhata", "cAkzuza", "dArBa", "dASaraTa", "gANga", "gArdaBa", "gAruqa",
               "hAriRa", "jAWara", "jAgata", "jAnapada", "jAtuza", "kARAda", "kASyapa", "kApila", "kzAtra", "mATura",
               "mADyandina", "mAheSa", "mAruta", "mAtsya", "mAyUra", "nABasa", "nAgara", "nAkula", "nAkzatra",
               "nArasiMha", "nErukta", "prAcetasa", "rATantara", "sAntapana", "sArasa", "sArpa", "sAtvata",
               "sAvitra", "sEkata", "smArta", "sOgata", "svAyamBuva", "tATAgata", "tApasa", "trEyambaka", "vAsanta",
               "vAsizWa", "vAsudeva", "vArkza", "vArtraGna", "vESvAnara", "vEdyuta", "vEkfta", "yAmuna"),
    "4.1.39": ("rohita",),
}
_LONG_I_WORDS = {word: rule for rule, words in _LONG_I.items() for word in words}
_LONG_I_ENDINGS = ("maya", "Atana", "ntana", "ktana", "dyatana", "hyastana", "Svastana", "dvayasa", "daGna", "mAtra", "taya", "zwaya", "cara", "kara", "dfSa")
_NOT_LONG_I = ("Amaya", "atimAtra", "sukara", "duzkara", "duScara", "gocara")            # look like the endings above, are not
_BODY = ("muKa", "keSa", "aNga", "udara", "stana", "kaRWa", "gAtra", "ozWa", "nAsika", "danta", "karRa", "SfNga")     # 4.1.54, 4.1.55
_NOT_BODY = ("BaNga", "saNga", "zaNga", "ataNga")                           # not aNga "limb": BaNga, pataNga
_ORDINAL_I = {"caturTa", "paYcama", "zazWa", "saptama", "azwama", "navama", "daSama"}
_WIFE = {"indra": "indrARI", "varuRa": "varuRAnI", "Bava": "BavAnI", "Sarva": "SarvARI", "rudra": "rudrARI",
         "mfqa": "mfqAnI", "AcArya": "AcAryAnI", "mAtula": "mAtulAnI", "upADyAya": "upADyAyAnI"}                 # 4.1.49
_EITHER = {                                              # both are right: (usual, other, rule)
    "AcArya": ("AcAryA", "AcAryAnI", "4.1.49"), "upADyAya": ("upADyAyA", "upADyAyI", "4.1.49"),
    "mAtula": ("mAtulAnI", "mAtulI", "4.1.49"), "SUdra": ("SUdrA", "SUdrI", "4.1.4"),
    "kzatriya": ("kzatriyA", "kzatriyARI", "4.1.49"), "kfpaRa": ("kfpaRA", "kfpaRI", "4.1.45"),
    "kalyARa": ("kalyARI", "kalyARA", "4.1.45"), "udAra": ("udArA", "udArI", "4.1.45"),
    "viSAla": ("viSAlA", "viSAlI", "4.1.45"), "vikawa": ("vikawA", "vikawI", "4.1.45"),
    "caRqa": ("caRqA", "caRqI", "4.1.45"), "purARa": ("purARI", "purARA", "4.1.45"),
    "rohita": ("rohiRI", "rohitA", "4.1.39"), "eta": ("enI", "etA", "4.1.39"),
}
_LONG_A = {"aja", "eqaka", "aSva", "cawaka", "kokila", "bAla", "vatsa", "hoqa", "manda", "jyezWa", "kanizWa",
           "maDyama", "SUdra", "kruYca", "vEsya", "vESya", "Sizya", "CAtra", "vfdDa", "praTama", "dvitIya", "tftIya"}  # 4.1.4
_PEOPLE_IN_AKA = {"bAlaka", "gAyaka", "nAyaka", "leKaka", "pAWaka", "pAcaka", "Sikzaka", "aDyApaka", "rakzaka", "darSaka",
                  "cikitsaka", "saMpAdaka", "kAraka", "dAraka", "yAcaka", "vAhaka", "anuvAdaka", "parIkzaka",
                  "SrAvaka", "upAsaka", "sahAyaka", "prakASaka", "SAsaka", "saMcAlaka", "pAlaka", "vAcaka"}
_NO_IKA = {"kzipaka", "Druvaka", "caraka", "sevaka", "karaka", "cawaka", "alaka", "kanyaka", "eqaka", "tAraka", "ya", "sa"}   # 7.3.45
# Nouns whose own feminine has -I. At the end of an adjective they mean "having ...", and that has -A (4.1.14).
_NOUNS_IN_LONG_I = {"deva", "dUta", "dOhitra", "pOtra", "putra", "gopa", "dAsa", "nara", "caRqAla", "brAhmaRa", "matsya", "manuzya",
                    "haya", "gavaya", "pitAmaha", "mAtAmaha", "kadala", *_LONG_I["4.1.20"], *_LONG_I["4.1.63"]}
_IRREGULAR = {"yuvan": ("yuvati", "4.1.77"), "saKi": ("saKI", "4.1.62"), "pati": ("patnI", "4.1.33"),
              "krozwu": ("krozwrI", "7.1.96"), "Svan": ("SunI", "4.1.5"), "maGavan": ("maGonI", "4.1.5"),
              "SvaSura": ("SvaSrU", "4.1.68"), "paNgu": ("paNgU", "4.1.68"), "kuru": ("kurU", "4.1.66"),
              "nara": ("nArI", "4.1.73"), "nf": ("nArI", "4.1.73"), "uBaya": ("uBayI", "4.1.15"),
              "matsya": ("matsI", "4.1.63"), "Sarvan": ("SarvarI", "4.1.7"), "manuzya": ("manuzI", "4.1.63"), "mUzaka": ("mUzikA", "4.1.4"),
              "kaniyas": ("kanIyasI", "4.1.6"), "anaquh": ("anaqvAhI", "4.1.41")}
_NO_U_TO_VI = {"pARqu", "Karu", "puru"}


@lru_cache(maxsize=4096)
def feminine_stems(stem: str, pos: str, klass: str = "", given: str = "") -> tuple[Derived, ...]:
    """Feminine stems, usual first. Empty for a noun whose feminine only a dictionary can tell.

    `given` is the feminine that a dictionary names. It decides where rules and texts leave the choice open.
    It does not overrule them: dictionaries also print Vedic stems (pApI, 4.1.30) and plain errors (kANkzinI)."""
    head, last = _deciding_part(stem, pos)
    klass = klass or guess(tidy(stem), pos, "m")
    given = given.replace("-", "").removeprefix(head)
    made = _feminine(last, pos, klass, bool(head))
    if given and not _is_settled(last, pos, klass, made):
        rule = next((d.rule for d in made if d.stem == given), "")
        if rule:
            made = tuple(sorted(made, key=lambda d: d.stem != given))
            made = tuple(Derived(d.stem, d.rule, "permitted" if n else "usual") for n, d in enumerate(made))
        elif _is_possible(last, pos, given, made):
            made = (Derived(given, "4.1.4" if given[-1] == "A" else "4.1.41" if pos == "n" else "4.1.15"),)
    return tuple(Derived(head + d.stem, d.rule, d.status) for d in made)


def _deciding_part(stem: str, pos: str) -> tuple[str, str]:
    """The last member of a compound decides, unless the whole word is known or its end is only a suffix."""
    head, last = split_compound(tidy(stem))
    whole = head + last
    known = (pos, whole) in _counted() or any(whole in words for words in (_IRREGULAR, _LONG_I_WORDS, _LONG_A, _EITHER))
    return ("", whole) if known or last in _LONG_I_ENDINGS or _is_high_ordinal(whole) else (head, last)


def _is_settled(stem: str, pos: str, klass: str, made: tuple[Derived, ...]) -> bool:
    """Do a count in the texts or a rule without a choice decide, whatever a dictionary says?"""
    if stem[-1] != "a":
        return stem in _IRREGULAR or stem in _NO_U_TO_VI or stem == "BIru"
    return (pos, stem) in _counted() or stem in _EITHER or stem in _LONG_A or _is_definite(made)


def _is_definite(ruled: tuple[Derived, ...]) -> bool:
    """4.1.4 is only the default, and 7.3.44 is often not kept in texts (arAjakA, BayAnakA)."""
    return len(ruled) == 1 and ruled[0].rule not in ("4.1.4", "7.3.44")


def _is_possible(stem: str, pos: str, given: str, made: tuple[Derived, ...]) -> bool:
    if stem[-1] == "a":
        return given[:-1] in (stem[:-1], stem[:-3] + "ik") and given[-1] in "AI"
    return not made and given[:2] == stem[:2] or stem[-1] == "u" and given == stem[:-1] + "U" and stem.endswith("Uru")


def _feminine(stem: str, pos: str, klass: str, member: bool) -> tuple[Derived, ...]:
    if stem in _OWN_FEMININE and pos != "adj":                                    # yAtf "going" is no sister-in-law
        return (Derived(stem, "4.1.10"),)
    if member and pos != "n" and stem in _NOUNS_IN_LONG_I:                       # nirmanuzya -> nirmanuzyA
        return (Derived(stem[:-1] + "A", "4.1.14"),)
    if stem in _IRREGULAR and not (stem == "pati" and member or stem == "manuzya" and pos == "adj"):
        return (Derived(*_IRREGULAR[stem]),)
    if klass in PARTICIPLES or klass in ("mat", "mahat", "vas", "yas", "ac"):
        return _from_marked_stem(stem, klass)
    if klass == "f_kin" or pos == "n" and stem.endswith("man"):
        return ()
    if klass in ("an", "an_short", "han", "in", "f_agent"):
        return _from_n_or_r(stem, klass)
    if stem[-1] == "a":
        return _from_a(stem, pos, klass, member)
    if pos == "n":
        return ()
    return _from_u(stem) if stem[-1] == "u" else (Derived(stem, "4.1.4"),)


def _from_marked_stem(stem: str, klass: str) -> tuple[Derived, ...]:
    """-mat, -vat, -yas, -vas, -at, -ac: -I on the weakest stem (4.1.6), which is the neuter dual."""
    dual = consonant_cells(klass, stem, "n")[1, 2]
    choice = {"at": "7.1.81", "at_both": "7.1.80"}.get(klass, "4.1.6")
    return tuple(Derived(r.stem + "I", choice) for r in dual)


def _from_n_or_r(stem: str, klass: str) -> tuple[Derived, ...]:
    if stem[-1] == "f":
        word = stem[:-1] + "rI"
    elif klass == "in":
        word = stem + "I"
    elif stem.endswith("van"):                    # pIvan -> pIvarI, but yajvan stays (4.1.7, varttika)
        return (Derived(stem[:-1] + "rI", "4.1.7") if stem[-4] in VOWELS else Derived(stem, "4.1.7"),)
    elif stem.endswith("man"):
        return (Derived(stem, "4.1.11"),)
    else:
        word = consonant_cells(klass, stem, "n")[1, 2][0].stem + "I"
    return (Derived(hard_n(word, len(word) - 2) if stem[-1] == "n" else word, "4.1.5"),)


@lru_cache(maxsize=1)
def _counted() -> dict[tuple[str, str], tuple[int, int, int]]:
    """Words whose feminine in real texts is not (only) the one the rules give: how often -A, -I, -ikA.

    Counted in the Digital Corpus of Sanskrit (CC BY 4.0), non-Vedic texts, feminine forms that the
    printed text confirms; forms seen once are left out."""
    lines = Path(__file__).with_name("feminines.tsv").read_text(encoding="utf-8").splitlines()[1:]
    return {(pos, stem): (int(a), int(i), int(ika)) for pos, stem, a, i, ika in (line.split("\t") for line in lines)}


def feminine_of_noun(stem: str) -> Derived:
    """For a noun in -a that a dictionary also marks as feminine: kadala -> kadalI, else -A as usual.

    4.1.41 is an open list (Siddhantakaumudi: AkftigaRa), so it covers the words that texts show with -I."""
    return Derived(stem[:-1] + "I", "4.1.41") if ("n", stem) in _counted() else Derived(stem[:-1] + "A", "4.1.4")


def _from_a(stem: str, pos: str, klass: str, member: bool) -> tuple[Derived, ...]:
    """What the rules say, and what texts use beside it; the commoner one first.

    A definite rule keeps the first place until the other form is clearly the commoner one. And 7.3.44 asks
    for AtmikA, kArikA after a suffixal -aka, so that stays first even where AtmakA is commoner."""
    ruled = _by_rule(stem, pos, klass, member)
    if (pos, stem) not in _counted():
        return ruled
    a, i, ika = _counted()[pos, stem]
    seen = {stem[:-1] + "A": a, stem[:-1] + "I": i} | ({stem[:-3] + "ikA": ika} if stem.endswith("aka") else {})
    rules = {d.stem: d.rule for d in ruled}
    default = {"A": "4.1.4", "I": "4.1.15"}
    suffixal = ika or stem.endswith(("Ayaka", "kAraka", "DAraka"))
    first = stem[:-3] + "ikA" if stem.endswith("aka") and suffixal else ""
    most = max(seen.values())
    if _is_definite(ruled) and not first and (most < 5 or 2 * most <= 3 * seen.get(ruled[0].stem, 0)):
        first = ruled[0].stem
    stems = sorted({*rules, *(s for s, n in seen.items() if n)},
                   key=lambda s: (s != first, -seen.get(s, 0), s not in rules))
    return tuple(Derived(s, rules.get(s) or ("7.3.44" if s.endswith("ikA") and stem.endswith("aka") else default[s[-1]]),
                         "permitted" if n else "usual") for n, s in enumerate(stems))


def _by_rule(stem: str, pos: str, klass: str, member: bool) -> tuple[Derived, ...]:
    base = stem[:-1]
    if stem in _EITHER:
        usual, other, rule = _EITHER[stem]
        return (Derived(usual, rule), *((Derived(other, rule, "permitted"),) if other else ()))
    if klass in ("pron_t", "pron_m", "pron_free", "pron_order") or stem in _LONG_A or stem in _NO_IKA:
        return (Derived(base + "A", "4.1.4"),)
    if stem in _WIFE:
        return (Derived(_WIFE[stem], "4.1.49"),)
    if stem in _LONG_I_WORDS and not (stem == "manuzya" and pos == "adj"):         # manuzyA "human", manuzI "woman"
        return (Derived(base + "I", _LONG_I_WORDS[stem]),)
    if stem in _ORDINAL_I or _is_high_ordinal(stem):
        return (Derived(base + "I", "4.1.15"),)
    if stem.endswith("aka") and (pos != "n" or stem in _PEOPLE_IN_AKA):       # gAyaka -> gAyikA
        plain = (Derived(base + "A", "4.1.4", "permitted"),) if pos != "n" else ()           # AtmakA, in texts
        return (Derived(stem[:-3] + "ikA", "7.3.44"), *plain)
    if pos == "n":
        return ()
    if stem.endswith(_BODY) and stem not in _BODY and not stem.endswith(_NOT_BODY):
        return (Derived(base + "I", "4.1.54"), Derived(base + "A", "4.1.54", "permitted"))
    if stem.endswith("kara") and not stem.endswith(_NOT_LONG_I):
        return (Derived(base + "I", "4.1.15"), Derived(base + "A", "4.1.4", "permitted"))
    if stem.endswith(("ana", "aRa")) and not stem.endswith(_LONG_I_ENDINGS):               # dIpanI, SoBanA
        return (Derived(base + "A", "4.1.4"), Derived(base + "I", "4.1.15", "permitted"))
    if _from_noun(stem, member) or stem.endswith(_LONG_I_ENDINGS) and not stem.endswith(_NOT_LONG_I):
        return (Derived(base + "I", "4.1.15"),)
    return (Derived(base + "A", "4.1.4"),)


_TEENS = {"ekAdaSa", "dvAdaSa", "trayodaSa", "caturdaSa", "paYcadaSa", "zoqaSa", "saptadaSa", "azwAdaSa", "navadaSa"}


def _is_high_ordinal(stem: str) -> bool:
    """ekAdaSa, viMSa, Satatama; but not every word in -tama: mfdutama is a superlative."""
    number = stem.removesuffix("tama")
    return (stem in _TEENS or stem.endswith(("viMSa", "triMSa", "catvAriMSa", "paYcASa"))
            or number != stem and (is_ten(number) or number.endswith(("Sata", "sahasra", "lakza"))))


def _from_noun(stem: str, member: bool) -> bool:
    """DArmika, pOruzeya, SEva: made from a noun by strengthening its first vowel, so with -I.

    An adjective in ai/au + -ta, -na, -ya is left out: DOta "washed" is a participle, sOmya has -A. So is the
    last member of a compound, which is mostly a noun: nir-vEra "without enmity" has -A (4.1.14)."""
    if stem.endswith("ika"):
        return _strengthened(stem) and not stem.endswith(("kArika", "svAmika"))            # from kArin, svAmin
    if stem.endswith("eya"):
        return _strengthened(stem) and (stem[0] != "A" or stem in ("Agneya", "AtiTeya"))
    if member or stem == "svEra":
        return False
    first = next((c for c in stem if c in VOWELS), "")
    return first in ("E", "O") and not stem.endswith(("ta", "na", "ya", "Qa")) and stem != "nEka"


def _strengthened(stem: str) -> bool:
    """The first vowel is A, E, O or Ar: DArmika, vEdika (7.2.117)."""
    return next((c for c in stem if c in VOWELS), "") in "AEO"


def _from_u(stem: str) -> tuple[Derived, ...]:
    """mfdu -> mfdu or mfdvI; not after a cluster (pARqu) (4.1.44)."""
    same = Derived(stem, "4.1.44")
    if stem == "BIru":                             # "he BIru!" is the vocative of BIrU
        return (same, Derived("BIrU", "4.1.66", "permitted"))
    if stem in _NO_U_TO_VI or stem[-2] in VOWELS or stem[-3:-2] not in VOWELS:
        return (same,)
    return (same, Derived(stem[:-1] + "vI", "4.1.45" if stem == "bahu" else "4.1.44"))


# ------------------------------------------------------------------ comparative and superlative

# positive -> (comparative, superlative), rule, True if usual beside -tara (counts in note 03, section 8)
_PRIMARY: dict[str, tuple[tuple[tuple[str, str], ...], str, bool]] = {
    "praSasya": ((("Sreyas", "SrezWa"), ("jyAyas", "jyezWa")), "5.3.60", True),
    "vfdDa": ((("jyAyas", "jyezWa"), ("varzIyas", "varzizWa")), "5.3.62", True),
    "antika": ((("nedIyas", "nedizWa"),), "5.3.63", True),
    "bAQa": ((("sADIyas", "sADizWa"),), "5.3.63", True),
    "yuvan": ((("kanIyas", "kanizWa"), ("yavIyas", "yavizWa")), "5.3.64", True),
    "alpa": ((("alpIyas", "alpizWa"), ("kanIyas", "kanizWa")), "5.3.64", True),
    "sTUla": ((("sTavIyas", "sTavizWa"),), "6.4.156", True),
    "dUra": ((("davIyas", "davizWa"),), "6.4.156", False),
    "hrasva": ((("hrasIyas", "hrasizWa"),), "6.4.156", False),
    "kzipra": ((("kzepIyas", "kzepizWa"),), "6.4.156", False),
    "kzudra": ((("kzodIyas", "kzodizWa"),), "6.4.156", False),
    "priya": ((("preyas", "prezWa"),), "6.4.157", False),
    "sTira": ((("sTeyas", "sTezWa"),), "6.4.157", False),
    "uru": ((("varIyas", "varizWa"),), "6.4.157", True),
    "bahula": ((("baMhIyas", "baMhizWa"),), "6.4.157", False),
    "guru": ((("garIyas", "garizWa"),), "6.4.157", True),
    "dIrGa": ((("drAGIyas", "drAGizWa"),), "6.4.157", False),
    "bahu": ((("BUyas", "BUyizWa"),), "6.4.158", True),
    "balin": ((("balIyas", "balizWa"),), "5.3.65", True),
    "balavat": ((("balIyas", "balizWa"),), "5.3.65", True),
    "mahat": ((("mahIyas", "mahizWa"),), "6.4.155", False),
    "laGu": ((("laGIyas", "laGizWa"),), "6.4.155", True),
    "pawu": ((("pawIyas", "pawizWa"),), "6.4.155", True),
    "pApa": ((("pApIyas", "pApizWa"),), "6.4.155", True),
    "mfdu": ((("mradIyas", "mradizWa"),), "6.4.161", False),
    "pfTu": ((("praTIyas", "praTizWa"),), "6.4.161", False),
    "dfQa": ((("draQIyas", "draQizWa"),), "6.4.161", False),
    "sPira": ((("sPeyas", "sPezWa"),), "6.4.157", False),
    "tfpra": ((("trapIyas", "trapizWa"),), "6.4.157", False),
    "vfndAraka": ((("vfndIyas", "vfndizWa"),), "6.4.157", False),
    "kfSa": ((("kraSIyas", "kraSizWa"),), "6.4.161", False),
}
_ONLY_PRIMARY = {"praSasya", "vfdDa", "antika", "bAQa", "yuvan"}
_ALREADY = ("tara", "tama", "Iyas", "izWa", "eyas", "ezWa", "yAyas", "yezWa")


def before_consonant(stem: str, klass: str) -> str:
    """The middle stem, used before -tara, -tama, -tva, -tA: rAja-, vidvat-, DIma-t."""
    if klass in ("an", "an_short", "han", "in"):
        return stem[:-1]
    if klass == "vas":
        return stem[:-1] + "t"
    if klass == "ac":
        return stem[:-1] + "k"
    if klass == "is":
        return stem[:-1] + "z"
    if klass == "stop":
        return consonant_cells("stop", stem, "m")[8, 1][0].stem
    return stem


def join_t(stem: str, suffix: str) -> str:
    """hardness spreads: haviz + tva = havizwva (8.3.101, 8.4.41)."""
    return stem + "w" + suffix[1:] if stem[-1] == "z" else stem + suffix


@lru_cache(maxsize=4096)
def degree_stems(stem: str, pos: str, klass: str, superlative: bool) -> tuple[Derived, ...]:
    if pos != "adj" or stem.endswith(_ALREADY) or stem in pronouns.CLASSES and stem != "alpa":
        return ()
    head, last = split_compound(tidy(stem))
    klass = klass or guess(tidy(stem), pos, "m")
    regular = Derived(head + join_t(before_consonant(last, klass), "tama" if superlative else "tara"),
                      "5.3.55" if superlative else "5.3.57")
    if last not in _PRIMARY or head:
        return (regular,)
    pairs, rule, first = _PRIMARY[last]
    primary = tuple(Derived(pair[superlative], rule) for pair in pairs)
    if last in _ONLY_PRIMARY:
        return (*primary, Derived(regular.stem, regular.rule, "permitted"))
    return (*primary, regular) if first else (regular, *(Derived(d.stem, d.rule, "permitted") for d in primary))


# ------------------------------------------------------------------ other words made from a noun

OTHER_MEANING = {"deva", "jana", "grAma", "banDu", "gaja"}      # devatA "deity" (5.4.27); janatA "people", a crowd (4.2.43)


@lru_cache(maxsize=1)
def _nouns_in_texts() -> dict[str, tuple[int, ...]]:
    """How often texts have a noun with "having ...", -tva and -tA.

    Counted in the Digital Corpus of Sanskrit (CC BY 4.0), which writes -tva and -tA as words of their own after the
    stem; nouns seen only once are left out."""
    lines = Path(__file__).with_name("derived_nouns.tsv").read_text(encoding="utf-8").splitlines()[1:]
    return {stem: tuple(map(int, counts)) for stem, *counts in (line.split("\t") for line in lines)}


def noun_status(stem: str, kind: str) -> str:
    """Rules make jalatA from any noun; "usual" may be said only of what texts really use."""
    counts = _nouns_in_texts().get(tidy(stem).replace("-", ""), (0, 0, 0))
    return "usual" if counts[("having", "tva", "ta").index(kind)] > 1 else "rare"


def abstract_stems(stem: str, klass: str) -> tuple[Derived, Derived]:
    """mfdu -> mfdutva n., mfdutA f. "softness" (5.1.119)."""
    head, last = split_compound(tidy(stem))
    middle = head + before_consonant(last, klass)
    return Derived(join_t(middle, "tva"), "5.1.119"), Derived(join_t(middle, "tA"), "5.1.119")


def tidy_z(stem: str) -> str:
    """havis -> haviz: the s is hard before a suffix that is no separate word."""
    return stem[:-1] + "z" if stem[-1] == "s" and stem[-2] in "iu" else stem


_KEEPS_MAT = {"yava", "dalmi", "Urmi", "BUmi", "kfmi", "kruYcA", "vaSA", "drAkzA", "harit", "kakud", "kakut", "garut",
              "druma", "maRqa", "DUma"}                                                        # 8.2.9, yavAdi


def possessive_stem(stem: str) -> Derived | None:
    """guRa -> guRavat, buddhi -> buddhimat, vidyut -> vidyutvat "having ..." (5.2.94, 8.2.9, 8.2.10)."""
    stem = tidy(stem).replace("-", "")
    if stem[-1] not in VOWELS and stem[-1] not in "nst":
        return None
    if stem.endswith(("in", "mat", "vat")):      # says "having" already; not twice in one sense (verse in the Bhashya on 5.2.94)
        return None
    if stem[-1] == "t" and stem not in _KEEPS_MAT:
        return Derived(stem + "vat", "8.2.10")
    middle = stem[:-1] if stem.endswith("n") else tidy_z(stem)
    to_v = stem not in _KEEPS_MAT and (middle[-1] in "aAm" or middle[-2:-1] in ("a", "A", "m") or stem == "lakzmI")
    return Derived(middle + ("vat" if to_v else "mat"), "8.2.9" if to_v else "5.2.94")


_FIRST_ORDINALS = {"eka": "praTama", "dvi": "dvitIya", "tri": "tftIya", "catur": "caturTa", "zaz": "zazWa"}


def ordinal_stems(stem: str) -> tuple[Derived, ...]:
    """paYcan -> paYcama, viMSati -> viMSatitama or viMSa (note 08, A3)."""
    if stem in _FIRST_ORDINALS:
        return (Derived(_FIRST_ORDINALS[stem], {"dvi": "5.2.54", "tri": "5.2.55", "eka": "5.2.48"}.get(stem, "5.2.51")),)
    if stem.endswith(("daSan", "zoqaSan")) and stem != "daSan":
        return (Derived(stem[:-1], "5.2.48"),)
    if stem.endswith("n"):
        return (Derived(stem[:-1] + "ma", "5.2.49"),)
    long = Derived(stem + "tama", "5.2.56" if stem.endswith(("viMSati", "SAt", "Sat")) else "5.2.57")
    if stem.endswith("viMSati"):
        return (long, Derived(stem[:-2], "5.2.56"))
    if stem.endswith(("triMSat", "catvAriMSat", "paYcASat")):
        return (long, Derived(stem[:-1], "5.2.56"))
    if stem.endswith(("zazwi", "saptati", "SIti", "avati")) and stem not in ("zazwi", "saptati", "aSIti", "navati"):
        return (long, Derived(stem[:-1] + "a", "5.2.58"))
    return (Derived(stem + "tama", "5.2.58" if stem[-1] == "i" else "5.2.57"),)
