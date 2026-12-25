"""Adjective, participle, number word and pronoun with their noun. Notes 07 section 1.

As in agreement.py, the mistake is looked for first and then every excuse the notes allow: two nouns side by side, a neuter that
is a noun or an adverb, a describing word that stands for its noun.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace

from .finding import Change, Finding, Repair, one
from .government import needs_object, not_an_object, object_kind, root, two_objects
from .hindi import gender_note
from .morph import conjugate, decline, reform
from .say import CASE_SHORT, GENDER, NUMBER, bi, explained, with_words
from .words import COPULAS, GERUNDIVE, MODIFIER_KRT, PASSIVE_KRT, PREDICATE, RELATIVE, ROUND, Clause, R, S, W, agree, bare_stem, entry_count, every_reading, is_modifier

_QUANTITY = frozenset({"bahu", "sarva", "aneka", "anya", "dvi", "tri", "catur", "alpa", "katipaya", "nAnAviDa"})   # never "makes him many"
_REPORTED = frozenset({"vad", "vac", "brU", "kaT", "BAz", "Sru", "pracC", "gad", "ah", "jYA", "cint"})
# "nagaraM gatAH", "SataM daRqyaH": somebody not named has gone, or is to pay; the neuter is an accusative (3.4.72, 1.4.51).
# patraM prAptaH alone is asked about: "the letter has come" is likelier there than "he has got the letter".
_REACHING = frozenset("gam yA i car cal vraj kram viS ruh Ap Sri sTA As vas laNG tF".split())
_ASKING = frozenset("yAc daRq pracC brU vac vad SAs nI hf vah".split())
_DOUBT = frozenset({"saMSaya", "sandeha", "saMdeha"})      # na saMSayaH, "no doubt", stands outside the sentence
_COUNTS = {"eka": 1, "dvi": 2, "uBa": 2, "tri": 3, "catur": 3, "bahu": 3}


def check(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        yield from _nominal(s, c)
        yield from _he_is(c)
        yield from _beautifully(c)
        yield from _counted(s, c)
        yield from _pointing(c)
        yield from _twenty(c)
        yield from _they(c)
        yield from _outside_the_compound(c)
        yield from _mother_or_father(s, c)


# ------------------------------------------------------------------ adjectives and participles

def _describe(cell: tuple[str, int, int]) -> tuple[str, str]:
    g, case, n = cell
    return (" ".join(x for x in (GENDER[g].hi, CASE_SHORT[case].hi, NUMBER[n].hi) if x), " ".join(x for x in (GENDER[g].en, CASE_SHORT[case].en, NUMBER[n].en) if x))


def _nominal(s: S, c: Clause) -> Iterator[Finding]:
    for a in c:
        if not a.known or not a.modifier or a.polite or a.lemma == "Bavat" or a.any(lambda r: not r.nominal and r.score > 0.2):
            continue
        yield from _modifier(s, c, a)


def _modifier(s: S, c: Clause, a: W) -> Iterator[Finding]:
    if c.listed or c.verbs > 1 or a.top.members and a.top.krt in ("at", "ana") and a.text[0] == "a":
        return
    heads = [w for w in c if w is not a and w.is_nominal and not (w.modifier and not w.pronoun) and not (w.lemma in _DOUBT and c.has("na")) and not _likened(c, w, a)]
    if any(agree(a, w) for w in heads):
        if not any(agree(a, _as_noun(w)) for w in heads if not _hardly(a, w)):   # liKitA with leKaH: only as a rare "writer"
            for found in _describes(s, c, a, heads):
                found.level = "check"
                yield found
        return
    yield from _describes(s, c, a, heads)


def _he_is(c: Clause) -> Iterator[Finding]:
    """pitA vfdDA asti, putrI caturaH asti: what is said of a man or a woman, in the other gender. With "is" nothing is an object."""
    if c.listed or c.verbs > 1 or c.verb is not None and c.verb.top.entry not in COPULAS or c.has("iva", "iti", "yaTA", "nAma", "na"):
        return
    people = [w for w in c if w.known and w.noun and w.animate and w.best_case == 1 and w.lemma not in _OF_EITHER_SEX]
    if len(people) != 1:
        return
    n = people[0]
    own = [r for r in n.rs if r.case == 1 and r.pos in ("n", "name") and not r.krt and r.score > 0.1 * n.top.score]
    sexes, numbers = {r.gender for r in own}, {r.number for r in own}
    if len(sexes) != 1 or not sexes <= {"m", "f"} or len(numbers) != 1:
        return
    (number,) = numbers
    for a in c:
        here = [r for r in every_reading(a).rs if r.case == 1 and r.number == number]
        qualities = [r for r in here if (r.pos == "adj" and not r.krt or r.krt == "ta")]
        if a is n or not a.known or a.pronoun or not qualities or a.any(lambda r: r.pos == "ind" and r.score > 0.05) or any(r.gender not in ("m", "f") or r.gender in sexes for r in here):
            continue
        noun = max((r.score for r in here if r.pos == "n" and not r.krt), default=0)
        if noun > 1.5 * max(r.score for r in qualities) or any(w not in (a, n) and w.best_case == 1 and agree(a, w) for w in c) or c.verb is None and c.at(a) < c.at(n):
            continue
        mine, (sex,) = qualities[0], sexes
        good = reform(a.text, mine, gender=sex, number=number)
        if not good:
            continue
        kind = "agree.participle" if any(r.krt for r in qualities) else "agree.adj-noun"
        note, rule = gender_note(n)
        yield Finding(
            kind, "check", a.i, bi("विशेषण अपनी संज्ञा से मेल नहीं खाता", "The describing word does not match its noun"),
            [with_words("{a} को फिर देखिए।", "Look at {a} again.", a=a.text), with_words("{a} {n} के बारे में है। {n} का लिंग क्या है?", "{a} speaks of {n}. What is the gender of {n}?", a=a.text, n=n.text)],
            explained(_plus(with_words(f"{{n}} {GENDER[sex].hi} है, पर {{a}} {GENDER[mine.gender].hi} है।", f"{{n}} is {GENDER[sex].en}, but {{a}} is {GENDER[mine.gender].en}.", n=n.text, a=a.text), note), kind),
            (kind, *rule), [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=good[0]), (one(a, good[0]),))], related=(n.i,), confidence=0.88, weight=54)


# Neuters that go with a verb rather than with a noun: "sweetly, slowly, loudly".
_MANNER = frozenset({"maDura", "manda", "ucca", "nIca", "sADu", "BfSa", "gAQa", "dfQa", "satya", "priya", "hita", "nitya", "SIGra", "cira", "spazwa", "prakAma", "aDika", "alpa", "bahu", "praTama", "eka", "sarva", "kevala"})


def _beautifully(c: Clause) -> Iterator[Finding]:
    """sundaraM bAlikA hasati: "beautifully the girl laughs", or, as is likelier from a beginner, "the beautiful girl"."""
    v = c.verb
    if v is None or v.top.voice != "active" or needs_object(v.top) or c.nonfinite or c.listed or not v.known:
        return
    for a in c:
        n = c.next(a)
        if n is None or not a.known or not a.modifier or a.breaks or a.pronoun or a.lemma in _MANNER or not n.noun or not n.only(1):
            continue
        x = a.first(lambda r: r.cell == ("n", 1, 1) and r.pos == "adj" and not r.krt)
        y = n.first(lambda r: r.case == 1)
        if x is None or y.gender == "n" or a.any(lambda r: r.pos == "ind") or agree(a, every_reading(n)):
            continue
        good = reform(a.text, x, gender=y.gender, number=y.number)
        if good:
            yield Finding(
                "agree.adj-noun", "check", a.i, with_words("{a} किसके बारे में है: {n} या {v}?", "Does {a} speak of {n} or of {v}?", a=a.text, n=n.text, v=v.text),
                [with_words("{a} {n} को साथ पढ़िए।", "Read {a} and {n} together.", a=a.text, n=n.text), with_words("यदि {a} {n} का गुण है, तो दोनों का लिंग एक होना चाहिए।", "If {a} describes {n}, both must have the same gender.", a=a.text, n=n.text)],
                explained(with_words("{a} का यह रूप क्रिया के बारे में बताता है: “कैसे”। यदि यही कहना था तो इसे रहने दीजिए। {n} के बारे में कहना था तो {f} लिखिए।",
                                     "This form of {a} tells how something is done. If you meant that, leave it. To describe {n}, write {f}.", a=a.text, n=n.text, f=good[0]), "agree.adj-noun"),
                ("agree.adj-noun",), [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=good[0]), (one(a, good[0]),))], related=(n.i,), confidence=0.75, weight=50)


def _likened(c: Clause, w: W, a: W) -> bool:
    """tasyAH vARI maDu iva maDurA: madhu is what the voice is like, not what is sweet."""
    after = c.next(w)
    return after is not None and after.text == "iva" and a.i > after.i and any(x.noun and x.only(1) and x.i < w.i for x in c)


def _points_at_noun(c: Clause, w: W) -> bool:
    """yat Palam: "which fruit", so the fruit is what is spoken of."""
    n = c.next(w)
    return n is not None and n.known and n.noun and agree(w, n)


def _as_noun(w: W) -> W:
    """guruH is "teacher" beside pfzwA, though a heavy woman is guruH too."""
    nouns = tuple(r for r in w.rs if r.pos in ("n", "name") and not r.krt)
    return replace(w, rs=nouns) if w.noun and nouns else w


def _hardly(a: W, w: W) -> bool:
    """They agree only by a reading of `a` that nobody would think of."""
    best = max(r.score for r in a.rs)
    fits = {x[1:] for x in w.cells()}
    return all(r.score < 0.1 * best and not is_modifier(r) and entry_count(r.entry) < 5 for r in a.rs if r.nominal and (r.case, r.number) in fits and any(
        (not g or not r.gender or g == r.gender) and (case, n) == (r.case, r.number) for g, case, n in w.cells()))


def _describes(s: S, c: Clause, a: W, heads: list[W]) -> Iterator[Finding]:
    if any(not w.known for w in c) or any(w.top.lemma in RELATIVE and not _points_at_noun(c, w) for w in heads):
        return
    v = c.verb
    following = c.next(a)
    if following is not None and following.known and following.rather_noun and not following.any(lambda r: r.finite):
        found = _before_its_noun(s, c, a, following)
        if found:
            if not following.noun or v is None and a.only(1) and 7 in every_reading(following).cases:
                found.level = "check"
            yield found
            return
    if any(agree(a, w) for w in c if w is not a and w.modifier):   # both may describe a noun that is left out
        return
    if not a.only(1) and not _names_a_state(c, a):
        yield from _absolute(c, a)
        return
    if v is not None and v.any(lambda r: r.finite and r.person != 3):   # the subject may be left out
        return
    linking = v is None or v.top.entry in COPULAS
    subjects = [w for w in heads if w.mainly(1) and (w.only(1) or linking and w.best_case in (1, 2, 8)) and not w.indeclinable]
    nouns = [w for w in subjects if w.only(1)] or ([] if _takes_objects(c) else subjects)
    if not nouns:
        return
    if v is not None and v.top.entry not in COPULAS and not all(w.only(1) for w in nouns):
        return
    head = min(nouns, key=lambda w: (w.pronoun and w.lemma not in ("asmad", "yuzmad"), abs(w.i - a.i)))
    if sum(w.text in ("na", "ca", "vA") for w in c) > 1 and c.next(a) is not head and c.next(a, -1) is not head:
        return                                               # sADavaH na sarvatra, candanaM na vane: two statements
    yield from _predicate(s, c, a, head, nouns)


def _names_a_state(c: Clause, a: W) -> bool:
    """atiTiH pUjyam asti: with "is", or with no verb, there is no object that the word could belong to."""
    if c.verb is not None and c.verb.top.entry not in COPULAS or 1 not in a.cases or not a.cases <= {1, 2, 8}:
        return False
    takers = sum(w is not a and w.top.krt not in MODIFIER_KRT for w in c.nonfinite)
    if _takes_objects(c, a) and (not takers or takers > sum(w is not a and w.noun and 2 in w.cases for w in c)):   # jalaM pItvA saH gatam: each has its own
        return False
    r = max((r for r in a.rs if is_modifier(r) and r.case == 1), key=lambda r: r.score, default=None)
    return r is not None and (r.krt in PASSIVE_KRT or r.pos == "adj" and not r.krt) and not a.any(lambda x: x.pos == "ind" and x.score > 0.3 * r.score)


def _absolute(c: Clause, a: W) -> Iterator[Finding]:
    """sUrye astaM gatAyAm: the participle of "when the sun had set" in the wrong gender or number."""
    if not a.top.krt or not a.only(7) or a.any(lambda r: r.finite):
        return
    nouns = [w for w in c if w is not a and w.known and w.only(7) and (w.noun or w.pronoun and not w.personal)]
    if len(nouns) != 1 or c.at(nouns[0]) > c.at(a) or nouns[0].i != c.words[0].i:
        return
    y, x = nouns[0].top, a.first(lambda r: r.case == 7)
    good = reform(a.text, x, gender=y.gender, number=y.number)
    if not good or a.text in decline(x, gender=y.gender, number=y.number):
        return
    yield Finding(
        "agree.participle", "check", a.i, bi("“... होने पर” वाले दोनों शब्द मेल नहीं खाते", "The two words of “when ... had” do not match"),
        [with_words("{n} और {a} को साथ पढ़िए।", "Read {n} and {a} together.", n=nouns[0].text, a=a.text)],
        explained(with_words(f"{{n}} है {_describe(y.cell)[0]}, पर {{a}} है {_describe(x.cell)[0]}।", f"{{n}} is {_describe(y.cell)[1]}, but {{a}} is {_describe(x.cell)[1]}.", n=nouns[0].text, a=a.text), "agree.participle"),
        ("agree.participle",), [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in good[:1]], related=(nouns[0].i,), confidence=0.85, weight=54)


def _takes_objects(c: Clause, but: W | None = None) -> bool:
    """Some participle, infinitive or verbal noun of the clause may have an object: PalaM KAditavAn."""
    return any(object_kind(r) != "no" and not (r.krt == "ta" and object_kind(r) == "yes") for w in c.nonfinite if w is not but for r in w.rs if r.krt and r.krt not in PASSIVE_KRT - {"ta"})


def _cell_for(head: W) -> tuple[str, int, int] | None:
    r = head.first(lambda r: r.case == 1)
    return r.cell if r else None


def _predicate(s: S, c: Clause, a: W, head: W, nouns: list[W]) -> Iterator[Finding]:
    """bAlikA gataH, vfdDA mahilA rugRaH."""
    target = _cell_for(head)
    mine = a.first(lambda r: r.case == 1 and is_modifier(r))
    if target is None or mine is None:
        return
    if head.personal:
        if mine.gender in ("m", "f") and mine.number in {r.number for r in head.rs if r.case == 1}:
            return
        if mine.gender == "n" or mine.krt in GERUNDIVE:
            return                                           # ahaM pustakaM paWitam: see government
        target = (mine.gender or "m", 1, head.top.number)
    maybe = mine.gender == "n" and mine.number == 1 and not mine.krt   # DarmaH satyam: the neuter may be a noun or an adverb
    if maybe and (mine.pos != "adj" or not head.only(1) or head.pronoun or a.any(lambda r: not r.krt and r.pos in ("n", "ind") and r.score > 0.5 * mine.score)):
        return
    if mine.cell == ("n", 1, 1) and mine.krt and a.any(lambda r: r.cell == ("n", 1, 1) and r.pos == "n" and not r.krt and entry_count(r.entry) > 100):
        return                                               # stutiH eva kAryam: "is the task", a noun
    if mine.cell == ("n", 1, 1) and mine.krt == "ta" and mine.verb is not None and mine.verb.root in _REPORTED:   # vipreRa uktam: ...
        return
    if _instrumental_agent(c) and mine.krt in PREDICATE | GERUNDIVE and mine.krt != "tavat" and sum(not w.pronoun for w in nouns) > 1:
        return
    if a.text in decline(mine, gender=target[0], number=target[2]):
        return
    if mine.krt == "ta" and a.text.endswith("tA") and a.text in conjugate(mine, person=3, number=1, lakara="lut", voice="active", any_pada=True):
        return                                               # bAlakaH paWitA: "the boy will read"
    if any(x not in (a, head) and x.known and x.modifier and x.top.krt in PREDICATE and x.only(1) and agree(x, head) for x in c):
        return                                               # jitavAn, anye parAjitAH: that noun has its own predicate
    ahead = s.words[a.i + 1 : a.i + 4] if a is c.words[-1] and not a.breaks else ()
    if any(1 in w.cases and agree(a, w) for w in ahead):
        return                                               # tatra snehaH, viluptaM yatra sOhfdam: it belongs to the next clause
    unnamed = 2 in head.cases and mine.gender in ("m", "f")
    by_somebody = _instrumental_agent(c)
    if unnamed and not by_somebody and (mine.krt == "ta" and root(mine) in _REACHING and not (s.simple and root(mine) == "Ap") or mine.krt in PASSIVE_KRT and root(mine) in _ASKING or not_an_object(head)):
        return
    open_to_doubt = maybe or not head.cases <= {1, 2, 8} or c.verb is None and _names_a_doer(a) or unnamed and bool(mine.krt) and (not by_somebody or root(mine) in _REACHING)
    good = reform(a.text, mine, gender=target[0], number=target[2])
    note, rule = gender_note(head)
    what_hi, what_en = _describe(target)
    have_hi, have_en = _describe(mine.cell)
    kind = "agree.participle" if mine.krt or a.any(lambda r: bool(r.krt) and r.case == 1 and r.score > 0.5 * a.top.score) else "agree.adj-noun"
    yield Finding(
        kind, "check" if open_to_doubt else "error", a.i,
        bi("विशेषण अपनी संज्ञा से मेल नहीं खाता", "The describing word does not match its noun"),
        [with_words("{a} को फिर देखिए।", "Look at {a} again.", a=a.text),
         with_words("{a} किसके बारे में बता रहा है? {h} का लिंग और वचन क्या है?", "What does {a} describe? What are the gender and number of {h}?", a=a.text, h=head.text)],
        explained(_plus(_plus(with_words(f"{{h}} है {what_hi}, पर {{a}} है {have_hi}।", f"{{h}} is {what_en}, but {{a}} is {have_en}.", h=head.text, a=a.text), note),
                        _UNNAMED if unnamed and open_to_doubt else None), kind),
        (kind, *rule),
        [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in good[:1]],
        related=(head.i,), confidence=0.8 if maybe else 0.93, weight=55)


def _mother_or_father(s: S, c: Clause) -> Iterator[Finding]:
    """mama putrI gatavAn: of a mother, a brother, a daughter nobody doubts the sex, though putrI could also be "a man with sons"."""
    if not s.simple or c.has("ca", "vA", "iti", "iva") or c.verb is not None and c.verb.top.entry not in COPULAS:
        return
    for a in c:
        if not a.known or not a.cases <= {1, 2, 8} or a.any(lambda r: r.pos == "n" and r.score > 0.3 * a.top.score):
            continue
        kin = [(w, r) for w in c if w is not a and w.noun and "family" in w.topics() for r in [max(w.rs, key=lambda r: r.score)] if r.pos == "n" and r.case == 1 and r.gender in ("m", "f")]
        if len(kin) != 1:
            continue
        h, y = kin[0]
        x = a.first(lambda r: r.krt in ("ta", "tavat") and r.case == 1 and r.gender in ("m", "f") and r.number == y.number)
        if x is None or a.any(lambda r: r.cell == y.cell):
            continue
        others = [w for w in c if w not in (a, h) and w.known and w.is_nominal and (1 in w.cases and agree(a, w) or x.krt == "ta" and (w.only(2) or w.only(3)))]
        if others:
            continue
        yield Finding(
            "agree.participle", "error", a.i, bi("क्रिया वाला शब्द व्यक्ति से मेल नहीं खाता", "The verb word does not match the person"),
            [with_words("{a} किसके बारे में है?", "Whom does {a} speak of?", a=a.text),
             bi("“गया / गई” की तरह यह शब्द भी पुरुष और स्त्री के लिए अलग होता है।", "Like Hindi gayā / gaī, this word is different for a man and a woman.")],
            explained(with_words(f"{{h}} है {_describe(y.cell)[0]}, पर {{a}} है {_describe(x.cell)[0]}।", f"{{h}} is {_describe(y.cell)[1]}, but {{a}} is {_describe(x.cell)[1]}.", h=h.text, a=a.text), "agree.participle"),
            ("agree.participle", "voice.tavat" if x.krt == "tavat" else "voice.ta"),
            [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in reform(a.text, x, gender=y.gender)[:1]],
            related=(h.i,), confidence=0.93, weight=58)


def _names_a_doer(a: W) -> bool:
    """vijYAtA vijYAnaM vijYeyam: a list, "the knower, knowledge, the thing known"; upapAtakinaH caturyugam: "sinners, for four ages"."""
    return a.any(lambda r: r.case == 1 and (r.krt == "tr" or r.lemma.endswith(("tf", "in"))))


_UNNAMED = bi("यदि यह शब्द किसी ऐसे व्यक्ति के बारे में है जिसका नाम यहाँ नहीं आया, तो वाक्य ठीक हो सकता है; तब उसे भी लिख दीजिए।",
              "If this word speaks of a person who is not named here, the sentence can be right; then name the person too.")


def _plus(a, note):
    return a if note is None else bi(f"{a.hi} {note.hi}", f"{a.en} {note.en}")


def _instrumental_agent(c: Clause) -> bool:
    return any(w.only(3) and w.animate for w in c)


def _before_its_noun(s: S, c: Clause, a: W, n: W) -> Finding | None:
    """An adjective right before a noun: same case with another gender or number, or same gender and number with another case."""
    pairs = [(x, y) for x in a.rs for y in n.rs if x.nominal and y.nominal and (x.case != 8 and y.case != 8)]
    same_case = [(x, y) for x, y in pairs if x.case == y.case]
    same_kind = [(x, y) for x, y in pairs if x.number == y.number and x.gender == y.gender]
    v = c.verb
    others = [w for w in c if w is not a and w is not n and w.is_nominal]
    own = [r for r in a.rs if r.nominal and not is_modifier(r) and r.pos != "pron" and r.case not in n.cases and r.score > 0.1 * a.top.score]
    if any(r.case not in (1, 2) or r.score > 0.5 * a.top.score for r in own):
        return None                                          # prAptO viDim: "on reaching", not "two reached"
    before = c.next(a, -1)
    if a.top.krt and before is not None and before.known and before.is_nominal and a.any(lambda r: r.case == 7) and before.only(7) and agree(a, before):
        return None                                          # ekasmin prasArite arDapIqitakam: "when one is stretched out"
    if a.top.pos == "num" and a.text.endswith(("Satam", "sahasram")) or a.lemma.endswith(("Sata", "sahasra")):
        return None                                          # somaH paYcaSataM rAjA: for five hundred years
    if v is not None and v.top.voice == "passive" and any(x.case == 1 for x, _ in same_case):
        same_case = [p for p in same_case if p[0].case == 1]
    if same_case:
        x, y = max(same_case, key=lambda p: p[0].score * p[1].score)
        if x.case == 1:
            # the adjective may stand for the subject, and the noun be the object
            if not n.cases <= {1, 2, 8} or not a.only(1) and 2 in a.cases and (v is not None and _may_take_object(v) or _takes_objects(c)):
                return None
            if a.only(1) and not n.only(1) and (v is not None and _may_take_object(v) or _takes_objects(c)):
                return None
            if a.pronoun and not a.top.krt:
                return None
        elif x.case == 2:
            if v is None or _two_objects(v) and x.lemma not in _QUANTITY or c.nonfinite:
                return None
        elif x.case in (6,) or a.pronoun:
            return None
        elif x.case in (3, 4, 5, 7) and (a.top.members or len(pairs) != len(same_case) and not (a.only(x.case) and n.only(x.case))):
            return None
        if x.case == 1 and v is None and not n.only(1) and len(c) > 5:
            return _pair(c, a, n, x, y, "check", "gender" if x.gender != y.gender and x.number == y.number else "number")
        adverb = (x.gender, x.number) == ("n", 1) and x.case in (1, 2) and not a.pronoun and x.krt not in PREDICATE and x.pos != "num"   # grAmAt bAhyaM SibirARi
        level = "check" if adverb or own or a.best_case not in (x.case, 0) and x.score < 0.2 * max(r.score for r in a.rs) or v is None and _names_a_doer(a) else "error" if x.case in (1, 2) or a.top.pos == "num" and x.case in n.cases else "check"
        return _pair(c, a, n, x, y, level, "gender" if x.gender != y.gender and x.number == y.number else "number")
    if same_kind and a.only(1) and len(a.cells()) <= 2:
        x, y = max(same_kind, key=lambda p: p[0].score * p[1].score)
        nominatives = [w for w in others if w.only(1) and not w.modifier]
        if x.case != 1 or y.case not in (2, 3, 4, 5, 7) or not nominatives or a.pronoun:
            return None                                      # the adjective may be the subject by itself
        if x.krt and x.krt != "ta":
            return None
        return _pair(c, a, n, x, y, "check" if own else "error", "case")
    return None


def _may_take_object(v: W) -> bool:
    return any(object_kind(r) != "no" and (r.voice != "passive" or two_objects(r)) for r in v.rs if r.finite)


def _two_objects(v: W) -> bool:
    return any(two_objects(r) for r in v.rs if r.finite)


def _pair(c: Clause, a: W, n: W, x: R, y: R, level: str, kind: str) -> Finding | None:
    if a.text in decline(x, gender=y.gender, case=y.case, number=y.number):   # laGuBiH is every gender; the reader named one
        return None
    good = reform(a.text, x, gender=y.gender, case=y.case, number=y.number)
    others = [(w, reform(w.text, r, gender=y.gender, case=y.case, number=y.number)) for w in c if w not in (a, n) and w.modifier and agree(a, w)
              and (r := w.first(lambda r: r.cell[1:] == x.cell[1:] and is_modifier(r)))]     # what else describes the same noun
    along = tuple(one(w, f[0]) for w, f in others if f)
    repairs = [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f), *along)) for f in good[:1]]
    if kind == "number":
        other = reform(n.text, y, number=x.number)
        more = [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=n.text, f=f), (one(n, f),)) for f in other[:1]]
        repairs = more + repairs if x.lemma in _COUNTS else repairs + more
    note, rule = gender_note(n) if kind == "gender" else (None, ())
    a_hi, a_en = _describe(x.cell)
    n_hi, n_en = _describe(y.cell)
    code = {"gender": "agree.adj-noun", "number": "agree.adj-noun", "case": "agree.adj-noun"}[kind]
    ids = ("agree.numeral",) if x.lemma in _COUNTS and x.pos == "num" else ("agree.adj-noun",)
    return Finding(
        code, level, a.i, bi("विशेषण और संज्ञा का मेल नहीं है", "The adjective and its noun do not match"),
        [with_words("{a} {n} को साथ पढ़िए।", "Read {a} and {n} together.", a=a.text, n=n.text),
         bi("दोनों का लिंग, वचन और विभक्ति एक ही होनी चाहिए। किसमें अंतर है?", "Gender, number and case must be the same in both. Which one differs?")],
        explained(_plus(with_words(f"{{a}} है {a_hi}, पर {{n}} है {n_hi}।", f"{{a}} is {a_en}, but {{n}} is {n_en}.", a=a.text, n=n.text), note), *ids),
        (*ids, *rule), repairs, related=(n.i,), confidence=0.93, weight=62)


# ------------------------------------------------------------------ one, two, three

def _counts_before(c: Clause, a: W, n: W) -> bool:
    """AvAM dvO PalAni KAdAvaH: "we two", so the number word is not that of the fruit."""
    before = c.next(a, -1)
    if before is None or not before.known or not before.is_nominal:
        return False
    if before.text == "te" and c.verb is not None and not {x[1:] for x in a.cells()} & {y[1:] for y in n.cells()} and a.any(lambda r: r.case == 1 and any(v.finite and v.number == r.number for v in c.verb.rs)):
        return True                                          # te dvO KAdataH: te is the slip, for tO
    return agree(before, a) or before.personal and any(x.nominal and a.any(lambda r, x=x: (r.case, r.number) == (x.case, x.number)) for x in before.rs)


def _counted(s: S, c: Clause) -> Iterator[Finding]:
    """dvO bAlakAH, trayaH bAlikAH: the number word and its noun."""
    for a in c:
        n = c.next(a)
        if n is None or not a.known or not n.known or a.top.pos != "num" or not a.is_nominal or not n.noun or a.top.lemma not in _COUNTS and not a.all(lambda r: r.number == 3 and r.pos == "num"):
            continue
        if agree(a, n) or c.listed or bare_stem(n) or 6 in a.cases and 6 not in n.cases:   # dvayoH, "of the two"
            continue
        if _counts_before(c, a, n):
            continue
        shared = {x.case for x in a.rs if x.nominal} & {y.case for y in n.rs if y.nominal and y.case != 8}
        if not shared and (a.top.lemma == "eka" or n.cases == {6}):   # ekaM dvAre sTApayati: "one at the door"
            continue
        number = _COUNTS.get(a.top.lemma, 3)
        if a.breaks or not shared and a.top.members:         # aSvameDasahasreByaH satyam atiricyate
            continue
        these = c.verb is None and any(w.text in ("etO", "ete", "tO", "te", "imO", "ime") for w in c)      # ete dve saMGAwI: "these two are the cloak"
        many = a.top.lemma not in _COUNTS or these           # paYca ... may stand alone: "the king saw five"
        y = n.first(lambda r: r.nominal and r.case in shared) or n.first(lambda r: r.nominal and r.case != 8)
        if y is None:                                        # only a call
            continue
        x = a.first(lambda r: r.nominal and r.case == y.case) or a.top
        changes: list[Change] = []
        word = reform(a.text, x, gender=y.gender, case=y.case, number=x.number) if (x.gender, x.case) != (y.gender, y.case) else []
        noun = reform(n.text, y, number=number) if y.number != number else []
        changes += [one(a, word[0])] if word else []
        changes += [one(n, noun[0])] if noun else []
        v = c.verb
        if noun and y.case == 1 and v is not None and v.top.voice and v.top.person == 3 and v.top.number != number:
            verb = conjugate(v.top, number=number)
            changes += [one(v, verb[0])] if verb else []
        if not changes:
            continue
        new = tuple(ch.forms[0] for ch in changes)
        ids = ("agree.dual", "1.4.22") if number == 2 and noun else ("agree.numeral", "num.agree")
        yield Finding(
            "agree.numeral", "check" if many or not shared & {1, 2} or n.best_case not in shared else "error", a.i, bi("गिनती और संज्ञा का मेल नहीं है", "The number word and its noun do not match"),
            [with_words("{a} {n} को साथ पढ़िए।", "Read {a} and {n} together.", a=a.text, n=n.text),
             bi("दो के लिए अलग रूप है, और एक से चार तक गिनती लिंग के साथ बदलती है।", "Two has a form of its own, and one to four change with gender.")],
            explained(with_words(f"{{n}} है {_describe(y.cell)[0]}, और {{a}} उससे मेल नहीं खाता।", f"{{n}} is {_describe(y.cell)[1]}, and {{a}} does not match it.", a=a.text, n=n.text), *ids),
            ids, [Repair(bi("ऐसे लिखिए: " + " ".join(with_words("{f}", "", f=f).hi for f in new), "Write " + " ".join(with_words("", "{f}", f=f).en for f in new)), tuple(changes))],
            related=(n.i,), confidence=0.95, weight=75)


# ------------------------------------------------------------------ this fruit, some woman

_INDEFINITE = frozenset({"kaScit", "kaScid", "kaScana", "anya", "sarva", "katama", "itara"})


def _pointing(c: Clause) -> Iterator[Finding]:
    """ezaH Palam, kaScit mahilA: a pronoun right before its noun, in another gender or number."""
    for a in c:
        n = c.next(a)
        if n is None or a.breaks or not a.known or not n.known or not a.pronoun or not n.noun or agree(a, every_reading(n)):
            continue
        some = a.lemma in _INDEFINITE
        case = 2 if some and a.only(2) else 1
        beyond = c.next(n)
        if beyond is not None and beyond.text in ("iva", "vat"):
            continue                                         # sA dIpaH iva SoBanA: "she, like a lamp"
        sexes = _he_or_she(c, a, n)                          # saH bAlikA paWati
        clever = beyond is not None and n.animate and any(r.case == 1 and is_modifier(r) and r.cell in n.cells(1) for r in every_reading(beyond).rs)   # etat bAlakaH caturaH asti
        if not clever and (a.lemma == "tad" and not sexes and not any(w.modifier and agree(a, w) for w in c) or a.any(lambda r: r.gender == "n" and r.number == 1) or n.animate and not some and not sexes) \
                or not some and a.lemma not in ("etad", "idam", "tad"):
            continue
        if not a.mainly(case) or case not in n.cases or case == 1 and not (a.only(1) and n.only(1)) and (c.verb is not None and _may_take_object(c.verb) or any(w.top.krt for w in c.nonfinite)):
            continue                                         # saH vanaM gataH: he, to the forest
        y = n.first(lambda r: r.case == case)
        x = a.first(lambda r: r.case == case)
        good = reform(a.text, x, gender=y.gender, number=y.number)
        if any(a.text in reform("", x, gender=g, number=k) for g, at, k in every_reading(n).cells() if at == case):
            continue                                         # ete jAtI: two of them
        from .hindi import gender_note
        note, rule = gender_note(n)
        yield Finding(
            "agree.pronoun", "check", a.i, bi("“यह / कोई” और संज्ञा का मेल नहीं है", "“This” or “some” does not match the noun"),
            [with_words("{a} {n} को साथ पढ़िए।", "Read {a} and {n} together.", a=a.text, n=n.text), with_words("{n} का लिंग और वचन क्या है?", "What are the gender and number of {n}?", n=n.text)],
            explained(_plus(with_words(f"{{n}} है {_describe(y.cell)[0]}, पर {{a}} है {_describe(x.cell)[0]}।", f"{{n}} is {_describe(y.cell)[1]}, but {{a}} is {_describe(x.cell)[1]}.", a=a.text, n=n.text), note), "agree.pronoun"),
            ("agree.pronoun", *rule), [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in good[:1]], related=(n.i,), confidence=0.85, weight=58)


def _he_or_she(c: Clause, a: W, n: W) -> bool:
    """A man's pronoun with a girl, or the reverse, and both can only be the subject. saH devatA, "he is a deity", is right."""
    if not n.animate or not a.only(1) or not n.only(1) or c.has("ca", "vA", "iva", "iti") or c.several or n.lemma in _OF_EITHER_SEX:
        return False
    genders = {g for g, case, k in a.cells() if case == 1}, {g for g, case, k in n.cells() if case == 1}
    numbers = {k for _, case, k in a.cells() if case == 1} & {k for _, case, k in n.cells() if case == 1}
    return bool(numbers) and genders in (({"m"}, {"f"}), ({"f"}, {"m"}))


_OF_EITHER_SEX = frozenset({"devatA", "prajA", "vyakti", "prakfti", "Sakti", "dAra", "daivata", "jana", "parijana", "mUrti"})


# ------------------------------------------------------------------ twenty boys, a rich king's man



def _twenty(c: Clause) -> Iterator[Finding]:
    """viMSatayaH bAlakAH: the number stays singular (notes 07, numerals)."""
    for a in c:
        n = c.next(a)
        if n is None or not a.known or not a.is_nominal or a.top.lemma not in ROUND or not n.noun:
            continue
        r = a.first(lambda r: r.lemma in ROUND and r.number == 3 and r.case in n.cases and r.case != 6)
        if r is None or any(x.number == 1 for x in a.rs) or not n.any(lambda y: y.case == r.case and y.number == 3):
            continue
        good = reform(a.text, r, number=1)
        yield Finding(
            "agree.numeral", "check", a.i, bi("“बीस, सौ” एकवचन में रहते हैं", "“Twenty” and “hundred” stay singular"),
            [with_words("{a} खुद एक है या बहुत?", "Is {a} itself one or many?", a=a.text)],
            explained(with_words("{a} का अर्थ होगा कई बार उतने।", "{a} would mean several times that number.", a=a.text), "num.agree"), ("num.agree",),
            [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in good[:1]], related=(n.i,), confidence=0.8, weight=60)


def _outside_the_compound(c: Clause) -> Iterator[Finding]:
    """fdDasya rAjapuruzaH: an adjective cannot describe the hidden first part of a compound."""
    for a in c:
        n = c.next(a)
        if n is None or not a.known or not n.known or not a.modifier or not a.only(6) or a.top.krt not in ("", "ta") or not n.is_nominal or not n.top.members or 6 in n.cases:
            continue
        if any(w is not a and 6 in w.cases for w in c) or a.top.gender == "f":
            continue
        yield Finding(
            "compound.outside", "check", a.i, with_words("{a} किसका विशेषण है?", "What does {a} describe?", a=a.text),
            [with_words("{n} को खोलकर देखिए।", "Open up {n}.", n=n.text)],
            explained(with_words("यदि {a} {n} के पहले भाग के लिए है, तो वहाँ तक नहीं पहुँचता।", "If {a} is meant for the first part of {n}, it cannot reach inside.", a=a.text, n=n.text), "compound.general"), ("compound.general", "compound.length"), related=(n.i,), confidence=0.7, weight=45)


def _they(c: Clause) -> Iterator[Finding]:
    """te pustakAni sundarAH: "they" for things that are neuter (notes 03 section 8, from Dwivedi)."""
    if len(c) < 3 or c.verb is not None and c.verb.top.entry not in COPULAS or c.joined:
        return
    a, n = c.words[:2]
    m = next((w for w in c.words[2:] if w.known and w.modifier and w.mainly(1)), None)
    if a.text != "te" or m is None or not n.noun or not {1, 2} <= n.cases <= {1, 2, 8} or not n.all(lambda r: r.gender == "n" and r.number == 3 or not r.nominal) or agree(m, n) or not m.any(lambda r: r.cell == ("m", 1, 3)):
        return
    good = reform(m.text, m.first(lambda r: r.cell == ("m", 1, 3)), gender="n")
    yield Finding(
        "agree.pronoun", "check", a.i, bi("“वे” भी नपुंसकलिंग में", "“They” is neuter here"),
        [with_words("{n} का लिंग क्या है?", "What is the gender of {n}?", n=n.text), with_words("{a} और {m} किसके बारे में हैं?", "What do {a} and {m} speak of?", a=a.text, m=m.text)],
        explained(with_words("{n} नपुंसकलिंग है, इसलिए उसके साथ के शब्द भी।", "{n} is neuter, and so are the words that go with it.", n=n.text), "agree.pronoun"), ("agree.pronoun", "hindi.neuter"),
        [Repair(with_words("{x} … {y} लिखिए", "Write {x} … {y}", x="tAni", y=f), (one(a, "tAni"), one(m, f))) for f in good[:1]], related=(n.i, m.i), confidence=0.85, weight=58)
