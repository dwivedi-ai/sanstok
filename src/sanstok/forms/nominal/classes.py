"""Which pattern does a stem follow? The guess uses the ending of the stem, its gender, and short lists."""

from __future__ import annotations

from . import numerals, pronouns, special_nouns
from .consonant_stems import LONG_BEFORE_CONSONANT
from .sounds import VOWELS, syllable_count

SPECIAL = "special"

_KIN = {"devf", "yAtf", "nanAndf", "nanandf", "nf", "savyezWf", "savyezwf", "SaMstf"}
_KIN_ENDINGS = ("pitf", "mAtf", "BrAtf", "duhitf")
_MEASURERS = {"pramAtf", "nirmAtf", "anumAtf", "upamAtf", "parimAtf", "vinirmAtf"}        # agents, not mothers
_KEEPS_S = {"tarI", "tantrI", "tandrI", "avI", "starI"}
_ROOTS_I = ("nI", "RI", "DI", "krI", "BI", "hrI", "SrI")                         # at the end of a masculine: senAnI
_FROM_GNA = "GnI"                                                            # SataGnI: -I of -Gna, not a root
_ROOTS_I_F = {"suDI", "durDI", "kuDI", "praDI", "ADI", "senAnI", "agraRI", "grAmaRI"}
_ROOTS_U = ("sU", "lU", "pU", "BU")
_ROOTS_U_F = ("sU", "lapU", "juhU")
_MOTHER = {"ambA", "akkA", "allA", "jagadambA"}
_NO_JOINT = ("SastrI", "SAstrI", "vastrI", "SaMstrI")                             # feminines of agent nouns
_HIDDEN_JOINTS = ("strI", "SrI")                                                 # kulastrI = kula-strI
_V_FROM_BU = {"varzABU", "dfnBU", "karaBU", "kAraBU", "punarBU"}                 # 6.4.84 and its varttika
_ROOT_Z = {"viz", "miz", "puz", "ruz", "muz", "tfz", "BIz", "vipruz", "doz", "iz", "riz"}       # these keep a root's z: viw, not viH
_ROOT_Z_ENDINGS = ("dviz", "tviz", "vfz", "kfz", "juz")
_PLAIN_T = {"tvat", "purItat", "azWIvat", "vAhadvizat"}
_AC_WORDS = {"prAc", "avAc", "apAc", "parAc", "arvAc", "devAc", "aDarAc", "sarvAc"}
# Citation forms of dictionaries that hide the stem.
_RESPELL = {"uB": "uBa", "svayamBu": "svayamBU", "svayam-Bu": "svayam-BU", "nyAYc": "nyaYc"}

# Present participles whose class cannot be seen in the stem. The verb builder sends the class itself.
_AT_REDUP = {"dadat", "daDat", "biBrat", "biByat", "juhvat", "jihat", "jihriyat", "piprat", "bibrat",
             "dIDyat", "vevyat", "jakzat", "jAgrat", "daridrat", "cakAsat", "SAsat"}                  # 6.1.5, 6.1.6
_AT_WEAK = {"sat", "asat", "kurvat", "bfhat", "jagat", "pfzat", "adat", "Gnat", "yat", "bruvat", "stuvat", "dvizat",
            "duhat", "lihat", "vidat", "rudat", "Svasat", "svapat", "jAnat", "krIRat", "gfhRat", "baDnat", "aSnat",
            "prIRat", "tanvat", "sunvat", "cinvat", "SfRvat", "Apnuvat", "Saknuvat", "Bindat", "Cindat", "yuYjat",
            "BuYjat", "runDat", "hiMsat"}
_AT_BOTH = {"tudat", "viSat", "pfcCat", "icCat", "liKat", "muYcat", "siYcat", "kirat", "yAt", "BAt", "snAt", "mAt"}
_NOT_MAT = {"jIvat", "Bavat", "dravat", "sravat", "plavat", "DAvat", "namat", "Bramat", "vamat", "Ramat"}

PARTICIPLES = {"at", "at_both", "at_weak", "at_redup"}
_VAS = {"SuSruvas", "cakfvas", "jaganvas", "jaGanvas", "anASvas", "dASvas", "mIQvas", "sAhvas", "baBUvas"}
_YAS = {"navyas", "vasyas", "tavyas", "Sreyas", "preyas", "BUyas", "jyAyas", "steyas", "sTeyas", "sPeyas"}


def split_compound(stem: str) -> tuple[str, str]:
    """"BU-pati" -> ("BU", "pati"); a single word has an empty first part."""
    head, _, last = stem.rpartition("-")
    return head.replace("-", ""), last


def respell(stem: str) -> str:
    """Stems that some dictionaries write with their strong shape: hanumant = hanumat, ahar = ahan, SreyaMs = Sreyas."""
    stem = _RESPELL.get(stem, stem)
    if "-" in stem and _is_one_word(stem.replace("-", "")):
        return stem.replace("-", "")
    if stem.endswith("ahar"):
        return stem[:-1] + "n"
    if stem.endswith(("yaMs", "yAMs", "vaMs", "vAMs")):
        return stem[:-3] + "as"
    return stem[:-3] + "at" if stem.endswith("ant") else stem


def _is_one_word(whole: str) -> bool:
    """anya-tara, maGa-van: the joint that a dictionary prints would hide a word with a pattern of its own.

    Not a-para "unsurpassed", which really is a compound and no pronoun."""
    return pronouns.CLASSES.get(whole) in ("pron_t", "pron_m") or any(special_nouns.is_special(whole, g) for g in "mfn")


def has_table(stem: str) -> bool:
    """False for grammarians' labels, bare consonants and whole forms listed as words (liN, aR, l, narEH)."""
    if pronouns.is_special(stem) or any(special_nouns.is_special(split_compound(stem)[1], g) for g in "mfn"):
        return True
    return stem[-1] not in "mlRNYHMveEoO" and stem != "an" and (len(stem) > 1 or stem in VOWELS)


def tidy(stem: str) -> str:
    """One spelling for stems that dictionaries write in two ways: prAYc = prAc, havis = haviz."""
    if stem == "dos":
        return "doz"
    if stem.endswith("nc"):
        stem = stem[:-2] + "Yc"
    if stem.endswith(_HIDDEN_JOINTS) and "-" not in stem and not stem.endswith(_NO_JOINT)\
            and stem not in _HIDDEN_JOINTS:
        cut = 4 if stem.endswith("strI") else 3
        return f"{stem[:-cut]}-{stem[-cut:]}"
    if stem.endswith("Yc") and stem[-3:-2] in ("a", "A"):
        return stem[:-2] + "c"
    if stem.endswith(("iz", "uz")) and stem not in _ROOT_Z and not stem.endswith((*_ROOT_Z_ENDINGS, *LONG_BEFORE_CONSONANT)):
        return stem[:-1] + "s"
    return stem


def guess(stem: str, pos: str, gender: str) -> str:
    """The class of the stem in one gender. `stem` is already tidy; a hyphen marks a compound."""
    head, last = split_compound(stem)
    if pos == "num" and (numerals.is_special(stem) or numerals.is_genderless(stem)):
        return SPECIAL
    if pos in ("pron", "num", "adj") and not head:
        if pronouns.is_special(stem):
            return SPECIAL
        if stem in pronouns.CLASSES and not (pos == "adj" and stem == "sama"):        # sama "equal", not "all"
            return pronouns.CLASSES[stem]
    if special_nouns.is_special(last, gender) and not (head and last in ("pati", "saKi")):
        return SPECIAL
    if pos == "pron" and stem.endswith(("Bavat", "yAvat", "tAvat", "iyat", "kiyat")):
        return "mat"
    return _by_ending(last, stem.replace("-", ""), pos, gender)


def _by_ending(last: str, stem: str, pos: str, gender: str) -> str:
    end = stem[-1]
    if end in "aiu":
        return end
    if end == "A":
        if gender != "f":
            return "A_name" if stem == "hAhA" else "A_root"
        return "A_mother" if stem in _MOTHER else "A"
    if end == "I":
        return _long_i(last, stem, gender)
    if end == "U":
        return _long_u(last, stem, gender)
    if end == "f":
        agent = last in _MEASURERS or gender == "m" and last == "mAtf" or pos == "adj" and last == "yAtf"
        kin = not agent and (last in _KIN or last.endswith(_KIN_ENDINGS))
        return "f_kin" if kin else "f_agent"
    if end == "n":
        return _n_stem(stem)
    if end == "t":
        return _t_stem(stem, pos, gender)
    if end == "s":
        return _s_stem(stem, pos)
    if end == "c" and (stem.endswith(("yac", "udac", "nvac", "zvac")) or last in _AC_WORDS):
        return "ac"
    return "stop"


def _iy_or_y(last: str, stem: str) -> str:
    """iy/uv after one syllable or a cluster (BU, yavakrI), else y/v (senAnI) (6.4.77, 6.4.82, 6.4.83)."""
    cluster = stem[-2] not in VOWELS and stem[-3:-2] not in VOWELS and stem not in ("unnI", "ullU")
    return "" if syllable_count(last) == 1 and stem[-2:] not in ("nI", "RI", "sU", "lU", "pU") or cluster \
        or syllable_count(stem) == 1 else "y"


def _long_i(last: str, stem: str, gender: str) -> str:
    if gender == "f" and stem not in _ROOTS_I_F and (syllable_count(last) > 1 or last == _FROM_GNA):
        return "I_s" if stem in _KEEPS_S or stem.endswith("lakzmI") else "I"
    if gender != "f" and not stem.endswith(_ROOTS_I) and syllable_count(stem) > 1:
        return "I_name"
    if stem.endswith("DI"):
        return "I_root_y" if stem in ("praDI", "ADI") else "I_root"
    return "I_root_y" if _iy_or_y(last, stem) else "I_root"


def _long_u(last: str, stem: str, gender: str) -> str:
    if stem in _V_FROM_BU:
        return "U_root_v"
    if stem.endswith(("BU", "BrU")) or syllable_count(last) == 1 and last == stem:
        return "U_root"
    if gender == "f":
        return "U_root_v" if stem.endswith(_ROOTS_U_F) and stem != "vAsU" else "U"
    return ("U_root_v" if _iy_or_y(last, stem) else "U_root") if stem.endswith((*_ROOTS_U, "prU")) else "U_name"


def _n_stem(stem: str) -> str:
    if stem.endswith("in"):
        return "in"
    if stem.endswith(("pUzan", "aryaman")):
        return "an_short"
    return "han" if stem.endswith("han") and stem not in ("ahan", "mahan", "plIhan") and not stem.endswith("Ahan") else "an"


def _t_stem(stem: str, pos: str, gender: str) -> str:
    if not stem.endswith("at") or stem in _PLAIN_T or numerals.is_ten(stem):
        return "at_both" if stem in _AT_BOTH else "stop"
    if stem.endswith("mahat"):
        return "mahat"
    if stem == "pfzat" and pos == "n" and gender == "m":           # "drop, spotted deer", not a participle
        return "stop"
    for klass, words in (("at_redup", _AT_REDUP), ("at_weak", _AT_WEAK), ("at_both", _AT_BOTH)):
        if stem in words or klass == "at_weak" and stem.endswith("jagat"):
            return klass
    if stem in ("iyat", "kiyat"):
        return "mat"
    if stem.endswith(("mat", "vat")) and stem not in _NOT_MAT and gender != "f":
        return "mat"
    if gender == "m" or pos == "adj":
        return "at"
    return "stop"


def _s_stem(stem: str, pos: str) -> str:
    if stem.endswith(LONG_BEFORE_CONSONANT) or stem.endswith("As"):
        return "stop"
    if stem.endswith("Iyas") or stem in _YAS:
        return "yas"
    if stem.endswith("vidvas") or stem in _VAS or stem.endswith("ivas") and stem not in ("divas", "varivas"):
        return "vas"
    return "is" if stem[-2] in "iu" else "as"
