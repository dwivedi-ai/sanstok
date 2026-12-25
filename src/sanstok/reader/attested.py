"""Does one of our analyses say the same as an analysis of the corpus (DCS)?"""

from __future__ import annotations

from functools import lru_cache

from .. import corpus
from ..contracts import Analysis, Features, VerbSpec
from ..corpus.spelling import key


@lru_cache(maxsize=20_000)
def _key(word: str, pos: str | None) -> str:
    return key(word, pos)


@lru_cache(maxsize=5_000)
def _verb_ids(verb: str) -> frozenset[int]:
    return frozenset(v.id for v in corpus.verb_lemmas(VerbSpec.model_validate_json(verb)))


def same_word(a: Analysis, form: str, lemma: str, lemma_id: int, f: Features) -> bool:
    """The same dictionary word. A participle that one side files as an adjective of its own counts as the same."""
    if _key(a.lemma.slp1, f.pos) == _key(lemma, f.pos):
        return True
    if f.pos == a.features.pos == "ind" and not f.krt and a.lemma.slp1 == form:       # DCS files vfTA under vfTak
        return True
    if a.verb is not None:
        if f.pos == "v":
            verb = a.verb if a.verb.derived == a.features.derived else a.verb.model_copy(update={"derived": a.features.derived})
            return lemma_id in _verb_ids(verb.model_dump_json())
        return bool(a.features.krt) and _begins(form, _key(lemma, "n"))
    return f.pos == "v" and f.krt is not None and a.features.case is not None and _begins(form, _key(a.lemma.slp1, "n"))


def _begins(form: str, stem: str) -> bool:
    return len(stem) > 2 and _key(form, None).startswith(stem[:-1])


def same_form(a: Features, f: Features) -> bool:
    """The same case, number, gender, person, tense, voice and participle, as far as the corpus marks them."""
    if a.lakara or f.lakara:
        return (a.lakara, a.person, a.number) == (f.lakara, f.person, f.number) and _same_voice(a, f)
    if a.case or f.case:
        krt = a.krt is None or f.krt is None or a.krt == f.krt
        return krt and (a.case, a.number) == (f.case, f.number) and (f.gender in (a.gender, None) or a.gender is None)
    return a.krt == f.krt


def _same_voice(a: Features, f: Features) -> bool:
    return f.voice in (a.voice, None) or (a.voice, f.voice) == ("impersonal", "passive")
