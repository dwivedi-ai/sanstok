"""DCS tags to `contracts.Features`.

What DCS marks: part of speech, case, number, gender, person, tense, mood, Voice=Pass, and the kind of non-finite form.

What it does not mark, or marks loosely, and what is done here:

- **Members of compounds** have Case=Cpd and nothing else. `Features` has no field for this, so case, number and
  gender stay None and the word itself carries `member=True`. Which kind of compound it is, DCS does not say.
- **Parasmaipada and atmanepada** are never marked. `pada` is always None.
- **Voice.** Only Voice=Pass exists. Without it a finite form is given `active`, following DCS's own convention.
  Some middles of the fourth class that look passive carry the mark too (mriyamana, druhyamana). A present participle
  in -yamana without it is a middle (manyamana), never guessed to be passive.
- **Past tenses.** Imperfect (lan) has its own tag. Tense=Past covers both perfect and aorist: a Formation value
  other than `peri` means aorist, `peri` with Past means the perfect with asa or cakara, and no Formation usually
  means perfect. In about 7,000 Vedic Treebank forms Formation is missing altogether; there the letters decide, and
  if they do not, `lakara` stays None.
- **Mood=Jus** is a past form without augment, as after ma: aorist gives `lun`, present stem gives `lan`.
- **Participles.** VerbForm=Part without a tense is -ta/-na or -tavat; with Tense=Pres -at or -ana; with Tense=Past
  mostly the perfect participle (vidvas), which `Features.krt` cannot name, so krt stays None. The suffix is read
  from the form. Gerundives are one tag; tavya, aniya and ya are told apart by the form.
- **Put right here,** because DCS does it wrongly again and again: the numerals from five to eighteen are often
  Number=Sing, but are always plural (research note 08); abravam and its like are tagged aorist, but bru has none, so
  they are `lan` (2.4.53, note 04); asina has no tense, but is the present participle of as (7.2.83, note 05).
- **Vedic only:** subjunctive, pluperfect and the aorist optative or imperative have no lakara in `Features`; None.
- **Causatives** are not marked. They are lemmas of their own in -ay, spelled like roots of the tenth class, so
  `derived` stays "" for them. Desideratives and intensives are lemmas of their own too, known from the dictionary.
- **Names** are ordinary nouns, comparatives ordinary adjectives.
"""

from __future__ import annotations

import re
from typing import Any

from ..contracts import Derived, Features, Krt, Lakara, Pos, Voice

POS: dict[str, Pos] = {
    "NOUN": "n", "ADJ": "adj", "PRON": "pron", "NUM": "num", "VERB": "v",
    "ADV": "ind", "PART": "ind", "CONJ": "ind", "SCONJ": "ind", "ADP": "ind", "INTJ": "ind",
}
_CASE = {"Nom": 1, "Acc": 2, "Ins": 3, "Dat": 4, "Abl": 5, "Gen": 6, "Loc": 7, "Voc": 8}
_NUMBER = {"Sing": 1, "Dual": 2, "Plur": 3}
_GENDER = {"Masc": "m", "Fem": "f", "Neut": "n"}
_MOOD: dict[tuple[str, str], Lakara] = {
    ("Pres", "Ind"): "lat", ("Impf", "Ind"): "lan", ("Fut", "Ind"): "lrt", ("Pres", "Imp"): "lot",
    ("Pres", "Opt"): "vidhilin", ("Pres", "Jus"): "lan", ("Past", "Jus"): "lun", ("Past", "Prec"): "ashirlin",
    ("Fut", "Cond"): "lrn", ("Fut", "Pot"): "lrn",
}
_A_STEM = r"(aH|am|ena|eRa|Aya|At|asya|e|O|ayoH|AH|An|EH|eByaH|AByAm|AnAm|ARAm|ezu|Ani|ARi|A|Am|ayA|AyE|AyAH|AyAm|ABiH|AByaH|Asu|a)$"
_MIDDLE = re.compile(r"(An|AR)" + _A_STEM)
_TAVAT = re.compile(r"[tnwDQRkv]av(An|ant|at|adB|adb|an$)")              # uktavAn, dfzwavAn, labDavAn
_ALWAYS_PLURAL = re.compile(r"(paYcan|zaz|saptan|azwan|navan|daSan)$")
_AORIST_END = re.compile(r"(It|Iz|IH|izam|izuH|izwa|iza|sam|zam|uH|sta|Szwa|Sma|zma)$")


def parse(tag: str) -> dict[str, str]:
    return dict(kv.split("=", 1) for kv in tag.split("|") if "=" in kv)


def features(upos: str, tag: str, form: str, lemma: str = "", grammar: str = "") -> Features:
    """`form` is the free-standing SLP1 form, `lemma` the DCS word, `grammar` what the DCS dictionary says of the word ("Desid. P.")."""
    marks = parse(tag)
    out: dict[str, Any] = {"pos": POS[upos]}
    if marks.get("Case") != "Cpd":
        out |= {
            "case": _CASE.get(marks.get("Case", "")),
            "number": _NUMBER.get(marks.get("Number", "")),
            "gender": _GENDER.get(marks.get("Gender", "")),
        }
        if upos == "NUM" and out["number"] and _ALWAYS_PLURAL.search(lemma):
            out["number"] = 3
    if upos == "VERB":
        out["derived"] = _derived(grammar)
        if "VerbForm" in marks:
            out["krt"] = _suffix(marks, form, lemma)
        elif "Person" in marks:
            out["person"] = int(marks["Person"])
            out["lakara"] = _lakara(marks, form)
            if out["lakara"] == "lun" and lemma.endswith("brU"):
                out["lakara"] = "lan"
            out["voice"] = _voice(marks)
    return Features(**out)


def is_member(tag: str) -> bool:
    return "Case=Cpd" in tag


def _derived(grammar: str) -> Derived:
    if grammar.startswith("Desid"):
        return "desiderative"
    return "intensive" if grammar.startswith("Int") else ""


def _voice(marks: dict[str, str]) -> Voice:
    return "passive" if marks.get("Voice") == "Pass" else "active"


def _lakara(marks: dict[str, str], form: str) -> Lakara | None:
    tense, mood, formation = marks.get("Tense", ""), marks.get("Mood", ""), marks.get("Formation", "")
    if formation == "peri" and mood == "Ind":
        return "lut" if tense == "Fut" else "lit"
    if tense == "Past" and mood == "Ind":
        if formation or marks.get("Voice") == "Pass" and form.endswith("i"):
            return "lun"
        return "lit" if not _looks_aorist(form) else None
    return _MOOD.get((tense, mood))


def _looks_aorist(form: str) -> bool:
    """An augmented past tagged only Tense=Past: aorist or a stray imperfect, but not a perfect."""
    if form[-1:] in ("t", "n", "m") or form.endswith(("ata", "ota", "uta", "anta", "aTAH", "AtAm")):
        return True
    return form[:1] == "a" and bool(_AORIST_END.search(form)) and not form.endswith("uH")


def _suffix(marks: dict[str, str], form: str, lemma: str) -> Krt | None:
    kind, tense = marks["VerbForm"], marks.get("Tense", "")
    member = marks.get("Case") == "Cpd"
    if kind == "Conv":
        if form.endswith(("tvA", "wvA", "DvA", "QvA", "dvA")):
            return "tva"
        return "ya_absolutive" if form.endswith("ya") else None                   # None: namul, kAram
    if kind == "Inf":
        return "tum" if form.endswith(("tum", "wum", "Dum", "Qum", "tu", "wu", "Du", "Qu")) else None
    if kind == "Gdv":
        if re.search(r"(t|w|D|Q)avy", form):
            return "tavya"
        return "aniya" if re.search(r"anIy|aRIy", form) else "ya_gerundive"
    middle = bool(_MIDDLE.search(form)) or member and form.endswith(("Ana", "ARa"))
    if tense == "Fut":
        return "syamana" if middle else "syat"
    if tense == "Pres":
        if marks.get("Voice") == "Pass":
            return "ya_passive"
        return "ana" if middle else "at"
    if lemma.endswith("As") and "AsIn" in form:
        return "ana"
    if tense == "Past" and _is_perfect_participle(form):
        return None
    return "tavat" if _TAVAT.search(form) else "ta"


def _is_perfect_participle(form: str) -> bool:
    return bool(re.search(r"(v[Aa]Ms|vA(n|m|nt|Mt)$|v[Aa]H$|uz(aH|am|A|I|e|i|O|Am|oH|Ah|y)|vat|van$|vas)", form)) \
        or bool(_MIDDLE.search(form))
