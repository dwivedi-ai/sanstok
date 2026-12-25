"""Joining the stems of a compound.

Without a `kind` only sound rules apply. With one, the first and last members also take the changes that belong to
that kind and that notes 05 section 7 lists: mahat + rAjan = mahArAja (tatpurusha), mAtf + pitf = mAtApitf (dvandva).
The result is a stem; declining it is the work of `sanstok.forms`.
"""

from __future__ import annotations

from collections.abc import Sequence
from itertools import pairwise, product
from typing import Literal

from ..text.sounds import CONSONANTS
from .joining import all_edits, prepare
from .shapes import Edit, Joined

Kind = Literal["tatpurusha", "karmadharaya", "dvigu", "bahuvrihi", "dvandva", "avyayibhava"]
_KEEP = 24                                                    # variants multiply with the members; the first are the usual ones

_PARTS = frozenset({"sarva", "pUrva", "apara", "maDya", "sAya", "atara", "uttara"})      # part of a day (5.4.87-88)
_NUMBERS = frozenset({"dvi", "tri", "catur", "catuH", "paYcan", "paYca"})
_BLOCKS_CHANGE = frozenset({"a", "an", "su", "ati"})                                      # 5.4.69, 5.4.71

_LAST: dict[str, tuple[tuple[str, str, str], ...]] = {
    "tatpurusha": (("rAjan", "rAja", "5.4.91"), ("saKi", "saKa", "5.4.91"), ("ahan", "aha", "5.4.91"), ("go", "gava", "5.4.92"),
                   ("paTin", "paTa", "5.4.74"), ("pur", "pura", "5.4.74"), ("fc", "fca", "5.4.74")),
    "bahuvrihi": (("akzi", "akza", "5.4.113"), ("sakTi", "sakTa", "5.4.113"), ("paTin", "paTa", "5.4.74")),
}
_AFTER_SU_DUS = {"prajA": ("prajas", "5.4.122"), "meDA": ("meDas", "5.4.122"), "hfdaya": ("hfd", "5.4.150")}


def compound(members: Sequence[str], kind: Kind | None = None) -> list[Joined]:
    """The members as one word, usual form first. `at` is the seam before the last member."""
    stems, rules = _reshaped([m for m in members if m], kind)
    if not stems:
        return []
    stems = ["dyu" if a == "div" and b[0] in CONSONANTS else a for a, b in pairwise(stems)] + stems[-1:]   # dyuloka (6.1.131)
    if len(stems) == 1:
        return [Joined(stems[0], rules, len(stems[0]))]
    options = [_edits(a, b) for a, b in pairwise(stems)]
    out: dict[str, Joined] = {}
    for choice in product(*options):
        text, used, at = stems[0], list(rules), 0
        for member, following, (ready, e) in zip(stems, stems[1:], choice, strict=False):
            text = _ending_in(text, member, ready)
            at = len(text) - e.drop_a
            text = text[:at] + e.mid + following[e.drop_b :]
            used += [r for r in e.rules if r not in used]
        out.setdefault(text, Joined(text, tuple(used), at))
        if len(out) >= _KEEP:
            break
    return list(out.values())


def _ending_in(text: str, member: str, ready: str) -> str:
    """The text so far, its last member put in pause form (vAc to vAk) for the next join."""
    same = 0
    while same < min(len(member), len(ready)) and member[same] == ready[same]:
        same += 1
    return text[: len(text) - (len(member) - same)] + ready[same:]


def _reshaped(stems: list[str], kind: Kind | None) -> tuple[list[str], tuple[str, ...]]:
    """First- and last-member changes of the kind."""
    rules: list[str] = []
    if kind is None or len(stems) < 2:
        return stems, ()
    if kind == "dvandva":
        if stems[-2].endswith("f") and (stems[-1].endswith("f") or stems[-1] == "putra"):
            stems[-2], rules = stems[-2][:-1] + "A", ["6.3.25"]
        return stems, tuple(rules)
    if kind in ("karmadharaya", "bahuvrihi") and stems[-2] == "mahat":
        stems[-2] = "mahA"
        rules.append("6.3.46")
    before, last = stems[-2], stems[-1]
    if kind == "bahuvrihi":
        changes = _LAST["bahuvrihi"]
        if before in ("a", "su", "dus", "duH") and last in _AFTER_SU_DUS and not (last == "hfdaya" and before == "a"):
            changes = ((last, *_AFTER_SU_DUS[last]),)
        elif last == "Darma" and len(stems) == 2:
            changes = (("Darma", "Darman", "5.4.124"),)
        elif last == "ganDa" and before in ("ut", "ud", "pUti", "su", "suraBi"):
            changes = (("ganDa", "ganDi", "5.4.135"),)
    elif kind in ("tatpurusha", "karmadharaya", "dvigu") and before not in _BLOCKS_CHANGE:
        changes = _LAST["tatpurusha"]
        if last == "ahan" and before in _PARTS:
            changes = (("ahan", "ahna", "5.4.88"),)
        elif last == "rAtri" and before in _PARTS | _NUMBERS | {"ahan", "puRya"}:
            changes = (("rAtri", "rAtra", "5.4.87"),)
    else:
        changes = ()
    for old, new, rule in changes:
        if last == old:
            stems[-1] = new
            rules.append(rule)
    return stems, tuple(rules)


def _edits(a: str, b: str) -> list[tuple[str, Edit]]:
    """Pairs of (first member as it stands before joining, change)."""
    first, flags = prepare(a)
    return [(first, e) for e in all_edits(first, b, "compound", flags)]

