"""From our verbs to the way DCS writes them: A + gam is Agam, class 10 kaT is kaTay, causative BU is BAvay, tF is tf."""

from __future__ import annotations

from collections.abc import Iterable

from ..contracts import VerbSpec
from .align import joins, pausa
from .models import Homonym
from .spelling import key

# Bare roots that DCS spells alike, by our root and class. Read off the DCS glosses; its own class numbers are unusable
# for bare roots (gam is given as "6. A").
_SAME_SPELLING = {
    ("kf", 8): 156168, ("kF", 6): 156169, ("as", 2): 156122, ("as", 4): 156123, ("dA", 3): 157372, ("dA", 1): 157372,
    ("do", 4): 159267, ("dA", 2): 159267, ("vid", 2): 158058, ("vid", 6): 157306, ("pA", 1): 157391, ("pA", 2): 157846,
    ("iz", 6): 156131, ("iz", 4): 156132, ("DA", 3): 157327, ("De", 1): 157864, ("Buj", 7): 157293, ("Buj", 6): 159198,
    ("mf", 6): 157973, ("mF", 9): 218927, ("vas", 1): 157283, ("vas", 2): 157303, ("vf", 5): 158094, ("vf", 9): 159014,
    ("siD", 4): 158146, ("siD", 1): 158145, ("aS", 9): 156121, ("aS", 5): 156119, ("gE", 1): 156220, ("gA", 3): 156219,
    ("As", 2): 156126, ("naS", 4): 157399, ("jF", 4): 157149, ("jF", 9): 157149, ("kzi", 1): 156197, ("kzi", 5): 156197,
    ("kzi", 9): 156197, ("kzi", 6): 156196, ("ci", 5): 156254, ("ci", 3): 157728, ("mA", 2): 157962, ("mA", 3): 157962,
    ("gF", 9): 156228, ("gF", 6): 156229, ("hf", 1): 157558, ("nI", 1): 157259, ("SI", 2): 157336, ("tan", 8): 157173,
    ("ruD", 7): 158015, ("maT", 1): 158812, ("mfd", 9): 158891, ("rA", 2): 158909,
}
_STRONG = {"i": "e", "I": "e", "u": "o", "U": "o", "f": "ar", "F": "ar", "x": "al"}
_LONG = {"i": "E", "I": "E", "u": "O", "U": "O", "f": "Ar", "F": "Ar", "a": "A"}
_CAUSATIVE = {
    "han": "GAtay", "pA": "pAyay", "prI": "prIRay", "duz": "dUzay", "ruh": "ropay", "f": "arpay",
    "ji": "jApay", "BI": "BIzay", "smi": "smApay", "pF": "pUray", "pf": "pUray", "DU": "DUnay",
}
# Where DCS files forms of a root under another word: paSyati, kAmayate, gopAyati, or simply spells it otherwise.
_ALSO = {
    "dfS": ("paS",), "kam": ("kAmay",), "gup": ("gopAy",), "siv": ("sIv",), "sparD": ("spfD",), "manT": ("maT",),
}
_AS_ONE = {("parA", "ay", ""): "palAy", ("aDi", "i", "causative"): "aDyApay"}


def joined(written: str) -> set[str]:
    """"ni-sad" in every way it may be written in one: nizad, nisad."""
    *prefixes, root = written.split("-")
    return _with_prefixes(prefixes, _root_forms(root))


def spellings(spec: VerbSpec) -> set[str]:
    """Every way DCS may write the verb. Most of these do not exist; the caller keeps those that do."""
    if spec.prefixes and (whole := _AS_ONE.get((spec.prefixes[-1], spec.root, spec.derived))):
        return _with_prefixes(spec.prefixes[:-1], [whole])
    bare = [spec.root, *_ALSO.get(spec.root, ())]
    if spec.root == "kf" and spec.prefixes and spec.prefixes[-1] in ("sam", "pari", "upa"):
        bare.append("skf")                         # saMskaroti, parizkaroti
    if spec.derived == "causative" or spec.gana == 10:
        bare = [stem for root in bare for stem in _ay_stems(root)]
    elif spec.derived:
        return set()                               # desideratives and intensives: look them up by their own stem
    else:
        bare = [form for root in bare for form in _root_forms(root)]
    return _with_prefixes(spec.prefixes, bare)


def has_prefixes(word: Homonym, spec: VerbSpec) -> bool:
    """DCS counts the s of saMskf and parizkf to the prefix."""
    ours = _with_prefixes(spec.prefixes[:-1], spec.prefixes[-1:]) if spec.prefixes else {""}
    theirs = {word.prefixes, word.prefixes.rstrip("sz")}
    return not {_plain(p) for p in ours}.isdisjoint(_plain(p) for p in theirs)


def _plain(prefix: str) -> str:
    return key(pausa(prefix), None)


def bare_id(spec: VerbSpec) -> int | None:
    return None if spec.prefixes or spec.derived else _SAME_SPELLING.get((spec.root, spec.gana))


def of_class(spec: VerbSpec, found: list[Homonym]) -> list[Homonym]:
    """Parts homonyms with prefixes, vikaroti (8) from vikirati (6): there DCS lists the classes it met, main one first."""
    if not spec.prefixes or spec.derived:
        return found
    main = [word for word in found if word.grammar.startswith(f"{spec.gana}.")]
    return main or [word for word in found if f",{spec.gana}." in word.grammar] or found


def _root_forms(root: str) -> list[str]:
    if root.endswith("F"):
        return [root[:-1] + "f"]
    return [root, root[:-1] + "A"] if root[-1:] in "Eeo" and len(root) > 1 else [root]


def _ay_stems(root: str) -> set[str]:
    out = {root + "ay"}
    if root in _CAUSATIVE:
        out.add(_CAUSATIVE[root])
    if root[-1:] in "AEeo":
        out |= {root[:-1] + "Apay", root[:-1] + "apay"}
    at = max((i for i, c in enumerate(root) if c in "aAiIuUfFxeEoO"), default=0)
    for grade in (_STRONG, _LONG):
        if root[at] in grade:
            stem = root[:at] + grade[root[at]] + root[at + 1:]
            for diphthong, open_ in (("e", "ay"), ("o", "av"), ("E", "Ay"), ("O", "Av")):
                if stem.endswith(diphthong):
                    stem = stem[:-1] + open_
            out.add(stem + "ay")
    return out


def _with_prefixes(prefixes: Iterable[str], bare: Iterable[str]) -> set[str]:
    out = set(bare)
    for prefix in reversed(list(prefixes)):
        out = {word for tail in out for word in _join(prefix, tail)}
    return out


def _join(prefix: str, tail: str) -> set[str]:
    out = set()
    for cut, mid, lost in joins(prefix[-2:], tail[:2]):
        head = prefix[:len(prefix) - cut] + mid
        rest = tail[lost:]
        out.add(head + rest)
        out.add(head + rest.replace("n", "R", 1))
        if rest[:1] == "s":                        # nizad, pratizWA
            out.add(head + "z" + {"t": "w", "T": "W"}.get(rest[1:2], rest[1:2]) + rest[2:])
        if prefix[-1:] == "d" and rest[:2] in ("st", "sT"):
            out.add(prefix[:-1] + "t" + rest[1:])  # utTA, uttamB
    return out
