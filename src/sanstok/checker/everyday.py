"""The first slips of somebody who thinks in Hindi: "I and you goes", "by me ate", "yesterday we go".

Each of these sentences can be saved by a second reading (somebody unnamed does it, a story told in the present, the verb that
follows the nearest doer), so all of them are questions and never errors. Sources: rule cards agree.and, hindi.ne, voice.passive,
tense.lan, tense.lrt, tense.sma.
"""

from __future__ import annotations

from collections.abc import Iterator

from .finding import Finding, Repair, one
from .government import object_kind
from .morph import conjugate, participle, reform
from .say import bi, explained, with_words
from .words import COPULAS, Clause, R, S, W, agree

_BEFORE_TODAY = frozenset({"hyaH", "parahyaH", "parut"})
_AFTER_TODAY = frozenset({"SvaH", "paraSvaH"})
_PAST = frozenset({"lan", "lun", "lit"})
_WITH_THE_THIRD_CASE = ("saha", "sAkam", "sArDam", "samam", "alam", "vinA", "iva", "iti", "kim", "kiM", "tulyam", "sadfSam")
_BY_HIM = frozenset({"tad", "etad", "idam", "asmad", "yuzmad", "Bavat"})


def check(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        yield from _yesterday(c)
        yield from _doers_joined(c)
        yield from _by_me(s, c)


# ------------------------------------------------------------------ yesterday we go

def _yesterday(c: Clause) -> Iterator[Finding]:
    v = c.verb
    if v is None or not v.known or v.presumed or c.verbs > 1 or c.has("sma", "yadi", "iti"):
        return
    day = next((w for w in c if w.text in _BEFORE_TODAY | _AFTER_TODAY), None)
    if day is None:
        return
    past = day.text in _BEFORE_TODAY
    kinds = {r.lakara for r in v.rs if r.finite}
    if past and not kinds <= {"lat", "lrt", "lut"} or not past and not kinds <= _PAST:
        return                                               # SvaH gacCAmi, "I go tomorrow", is right (3.3.131)
    good = conjugate(v.top, lakara="lan" if past else "lrt")
    what = with_words("{d} बीत चुका है, पर {v} बीती बात का रूप नहीं है।", "{d} is over, but {v} is not a past form.", d=day.text, v=v.text) if past \
        else with_words("{d} अभी आया नहीं, पर {v} बीती बात का रूप है।", "{d} is still to come, but {v} is a past form.", d=day.text, v=v.text)
    aside = bi(" कहानी में बीती बात वर्तमान में भी कही जाती है; वहाँ यह ठीक है।", " A story may tell the past in the present; there it is fine.") if past and "lat" in kinds else bi("", "")
    ids = ("tense.lan", "tense.sma") if past else ("tense.lrt",)
    said = explained(what, ids[0])
    yield Finding(
        "tense.day", "check", v.i, with_words("{d} के साथ {v}?", "{v} with {d}?", d=day.text, v=v.text),
        [with_words("{d} का अर्थ सोचिए, फिर {v} को देखिए।", "Think what {d} means, then look at {v}.", d=day.text, v=v.text),
         bi("बात हो चुकी है, हो रही है या होगी?", "Is it done, going on, or still to come?")],
        bi(said.hi + aside.hi, said.en + aside.en), ids,
        [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=(day.i,), confidence=0.85, weight=60)


# ------------------------------------------------------------------ rAmaH sItA ca gacCati, ahaM tvaM ca gacCAmi

def _doers_joined(c: Clause) -> Iterator[Finding]:
    """Two or three doers named before a verb that counts one."""
    v = c.verb
    if v is None or not v.known or v.presumed or v.top.entry in COPULAS or c.verbs != 1 or c.has("vA", "aTavA", "uta", "saha", "na", "api", "iti", "yaTA", "iva", "eva"):
        return
    doers = [w for w in c if w.i < v.i and w.known and not w.modifier and w.lemma not in ("yad", "kim") and (w.personal or w.pronoun or w.noun and w.animate) and w.only(1)]
    last = c.next(doers[-1]) if len(doers) > 1 else None
    if last is None or last.text != "ca" or any(r.number != 1 for w in doers for r in w.rs if r.case == 1) or any(w.breaks for w in doers[:-1] + [last]):
        return
    if any(w.any(lambda r: r.finite or r.krt == "at") or w.noun and w.only(1) for w in c.words[c.at(last) + 1 : c.at(v)]):
        return                                               # rAmaH sItA ca gacCataH, lakzmaRaH paSyati
    between = c.words[c.at(doers[0]) + 1 : c.at(doers[-1])]
    if any(w not in doers and w.text != "ca" and not w.only(6) and not (w.modifier and 1 in w.cases) for w in between) or _one_person(doers):
        return
    person = min({"asmad": 1, "yuzmad": 2}.get(w.lemma, 3) for w in doers)
    number = min(3, len(doers))
    slots = {(r.person, r.number) for r in v.rs if r.finite}
    if (person, number) in slots or not any(n == 1 for _, n in slots) and not any(w.personal for w in doers):
        return
    good = conjugate(v.top, person=person, number=number)
    names = {f"d{k}": w.text for k, w in enumerate(doers[:2])}
    said = explained(with_words("{d0} और {d1}: करने वाले एक से ज़्यादा हैं, पर {v} एक के लिए है। क्रिया सबसे पास वाले के साथ भी मिल सकती है और अच्छे लेखकों में ऐसा मिलता है, पर सबको गिनना साधारण ढंग है।",
                                "{d0} and {d1}: there is more than one doer, but {v} is for one. The verb may also follow the nearest doer, and good writers do that; counting them all is the usual way.", v=v.text, **names), "agree.and")
    yield Finding(
        "agree.and", "check", v.i, bi("करने वाले कितने हैं?", "How many doers are there?"),
        [with_words("{d0} और {d1} को गिनिए, फिर {v} को देखिए।", "Count {d0} and {d1}, then look at {v}.", v=v.text, **names),
         bi("संस्कृत में “दो” के लिए क्रिया का अलग रूप है। “मैं” साथ हो तो क्रिया “हम” वाली होती है।", "Sanskrit has a form of its own for two. If “I” is among them, the verb is the “we” form.")],
        said, ("agree.and", "agree.dual") if number == 2 else ("agree.and",),
        [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]],
        related=tuple(w.i for w in doers), confidence=0.85, weight=66)


def _one_person(doers: list[W]) -> bool:
    """rAjA daSaraTaH ca gacCati: "and King Dasaratha goes", said of one man."""
    kinds = [{r.gender for r in w.rs if r.case == 1 and r.gender} for w in doers]
    plain = all(w.noun for w in doers)
    return plain and len(doers) == 2 and bool(kinds[0] & kinds[1]) and doers[1].i == doers[0].i + 1 and any(w.top.pos == "name" for w in doers) \
        or doers[0].pronoun and not doers[0].personal and any(agree(doers[0], w) for w in doers[1:])


# ------------------------------------------------------------------ mayA pustakam apaWat

def _by_me(s: S, c: Clause) -> Iterator[Finding]:
    """Hindi "mEMne": the doer stands in the third case, and the verb is not a passive one."""
    v = c.verb
    if v is None or not v.known or v.presumed or c.verbs != 1 or not s.simple or v.top.voice != "active" or v.top.derived or v.top.entry in COPULAS:
        return
    if c.nonfinite or c.several or object_kind(v.top) != "yes" or v.any(lambda r: r.voice == "passive") or c.has(*_WITH_THE_THIRD_CASE):
        return
    doers = [w for w in c if w.i < v.i and w.known and w.only(3) and (w.personal or w.pronoun and w.lemma in _BY_HIM or w.noun and w.animate)]
    things = [w for w in c if w.known and w.noun and w.animate is not True and 2 in w.cases]
    if len(doers) != 1 or len(things) != 1 or doers[0].top.number != 1:
        return
    doer, thing = doers[0], things[0]
    if any(1 in w.cases and w is not thing and not agree(w, thing) for w in c if w.is_nominal and w is not v) or doer.pronoun and any(w.modifier and agree(w, doer) for w in c):
        return
    before = s.context.words if s.context else ()
    if any(w.only(1) and not w.modifier for w in before) and not doer.personal:
        return                                               # the sentence before names who does it
    repairs = [*_passive(c, v, thing), *_active(v, doer)]
    if not repairs:
        return
    yield Finding(
        "voice.by-me", "check", doer.i, with_words("{d} … {v}: करने वाला कौन है?", "{d} … {v}: who does it?", d=doer.text, v=v.text),
        [with_words("{d} और {v} को साथ देखिए।", "Look at {d} and {v} together.", d=doer.text, v=v.text),
         bi("हिन्दी के “मैंने पढ़ा” में “ने” आता है। संस्कृत में या तो करने वाला प्रथमा में आता है, या क्रिया बदलती है।", "Hindi marks this doer with “ne”. In Sanskrit either the doer is nominative or the verb changes.")],
        explained(with_words("{d} तृतीया में है, पर {v} के साथ करने वाला प्रथमा में आता है। यदि करने वाला कोई और है जिसका नाम नहीं लिया, और {d} का अर्थ “उसके साथ, उसके द्वारा, इसलिए” है, तो इसे रहने दीजिए।",
                             "{d} is in the instrumental, but the doer of {v} is nominative. If someone else, not named, does it, and {d} means “with, by means of, therefore”, leave it.", d=doer.text, v=v.text), "hindi.ne"),
        ("hindi.ne", "2.3.18", "voice.passive"), repairs, related=(v.i,), confidence=0.85, weight=71)


def _passive(c: Clause, v: W, thing: W) -> list[Repair]:
    """mayA pustakaM paWitam; mayA jalaM pIyate."""
    y: R | None = thing.first(lambda y: y.case == 1) or thing.first(lambda y: y.case == 2)
    if y is None:
        return []
    done = v.top.lakara in _PAST or c.has("sma")
    forms = participle(v.top, "ta", y.gender, 1, y.number) if done else conjugate(v.top, person=3, number=y.number, voice="passive")
    noun = reform(thing.text, y, case=1) if 1 not in thing.cases else []
    if not forms or 1 not in thing.cases and not noun or any(w is not thing and w.modifier and w.only(2) for w in c):
        return []
    changes = [one(v, forms[0]), *([one(thing, noun[0])] if noun else [])]
    return [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=forms[0]), tuple(sorted(changes, key=lambda x: x.first)))]


def _active(v: W, doer: W) -> list[Repair]:
    """aham pustakam apaWam."""
    person = {"asmad": 1, "yuzmad": 2}.get(doer.lemma, 3)
    subject = {1: ["aham"], 2: ["tvam"]}.get(person) or reform(doer.text, doer.top, case=1)
    verb = [v.text] if any((r.person, r.number) == (person, 1) for r in v.rs if r.finite) else conjugate(v.top, person=person, number=1)
    if not subject or not verb:
        return []
    changes = [one(doer, subject[0]), *([one(v, verb[0])] if verb[0] != v.text else [])]
    return [Repair(with_words("या {d} को {f} कर दीजिए", "Or change {d} to {f}", d=doer.text, f=subject[0]), tuple(changes))]
