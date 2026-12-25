"""Words that mean something else in Hindi, have another gender there, or make a verb with "do". Library: false friends."""

from __future__ import annotations

from collections.abc import Iterator

from .. import library
from ..contracts import Bi
from .finding import Change, Finding, Repair
from .morph import conjugate
from .say import bi, explained, with_words
from .words import S, W, is_modifier


def check(s: S) -> Iterator[Finding]:
    yield from _false_friends(s)
    yield from _doing(s)


def gender_note(w: W) -> tuple[Bi | None, tuple[str, ...]]:
    """Says it when Hindi leads astray in the gender of this word, and names the rule."""
    if w.top is None or w.pronoun:
        return None, ()
    friend = next((f for f in library.false_friends(w.top.lemma) if f.kind == "gender"), None)
    return (friend.say, ("gender.hindi", "gender.dictionary")) if friend else (None, ())


def _false_friends(s: S) -> Iterator[Finding]:
    """A question about the meaning. The program cannot know which sense was meant, so this is never a mistake."""
    for w in s.words:
        if not w.known or w.top.finite or w.top.members:
            continue
        friend = next((f for f in library.false_friends(w.top.lemma) if f.kind == "meaning"), None)
        if friend is None or w.top.lemma == "avakASa" and any(x.any(lambda r: r.krt == "tum") for x in s.words):   # vaktum avakASam: "room to speak"
            continue
        yield Finding(
            "hindi.false-friend", "check" if friend.warn == "always" else "suggestion", w.i,
            with_words("{w}: कौन-सा अर्थ?", "{w}: which meaning?", w=w.text),
            [with_words("{w} हिन्दी में भी है। क्या संस्कृत में भी वही अर्थ है?", "{w} is a Hindi word too. Does it mean the same in Sanskrit?", w=w.text)],
            friend.say, ("hindi.false-friend",), confidence=0.6 if friend.warn == "always" else 0.4, weight=20)


def _doing(s: S) -> Iterator[Finding]:
    """gamanaM karoti for gacCati. Good Sanskrit has it too, so it is advice about style."""
    for c in s.clauses:
        v = c.verb
        if v is None or not v.known or v.top.lemma != "kf" or v.top.voice != "active":
            continue
        noun = c.next(v, -1)
        if noun is None or not noun.known or 2 not in noun.cases:
            continue
        r = noun.first(lambda r: r.case == 2 and r.krt == "ana_noun" and r.verb is not None and not is_modifier(r))
        if r is None:
            continue
        verb = conjugate(r, person=v.top.person, number=v.top.number, lakara=v.top.lakara, voice="active", any_pada=True)
        if not verb:
            continue
        yield Finding(
            "hindi.karna", "suggestion", noun.i, bi("“करना” की जगह सीधी क्रिया", "A verb of its own instead of “do”"),
            [with_words("{n} {v} को एक ही शब्द में कैसे कहेंगे?", "How would you say {n} {v} in one word?", n=noun.text, v=v.text)],
            explained(with_words("{n} {v} गलत नहीं है, पर {f} छोटा और ज़ोरदार है।", "{n} {v} is not wrong, but {f} is shorter and stronger.", n=noun.text, v=v.text, f=verb[0]), "hindi.karna"), ("hindi.karna",),
            [Repair(with_words("{f} लिखिए", "Write {f}", f=verb[0]), (Change(noun.i, v.i, (verb[0],)),))], related=(v.i,), confidence=0.6, weight=30)
