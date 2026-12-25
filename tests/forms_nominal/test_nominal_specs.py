"""Words with the spec that the dictionary really hands over: a feminine named by a source, a hyphen, an odd spelling.

Rules by number of the Ashtadhyayi. Counts "a : b" are from the Digital Corpus of Sanskrit, non-Vedic works."""

import pytest

from sanstok.contracts import Entry, Features, NominalSpec, sa
from sanstok.forms import decline_cell, explain, feminine

ALL = ["m", "f", "n"]


def box(spec: NominalSpec, gender: str, case: int, number: int) -> list[str]:
    return [f.text.slp1 for f in decline_cell(spec, gender, case, number)]


def usual(spec: NominalSpec, gender: str, case: int, number: int) -> list[str]:
    return [f.text.slp1 for f in decline_cell(spec, gender, case, number) if f.status == "usual"]


# ------------------------------------------------------------------ numerals

@pytest.mark.parametrize("stem,given,cells", [
    # 7.2.99, 7.2.100, 6.4.4; corpus tisraH 157, catasraH 85; tisAraH, tisFRAm 0
    ("tri", "tisf", {(1, 3): "tisraH", (2, 3): "tisraH", (3, 3): "tisfBiH", (6, 3): "tisfRAm", (7, 3): "tisfzu"}),
    ("catur", "catasf", {(1, 3): "catasraH", (2, 3): "catasraH", (4, 3): "catasfByaH", (6, 3): "catasfRAm"}),
])
def test_three_and_four_in_the_feminine(stem, given, cells):
    spec = NominalSpec(stem=stem, pos="num", genders=ALL, feminine=given, only_number=3)
    for (case, number), form in cells.items():
        assert box(spec, "f", case, number) == [form]
    assert not any(box(spec, "f", case, 1) for case in range(1, 8))                 # there is no "one three"


def test_one_and_two_in_the_feminine():
    one = NominalSpec(stem="eka", pos="num", genders=ALL, feminine="ekA", only_number=1)
    assert [box(one, "f", case, 1) for case in (4, 5, 6, 7)] == [["ekasyE"], ["ekasyAH"], ["ekasyAH"], ["ekasyAm"]]  # 7.3.114
    two = NominalSpec(stem="dvi", pos="num", genders=ALL, feminine="dvA", only_number=2)
    assert box(two, "f", 1, 2) == ["dve"] and not box(two, "f", 1, 1) and not box(two, "f", 1, 3)


def test_ubha_has_only_the_dual_under_any_spelling():
    for spec in (NominalSpec(stem="uB", pos="adj", genders=ALL), NominalSpec(stem="uBa", pos="num", genders=ALL, feminine="uBA")):
        assert box(spec, "m", 1, 2) == ["uBO"] and box(spec, "f", 1, 2) == ["uBe"] and box(spec, "m", 6, 2) == ["uBayoH"]
        assert not box(spec, "m", 1, 1) and not box(spec, "f", 1, 3)


# ------------------------------------------------------------------ a hyphen or a spelling that hides the word

def test_a_joint_does_not_hide_a_pronoun():
    spec = NominalSpec(stem="anya-tara", pos="pron", genders=ALL)
    assert box(spec, "m", 4, 1) == ["anyatarasmE"] and box(spec, "n", 1, 1) == ["anyatarat"]                # 1.1.27, 7.1.25
    assert box(NominalSpec(stem="a-para", pos="adj", genders=ALL), "m", 4, 1) == ["aparAya"]     # "unsurpassed": 1.1.29


def test_maghavan_with_a_joint():
    spec = NominalSpec(stem="maGa-van", pos="name", genders=["m"])
    assert box(spec, "m", 3, 1)[0] == "maGonA" and box(spec, "m", 6, 1)[0] == "maGonaH"                               # 6.4.133
    assert "maGavAn" in box(spec, "m", 1, 1)                                                                           # 6.4.128


@pytest.mark.parametrize("stem,pos,gender,cells", [
    ("svayamBu", "n", "m", {(1, 1): "svayamBUH", (3, 1): "svayamBuvA"}),            # 6.4.77; corpus svayamBUH 73, svayamBuH 0
    ("nyAYc", "adj", "m", {(1, 1): "nyaN", (3, 1): "nIcA"}),                        # 6.4.138
    ("aDarAYc", "adj", "m", {(1, 1): "aDarAN", (1, 3): "aDarAYcaH"}),               # 7.1.70
    ("Sata-GnI", "n", "f", {(1, 1): "SataGnI", (3, 1): "SataGnyA"}),               # the feminine of -Gna, not a root in -I
    ("trijagat", "n", "n", {(1, 3): "trijaganti"}),
    ("an-ehas", "adj", "m", {(1, 1): "anehA"}),                                     # 7.1.94
    ("mIQvas", "adj", "m", {(1, 1): "mIQvAn", (3, 1): "mIQuzA"}),                   # 6.1.12, 6.4.131
    ("varivas", "n", "n", {(1, 1): "varivaH", (3, 1): "varivasA"}),                 # -as, no participle in -vas
    ("mahan", "n", "n", {(3, 1): "mahnA"}),                                         # -an, not the root han
    ("praSis", "n", "f", {(1, 1): "praSIH", (3, 3): "praSIrBiH"}),                  # 8.2.76, like ASis
    ("iz", "n", "f", {(1, 1): "iw", (3, 3): "iqBiH"}),                              # 8.2.39
    ("navyas", "adj", "m", {(1, 1): "navyAn", (2, 1): "navyAMsam"}),                # a comparative (7.1.70)
])
def test_stems_that_were_put_in_the_wrong_class(stem, pos, gender, cells):
    spec = NominalSpec(stem=stem, pos=pos, genders=ALL if pos == "adj" else [gender])
    for (case, number), form in cells.items():
        assert box(spec, gender, case, number)[0] == form


def test_the_measurer_and_the_goer_are_agent_nouns():
    assert box(NominalSpec(stem="mAtf", genders=["m"]), "m", 2, 1) == ["mAtAram"]                                    # 6.4.11
    assert box(NominalSpec(stem="mAtf", genders=["f"]), "f", 2, 1) == ["mAtaram"]
    going = NominalSpec(stem="yAtf", pos="adj", genders=ALL)
    assert box(going, "m", 2, 1) == ["yAtAram"] and box(going, "f", 1, 1) == ["yAtrI"]


# ------------------------------------------------------------------ the feminine a dictionary names

@pytest.mark.parametrize("stem,given,first,source", [
    ("pApa", "pApI", "pApA", "4.1.30 is for the Veda and names; corpus -A 92 : -I 3"),
    ("pratyakza", "pratyakzI", "pratyakzA", "corpus 22 : 0"),
    ("paruza", "paruzRI", "paruzA", "corpus 45 : 0"),
    ("vakra", "vakrI", "vakrA", "corpus 27 : 0"),
    ("avyaya", "avyayI", "avyayA", "corpus 29 : 0"),
    ("caRqa", "caRqA", "caRqI", "4.1.45; corpus 4 : 27"),
    ("su-kumAra", "sukumArA", "sukumArI", "corpus 3 : 31"),
    ("kANkzin", "kANkzinI", "kANkziRI", "8.4.2"),
    ("kazAya", "kazayA", "kazAyA", "a misprint of the source"),
    ("BIru", "BIrU", "BIruH", "4.1.44; corpus BIruH 30 : BIrUH 0"),
    ("maDu", "maDU", "maDuH", "4.1.44"),
    ("paNgu", "paNgvI", "paNgUH", "4.1.68"),
    ("yuvan", "yUnI", "yuvatiH", "4.1.77"),
    ("vfzan", "vfzi", "vfzRI", "4.1.5"),
    ("brAhmaRa", "brAhmaRA", "brAhmaRI", "4.1.73"),
    ("palita", "paliknI", "palitA", "4.1.39 varttika: paliknI only in the Veda"),
    ("amanas", "amanasI", "amanAH", "4.1.4: no -I after -as"),
    ("nirbudDi", "nirbudDI", "nirbudDiH", "a compound in -i takes nothing"),
])
def test_rules_and_texts_come_before_a_source(stem, given, first, source):
    spec = NominalSpec(stem=stem, pos="adj", genders=ALL, feminine=given)
    assert box(spec, "f", 1, 1)[0] == first, source
    assert feminine(spec)[0].stem == first.removesuffix("H").replace("amanA", "amanas")


def test_a_source_still_decides_where_the_rules_leave_it_open():
    assert box(NominalSpec(stem="AvaSyaka", pos="adj", genders=ALL, feminine="AvaSyakI"), "f", 1, 1)[0] == "AvaSyakI"
    assert box(NominalSpec(stem="mfdu", pos="adj", genders=ALL, feminine="mfdvI"), "f", 1, 1)[0] == "mfdvI"
    assert usual(NominalSpec(stem="Izat-kara", pos="adj", genders=ALL, feminine="IzatkarA"), "f", 1, 1) == ["IzatkarA"]


@pytest.mark.parametrize("stem,female", [
    ("nir-manuzya", "nirmanuzyA"), ("a-putra", "aputrA"), ("nir-vEra", "nirvErA"), ("badDa-vEra", "badDavErA"),      # 4.1.14
    ("vA-nara", "vAnarI"), ("viMSati-tama", "viMSatitamI"), ("surA-pa", "surApI"), ("Bayan-kara", "BayankarI"),
])
def test_the_last_member_of_a_compound(stem, female):
    assert box(NominalSpec(stem=stem, pos="adj", genders=ALL), "f", 1, 1)[0] == female


@pytest.mark.parametrize("stem", ["sAvitra", "vESvAnara", "kzAtra", "vAsizWa", "SAmBava", "jAWara", "prAcetasa", "cAkzuza",
                                  "Artava", "mAtsya", "nABasa", "SAkuna", "mATura", "DArmika", "traya"])
def test_words_made_with_a_strong_first_vowel_have_long_i(stem):
    """4.1.15 (aR, aY, WaY, tayap). The corpus has -I for each of them; -A only for DArmika, four times."""
    assert box(NominalSpec(stem=stem, pos="adj", genders=ALL), "f", 1, 1)[0] == stem[:-1] + "I"


def test_words_that_destroy_or_calm_have_long_i():
    """-ana "that which does it" (4.1.15): corpus nASanI 61 : nASanA 8, praSamanI 21 : 2, vinASanI 33 : 1."""
    for stem in ("nASana", "praSamana", "vinASana", "saYjanana", "santarpaRa"):
        assert box(NominalSpec(stem=stem, pos="adj", genders=ALL), "f", 1, 1) == [stem[:-1] + "I", stem[:-1] + "A"]


# ------------------------------------------------------------------ usual forms

def test_usual_forms_of_half_pronouns():
    inner = NominalSpec(stem="antara", pos="adj", genders=ALL)
    assert [usual(inner, "m", *key) for key in ((1, 3), (5, 1), (7, 1))] == [["antarAH"], ["antarAt"], ["antare"]]  # 1.1.36; 0 : 7
    for stem, plural in (("sva", "svAni"), ("uttara", "uttarARi"), ("dakziRa", "dakziRAni")):
        assert usual(NominalSpec(stem=stem, pos="adj", genders=ALL), "n", 1, 3) == [plural]


def test_a_neuter_without_a_masculine_keeps_its_n():
    assert box(NominalSpec(stem="svasti", genders=["f", "n"]), "n", 4, 1) == ["svastine"]                            # 7.1.74


@pytest.mark.parametrize("stem,pos,given,number", [("nir-vEra", "adj", "", 1), ("pApa", "adj", "pApI", 1), ("tri", "num", "tisf", 3),
                                                    ("vakra", "adj", "vakrI", 1), ("kANkzin", "adj", "kANkzinI", 1)])
def test_every_feminine_can_be_explained(stem, pos, given, number):
    spec = NominalSpec(stem=stem, pos=pos, genders=ALL, feminine=given)
    entry = Entry(id=f"{stem}.{pos}", lemma=sa(stem.replace("-", "")), pos=pos, nominal=spec, senses=[])
    steps = explain(entry, Features(pos=pos, gender="f", case=1, number=number), box(spec, "f", 1, number)[0]).steps
    assert steps and all(step.say.hi and step.say.en for step in steps)
