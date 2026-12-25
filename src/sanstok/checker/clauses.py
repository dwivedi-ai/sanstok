"""The sentence as a whole: words that may not come first, negation, two verbs, who ... he, iti, and nouns without an ending.
Notes 07 sections 2 to 9."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace

from .. import dictionary, forms
from .finding import Change, Finding, Repair, one
from .government import object_kind, root
from .morph import conjugate, nonfinite, participle, reform
from .say import CASE, CASE_SHORT, bi, explained, with_words
from .words import COPULAS, NEVER_FIRST, PREDICATE, SAYING, Clause, S, W, agree, entry_count, entry_genders, phrase, readings

_SHORT = {"me": ("mama", "mahyam"), "te": ("tava", "tuByam"), "naH": ("asmAkam", "asmAn"), "vaH": ("yuzmAkam", "yuzmAn"), "nO": ("AvayoH", "AvAm"),
          "vAm": ("yuvayoH", "yuvAm"), "tvA": ("tvAm",), "mA": ("mAm",)}
_WANTS_TUM = frozenset({"iz", "Sak", "arh", "AraB", "praBU", "jYA", "yat", "utsah"})


def check(s: S) -> Iterator[Finding]:
    yield from _first(s)
    yield from _negation(s)
    yield from _past_with_sma(s)
    yield from _two_verbs(s)
    yield from _who_he(s)
    yield from _quotation(s)
    yield from _question_word_as_when(s)
    for c in s.clauses:
        yield from _bare(s, c)
        yield from _bare_beside(c)
        yield from _having_done(s, c)
        yield from _comparison(s, c)
        yield from _infinitive(s, c)
        yield from _and(s, c)
        yield from _calling(c)
        yield from _past_without_a(s, c)
        yield from _on_a_day(s, c)
        yield from _still_doing(s, c)
        yield from _when_he_had(s, c)
    yield from _two_yous(s)
    yield from _if_it_had(s)


# ------------------------------------------------------------------ words that cannot open a sentence

def _first(s: S) -> Iterator[Finding]:
    w = s.words[0]
    if len(s.words) < 2 or w.breaks:
        return
    level = "error" if w.text not in ("vA", "vaH") or any(x.is_finite for x in s.words) else "check"     # grammars begin so: vA Candasi (5.3.13); vaH viDUnane (7.3.38)
    if w.text in NEVER_FIRST and w.indeclinable and w.end < s.words[1].start:   # not vA-Sabda, "the word vA"
        second = s.words[1]
        forms = (second.text, w.text)
        repairs = [Repair(with_words("{w} को पहले शब्द के बाद रखिए", "Put {w} after the first word", w=w.text), (Change(0, 1, forms),))]
        instead = {"tu": "kintu", "cet": "yadi", "vA": "aTavA", "hi": "yataH"}.get(w.text)
        if instead:
            more = Repair(with_words("या {f} से शुरू कीजिए", "Or begin with {f}", f=instead), (one(w, instead),))
            repairs = [more, *repairs] if w.text == "cet" else [*repairs, more]
        yield Finding(
            "order.clitic", level, 0, with_words("{w} वाक्य के शुरू में नहीं आता", "{w} cannot begin a sentence", w=w.text),
            [bi("पहला शब्द देखिए।", "Look at the first word."), bi("यह छोटा शब्द किसी दूसरे शब्द के सहारे ही चलता है। उसे कहाँ रखें?", "This little word must lean on another. Where could it go?")],
            explained(bi("", ""), "order.clitic"), ("order.clitic",), repairs, confidence=0.95, weight=78)
    elif w.text in ("te", "me") and s.words[1].text == "namaH" and len(s.words) == 2:
        full = _SHORT[w.text]
        yield Finding(
            "order.pronoun-clitic", "check", 0, with_words("{w} वाक्य के शुरू में नहीं आता", "{w} cannot begin a sentence", w=w.text),
            [bi("“नमस्ते” में {} कहाँ है?".replace("{}", "“ते”"), "Where does “te” stand in “namaste”?")],
            explained(bi("", ""), "order.pronoun-clitic"), ("order.pronoun-clitic", "8.1.17"),
            [Repair(with_words("{a} {b} लिखिए", "Write {a} {b}", a="namaH", b=w.text), (Change(0, 1, ("namaH", w.text)),))], confidence=0.8, weight=60)
    elif w.text in _SHORT and w.any(lambda r: r.lemma in ("asmad", "yuzmad")) and not w.any(lambda r: r.lemma not in ("asmad", "yuzmad") and r.score > 0.02):
        full = _SHORT[w.text]
        case = {r.case for r in w.rs}
        after = s.words[1]
        order = full if not (4 in case and after.is_finite) else full[::-1]
        repairs = [Repair(with_words("{w} की जगह {f} लिखिए", "Write {f} for {w}", w=w.text, f=f), (one(w, f),)) for f in order[:2]]
        repairs.insert(1, Repair(with_words("या {w} को पहले शब्द के बाद रखिए", "Or put {w} after the first word", w=w.text), (Change(0, 1, (after.text, w.text)),)))
        yield Finding(
            "order.pronoun-clitic", level, 0, with_words("{w} वाक्य के शुरू में नहीं आता", "{w} cannot begin a sentence", w=w.text),
            [bi("पहला शब्द देखिए।", "Look at the first word."), with_words("{w} छोटा रूप है। वाक्य के शुरू में पूरा रूप चाहिए।", "{w} is a short form. At the head of a sentence the full form is needed.", w=w.text)],
            explained(bi("", ""), "order.pronoun-clitic"), ("order.pronoun-clitic", "8.1.17"), repairs, confidence=0.95, weight=78)
    elif w.text in ("eva", "iva", "Kalu", "kila") and w.indeclinable:
        yield Finding(
            "order.particle", "check", 0, with_words("{w} प्रायः किसी शब्द के बाद आता है", "{w} usually follows a word", w=w.text),
            [bi("पहला शब्द देखिए।", "Look at the first word.")],
            explained(with_words("{w} जिस शब्द पर ज़ोर देता है, उसके ठीक बाद आता है।", "{w} stands right after the word it colours.", w=w.text), "order.emphasis"), ("order.emphasis",),
            [Repair(with_words("{w} को पहले शब्द के बाद रखिए", "Put {w} after the first word", w=w.text), (Change(0, 1, (s.words[1].text, w.text)),))], confidence=0.8, weight=50)


# ------------------------------------------------------------------ na and mA

def _negation(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        mA = next((w for w in c if w.text == "mA" and not w.is_nominal), None)
        for v in c:
            if mA is not None and mA.i < v.i and v.any(lambda r: r.finite) and v.all(lambda r: r.finite and r.lakara in ("lun", "lan")) and _has_augment(v):
                bare = _without_a(v)
                if not bare or bare == v.text:
                    continue
                repairs = [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=bare), (one(v, bare),))]
                command = conjugate(v.top, lakara="lot")
                if command:
                    repairs.append(Repair(with_words("या मा के साथ लोट्: {f}", "Or mā with the imperative: {f}", f=command[0]), (one(v, command[0]),)))
                yield Finding(
                    "neg.ma-augment", "error", v.i, bi("“मा” के बाद क्रिया के आगे “अ-” नहीं लगता", "After mā the verb loses its a-"),
                    [with_words("{m} और {v} को साथ देखिए।", "Look at {m} and {v} together.", m="mA", v=v.text),
                     bi("भूतकाल का एक चिह्न यहाँ हट जाता है। कौन-सा?", "One mark of the past drops out here. Which?")],
                    explained(with_words("{v} में भूतकाल का “अ-” है।", "{v} still has the a- of the past.", v=v.text), "neg.ma"),
                    ("6.4.74", "neg.ma"), repairs, related=(mA.i,), confidence=0.93, weight=86)
        v = c.verb
        na = next((w for w in c if w.text == "na"), None)
        if na is not None and v is not None and mA is None and v.top.lakara == "lot" and v.top.person in (2, 3) and v.top.voice == "active" and v.all(lambda r: not r.finite or r.lakara == "lot") \
                and v.i > na.i and not s.asks and v.i - na.i == 1:
            yield Finding(
                "neg.na-command", "check", na.i, bi("मना करना हो तो “मा”", "To forbid, use mā"),
                [with_words("{v} का रूप देखिए: बात बताई जा रही है या आदेश दिया जा रहा है?", "Look at {v}: is it a statement or a command?", v=v.text),
                 bi("मना करने के लिए “न” की जगह एक दूसरा छोटा शब्द है।", "To forbid, another little word replaces na.")],
                explained(with_words("{v} आदेश है। आदेश में मना करने के लिए “मा” आता है, “न” नहीं।", "{v} is a command. To forbid something the word is mā, not na.", v=v.text), "neg.ma"), ("neg.ma", "3.3.175"),
                [Repair(with_words("{a} की जगह {b}", "{b} for {a}", a="na", b="mA"), (one(na, "mA"),))], related=(v.i,), confidence=0.85, weight=60)
        if na is not None and mA is None:
            after = c.next(na)
            if after is not None and after.known and after.all(lambda r: r.finite and r.lakara in ("lun", "lan")) and not _has_augment(after) and after.text[0] not in "aAEO":
                yield Finding(
                    "neg.na-command", "check", na.i, bi("मना करना हो तो “मा”", "To forbid, use mā"),
                    [with_words("{v} अ- के बिना है। ऐसा रूप किसके बाद आता है?", "{v} stands without its a-. After which word does that happen?", v=after.text)],
                    explained(with_words("{v} केवल मा के बाद आता है।", "{v} is used only after mā.", v=after.text), "neg.ma"), ("neg.ma", "6.4.74"),
                    [Repair(with_words("{a} की जगह {b}", "{b} for {a}", a="na", b="mA"), (one(na, "mA"),))], related=(after.i,), confidence=0.9, weight=70)


def _has_augment(v: W) -> bool:
    """The form of the tables is the full one; a form without a- is marked by the reader, who takes the a- off."""
    r = v.top
    return v.text in conjugate(r, any_pada=True)


def _without_a(v: W) -> str:
    r = v.top
    try:
        found = forms.without_augment(r.verb, r.lakara, r.person, r.number, r.pada or None)
    except Exception:
        return ""
    return found[0].text.slp1 if found else ""


def _past_with_sma(s: S) -> Iterator[Finding]:
    for n, w in enumerate(s.words[1:], 1):
        v = s.words[n - 1]
        if w.text != "sma" or s.has("mA") or not v.known or not v.all(lambda r: r.finite and r.lakara in ("lan", "lun")):
            continue
        present = conjugate(v.top, lakara="lat")
        repairs = [Repair(with_words("{f} स्म लिखिए", "Write {f} sma", f=f), (one(v, f),)) for f in present[:1]]
        repairs.append(Repair(with_words("या केवल {v}", "Or simply {v}", v=v.text), (Change(w.i, w.i, ()),)))
        yield Finding(
            "tense.sma-past", "error", v.i, bi("“स्म” वर्तमान के रूप के साथ आता है", "sma goes with the present form"),
            [with_words("{v} में बीता हुआ समय पहले से है।", "{v} already speaks of the past.", v=v.text), bi("स्म किस काल के रूप को भूतकाल बनाता है?", "Which tense does sma turn into the past?")],
            explained(with_words("{v} भूतकाल है ही; “स्म” की ज़रूरत नहीं।", "{v} is past already; sma adds nothing.", v=v.text), "tense.sma"), ("tense.sma",), repairs, related=(w.i,), confidence=0.94, weight=80)


# ------------------------------------------------------------------ two verbs

def _he_does_is(s: S, n: int) -> bool:
    """saH paWati asti: paWati could be "while ... reads", but then somebody in the locative reads."""
    return n + 2 == len(s.words) and sum(w.is_finite for w in s.words) == 2 and any(w.only(1) and (w.noun or w.pronoun) for w in s.words[:n]) and not any(7 in w.cases for w in s.words[:n])


def _two_verbs(s: S) -> Iterator[Finding]:
    for n in range(len(s.words) - 1):
        a, b = s.words[n], s.words[n + 1]
        if a.breaks or not a.known or not b.known or a.top is None or b.top is None:
            continue
        if b.is_finite and b.top.entry == "as.v2" and b.top.lakara == "lat":
            if a.is_finite and "speech" in a.topics() and not b.breaks and any(w.only(1) for w in s.words[n + 2 : n + 4]):
                continue                                     # bakaH brUte: asti upAyaH
            if a.is_finite and a.top.lakara == "lat" and a.top.voice == "active" and a.any(lambda r: r.finite and (r.person, r.number) == (b.top.person, b.top.number)) and (not (noun_too := a.any(lambda r: r.case == 7 or r.case > 0 and b.top.person == 3 and r.score > 0.1)) or _he_does_is(s, n)):
                yield Finding(
                    "hindi.extra-is", "check" if noun_too else "error", b.i, bi("“है / हूँ” के लिए अलग शब्द नहीं चाहिए", "No separate word for “is, am”"),
                    [with_words("{a} {b}: क्या दोनों शब्द चाहिए?", "{a} {b}: are both words needed?", a=a.text, b=b.text), with_words("“पढ़ता हूँ” में “हूँ” अलग है। {a} में वह पहले से है।", "The “am” of the Hindi sentence is already inside {a}.", a=a.text)],
                    explained(with_words("{a} का अर्थ अपने आप पूरा है; {b} हिन्दी की आदत से आ गया है।", "{a} says it all; {b} has slipped in from Hindi.", a=a.text, b=b.text), "hindi.raha-hai"), ("hindi.raha-hai", "be.copula"),
                    [Repair(with_words("{b} हटा दीजिए", "Take out {b}", b=b.text), (Change(b.i, b.i, ()),))], related=(a.i,), confidence=0.93, weight=92)
                continue
            r = a.top if a.top.case == 1 and a.top.krt in ("at", "ana") else None
            if r is not None and a.modifier:
                finite = conjugate(r_as_verb(a, r), person=b.top.person, number=b.top.number, lakara="lat", voice="active", any_pada=True)
                yield Finding(
                    "hindi.progressive", "check", a.i, bi("“रहा है” के लिए सीधी वर्तमान क्रिया", "For “is doing”, the plain present"),
                    [with_words("{a} {b} को एक शब्द में कैसे कहेंगे?", "How would you say {a} {b} in one word?", a=a.text, b=b.text)],
                    explained(bi("कुछ विद्वान इसे ठीक मानते हैं, कुछ नहीं।", "Some scholars accept this, others do not."), "hindi.raha-hai"), ("hindi.raha-hai",),
                    [Repair(with_words("{f} लिखिए", "Write {f}", f=f), (Change(a.i, b.i, (f,)),)) for f in finite[:1]], related=(b.i,), confidence=0.8, weight=50)
                continue
        if a.is_finite and b.is_finite and root(b.top) in _WANTS_TUM and a.top.voice == "active" and (a.top.person, a.top.number) == (b.top.person, b.top.number) and a.top.lakara == "lat" and a.top.score > 0.5:
            tum = nonfinite(a.top.verb, "tum") if a.top.verb else []
            yield Finding(
                "voice.infinitive-missing", "error", a.i, bi("“पढ़ना चाहता हूँ” में पहली क्रिया का दूसरा रूप", "In “want to read” the first verb changes its form"),
                [with_words("{a} {b}: दो पूरी क्रियाएँ साथ आ गईं।", "{a} {b}: two full verbs stand side by side.", a=a.text, b=b.text), bi("“…ना, …ने के लिए” कैसे बनता है?", "How do you form “to …”?")],
                explained(with_words("{b} के साथ {a} को “…ना” वाला रूप चाहिए।", "Beside {b}, {a} must take the “to …” form.", a=a.text, b=b.text), "voice.infinitive"), ("voice.infinitive", "3.3.158"),
                [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=a.text, f=f), (one(a, f),)) for f in tum[:1]], related=(b.i,), confidence=0.9, weight=90)


def r_as_verb(w: W, r):
    return replace(r, lakara="lat", person=3, voice="", pada="", case=0, gender="", krt="")


# ------------------------------------------------------------------ who ... he

_PAIR = {"yadA": "tadA", "yatra": "tatra", "yadi": "tarhi", "yaTA": "taTA", "yAvat": "tAvat"}


def _who_he(s: S) -> Iterator[Finding]:
    """yaH PalaM maDuram tat: the relative takes the gender of its noun. Only clear cases: one yaH, one saH."""
    rel = [w for w in s.words if w.is_nominal and w.lemma == "yad" and w.top.pos == "pron"]
    if len(rel) != 1 or not rel[0].known:
        return
    y = rel[0]
    answer = [w for w in s.words if w.i > y.i and w.is_nominal and w.lemma == "tad"]
    clause = next(c for c in s.clauses if any(w is y for w in c))
    if not y.only(1):
        return
    # the clause of ya- has a -ta word in the neuter and a thing: yaH pustakaM liKitam
    done = [w for w in clause if w.any(lambda r: r.krt == "ta" and r.cell == ("n", 1, 1)) and w.modifier]
    if done and clause.verb is None and all(r.gender != "n" for r in y.rs):
        t = done[0]
        r = t.first(lambda r: r.krt == "ta")
        if object_kind(r) == "yes":
            instrumental = reform(y.text, y.top, case=3)
            active = participle(r, "tavat", y.top.gender or "m", 1, y.top.number)
            yield Finding(
                "voice.ta-agent", "error", y.i, bi("“जिसने” के लिए तृतीया", "“By whom” takes the instrumental"),
                [with_words("{y} और {t} को साथ देखिए।", "Look at {y} and {t} together.", y=y.text, t=t.text), bi("हिन्दी में “जो ने” नहीं, “जिसने” कहते हैं।", "In Hindi this “who” would carry “ne”.")],
                explained(with_words("{t} का अर्थ है “किया गया”, इसलिए करने वाला {y} नहीं रह सकता।", "{t} means “was done”, so the doer cannot stay {y}.", t=t.text, y=y.text), "hindi.ne"), ("hindi.ne", "voice.ta"),
                [Repair(with_words("{y} को {f} कर दीजिए", "Change {y} to {f}", y=y.text, f=f), (one(y, f),)) for f in instrumental[:1]]
                + [Repair(with_words("या {t} को {f} कर दीजिए", "Or change {t} to {f}", t=t.text, f=f), (one(t, f),)) for f in active[:1]], related=(t.i,), confidence=0.93, weight=91)
            return
    if len(answer) != 1:
        return
    z = answer[0]
    y_cells = {(r.gender, r.number) for r in y.rs if r.nominal}
    z_cells = {(r.gender, r.number) for r in z.rs if r.nominal}
    if y_cells & z_cells:
        return
    noun = next((w for w in (clause.next(y), s.words[z.i + 1] if z.i + 1 < len(s.words) else None) if w is not None and w.known and w.noun and w.is_nominal), None)
    if noun is None:
        return
    kinds = {(r.gender, r.number) for r in noun.rs if r.nominal and r.score > 0.2 * noun.top.score}
    wrong, right = (y, z) if kinds & z_cells and not kinds & y_cells else (z, y) if kinds & y_cells and not kinds & z_cells else (None, None)
    if wrong is None:
        return
    gender, number = next(iter(kinds & (z_cells if wrong is y else y_cells)))
    new = reform(wrong.text, wrong.top, gender=gender, number=number)
    yield Finding(
        "agree.relative", "check", wrong.i, bi("“जो” और “वह” का मेल नहीं है", "“Who” and “he” do not match"),
        [with_words("{y} और {z} को साथ देखिए।", "Look at {y} and {z} together.", y=y.text, z=z.text), with_words("दोनों {n} की बात करते हैं। {n} का लिंग क्या है?", "Both speak of {n}. What is its gender?", n=noun.text)],
        explained(with_words("{w} {n} से मेल नहीं खाता।", "{w} does not match {n}.", w=wrong.text, n=noun.text), "agree.relative"), ("agree.relative", "clause.relative"),
        [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=wrong.text, f=f), (one(wrong, f),)) for f in new[:1]], related=(right.i, noun.i), confidence=0.85, weight=60)


def _question_word_as_when(s: S) -> Iterator[Finding]:
    """kadA ... tadA: Hindi has one word for both."""
    for ask, tell in (("kadA", "yadA"), ("kutra", "yatra")):
        a = next((w for w in s.words if w.text == ask), None)
        if a is None or s.asks or not any(w.text == _PAIR[tell] and w.i > a.i for w in s.words):
            continue
        yield Finding(
            "clause.when", "error", a.i, bi("प्रश्न का शब्द “जब / जहाँ” के लिए नहीं", "A question word cannot mean “when / where …” here"),
            [with_words("{a} प्रश्न पूछता है।", "{a} asks a question.", a=ask), with_words("{t} का जोड़ीदार कौन है?", "Which word is the partner of {t}?", t=_PAIR[tell])],
            explained(with_words("{t} का उत्तर देने वाला जोड़ा {f} है, {a} नहीं।", "The partner of {t} is {f}, not {a}.", t=_PAIR[tell], f=tell, a=ask), "clause.relative"),
            ("clause.relative", "clause.time") if ask == "kadA" else ("clause.relative",),
            [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=ask, f=tell), (one(a, tell),))], confidence=0.93, weight=75)
    if s.has("yadi", "yadyapi") or s.words[0].surface.startswith("यद्यपि"):
        but = next((w for w in s.words if w.text in ("kintu", "parantu") and w.i > 0), None)
        although = s.has("yadyapi") or any(a.text == "yadi" and b.text == "api" for a, b in zip(s.words, s.words[1:], strict=False))
        if but is not None and although and not s.has("taTApi"):
            yield Finding(
                "clause.although", "check", but.i, with_words("{a} का जोड़ीदार {b}", "{a} is answered by {b}", a="yadyapi", b="taTApi"),
                [with_words("{a} से शुरू होने वाला वाक्य किस शब्द से आगे बढ़ता है?", "Which word takes up a sentence that began with {a}?", a="yadyapi")],
                explained(bi("हिन्दी में भी “यद्यपि … तथापि” कहते हैं।", "The pair is “although … yet”."), "clause.concession"), ("clause.concession",),
                [Repair(with_words("{a} की जगह {b}", "{b} for {a}", a=but.text, b="taTApi"), (one(but, "taTApi"),))], confidence=0.85, weight=50)


def _quotation(s: S) -> Iterator[Finding]:
    """bAlakaH vadati iti ahaM paWAmi: iti closes the words, it does not open them."""
    for n, w in enumerate(s.words):
        if w.text != "iti" or n == 0 or n + 1 >= len(s.words):
            continue
        said = s.words[n - 1]
        rest = s.words[n + 1 :]
        if not said.is_finite or root(said.top) not in SAYING or said.top.person != 3 or not any(x.is_finite for x in rest) or n > 4:
            continue
        if any(x.is_finite and root(x.top) in SAYING for x in rest) or any(x.is_finite for x in s.words[: n - 1]):
            continue
        before, after = tuple(x.text for x in s.words[:n]), tuple(x.text for x in rest)
        yield Finding(
            "clause.iti", "check", w.i, bi("“इति” कही हुई बात के बाद आता है", "iti comes after the words that were said"),
            [bi("कही हुई बात कौन-सी है? वह कहाँ पूरी होती है?", "Which words were spoken, and where do they end?"), bi("हिन्दी का “कि” बात से पहले आता है, “इति” बात के बाद।", "Hindi “ki” comes before the words; iti comes after them.")],
            explained(bi("यहाँ “इति” “कि” की जगह बैठ गया है।", "Here iti stands where Hindi has “ki” (that)."), "clause.iti"), ("clause.iti",),
            [Repair(bi("बात पहले, फिर इति", "The words first, then iti"), (Change(0, len(s.words) - 1, (*after, "iti", *before)),))], related=(said.i,), confidence=0.85, weight=60)


# ------------------------------------------------------------------ a noun without an ending

def _bare(s: S, c: Clause) -> Iterator[Finding]:
    """mama nAma rAma; mohanaH mitra smarati: a noun as Hindi writes it. It could also be somebody being called."""
    for w in c:
        if not w.is_nominal or w.called or not w.known or w.breaks or len(w.text) < 3 or w.top.krt or w.top.pos == "adj" or not s.simple:
            continue
        r = w.top
        if r.case != 8 or r.number != 1 or r.lemma != w.text and not w.text.endswith(r.lemma) or r.lemma[-1] != "a" or any((x.finite and entry_count(x.entry) * 20 > entry_count(r.entry) or not x.finite and x.case not in (0, 8)) and x.score > 0.1 * r.score for x in w.rs):
            continue
        if c.at(w) > 0 and c.next(w, -1).top is not None and c.next(w, -1).text in ("he", "BoH", "aho", "ayi", "are"):
            continue
        v = c.verb
        opens = s.words[0] is w and not (len(s.words) <= 8 and v is not None and v.top.person == 3 and v.top.lakara != "lot" and not any(x is not w and 1 in x.cases for x in c))
        if v is not None and w.i > v.i or opens or w.i and s.words[w.i - 1].is_finite:
            continue                                         # "... said: O king ..."
        subject = [x for x in c if x is not w and x.is_nominal and 1 in x.cases]
        has_object = any(x.cases & {2} for x in c if x is not w)
        noun = next((x for x in w.rs if x.case == 8 and x.gender != "n"), r)
        neuter = next((x for x in w.rs if x.case == 8 and x.gender == "n" and (x.score > 0.05)), None)
        if neuter is not None and w.any(lambda x: x.entry and x.gender == "n") and _is_neuter(w):
            noun = neuter
        if v is None:
            if not c.has("nAma") or w is not c.words[-1]:
                continue
            case, sure = 1, 0.85
        elif v.top.person == 3 and not subject and all(x.known for x in c) and v.top.lakara not in ("lot",):
            case, sure = 1, 0.85
        elif v.top.person == 3 and any(x.only(1) and x.i < w.i for x in subject) and not has_object and object_kind(v.top) == "yes" and v.top.voice == "active":
            case, sure = 2, 0.85
        elif c.next(w) is not None and c.next(w).cases & {2} and v.top.voice == "active" and object_kind(v.top) == "yes" and s.simple and c.at(w) > 0:
            case, sure = 2, 0.7                              # CAtrA Sikzaka praSnaM pfcCati
        else:
            continue
        new = reform(w.text, noun, case=case)
        if not new:
            continue
        level = "error" if v is None else "check"            # it might be somebody who is called
        yield Finding(
            "form.bare-noun", level, w.i, with_words("{w} का अंत छूट गया है", "{w} has lost its ending", w=w.text),
            [with_words("{w} के अंत को देखिए।", "Look at the end of {w}.", w=w.text), bi("हिन्दी में शब्द जैसा है वैसा ही आता है। संस्कृत में उसे वाक्य में अपना काम बताना पड़ता है: वह कर्ता है या कर्म?", "Hindi uses the plain word. In Sanskrit it must show its part in the sentence: doer, or thing acted on?")],
            explained(with_words(f"{{w}} बिना चिह्न के केवल पुकारने में आता है (“हे …”)। यहाँ {CASE[case].hi} चाहिए।", f"Without an ending {{w}} is only used to call someone (“O …!”). Here it needs the {CASE[case].en}.", w=w.text), f"case.{case}"),
            (f"case.{case}", "script.visarga") if case == 1 else ("case.2",),
            [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=new[0]), (one(w, new[0]),))], confidence=sure, weight=68)


def _bare_beside(c: Clause) -> Iterator[Finding]:
    """ekaH muni, idaM vastra: the word before it shows its case, so nobody is being called. rAmaH and saH before a name
    called out (sa rAjan) are left alone, and so is an -a that sandhi may have made of -aH or -e before a vowel."""
    for a, w in zip(c.words, c.words[1:], strict=False):
        r = w.first(lambda r: r.pos in ("n", "name") and not r.krt and not r.members and r.lemma == w.text and (r.case in (0, 8) or r.gender == "n" and w.text[-1] in "iu"))
        after = c.next(w)
        if r is None or w.called or a.breaks or not a.known or len(w.text) < 3 or w.text[-1] not in "aiu" or w.any(lambda x: x.nominal and x.case != 8 and x.score > 0.1 * w.top.score and not (x.gender == "n" and w.text[-1] in "iu")) or agree(a, w) \
                or not (a.lemma == "eka" or w.animate is False and (a.pronoun or a.modifier and a.top.pos == "adj")) or w.is_finite \
                or w.text[-1] == "a" and after is not None and after.text[0] in "AiIuUfeEoO":
            continue
        cells = [x for x in a.rs if x.nominal and x.case in (1, 2, 3, 4, 5, 6, 7) and x.number == 1 and x.score > 0.1 * a.top.score]
        fits = [(x, e) for x in cells for e in dictionary.by_lemma(r.lemma) if e.nominal and e.pos == "n" and x.gender in e.nominal.genders]
        if not fits:
            continue
        best, meant = fits[0]
        new = reform(w.text, replace(r, entry=meant.id, pos="n", gender=best.gender), case=best.case, number=1, gender=best.gender)
        if not new:
            continue
        yield Finding(
            "form.bare-noun", "check", w.i, with_words("{w} का अंत छूट गया है", "{w} has lost its ending", w=w.text),
            [with_words("{a} और {w} को साथ पढ़िए।", "Read {a} and {w} together.", a=a.text, w=w.text),
             bi("हिन्दी में शब्द जैसा है वैसा ही आता है। संस्कृत में उसके अंत को भी वही बात बतानी पड़ती है जो पहले वाला शब्द बता रहा है।", "Hindi uses the plain word. In Sanskrit its ending must tell the same thing as the word before it.")],
            explained(with_words(f"{{a}} में {CASE_SHORT[best.case].hi} है, इसलिए {{w}} में भी वही चाहिए: {{f}}।", f"{{a}} is {CASE_SHORT[best.case].en}, so {{w}} must be too: {{f}}.", a=a.text, w=w.text, f=new[0]), f"case.{best.case}"),
            (f"case.{best.case}",), [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=new[0]), (one(w, new[0]),))], related=(a.i,), confidence=0.85, weight=67)


def _is_neuter(w: W) -> bool:
    best = max((r for r in w.rs if r.entry), key=lambda r: entry_count(r.entry), default=None)
    return best is not None and entry_genders(best.entry) == ("n",)


# ------------------------------------------------------------------ having done

def _having_done(s: S, c: Clause) -> Iterator[Finding]:
    """guruH uktvA SizyaH liKitavAn: the one who has done it must be the doer of the verb."""
    for a in c:
        if not a.known or not a.all(lambda r: r.krt in ("tva", "ya_absolutive")) or c.joined or not s.simple:
            continue
        before = c.next(a, -1)
        after = c.next(a)
        if before is None or after is None or not before.only(1) or not after.only(1) or before.modifier or after.modifier or not before.known or not after.known:
            continue
        if before.pronoun or agree_names(before, after) or not (before.animate and after.animate):
            continue
        rest = [x for x in c if x.i > after.i]
        if not rest or not (rest[-1].is_finite or rest[-1].any(lambda r: r.krt in PREDICATE and r.case == 1)):
            continue
        numbers = {r.number for r in after.rs if r.case == 1}
        if numbers != {1}:
            continue
        r = a.top
        done = participle(r, "ta", "m", 7, 1) if object_kind(r) == "no" else []
        loc = reform(before.text, before.top, case=7) if done else []
        repairs = []
        if done and loc and before.top.gender == "m":
            repairs.append(Repair(with_words("{a} {b}: “… के … पर”", "{a} {b}: “when … had …”", a=loc[0], b=done[0]), (one(before, loc[0]), one(a, done[0]))))
        yield Finding(
            "voice.absolutive-subject", "check", a.i, bi("“करके” वाला और मुख्य क्रिया वाला एक ही हो", "Both actions must have the same doer"),
            [with_words("{a} किसने किया? और वाक्य की आख़िरी क्रिया किसने की?", "Who did {a}? And who did the last verb?", a=a.text)],
            explained(with_words("यहाँ {a} {x} ने किया, पर आगे का काम {y} ने।", "Here {x} did {a}, but {y} did the rest.", a=a.text, x=before.text, y=after.text), "voice.absolutive"),
            ("voice.absolutive", "voice.absolute"), repairs, related=(before.i, after.i), confidence=0.8, weight=60)


def agree_names(a: W, b: W) -> bool:
    return a.lemma == b.lemma


# ------------------------------------------------------------------ more than, want to

def _comparison(s: S, c: Clause) -> Iterator[Finding]:
    """rAmeRa laGutaraH."""
    big = next((w for w in c if w.is_nominal and (w.top.degree == "comparative" or w.text.endswith(("taraH", "tarA", "taram", "tarAH", "tarO", "tare", "tarARi"))) and not w.text.startswith(("katara", "itara", "antara", "uttara")) and len(w.text) > 6), None)
    if big is None:
        return
    if any(w.cases & {5} or w.text.endswith("taH") and w.indeclinable for w in c if w is not big):
        more = next((w for w in c if w.text == "aDikam"), None)
        if more is not None and c.next(more) is big:
            yield Finding(
                "compare.double", "check", more.i, bi("“अधिक” और “-तर” दोनों एक साथ", "“More” said twice"),
                [with_words("{m} {b}: एक ही बात दो बार कही गई है।", "{m} {b}: the same thing is said twice.", m=more.text, b=big.text)],
                explained(with_words("{b} में “-तर” का अर्थ ही “अधिक” है।", "The -tara of {b} already means “more”.", b=big.text), "compare.two"), ("compare.two",),
                [Repair(with_words("{m} हटा दीजिए", "Take out {m}", m=more.text), (Change(more.i, more.i, ()),))], related=(big.i,), confidence=0.85, weight=50)
        return
    than = next((w for w in c if w.only(3) and w.known and not w.modifier and w.noun), None)
    if than is None or c.at(than) > c.at(big) or c.verb is not None and c.verb.top.entry not in COPULAS:
        return
    changes = []
    for x in phrase(c, than):
        y = x.first(lambda y: y.case == 3)
        new = reform(x.text, y, case=5) if y else []
        if new:
            changes.append(one(x, new[0]))
    if not changes or changes[-1].first != than.i:
        return
    yield Finding(
        "compare.case", "check", than.i, bi("“… से बड़ा” में पञ्चमी", "“Than” takes the ablative"),
        [with_words("{w} को फिर देखिए।", "Look at {w} again.", w=than.text), bi("हिन्दी का यह “से” साधन वाला है या तुलना वाला?", "Is this Hindi “se” the one of means, or the one of comparison?")],
        explained(with_words("तुलना में {w} की जगह पञ्चमी आती है। तृतीया बहुत कम मिलती है।", "In a comparison the ablative is used instead of {w}. The instrumental is rare.", w=than.text), "compare.two"), ("compare.two", "2.3.42"),
        [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=than.text, f=changes[-1].forms[0]), tuple(changes))], related=(big.i,), confidence=0.8, weight=50)


def _infinitive(s: S, c: Clause) -> Iterator[Finding]:
    """mahyaM paWituM rocate; tvAM gantum icCAmi."""
    v = c.verb
    if v is None or not v.known:
        return
    before = c.next(v, -1)
    if before is None or not before.all(lambda r: r.krt == "tum"):
        return
    r = before.top
    if v.top.lemma == "ruc" and not any(1 in w.cases for w in c if w is not v):
        noun = [f for f in _action_noun(r) if f]
        yield Finding(
            "voice.infinitive-subject", "check", before.i, bi("“पढ़ना अच्छा लगता है”: यहाँ “पढ़ना” संज्ञा है", "“Reading pleases me”: here “reading” is a noun"),
            [with_words("{v} किसको? और क्या?", "{v}: whom? and what?", v=v.text), bi("“क्या अच्छा लगता है” का उत्तर प्रथमा में आता है।", "What pleases stands in the nominative.")],
            explained(with_words("{a} वाक्य का कर्ता नहीं बन सकता।", "{a} cannot be the subject of the sentence.", a=before.text), "voice.infinitive"), ("voice.infinitive", "voice.action-noun"),
            [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=before.text, f=f), (one(before, f),)) for f in noun[:1]], related=(v.i,), confidence=0.85, weight=60)
        return
    if root(v.top) == "iz" and v.top.person == 1 and object_kind(r) != "yes" or root(v.top) == "iz" and v.top.person == 1 and r.lemma in ("gam", "Agam"):
        other = next((w for w in c if w.only(2) and w.lemma == "yuzmad"), None)
        if other is not None:
            you = reform(other.text, other.top, case=1)
            wish = conjugate(r_as_verb(before, r), person=2, number=other.top.number, lakara="vidhilin", voice="active", any_pada=True)
            repairs = [Repair(with_words("{y} {f} इति …", "{y} {f} iti …", y=you[0], f=wish[0]), (one(other, you[0]), Change(before.i, before.i, (wish[0], "iti"))))] if you and wish else []
            yield Finding(
                "voice.infinitive-other", "error", before.i, bi("चाहने वाला और करने वाला अलग हैं", "The one who wants and the one who acts are different"),
                [with_words("{a} कौन करेगा? चाहता कौन है?", "Who will do {a}? Who wants it?", a=before.text)],
                explained(with_words("{a} तभी आता है जब दोनों काम एक ही के हों। यहाँ {w} करेगा।", "{a} works only when both belong to one person. Here it is {w} who acts.", a=before.text, w=other.text), "3.3.157", "voice.infinitive"), ("3.3.157", "3.3.158"),
                repairs, related=(other.i,), confidence=0.9, weight=80)


def _action_noun(r) -> list[str]:
    return participle(r, "ana_noun", "n", 1, 1)


# ------------------------------------------------------------------ and, on Sunday, still going, when he had come

def _and(s: S, c: Clause) -> Iterator[Finding]:
    """bAlakaH ca bAlikA: ca follows the second word, or each of the two."""
    ca = [w for w in c if w.text == "ca"]
    if len(ca) != 1 or len(s.words) > 6 or c.verb is not None and c.at(ca[0]) > 1 or c.at(ca[0]) != 1 or len(c) < 3 or s.context is not None:
        return
    a, b = c.words[0], c.words[2]
    if not (a.known and b.known and a.is_nominal and b.is_nominal and a.top.case and a.cases & b.cases and (a.noun and b.noun or a.personal and b.is_nominal)) or b.modifier:
        return
    if c.verb is not None and not any(r.finite and r.number > 1 for r in c.verb.rs):
        return
    yield Finding(
        "order.ca", "check", ca[0].i, with_words("{c} की जगह", "The place of {c}", c="ca"),
        [bi("हिन्दी का “और” दो शब्दों के बीच आता है। संस्कृत में?", "English and Hindi put “and” between the two words. And Sanskrit?")],
        explained(with_words("यहाँ {c} {a} से जुड़ा है, {b} से नहीं।", "Here {c} belongs to {a}, not to {b}.", c="ca", a=a.text, b=b.text), "order.ca"), ("order.ca",),
        [Repair(with_words("{a} {b} {c}", "{a} {b} {c}", a=a.text, b=b.text, c="ca"), (Change(ca[0].i, b.i, (b.text, "ca")),))], related=(a.i, b.i), confidence=0.8, weight=52)


_DAYS = ("ravi", "Aditya", "BAnu", "soma", "indu", "maNgala", "BOma", "buDa", "sOmya", "guru", "bfhaspati", "Sukra", "Bfgu", "Sani", "manda")


def _on_a_day(s: S, c: Clause) -> Iterator[Finding]:
    """ravivAsaram ahaM patraM liKAmi: on a day is the locative; the accusative means all day long."""
    for w in c:
        if not w.is_nominal or not w.cases or not w.cases <= {1, 2} or 2 not in w.cases or not w.text.startswith(_DAYS) or not w.text.endswith(("vAsaram", "vAram")) or c.verb is None:
            continue
        r = w.first(lambda r: r.case == 2)
        new = reform(w.text, r, case=7)
        if r.number != 1 or not new:
            continue
        yield Finding(
            "case.time", "check", w.i, bi("“इतवार को”: किस दिन, या पूरे दिन?", "On that day, or all day long?"),
            [with_words("{w} का प्रश्न क्या है: “कब?” या “कितनी देर?”", "Does {w} answer “when?” or “how long?”", w=w.text)],
            explained(with_words("“कब” के लिए {f}; {w} का अर्थ है “पूरे दिन”।", "For “when” write {f}; {w} means “the whole day”.", w=w.text, f=new[0]), "case.time"), ("case.time", "2.3.5"),
            [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=new[0]), (one(w, new[0]),))], confidence=0.8, weight=54)


def _still_doing(s: S, c: Clause) -> Iterator[Finding]:
    """saH grAmaM gacCan. "He, going to the village, ..." and then nothing comes."""
    if not s.simple or c.verb is not None or len(c) < 2 or c.joined or not s.closed:
        return
    w = c.words[-1]
    r = w.top
    if r is None or not w.known or r.krt not in ("at", "ana") or r.case != 1 or not w.modifier or any(x.any(lambda y: y.krt in PREDICATE and y.case == 1) for x in c if x is not w):
        return
    if not any(x.only(1) for x in c if x is not w):
        return
    finite = conjugate(r_as_verb(w, r), person=3, number=r.number, lakara="lat", voice="active", any_pada=True)
    yield Finding(
        "clause.no-verb", "check", w.i, bi("वाक्य अभी पूरा नहीं हुआ", "The sentence is not finished yet"),
        [with_words("{w} का अर्थ है “करते हुए” जैसा। उसके बाद क्या हुआ?", "{w} means “while doing”. And then?", w=w.text)],
        explained(with_words("{w} के साथ मुख्य क्रिया की आशा रहती है।", "After {w} one waits for the main verb.", w=w.text), "voice.present-participle"), ("voice.present-participle",),
        [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f), (one(w, f),)) for f in finite[:1]], confidence=0.8, weight=54)


def _when_he_had(s: S, c: Clause) -> Iterator[Finding]:
    """mama mitre AgataM mAtA ...; pitari gfham Agatya mAtA ...; mayi Agate aham ...: both words of "when he had come" are locative."""
    for w in c:
        if not w.known or not w.is_nominal or w.top.case != 7 or not (w.animate or w.personal):
            continue
        after = c.next(w)
        if after is not None and not after.any(lambda r: r.krt in ("ta", "ya_absolutive", "tva")) and 2 in after.cases:
            after = c.next(after)                            # pitari gfham Agatya
        if after is None or not after.known or not s.simple:
            continue
        others = [x for x in c if x.i > after.i and x.only(1)]
        done = after.first(lambda r: r.krt in ("ta", "ya_absolutive", "tva"))
        if done is None or not others:
            continue
        if 7 in after.cases:
            if w.personal and any(x.lemma == w.lemma and x.top.number == w.top.number for x in others):
                same = nonfinite(done.verb, "ya_absolutive" if done.verb.prefixes else "tva") if done.verb else []
                changes = (Change(w.i, w.i, ()), one(after, same[0])) if same else ()
                yield _absolute(w, after, others[0], bi("जब दोनों काम एक ही के हों, तो “करके” वाला रूप आता है।", "When both actions belong to one person, use “having done”."), changes)
            continue
        gender = w.top.gender or "m"
        good = participle(done, "ta", gender, 7, w.top.number)
        if good and (done.krt != "ta" or after.modifier):
            yield _absolute(w, after, others[0], with_words("{w} सप्तमी में है, इसलिए {a} की जगह {f}।", "{w} is locative, so {a} should be {f}.", w=w.text, a=after.text, f=good[0]), (one(after, good[0]),))


def _absolute(w: W, after: W, other: W, say, changes: tuple[Change, ...]) -> Finding:
    return Finding(
        "voice.absolute", "check", after.i, bi("“… के … पर” वाली बात", "“When … had …”"),
        [with_words("{w} और {a} को साथ देखिए।", "Look at {w} and {a} together.", w=w.text, a=after.text), bi("पहला काम किसने किया, और दूसरा किसने?", "Who did the first thing, and who did the second?")],
        explained(say, "voice.absolute"), ("voice.absolute", "2.3.37"), [Repair(bi("ऐसे लिखिए: ", "Write it so: ") if not changes[-1].forms else with_words("{f} लिखिए", "Write {f}", f=changes[-1].forms[0]), changes)] if changes else [],
        related=(w.i, other.i), confidence=0.8, weight=63)


def _two_yous(s: S) -> Iterator[Finding]:
    """BavAn ... tuByam: polite and plain "you" for one person."""
    polite = next((w for w in s.words if w.polite and w.known and 1 in w.cases), None)
    plain = next((w for w in s.words if w.is_nominal and w.lemma == "yuzmad" and w.top.score > 0.5), None)
    if polite is None or plain is None or plain.top.case == 1:
        return
    spec = next((r for r in polite.rs if r.lemma == "Bavat" and r.case), None)
    good = reform(plain.text, spec, case=plain.top.case, number=plain.top.number) if spec else []
    yield Finding(
        "agree.two-yous", "check", plain.i, bi("“आप” और “तुम” एक साथ", "Two kinds of “you”"),
        [with_words("{a} और {b}: क्या दोनों एक ही व्यक्ति हैं?", "{a} and {b}: are they the same person?", a=polite.text, b=plain.text)],
        explained(with_words("एक ही व्यक्ति के लिए शुरू से अंत तक एक ही शब्द रखिए: या तो {a}, या {b} वाला।", "Keep one form of address for one person from beginning to end.", a=polite.text, b="tvam"), "agree.bhavat"), ("agree.bhavat",),
        [Repair(with_words("{a} को {f} कर दीजिए", "Change {a} to {f}", a=plain.text, f=f), (one(plain, f),)) for f in good[:1]], related=(polite.i,), confidence=0.8, weight=55)


def _if_it_had(s: S) -> Iterator[Finding]:
    """yadi ... ajYAsyam tarhi kaTayizyAmi: what never happened takes the same form in both halves (3.3.139)."""
    verbs = [w for w in s.words if w.is_finite and w.known]
    if not s.has("yadi", "cet") or len(verbs) != 2 or {v.top.lakara for v in verbs} != {"lrn", "lrt"}:
        return
    v = next(v for v in verbs if v.top.lakara == "lrt")
    good = conjugate(v.top, lakara="lrn")
    yield Finding(
        "clause.unreal", "check", v.i, bi("“होता तो” दोनों ओर", "“Would have” in both halves"),
        [with_words("{a} और {b} को साथ देखिए।", "Look at {a} and {b} together.", a=verbs[0].text, b=verbs[1].text), bi("क्या यह बात सच में हो सकती है, या हो ही नहीं सकी?", "Can this still happen, or is it past hope?")],
        explained(bi("एक क्रिया “हुआ होता” कहती है और दूसरी “होगा”।", "One verb says “would have”, the other says “will”."), "clause.unreal"), ("clause.unreal", "3.3.139"),
        [Repair(with_words("{v} को {f} कर दीजिए", "Change {v} to {f}", v=v.text, f=f), (one(v, f),)) for f in good[:1]], related=tuple(w.i for w in verbs if w is not v), confidence=0.8, weight=54)


# ------------------------------------------------------------------ he rAmaH; bAlakaH gfhaM gacCat

def _calling(c: Clause) -> Iterator[Finding]:
    for a in c:
        w = c.next(a)
        if a.text not in ("he", "BoH") or w is None or not w.known or not w.noun or not w.is_nominal or w.any(lambda r: r.case == 8) or not w.only(1):
            continue
        good = reform(w.text, w.top, case=8)
        yield Finding(
            "case.vocative", "check", w.i, bi("पुकारने का रूप अलग है", "Calling has a form of its own"),
            [with_words("{a} के बाद {w} को देखिए।", "Look at {w} after {a}.", a=a.text, w=w.text)], explained(bi("", ""), "case.8"), ("case.8",),
            [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f), (one(w, f),)) for f in good[:1]], related=(a.i,), confidence=0.85, weight=60)


def _past_without_a(s: S, c: Clause) -> Iterator[Finding]:
    """gacCat is "going" (neuter); "went" is agacCat."""
    w = c.words[-1]
    if c.verb is not None or len(c) < 2 or not s.simple or s.has("mA") or not w.is_nominal or not w.any(lambda r: r.krt == "at" and r.gender == "n" and r.number == 1):
        return
    who = [x for x in c if x is not w and x.only(1) and x.known and (x.noun or x.personal) and not x.any(lambda r: r.gender == "n")]
    past = next((r for r in readings("a" + w.text) if r.lakara == "lan" and r.person == 3 and r.source == "forms"), None)
    if not who or past is None:
        return
    yield Finding(
        "tense.no-augment", "check", w.i, bi("भूतकाल का “अ-” छूट गया है?", "Is the a- of the past missing?"),
        [with_words("{w} के आगे कुछ छूटा तो नहीं?", "Is something missing in front of {w}?", w=w.text)],
        explained(with_words("{w} का अर्थ है “करता हुआ” जैसा; बीती बात के लिए {f}।", "{w} is a word like “going”; for the past it is {f}.", w=w.text, f="a" + w.text), "tense.augment"), ("tense.augment", "tense.lan"),
        [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f="a" + w.text), (one(w, "a" + w.text),))], related=(who[0].i,), confidence=0.85, weight=62)
