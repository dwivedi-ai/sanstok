"""The verb and its subject: person, number, polite "you". Notes 07 section 1.

Each check first looks for the mistake and then for every excuse the notes allow: subjects joined by ca or vA, agreement with
the nearest noun, nouns in apposition, predicate nouns, a subject left out.
"""

from __future__ import annotations

from collections.abc import Iterator

from .finding import Change, Finding, Repair, one
from .government import needs_object, object_kind, two_objects
from .morph import conjugate, reform
from .say import NUMBER, PERSON, bi, explained, with_words
from .words import COPULAS, OPENING, RELATIVE, ROUND, Clause, R, S, W, agree, entry_count, phrase

_HERE_I_AM = frozenset({"etad", "idam", "adas", "yad", "kim"})   # eza gacCAmi "here I go", yo 'ham


def check(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        if c.verb is not None and c.verbs == 1:
            yield from _verb(s, c)


# ------------------------------------------------------------------ the verb and its subject

def _slots(v: W) -> set[tuple[int, int]]:
    return {(r.person, r.number) for r in v.rs if r.finite}


def _verb(s: S, c: Clause) -> Iterator[Finding]:
    v = c.verb
    assert v is not None and v.top is not None
    if v.presumed:
        for found in _verb_with_subject(s, c, v):
            found.level = "check"
            yield found
    elif v.known and not v.any(lambda r: r.nominal and r.score > 0.5 * v.top.score):
        yield from _verb_with_subject(s, c, v)


def _verb_with_subject(s: S, c: Clause, v: W) -> Iterator[Finding]:
    slots = _slots(v)
    strict = [w for w in c.strict if w.known]
    personal = [w for w in strict if w.personal]
    polite = [w for w in strict if w.polite]
    if any(w.lemma in RELATIVE for w in c) and not c.alone:
        return
    if len(personal) == 1 and not polite:
        yield from _with_pronoun(s, c, v, personal[0], slots)
    elif len(polite) == 1 and not personal:
        yield from _with_polite(s, c, v, polite[0], slots)
    elif not personal and not polite:
        if all(p != 3 for p, _ in slots):
            yield from _unsaid(s, c, v, strict, slots)
        elif all(p == 3 for p, _ in slots):
            yield from _with_noun(s, c, v, strict, {n for _, n in slots})


def _with_pronoun(s: S, c: Clause, v: W, p: W, slots: set[tuple[int, int]]) -> Iterator[Finding]:
    person = 1 if p.lemma == "asmad" else 2
    numbers = {r.number for r in p.rs if r.case == 1}
    if any((person, n) in slots for n in numbers):
        yield from _i_am_two(c, v, p, numbers)
        return
    if c.several:
        yield from _i_and_others(c, v, p, person, slots)
        return
    before = s.words[p.i - 1] if p.i else None
    if before is not None and before.any(lambda r: r.finite and r.person == person):   # priyAyase tvaM: it belongs there
        return
    others = [w for w in c.nominatives if w is not p and w.text != "kim" and any((3, r.number) in slots for r in w.rs if r.case == 1)]
    number = min(numbers)
    copula = v.top.entry in COPULAS
    if any(w.only(1) for w in others) and not copula:
        return
    good = conjugate(v.top, person=person, number=number)
    repairs = [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]]
    slot = next(iter(slots))
    if len(slots) == 1 and slot[0] != 3:                     # tvaM gacCAmi: perhaps the pronoun is the slip
        repairs += _change_pronoun(p, slot)
    what = with_words(
        f"{{p}} के साथ क्रिया का {PERSON[person].hi}, {NUMBER[number].hi} आता है, पर {{v}} वैसा रूप नहीं है।",
        f"{{p}} needs the {PERSON[person].en} of the verb, {NUMBER[number].en}, and {{v}} is not that form.", p=p.text, v=v.text)
    ids = ("1.4.105", "agree.verb-subject") if p.top.number == 1 or any(q == person for q, _ in slots) is False else ("agree.verb-subject", "1.4.22")
    yield Finding(
        "agree.person" if all(q != person for q, _ in slots) else "agree.number", "check" if others or not _begins(s, c) else "error", v.i,
        bi("क्रिया कर्ता से मेल नहीं खाती", "The verb does not match its subject"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text),
         with_words("वाक्य में काम कौन कर रहा है? {p}। उसके साथ क्रिया का अंत कैसा होता है?", "Who is doing it? {p}. Which verb ending goes with that?", p=p.text)],
        explained(what, "agree.verb-subject"), ids, repairs, related=(p.i,), confidence=0.6 if others else 0.97, weight=70)


def _i_am_two(c: Clause, v: W, p: W, numbers: set[int]) -> Iterator[Finding]:
    """ahaM leKakO asmi: "I am two writers". tvaM me prARAH asi is right, for prARa is always plural."""
    if v.top.entry != "as.v2" or numbers != {1} or c.several or c.nonfinite:
        return
    for w in c:
        many = {r.number for r in w.rs if r.case == 1}
        if w.noun and w.animate and w.cases <= {1, 2, 8} and many and 1 not in many and w.lemma not in _ALWAYS_PLURAL:
            good = reform(w.text, w.first(lambda r: r.case == 1), number=1)
            yield Finding(
                "agree.predicate-noun", "check", w.i, with_words("{p} एक है, {w} नहीं", "{p} is one, {w} is not", p=p.text, w=w.text),
                [with_words("{p} और {w} को साथ पढ़िए। कितने लोगों की बात है?", "Read {p} and {w} together. How many people is this about?", p=p.text, w=w.text)],
                explained(bi("यहाँ एक ही व्यक्ति के बारे में बताया जा रहा है, इसलिए यह संज्ञा भी एकवचन में आती है।", "This tells who one person is, so the noun is singular too."), "agree.pred-noun"),
                ("agree.pred-noun",), [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f), (one(w, f),)) for f in good[:1]], related=(p.i,), confidence=0.85, weight=58)


_ALWAYS_PLURAL = frozenset({"prARa", "asu", "dAra", "ap"})


def _i_and_others(c: Clause, v: W, p: W, person: int, slots: set[tuple[int, int]]) -> Iterator[Finding]:
    """ahaM ca devadattaH ca pacataH: with "I" among the doers the verb is "we", with "you" it is "you"."""
    others = [w for w in c.strict if w is not p and w.known and (w.noun or w.personal)]
    if not c.has("ca") or not others or any(q != 3 or n == 1 for q, n in slots):
        return
    person = min([person, *({"asmad": 1, "yuzmad": 2}.get(w.lemma, 3) for w in others)])
    number = next(iter(slots))[1]
    good = conjugate(v.top, person=person, number=number)
    yield Finding(
        "agree.person", "check", v.i, bi("“मैं और वह”: क्रिया किसकी?", "“He and I”: whose verb?"),
        [with_words("{p} भी करने वालों में है।", "{p} is among the doers.", p=p.text), bi("हिन्दी में भी “मैं और वह जाते हैं” नहीं, “हम जाते हैं” का भाव है।", "“He and I” is “we”.")],
        explained(bi("", ""), "agree.and"), ("agree.and",), [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=(p.i, others[0].i), confidence=0.85, weight=66)


def _begins(s: S, c: Clause) -> bool:
    """We know where this clause begins: with the sentence, after a mark, or with a linking word."""
    first = c.words[0]
    return first.i == 0 or s.words[first.i - 1].breaks or first.text in OPENING


def _change_pronoun(p: W, slot: tuple[int, int]) -> list[Repair]:
    lemma = {1: "asmad", 2: "yuzmad"}.get(slot[0])
    text = {("asmad", 1): "aham", ("asmad", 2): "AvAm", ("asmad", 3): "vayam", ("yuzmad", 1): "tvam", ("yuzmad", 2): "yuvAm", ("yuzmad", 3): "yUyam"}.get((lemma, slot[1]))
    if not text or text == p.text:
        return []
    return [Repair(with_words("या {p} की जगह {f} लिखिए", "Or write {f} for {p}", p=p.text, f=text), (one(p, text),))]


def _with_polite(s: S, c: Clause, v: W, p: W, slots: set[tuple[int, int]]) -> Iterator[Finding]:
    numbers = {r.number for r in p.rs if r.case == 1 and r.lemma in ("Bavat", "atraBavat", "tatraBavat")}
    if any((3, n) in slots for n in numbers) or c.several or not numbers or any(w.lemma == "kim" and w.i < p.i and w.i > v.i for w in c):
        return                                               # AKyAhi me: ko BavAn? a question of its own
    if v.top.voice != "active" or any(q == 3 for q, _ in slots) and any((3, r.number) in slots for w in c.nominatives if w is not p for r in w.rs if r.case == 1):
        return
    if c.at(v) < c.at(p) and any(w.modifier and w.i > v.i and w.only(1) and agree(w, p) for w in c):
        return                                               # tat gfhARa, mataH BavAn: "take it; you are honoured"
    number = min(numbers)
    good = conjugate(v.top, person=3, number=number)
    you = {1: "tvam", 2: "yuvAm", 3: "yUyam"}
    repairs = [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]]
    fits = [n for q, n in slots if q == 2]
    if fits:
        repairs.append(Repair(with_words("या “तुम” कहिए: {p} की जगह {f}", "Or say plain “you”: {f} for {p}", p=p.text, f=you[fits[0]]), (one(p, you[fits[0]]),)))
    yield Finding(
        "agree.bhavat", "error" if all(q != 1 for q, _ in slots) else "check", v.i,
        bi("“आप” के साथ क्रिया “वह” वाली", "Polite “you” takes the “he” form of the verb"),
        [with_words("{p} और {v} को साथ-साथ देखिए।", "Look at {p} and {v} together.", p=p.text, v=v.text),
         bi("हिन्दी में “आप जाते हैं” में क्रिया “वे जाते हैं” जैसी है, “तुम जाते हो” जैसी नहीं।", "Think of “your honour goes”, not “you go”.")],
        explained(with_words("{p} का अर्थ “आप” है, पर {v} “तुम” या “मैं” वाला रूप है।", "{p} means “you”, but {v} is the form for plain “you” or “I”.", p=p.text, v=v.text), "agree.bhavat"),
        ("agree.bhavat", "1.4.108"), repairs, related=(p.i,), confidence=0.97, weight=80)


def _unsaid(s: S, c: Clause, v: W, strict: list[W], slots: set[tuple[int, int]]) -> Iterator[Finding]:
    """naraH gacCAmi. It can mean "I, a man, go", or the noun can be a short sentence of its own, so this is a question."""
    named = [w for w in strict if not w.modifier and w.lemma not in _HERE_I_AM | {"sarva", "uBa", "viSva"} and (w.noun or w.pronoun or w.lemma == "gItA")]
    if not named and object_kind(v.top) == "no":             # dvO sEnikO calAvaH: nothing there to act on
        named = [w for w in c.nominatives if w.noun and w.animate and w.cases <= {1, 2} and w.i < v.i][:1]
    if not named or named[0].animate is False and len(s.words) > 2 or c.several or v.top.entry in COPULAS or any(w.lemma in _HERE_I_AM for w in c if w.is_nominal):
        return
    w = named[0]
    person = next(iter(slots))[0]
    numbers = {n for _, n in slots}
    theirs = {r.number for r in w.rs if r.case == 1}
    fits = bool(numbers & theirs)
    if any(x.modifier and x.only(1) and not agree(x, w) for x in c):
        return
    mine = "मैं" if person == 1 else "तुम"
    good = conjugate(v.top, person=3, number=min(theirs))
    repairs = [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]]
    called = reform(w.text, w.top, case=8) if person == 2 and w.top.nominal else []
    if called:
        repairs.append(Repair(with_words("या उसे पुकारिए: {f}", "Or call him: {f}", f=called[0]), (one(w, called[0]),)))
    yield Finding(
        "agree.person", "check", v.i, bi("क्रिया कर्ता से मेल नहीं खाती", "The verb does not match its subject"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text),
         with_words("काम करने वाला {w} है। क्या क्रिया भी उसी की बात कर रही है?", "The doer is {w}. Is the verb speaking about the same person?", w=w.text)],
        explained(with_words(
            f"{{v}} का अर्थ है “{mine} …”, पर कर्ता {{w}} है, जिसके साथ “वह/वे” वाला रूप आता है।" + (f" यह तभी ठीक है जब कहना हो “{mine}, जो {{w}} हूँ”।".replace("हूँ", "हूँ" if person == 1 else "हो") if fits else ""),
            f"{{v}} speaks of {'me' if person == 1 else 'you'}, but the subject is {{w}}, which needs the “he/they” form." + (f" It is right only if you mean “{'I' if person == 1 else 'you'}, who {'am' if person == 1 else 'are'} {{w}}”." if fits else ""),
            v=v.text, w=w.text), "agree.verb-subject"),
        ("agree.verb-subject", "1.4.108"), repairs, related=(w.i,), confidence=0.8 if fits else 0.95, weight=60)


def _with_noun(s: S, c: Clause, v: W, strict: list[W], wanted: set[int]) -> Iterator[Finding]:
    can = c.nominatives
    passive = v.top.voice == "passive"
    subjects = [w for w in strict if w.lemma != "kim" or not c.several]
    if not subjects and passive and _takes_object(v.top):    # the object of a passive is its subject: patrARi liKyate
        subjects = [w for w in can if w.known and w.noun and w.cases <= {1, 2, 8}]
    if not subjects:
        yield from _maybe_subject(s, c, v, wanted)
        return
    fitting = [w for w in can if any(r.case == 1 and r.number in wanted for r in w.rs)]
    if fitting and all(w.lemma in ROUND for w in fitting) and any(all(r.number == 3 for r in w.rs) for w in subjects) and wanted == {1}:
        yield from _hundred(v, fitting[0], next(w for w in subjects if all(r.number == 3 for r in w.rs)))
        return
    if fitting:
        if v.top.entry == "as.v2" and not passive:
            yield from _predicate_noun(s, c, v, subjects, wanted)
        else:
            yield from _thing_as_subject(s, c, v, subjects, fitting, wanted)
        return
    if not c.alone and not s.simple and c.at(v) != len(c) - 1:
        return
    subject = max(subjects, key=lambda w: (not w.modifier, w.i))
    numbers = {r.number for r in subject.rs if r.case == 1}
    neuter = not passive and object_kind(v.top) != "no" and all(r.gender == "n" for r in subject.rs if r.case == 1)     # then it is an accusative too
    if len(numbers) != 1 or neuter and c.at(subject) > c.at(v) and any(w.lemma == "kim" and v.i < w.i < subject.i for w in c):
        return                                               # mantrayetAm; kim adButataram? a question of its own
    number = numbers.pop()
    if c.several:
        together = min(3, sum(min(r.number for r in w.rs if r.case == 1) for w in subjects if not w.modifier))
        if together in wanted or 3 in wanted or len(subjects) > 1 and 2 in wanted:   # one may only describe another
            return
        if len([w for w in subjects if not w.modifier]) > 1:
            number = together
    elif len([w for w in subjects if not w.modifier]) > 1 and max(wanted) > 1:
        return                                               # rAmaH lakzmaRaH gacCataH, without "and"
    good = conjugate(v.top, person=3, number=number)
    repairs = [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]]
    repairs += _renumber(c, subject, next(iter(wanted)))
    yield Finding(
        "agree.number", "check" if subject.lemma in RELATIVE or neuter or not _begins(s, c) or c.has("saha") else "error", v.i, bi("क्रिया का वचन कर्ता से अलग है", "The verb and its subject differ in number"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text),
         with_words("{w}: एक है, दो हैं या बहुत? क्रिया भी उतनों की ही होनी चाहिए।", "{w}: one, two or many? The verb must count the same.", w=subject.text)],
        explained(with_words(
            f"{{w}} {NUMBER[number].hi} है, पर {{v}} {NUMBER[next(iter(wanted))].hi} का रूप है।",
            f"{{w}} is {NUMBER[number].en}, but {{v}} is {NUMBER[next(iter(wanted))].en}.", w=subject.text, v=v.text), "agree.verb-subject"),
        ("agree.verb-subject", "1.4.22", *(("voice.passive",) if passive else ())), repairs, related=(subject.i,), confidence=0.95, weight=65)


def _maybe_subject(s: S, c: Clause, v: W, wanted: set[int]) -> Iterator[Finding]:
    """bAlakO gacCati: the noun can also be the object, "he goes to the two boys". With a verb that has no object it cannot."""
    if v.top.voice != "active" or c.several or not v.top.person == 3 or not s.simple and not c.alone and c.at(v) != len(c) - 1:
        return
    can = [w for w in c.nominatives if w.known and (w.noun or w.pronoun) and (w.cases <= {1, 2} or w.animate and w.best_case in (1, 2) and w.cases <= {1, 2, 7, 8}) and w.lemma != "kim"]
    can = [w for w in can if not any(x is not None and x.text in ("vinA", "prati", "anu") for x in (c.next(w), c.next(w, -1)))]   # aBayaM vinA
    can = [w for w in can if not (w.pronoun and any(x.noun and agree(w, x) for x in can))]   # etAni vastrARi: one thing
    who = next((w for w in can if w.animate and w.i < v.i and not {r.number for r in w.rs if r.case in (1, 2)} & wanted), None)
    if who is None and len(can) > 1 and not any({r.number for r in w.rs if r.case in (1, 2)} & wanted for w in can):   # sOndaryaM manaH modayanti
        who = can[0] if can[0].i < v.i and can[0].noun and not any(w.pronoun for w in can) else None
    if who is not None and _objects_there(c, v, who):
        yield _doer_number(v, who, wanted)
        return
    hundred = next((w for w in c.nominatives if w.top.lemma in ROUND), None)
    if hundred is not None and len(can) == 1 and wanted == {1} and v.top.entry in COPULAS and all(r.number == 3 for r in can[0].rs if r.case in (1, 2)):
        yield from _hundred(v, hundred, can[0])
        return
    if any(not x.only(7) or x.i > can[0].i for x in c.nonfinite if can) or len(can) != 1 or can[0].i > v.i or any(w.any(lambda r: r.nominal and r.case == 1) for w in c if w not in (can[0], v) and not (w.modifier or w.pronoun) or not agree(w, can[0]) and w not in (can[0], v) and 1 in w.cases):
        return
    w = can[0]
    numbers = {r.number for r in w.rs if r.case in (1, 2)}
    if len(numbers) != 1 or numbers & wanted:
        return
    number = numbers.pop()
    best = max(r.score for r in w.rs)
    intransitive = all(object_kind(r) == "no" for r in v.rs if r.finite) or all(r.case != 2 or r.score < 0.15 * best and entry_count(r.entry) < 20 for r in w.rs)
    if not intransitive and w.mainly(2) and (number != 2 or c.at(w) != 0) and not _only_doer_named(s, c, v, w):
        return
    good = conjugate(v.top, person=_person(w), number=number)
    yield Finding(
        "agree.number", "error" if intransitive and w.noun and s.simple else "check", v.i, bi("क्रिया का वचन कर्ता से अलग है", "The verb and its subject differ in number"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text),
         with_words("{w}: एक है, दो हैं या बहुत?", "{w}: one, two or many?", w=w.text)],
        explained(with_words(
            f"{{w}} {NUMBER[number].hi} है, पर {{v}} {NUMBER[next(iter(wanted))].hi} का रूप है।" + ("" if intransitive else " वाक्य तभी ठीक है जब {w} वह हो जिस पर काम हो रहा है, और करने वाला कोई और।"),
            f"{{w}} is {NUMBER[number].en}, but {{v}} is {NUMBER[next(iter(wanted))].en}." + ("" if intransitive else " As written it is right only if {w} is what is acted on and someone else is the doer."), w=w.text, v=v.text), "agree.verb-subject"),
        ("agree.verb-subject", "agree.dual" if number == 2 else "1.4.22"), [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=(w.i,), confidence=0.92 if intransitive else 0.7, weight=64)


def _only_doer_named(s: S, c: Clause, v: W, w: W) -> bool:
    """bAlikAH gAyati: nobody else is named who could be singing, here or in the sentence before."""
    if not w.animate or not w.noun or any(1 in x.cases for x in c if x is not w and x is not v and not agree(x, w)):
        return False
    before = s.context.words if s.context else ()
    return not (object_kind(v.top) != "no" and any(x.only(1) and any(r.number == 1 for r in x.rs) for x in before))


def _objects_there(c: Clause, v: W, who: W) -> bool:
    """Each verb of the clause has a thing to act on, so `who` is the doer: CAtrAH vAkyAni liKati."""
    takers = [r for r in [v.top, *(w.top for w in c.nonfinite)] if (needs_object(r) if r is v.top else object_kind(r) != "no")]
    things = [w for w in c if w is not who and w.known and (w.substantive or w.pronoun) and 2 in w.cases and w.animate is not True]
    return bool(takers) and len(things) >= len(takers) and not (c.verb is not None and two_objects(v.top))


def _person(w: W) -> int:
    return {"asmad": 1, "yuzmad": 2}.get(w.lemma, 3)


def _doer_number(v: W, who: W, wanted: set[int]) -> Finding:
    number = next(r.number for r in who.rs if r.case in (1, 2))
    good = conjugate(v.top, person=_person(who), number=number)
    return Finding(
        "agree.number", "check", v.i, bi("क्रिया का वचन कर्ता से अलग है", "The verb and its subject differ in number"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text), with_words("काम {w} कर रहा है या उस पर हो रहा है? वे कितने हैं?", "Is {w} the doer? How many are they?", w=who.text)],
        explained(with_words(f"{{w}} {NUMBER[number].hi} है, पर {{v}} {NUMBER[next(iter(wanted))].hi} का रूप है। वाक्य तभी ठीक है जब करने वाला कोई और हो, जिसका नाम नहीं लिया गया।",
                             f"{{w}} is {NUMBER[number].en}, but {{v}} is {NUMBER[next(iter(wanted))].en}. As written it is right only if someone else, not named, is the doer.", w=who.text, v=v.text), "agree.verb-subject"),
        ("agree.verb-subject", "1.4.22"), [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=(who.i,), confidence=0.85, weight=64)


def _thing_as_subject(s: S, c: Clause, v: W, subjects: list[W], fitting: list[W], wanted: set[int]) -> Iterator[Finding]:
    """bAlakAH pustakaM paWati: by its ending only the book could be the reader."""
    who = [w for w in subjects if w.noun and w.animate]
    if len(who) != 1 or c.several or not s.simple or v.top.voice != "active" or object_kind(v.top) != "yes" or two_objects(v.top):
        return
    if any(w.animate or not w.noun or not {1, 2} <= w.cases for w in fitting) or any({r.number for r in w.rs if r.case == 1} & wanted for w in who):
        return
    found = _doer_number(v, who[0], wanted)
    if who[0].i < v.i and _begins(s, c) and not c.nonfinite and not c.has("saha"):   # else it may be an address: "he reads, boys"
        found.level, found.confidence, found.weight = "error", 0.93, 65
        number = next(r.number for r in who[0].rs if r.case == 1)
        found.explain = explained(with_words(
            f"{{w}} {NUMBER[number].hi} है, पर {{v}} {NUMBER[next(iter(wanted))].hi} का रूप है।", f"{{w}} is {NUMBER[number].en}, but {{v}} is {NUMBER[next(iter(wanted))].en}.", w=who[0].text, v=v.text), "agree.verb-subject")
        found.repairs += _renumber(c, who[0], next(iter(wanted)))
    yield found


def _hundred(v: W, number: W, noun: W) -> Iterator[Finding]:
    """SataM CAtrAH asti: the verb counts the students, not the word "hundred"."""
    good = conjugate(v.top, person=3, number=3)
    yield Finding(
        "agree.number", "check", v.i, bi("क्रिया का वचन कर्ता से अलग है", "The verb and its subject differ in number"),
        [with_words("{v} को फिर देखिए।", "Look at {v} again.", v=v.text), with_words("वाक्य {n} के बारे में है। वे एक हैं या बहुत?", "The sentence is about {n}. One or many?", n=noun.text)],
        explained(with_words("{a} एकवचन दिखता है, पर {n} बहुवचन है, और क्रिया उसी से मेल खाती है।", "{a} looks singular, but {n} is plural, and the verb goes with it.", a=number.text, n=noun.text), "num.agree"), ("num.agree", "agree.verb-subject"),
        [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]], related=(noun.i, number.i), confidence=0.85, weight=64)


def _takes_object(r: R) -> bool:
    return object_kind(r) == "yes"


def _renumber(c: Clause, w: W, number: int) -> list[Repair]:
    """The noun, with what describes it, in the number of the verb."""
    if w.top is None or not w.noun:
        return []
    changes = []
    for x in phrase(c, w):
        r = x.first(lambda r: r.case == 1)
        found = reform(x.text, r, number=number) if r else []
        if not found:
            return []
        changes.append(one(x, found[0]))
    new = changes[-1].forms[0]
    return [Repair(with_words("या {w} को {f} कर दीजिए", "Or change {w} to {f}", w=w.text, f=new), tuple(changes))]


def _predicate_noun(s: S, c: Clause, v: W, subjects: list[W], wanted: set[int]) -> Iterator[Finding]:
    """guRAH sTAnam asti: the verb follows the subject, not the noun that says what it is."""
    plural = [w for w in subjects if w.known and w.noun and all(r.number == 3 for r in w.rs if r.case == 1)]
    if len(plural) != 1 or wanted != {1} or c.joined or not s.simple:
        return
    singular = [w for w in c.nominatives if w not in plural and w.any(lambda r: r.case == 1 and r.number == 1)]
    if not singular or c.at(singular[0]) < c.at(plural[0]) or any(w.modifier or w.pronoun for w in singular):
        return
    w = plural[0]
    good = conjugate(v.top, person=3, number=3)
    yield Finding(
        "agree.predicate-noun", "check", v.i, bi("क्रिया किसके साथ मेल खाए?", "Which noun should the verb match?"),
        [with_words("{w} और {v} को साथ पढ़िए।", "Read {w} and {v} together.", w=w.text, v=v.text)],
        explained(with_words("वाक्य {w} के बारे में है, और वह बहुवचन है।", "The sentence is about {w}, which is plural.", w=w.text), "agree.pred-noun"),
        ("agree.pred-noun",), [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=(w.i, singular[0].i), confidence=0.7, weight=45)
