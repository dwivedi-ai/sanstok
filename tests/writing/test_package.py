"""The lasting copy must give back the same text, by every way of reading it."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import socket
import subprocess
import sys
import types
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import pytest

from sanstok import writing as w
from sanstok.contracts import Analysis, Bi, Features, Gloss, Reading, Sa, Sentence, Word, sa
from sanstok.writing import dates, document, fonts, pdf

# The 19 clusters of the font test in docs/research_notes/Writing powerful Sanskrit/06_open_materials.md. The note names
# five of them; the others were read from the picture made for that test.
CLUSTERS = ("ङ्क्त ङ्क्ष्व ड्ग ड्ढ द्ध्र्य द्ब्र द्भ्य द्ग्र ष्ट्र्य ष्ट्व त्स्न्य क्त्व श्च्य स्त्र्य ह्म्य ह्व्य ङ्ग्र प्त्व कॢप्त").split()
# Shapes that move signs around: i before its consonant, r above, accents, joiners, marks on marks
MOVING = "त्रि र्त्स्न्यि कार्त्स्न्य दीर्घं निरृति रु रू त्रीँल्लोकान् लिड्‌भिः क्‍ष अ॒ग्निमी॑ळे सोऽहम् ॐ च्छ्र ञ्छ्र ह्ण ह्न ळ्ह ऌ ज्ञ्य".split()
VERSE = ("निधाय हृदि विश्वेशं विधाय गुरुवन्दनम् ।\nबालानां सुखबोधाय क्रियते तर्कसंग्रहः ॥ १ ॥\n\n"
         "कोऽन्यः कालमतिक्रान्तं नेतुं प्रत्यक्षतां क्षमः ।\nकविप्रजापतींस्त्यक्त्वा रम्यनिर्माणशालिनः ॥ २ ॥\n")
HARD = VERSE + " ".join(CLUSTERS) + "\n" + " ".join(MOVING) + "\n"

needs_pdf = pytest.mark.skipif(pdf.problem() is not None, reason="typst, fonttools, uharfbuzz or the fonts are missing")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("something tried to use the network")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.fixture
def no_reader(monkeypatch):
    monkeypatch.setitem(sys.modules, "sanstok.reader", None)


def _full(**changes) -> str:
    fields = {
        "text": VERSE, "author": "परीक्षकः", "place": "काशी", "audience": "भविष्य के पाठक", "purpose": "परीक्षा",
        "translation_hi": "हिंदी अनुवाद: ज़मीन, फ़र्क़।", "translation_en": "An “English” translation <b>&amp;",
        "explanation": "मेरी व्याख्या", "licence": "CC BY 4.0",
        "glosses": [Gloss(word=Sa(slp1="viSveSa", deva="विश्वेशः", iast="viśveśaḥ"), meaning=Bi(hi="सबका स्वामी", en="Lord of all"))]}
    piece = w.create("verse", "मङ्गलम्", **(fields | changes))
    return w.finish(piece.id).id


class _Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.section, self.texts, self.addresses = 0, "", {}, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.addresses += [v for k, v in attrs.items() if k in ("src", "href", "action")]
        assert tag not in ("script", "img", "iframe", "link")
        if tag == "section":
            self.section = attrs["id"]
        if tag == "div" and attrs.get("class") == "words":
            self.depth = 1
            self.texts[self.section] = ""

    def handle_endtag(self, tag):
        if tag == "div":
            self.depth = 0

    def handle_data(self, data):
        if self.depth:
            self.texts[self.section] += data


def _page(folder: Path) -> _Page:
    page = _Page()
    page.feed((folder / "page.html").read_bytes().decode("utf-8"))
    return page


# ------------------------------------------------------------------ contents

@pytest.mark.parametrize("text", [VERSE, HARD, "एकम्", "a\r\nb\rc\n\n", "<b>&amp;</div>\n", "  क\n\n\n ख  ", "🙂 தமிழ்"])
def test_the_text_comes_back_exactly(text, tmp_path):
    package = w.export(_full(text=text), tmp_path / "out")
    assert (package / "text.txt").read_bytes().decode("utf-8") == text
    assert _page(package).texts["text"] == text
    assert text.rstrip("\r\n") in (package / "complete.txt").read_bytes().decode("utf-8")


def test_the_package_can_become_a_piece_again(tmp_path):
    first = w.get(_full(text=HARD))
    package = w.export(first.id, tmp_path)
    facts = json.loads((package / "about.json").read_text(encoding="utf-8"))
    kept = {k: v for k, v in facts.items() if k in type(first).model_fields and k not in ("id", "created", "updated", "version")}
    again = w.create(text=(package / "text.txt").read_bytes().decode("utf-8"), **kept)
    same = {"id": "", "created": "", "updated": "", "version": 0}
    assert again.model_copy(update=same) == first.model_copy(update=same)


def test_everything_asked_for_is_there(tmp_path, clock):
    piece_id = _full()
    w.save(w.get(piece_id).model_copy(update={"vikrama_date": "विक्रमसंवत् २०८३ मार्गशीर्षमासस्य शुक्लपक्षे पूर्णिमायाम्"}))
    package = w.export(piece_id, tmp_path)
    assert package == tmp_path / f"{piece_id}-v3"
    whole = (package / "complete.txt").read_text(encoding="utf-8")
    for wanted in ("मङ्गलम्", "परीक्षकः", "काशी", "भविष्य के पाठक", "Thursday, 24 December 2026 CE", "3 Pausha 1948 Shaka",
                   "विक्रमसंवत् २०८३ मार्गशीर्षमासस्य", "nidhāya hṛdi viśveśaṃ", "viśveśaḥ", "Lord of all", "मेरी व्याख्या",
                   "ज़मीन, फ़र्क़", "“English”", "इति मङ्गलम् ।", "CC BY 4.0", "64 syllables", "३ (3)"):
        assert wanted in whole
        assert wanted in re.sub("<[^>]*>", "", (package / "page.html").read_text(encoding="utf-8"))
    note = (package / "0-READ-ME.txt").read_text(encoding="utf-8")
    assert "text.txt" in note and "three copies" in note and "तीन प्रतियाँ" in note and "CC BY 4.0" in note
    assert json.loads((package / "about.json").read_text(encoding="utf-8"))["date_shaka"]["month"] == 10


def test_empty_parts_are_left_out(tmp_path, no_reader):
    piece = w.create("journal", "", text="अद्य वर्षा अस्ति ।")
    package = w.export(piece.id, tmp_path)
    whole = (package / "complete.txt").read_text(encoding="utf-8")
    for absent in ("Author", "Place", "For whom", "translation", "explanation", "Hard words", "Licence", "Vikrama", "इति"):
        assert absent not in whole
    assert set(_page(package).texts) == {"text", "latin"}
    assert "मसौदा" in whole                                                 # a draft is called a draft


def test_no_licence_is_ever_invented(tmp_path):
    package = w.export(_full(licence=""), tmp_path)
    note = (package / "0-READ-ME.txt").read_text(encoding="utf-8")
    assert "has not chosen a licence" in note and "लाइसेंस नहीं चुना" in note
    assert "licence" not in json.loads((package / "about.json").read_text(encoding="utf-8"))
    assert "CC BY" not in (package / "complete.txt").read_text(encoding="utf-8")


def test_help_from_the_program_is_admitted(tmp_path):
    for helped in (True, False):
        package = w.export(_full(helped=helped), tmp_path)
        for name in ("0-READ-ME.txt", "complete.txt", "page.html"):
            assert ("with the help of a computer program" in (package / name).read_text(encoding="utf-8")) is helped


def test_the_page_needs_nothing_from_outside(tmp_path):
    package = w.export(_full(), tmp_path)
    page = _page(package)
    assert page.addresses == []
    html = (package / "page.html").read_text(encoding="utf-8")
    assert "default-src 'none'" in html and "http" not in re.sub(r"base64,[^)]*", "", html).replace("http-equiv", "")


# ------------------------------------------------------------------ words separated

def _reader(read):
    module = types.ModuleType("sanstok.reader")
    module.read = read
    return module


def _word(index, start, end, slp1, surface):
    return Word(index=index, start=start, end=end, text=sa(slp1), surface=surface,
                analyses=[Analysis(lemma=sa(slp1), entry_id=None, features=Features(pos="ind"))])


def test_words_are_separated_when_the_reader_can(monkeypatch, tmp_path):
    text = "रामो वनमगच्छत् ।\nसोऽत्रैव ॥ १ ॥"
    words = [_word(0, 0, 4, "rAmaH", "रामो"), _word(1, 5, 8, "vanam", "वनम"), _word(2, 8, 14, "agacCat", "गच्छत्"),
             _word(3, 17, 19, "saH", "सो"), _word(4, 19, 24, "atra", "ऽत्रै"), _word(5, 23, 25, "eva", "ैव")]
    reading = Reading(text=text, script="devanagari", tokens=[],
                      sentences=[Sentence(start=0, end=16, words=words[:3], score=1, certain=True),
                                 Sentence(start=17, end=len(text), words=words[3:], score=1, certain=True)])
    monkeypatch.setitem(sys.modules, "sanstok.reader", _reader(lambda asked: reading))
    package = w.export(_full(text=text), tmp_path)
    assert (package / "text-words-separated.txt").read_text(encoding="utf-8") == "रामः वनम् अगच्छत् ।\nसः अत्र एव ॥ १ ॥"
    assert (package / "text.txt").read_text(encoding="utf-8") == text
    assert "It can be wrong" in (package / "complete.txt").read_text(encoding="utf-8")
    assert "no version with the words separated" not in (package / "0-READ-ME.txt").read_text(encoding="utf-8")


def test_it_says_so_when_words_cannot_be_separated(no_reader, tmp_path):
    package = w.export(_full(), tmp_path)
    assert not (package / "text-words-separated.txt").exists()
    for name in ("0-READ-ME.txt", "complete.txt", "page.html", "about.json"):
        assert "no version with the words separated" in (package / name).read_text(encoding="utf-8")


def test_a_failing_reader_does_not_stop_the_export(monkeypatch, tmp_path, caplog):
    def fail(text):
        raise RuntimeError(text)
    monkeypatch.setitem(sys.modules, "sanstok.reader", _reader(fail))
    package = w.export(_full(), tmp_path)
    assert (package / "text.txt").read_text(encoding="utf-8") == VERSE
    assert "निधाय" not in caplog.text


# ------------------------------------------------------------------ safety

def test_checksums_find_damage(tmp_path):
    package = w.export(_full(), tmp_path)
    assert w.check_package(package) == []
    listed = {line.split("  ")[1] for line in (package / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()}
    assert listed == {p.name for p in package.iterdir()} - {"SHA256SUMS.txt"}
    data = bytearray((package / "text.txt").read_bytes())
    data[5] ^= 1
    (package / "text.txt").write_bytes(data)
    (package / "about.json").unlink()
    assert sorted(w.check_package(package)) == ["about.json", "text.txt"]


@pytest.mark.skipif(not shutil.which("sha256sum"), reason="sha256sum is not installed")
def test_an_ordinary_tool_can_check_them_too(tmp_path):
    package = w.export(_full(), tmp_path)
    assert subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS.txt"], cwd=package).returncode == 0


def test_a_checksum_list_cannot_point_outside(tmp_path):
    (tmp_path / "SHA256SUMS.txt").write_text(f"{hashlib.sha256(b'').hexdigest()}  ../x\n")
    assert w.check_package(tmp_path) == ["SHA256SUMS.txt"]
    assert w.check_package(tmp_path / "nothing") == ["SHA256SUMS.txt"]


def test_an_earlier_package_is_never_overwritten(tmp_path):
    piece_id = _full()
    first, second = w.export(piece_id, tmp_path), w.export(piece_id, tmp_path)
    assert first != second and w.check_package(first) == w.check_package(second) == []


def test_a_failed_export_leaves_nothing_behind(tmp_path, monkeypatch):
    piece_id = _full()
    from sanstok.writing import page
    monkeypatch.setattr(page, "render", lambda document: (_ for _ in ()).throw(OSError(28, "full", "मङ्गलम्")))
    with pytest.raises(w.StorageError) as caught:
        w.export(piece_id, tmp_path / "out")
    assert "मङ्गलम्" not in str(caught.value)
    assert list((tmp_path / "out").iterdir()) == []


def test_cautions_before_sharing():
    assert w.cautions(w.create("essay", "x")) == []
    assert len(w.cautions(w.create("letter", "x", licence="CC0 1.0"))) == 2


# ------------------------------------------------------------------ PDF

def _copy_tools():
    if shutil.which("pdftotext"):
        yield "poppler", lambda p: subprocess.run(["pdftotext", "-raw", p, "-"], capture_output=True, check=True).stdout.decode()
    if shutil.which("mutool"):
        yield "mupdf", lambda p: subprocess.run(["mutool", "draw", "-q", "-F", "txt", p], capture_output=True, check=True).stdout.decode()
    if pdf.find_spec("pypdf"):
        from pypdf import PdfReader
        yield "pypdf", lambda p: "\f".join(page.extract_text() for page in PdfReader(p).pages)


def _words(copied: str) -> list[str]:
    """Words in reading order, without the page numbers at the foot."""
    pages = copied.split("\f")
    return " ".join(re.sub(r"\n[०-९]+\s*$", "\n", p) for p in pages).split()


def _contains(words: list[str], wanted: list[str]) -> bool:
    return any(words[i:i + len(wanted)] == wanted for i in range(len(words)))


def test_without_the_pdf_maker_the_rest_is_still_made(monkeypatch, tmp_path):
    message = Bi(hi="स्थापित नहीं", en="Not installed")
    monkeypatch.setattr(pdf, "problem", lambda: message)
    package = w.export(_full(), tmp_path)
    assert not (package / "page.pdf").exists() and w.check_package(package) == []
    assert "no PDF" in (package / "0-READ-ME.txt").read_text(encoding="utf-8")
    with pytest.raises(w.PdfUnavailable) as caught:
        pdf.make(document.build(w.get(_full())), tmp_path / "x.pdf")
    assert caught.value.message == message


def test_missing_parts_are_named(monkeypatch, tmp_path):
    monkeypatch.setattr(pdf, "find_spec", lambda name: None)
    assert "typst fonttools uharfbuzz" in w.pdf_problem().en
    monkeypatch.setattr(pdf, "find_spec", lambda name: object())
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path))
    assert w.pdf_problem() == fonts.problem() and "sanstok setup" in w.pdf_problem().en


@needs_pdf
def test_the_pdf_copies_out_as_the_same_text(tmp_path):
    package = w.export(_full(text=HARD), tmp_path)
    tools = list(_copy_tools())
    if not tools:
        pytest.skip("no program to copy text out of a PDF is installed")
    today = dates.shaka_era(date.today()).hi.split(" (")[0]
    for name, copy in tools:
        words = _words(copy(package / "page.pdf"))
        for line in HARD.splitlines():
            assert _contains(words, line.split()), (name, line)
        for other in ("ज़मीन, फ़र्क़।", "nidhāya hṛdi viśveśaṃ vidhāya guruvandanam |", "translation <b>&amp;", today):
            assert _contains(words, other.split()), (name, other)


@needs_pdf
def test_every_export_tries_the_copy_itself(tmp_path, monkeypatch):
    package = w.export(_full(text=HARD), tmp_path)
    if not pdf.find_spec("pypdf"):
        assert pdf.copies_back(package / "page.pdf", HARD) is None
        return
    assert pdf.copies_back(package / "page.pdf", HARD) is True
    assert pdf.copies_back(package / "page.pdf", "अन्यत् किमपि लिखितम् अत्र ।") is False
    assert "not reliable" not in (package / "0-READ-ME.txt").read_text(encoding="utf-8")
    monkeypatch.setattr(pdf, "copies_back", lambda path, text: False)
    assert "not reliable" in (w.export(_full(), tmp_path) / "0-READ-ME.txt").read_text(encoding="utf-8")


@needs_pdf
def test_marks_no_font_has_are_shown_by_number(tmp_path):
    made = tmp_path / "x.pdf"
    undrawn = pdf.make(document.build(w.get(_full(text="रामः 🙂 தமிழ் वनम्"))), made)
    assert undrawn == sorted("🙂தமிழ்")
    for _, copy in _copy_tools():
        assert _contains(_words(copy(made)), ["रामः", "[U+1F642]"])


@needs_pdf
def test_a_word_longer_than_a_line_is_divided_not_cut_off(tmp_path):
    compound = "पुण्यतीर्थोदकस्नानपवित्रीकृतविग्रहनानादेशसमागतविद्वज्जनसमूहसेवितपादारविन्दयुगलः"
    package = w.export(_full(text=f"तत्र {compound} राजा आसीत् ।"), tmp_path)
    for _, copy in _copy_tools():
        assert compound in re.sub(r"[\s-]", "", copy(package / "page.pdf"))


@needs_pdf
def test_text_cannot_act_as_instructions_to_the_pdf_maker(tmp_path):
    text = '#read("/etc/passwd") $x$ *y* _z_ `k` @ref <label> = heading \\ // c'
    package = w.export(_full(text=text, author='#sys.version', translation_en='#include "x"'), tmp_path)
    for _, copy in _copy_tools():
        assert _contains(_words(copy(package / "page.pdf")), text.split())


@needs_pdf
def test_a_whole_book(tmp_path):
    text = VERSE * 1500                                                      # about 21,000 words
    package = w.export(_full(text=text), tmp_path)
    for _, copy in list(_copy_tools())[:1]:
        assert _words(copy(package / "page.pdf")).count("तर्कसंग्रहः") == 1500


@needs_pdf
@pytest.mark.skipif(not shutil.which("verapdf"), reason="veraPDF is not installed")
@pytest.mark.parametrize("flavour", ["2a", "ua1"])
def test_the_archival_standards_are_met(tmp_path, flavour):
    package = w.export(_full(text=HARD + "🙂\n"), tmp_path)
    answer = subprocess.run(["verapdf", "-f", flavour, "--format", "text", str(package / "page.pdf")], capture_output=True, text=True)
    assert answer.stdout.startswith("PASS")


@needs_pdf
def test_a_failing_pdf_maker_does_not_stop_the_export(monkeypatch, tmp_path):
    monkeypatch.setattr(pdf, "_typeset", lambda *args: (_ for _ in ()).throw(KeyError("निधाय")))
    package = w.export(_full(), tmp_path)
    assert not (package / "page.pdf").exists() and w.check_package(package) == []
    with pytest.raises(w.PdfUnavailable) as caught:
        pdf.make(document.build(w.get(_full())), tmp_path / "x.pdf")
    assert "निधाय" not in str(caught.value)


def test_the_note_is_true_for_a_text_in_latin_letters(tmp_path):
    def note(text):
        return (w.export(_full(text=text), tmp_path) / "0-READ-ME.txt").read_text(encoding="utf-8")
    assert "written here in the Devanagari script" in note("अहं गच्छामि।")
    latin = note("ahaṃ gacchāmi |")
    assert "written here in the Devanagari script" not in latin and "typed it in Latin letters" in latin


def test_a_note_on_a_word_may_be_in_one_language_only(tmp_path):
    package = w.export(_full(glosses=[Gloss(word=sa("gfham"), meaning=Bi(hi="", en="house")), Gloss(word=sa("jalam"), meaning=Bi(hi="पानी", en=""))]), tmp_path)
    whole = (package / "complete.txt").read_text(encoding="utf-8")
    assert "(gṛham) — house\n" in whole and "(jalam) — पानी\n" in whole
