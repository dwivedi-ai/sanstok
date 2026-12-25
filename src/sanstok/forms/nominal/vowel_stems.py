"""Stems ending in a vowel. Notation: see `notation`. Rules: note 03, sections 1, 2 and 7."""

from __future__ import annotations

from dataclasses import replace

from .notation import Cells, Recipe, fill, merge

A_M = """
~a+s                         | ~a+O                 | ~A+s 6.1.102
~a+m 6.1.107                 | ~a+O                 | ~A+n 6.1.102 6.1.103
~a+ina 7.1.12                | ~A+ByAm 7.3.102      | ~a+Es 7.1.9
~A+ya 7.1.13 7.3.102         | =                    | ~e+Byas 7.3.103
~a+At 7.1.12                 | =                    | =
~a+sya 7.1.12                | ~e+os 7.3.104        | ~A+nAm 7.1.54 6.4.3
~a+i                         | =                    | ~e+su 7.3.103
~a+ 6.1.69                   | 1                    | 1
"""
_A_N_TOP = "~a+m 7.1.24 6.1.107 | ~a+I 7.1.19 | ~A+ni 7.1.20 7.1.72 6.4.8"
A_N = "\n".join([_A_N_TOP, "1 | 1 | 1", *A_M.strip().splitlines()[2:]])

AA_F = """
~A+ 6.1.68                   | ~A+I 7.1.18          | ~A+as
~A+m 6.1.107                 | =                    | ~A+as
~e+A 7.3.105                 | ~A+ByAm              | ~A+Bis
~A+yE 7.3.113                | =                    | ~A+Byas
~A+yAs 7.3.113               | =                    | =
~A+yAs 7.3.113               | ~e+os 7.3.105        | ~A+nAm 7.1.54
~A+yAm 7.3.113 7.3.116       | =                    | ~A+su
~e+ 7.3.106                  | 1                    | 1
"""
AA_MOTHER = AA_F.replace("~e+ 7.3.106 ", "~a+ 7.3.107 ")
AA_ROOT = """
~A+s                         | ~A+O                 | ~A+as
~A+m 6.1.107                 | =                    | ~+as 6.4.140
~+A 6.4.140                  | ~A+ByAm              | ~A+Bis
~+e 6.4.140                  | =                    | ~A+Byas
~+as 6.4.140                 | =                    | =
~+as 6.4.140                 | ~+os 6.4.140         | ~+Am 6.4.140
~+i 6.4.140                  | =                    | ~A+su
~A+s                         | 1                    | 1
"""
AA_NAME = """
~A+s                         | ~A+O                 | ~A+as
~A+m 6.1.107                 | =                    | ~A+n 6.1.102 6.1.103
~A+A                         | ~A+ByAm              | ~A+Bis
~A+e                         | =                    | ~A+Byas
~A+as                        | =                    | =
~A+as                        | ~A+os                | ~A+Am
~A+i                         | =                    | ~A+su
~A+s                         | 1                    | 1
"""

I_M = """
~i+s                         | ~I+ 6.1.102          | ~e+as 7.3.109
~i+m 6.1.107                 | =                    | ~I+n 6.1.102 6.1.103
~i+nA 7.3.120                | ~i+ByAm              | ~i+Bis
~e+e 7.3.111                 | =                    | ~i+Byas
~e+s 7.3.111 6.1.110         | =                    | =
~e+s 7.3.111 6.1.110         | ~i+os                | ~I+nAm 7.1.54 6.4.3
~+O 7.3.119                  | =                    | ~i+su
~e+ 7.3.108                  | 1                    | 1
"""
I_F = """
~i+s                                          | ~I+ 6.1.102  | ~e+as 7.3.109
~i+m 6.1.107                                  | =            | ~I+s 6.1.102
~i+A                                          | ~i+ByAm      | ~i+Bis
~e+e 7.3.111 / ~i+E 1.4.6 7.3.112             | =            | ~i+Byas
~e+s 7.3.111 6.1.110 / ~i+As 1.4.6 7.3.112 !usual | =        | =
~e+s 7.3.111 6.1.110 / ~i+As 1.4.6 7.3.112 !usual | ~i+os    | ~I+nAm 7.1.54 6.4.3
~+O 7.3.119 / ~i+Am 1.4.6 7.3.117             | =            | ~i+su
~e+ 7.3.108                                   | 1            | 1
"""
I_N = """
~i+ 7.1.23                   | ~i+nI 7.1.19 7.1.73  | ~I+ni 7.1.20 7.1.72 6.4.8
1                            | 1                    | 1
~i+nA 7.1.73                 | ~i+ByAm              | ~i+Bis
~i+ne 7.1.73                 | =                    | ~i+Byas
~i+nas 7.1.73                | =                    | =
~i+nas 7.1.73                | ~i+nos 7.1.73        | ~I+nAm 7.1.54 6.4.3
~i+ni 7.1.73                 | =                    | ~i+su
~i+ 7.1.23 / ~e+ 7.3.108     | 1                    | 1
"""
# Neuter adjectives may also use the masculine endings here (7.1.74).
I_N_ADJ = """
- | - | -
- | - | -
- | - | -
~e+e 7.1.74 7.3.111          | -                    | -
~e+s 7.1.74 7.3.111 6.1.110  | -                    | -
~e+s 7.1.74 7.3.111 6.1.110  | ~i+os 7.1.74         | -
~+O 7.1.74 7.3.119           | =                    | -
- | - | -
"""

II_F = """
~I+ 6.1.68                   | ~I+O                 | ~I+as
~I+m 6.1.107                 | =                    | ~I+s 6.1.102
~I+A                         | ~I+ByAm              | ~I+Bis
~I+E 7.3.112                 | =                    | ~I+Byas
~I+As 7.3.112                | =                    | =
~I+As 7.3.112                | ~I+os                | ~I+nAm 7.1.54
~I+Am 7.3.116                | =                    | ~I+su
~i+ 7.3.107                  | 1                    | 1
"""
II_F_S = II_F.replace("~I+ 6.1.68 ", "~I+s ")

# Root nouns: % is iy/uv (DI, BU) or y/v (senAnI, KalapU); @ is the rule that chooses it.
_ROOT_M = """
~I+s                         | ~%+O @               | ~%+as @
~%+am @                      | =                    | ~%+as @
~%+A @                       | ~I+ByAm              | ~I+Bis
~%+e @                       | =                    | ~I+Byas
~%+as @                      | =                    | =
~%+as @                      | ~%+os @              | ~%+Am @
~%+i @                       | =                    | ~I+su
~I+s                         | 1                    | 1
"""
_ROOT_F = """
~I+s                                 | ~%+O @       | ~%+as @
~%+am @                              | =            | ~%+as @
~%+A @                               | ~I+ByAm      | ~I+Bis
~%+e @ / ~%+E @ 1.4.6 7.3.112        | =            | ~I+Byas
~%+as @ / ~%+As @ 1.4.6 7.3.112      | =            | =
~%+as @ / ~%+As @ 1.4.6 7.3.112      | ~%+os @      | ~%+Am @ / ~I+nAm 1.4.5 7.1.54
~%+i @ / ~%+Am @ 1.4.6 7.3.116       | =            | ~I+su
~I+s                                 | 1            | 1
"""
_ROOT_NADI = """
~I+s                         | ~%+O @               | ~%+as @
~%+am @                      | =                    | ~%+as @
~%+A @                       | ~I+ByAm              | ~I+Bis
~%+E @ 7.3.112               | =                    | ~I+Byas
~%+As @ 7.3.112              | =                    | =
~%+As @ 7.3.112              | ~%+os @              | ~I+nAm 7.1.54
~%+Am @ 7.3.116              | =                    | ~I+su
~i+ 7.3.107                  | 1                    | 1
"""
II_NAME = """
~I+s                         | ~I+O                 | ~I+as
~I+m 6.1.107                 | =                    | ~I+n 6.1.102 6.1.103
~I+A                         | ~I+ByAm              | ~I+Bis
~I+e                         | =                    | ~I+Byas
~I+as                        | =                    | =
~I+as                        | ~I+os                | ~I+Am
~I+i                         | =                    | ~I+su
~I+s                         | 1                    | 1
"""

# @ is ~Ar (kartf) or ~ar (pitf), $ the rules for it.
_R_M = """
~A+ 7.1.94                   | @+O $                | @+as $
@+am $                       | =                    | ~F+n 6.1.102 6.1.103
~f+A                         | ~f+ByAm              | ~f+Bis
~f+e                         | =                    | ~f+Byas
~u+s 6.1.111                 | =                    | =
~u+s 6.1.111                 | ~f+os                | ~F+nAm 7.1.54 6.4.3
~ar+i 7.3.110                | =                    | ~f+su
~ar+ 7.3.110                 | 1                    | 1
"""
R_N = """
~f+ 7.1.23                                 | ~f+nI 7.1.19 7.1.73                 | ~F+ni 7.1.20 7.1.72 6.4.8
1                                          | 1                                   | 1
~f+nA 7.1.73 / ~f+A 7.1.74                 | ~f+ByAm                             | ~f+Bis
~f+ne 7.1.73 / ~f+e 7.1.74                 | =                                   | ~f+Byas
~f+nas 7.1.73 / ~u+s 7.1.74 6.1.111        | =                                   | =
~f+nas 7.1.73 / ~u+s 7.1.74 6.1.111        | ~f+nos 7.1.73 / ~f+os 7.1.74        | ~F+nAm 7.1.54 6.4.3
~f+ni 7.1.73 / ~ar+i 7.1.74 7.3.110        | =                                   | ~f+su
~f+ 7.1.23 / ~ar+ 7.3.110                  | 1                                   | 1
"""

GO = """
~O+s 7.1.90                  | ~Av+O 7.1.90         | ~Av+as 7.1.90
~A+m 6.1.93                  | =                    | ~A+s 6.1.93
~o+A                         | ~o+ByAm              | ~o+Bis
~o+e                         | =                    | ~o+Byas
~o+s 6.1.110                 | =                    | =
~o+s 6.1.110                 | ~o+os                | ~o+Am
~o+i                         | =                    | ~o+su
~O+s 7.1.90                  | 1                    | 1
"""
NAU = """
~O+s | ~O+O | ~O+as
~O+am | = | ~O+as
~O+A | ~O+ByAm | ~O+Bis
~O+e | = | ~O+Byas
~O+as | = | =
~O+as | ~O+os | ~O+Am
~O+i | = | ~O+su
~O+s | 1 | 1
"""
RAI = """
~A+s 7.2.85 | ~E+O | ~E+as
~E+am | = | ~E+as
~E+A | ~A+ByAm 7.2.85 | ~A+Bis 7.2.85
~E+e | = | ~A+Byas 7.2.85
~E+as | = | =
~E+as | ~E+os | ~E+Am
~E+i | = | ~A+su 7.2.85
~A+s 7.2.85 | 1 | 1
"""

# Pronouns in -a: tad (ta-), yad (ya-), kim (ka-), sarva, anya ...
PRON_M = """
~a+s                         | ~a+O                 | ~a+I 7.1.17
~a+m 6.1.107                 | ~a+O                 | ~A+n 6.1.102 6.1.103
~a+ina 7.1.12                | ~A+ByAm 7.3.102      | ~a+Es 7.1.9
~a+smE 7.1.14                | =                    | ~e+Byas 7.3.103
~a+smAt 7.1.15               | =                    | =
~a+sya 7.1.12                | ~e+os 7.3.104        | ~e+sAm 7.1.52 7.3.103
~a+smin 7.1.15               | =                    | ~e+su 7.3.103
~a+ 6.1.69                   | 1                    | 1
"""
PRON_N = "\n".join([_A_N_TOP, "1 | 1 | 1", *PRON_M.strip().splitlines()[2:]])
PRON_N_T = PRON_N.replace("~a+m 7.1.24 6.1.107", "~a+t 7.1.25").replace("~a+ 6.1.69", "~a+t 7.1.25")
PRON_F = """
~A+ 6.1.68                   | ~A+I 7.1.18          | ~A+as
~A+m 6.1.107                 | =                    | ~A+as
~e+A 7.3.105                 | ~A+ByAm              | ~A+Bis
~a+syE 7.3.114               | =                    | ~A+Byas
~a+syAs 7.3.114              | =                    | =
~a+syAs 7.3.114              | ~e+os 7.3.105        | ~A+sAm 7.1.52
~a+syAm 7.3.114 7.3.116      | =                    | ~A+su
~e+ 7.3.106                  | 1                    | 1
"""




def _to_u(table: str) -> str:
    """The same table for -u, -U: only the stem's own vowel changes."""
    for a, b in (("~i", "~u"), ("~I", "~U"), ("~e", "~o")):
        table = table.replace(a, b)
    return table


def _root(table: str, glide: str, rule: str) -> str:
    return table.replace("%", glide).replace("@", rule)


def _kin(strong: str, rules: str, gender: str) -> str:
    table = _R_M.replace("@", strong).replace("$", rules)
    return table if gender == "m" else table.replace("~F+n 6.1.102 6.1.103", "~F+s 6.1.102")


_AGENT = ("~Ar", "7.3.110 6.4.11")
_KIN = ("~ar", "7.3.110")

_R_NR = _kin(*_KIN, "m").replace("~F+nAm 7.1.54 6.4.3", "~f+nAm 7.1.54 6.4.6 / ~F+nAm 7.1.54 6.4.6 !usual")

TABLES: dict[tuple[str, str], str] = {
    ("a", "m"): A_M, ("a", "n"): A_N,
    ("A", "f"): AA_F, ("A_mother", "f"): AA_MOTHER,
    ("A_root", "m"): AA_ROOT, ("A_root", "f"): AA_ROOT, ("A_name", "m"): AA_NAME,
    ("i", "m"): I_M, ("i", "f"): I_F, ("i", "n"): I_N,
    ("u", "m"): _to_u(I_M), ("u", "f"): _to_u(I_F), ("u", "n"): _to_u(I_N),
    ("I", "f"): II_F, ("I_s", "f"): II_F_S, ("U", "f"): _to_u(II_F_S), ("I_name", "m"): II_NAME, ("U_name", "m"): _to_u(II_NAME),
    ("I_root", "m"): _root(_ROOT_M, "iy", "6.4.77"), ("I_root", "f"): _root(_ROOT_F, "iy", "6.4.77"),
    ("I_root_y", "m"): _root(_ROOT_M, "y", "6.4.82"), ("I_root_y", "f"): _root(_ROOT_M, "y", "6.4.82"),
    ("I_root_y", "nadi"): _root(_ROOT_NADI, "y", "6.4.82"),
    ("U_root", "m"): _to_u(_root(_ROOT_M, "uv", "6.4.77")), ("U_root", "f"): _to_u(_root(_ROOT_F, "uv", "6.4.77")),
    ("U_root_v", "m"): _to_u(_root(_ROOT_M, "v", "6.4.83")),
    ("U_root_v", "f"): _to_u(_root(_ROOT_M, "v", "6.4.83")),
    ("U_root_v", "nadi"): _to_u(_root(_ROOT_NADI, "v", "6.4.83")),
    ("f_agent", "m"): _kin(*_AGENT, "m"), ("f_agent", "f"): _kin(*_AGENT, "f"), ("f_agent", "n"): R_N,
    ("f_kin", "m"): _kin(*_KIN, "m"), ("f_kin", "f"): _kin(*_KIN, "f"), ("f_kin", "n"): R_N,
    ("pron", "m"): PRON_M, ("pron", "n"): PRON_N, ("pron", "f"): PRON_F, ("pron_t", "n"): PRON_N_T,
}


def _only(cells: Cells, *keys: tuple[int, int]) -> Cells:
    return {key: cells[key] for key in keys}


# Forms seen beside the regular ones (counts in note 03), with the note that explains them.
_ALSO: dict[tuple[str, str], tuple[tuple[int, int], Recipe]] = {
    ("lakzmI", "f"): ((1, 1), Recipe("lakzmI", "", ("6.1.68",), "rare", "no_s")),
    ("tandrI", "f"): ((1, 1), Recipe("tandrI", "", ("6.1.68",), "permitted", "no_s")),
    ("vaDU", "f"): ((2, 1), Recipe("vaDv", "am", ("6.1.77",), "rare", "verse")),
    ("suBrU", "f"): ((8, 1), Recipe("suBru", "", ("7.3.107",), "usual", "suBru")),
}

_DAY_COMPOUNDS = ("Ahna", "vyahna", "tryahna", "caturahna", "zaqahna")
CLASSES = {klass for klass, _ in TABLES} | {"pron_m", "pron_free", "pron_plural", "pron_order"}

# Which cells of the pronoun pattern an "optional" word may borrow, and whether it leads there.
_FREE_CELLS = ((1, 3), (5, 1), (7, 1), (8, 3))
_ORDER_CELLS = ((4, 1), (5, 1), (6, 1), (7, 1))


def cells(klass: str, stem: str, gender: str, adjective: bool = False) -> Cells | None:
    """The table of a vowel stem, or None if the class does not exist in that gender."""
    base = stem[:-1]
    if klass.startswith("pron"):
        return _pronominal(klass, stem, gender)
    if klass[:2] in ("I_", "U_", "A_") and gender == "n":
        return _shortened(klass, stem)
    if klass in ("I_root_y", "U_root_v"):
        return _y_root(klass, stem, gender)
    table = _R_NR if stem == "nf" and gender == "m" else TABLES.get((klass, gender))
    if table is None:
        return None
    out = fill(table, base)
    if stem == "nI":
        out[7, 1] = (Recipe("niy", "Am", ("6.4.77", "7.3.116")),)
    if gender == "n" and klass in ("i", "u") and adjective:
        extra = I_N_ADJ if klass == "i" else _to_u(I_N_ADJ)
        out = merge(out, fill(extra, base))
    if stem.endswith(_DAY_COMPOUNDS) and gender == "m":       # maDyAhna (6.3.110)
        out[7, 1] += (Recipe(base, "i", ("6.3.110", "6.4.136")), Recipe(base[:-1] + "an", "i", ("6.3.110", "6.4.136")))
    return _with_seen(out, stem, gender)


def _with_seen(cells: Cells, stem: str, gender: str) -> Cells:
    if (stem, gender) in _ALSO:
        key, recipe = _ALSO[stem, gender]
        cells[key] += (recipe,)
    return cells


def _y_root(klass: str, stem: str, gender: str) -> Cells:
    """senAnI, KalapU: plain endings. punarBU f. has the nadI endings, praDI may have either."""
    base = stem[:-1]
    plain = fill(TABLES[klass, gender], base)
    if klass == "I_root_y" and base[-1] in "nR":            # senAnyAm (7.3.116)
        plain[7, 1] = (Recipe(base + "y", "Am", ("6.4.82", "7.3.116")),)
    elif klass == "I_root_y" and base.endswith("D"):
        return merge(plain, fill(TABLES[klass, "nadi"], base), "permitted", "pradhi")
    elif stem.endswith("BU") and gender == "f":
        nadi = fill(TABLES[klass, "nadi"], base)
        return nadi if stem == "punarBU" else merge(nadi, plain, "permitted")
    return plain


def _shortened(klass: str, stem: str) -> Cells:
    """A root noun as a neuter adjective: suDI -> suDi (1.2.47), with suDiyA beside suDinA (7.1.74)."""
    base, short = stem[:-1], {"I": "i", "U": "u", "A": "a"}[stem[-1]]
    if short == "a":
        return fill(TABLES["a", "n"], base)
    out = fill(TABLES[short, "n"], base)
    root = cells(klass, stem, "m")
    return out if root is None else merge(out, _tag(_only(root, (3, 1), (4, 1), (5, 1), (6, 1), (6, 2), (6, 3), (7, 1), (7, 2)), "7.1.74"))


def _pronominal(klass: str, stem: str, gender: str) -> Cells:
    base = stem[:-1]
    if klass in ("pron_t", "pron_m"):
        table = TABLES.get((klass, gender)) or TABLES["pron", gender]
        return fill(table, base)
    pronoun = fill(TABLES["pron", gender], base)
    plain = fill(TABLES["A" if gender == "f" else "a", gender], base)
    if klass == "pron_free":                     # pUrva: like sarva, optionally like deva (7.1.16)
        return pronoun if gender == "f" else merge(pronoun, _tag(_only(plain, *_FREE_CELLS), "7.1.16"))
    if klass == "pron_plural":                   # praTama: like deva, optionally praTame (1.1.33)
        return plain if gender != "m" else merge(plain, _tag(_only(pronoun, (1, 3), (8, 3)), "1.1.33"))
    if klass == "pron_order":                    # dvitIya: like deva, optionally dvitIyasmE
        keys = _ORDER_CELLS if gender == "f" else ((4, 1), (5, 1), (7, 1))
        return merge(plain, _tag(_only(pronoun, *keys), "7.3.115"))
    raise ValueError(klass)


def _tag(cells: Cells, rule: str) -> Cells:
    return {key: tuple(replace(r, rules=(*r.rules, rule)) for r in options) for key, options in cells.items()}
