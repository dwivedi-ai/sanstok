"""A font in which every written syllable (akshara) of one text is a single glyph.

Devanagari signs are not drawn in the order they are stored: the i-sign stands before its consonant, a
leading r moves to the top right. An ordinary PDF stores the drawn order, and most viewers then copy out
scrambled text. Here each akshara is shaped once with the real font, its outline is stored as one glyph,
and a substitution rule turns the stored letters into that glyph. The page looks the same to the pixel,
and there is nothing left for a viewer to put back in order.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path

FAMILY = "Sanstok Akshara"
_CONSONANT = "[\u0915-\u0939\u0958-\u095f\u0978-\u097f]\u093c?"
_JOINER = "[\u200c\u200d]"
_MARKS = "[\u0900-\u0903\u093a-\u093c\u093e-\u094f\u0951-\u0957\u0962\u0963\u1cd0-\u1cf9\ua8e0-\ua8f1]"
AKSHARA = re.compile(
    f"{_CONSONANT}(?:\u094d{_JOINER}?{_CONSONANT})*(?:\u094d{_JOINER}?)?{_MARKS}*"
    f"|[\u0900-\u097f\u200c\u200d]{_MARKS}*"
    "|[^\\W\\d_][\u0300-\u036f]+")                    # a Latin letter with separate accents, as in m̐


def aksharas(text: str) -> list[str]:
    return AKSHARA.findall(text)


class _Source:
    def __init__(self, path: Path):
        import uharfbuzz as hb

        self.face = hb.Face(hb.Blob.from_file_path(str(path)))
        self.font = hb.Font(self.face)
        self.letters = set(self.face.unicodes)

    def has(self, text: str) -> bool:
        return all(ord(c) in self.letters or c in "\u200c\u200d" for c in text)

    def draw(self, text: str, size: int):
        """Shape one akshara and return its outline and width at `size` units per em."""
        import uharfbuzz as hb
        from fontTools.pens.t2CharStringPen import T2CharStringPen
        from fontTools.pens.transformPen import TransformPen

        shaped = hb.Buffer()
        shaped.add_str(text)
        shaped.guess_segment_properties()
        hb.shape(self.font, shaped)
        scale = size / self.face.upem
        width = round(sum(p.x_advance for p in shaped.glyph_positions) * scale)
        pen, x = T2CharStringPen(width, None), 0
        for glyph, position in zip(shaped.glyph_infos, shaped.glyph_positions, strict=True):
            place = (scale, 0, 0, scale, (x + position.x_offset) * scale, position.y_offset * scale)
            self.font.draw_glyph_with_pen(glyph.codepoint, TransformPen(pen, place))
            x += position.x_advance
        return pen.getCharString(), width


class Aksharas:
    """Shapes text with the first of several fonts that has all its letters."""

    def __init__(self, fonts: Iterable[Path]):
        self.sources = [_Source(path) for path in fonts]

    def source_for(self, text: str) -> _Source | None:
        return next((s for s in self.sources if s.has(text)), None)

    def can_draw(self, akshara: str) -> bool:
        return bool(self.source_for(akshara) or self.source_for(unicodedata.normalize("NFC", akshara)))

    def width(self, text: str) -> float:
        """Width of a word in ems. Letters no font has count as nothing."""
        import uharfbuzz as hb

        source, shaped = self.source_for(text) or self.sources[0], hb.Buffer()
        shaped.add_str(text)
        shaped.guess_segment_properties()
        hb.shape(source.font, shaped)
        return sum(p.x_advance for p in shaped.glyph_positions) / source.face.upem

    def _outline(self, akshara: str, size: int):
        source = self.source_for(akshara)
        if source is None:
            akshara = unicodedata.normalize("NFC", akshara)
            source = self.source_for(akshara)
        if source is None:                         # one letter of an akshara, never seen on its own
            source = self.sources[0]
        return source.draw(akshara, size)

    def write_font(self, text: str, path: Path) -> bool:
        """Write the font for one text. False if the text needs none."""
        from fontTools.fontBuilder import FontBuilder

        wanted = sorted({a for a in aksharas(text) if self.can_draw(a)})
        if not wanted:
            return False
        main = self.sources[0]
        size = main.face.upem
        letters = {c: f"uni{ord(c):04X}" for c in sorted({c for a in wanted for c in a})}
        joined = {a: f"akshara{n:05d}" for n, a in enumerate(a for a in wanted if len(a) > 1)}
        outlines = {".notdef": self._outline(" ", size)}
        outlines |= {name: self._outline(c, size) for c, name in letters.items()}
        outlines |= {name: self._outline(a, size) for a, name in joined.items()}

        font = FontBuilder(size, isTTF=False)
        font.setupGlyphOrder(list(outlines))
        font.setupCharacterMap({ord(c): name for c, name in letters.items()})
        font.setupCFF(FAMILY.replace(" ", ""), {"FullName": FAMILY}, {n: o for n, (o, _) in outlines.items()}, {})
        font.setupHorizontalMetrics({n: (width, 0) for n, (_, width) in outlines.items()})
        height = main.font.get_font_extents("ltr")
        font.setupHorizontalHeader(ascent=height.ascender, descent=height.descender)
        font.setupNameTable({
            "familyName": FAMILY, "styleName": "Regular", "psName": FAMILY.replace(" ", ""),
            "copyright": "Outlines from Shobhika, (c) 2016 IIT Bombay, and Tiro Devanagari Sanskrit, "
                         "(c) 2020 The Indigo Project Authors.",
            "licenseDescription": "SIL Open Font License, Version 1.1", "licenseInfoURL": "https://openfontlicense.org"})
        font.setupOS2(sTypoAscender=height.ascender, sTypoDescender=height.descender,
                      usWinAscent=height.ascender, usWinDescent=-height.descender)
        font.setupPost()
        if joined:
            font.font["GSUB"] = _join_rules({tuple(letters[c] for c in a): n for a, n in joined.items()},
                                            {letters[c] for c in "\u200c\u200d" if c in letters})
        font.save(path)
        return True


def _join_rules(joined: dict[tuple[str, ...], str], joiners: set[str]):
    """Letters -> akshara. Declared for the default script on purpose: shapers then skip their own
    Devanagari reordering, which has already been done."""
    from fontTools.otlLib.builder import buildLookup
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import otTables as ot

    by_first: dict[str, list] = {}
    # Longest first. Those with a joiner come before all others, because shapers let other rules skip over it.
    for letters in sorted(joined, key=lambda seq: (not joiners & set(seq), -len(seq), seq)):
        rule = ot.Ligature()
        rule.Component, rule.CompCount, rule.LigGlyph = list(letters[1:]), len(letters), joined[letters]
        by_first.setdefault(letters[0], []).append(rule)
    subtable = ot.LigatureSubst()
    subtable.Format, subtable.ligatures = 1, by_first

    feature = ot.FeatureRecord()
    feature.FeatureTag, feature.Feature = "ccmp", ot.Feature()
    feature.Feature.FeatureParams, feature.Feature.LookupListIndex, feature.Feature.LookupCount = None, [0], 1
    script = ot.ScriptRecord()
    script.ScriptTag, script.Script = "DFLT", ot.Script()
    script.Script.LangSysRecord, script.Script.LangSysCount = [], 0
    language = script.Script.DefaultLangSys = ot.DefaultLangSys()
    language.LookupOrder, language.ReqFeatureIndex, language.FeatureIndex, language.FeatureCount = None, 0xFFFF, [0], 1

    rules = ot.GSUB()
    rules.Version = 0x00010000
    rules.ScriptList, rules.FeatureList, rules.LookupList = ot.ScriptList(), ot.FeatureList(), ot.LookupList()
    rules.ScriptList.ScriptRecord, rules.ScriptList.ScriptCount = [script], 1
    rules.FeatureList.FeatureRecord, rules.FeatureList.FeatureCount = [feature], 1
    rules.LookupList.Lookup, rules.LookupList.LookupCount = [buildLookup([subtable])], 1
    table = newTable("GSUB")
    table.table = rules
    return table
