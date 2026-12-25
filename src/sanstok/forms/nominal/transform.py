"""What a noun, adjective, pronoun or numeral can become with one click."""

from __future__ import annotations

from collections.abc import Iterator

from ...contracts import Bi, Entry, Features, Form, NominalSpec, RuleRef, Transformation, sa
from . import texts
from .classes import has_table, split_compound, tidy
from .derive import OTHER_MEANING, abstract_stems, before_consonant, join_t, noun_status, ordinal_stems, possessive_stem
from .paradigm import Word, class_of, respelled
from .sounds import pause
from .tables import comparative, decline_cell, feminine, superlative

_CASE_LEVEL = {1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 2, 7: 2, 8: 2}
_FIRST_FORMS = {"dvi": "dviH", "tri": "triH", "catur": "catuH", "eka": "sakft"}
_WAYS = {"zaz": "zoQA", "catur": "caturDA"}


def _bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


def nominal_transformations(entry: Entry) -> list[Transformation]:
    """The buttons, simplest first. `table` names a table of `decline(entry.nominal)`."""
    if entry.nominal is None or not has_table(entry.nominal.stem):
        return []
    spec = respelled(entry.nominal)
    made = [*_cases(spec), *_numbers(spec), *_genders(spec)]
    if spec.pos == "adj":
        made += [*_degrees(spec), *_adverb(spec), *_abstract(spec)]
    elif spec.pos == "n":
        made += [*_from_nouns(spec), *_abstract(spec)]
    elif spec.pos == "num":
        made += _from_numerals(spec)
    return sorted(made, key=lambda t: t.level)


def _table_id(spec: NominalSpec, gender: str) -> str:
    return "mfn" if Word.of(spec).genderless else gender


def _cases(spec: NominalSpec) -> Iterator[Transformation]:
    """One button per case, in the first number the word has."""
    gender = spec.genders[0]
    for case, (plain, name) in texts.CASES.items():
        sample = _first(spec, gender, case)
        if sample:
            yield Transformation(
                id=f"case_{case}", group="case", title=plain, sample=sample, level=_CASE_LEVEL[case],
                table=_table_id(spec, gender),
                explain=_bi(f"शब्द का यह रूप तब आता है जब अर्थ हो: {plain.hi}। नाम: {name.hi}।",
                            f"Use this form for the meaning: {plain.en}. Name: {name.en}."))


def _first(spec: NominalSpec, gender: str, case: int, numbers: tuple[int, ...] = (1, 3, 2)) -> Form | None:
    if spec.only_number:
        numbers = (spec.only_number,)
    return next((f[0] for n in numbers if (f := decline_cell(spec, gender, case, n))), None)


def _numbers(spec: NominalSpec) -> Iterator[Transformation]:
    gender = spec.genders[0]
    if spec.only_number or not decline_cell(spec, gender, 1, 1):
        return
    for number, key, level, hi, en in (
            (2, "dual", 2, "संस्कृत में दो के लिए अलग रूप होता है: “दो बालक” एक ही शब्द में।",
             "Sanskrit has a separate form for exactly two."),
            (3, "plural", 1, "दो से अधिक के लिए यह रूप।", "The form for more than two.")):
        forms = decline_cell(spec, gender, 1, number)
        if forms and forms[0].status == "usual":
            yield Transformation(id=key, group="case", title=texts.NUMBERS[number][0], explain=_bi(hi, en),
                                 sample=forms[0], level=level, table=_table_id(spec, gender))


def _genders(spec: NominalSpec) -> Iterator[Transformation]:
    if Word.of(spec).genderless:
        return
    if len(spec.genders) > 1:
        for gender, key in (("m", "masculine"), ("f", "feminine"), ("n", "neuter")):
            sample = _first(spec, gender, 1) if gender in spec.genders else None
            if sample:
                yield Transformation(
                    id=key, group="gender", title=texts.GENDERS[gender], sample=sample, level=1, table=gender,
                    explain=_bi(f"{texts.GENDERS[gender].hi} शब्द के साथ यह रूप आता है।",
                                f"The form that goes with a {texts.GENDERS[gender].en} noun."))
        return
    if spec.pos == "n" and spec.genders == ["m"]:
        for female in feminine(spec)[:1]:
            yield Transformation(
                id="feminine", group="gender", title=_bi("स्त्री या मादा के लिए", "for a woman or female"), level=2, table=None,
                explain=_bi("इसी शब्द का स्त्रीलिंग: “बालक” से “बालिका”।", "The feminine of the same word: bālaka, bālikā."),
                sample=decline_cell(female, "f", 1, 1)[0])


def _degrees(spec: NominalSpec) -> Iterator[Transformation]:
    for key, make, title, hi, en in (
            ("comparative", comparative, _bi("उससे अधिक …", "more …"),
             "दो में तुलना: “उससे बड़ा, उससे मीठा”। जिससे तुलना हो उसमें “से” वाला रूप (पञ्चमी) आता है।",
             "Comparing two: “bigger than, sweeter than”. The thing compared with takes the “from” case (ablative)."),
            ("superlative", superlative, _bi("सबसे अधिक …", "most …"),
             "बहुतों में सबसे आगे: “सबसे बड़ा”। जिनमें से चुना जाए उनमें “का/में” वाला रूप आता है।",
             "First among many: “the biggest”. The group takes the “of” or “in” case (genitive or locative).")):
        for new in make(spec)[:1]:
            gender = spec.genders[0]
            sample = decline_cell(new, gender, 1, 1)[0]
            degree = sample.features.model_copy(update={"degree": key})
            yield Transformation(id=key, group="degree", title=title, explain=_bi(hi, en), level=3, table=None,
                                 sample=sample.model_copy(update={"features": degree}))


def _adverb(spec: NominalSpec) -> Iterator[Transformation]:
    if "n" in spec.genders and spec.klass not in ("at", "at_both", "at_weak", "at_redup"):
        neuter = decline_cell(spec, "n", 2, 1)[0]
        yield _word("adverb", "indeclinable", _bi("काम कैसे हुआ", "how the action is done"), neuter.text.slp1, "4.1.2", 2,
                    "नपुंसकलिंग एकवचन का यही रूप क्रिया की विशेषता बताता है: “मधुरं गायति”, मीठा गाता है। यह नहीं बदलता।",
                    "This neuter singular form describes the action: madhuraṃ gāyati, “sings sweetly”. It never changes.")


_BY_RULE = Bi(hi="नियम से बना शब्द; ग्रन्थों में हमें नहीं मिला या बहुत कम मिला।",
              en="Made by rule; we found it in the texts hardly or not at all.")


def _as_in_texts(spec: NominalSpec, kind: str, sample: Form, rule: str) -> Form:
    """Of an adjective these words are free; of a noun the learner must see which ones nobody writes."""
    status = noun_status(spec.stem, kind) if spec.pos == "n" else "usual"
    return sample.model_copy(update={"rules": [RuleRef(id=rule)], "status": status, "note": _BY_RULE if status == "rare" else None})


def _abstract(spec: NominalSpec) -> Iterator[Transformation]:
    neuter, female = abstract_stems(spec.stem, class_of(Word.of(spec), spec.genders[0]))
    for key, derived, gender, ending in (("tva", neuter, "n", _bi("-त्व", "-tva")), ("ta", female, "f", _bi("-ता", "-tā"))):
        if key == "ta" and spec.stem in OTHER_MEANING:
            continue
        sample = decline_cell(NominalSpec(stem=derived.stem, genders=[gender]), gender, 1, 1)[0]
        yield Transformation(
            id=key, group="noun", title=_bi(f"… होने का भाव ({ending.hi})", f"-ness, being … ({ending.en})"), level=3, table=None,
            sample=_as_in_texts(spec, key, sample, derived.rule),
            explain=_bi("भाव या गुण का नाम: “मृदुत्व, मृदुता”, कोमलता। “-त्व” नपुंसकलिंग है, “-ता” स्त्रीलिंग।",
                        "The name of the quality or state: mṛdutva, mṛdutā “softness”. -tva is neuter, -tā feminine."))


def _from_nouns(spec: NominalSpec) -> Iterator[Transformation]:
    having = possessive_stem(spec.stem)
    if having:
        sample = decline_cell(NominalSpec(stem=having.stem, pos="adj", genders=["m", "f", "n"], klass="mat"), "m", 1, 1)[0]
        yield Transformation(
            id="having", group="derived", title=_bi("… वाला", "having …"), level=3, table=None,
            sample=_as_in_texts(spec, "having", sample, having.rule),
            explain=_bi("जिसके पास वह वस्तु या गुण हो: “गुणवान्”, गुण वाला।", "One who has the thing or quality: guṇavān “virtuous”."))
    middle = _middle(spec)
    if middle[-1] not in "sz":                     # manas + vat: the authorities show no safe model
        yield _word("like", "indeclinable", _bi("… की तरह", "like …"), _soft(middle) + "vat", "5.1.115", 3,
                    "काम की समानता: “पुत्रवत् पालयति”, पुत्र की तरह पालता है। यह शब्द नहीं बदलता।",
                    "Likeness of an action: putravat pālayati, “looks after … like a son”. It never changes.")
    yield _word("from", "indeclinable", _bi("… से, … की ओर से", "from …"), join_t(middle, "taH"), "5.4.44", 3,
                "“से” वाले रूप (पञ्चमी) के बदले: “ग्रामतः” यानी “ग्रामात्”। यह शब्द नहीं बदलता।",
                "Instead of the “from” case (ablative): grāmataḥ for grāmāt. It never changes.")


def _middle(spec: NominalSpec) -> str:
    head, last = split_compound(tidy(spec.stem))
    klass = class_of(Word.of(spec), spec.genders[0])
    return head + before_consonant(last, klass)


def _soft(middle: str) -> str:
    """vidvat + vat = vidvadvat; but s and sounds that are soft already stay."""
    return middle[:-1] + {"t": "d", "k": "g", "w": "q", "p": "b"}.get(middle[-1], middle[-1])


def _from_numerals(spec: NominalSpec) -> Iterator[Transformation]:
    stem = spec.stem
    for ordinal in ordinal_stems(stem)[:1]:
        sample = decline_cell(NominalSpec(stem=ordinal.stem, pos="adj", genders=["m", "f", "n"]), "m", 1, 1)[0]
        yield Transformation(id="ordinal", group="derived", title=_bi("कौन-सा: …वाँ", "which in order: …th"), level=2, table=None,
                             sample=sample.model_copy(update={"rules": [RuleRef(id=ordinal.rule)]}),
                             explain=_bi("क्रम बताने वाला शब्द: “पञ्चमः”, पाँचवाँ। यह विशेषण की तरह बदलता है।",
                                         "The order word: pañcamaḥ “fifth”. It changes like an adjective."))
    middle = {"zaz": "zaw"}.get(stem) or (stem[:-1] if stem.endswith("n") else stem)
    rule = "5.4.19" if stem == "eka" else "5.4.18" if stem in _FIRST_FORMS else "5.4.17"
    yield _word("times", "indeclinable", _bi("कितनी बार", "how many times"), _FIRST_FORMS.get(stem) or middle + "kftvaH", rule, 3,
                "“इतनी बार”: “पञ्चकृत्वः”, पाँच बार। यह शब्द नहीं बदलता।", "“So many times”: pañcakṛtvaḥ, five times. It never changes.")
    if stem in ("eka", "dvi", "tri", *_WAYS) or stem.endswith("n"):
        yield _word("ways", "indeclinable", _bi("कितने प्रकार से", "in how many ways"), _WAYS.get(stem) or middle + "DA", "5.3.42", 3,
                    "“इतने प्रकार से”: “द्विधा”, दो तरह से। यह शब्द नहीं बदलता।", "“In so many ways”: dvidhā, in two ways. It never changes.")


def _word(key: str, group: str, title: Bi, text: str, rule: str, level: int, hi: str, en: str) -> Transformation:
    """A word that does not change."""
    form = Form(text=sa(pause(text)), features=Features(pos="ind"), rules=[RuleRef(id=rule)])
    return Transformation(id=key, group=group, title=title, explain=_bi(hi, en), sample=form, level=level, table=None)
