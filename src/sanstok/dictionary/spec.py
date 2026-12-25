"""What the form engine needs for each word, taken from the sources; and the reason when it cannot be given."""

from __future__ import annotations

from typing import Any

from ..text import normalize
from .merge import Word

# Their feminine is no stem to which endings are added (tA would give *tAyAH for tasyAH), so the field stays empty.
_OWN_FEMININE = {"tad", "etad", "yad", "kim", "idam", "adas", "tyad", "enad"}
_FEMININE_ENDINGS = ("A", "I", "U")
# Where the texts use the other voice than the Dhatupatha names: sajjate 25, sajjante 10, sajjeta 8, and never sajjati.
VOICE = {("sajj", 1): ("A",)}


def jointed(lemma: str, members: tuple[str, ...]) -> str:
    """BU-pati: a hyphen where the last member begins, if sandhi left the joint visible. It decides the class and n or R."""
    last = members[-1] if len(members) > 1 else ""
    cut = len(lemma) - len(last)
    if len(last) < 2 or cut < 1 or not lemma.endswith(last):
        return ""
    return f"{lemma[:cut]}-{last}"


def nominal(word: Word) -> tuple[dict[str, Any] | None, str]:
    """(NominalSpec as a dict, "") or (None, why not)."""
    core = word.core
    genders = list(core.genders) if core and core.genders else word.genders
    if word.pos in ("adj", "pron") and not genders:
        genders = ["m", "f", "n"]
    if not genders:
        if word.lemma[-1] in _FEMININE_ENDINGS:
            genders = ["f"]
        elif word.lemma.endswith(("tva", "ana", "tra")):
            genders = ["n"]
        else:
            return None, "no source gives the gender"
    members = next((r.parts for r in word.rows if r.parts and r.src != "glosses"), ())
    out: dict[str, Any] = {"stem": (core.root if core and core.root else "") or jointed(word.lemma, members) or word.lemma, "pos": word.pos, "genders": genders}
    if word.pos == "pron" and word.lemma in _OWN_FEMININE:
        pass
    elif core and core.feminine:
        out["feminine"] = core.feminine
    elif word.feminine:
        out["feminine"] = word.feminine
    elif word.pos in ("adj", "pron", "num"):
        if fem := next((r.feminine for r in word.rows if r.feminine), ""):
            out["feminine"] = normalize(fem)
    numbers = {r.only_number for r in word.rows if r.src != "vaidya"} if not core else {core.only_number}
    if not core and any(r.only_number == 2 for r in word.rows):        # a pair: aSvin, rodas
        out["only_number"] = 2
    elif len(numbers) == 1 and (only := numbers.pop()):
        out["only_number"] = only
    elif not core and word.lemma == "ap" and "f" in genders:
        out["only_number"] = 3
    if core and core.klass:
        out["klass"] = core.klass
    return out, ""


def verb(word: Word, why: str = "") -> tuple[dict[str, Any] | None, str]:
    core = word.core
    if word.verb is None:
        return None, why or "root not in the Dhatupatha"
    root, gana, prefixes, derived = word.verb
    out: dict[str, Any] = {"root": root, "gana": gana, "prefixes": list(core.parts) if core else list(prefixes)}
    if core and core.upadesha:
        out["upadesha"] = core.upadesha
    elif word.listing:
        out["upadesha"] = word.listing.upadesha
    else:
        return None, "root not in the Dhatupatha"
    if padas := core.padas if core and core.padas else VOICE.get((root, gana)):
        out["padas"] = list(padas)
    if derived:
        out["derived"] = derived
    return out, ""
