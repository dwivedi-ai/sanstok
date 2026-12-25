"""What a single word can be: every dictionary word, case, tense and so on that the grammar allows for it, likeliest first.

The dictionary proposes. Whatever only Vidyut's word list knows is made again by our own form engine: if the engine agrees the
analysis is as good as our own ("forms"), if not it stays, far down, as "kosha". Nothing is dropped for being rare, because the
checker calls a sentence wrong only when no analysis makes it right.

Score: the share of the uses of this form, in the corpus, that have this analysis, smoothed with the dictionary's estimate.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from functools import lru_cache
from itertools import chain, product
from os.path import commonprefix
from typing import TYPE_CHECKING, Literal

from .. import dictionary, forms, sandhi
from ..contracts import Analysis, Features, Form, NominalSpec, VerbSpec, sa
from ..text import normalize
from ..text.sounds import LETTERS, VOWELS
from . import lexicon, names
from .attested import same_form, same_word
from .endings import Reading, possible_stems

if TYPE_CHECKING:
    from .segment import Path

_TRUSTED = 3                                                 # uses in the corpus that count as evidence against our tables
_ALSO_NAMES = 0.1                                            # ... and that a common word which is also a listed name may be the name
_ELSEWHERE = 0.02                                            # what a use as a last member says about the word alone, and the reverse
MOST = 24                                                    # analyses kept for one word; the rest repeat them in rare words
_DOUBTED = 0.15                                              # what is left of a score when our engine does not make the form
SMOOTH = 3.0                                                 # the dictionary's estimate counts as this many occurrences
_INDECLINABLE = {"tva", "ya_absolutive", "tum"}


def analyse(slp1_word: str) -> list[Analysis]:
    """Every analysis of a word as it stands alone (raamaH, not raamo), best first. Empty: nobody knows this word.

    Unknown words that look like an inflected name get analyses with source "guess" and no entry id. They say what the word
    could be if its stem exists; they are not evidence that it does.
    """
    word = standard(slp1_word)
    if not word or any(c not in LETTERS for c in word):
        return []
    return [a.model_copy() for a in every(word)]


def every(word: str) -> tuple[Analysis, ...]:
    """The same for a word in its standard spelling, shared: copy before you change one."""
    return _known(word) or _compound(word) or guesses(word)


def simple(word: str) -> tuple[Analysis, ...]:
    """The same for a word known not to be a compound, or too odd to be cut."""
    word = standard(word)
    return _known(word) or guesses(word)


def standard(word: str) -> str:
    """The spelling under which words are filed: class nasals, final visarga, t and m."""
    return normalize(sandhi.pausa(word)) if word else word


@lru_cache(maxsize=2_000)
def _known(word: str) -> tuple[Analysis, ...]:
    """Simple words, verbs with prefixes, and words made with a living suffix, scored."""
    return tuple(_scored(evidence(word, last=False)))


def _scored(found: list[tuple[Analysis, float]]) -> list[Analysis]:
    whole = sum(n for _, n in found) + SMOOTH
    scored = [a.model_copy(update={"score": round((n + SMOOTH * p) / whole, 5)}) for (a, n), p in zip(found, expected(found), strict=True)]
    return sorted(_as_taught(sorted(scored, key=lambda a: -a.score)), key=lambda a: -a.score)[:MOST]


_PRESENT = {"lat", "lan", "lot", "vidhilin"}


def _as_taught(scored: list[Analysis]) -> list[Analysis]:
    """yacCati belongs to yam and by 7.3.78 to dA. The corpus files it under yam; the course teaches it as "gives". Where two
    plain verbs share a present stem and the course teaches the rarer one earlier, the two change places."""
    best: dict[str, int] = {}
    for i, a in enumerate(scored):
        f = a.features
        if not a.verb or a.verb.prefixes or f.derived or not (f.lakara in _PRESENT and f.voice == "active" or f.krt == "at"):
            continue
        first = scored[j := best.setdefault(f.model_dump_json(exclude={"pada"}), i)]
        if _stage(a.entry_id) < _stage(first.entry_id):
            scored[i], scored[j] = a.model_copy(update={"score": first.score}), first.model_copy(update={"score": a.score})
    return scored


@lru_cache(maxsize=2_000)
def _stage(entry_id: str | None) -> int:
    """When a learner meets the word, 1 to 5; later than all of these if the course has no gloss for it."""
    entry = dictionary.get(entry_id) if entry_id else None
    taught = entry is not None and entry.level and any(sense.hi_by == "sanstok" for sense in entry.senses)
    return entry.level if taught else 6


def expected(found: list[tuple[Analysis, float]]) -> list[float]:
    """The dictionary's estimates, weighed by how often a noun stands in that case and number at all."""
    places = [lexicon.place(a.features.case, a.features.number) for a, _ in found]
    top = max(places, default=1.0)
    return [a.score * place / top for (a, _), place in zip(found, places, strict=True)]


def evidence(word: str, last: bool) -> list[tuple[Analysis, float]]:
    """Every analysis with the dictionary's estimate of it, and how often the corpus has the form with this meaning: as a word
    of its own, or as the last member of a compound. aham alone is "I", at the end of a compound "day"."""
    found = [_confirmed(a, word) for a in dictionary.lookup_form(word)]
    have = {a.entry_id for a in found}
    found += [a for a in lexicon.indeclinables(word) if a.entry_id not in have]
    if not any(a.source == "forms" for a in found):
        found += _declined(word)
    if not any(a.source == "forms" and (a.features.pos == "v" or a.features.krt) for a in found):
        made = _prefixed(word)                               # it may be a listed verb in the voice the list does not give it
        named = {(a.entry_id, a.features.lakara, a.features.krt) for a in made if a.entry_id}
        found = [a for a in found if (a.entry_id, a.features.lakara, a.features.krt) not in named] + made
    if not any(a.features.lakara for a in found):
        found += _other_voice(word)
    if not found:
        found += _suffixed(word)
    found += _without_augment(word)
    counted = _counted(word, _unique(found), last)
    return counted if last else counted + _named_too(word, counted)


def _named_too(word: str, ordinary: list[tuple[Analysis, float]]) -> list[tuple[Analysis, float]]:
    """The listed names and what they are worth. Who reads, goes or is a friend may well be Kavita; but where the same stem is an
    ordinary word too, jIvane is "in life" before it is "in Jivan"."""
    free = lexicon.counts(word).free
    words = {a.lemma.slp1.rstrip("aA") for a, _ in ordinary if a.entry_id and a.features.case != 1}
    out = []
    for a in _named(word):
        if a.features.case != 1 and a.lemma.slp1.rstrip("aA") in words:
            a = a.model_copy(update={"score": round(_ALSO_NAMES * a.score, 4)})
            out.append((a, _ALSO_NAMES * free * a.score))
        else:
            out.append((a, max(lexicon.NAMED, _ALSO_NAMES * free) * a.score))
    return out


def _named(word: str) -> list[Analysis]:
    """The word as a listed name of a person or place. AzA stays "hope" as well."""
    if gender := names.unchanging(word):
        whole = Features(pos="name", gender=gender)
        return [Analysis(lemma=sa(word), entry_id=None, features=whole, score=1.0, source="library")]
    return [
        Analysis(lemma=sa(r.stem), entry_id=None, features=Features(pos="name", gender=r.gender, case=r.case, number=r.number),
                 score=round(lexicon.name_share(r), 4), source="library")
        for r in possible_stems(word, lambda r: r.gender in names.genders(r.stem))
    ]


def _counted(word: str, found: list[Analysis], last: bool) -> list[tuple[Analysis, float]]:
    """Gives each analysis its uses in the corpus, shared out where several fit, and adds what only the corpus knows."""
    counts = [0.0] * len(found)
    extra = []
    for use in lexicon.uses(word):
        count = use.last + _ELSEWHERE * use.free if last else use.free + _ELSEWHERE * use.last
        same = [i for i, a in enumerate(found) if same_form(a.features, use.features) and same_word(a, word, use.lemma, use.lemma_id, use.features)]
        weight = sum(found[i].score for i in same)
        for i in same:
            counts[i] += count * found[i].score / weight if weight else count / len(same)
        if not same and (use.free + use.last >= _TRUSTED or not found) and (a := _attested(use)) is not None:
            extra.append((_confirmed(a, word) if a.verb else a, count))
    return list(zip(found, counts, strict=True)) + extra


def _attested(use: lexicon.Use) -> Analysis | None:
    """A form that texts have and our tables do not make: epic forms, rare words, now and then a mistake of the corpus."""
    f = use.features
    if not (f.case or f.lakara or f.krt or f.pos == "ind"):
        return None
    lemma = normalize(use.lemma)
    entry = next((e for e in dictionary.by_lemma(lemma) if e.pos == f.pos or f.pos != "v" and e.nominal), None)
    if f.krt:
        f = f.model_copy(update={"pos": "adj" if f.case else "ind"})
    return Analysis(lemma=sa(lemma), entry_id=entry.id if entry else None, verb=entry.verb if entry else None, features=f, score=0.1, source="kosha")


# ------------------------------------------------------------------ does our own engine make this form?

def _confirmed(a: Analysis, word: str) -> Analysis:
    if a.source == "forms":
        return a
    features = _made(a, word) if a.features.case or a.features.lakara or a.features.krt else a.features
    if features is None:
        return a.model_copy(update={"score": a.score * _DOUBTED})
    return a.model_copy(update={"source": "forms", "features": features})


def _made(a: Analysis, word: str) -> Features | None:
    """The features if the engine gives this word for them, with the voice it found; None if it does not."""
    f = a.features
    found = _matching(a, word)
    if not found:
        return None
    if not f.lakara:
        return f
    padas = {m.features.pada for m in found}
    return f.model_copy(update={"pada": padas.pop() if len(padas) == 1 else None})


def _matching(a: Analysis, word: str) -> list[Form]:
    """The forms our engine makes for this analysis that are spelled like the word."""
    f = a.features
    try:
        if f.lakara:
            for pada in (f.pada, "P", "A"):                  # asked for a voice the verb does not have, the engine marks it as rare
                made = forms.conjugate_cell(_derived(a), f.lakara, f.person, f.number, f.voice or "active", pada)
                if found := [m for m in made if m.text.slp1 == word]:
                    return found
            return []
        if f.krt in _INDECLINABLE:
            return [m for m in forms.nonfinite(_derived(a), f.krt) if m.text.slp1 == word]
        if f.krt:
            specs = forms.participles(_derived(a), f.krt)
        else:
            specs = [_nominal(a.entry_id)] if a.entry_id else []
        return [m for spec in specs if spec for m in forms.decline_cell(spec, f.gender, f.case, f.number) if m.text.slp1 == word]
    except Exception:                                        # a root or stem that the engine does not know
        return []


Standing = Literal["usual", "permitted", "rare", "vedic", "attested", "listed", "guess"]


def standing(slp1_word: str, a: Analysis) -> Standing:
    """How sure we are that the word has this form at all, for whoever wants to say "check this" and not "wrong".

    usual to vedic: our tables make the form, and this is what they say of it; the other voice of a verb is "rare". A listed
    name is usual.
    attested: texts have it, our tables do not make it (viSvaset, trAhi). listed: only Vidyut's word list has it.
    """
    word = standard(slp1_word)
    if a.source == "guess":
        return "guess"
    if a.source == "library":
        return "usual"
    if a.features.case or a.features.lakara or a.features.krt:
        found = _matching(a, _last_shape(word, a))
        if found:
            return found[0].status
    elif a.source != "kosha":
        return "usual"
    if any(same_form(a.features, use.features) for use in lexicon.uses(word)):
        return "attested"
    return "usual" if a.source == "forms" else "listed"


def _last_shape(word: str, a: Analysis) -> str:
    """The last member of a compound as a word of its own; without members the word itself."""
    if not a.members:
        return word
    for path in _ways_to_cut(word):
        if [lexicon.member_lemma(p.text) for p in path.pieces[:-1]] == [m.slp1 for m in a.members]:
            return path.pieces[-1].text
    return word


def _derived(a: Analysis) -> VerbSpec:
    return a.verb.model_copy(update={"derived": a.features.derived}) if a.verb.derived != a.features.derived else a.verb


@lru_cache(maxsize=4_000)
def _nominal(entry_id: str) -> NominalSpec | None:
    entry = dictionary.get(entry_id)
    return entry.nominal if entry else None


# ------------------------------------------------------------------ words that no index has

@lru_cache(maxsize=4_000)
def _entries(stem: str) -> tuple[tuple[str, NominalSpec, int], ...]:
    """Dictionary words with this stem. aDyApikA is found through aDyApaka: 7.3.44 makes -ikA the feminine of -aka."""
    found = [(e.id, e.nominal, e.count) for e in dictionary.by_lemma(stem) if e.nominal and e.lemma.slp1 == stem]     # by_lemma is lenient
    if not found and stem.endswith("ikA"):
        spec = NominalSpec(stem=stem, pos="n", genders=["f"])
        found = [(e.id, spec, e.count) for e in dictionary.by_lemma(stem[:-3] + "aka") if e.nominal]
    if not found and stem[-1] == "I":                        # ABimAnikI, the feminine of ABimAnika
        found = [(e.id, e.nominal, e.count) for e in dictionary.by_lemma(stem[:-1] + "a") if e.nominal and _feminine(e.nominal) == stem]
    return tuple(found)


def _feminine(spec: NominalSpec) -> str:
    return forms.decline_cell(spec, "f", 1, 1)[0].text.slp1 if "f" in spec.genders else ""


def _declined(word: str, new_genders: bool = False) -> list[Analysis]:
    """Forms of dictionary nouns that nobody listed. With `new_genders` also those a word takes at the end of a compound that
    describes something else: candramuKaH "moon-faced", from the neuter muKa."""
    out = []
    for r in possible_stems(word, lambda r: _entries(r.stem)):
        for entry_id, spec, count in _entries(r.stem):
            own = r.gender in spec.genders
            if not own and not new_genders:
                continue
            pos = spec.pos if own else "adj"
            features = Features(pos=pos, gender=r.gender, case=r.case, number=r.number)
            score = (0.3 if own else 0.15) * min(1.0, 0.2 + count / 500)
            out.append(Analysis(lemma=sa(spec.stem), entry_id=entry_id, features=features, score=score, source="forms"))
    return out


def _prefixed(word: str) -> list[Analysis]:
    """A verb with a prefix that the dictionary does not list together: the rest must be a verb form, and the engine must make
    the whole word."""
    out = []
    for left, prefix, right in chain(_prefix_first(word), _become_first(word)):
        for a in dictionary.lookup_form(right):
            if a.verb is None or a.features.krt in ("a_noun", "ti_noun", "aka", "in_agent"):
                continue
            if prefix not in _PREFIX.values() and (a.verb.prefixes or a.verb.root not in _BECOME):
                continue
            krt = "ya_absolutive" if a.features.krt == "tva" else a.features.krt
            entry = dictionary.get(f"{prefix}-{a.entry_id}")
            verb = entry.verb if entry and entry.verb else a.verb.model_copy(update={"prefixes": [prefix, *a.verb.prefixes], "padas": []})
            new = Analysis(lemma=a.lemma, entry_id=entry.id if entry else None, verb=verb, score=a.score * 0.5, source="forms",
                           features=a.features.model_copy(update={"krt": krt, "pada": None}))
            features = _made(new, word)
            if features is not None:
                lemma = next((j.text for j in sandhi.join(left, a.lemma.slp1, context="prefix")), left + a.lemma.slp1)
                out.append(new.model_copy(update={"lemma": sa(lemma), "features": features}))
    return out


_BECOME = ("kf", "BU")


def _prefix_first(word: str) -> Iterator[tuple[str, str, str]]:
    for i in _prefix_ends(word):
        for s in sandhi.splits(word, i, context="prefix"):
            if prefix := _PREFIX.get(s.left):
                yield s.left, prefix, s.right


def _become_first(word: str) -> Iterator[tuple[str, str, str]]:
    """SuklI-karoti "makes white", SuklI-Bavati "turns white" (5.4.50): a known stem whose last a has become I (7.4.32)."""
    for match in _AFTER_I.finditer(word):
        i = match.start() + 1
        first = word[: i - 1]
        if len(first) > 1 and any(a.features.case for stem in (first + "a", first + "A") for a in dictionary.lookup_form(stem)):
            yield first + "I", first + "I", word[i:]


_AFTER_I = re.compile("I(?=[kcBb])|y(?=a[kcBb])")
_PREFIX = {p: p for p in "pra parA apa sam anu ava vi A ni aDi api ati su aBi prati pari upa".split()} | {"niH": "nis", "duH": "dus", "ut": "ud"}


def _prefix_ends(word: str) -> list[int]:
    """Places where a prefix can end, from the first letters: a join changes no more than the last letter of a prefix."""
    ends = {len(p) + d for p in _PREFIX for d in (-1, 0, 1) if word.startswith(p[: min(2, len(p) - 1)] or tuple("AeoEO"))}
    return sorted(i for i in ends if 0 < i < len(word) - 2)


@lru_cache(maxsize=1)
def _voice_endings() -> frozenset[tuple[str, str]]:
    """Endings of one voice and those of the other in the same place of the table, from a verb that has both: -ti and -te."""
    pairs = set()
    model = VerbSpec(root="pac", gana=1)
    for lakara, person, number in product(("lat", "lan", "lot", "vidhilin", "lrt"), (1, 2, 3), (1, 2, 3)):
        for p, a in product(*(forms.conjugate_cell(model, lakara, person, number, "active", pada) for pada in ("P", "A"))):
            shared = len(commonprefix([p.text.slp1, a.text.slp1]))
            ends = p.text.slp1[shared:], a.text.slp1[shared:]
            pairs |= {ends, ends[::-1]}
    return frozenset(pairs)


def _other_voice(word: str) -> list[Analysis]:
    """sevati for sevate: a verb used in the voice it does not have. The engine makes it and calls it rare."""
    out = []
    for mine, other in _voice_endings():
        if not mine or not word.endswith(mine) or not lexicon.is_verb_form(full := word[: -len(mine)] + other):
            continue
        for a in dictionary.lookup_form(full):
            if a.features.lakara and a.features.voice == "active":
                new = a.model_copy(update={"features": a.features.model_copy(update={"pada": None}), "score": a.score * 0.3, "source": "forms"})
                if (features := _made(new, word)) is not None:
                    out.append(new.model_copy(update={"features": features}))
    return out


def _without_augment(word: str) -> list[Analysis]:
    """Past forms that lack their a- and are right only after mA: mA gamaH. The features are those of the full form."""
    if word[0] in VOWELS:
        return []
    full = [("a" + word, 0)]
    for i in range(2, min(5, len(word) - 2)):                # pra|madaH: pra + amadaH
        if word[:i] in _PREFIX and word[i] not in VOWELS:
            full += [(j.text, i) for j in sandhi.join(word[:i], "a" + word[i:], context="prefix")]
    out = []
    for text, at in full:
        if not lexicon.is_verb_form(text):
            continue
        for a in dictionary.lookup_form(text):
            f = a.features
            if f.lakara in ("lun", "lan") and f.voice == "active" and bool(at) == bool(a.verb.prefixes) and _bare(a, word):
                out.append(a.model_copy(update={"score": a.score * (0.2 if f.lakara == "lun" else 0.05), "source": "forms"}))
    return out


def _bare(a: Analysis, word: str) -> bool:
    f = a.features
    try:
        return any(m.text.slp1 == word for m in forms.without_augment(_derived(a), f.lakara, f.person, f.number, f.pada))
    except Exception:                                        # a root that the engine does not know
        return False


# Suffixes that can be put on almost any noun, so that no dictionary lists the results. Notes 05, sections on taddhita.
_SUFFIXES = {
    "taH": "ind", "vat": "ind", "SaH": "ind", "tva": "n", "tA": "n", "maya": "adj", "tara": "adj", "tama": "adj", "mAtra": "adj",
}

_ABSTRACT = {"tva": "n", "tA": "f"}                          # their only gender


def _suffixed(word: str) -> list[Analysis]:
    """grAmataH, mahattvam, Atmavat, jalamayaH: from any noun of the dictionary."""
    out = []
    for ending in ("taH", "vat", "SaH"):
        stem = word.removesuffix(ending)
        if stem != word and len(stem) > 1 and _entries(stem):
            out.append(Analysis(lemma=sa(word), entry_id=None, features=Features(pos="ind"), score=0.3, source="forms"))
    for r in possible_stems(word, _suffix):
        ending = _suffix(r)
        degree = {"tara": "comparative", "tama": "superlative"}.get(ending, "")
        features = Features(pos=_SUFFIXES[ending], gender=r.gender, case=r.case, number=r.number, degree=degree)
        out.append(Analysis(lemma=sa(_masculine(r)), entry_id=None, features=features, score=0.3, source="forms"))
    return out


def _suffix(r: Reading) -> str:
    """The living suffix on this stem, if what is left is a dictionary word."""
    whole = _masculine(r)
    for ending, pos in _SUFFIXES.items():
        stem = whole.removesuffix(ending)
        if pos != "ind" and stem != whole and len(stem) > 1 and r.gender == _ABSTRACT.get(ending, r.gender) and _entries(stem):
            return ending
    return ""


def _masculine(r: Reading) -> str:
    """maDuratara for the feminine maDuratarA (4.1.4), jalamaya for jalamayI (4.1.15); any other stem as it is."""
    if r.gender != "f" or not r.stem.endswith(("tarA", "tamA", "mAtrA", "mayI")):
        return r.stem
    return r.stem[:-1] + "a"


# ------------------------------------------------------------------ compounds

@lru_cache(maxsize=1_000)
def last_member(word: str) -> tuple[Analysis, ...]:
    """What a word can be at the end of a compound: a noun form, in its own gender or in that of what is described."""
    known = [(a, n) for a, n in evidence(word, last=True) if a.features.case or a.features.pos == "ind"]
    have = {(a.lemma.slp1, a.features.gender, a.features.case, a.features.number) for a, _ in known}
    extra = [a for a in _declined(word, new_genders=True)
             if (a.lemma.slp1, a.features.gender, a.features.case, a.features.number) not in have]
    return tuple(_scored(known + [(a, 0.0) for a in _unique(extra)]))


def compound(word_members: Iterable[str], last: str) -> list[Analysis]:
    *before, first = word_members
    found = last_member(last)
    if found and found[0].lemma.slp1 in _ABSTRACT:           # the corpus cuts pawu-tvam; -tva and -tA are suffixes, not members
        whole = sandhi.join(first, last, context="compound")[0].text
        if made := _known(whole) or _suffixed(whole):
            found, first = made, ""
    members = [sa(lexicon.member_lemma(m)) for m in (*before, first) if m]
    return [a.model_copy(update={"members": [*members, *a.members]}) for a in found or _compound(last)]     # malayasamIre is one itself


def _ways_to_cut(word: str) -> tuple[Path, ...]:
    from .segment import segment
    return segment(word, 4, inside=True) if len(word) > 4 else ()


@lru_cache(maxsize=500)
def _compound(word: str) -> tuple[Analysis, ...]:
    from .segment import unknown_cost
    found: list[Analysis] = []
    paths = [path for path in _ways_to_cut(word) if len(path.pieces) > 1]
    for path in paths:
        if path.cost > min(unknown_cost(word) + 1, paths[0].cost + 1.5):
            break
        *members, last = [p.text for p in path.pieces]
        for a in compound(members, last):
            found.append(a.model_copy(update={"score": round(a.score * 10 ** ((paths[0].cost - path.cost) / 2), 4)}))
    return tuple(sorted(found, key=lambda a: -a.score)[:MOST])


# ------------------------------------------------------------------ unknown words

@lru_cache(maxsize=500)
def guesses(word: str) -> tuple[Analysis, ...]:
    """The stem and case of a word that looks like an inflected name in a, A, i, I or u."""
    out = []
    for r in possible_stems(word, lambda r: _likely_name(r, word)):
        weight = (0.2 if r.stem[-1] in "aA" else 0.1) * lexicon.place(r.case, r.number) * (0.6 if r.gender == "n" else 1.0)
        if r.stem.endswith(("AyA", "iyA")):                  # priyaNkAyAH is far likelier from priyaNkA
            weight *= 0.1
        features = Features(pos="name", gender=r.gender, case=r.case, number=r.number)
        out.append(Analysis(lemma=sa(r.stem), entry_id=None, features=features, score=weight, source="guess"))
    return tuple(sorted(_unique(out), key=lambda a: -a.score)[:8])


def _likely_name(r: Reading, word: str) -> bool:
    plain = r.stem[-1] in "aAiIu" and (r.stem != word or r.stem[-1] in "AI") and r.case != 8
    return plain and not (r.stem[-1] in "iu" and r.gender == "n") and sum(c in VOWELS for c in r.stem) > 1


# ------------------------------------------------------------------ order

def _unique(found: Iterable[Analysis]) -> list[Analysis]:
    out: dict[tuple, Analysis] = {}
    for a in found:
        key = (a.lemma.slp1, a.entry_id, a.features.model_dump_json(), a.verb.model_dump_json() if a.verb else "")
        if key not in out or out[key].score < a.score:
            out[key] = a
    return list(out.values())


__all__ = ["analyse", "guesses", "compound", "last_member", "standard"]
