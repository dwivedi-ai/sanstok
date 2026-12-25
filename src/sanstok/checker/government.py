"""Which case goes with which word: verbs, prepositions, the agent and the object of -ta and of the passive.

The frames come from `sanstok.library`. Only a frame with status "rule" can make an error; and since time, place, cause and
manner may join any verb, an unexpected oblique case is at most a question. Notes 06.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from functools import lru_cache

from .. import library
from ..contracts import Frame
from .finding import Change, Finding, Repair, one
from .morph import conjugate, participle, reform
from .say import CASE, CASE_SHORT, bi, explained, with_words
from .words import COPULAS, GERUNDIVE, PREDICATE, Clause, R, S, W, agree, is_modifier, phrase

# Verbs that say what somebody calls, makes or thinks a thing to be: two accusatives (notes 06 section 3, 07 section 1).
_NAMING = frozenset("kf man jYA vid brU vac vad ah gaR kxp kalp smf cint dfS paS vf budh avagam SaNk darS laB iz pat BU sTA as nI hf vah kfz yAc pracC praC prArT duh ci ji SAs ruD daRq muz maT".split())
# -ta with an active sense beyond going and being (3.4.72 and the examples there; notes 05, 06 section 1).
_ACTIVE_TA = frozenset("gam yA i car cal vraj kram pad sad viS ruh BraS pat Ap Sri Sliz SI sTA As vas jan jF ram sfp sf dru DAv plu tF laNG svap mf naS vfD kzi Buj pA BaD vid man buD sajj saYj raYj muh tuz hfz kruD snih BI Sram klam trap laj SuB vfj BU as vft jIv mud ruc".split())
_TIME = frozenset({"time"})
_WITH = {"saha", "sAkam", "sArDam"}                          # not samam: sama "equal" also takes the genitive
_GOVERNORS = _WITH | {"vinA", "namaH", "alam", "prati", "aBitaH", "paritaH", "uBayataH", "sarvataH", "Dik", "fte", "antareRa", "nikazA", "samayA"}


def check(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        yield from _beside(s, c)
        yield from _agent_and_object(s, c)
        yield from _by_whom(s, c)
        yield from _passive(s, c)
        yield from _object_of_ta(s, c)
        yield from _second_nominative(s, c)
        yield from _genitive_object(s, c)
        yield from _frames(s, c)
        yield from _object_as_subject(s, c)
        yield from _not_the_doer(s, c)


# ------------------------------------------------------------------ what the library says

@lru_cache(maxsize=10_000)
def _sets(entry: str, derived: str):
    return tuple(library.frame_sets(entry, derived=derived)) if entry else ()


def object_kind(r: R) -> str:
    """Whether the verb takes an accusative: yes, no, or maybe when nobody has looked."""
    sets = _sets(r.entry, r.derived)
    if not sets or all(one.basis == "unknown" for one in sets):
        return "maybe"
    if any(2 in f.cases for one in sets for f in one.frames):
        return "yes"
    return "maybe" if r.derived or any(one.basis != "listed" and one.basis != "default" for one in sets) else "no"


def needs_object(r: R) -> bool:
    sets = _sets(r.entry, r.derived)
    return bool(sets) and all(any(f.role in ("object", "content") and 2 in f.cases and f.required for f in one.frames) for one in sets)


def root(r: R) -> str:
    return r.verb.root if r.verb else ""


def two_objects(r: R) -> bool:
    if root(r) in _NAMING or r.derived:
        return True
    return any(sum(2 in f.cases for f in one.frames) > 1 for one in _sets(r.entry, r.derived))


def not_an_object(w: W) -> bool:
    """Accusatives of time, distance and manner join any verb (2.3.5)."""
    return bool(w.topics() & _TIME) or w.any(lambda r: r.pos == "ind" and r.score > 0.1) or w.top.degree != "" or w.top.lemma in _MEASURES


_MEASURES = frozenset("kroSa yojana muhUrta kzaRa mAsa vatsara varza rAtri dina divasa ahan samaya kAla nAman SaraRa praDAna suKa duHKa svara rUpa viDi".split())


# ------------------------------------------------------------------ saha, vinA, namaH ...

def _beside(s: S, c: Clause) -> Iterator[Finding]:
    for p in c:
        if p.text not in _GOVERNORS or p.end == c.words[min(c.at(p) + 1, len(c) - 1)].start:   # saha-Sizya, alam-arTa: part of a compound
            continue
        name = "namas" if p.text == "namaH" else p.text
        frames = [f for one in _sets(f"{name}.ind", "") or _sets(f"{name[:-1]}s.ind", "") for f in one.frames]
        if not frames:
            continue
        good = {case for f in frames for case in f.cases}
        rule = [f for f in frames if f.status == "rule"]
        ruled = {case for f in rule for case in f.cases}
        beside = c.next(p, -1)                               # grAmasya paritaH vanam: vanam is what is there
        whose = beside is not None and beside.noun and beside.only(6) and not beside.breaks and 6 not in ruled and not any(w.cases and w.cases <= ruled for w in c if w is not p)
        if not rule or not whose and any(w.cases & good for w in c if w is not p):
            continue
        if p.text == "namaH" and (any(root(w.top) in ("kf", "BU", "as", "vac", "vad", "brU") for w in c if w.top)):
            continue
        if p.text == "alam" and any(w.any(lambda r: r.krt in ("tum", "tva", "ya_absolutive")) for w in c):
            continue
        noun = _governed(c, p, before_only=p.text not in ("namaH", "alam", "Dik", "antareRa", *_WITH, "vinA"))
        if noun is None or not noun.known or noun.cases & (ruled if whose else good):
            continue
        # a genitive may belong to the next noun: rAmasya saha sItayA would have been found above
        case = _preferred(name, rule)
        words = phrase(c, noun)
        changes = []
        for w in words:
            r = w.first(lambda r: r.nominal)
            new = reform(w.text, r, case=case) if r else []
            if new:
                changes.append(one(w, new[0]))
        level = "error" if noun.cases else "check"
        if 2 in noun.cases and any(w.is_finite and object_kind(w.top) != "no" for w in c):
            level = "check"                                  # sundaraM namaH paSyAmi: the verb may own that noun
        if p.text in _WITH and (not noun.only(6) or noun.i > p.i):   # saha can also stand alone: "together"; or be part of saha-Sizya
            if any(1 in noun.cases and r.finite and r.number > 1 and any(y.case == 1 and y.number == r.number for y in noun.rs) for r in (c.verb.rs if c.verb else ())):
                continue                                     # te dve BaginyO saha paWataH: they read together
            if noun.i > p.i or noun.personal and noun.text in ("nO", "naH", "vaH", "vAm"):
                continue
            level = "check"
        ids = tuple(dict.fromkeys([*_rules(name), *_HINDI.get(p.text, ())]))
        have = min(noun.cases) if noun.cases else 0
        text = explained(with_words(f"{{p}} के साथ {CASE[case].hi} आती है, पर {{n}} में {CASE_SHORT[have].hi if have else 'दूसरी विभक्ति'} है।",
                                    f"{{p}} takes the {CASE[case].en}, but {{n}} is {CASE_SHORT[have].en if have else 'in another case'}.", p=p.text, n=noun.text), *ids)
        if p.text == "namaH" and 1 in noun.cases or whose and any(w.cases & good for w in c if w not in (p, noun)):
            level = "check"                                  # it may be the wood of the village
        if whose and 6 in good:
            level = "check"
            text = bi(text.hi + " कुछ पुराने ग्रन्थों में षष्ठी भी मिलती है।", text.en + " Some old texts have the genitive too.")
        yield Finding(
            "case.word-frame", level, noun.i, with_words("{p} के साथ गलत विभक्ति", "Wrong case with {p}", p=p.text),
            [with_words("{n} को फिर देखिए।", "Look at {n} again.", n=noun.text),
             with_words("{p} जिस शब्द के साथ आता है, उसकी विभक्ति वही तय करता है। हिन्दी का “का/को/से” यहाँ काम नहीं आता।", "{p} decides the case of the word it goes with. Do not carry the Hindi postposition over.", p=p.text)],
            text, ids or ("case.word-frame",), _relabel(noun, changes), related=(p.i,), confidence=0.96, weight=85)


_HINDI = {w: ("hindi.ke-saath",) for w in _WITH}


def _relabel(noun: W, changes: list[Change]) -> list[Repair]:
    if not changes or changes[-1].first != noun.i:
        return []
    return [Repair(with_words("{n} को {f} कर दीजिए", "Change {n} to {f}", n=noun.text, f=changes[-1].forms[0]), tuple(changes))]


def _preferred(name: str, rule: list[Frame]) -> int:
    return {"alam": 3, "vinA": 3}.get(name, rule[0].cases[0])


def _rules(name: str) -> list[str]:
    return [i for one in _sets(f"{name}.ind", "") or _sets(f"{name[:-1]}s.ind", "") for i in one.rules if library.rule(i)][:2]


def _governed(c: Clause, p: W, before_only: bool) -> W | None:
    """The noun that p stands with: right before it, or right after it."""
    before, after = c.next(p, -1), c.next(p)
    if before is not None and before.breaks or p.breaks:     # a comma between them
        return None
    if before is not None and before.is_nominal and (before.noun or before.pronoun or before.modifier and not before.only(1)) and not before.only(1):
        return before
    if not before_only and after is not None and after.is_nominal and not after.only(1) and (after.noun or after.pronoun):
        return after
    return None


# ------------------------------------------------------------------ mayA paWitam and aham paWitavAn

def _agent_and_object(s: S, c: Clause) -> Iterator[Finding]:
    """ahaM pustakAni paWitam; rAmaH PalaM KAditaH; ahaM BojanaM KAditavyaH: the Hindi "ne" sentence half translated."""
    if c.verb is not None and c.verb.top.entry not in COPULAS or c.verbs > 1:
        return
    for t in c:
        r = t.first(lambda r: r.case == 1 and r.krt in ({"ta"} | GERUNDIVE))
        if r is None or not t.known or not t.modifier or r.derived and r.krt == "ta" or r.krt != "ta" and t.any(lambda x: x.pos == "adj" and not x.krt and x.score > 0.5 * r.score):
            continue
        if not (object_kind(r) == "yes" and needs_object(r)) or two_objects(r) and root(r) not in ("kf", "dfS", "pracC", "nI"):
            continue
        doers = [w for w in c if w is not t and w.only(1) and (w.personal or w.polite or w.animate) and not w.modifier]
        others = [w for w in c.nonfinite if w is not t and w.top.krt and w.top.krt != "ana_noun"]
        if len(doers) != 1 or c.joined or others or any(w.only(3) and w.animate or w.lemma == "yad" for w in c):
            continue
        doer = doers[0]
        if any(w not in (t, doer) and w.top is not None and w.top.krt in PREDICATE and w.only(1) and agree(w, doer) for w in c):
            continue                                         # ahaM parvataM prAptaH ... sevitam: another word speaks of the doer
        things = [w for w in c if w not in (t, doer) and w.known and w.noun and w.cases & {1, 2} and not w.animate and not not_an_object(w)]
        if not things:
            continue
        thing = things[-1]
        if root(r) in _NAMING - {"kf", "dfS", "vid", "jYA", "pracC", "nI", "laB"} or root(r) == "KyA" and thing.i > doer.i:
            continue                                         # puruzaH kAraRaM vyAKyAtaH: "is explained as the cause"
        if r.krt == "ta" and (root(r) in _ACTIVE_TA) and not agree_only_with(t, thing):
            continue
        if r.krt == "ta" and doer.cells(1) & t.cells(1) and thing.only(1):
            continue                                         # apposition: rAmaH rAjA pUjitaH
        cell = next(((x.gender, 1, x.number) for x in thing.rs if x.nominal and x.case in (1, 2)), None)
        if cell is None:
            continue
        instrumental = reform(doer.text, doer.top, case=3)
        same = reform(t.text, r, gender=cell[0], number=cell[2]) if r.members else participle(r, r.krt, *cell)   # keep the an- of anatikramaRIya
        nominative = [f for x in thing.rs if x.nominal and x.case in (1, 2) for f in ([thing.text] if thing.cases >= {1, 2} or thing.only(1) else reform(thing.text, x, case=1))][:1]
        repairs = []
        if instrumental and same and nominative:
            changes = [one(w, f) for w, f in ((doer, instrumental[0]), (thing, nominative[0]), (t, same[0])) if w.text != f]
            repairs.append(Repair(with_words("{a} … {b}: करने वाला तृतीया में, क्रिया वस्तु के साथ", "{a} … {b}: the doer in the instrumental, the verb word matches the thing", a=instrumental[0], b=same[0]), tuple(changes)))
        if r.krt == "ta":
            gender = (doer.top.gender or "m") if not doer.personal else "m"
            active = participle(r, "tavat", gender, 1, doer.top.number)
            accusative = [thing.text] if 2 in thing.cases else []
            if active and accusative:
                repairs.append(Repair(with_words("{a} … {b}: करने वाला प्रथमा में, क्रिया उसी के साथ", "{a} … {b}: the doer in the nominative, the verb word matches the doer", a=doer.text, b=active[0]), (one(t, active[0]),)))
        ids = ("hindi.ne", "voice.ta") if r.krt == "ta" else ("voice.gerundive", "hindi.chahiye")
        yield Finding(
            "voice.ta-agent" if r.krt == "ta" else "voice.gerundive-agent", "check" if s.has("iti") else "error", doer.i,   # with iti the doer may belong to "thinking so"
           
            bi("करने वाले की विभक्ति गलत है", "The doer is in the wrong case"),
            [with_words("{d} और {t} को साथ देखिए।", "Look at {d} and {t} together.", d=doer.text, t=t.text),
             bi("हिन्दी में “मैंने” कहते हैं, “मैं” नहीं। संस्कृत में उस “ने” की जगह क्या आएगा?", "Hindi marks the doer here with “ne”. What marks it in Sanskrit?"),
             with_words("क्रिया का शब्द {t} किससे मेल खाए: करने वाले से, या {o} से?", "Which word should {t} match: the doer, or {o}?", t=t.text, o=thing.text)],
            explained(with_words("{t} का अर्थ है “किया गया”: वह वस्तु ({o}) के बारे में बताता है, {d} के बारे में नहीं।", "{t} means “was done, is to be done”: it speaks of the thing ({o}), not of {d}.", t=t.text, o=thing.text, d=doer.text), *ids),
            ids, repairs, related=(thing.i, t.i), confidence=0.93, weight=90)
        return


def _by_whom(s: S, c: Clause) -> Iterator[Finding]:
    """sItayA PalaM KAditavatI: -tavat speaks of the doer, who is then nominative."""
    if c.verb is not None and c.verb.top.entry not in COPULAS or c.nominatives and any(w.noun and w.only(1) or w.pronoun and 1 in w.cases for w in c) or c.joined:
        return
    t = next((w for w in c if w.known and w.is_nominal and w.top.krt == "tavat" and w.mainly(1)), None)
    doer = next((w for w in c if w.only(3) and w.known and (w.animate or w.personal) and not w.modifier), None)
    if t is None or doer is None or doer.top.number != t.top.number or doer.top.gender not in ("", t.top.gender):
        return
    r = t.top
    thing = next((w for w in c if w.known and w.noun and w.cases == {1, 2}), None)
    repairs = [Repair(with_words("{d} को {f} कर दीजिए", "Change {d} to {f}", d=doer.text, f=f), (one(doer, f),)) for f in reform(doer.text, doer.top, case=1)[:1]]
    if thing is not None:
        y = thing.first(lambda y: y.case == 1)
        repairs += [Repair(with_words("या {t} को {f} कर दीजिए", "Or change {t} to {f}", t=t.text, f=f), (one(t, f),)) for f in participle(r, "ta", *y.cell)[:1]]
    yield Finding(
        "voice.tavat-agent", "check", doer.i, bi("करने वाले की विभक्ति", "The case of the doer"),
        [with_words("{d} और {t} को साथ देखिए।", "Look at {d} and {t} together.", d=doer.text, t=t.text)],
        explained(with_words("{t} करने वाले के बारे में बताता है, इसलिए करने वाला प्रथमा में होना चाहिए।", "{t} speaks of the doer, so the doer should be nominative.", t=t.text), "voice.tavat"), ("voice.tavat", "hindi.ne"), repairs, related=(t.i,), confidence=0.85, weight=70)


def _object_of_ta(s: S, c: Clause) -> Iterator[Finding]:
    """mAM mahatI nadI dfzwA; nfpatiM DanaM dattam: with "was seen, was given" the doer is in the instrumental."""
    if c.verb is not None or c.joined or not s.simple:
        return
    t = next((w for w in c if w.known and w.modifier and w.top.krt in ({"ta"} | GERUNDIVE) and 1 in w.cases and w.cases <= {1, 2}), None)
    if t is None or not needs_object(t.top) or two_objects(t.top) and root(t.top) != "dfS" or t.top.derived or root(t.top) in _ACTIVE_TA or any(w is not t for w in c.nonfinite) or any(3 in w.cases for w in c):
        return
    who = [w for w in c if w is not t and w.known and w.only(2) and (w.personal or w.noun and w.animate) and not _taken(c, w)]
    things = [w for w in c if w is not t and w not in who and w.noun and 1 in w.cases and agree(w, t)]
    if len(who) != 1 or len(things) != 1 or agree(who[0], t):
        return
    w = who[0]
    good = reform(w.text, w.top, case=3)
    yield Finding(
        "voice.ta-agent", "check", w.i, bi("करने वाले की विभक्ति", "The case of the doer"),
        [with_words("{w} … {t}: किसने?", "{w} … {t}: by whom?", w=w.text, t=t.text), bi("हिन्दी के “ने” की जगह यहाँ कौन-सी विभक्ति आती है?", "Which case says “by” here?")],
        explained(with_words("{t} का अर्थ है “किया गया” जैसा; यदि {w} ने यह किया, तो {w} को तृतीया चाहिए।", "{t} means “was … -ed”; if {w} did it, {w} needs the instrumental.", t=t.text, w=w.text), "voice.ta"), ("voice.ta", "2.3.18"),
        [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f), (one(w, f),)) for f in good[:1]], related=(t.i,), confidence=0.85, weight=72)


# 2.3.51 to 2.3.59 and the frames: with these the thing itself may stand in the genitive. Those that hear, taste or are sated are left out too.
_OF_IT = frozenset({"smf", "i", "day", "IS", "jYA", "kf", "ruj", "BaYj", "nAT", "jas", "han", "naw", "kraT", "piz", "hf", "paR", "div", "Sru", "pA", "aS", "Buj", "tfp", "dA", "yam"})


def _genitive_object(s: S, c: Clause) -> Iterator[Finding]:
    """grAmasya rakzanti, as Hindi has "of the village": only a question, for the thing itself may have been left unsaid."""
    v = c.verb
    w = c.next(v, -1) if v is not None else None
    if v is None or w is None or not s.simple or v is not c.words[-1] or v.top.voice != "active" or not v.known or v.presumed or c.nonfinite or root(v.top) in _OF_IT:
        return
    if not (w.known and w.noun and w.animate is False and w.only(6)) or not needs_object(v.top) or any(2 in x.cases for x in c) or s.has("iti", "iva"):
        return
    if any(6 in f.cases for one in _sets(v.top.entry, v.top.derived) for f in one.frames):
        return
    changes = []
    for x in phrase(c, w):
        y = x.first(lambda y: y.case == 6)
        new = reform(x.text, y, case=2) if y else []
        if new:
            changes.append(one(x, new[0]))
    yield Finding(
        "case.object", "check", w.i, with_words("{w}: किसका, या किसको?", "{w}: whose, or whom?", w=w.text),
        [with_words("{v} को देखिए: काम सीधे किस पर हो रहा है?", "Look at {v}: what does it act on?", v=v.text),
         bi("हिन्दी में “गाँव की रक्षा करते हैं” कहते हैं। संस्कृत में वहाँ एक ही क्रिया है, और गाँव उसका कर्म है।", "Hindi says “do the guarding of the village”. Sanskrit has one verb there, and the village is its object.")],
        explained(with_words("{w} का अर्थ है “... का”। जिस पर {v} का काम होता है, वह द्वितीया में आता है। यदि कहना था “उसका कुछ”, तो वह शब्द भी लिखिए।",
                             "{w} means “of …”. What {v} acts on takes the accusative. If you meant something belonging to it, write that word too.", w=w.text, v=v.text), "case.object"),
        ("case.object", "2.3.2"), _relabel(w, changes), related=(v.i,), confidence=0.8, weight=62)


def _second_nominative(s: S, c: Clause) -> Iterator[Finding]:
    """SizyaH guruH anugacCati; KagAH vfkzaH upaviSanti: two words in the nominative, and only one can be the doer."""
    v = c.verb
    if v is None or not s.simple or c.joined or v.presumed or v.top.voice != "active" or v.top.person != 3 or not v.known or v.top.entry in COPULAS or c.nonfinite or s.has("iti", "iva", "yaTA", "nAma"):
        return
    named = [w for w in c if w.only(1) and w.known and w.is_nominal and not w.pronoun]
    if len(named) != 2 or any(w.modifier or not w.noun or w.top.members or w.top.pos == "name" for w in named) or named[0].i > v.i or named[0].breaks:
        return
    first, second = named
    objects = any(2 in w.cases for w in c)
    goes = not objects and needs_object(v.top)
    if not goes and not (first.animate and second.animate is False and first.top.number != second.top.number):
        return
    good = reform(second.text, second.top, case=2) if goes else []
    yield Finding(
        "case.object", "check", second.i, bi("प्रथमा में दो शब्द", "Two words in the nominative"),
        [with_words("{a} और {b}: इनमें काम कौन कर रहा है?", "{a} and {b}: which of them is doing it?", a=first.text, b=second.text), with_words("दूसरे का इस काम से क्या सम्बन्ध है?", "What has the other to do with the action?")],
        explained(with_words("प्रथमा करने वाले के लिए है। {b} पर काम हो रहा है, या वह जगह है, तो उसका रूप बदलेगा। दोनों एक ही के नाम हों तो वाक्य ठीक है।", "The nominative is for the doer. If {b} is acted on, or is the place, its form changes. If both name the same one, the sentence is right.", b=second.text), "case.2"),
        ("case.2", "2.3.2"), [Repair(with_words("{b} को {f} कर दीजिए", "Change {b} to {f}", b=second.text, f=f), (one(second, f),)) for f in good[:1]], related=(first.i, v.i), confidence=0.7, weight=50)


def agree_only_with(t: W, thing: W) -> bool:
    return bool({(g, n) for g, _, n in t.cells(1)} & {(g, n) for g, _, n in thing.cells()})


# ------------------------------------------------------------------ the passive

def _passive(s: S, c: Clause) -> Iterator[Finding]:
    v = c.verb
    if v is None or c.verbs != 1 or not v.all(lambda r: not r.finite or r.voice == "passive") or not v.known:
        return
    r = v.first(lambda r: r.finite)
    strict = [w for w in c.strict if w.known and not w.modifier]
    kind = object_kind(r)
    if any(w.any(lambda x: x.krt == "tum") for w in c):      # sA cintayituM na Sakyate: the thing is the subject
        return
    if root(r) == "vid":                                     # BayaM vidyate: "there is"
        return
    if kind == "no" and not r.derived:
        yield from _impersonal(s, c, v, r, strict)
        return
    if kind != "yes" or not needs_object(r) or two_objects(r) and root(r) not in ("kf", "dfS", "laB"):
        return
    doers = [w for w in strict if w.personal or w.polite or w.animate]
    things = [w for w in c if w is not v and w not in doers and w.known and w.noun and w.cases & {1, 2} and w.cases <= {1, 2} and not not_an_object(w) and w.animate is not True]
    if len(doers) == 1 and len(things) == 1 and not r.derived and not c.joined and not any(w.only(3) and w.animate for w in c) and not things[0].only(1):
        yield _passive_doer(c, v, r, doers[0], things[0])
        return
    if not strict and not c.nominatives:
        objects = [w for w in things if w.only(2)]
        if len(objects) == 1 and any(w.only(3) for w in c):
            w = objects[0]
            changes = []
            for x in phrase(c, w):
                y = x.first(lambda y: y.case == 2)
                new = reform(x.text, y, case=1) if y else []
                if new:
                    changes.append(one(x, new[0]))
            yield Finding(
                "voice.passive-object", "error", w.i, bi("कर्मवाच्य में वस्तु प्रथमा में आती है", "In the passive the thing stands in the nominative"),
                [with_words("{v} में “… जाता है” का भाव है।", "{v} says “is … -ed”.", v=v.text), with_words("तब {w} वाक्य का कर्ता जैसा शब्द है। उसकी विभक्ति क्या होगी?", "Then {w} is what the sentence is about. Which case is that?", w=w.text)],
                explained(with_words("{v} कर्मवाच्य है, इसलिए {w} प्रथमा में होना चाहिए, द्वितीया में नहीं।", "{v} is passive, so {w} must be nominative, not accusative.", v=v.text, w=w.text), "voice.passive"),
                ("voice.passive", "2.3.1"), _relabel(w, changes), related=(v.i,), confidence=0.93, weight=84)


def _passive_doer(c: Clause, v: W, r: R, doer: W, thing: W) -> Finding:
    instrumental = reform(doer.text, doer.top, case=3)
    y = next(x for x in thing.rs if x.nominal and x.case in (1, 2))
    nominative = [thing.text] if 1 in thing.cases else reform(thing.text, y, case=1)
    passive = conjugate(r, person=3, number=y.number)
    active = conjugate(r, voice="active", person=doer.top.person or {"asmad": 1, "yuzmad": 2}.get(doer.top.lemma, 3), number=doer.top.number)
    repairs = []
    if instrumental and nominative and passive:
        changes = [one(w, f) for w, f in ((doer, instrumental[0]), (thing, nominative[0]), (v, passive[0])) if w.text != f]
        repairs.append(Repair(with_words("{d} को {f} कर दीजिए", "Change {d} to {f}", d=doer.text, f=instrumental[0]), tuple(changes)))
    if active and 2 in thing.cases:
        repairs.append(Repair(with_words("या सीधा कहिए: {f}", "Or say it actively: {f}", f=active[0]), (one(v, active[0]),)))
    return Finding(
        "voice.passive-agent", "error", doer.i, bi("कर्मवाच्य में करने वाला तृतीया में आता है", "In the passive the doer takes the instrumental"),
        [with_words("{v} का अर्थ है “… जाता है”।", "{v} means “is … -ed”.", v=v.text),
         with_words("{d} यह काम करता है, उस पर काम नहीं होता। “के द्वारा” कैसे कहेंगे?", "{d} does it; nothing is done to {d}. How do you say “by”?", d=doer.text)],
        explained(with_words("{v} कर्मवाच्य है: {t} प्रथमा में ठीक है, पर {d} को तृतीया चाहिए।", "{v} is passive: {t} may stay nominative, but {d} needs the instrumental.", v=v.text, t=thing.text, d=doer.text), "voice.passive"),
        ("voice.passive", "2.3.18"), repairs, related=(v.i, thing.i), confidence=0.94, weight=88)


def _impersonal(s: S, c: Clause, v: W, r: R, strict: list[W]) -> Iterator[Finding]:
    """asmABiH Asyante; BavAn upaviSyatAm."""
    doers = [w for w in strict if w.personal or w.polite or w.animate]
    if len(doers) == 1 and not c.joined:
        d = doers[0]
        instrumental = reform(d.text, d.top, case=3)
        single = conjugate(r, person=3, number=1)
        if not instrumental or not single:
            return
        changes = [one(d, instrumental[0])] + ([one(v, single[0])] if single[0] != v.text and v.top.number != 1 else [])
        active = conjugate(r, voice="active", person={"asmad": 1, "yuzmad": 2}.get(d.top.lemma, 3), number=d.top.number)
        repairs = [Repair(with_words("{d} को {f} कर दीजिए", "Change {d} to {f}", d=d.text, f=instrumental[0]), tuple(changes))]
        if active:
            repairs.append(Repair(with_words("या सीधा कहिए: {f}", "Or say it actively: {f}", f=active[0]), (one(v, active[0]),)))
        yield Finding(
            "voice.impersonal-agent", "error", d.i, bi("यहाँ करने वाला तृतीया में आता है", "Here the doer takes the instrumental"),
            [with_words("{v} का रूप देखिए: क्या वह “बैठता है” है या “बैठा जाता है”?", "Look at the form {v}: is it “sits”, or “it is sat”?", v=v.text),
             with_words("ऐसी क्रिया के साथ {d} किस विभक्ति में आएगा?", "Which case must {d} take with such a verb?", d=d.text)],
            explained(with_words("{v} भाववाच्य है, इसलिए {d} प्रथमा में नहीं रह सकता।", "{v} is the impersonal form, so {d} cannot stay in the nominative.", v=v.text, d=d.text), "voice.impersonal"),
            ("voice.impersonal", "2.3.18"), repairs, related=(v.i,), confidence=0.93, weight=88)
    elif not c.nominatives and all(r.number != 1 for r in v.rs if r.finite):
        single = conjugate(r, person=3, number=1)
        yield Finding(
            "voice.impersonal-number", "error", v.i, bi("यह क्रिया यहाँ सदा एकवचन में रहती है", "Here the verb is always singular"),
            [with_words("{v} का वचन देखिए।", "Look at the number of {v}.", v=v.text)],
            explained(with_words("{v} बहुवचन या द्विवचन है।", "{v} is not singular.", v=v.text), "voice.impersonal"),
            ("voice.impersonal",), [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in single[:1]],
            confidence=0.93, weight=84)


# ------------------------------------------------------------------ the case a verb calls for

def _frames(s: S, c: Clause) -> Iterator[Finding]:
    v = c.verb
    if v is None or c.verbs != 1 or not v.known or v.top.voice != "active":
        return
    if v.any(lambda r: r.nominal and r.score > 0.5 * v.top.score and not (r.krt == "at" and r.case == 7 and s.simple)):
        return
    if not c.nonfinite:
        yield from _two_accusatives(c, v)
    r = v.top
    sets = _sets(r.entry, r.derived)
    if not sets or any(one.basis == "unknown" for one in sets):
        return
    frames = [f for one in sets for f in one.frames if f.role != "agent"]
    listed = all(one.basis == "listed" for one in sets)
    allowed = {case for f in frames for case in f.cases}
    ruled = {case for f in frames if f.status == "rule" for case in f.cases}
    yield from _goal(c, v, frames, listed)
    if c.nonfinite:
        return
    nouns = [w for w in c if w is not v and w.known and w.is_nominal and (w.noun or w.pronoun or w.personal) and not not_an_object(w) and not _taken(c, w)]
    accusatives = [w for w in nouns if w.only(2) or r.lemma == "ruc" and w.cases == {1, 2} and any(x is not w and x.only(1) and x.noun and w.animate is not True for x in c)]
    wanted = next((f for f in frames if f.status == "rule" and f.role in ("recipient", "source", "other") and f.cases[0] != 2 and (f.required or len(frames) < 4)), None)
    where = next((f for f in frames if f.status == "rule" and f.role == "place" and f.cases[0] == 7), None)
    if accusatives and accusatives[0].animate is False and where is not None and wanted is not None and wanted.role != "source":
        wanted = where                                       # vfkzaM tizWati: "in the tree" before "for the tree"
    if 2 not in allowed and listed and wanted and accusatives and object_kind(r) == "no":
        own = accusatives[0].lemma[:2] == root(r)[:2]        # vfttiM vartante: "live a life", an object of its own kind
        yield from _wrong_object(c, v, accusatives[0], wanted, "error" if not own and (accusatives[0].noun or accusatives[0].personal) else "check")
        return
    give = next((f for f in frames if f.role == "recipient" and f.required and f.status == "rule" and 2 not in {x for g in frames if g.role == "recipient" for x in g.cases}), None)
    if give and 2 in allowed and not two_objects(r) and not any(w.cases & {x for g in frames if g.role == "recipient" for x in g.cases} for w in nouns):
        things = [w for w in nouns if w.cases <= {1, 2} and 2 in w.cases]
        person = [w for w in accusatives if w.animate or w.personal]
        rest = [w for w in things if w not in person]
        if len(person) == 1 and rest:
            yield from _wrong_object(c, v, person[0], give, "error" if any(w.animate is False for w in rest) else "check")     # dadO putraM BImaM nAma
            return
    if listed:
        yield from _unexpected(c, v, nouns, frames, allowed, ruled)


def _taken(c: Clause, w: W) -> bool:
    """The noun belongs to a preposition beside it."""
    return any(x is not None and x.indeclinable and _sets(x.top.entry, "") for x in (c.next(w), c.next(w, -1)))


def _wrong_object(c: Clause, v: W, w: W, frame: Frame, level: str) -> Iterator[Finding]:
    case = frame.cases[0]
    changes = []
    for x in phrase(c, w):
        y = x.first(lambda y: y.case == w.top.case) or x.top
        new = reform(x.text, y, case=case)
        if new:
            changes.append(one(x, new[0]))
    subject = next((x for x in c if x.only(1) and x.noun and x.animate), None)
    repairs = _relabel(w, changes)
    if subject is not None and v.top.lemma in ("ruc", "svad") and w.animate is not True:   # devadattaH modakaM rocate
        experiencer, liked = reform(subject.text, subject.top, case=case), reform(w.text, w.top, case=1)
        if experiencer and liked:
            repairs = [Repair(with_words("{a} … {b}", "{a} … {b}", a=experiencer[0], b=liked[0]), (one(subject, experiencer[0]), one(w, liked[0])))]
            w = subject
    ids = tuple(i for one in _sets(v.top.entry, v.top.derived) for i in one.rules if library.rule(i))[:2]
    have = min(w.cases) if w.cases else w.top.case
    yield Finding(
        "case.verb-frame", level, w.i, with_words("{v} के साथ विभक्ति ठीक नहीं", "Wrong case with {v}", v=v.text),
        [with_words("{w} को फिर देखिए।", "Look at {w} again.", w=w.text),
         bi(f"विभक्ति की बात है। पूछिए: {frame.question.hi}", f"It is about the case. Ask: {frame.question.en}")],
        explained(with_words(f"{{v}} के साथ इस शब्द में {CASE[case].hi} आती है, पर {{w}} में {CASE_SHORT[have].hi} है।",
                             f"With {{v}} this word takes the {CASE[case].en}, but {{w}} is {CASE_SHORT[have].en}.", v=v.text, w=w.text), *ids),
        ids or ("case.verb-frame",), repairs, related=(v.i,), confidence=0.94, weight=82)


# The case a Hindi postposition suggests, and the cases it is confused with.
_CONFUSED = {3: {5, 4, 7, 2, 6}, 5: {3, 2, 4}, 7: {4, 2, 6}, 6: {2, 3, 5, 7}}


def _unexpected(c: Clause, v: W, nouns: list[W], frames: list[Frame], allowed: set[int], ruled: set[int]) -> Iterator[Finding]:
    """gurave biBeti, corEH biBeti: permitted by nobody, but an oblique noun may always be an adjunct, so only a question."""
    wanted = [f for f in frames if f.status == "rule" and f.role in ("recipient", "source", "companion") or f.status == "rule" and f.role in ("other", "object") and (f.required or f.cases[0] != 2)]
    ruling = wanted
    wanted = [f for f in wanted if not any(w.cases & {x for g in frames if g.role == f.role for x in g.cases} for w in nouns)]
    for w in nouns:
        if c.has("saha") and w.only(3) or w.modifier or len(w.likely) != 1 or not (w.animate or w.personal or w.lemma in ("sarva", "anya") and w.all(lambda r: r.gender != "n")):
            continue
        have = next(iter(w.likely))
        if have == 3 and (v.any(lambda r: r.voice == "passive") or v.text in conjugate(v.top, voice="passive")):
            continue                                         # bAlakena aDIyate: "is studied by the boy" looks the same
        if have in (1, 8, 6) or have in ruled or w.pronoun and any(x is not w and x.is_nominal and agree(w, x) for x in c):
            continue
        roles = {f.role for f in frames if have in f.cases}
        if have in allowed and roles != {"content"}:         # "content" is what is said or done, not the person
            yield from _only_in_texts(c, v, w, [f for f in ruling if f.role in roles], have)
            continue
        fits = [f for f in wanted if f.cases[0] in _CONFUSED.get(have, ()) or have == 2]
        if not fits or have == 2 and object_kind(v.top) == "yes" and roles != {"content"}:
            continue
        f = next((f for f in fits if f.required), fits[0])
        for found in _wrong_object(c, v, w, f, "check"):
            found.confidence = 0.75
            found.weight = 40
            found.explain = bi(found.explain.hi + " यदि यहाँ कोई और बात कहनी थी (साथ, साधन, समय), तो इसे रहने दीजिए।",
                               found.explain.en + " If you meant something else here (together with, by means of, when), leave it.")
            yield found
        return


def _only_in_texts(c: Clause, v: W, w: W, wanted: list[Frame], have: int) -> Iterator[Finding]:
    """Sizye kruDyati: old texts have it, the grammar gives another case. Both views are told."""
    if not wanted:
        return
    for found in _wrong_object(c, v, w, wanted[0], "check"):
        found.title = with_words("{v} के साथ दो मत हैं", "Two views on the case with {v}", v=v.text)
        found.explain = bi(f"{found.explain.hi} पुराने ग्रन्थों में {CASE_SHORT[have].hi} भी मिलती है, इसलिए इसे गलती नहीं कह सकते।",
                           f"{found.explain.en} Old texts have the {CASE_SHORT[have].en} too, so it is not a mistake.")
        found.confidence, found.weight = 0.5, 35
        yield found


def _two_accusatives(c: Clause, v: W) -> Iterator[Finding]:
    """mohanaH BikzukaM DanaM yacCati; mAtA mAM dugDaM pibati: only a few verbs take a person and a thing in the accusative."""
    r = v.top
    if c.has("SaraRam"):                                     # tvAM SaraRaM vraje: a fixed phrase
        return
    person = [w for w in c if w is not v and w.known and w.text != "mA" and w.only(2) and (w.noun or w.personal) and w.animate is not False and w.all(lambda r: r.gender != "n") and not _taken(c, w)]
    things = [w for w in c if w is not v and w not in person and w.known and 2 in w.cases and w.cases <= {1, 2} and w.substantive and w.animate is not True and not not_an_object(w)]
    if object_kind(r) == "no" or two_objects(r) or len(person) != 1 or len(things) != 1 or c.joined or not person[0].personal and agree(person[0], things[0]):
        return
    if v.top.person == 3 and not any(1 in x.cases for x in c if x not in (v, person[0], things[0])):
        return                                               # vidyA naraM punAti: the "thing" is the doer
    w = person[0]
    repairs: list[Repair] = []
    if root(r) in _GIVING | _TELLING:
        repairs = [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f), (one(w, f),)) for f in reform(w.text, w.top, case=4)[:1]]
    elif root(r) in _MADE_TO and not r.derived and r.verb:
        made = conjugate(replace(r, verb=r.verb.model_copy(update={"derived": "causative"}), derived="causative"), any_pada=True)
        repairs = [Repair(with_words("किसी से करवाना हो तो {f}", "For making someone do it: {f}", f=f), (one(v, f),)) for f in made[:1]]
    yield Finding(
        "case.two-objects", "check", w.i, bi("दो “को” वाले शब्द", "Two words in the accusative"),
        [with_words("{a} और {b}: दोनों द्वितीया में हैं।", "{a} and {b} are both accusative.", a=w.text, b=things[0].text), with_words("{v} का काम किस पर हो रहा है, और किसके लिए?", "{v}: what is acted on, and for whom?", v=v.text)],
        explained(with_words("{v} के साथ एक ही वस्तु द्वितीया में आती है। {w} का सम्बन्ध साफ़ नहीं है।", "{v} takes one thing in the accusative. It is not clear how {w} belongs here.", v=v.text, w=w.text), "case.2"),
        ("case.4", "case.2") if root(r) in _GIVING else ("case.2", "verb.causative"), repairs, related=(things[0].i, v.i), confidence=0.8, weight=66)


_GIVING = frozenset({"yam", "dA", "diS", "darS", "ruc", "arp"})
_TELLING = frozenset({"liK", "kaT", "prez", "vac", "hf", "nI", "kf", "pac"})     # for somebody
_MADE_TO = frozenset({"pA", "aS", "paW", "Sru", "jYA", "buD"})   # their causatives take both (1.4.52)


def _not_the_doer(s: S, c: Clause) -> Iterator[Finding]:
    """siMhena SfgAlam apfcCat (Hindi ne); mahyaM pratidinaM liKet (Hindi mujhe ... chahiye): an active verb without a doer."""
    v = c.verb
    if v is None or c.verbs != 1 or not s.simple or not v.known or v.top.voice != "active" or v.top.person != 3 or c.nominatives or c.joined or c.nonfinite:
        return
    must = v.all(lambda r: not r.finite or r.lakara == "vidhilin")
    past = v.all(lambda r: not r.finite or r.lakara in ("lan", "lun", "lit"))
    case = 4 if must else 3 if past else 0
    doer = next((w for w in c if case and w.only(case) and w.known and (w.personal if must else w.animate) and not w.modifier), None)
    if doer is None or c.at(doer) != 0 or past and (object_kind(v.top) != "yes" or not any(2 in w.cases for w in c)) or doer.top.number not in {r.number for r in v.rs if r.finite}:
        return
    good = reform(doer.text, doer.top, case=1)
    person = {"asmad": 1, "yuzmad": 2}.get(doer.lemma, 3)
    verb = conjugate(v.top, person=person, number=doer.top.number) if person != 3 else []
    changes = tuple(one(w, f) for w, f in ((doer, good[:1]), (v, verb[:1])) for f in f)
    rules = ("hindi.chahiye", "tense.vidhilin") if must else ("hindi.ne", "case.1")
    yield Finding(
        "hindi.doer", "check", doer.i, bi("करने वाला कौन है?", "Who is the doer?"),
        [with_words("{v} किसने किया? उसकी विभक्ति देखिए।", "Who does {v}? Look at the case of that word.", v=v.text), bi("हिन्दी के “मुझे … चाहिए” और “शेर ने” में करने वाला अलग रूप में आता है। क्या संस्कृत की यह क्रिया भी वैसा चाहती है?", "Hindi marks the doer in “mujhe … chāhie” and “sher ne”. Does this Sanskrit verb want that?")],
        explained(with_words(f"{{v}} के साथ करने वाला प्रथमा में आता है, पर {{d}} {CASE_SHORT[case].hi} में है। यह तभी ठीक है जब करने वाला कोई और हो।", f"With {{v}} the doer is nominative, but {{d}} is {CASE_SHORT[case].en}. It is right only if somebody else is the doer.", v=v.text, d=doer.text), *rules),
        rules, [Repair(with_words("{d} को {f} कर दीजिए", "Change {d} to {f}", d=doer.text, f=good[0]), changes)] if good else [], related=(v.i,), confidence=0.8, weight=60)


def _goal(c: Clause, v: W, frames: list[Frame], listed: bool) -> Iterator[Finding]:
    """vidyAlaye gacCati."""
    places = [f for f in frames if f.role == "place"]
    if root(v.top) in ("DAv", "car", "aw", "Bram", "dru"):   # udyAne DAvati: "runs about in the garden"
        return
    if not listed or not any(set(f.cases) >= {2, 4} and f.status == "rule" for f in places):
        return
    if any(w.cases & {2, 4} and w.noun and not not_an_object(w) for w in c if w is not v):
        return
    where = [w for w in c if w.only(7) and w.noun and not w.animate and not not_an_object(w) and not (w.topics() & {"time"})]
    if len(where) != 1 or any(w.modifier and w.cases & {7} and w.top.krt for w in c) or c.next(where[0]) is not v and c.at(where[0]) != len(c) - 1:
        return
    w = where[0]
    changes = []
    for x in phrase(c, w):
        y = x.first(lambda y: y.case == 7)
        new = reform(x.text, y, case=2) if y else []
        if new:
            changes.append(one(x, new[0]))
    yield Finding(
        "case.goal", "check", w.i, bi("जहाँ जाना है, उसकी विभक्ति", "The case of the place you go to"),
        [with_words("{w} को फिर देखिए।", "Look at {w} again.", w=w.text),
         bi("क्या यह वह जगह है जहाँ जाना है, या वह जगह जिसके भीतर चलना है?", "Is this where one is going, or the place inside which one walks about?")],
        explained(with_words("{w} का अर्थ है “… में”। जाने की जगह के लिए पाणिनि दूसरी या चौथी विभक्ति बताते हैं।", "{w} means “in …”. For the place one goes to, Pāṇini gives the accusative or the dative.", w=w.text), "case.goal"),
        ("case.goal", "2.3.12"), _relabel(w, changes), related=(v.i,), confidence=0.85, weight=50)


# ------------------------------------------------------------------ the object left in the nominative

def _object_as_subject(s: S, c: Clause) -> Iterator[Finding]:
    """SikzakaH SizyAH paSyati: two nominatives, and nothing in the accusative for a verb that needs it."""
    v = c.verb
    if v is None or c.verbs != 1 or v.top.voice != "active" or not v.known or not needs_object(v.top) or c.joined or not c.alone:
        return
    if any(w.cases & {2} for w in c if w is not v) or any(w.text == "iti" for w in s.words) or c.nonfinite:
        return
    strict = [w for w in c.strict if w.known and not w.modifier and not w.any(lambda r: r.nominal and is_modifier(r) and r.score > 0.4 * w.top.score)]
    if len(strict) != 2:
        return
    slots = {(r.person, r.number) for r in v.rs if r.finite}

    def fits(w: W) -> bool:
        person = {"asmad": 1, "yuzmad": 2}.get(w.top.lemma, 3)
        return any((person, r.number) in slots for r in w.rs if r.case == 1)

    good = [w for w in strict if fits(w)]
    if len(good) == 1:
        w = next(x for x in strict if x is not good[0])
        level, sure = "error", 0.93
    elif len(good) == 2 and strict[0].animate and strict[1].animate is False:
        w, level, sure = strict[1], "check", 0.7
    else:
        return
    if w.pronoun or w.lemma == good[0].lemma:
        return
    changes = []
    for x in phrase(c, w):
        y = x.first(lambda y: y.case == 1)
        new = reform(x.text, y, case=2) if y else []
        if new:
            changes.append(one(x, new[0]))
    yield Finding(
        "case.object", level, w.i, bi("जिस पर काम हो, वह द्वितीया में", "The thing acted on takes the accusative"),
        [with_words("{w} को फिर देखिए।", "Look at {w} again.", w=w.text),
         with_words("{v}: कौन? और किसको? दोनों का रूप एक जैसा नहीं हो सकता।", "{v}: who? and whom or what? The two cannot look alike.", v=v.text)],
        explained(with_words("{g} करने वाला है, इसलिए {w} वह है जिस पर काम हो रहा है। उसे द्वितीया चाहिए।", "{g} is the doer, so {w} is what is acted on, and needs the accusative.", g=good[0].text, w=w.text), "case.2"),
        ("case.2", "2.3.2"), _relabel(w, changes), related=(good[0].i, v.i), confidence=sure, weight=72)
