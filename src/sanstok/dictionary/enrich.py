"""What joins words to each other and to the two languages of the reader: Hindi meanings that a source gives,
synonyms, relatives of one root, members of compounds, and modern words known only from translation tables."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable

from vidyut.prakriya import Dhatu, Krt, Pratipadika, Vyakarana

from ..text import normalize
from . import keys
from .merge import Word, gloss_terms
from .prefixes import split_group
from .records import RawSense, Row
from .sources import left_out
from .sources.dcs import Concept
from .sources.wiktionary import ID as WIKTIONARY
from .sources.wiktionary import Box
from .verbs import GANA

_NOUNS = (Krt.lyuw, Krt.ktin, Krt.GaY, Krt.ap, Krt.ac, Krt.tfc, Krt.Rvul, Krt.kta)       # gamana gati BAva Agama jaya gantf gamaka gata


class Index:
    """Words by spelling, most used first."""

    def __init__(self, words: Iterable[Word], count: dict[str, int]):
        self.count = count
        self.by_fold: dict[str, list[Word]] = defaultdict(list)
        self.by_ref: dict[str, Word] = {}
        self.by_id: dict[str, Word] = {}
        for w in words:
            self.add(w)
        for found in self.by_fold.values():
            found.sort(key=lambda w: (w.core is None, -count.get(w.id, 0)))

    def add(self, w: Word) -> None:
        self.by_fold[keys.fold(w.lemma)].append(w)
        self.by_id[w.id] = w
        for r in w.rows:
            if r.src == "dcs":
                self.by_ref[r.ref] = w

    def find(self, lemma: str, pos: str = "") -> list[Word]:
        found = self.by_fold.get(keys.fold(lemma), [])
        return [w for w in found if w.pos == pos or (pos == "n" and w.pos == "name")] if pos else found


# ---------------------------------------------------------------- Hindi

def _stem(word: str) -> tuple[str, tuple[str, ...]]:
    """Translation tables often give the nominative: calaccitram -> calaccitra, neuter."""
    word = normalize(word)
    if len(word) > 4 and word.endswith("am"):
        return word[:-1], ("n",)
    if len(word) > 4 and word.endswith("aH"):
        return word[:-1], ("m",)
    return word, ()


def _said(box: Box) -> str:
    """The note that tells the meanings of the English word apart, when it says something."""
    said = re.sub(r"^slang: ", "", box.meaning)
    return "" if len(said) >= 90 or said == "Translations" or left_out.abusive(said, "en") else said


def hindi_from_boxes(boxes: Iterable[Box], index: Index) -> tuple[int, list[Word], dict[tuple[str, str], float]]:
    """In one translation box, the Hindi and the Sanskrit words translate the same meaning of an English word.

    Returns how many senses got Hindi, modern words that no other source has, and which English words
    are translated by which entry (for search).
    """
    given, new, links = 0, {}, {}
    for box in boxes:
        said, by = _said(box), box.english
        if left_out.abusive(box.english, "en"):
            if not said:
                continue
            by = said
        term = keys.english(by)
        hindi = ", ".join(dict.fromkeys(box.hindi[:3]))
        for word in box.sanskrit:
            lemma, gender = _stem(word)
            found = index.find(lemma, box.pos) or (index.find(lemma) if box.pos != "v" else [])
            if box.pos == "v" and not found:
                continue
            if not found:
                if len(lemma) < 3 or box.pos not in ("n", "adj", "ind", "name"):
                    continue
                word = new.get(lemma)
                if word is None:
                    word = new[lemma] = Word(lemma, box.pos)
                    word.add(Row(WIKTIONARY, box.english, lemma, box.pos, genders=gender))
                sense = RawSense(f"{by}: {said}" if said and said != by else by, hindi, "modern", src=WIKTIONARY,
                                 hi_by="source" if hindi else "", where=f"translations of “{by}”", terms=(by,))
                if len(word.senses) < 4:
                    word.senses.append(sense)
                continue
            word = next((w for w in found if any(term in gloss_terms(s.en) for s in w.senses)), found[0])
            links[term, word.id] = max(links.get((term, word.id), 0), 0.75 if box.order == 0 else 0.6)
            sense = next((s for s in word.senses if term in gloss_terms(s.en)), None)
            if sense and hindi and not sense.hi:
                sense.hi, sense.hi_by = hindi, "source"
                sense.where = f"{sense.where}; hi: Wiktionary, translations of “{by}”".strip("; ")
                given += 1
    return given, list(new.values()), links


def names(rows: Iterable[Row], index: Index, modern: list[Word]) -> list[Word]:
    """Names of our own list that no source has: mIrA, dillI. Where the word is there already, or is the feminine of an adjective
    (nUtanA), the learner should see what it means."""
    taken = {keys.fold(w.lemma) for w in modern}
    out: dict[str, Word] = {}
    for row in rows:
        fold = keys.fold(row.lemma)
        base = [w for w in index.find(f"{row.lemma[:-1]}a", "adj") if w.lemma == f"{row.lemma[:-1]}a"] if row.lemma[-1] in "AI" else []
        if fold in taken or any(w.pos != "v" for w in index.find(row.lemma)) or base:
            continue
        if (word := out.get(row.lemma)) is None:
            word = out[row.lemma] = Word(row.lemma, "name")
        word.add(row)
        word.senses += row.senses
    return list(out.values())


def hindi_same_word(words: Iterable[Word], hindi: dict[str, list[str]], deva) -> int:
    """Hindi uses thousands of Sanskrit words unchanged. Where Wiktionary gives the Hindi word the same meaning, it is the gloss."""
    given = 0
    for w in words:
        if w.pos == "v" or any(s.hi for s in w.senses[:1]):
            continue
        spelled = deva(w.lemma)
        meanings = hindi.get(spelled)
        if not meanings or left_out.abusive(spelled, "hi"):
            continue
        for s in w.senses[:3]:
            if not s.hi and set(meanings[:4]) & gloss_terms(s.en):
                s.hi, s.hi_by = spelled, "source"
                s.where = f"{s.where}; hi: Wiktionary, Hindi {spelled}".strip("; ")
                given += 1
                break
    return given


def place_hindi(words: Iterable[Word], hindi: dict[str, list[str]]) -> int:
    """The root list gives Hindi for a prefix verb as a whole. Each Hindi word goes to the sense that it translates;
    where none is found it only helps the search, because Hindi under the wrong meaning is worse than none."""
    english = {keys.hindi(word): set(found[:5]) for word, found in hindi.items()}
    placed = 0
    for w in words:
        if not w.hindi or w.own:
            continue
        chosen: dict[int, list[str]] = defaultdict(list)
        for piece in (p.strip() for text in w.hindi for p in re.split(r"[,;/]", text)):
            meant = english.get(keys.hindi(piece), set())
            at = next((k for k, s in enumerate(w.senses) if meant & (gloss_terms(s.en) | {keys.english(t) for t in s.terms})), None)
            if at is not None and not w.senses[at].hi:
                chosen[at].append(piece)
        for at, pieces in chosen.items():
            s = w.senses[at]
            s.hi, s.hi_by = ", ".join(dict.fromkeys(pieces)), "source"
            s.where = f"{s.where}; hi: ashtadhyayi.com".strip("; ")
            placed += 1
    return placed


# ---------------------------------------------------------------- synonyms

_OPENERS = {"aTa", "aTo", "At", "aDa", "u", "nu"}         # they open a sentence; that English says "now" and "then" for them misleads


def _main(w: Word) -> set[str]:
    """What a word means first of all. A verb or particle whose meaning needs a remark, "to sacrifice (an animal)", "now (opens a
    topic)", is nobody's synonym; with nouns such a remark only explains."""
    if not w.senses or w.pos == "ind" and w.lemma in _OPENERS or w.pos in ("v", "ind") and "(" in w.senses[0].en:
        return set()
    return gloss_terms(w.senses[0].en)


def synonyms(words: Iterable[Word], tagged: dict[str, list[Concept]], index: Index) -> dict[str, list[str]]:
    """Words that mean the same first of all, commonest first. Sharing one of many meanings is not enough: ganDarva is once "a horse"."""
    by_concept: dict[str, dict[str, int]] = defaultdict(dict)
    for ref, found in tagged.items():
        if (w := index.by_ref.get(ref)) is not None:
            for c in found:
                by_concept[c.id][w.id] = by_concept[c.id].get(w.id, 0) + c.count
    main = {i: _main(w) for i, w in index.by_id.items()}
    out: dict[str, list[str]] = {}
    for w in words:
        core, mine = w.core, main.get(w.id, set())
        chosen = [i for i in core.synonyms if i in index.by_id] if core else []
        concepts = [c for r in w.rows if r.src == "dcs" for c in tagged.get(r.ref, [])]
        concepts.sort(key=lambda c: -c.count)
        near = [i for c in concepts[:2] for i, n in sorted(by_concept[c.id].items(), key=lambda x: -x[1]) if n >= 3]
        near += [found[0].id for r in w.rows if r.src != "glosses" for s in r.synonyms if (found := index.find(s, w.pos))]
        chosen += [i for i in near if mine & main[i] and index.by_id[i].pos == w.pos]
        if listed := [i for i in dict.fromkeys(chosen) if i != w.id][:12]:
            out[w.id] = listed
    return out


# ---------------------------------------------------------------- one root, many words

def relatives(words: list[Word], index: Index) -> dict[str, list[str]]:
    """The verb of a root, its prefix verbs, and the nouns the grammar makes from them, when the dictionary has them."""
    grammar = Vyakarana()
    out: dict[str, list[str]] = defaultdict(list)
    families: dict[tuple[str, int], list[Word]] = defaultdict(list)
    for w in words:
        if w.verb and w.listing:
            families[w.listing.root, w.listing.gana].append(w)
    for w in words:
        if w.core:
            out[w.id] += [i for i in w.core.related if i in index.by_id]
    for family in families.values():
        family.sort(key=lambda w: (bool(w.verb.prefixes), bool(w.verb.derived), -index.count.get(w.id, 0)))
        base = [w.id for w in family if not w.verb.prefixes]
        others = [w.id for w in sorted(family, key=lambda w: (w.core is None, -index.count.get(w.id, 0))) if w.verb.prefixes]
        for w in family:
            out[w.id] += (base + others[:14]) if not w.verb.prefixes else (base + others[:5])
    for noun, verbs in _made_from(words, index, grammar).items():
        home = index.by_id[noun]
        near = [v for v in verbs if _share(v, home)] or sorted(verbs, key=lambda v: -index.count.get(v.id, 0))[:1]
        for verb in near[:3]:
            if verb.id not in out[noun]:
                out[noun].insert(0, verb.id)
            if len(out[verb.id]) < 30 and noun not in out[verb.id]:
                out[verb.id].append(noun)
    return {i: [r for r in dict.fromkeys(found) if r != i] for i, found in out.items() if found}


def _made_from(words: list[Word], index: Index, grammar: Vyakarana) -> dict[str, list[Word]]:
    """Noun -> verbs from which the grammar can make it: gati from gam. Roots that look alike make the same noun."""
    out: dict[str, list[Word]] = defaultdict(list)
    for w in words:
        if not w.verb or not w.listing or w.verb.derived or any(split_group(p) is None for p in w.verb.prefixes):
            continue
        dhatu = Dhatu.mula(w.listing.upadesha, GANA[w.listing.gana])
        if w.verb.prefixes:
            dhatu = dhatu.with_prefixes(list(w.verb.prefixes))
        for krt in _NOUNS:
            for p in grammar.derive(Pratipadika.krdanta(dhatu, krt))[:3]:
                noun = next((n for n in index.by_fold.get(keys.fold(p.text), []) if n.pos in ("n", "adj")), None)
                if noun is not None and w not in out[noun.id]:
                    out[noun.id].append(w)
    return out


def _share(verb: Word, noun: Word) -> bool:
    """'to give' and 'giving' mean the same thing; 'to protect' and 'giving' do not."""
    return bool(_ideas(verb) & _ideas(noun))


def _ideas(w: Word) -> set[str]:
    found = {t for s in w.senses[:8] for piece in gloss_terms(s.en) for t in piece.split() if len(t) > 3}
    return {v for t in found for v in keys.english_variants(t)} - _EMPTY


_EMPTY = {"with", "from", "into", "anything", "something", "someone", "being", "make", "making", "become", "take", "cause", "causing", "become", "acting"}


def parts(words: Iterable[Word], index: Index) -> dict[str, list[str]]:
    out = {}
    for w in words:
        members = next((r.parts for r in w.rows if r.src == "wiktionary" and r.parts and w.pos != "v"), ())
        found = [index.find(re.sub(r"M$", "m", m)) for m in members]
        if len(found) > 1 and all(found):
            out[w.id] = [f[0].id for f in found]
    return out
