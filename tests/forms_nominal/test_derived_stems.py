"""New stems: feminine, comparative, superlative, ordinals, participles.

Feminines: the examples printed in note 03, section 5. Comparison: the table of section 8, every row.
Ordinals: table 1 of note 08, 1 to 100. Participles: note 03, 2.11, and the rules cited beside each case."""

from __future__ import annotations

from pathlib import Path

import pytest

from sanstok.contracts import NominalSpec
from sanstok.forms.nominal import comparative, decline, decline_cell, feminine, superlative
from sanstok.forms.nominal import derive
from sanstok.forms.nominal.derive import ordinal_stems

from notes_tables import cardinals, comparison

COUNTED = {line.split("\t")[1] for line in
           (Path(derive.__file__).with_name("feminines.tsv")).read_text(encoding="utf-8").splitlines()[1:]}


def adj(stem: str, klass: str = "") -> NominalSpec:
    return NominalSpec(stem=stem, pos="adj", genders=["m", "f", "n"], klass=klass)


def stems(specs: list[NominalSpec]) -> list[str]:
    return [s.stem for s in specs]


@pytest.mark.parametrize("stem,more,most", comparison())
def test_comparison_table(stem, more, most):
    assert set(more) <= set(stems(comparative(adj(stem))))
    assert set(most) <= set(stems(superlative(adj(stem))))


def test_tara_and_tama_are_always_possible():
    assert stems(comparative(adj("mfdu"))) == ["mfdutara", "mradIyas"]
    assert stems(comparative(adj("vidvas"))) == ["vidvattara"]
    assert stems(superlative(adj("DImat"))) == ["DImattama"]
    assert comparative(NominalSpec(stem="deva", genders=["m"])) == []
    assert comparative(adj("mfdutara")) == []


@pytest.mark.parametrize("number,cardinal,ordinals", cardinals())
def test_ordinals_1_to_100(number, cardinal, ordinals):
    assert {d.stem for d in ordinal_stems(cardinal[0])} == set(ordinals)


ADJECTIVES = {
    "DImat": ["DImatI"], "vidvas": ["viduzI"], "mahat": ["mahatI"], "daRqin": ["daRqinI"], "mfdu": ["mfdu", "mfdvI"],
    "laGu": ["laGu", "laGvI"], "pARqu": ["pARqu"], "Karu": ["Karu"], "bahu": ["bahu", "bahvI"], "Suci": ["Suci"],
    "yAdfSa": ["yAdfSI"], "itvara": ["itvarI"], "adyatana": ["adyatanI"], "ayasmaya": ["ayasmayI"], "paYcama": ["paYcamI"],
    "mAnuza": ["mAnuzI"], "Akzika": ["AkzikI"], "paYcataya": ["paYcatayI"], "sundara": ["sundarI"], "taruRa": ["taruRI"],
    "gOra": ["gOrI"], "Sveta": ["SvetA"], "kapila": ["kapilA"], "eta": ["enI", "etA"], "rohita": ["rohiRI", "rohitA"],
    "madIya": ["madIyA"], "mfdutara": ["mfdutarA"], "mfdutama": ["mfdutamA"], "jyezWa": ["jyezWA"], "Sreyas": ["SreyasI"],
    "prAc": ["prAcI"], "pratyac": ["pratIcI"], "yuvan": ["yuvati"], "gata": ["gatA"], "kArya": ["kAryA"], "sarva": ["sarvA"],
    "viMSatitama": ["viMSatitamI"],
}
NOUNS = {
    "kartf": ["kartrI"], "rAjan": ["rAjYI"], "nara": ["nArI"], "nf": ["nArI"], "brAhmaRa": ["brAhmaRI"], "kumAra": ["kumArI"],
    "nartaka": ["nartakI"], "gopa": ["gopI"], "indra": ["indrARI"], "mfqa": ["mfqAnI"], "mAtula": ["mAtulAnI", "mAtulI"],
    "aja": ["ajA"], "aSva": ["aSvA"], "kokila": ["kokilA"], "bAla": ["bAlA"], "SvaSura": ["SvaSrU"], "paNgu": ["paNgU"],
    "kuru": ["kurU"], "pati": ["patnI"], "matsya": ["matsI"], "vfzala": ["vfzalI"], "Svan": ["SunI"], "mUzaka": ["mUzikA"],
}


@pytest.mark.parametrize("stem,expected", ADJECTIVES.items())
def test_feminine_of_adjectives(stem, expected):
    """The printed form first. Any further form must be one that the corpus counts vouch for."""
    ours = stems(feminine(adj(stem)))
    assert ours[:len(expected)] == expected
    assert ours == expected or stem in COUNTED


# From the corpus counts (feminines.tsv): the commoner form first. Grammar alone would miss these.
@pytest.mark.parametrize("stem,expected", [
    ("SASvata", ["SASvatI", "SASvatA"]), ("mAnasa", ["mAnasI", "mAnasA"]), ("prOQa", ["prOQA"]),
    ("sadfSa", ["sadfSI", "sadfSA"]), ("Atmaka", ["AtmikA", "AtmakA"]), ("kAraka", ["kArikA", "kArakA"]), ("pradAyaka", ["pradAyikA", "pradAyakA"]), ("dIpana", ["dIpanI", "dIpanA"])])
def test_feminines_found_in_texts(stem, expected):
    assert stems(feminine(adj(stem))) == expected


@pytest.mark.parametrize("stem,expected", NOUNS.items())
def test_feminine_of_nouns(stem, expected):
    assert stems(feminine(NominalSpec(stem=stem, genders=["m"]))) == expected


def test_a_noun_we_cannot_judge_gets_no_feminine():
    assert feminine(NominalSpec(stem="vfkza", genders=["m"])) == []


def test_the_dictionary_can_name_the_feminine():
    spec = NominalSpec(stem="nIla", pos="adj", genders=["m", "f", "n"], feminine="nIlI")
    assert decline_cell(spec, "f", 1, 1)[0].text.slp1 == "nIlI"


# participle as the verb builder sends it: stem, klass, feminine stems, nom. sg. m., nom. dual n.
PARTICIPLES = [
    ("gacCat", "at", ["gacCantI"], "gacCan", ["gacCantI"]),                 # 7.1.81
    ("tudat", "at_both", ["tudantI", "tudatI"], "tudan", ["tudantI", "tudatI"]),  # 7.1.80
    ("yAt", "at_both", ["yAntI", "yAtI"], "yAn", ["yAntI", "yAtI"]),
    ("kurvat", "at_weak", ["kurvatI"], "kurvan", ["kurvatI"]),
    ("dadat", "at_redup", ["dadatI"], "dadat", ["dadatI"]),                 # 7.1.78
    ("gatavat", "mat", ["gatavatI"], "gatavAn", ["gatavatI"]),
    ("tasTivas", "vas", ["tasTuzI"], "tasTivAn", ["tasTuzI"]),
    ("laBamAna", "a", ["laBamAnA"], "laBamAnaH", ["laBamAne"]),
    ("gata", "a", ["gatA"], "gataH", ["gate"]),
    ("karizyat", "at_both", ["karizyantI", "karizyatI"], "karizyan", ["karizyantI", "karizyatI"]),
]


@pytest.mark.parametrize("stem,klass,female,masculine,dual", PARTICIPLES)
def test_participles(stem, klass, female, masculine, dual):
    spec = adj(stem, klass)
    assert stems(feminine(spec)) == female
    assert [f.text.slp1 for f in decline_cell(spec, "m", 1, 1)] == [masculine]
    assert [f.text.slp1 for f in decline_cell(spec, "n", 1, 2)] == dual
    nominatives = {f.text.slp1 for f in decline_cell(spec, "f", 1, 1)}
    assert nominatives == set(female)


def test_no_n_in_doubled_participles_except_the_optional_plural():
    spec = adj("dadat", "at_redup")
    assert [f.text.slp1 for f in decline_cell(spec, "n", 1, 3)] == ["dadanti", "dadati"]                  # 7.1.79
    assert [f.text.slp1 for f in decline_cell(spec, "m", 2, 1)] == ["dadatam"]


def first(spec: NominalSpec, gender: str, case: int, number: int) -> str:
    return decline_cell(spec, gender, case, number)[0].text.slp1


def test_stems_as_the_corpus_dictionary_spells_them():
    """hanumant, jagant, ahar are the words hanumat, jagat, ahan (note 03 gives their forms)."""
    assert first(NominalSpec(stem="hanumant", genders=["m"]), "m", 1, 1) == "hanumAn"
    assert first(NominalSpec(stem="jagant", genders=["n"]), "n", 1, 1) == "jagat"
    assert first(NominalSpec(stem="ahar", genders=["n"]), "n", 3, 1) == "ahnA"
    assert stems(feminine(adj("bfhant"))) == ["bfhatI"]


def test_noun_in_a_that_is_also_feminine():
    """-A by the general rule (4.1.4), -I where the corpus has it (4.1.41)."""
    assert first(NominalSpec(stem="yojana", genders=["n", "f"]), "f", 1, 1) == "yojanA"
    assert first(NominalSpec(stem="kadala", genders=["m", "f"]), "f", 1, 1) == "kadalI"


def test_grammar_labels_have_no_table():
    assert decline(NominalSpec(stem="liN", genders=["m"])) == []
    assert decline_cell(NominalSpec(stem="liN", genders=["m"]), "m", 1, 1) == []
