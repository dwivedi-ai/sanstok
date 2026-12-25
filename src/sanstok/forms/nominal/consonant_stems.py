"""Stems ending in a consonant.

Most take the plain endings; what varies is the shape of the stem: strong (N, A, V sg./du. and N, V pl.
of m./f.; N, A, V pl. of n.), middle (before bh- and s-) and weakest (before the other vowels).
Rules: note 03, sections 2.9-2.16 and 4.
"""

from __future__ import annotations

from dataclasses import dataclass

from .notation import Cells, Recipe, fill
from .sounds import VOWELS

_WEAK_ROWS = """
{w}+A {r}                    | {b}+ByAm {q}         | {b}+Bis {q}
{w}+e {r}                    | =                    | {b}+Byas {q}
{w}+as {r}                   | =                    | =
{w}+as {r}                   | {w}+os {r}           | {w}+Am {r}
{l}                          | =                    | {s}
"""


def _weak_rows(w: str, b: str, s: str, r: str = "", q: str = "", loc: str = "") -> str:
    """Instrumental to locative. w, b, s: the shape before vowels, before bh-, and the whole loc. pl."""
    return _WEAK_ROWS.format(w=w, b=b, s=s, r=r, q=q, l=loc or f"{w}+i {r}").strip()


def _mf(nom: str, strong: str, rules: str, weak: str, weak_rules: str, voc: str, rows: str) -> str:
    return "\n".join((
        f"{nom} | {strong}+O {rules} | {strong}+as {rules}",
        f"{strong}+am {rules} | = | {weak}+as {weak_rules}",
        rows,
        f"{voc} | 1 | 1"))


def _n(sg: str, du: str, pl: str, voc: str, rows: str) -> str:
    return "\n".join((f"{sg} | {du} | {pl}", "1 | 1 | 1", rows, f"{voc} | 1 | 1"))


_AN_LOC = "^+i / ~an+i 6.4.136"
_AN_ROWS = _weak_rows("^", "~a", "~a+su 8.2.7", q="8.2.7", loc=_AN_LOC)
_AT_ROWS = _weak_rows("~at", "~ad", "~at+su", q="8.2.39")
_IN_ROWS = _weak_rows("~in", "~i", "~i+su 8.2.7", q="8.2.7")
_VAS_ROWS = _weak_rows("^", "~ad", "~at+su 8.2.72", q="8.2.72 8.2.39")
_AS_ROWS = _weak_rows("~as", "~o", "~aH+su 8.2.66 8.3.15 / ~as+su 8.2.66 8.3.36 !usual", q="8.2.66 6.1.114")
_IS_ROWS = _weak_rows("~z", "~r", "~H+su 8.2.66 8.3.15 / ~z+su 8.2.66 8.3.36 !usual", r="8.3.59", q="8.2.66")
_AC_ROWS = _weak_rows("^", "~g", "~k+su 8.2.30 8.4.55", q="8.2.30 8.2.39")

_AN_STRONG = "6.4.8"
_N_LOSS = "7.1.20 7.1.72"

TABLES: dict[tuple[str, str], str] = {
    ("an", "m"): _mf("~A+ 6.4.8 6.1.68 8.2.7", "~An", _AN_STRONG, "^", "", "~an+ 6.1.68 8.2.8", _AN_ROWS),
    ("an", "n"): _n("~a+ 7.1.23 8.2.7", "^+I 7.1.19 / ~an+I 7.1.19 6.4.136 !usual", "~An+i 7.1.20 6.4.8",
                    "~an+ 7.1.23 8.2.8 / ~a+ 7.1.23 8.2.7 !usual", _AN_ROWS),
    ("an_short", "m"): _mf("~A+ 6.4.13 6.1.68 8.2.7", "~an", "6.4.12", "^", "", "~an+ 6.1.68 8.2.8", _AN_ROWS),
    ("an_short", "n"): _n("~a+ 7.1.23 8.2.7", "^+I 7.1.19 / ~an+I 7.1.19 6.4.136", "~An+i 7.1.20 6.4.12",
                          "~an+ 7.1.23 8.2.8 / ~a+ 7.1.23 8.2.7 !usual", _AN_ROWS),
    ("in", "m"): _mf("~I+ 6.4.13 6.1.68 8.2.7", "~in", "", "~in", "", "~in+ 6.1.68 8.2.8", _IN_ROWS),
    ("in", "n"): _n("~i+ 7.1.23 8.2.7", "~in+I 7.1.19", "~In+i 7.1.20 6.4.12",
                    "~in+ 7.1.23 8.2.8 / ~i+ 7.1.23 8.2.7 !usual", _IN_ROWS),
    ("mat", "m"): _mf("~An+ 7.1.70 6.4.14 6.1.68 8.2.23", "~ant", "7.1.70", "~at", "",
                      "~an+ 7.1.70 6.1.68 8.2.23", _AT_ROWS),
    ("mat", "n"): _n("~at+ 7.1.23", "~at+I 7.1.19", f"~ant+i {_N_LOSS}", "~at+ 7.1.23", _AT_ROWS),
    ("mahat", "m"): _mf("~An+ 7.1.70 6.4.10 6.1.68 8.2.23", "~Ant", "7.1.70 6.4.10", "~at", "",
                        "~an+ 7.1.70 6.1.68 8.2.23", _AT_ROWS),
    ("mahat", "n"): _n("~at+ 7.1.23", "~at+I 7.1.19", f"~Ant+i {_N_LOSS} 6.4.10", "~at+ 7.1.23", _AT_ROWS),
    ("at", "m"): _mf("~an+ 7.1.70 6.1.68 8.2.23", "~ant", "7.1.70", "~at", "", "~an+ 7.1.70 6.1.68 8.2.23", _AT_ROWS),
    ("at", "n"): _n("~at+ 7.1.23", "~ant+I 7.1.19 7.1.81", f"~ant+i {_N_LOSS}", "~at+ 7.1.23", _AT_ROWS),
    ("at_both", "n"): _n("~at+ 7.1.23", "~ant+I 7.1.19 7.1.80 / ~at+I 7.1.19 7.1.80 !usual", f"~ant+i {_N_LOSS}",
                         "~at+ 7.1.23", _AT_ROWS),
    ("at_weak", "n"): _n("~at+ 7.1.23", "~at+I 7.1.19", f"~ant+i {_N_LOSS}", "~at+ 7.1.23", _AT_ROWS),
    ("at_redup", "m"): _mf("~at+ 7.1.78 6.1.68", "~at", "7.1.78", "~at", "", "~at+ 7.1.78 6.1.68", _AT_ROWS),
    ("at_redup", "n"): _n("~at+ 7.1.23", "~at+I 7.1.19", "~ant+i 7.1.20 7.1.79 / ~at+i 7.1.20 7.1.79 !usual",
                          "~at+ 7.1.23", _AT_ROWS),
    ("vas", "m"): _mf("~An+ 7.1.70 6.4.10 6.1.68 8.2.23", "~AMs", "7.1.70 6.4.10 8.3.24", "^", "",
                      "~an+ 7.1.70 6.1.68 8.2.23", _VAS_ROWS),
    ("vas", "n"): _n("~at+ 7.1.23 8.2.72", "^+I 7.1.19", f"~AMs+i {_N_LOSS} 6.4.10 8.3.24", "~at+ 7.1.23 8.2.72",
                     _VAS_ROWS),
    ("yas", "m"): _mf("~An+ 7.1.70 6.4.10 6.1.68 8.2.23", "~AMs", "7.1.70 6.4.10 8.3.24", "~as", "",
                      "~an+ 7.1.70 6.1.68 8.2.23", _AS_ROWS),
    ("as", "m"): _mf("~As+ 6.4.14 6.1.68", "~as", "", "~as", "", "~as+ 6.1.68", _AS_ROWS),
    ("as", "n"): _n("~as+ 7.1.23", "~as+I 7.1.19", f"~AMs+i {_N_LOSS} 6.4.10 8.3.24", "~as+ 7.1.23", _AS_ROWS),
    ("is", "m"): _mf("~s+ 6.1.68", "~z", "8.3.59", "~z", "8.3.59", "~s+ 6.1.68", _IS_ROWS),
    ("is", "n"): _n("~s+ 7.1.23", "~z+I 7.1.19 8.3.59", f"$Mz+i {_N_LOSS} 6.4.10 8.3.24 8.3.58", "~s+ 7.1.23", _IS_ROWS),
    ("ac", "m"): _mf("~N+ 7.1.70 6.1.68 8.2.23 8.2.62", "~Yc", "7.1.70", "^", "", "~N+ 7.1.70 6.1.68 8.2.23 8.2.62",
                     _AC_ROWS),
    ("ac", "n"): _n("~k+ 7.1.23 8.2.30", "^+I 7.1.19", f"~Yc+i {_N_LOSS}", "~k+ 7.1.23 8.2.30", _AC_ROWS),
}
TABLES["at_both", "m"] = TABLES["at_weak", "m"] = TABLES["at", "m"]
TABLES["yas", "n"] = TABLES["as", "n"]

_LENGTH = {"a": "A", "i": "I", "u": "U", "f": "F"}
_NT_CLASSES = ("at", "at_both", "at_weak")
_CUT = {"an": 2, "an_short": 2, "han": 3, "in": 2, "mat": 2, "mahat": 2, "at": 2, "at_both": 2, "at_weak": 2,
        "at_redup": 2, "vas": 2, "yas": 2, "as": 2, "is": 1, "ac": 1}


def cells(klass: str, stem: str, gender: str) -> Cells | None:
    if klass == "stop":
        return _stop(stem, gender)
    if klass == "han":
        return _han(stem, gender)
    table = TABLES.get((klass, "m" if gender == "f" else gender))
    if table is None:
        return None
    base = stem[:-_CUT[klass]]
    if klass in _NT_CLASSES and stem.endswith("At"):              # yAt -> yAntam: the A is the root's own
        base, table = stem[:-1], table.replace("~a", "~")
    if klass == "is":
        table = table.replace("$", base[:-1] + _LENGTH.get(base[-1], base[-1]))
    weak, rules = _weakest(klass, stem)
    return fill(table, base, weak, rules)


def _weakest(klass: str, stem: str) -> tuple[str, tuple[str, ...]]:
    if klass in ("an", "an_short"):
        return _weakest_an(stem)
    if klass == "vas":
        return _weakest_vas(stem)
    if klass == "ac":
        return _weakest_ac(stem)
    return "", ()


def _weakest_an(stem: str) -> tuple[str, tuple[str, ...]]:
    """rAjan -> rAjY, but Atman stays: after a cluster ending in m or v the a is kept (6.4.137)."""
    base = stem[:-2]
    if len(base) > 1 and base[-1] in "mv" and base[-2] not in VOWELS:
        return stem, ("6.4.137",)
    if base[-1] in "cCjJ":
        return base + "Y", ("6.4.134", "8.4.40")
    return base + "n", ("6.4.134",)


def _weakest_vas(stem: str) -> tuple[str, tuple[str, ...]]:
    """vidvas -> viduz, tasTivas -> tasTuz (the linking i goes), ninIvas -> ninyuz."""
    base = stem[:-3]
    if base.endswith("i"):
        base = base[:-1]
    elif base[-1] in "IU":
        single = base[-2] not in VOWELS and base[-3:-2] in VOWELS
        base = base[:-1] + ({"I": "y"}.get(base[-1], "Uv" if base.endswith("BU") else "uv") if single else
                            {"I": "iy", "U": "uv"}[base[-1]])
    elif base[-1] == "u":
        base += "v"
    elif base[-1] == "f":
        base = base[:-1] + "r"
    return base + "uz", ("6.4.131", "6.1.108", "8.3.59")


def _weakest_ac(stem: str) -> tuple[str, tuple[str, ...]]:
    """pratyac -> pratIc, prAc stays, udac -> udIc, tiryac -> tiraSc."""
    if stem.endswith("tiryac"):
        return stem[:-3] + "aSc", ("6.4.138", "8.4.40")
    if stem.endswith("udac"):
        return stem[:-2] + "Ic", ("6.4.139",)
    if stem.endswith("yac"):
        return stem[:-3] + "Ic", ("6.4.138", "6.3.138")
    if stem.endswith("vac"):
        return stem[:-3] + "Uc", ("6.4.138", "6.3.138")
    if stem.endswith("ac"):
        return stem[:-2] + "Ac", ("6.4.138", "6.3.138")
    return stem, ("6.4.138", "6.3.138")


def _han(stem: str, gender: str) -> Cells:
    """vftrahan: short a in the strong forms (6.4.12); -Gn- before the weak vowels (7.3.54)."""
    base = stem[:-2]
    table = TABLES["an_short", "m" if gender == "f" else gender]
    return fill(table, base, stem[:-3] + "Gn", ("6.4.134", "7.3.54"))


# ------------------------------------------------------------------ all other consonants

_VOICED = {"k": "g", "w": "q", "t": "d", "p": "b"}
_CLASS = {**dict.fromkeys("kKgG", "k"), **dict.fromkeys("wWqQ", "w"), **dict.fromkeys("tTdD", "t"),
          **dict.fromkeys("pPbB", "p")}
_NASAL = {**dict.fromkeys("kKgG", "N"), **dict.fromkeys("cCjJ", "Y"), **dict.fromkeys("wWqQ", "R"),
          **dict.fromkeys("tTdD", "n"), **dict.fromkeys("pPbB", "m"), **dict.fromkeys("Szsh", "M")}
_ASPIRATE = {"b": "B", "g": "G", "q": "Q", "d": "D"}

_KVIN = ("diS", "dfS", "spfS", "sraj", "ftvij", "daDfz", "uzRih")      # these take k (8.2.62)
_EITHER_J = ("BrAj",)                                                    # two roots BrAj, one with k, one with w
_J_TO_W = ("rAj", "vrAj", "sfj", "mfj", "yaj", "Bfjj", "devej")  # these take w (8.2.36)
LONG_BEFORE_CONSONANT = ("ASis", "ASiz", "praSis", "praSiz", "sajus", "sajuz")
_EITHER_H = ("druh", "muh", "snuh", "snih", "zRuh", "zRih")            # k or w (8.2.33)

_VOWEL_ENDINGS = {(1, 2): "O", (1, 3): "as", (2, 1): "am", (2, 2): "O", (2, 3): "as", (3, 1): "A", (4, 1): "e",
                  (5, 1): "as", (6, 1): "as", (6, 2): "os", (6, 3): "Am", (7, 1): "i", (7, 2): "os",
                  (8, 2): "O", (8, 3): "as"}
_BH_ENDINGS = {(3, 2): "ByAm", (4, 2): "ByAm", (5, 2): "ByAm", (3, 3): "Bis", (4, 3): "Byas", (5, 3): "Byas"}


@dataclass(frozen=True, slots=True)
class Coda:
    """A stem at the end of a word: its shape before a pause, before bh- and before su, and why."""
    pause: str
    bh: str
    su: tuple[str, ...]
    rules: tuple[str, ...] = ()


def _codas(stem: str) -> list[Coda]:
    last, body = stem[-1], stem[:-1]
    if last == "r":                                            # gir -> gIr- (8.2.76), vAr stays
        long = body[:-1] + _LENGTH[body[-1]] + "r" if body[-1] in "iu" else stem
        return [Coda(long, long, (long,), ("8.2.76",) if long != stem else ())]
    if last == "h":
        return _codas_h(stem)
    if stem.endswith(LONG_BEFORE_CONSONANT):                   # ASis -> ASIr- (8.2.76)
        long = body[:-1] + _LENGTH[body[-1]]
        return [Coda(long + "s", long + "r", (long + "H", long + "z"), ("8.2.66", "8.2.76"))]
    if stem.endswith("As"):                                    # BAs -> BA- before bh- (8.3.22)
        return [Coda(stem, body, (body + "H", stem), ("8.2.66",))]
    if stem.endswith("Yc"):                                    # kruYc -> kruN
        return [Coda(body[:-1] + "N", body[:-1] + "N", (body[:-1] + "N", body[:-1] + "Nk"), ("8.2.23", "8.2.62"))]
    if stem.endswith("kz"):                                    # takz -> taw; vivakz -> vivak
        kept = stem.endswith(("vakz", "pakz", "Dakz"))
        return [_coda(body if kept else body[:-1] + "w", ("8.2.23",) if kept else ("8.2.29", "8.2.39"))]
    if stem.endswith(_EITHER_J):
        return [_coda(body + "w", ("8.2.36",)), _coda(body + "k", ("8.2.30",))]
    if stem.endswith(_KVIN):
        shape, rules = body + "k", ("8.2.62",)
    elif last in "cj":
        to_w = last == "j" and stem.endswith(_J_TO_W) and stem != "asfj"
        shape, rules = (body + "w", ("8.2.36",)) if to_w else (body + "k", ("8.2.30",))
    elif last in "CSz":
        shape, rules = body + "w", ("8.2.36",) if last != "z" else ("8.2.39",)
    elif last in _CLASS:
        shape = (_throw_back(body) if last in "GQDB" else body) + _CLASS[last]
        rules = ("8.2.39",) if last != _CLASS[last] else ()
    else:
        raise ValueError(f"no table for a stem in -{last}: {stem}")
    return [_coda(shape, rules)]


def _coda(shape: str, rules: tuple[str, ...]) -> Coda:
    su = (shape, shape + "t") if shape[-1] == "w" else (shape,)   # viwsu or viwtsu (8.3.29)
    return Coda(shape, shape[:-1] + _VOICED[shape[-1]], su, rules)


def _codas_h(stem: str) -> list[Coda]:
    body, thrown = stem[:-1], _throw_back(stem[:-1])
    if stem.endswith("nah"):
        return [_coda(body + "t", ("8.2.34",))]
    if stem.endswith(_KVIN):
        return [_coda(body + "k", ("8.2.62",))]
    if stem.endswith(_EITHER_H):
        return [_coda(thrown + "k", ("8.2.33", "8.2.37")), _coda(thrown + "w", ("8.2.33", "8.2.37"))]
    if stem.endswith(("duh", "dih", "dah")):
        return [_coda(thrown + "k", ("8.2.32", "8.2.37"))]
    return [_coda(body + "w", ("8.2.31",))]


def _throw_back(body: str) -> str:
    """buD -> But: a root in b, g, d hands its aspiration back to its first sound (8.2.37)."""
    i = len(body) - 1
    while i >= 0 and body[i] not in VOWELS:
        i -= 1
    i -= 1
    while i > 0 and body[i] in "yrlv":                         # druh -> Druk
        i -= 1
    return body[:i] + _ASPIRATE[body[i]] + body[i + 1:] if i >= 0 and body[i] in _ASPIRATE else body


def _stop(stem: str, gender: str) -> Cells:
    """vAc, marut, diS, gir: plain endings on an unchanging stem; only the last sound adapts."""
    codas = _codas(stem)
    if stem.endswith(LONG_BEFORE_CONSONANT):
        stem = stem[:-1] + "z"
    out: Cells = {key: (Recipe(stem, e),) for key, e in _VOWEL_ENDINGS.items()}
    for key, e in _BH_ENDINGS.items():
        out[key] = tuple(Recipe(c.bh, e, (*c.rules, "8.2.39") if c.bh[-1] in "gqdb" else c.rules) for c in codas)
    out[7, 3] = tuple(Recipe(shape, "su", (*c.rules, "8.3.29") if i else c.rules)
                      for c in codas for i, shape in enumerate(c.su))
    if stem.endswith("pAd") and stem != "pAd":                 # catuzpAd -> catuzpadA (6.4.130)
        for key in ((2, 3), (3, 1), (4, 1), (5, 1), (6, 1), (6, 2), (6, 3), (7, 1), (7, 2)):
            out[key] = (Recipe(stem[:-2] + "ad", _VOWEL_ENDINGS[key], ("6.4.130",)),)
    lost = "7.1.23" if gender == "n" else "6.1.68"
    out[1, 1] = out[8, 1] = tuple(Recipe(c.pause, "", (lost, *c.rules)) for c in codas)
    if gender == "n":
        out[1, 2] = (Recipe(out[3, 1][0].stem, "I", ("7.1.19",)),)
        out[1, 3] = (Recipe(_nasalised(stem), "i", ("7.1.20", "7.1.72")),)
        for number in (1, 2, 3):
            out[2, number] = out[8, number] = out[1, number]
    return out


def _nasalised(stem: str) -> str:
    """The n put before the last consonant in the neuter plural: jagat -> jagant (7.1.72)."""
    last = stem[-1]
    return stem[:-1] + _NASAL[last] + last if last in _NASAL and stem[-2] in VOWELS else stem
