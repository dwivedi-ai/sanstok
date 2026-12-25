"""L. R. Vaidya, The Standard Sanskrit-English Dictionary, 1889 (digital edition under GPL 3).

What it adds: which case a verb takes, and quotations from the classics. The builder keeps everything from
this file in tables of its own, so that a build without it is complete in itself.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from vidyut.lipi import Scheme, transliterate

from ..prefixes import split_group
from ..records import RawSense, Row, VerbKey

ID = "vaidya"
_ENTRY = re.compile(r"<L>([^<]*)<pc>([^<]*)<k1>([^<]*)<k2>([^<\n]*)(?:<h>[^\n<]*)?\n(.*?)\n<LEND>", re.S)
_HEAD = re.compile(r"\{%(.*?)%\}(.*)", re.S)
_QUOTE = re.compile(r"(?:,\s*)?(?:(?:e\.g\.|as)[, ]*)?\{#([^#]*)#\}((?:\s*\(\s*\{#[^#]*#\}\s*\))?)((?:[, ]*<ls>[^<]*</ls>(?:\s*(?:[ivxlc]+|\d+)\b\.?|\s*,(?=\s*(?:[ivxlc]+\.|\d)))*)*)")
_PLACE = r"(?:\s*(?:[ivxlc]+|\d+)\b\.?|\s*,(?=\s*(?:[ivxlc]+\.|\d)))*"
_REF = re.compile(r"[, ]*<ls>[^<]*</ls>" + _PLACE)
_STOP_ROW = {"k": "N", "K": "N", "g": "N", "G": "N", "c": "Y", "C": "Y", "j": "Y", "J": "Y", "w": "R", "W": "R", "q": "R", "Q": "R",
             "t": "n", "T": "n", "d": "n", "D": "n", "p": "m", "P": "m", "b": "m", "B": "m"}
_DERIVED = (("Caus", "causative"), ("Desid", "desiderative"), ("Freq", "intensive"), ("Intens", "intensive"))


def spelling(slp1: str) -> str:
    """Vaidya prints anusvara before every stop. Inside a word the class nasal is usual: aNga; but saMgama."""
    head, rest = (slp1[:3], slp1[3:]) if slp1.startswith("saM") else ("", slp1)
    return head + re.sub(r"M(?=[kKgGcCjJwWqQtTdDpPbB])", lambda m: _STOP_ROW[rest[m.end()]], rest)


def _iast(slp1: str) -> str:
    return transliterate(spelling(slp1), Scheme.Slp1, Scheme.Iast)


def _split_numbers(text: str) -> list[str]:
    parts = re.split(r"(?:(?<=[;.,:)] )|(?<=>))\d{1,2}\. (?=\S)", ". " + text.strip())
    return [p.strip() for p in parts if p.strip(" ;.,")]


def _sense(text: str, where: str) -> RawSense | None:
    examples: list[dict[str, Any]] = []

    def quote(m: re.Match[str]) -> str:
        sa, ref = m[1].strip(), re.sub(r"</?ls>", "", m[3]).strip(" ,")
        lead = m[0].lstrip(", ").startswith(("e.g", "as"))
        if ref or lead or sa.count(" ") >= 2:
            if len(sa) > 5 and " " in sa:
                examples.append({"sa": sa, "en": "", "where": f"Vaidya, {ref}" if ref else "Vaidya", "composed": False})
            return ""
        return (", " if m[0].startswith(",") else " " if m[0][0].isspace() else "") + _iast(sa)

    en = _REF.sub("", _QUOTE.sub(quote, text))
    en = re.sub(r"<[^>]*>|\{[%#@]|[%#@]\}", "", en).replace("˚", "-")
    en = re.sub(r"\(\s*[,;.]?\s*\)", "", re.sub(r"\s+", " ", en))
    en = re.sub(r"\s+([,;.)])", r"\1", en)
    en = re.sub(r"([,;(])[,;]+", r"\1", en).strip(" ,;.:")
    if not re.search(r"[A-Za-z]{2}", en):
        return None
    en = en[0].lower() + en[1:] if re.match(r"(?:To|A|An|The) ", en) else en
    return RawSense(en[:600], src=ID, where=where, examples=tuple(examples[:3]))


def _senses(text: str, where: str) -> list[RawSense]:
    return [s for p in _split_numbers(text) if (s := _sense(p, where))]


def _classes(grammar: str) -> list[tuple[int, tuple[str, ...]]]:
    out = []
    for m in re.finditer(r"\b(10|[1-9])\s*([PUĀA])\b", grammar):
        padas = {"P": ("P",), "U": ("P", "A")}.get(m[2], ("A",))
        out.append((int(m[1]), padas))
    return out


def _verb_rows(ref: str, lemma: str, grammar: str, body: str, page: str, last: list[tuple[int, tuple[str, ...]]]) -> Iterator[Row]:
    derived = next((name for mark, name in _DERIVED if grammar.lstrip("( IVX)").startswith(mark)), "")
    if grammar.lstrip("( IVX)").startswith("Pass"):
        return
    main, *sections = re.split(r"<P>\s*(?=With )", body)
    for gana, padas in last:
        if senses := _senses(main, page):
            yield Row(ID, ref, lemma, "v", senses, verb=VerbKey(lemma, gana, (), derived), padas=padas)
        for section in sections:
            m = re.match(r"With \{#([A-Za-z]+)#\}-?,?\s*(.*)", section, re.S)
            group = split_group(m[1]) if m else None
            if m and group and (senses := _senses(m[2], page)):
                yield Row(ID, f"{ref} {m[1]}", "", "v", senses, verb=VerbKey(lemma, gana, group, derived), padas=padas)


def _nominal(row: Row, grammar: str) -> bool:
    g = re.sub(r"^\((?:[IVX]+)\)\s*", "", grammar)
    g = re.sub(r"^\(f\. \{#[^#]*#\}\)\s*\([IVX]+\)\s*", "", g)
    if g.startswith("ind"):
        row.pos = "ind"
    elif g.startswith("pron"):
        row.pos, row.genders = "pron", ("m", "f", "n")
    elif re.match(r"a\.", g):
        row.pos, row.genders = "adj", ("m", "f", "n")
        if m := re.search(r"f\. \{#([A-Za-z]+)#\}", grammar):
            row.feminine = _whole_feminine(row.lemma, m[1])
    elif m := re.match(r"((?:[mfn]\.\s*)+)", g):
        row.genders = tuple(dict.fromkeys(re.findall(r"[mfn]", m[1])))
        row.only_number = 3 if re.search(r"\bpl\.", g) else 2 if re.search(r"\bdu\.", g) else None
    else:
        return False
    return True


def _whole_feminine(stem: str, ending: str) -> str:
    """'nI' with afRin -> afRinI. The ending repeats the last consonants of the stem."""
    if ending[-1] not in "AIU":
        return ""
    body = ending[:-1]
    for cut in (stem, stem[:-1]):
        if body and cut.endswith(body):
            return spelling(cut + ending[-1])
    return ""


def rows(path: Path) -> Iterator[Row]:
    text = path.read_text(encoding="utf-8")
    parents: dict[str, list[Row]] = {}
    classes: list[tuple[int, tuple[str, ...]]] = []
    root = ""
    for ref, page, k1, k2, body in _ENTRY.findall(text):
        lemma, where = spelling(k1), f"{k1}, p. {int(page.split('-')[0])}" if page[:3].isdigit() else k1
        parts = tuple(map(spelling, k2.split("-"))) if "-" in k2.strip("-") else ()
        if body.startswith("{{Lbody"):
            for parent in parents.get(body[8:].rstrip("}\n"), []):
                feminine = lemma == parent.feminine or (lemma[-1] in "AI" and lemma[:-1] in (parent.lemma, parent.lemma[:-1]))
                if not feminine and parent.pos != "v":
                    yield Row(ID, ref, lemma, parent.pos, parent.senses, parent.genders, only_number=parent.only_number, parts=parts)
            continue
        m = _HEAD.search(body)
        if not m or not re.fullmatch(r"[A-Za-z']+", lemma):
            continue
        grammar, rest = m[1], m[2]
        found = _classes(grammar)
        if found or (lemma == root and any(x in grammar for x, _ in _DERIVED)):
            if found:
                root, classes = lemma, found
            yield from _verb_rows(ref, lemma, grammar, rest, where, classes)
            continue
        row = Row(ID, ref, lemma, "n", parts=parts)
        if _nominal(row, grammar) and (senses := _senses(rest, where)):
            row.senses = senses
            parents[ref] = [row]
            yield row
