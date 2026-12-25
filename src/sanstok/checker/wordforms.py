"""Words that are no Sanskrit form: a known word with the ending of another pattern (nadIyAm, rAjena, paSyizyati), a verb in
the wrong voice (SoBanti), -tvA after a prefix, and plain slips of spelling.

The way back goes through the wrong ending: `nadIyAm` = nadI + the ending that maalAyAm has; so the locative of nadI was
meant, and the form engine says nadyAm. A guess counts only if the engine makes the right form and the word is common.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from functools import lru_cache

from .. import corpus, dictionary, forms, sandhi
from ..contracts import Bi, NominalSpec, VerbSpec
from ..text import to_slp1
from .finding import Change, Finding, Repair, one
from .morph import conjugate, nonfinite, participle
from .say import CASE_SHORT, NUMBER, bi, explained, with_words
from .wordbuilding import glued_fault, known_fault
from .words import Clause, R, S, W, entry_count, readings

_COMMON = 40                                                 # uses in the corpus that make a word a likely intention

# Endings as beginners take them from the a-, aa- and i-patterns: (case, number, genders).
_NOMINAL_ENDINGS: dict[str, tuple[tuple[int, int, str], ...]] = {
    "asya": ((6, 1, "mfn"),), "sya": ((6, 1, "mfn"),), "ena": ((3, 1, "mfn"),), "eRa": ((3, 1, "mfn"),), "inA": ((3, 1, "mfn"),),
    "iRA": ((3, 1, "mfn"),), "nA": ((3, 1, "mfn"),), "Aya": ((4, 1, "mfn"),), "At": ((5, 1, "mfn"),), "Am": ((7, 1, "f"), (6, 3, "mfn")),
    "yAm": ((7, 1, "f"),), "yAH": ((6, 1, "f"), (5, 1, "f")), "yA": ((3, 1, "f"),), "yE": ((4, 1, "f"),), "e": ((7, 1, "mfn"),),
    "am": ((2, 1, "mf"),), "m": ((2, 1, "mf"),), "aH": ((1, 1, "mn"), (1, 3, "mf")), "AH": ((1, 3, "mf"),), "ayaH": ((1, 3, "mf"),),
    "An": ((2, 3, "m"),), "O": ((1, 2, "mf"),), "EH": ((3, 3, "mfn"),), "eByaH": ((4, 3, "mfn"),), "ezu": ((7, 3, "mfn"),),
    "AnAm": ((6, 3, "mfn"),), "ARAm": ((6, 3, "mfn"),), "nAm": ((6, 3, "mfn"),), "RAm": ((6, 3, "mfn"),), "smin": ((7, 1, "mfn"),),
    "H": ((1, 1, "mf"),), "Ani": ((1, 3, "n"),), "ARi": ((1, 3, "n"),),
}
_STEM_ENDINGS = ("", "a", "A", "i", "I", "u", "U", "f", "an", "in", "as", "is", "us", "at", "mat", "vat", "vas", "ya", "t")
_FINAL_STOPS = {"w": "jcS", "t": "dD", "k": "cjS", "q": "jz", "p": "B"}

_PERSON_ENDINGS = {
    "Ami": (1, 1), "mi": (1, 1), "asi": (2, 1), "si": (2, 1), "ati": (3, 1), "ti": (3, 1), "AvaH": (1, 2), "vaH": (1, 2), "aTaH": (2, 2),
    "TaH": (2, 2), "ataH": (3, 2), "taH": (3, 2), "AmaH": (1, 3), "maH": (1, 3), "aTa": (2, 3), "Ta": (2, 3), "anti": (3, 3), "nti": (3, 3),
    "e": (1, 1), "ase": (2, 1), "se": (2, 1), "ate": (3, 1), "te": (3, 1), "ante": (3, 3), "nte": (3, 3), "Amahe": (1, 3),
}


def check(s: S) -> Iterator[Finding]:
    for c in s.clauses:
        for w in c:
            if w.kind == "word":
                yield from _word(c, w)
    yield from _read_apart(s)


def _word(c: Clause, w: W) -> Iterator[Finding]:
    found = _retroflex_n(w) or _prefix_with_tva(w) or _augment_before_prefix(w) or known_fault(w)
    if found is None:
        found = _aste(c, w)
    if found is None and w.is_finite and w.known:
        found = _wrong_pada(w, not any(x.lemma == "yuzmad" for x in c) and any(x.is_nominal and 1 in x.cases and x.top.number == 1 for x in c))
    if found is None and _doubtful(w):
        found = _misformed(c, w) or _slip(w)
    if found is not None:
        yield found
    elif not w.known or not w.rs:
        yield _unknown(w)


def _aste(c: Clause, w: W) -> Finding | None:
    """gfham aste: as takes only -ti. aste is also "at the setting", but not at the end of a sentence that has no other verb."""
    if w.text != "aste" or c.verb not in (None, w) or w is not c.words[-1] or c.nonfinite or not any(1 in x.cases for x in c if x is not w):
        return None
    return Finding(
        "form.pada", "check", w.i, with_words("{w}: क्या {f} कहना था?", "{w}: did you mean {f}?", w="aste", f="asti"),
        [with_words("{w} के अंत को देखिए।", "Look at the ending of {w}.", w="aste"), bi("क्रियाओं के अंत दो तरह के हैं: -ति और -ते। “होना” किस समूह की है?", "Verbs end in -ti or in -te. To which set does “to be” belong?")],
        explained(with_words("“है” के लिए {f} आता है। {w} का अर्थ होता है “अस्त होने पर”।", "“Is” is {f}. {w} would mean “at the setting”.", w="aste", f="asti"), "verb.pada"), ("verb.pada",),
        [_change(w, "asti")], confidence=0.85, weight=88)


def _slip(w: W) -> Finding | None:
    """DaRam, kaRyayA: there is some far-fetched reading, but one letter away stands a word that texts are full of."""
    if not w.known or w.top.score >= _WEAK_READING and not (w.top.members and len(w.top.lemma) < 3) or corpus.form_count(w.text) or len(w.text) < 4:
        return None
    near = [f for f in near_words(w.text) if corpus.form_count(f) >= _WELL_KNOWN]
    if not near:
        return None
    return Finding(
        "form.unknown", "unknown", w.i, with_words("{w}: क्या {f} कहना था?", "{w}: did you mean {f}?", w=w.text, f=near[0]),
        [with_words("{w} के अक्षर एक-एक करके देखिए: श/ष/स, न/ण, इ/ई, उ/ऊ।", "Check the letters of {w} one by one: ś/ṣ/s, n/ṇ, i/ī, u/ū.", w=w.text)],
        with_words("{w} बहुत कम मिलने वाला रूप है, और {f} बहुत आता है। यदि यही शब्द कहना था, तो इसे रहने दीजिए।", "{w} is very rare, and {f} is common. If you did mean this word, leave it.", w=w.text, f=near[0]), ("script.letters",),
        [Repair(with_words("{f} लिखिए", "Write {f}", f=f), (one(w, f),)) for f in near[:3]], confidence=0.6, weight=30)


def _support(w: W) -> int:
    """How common the commonest word is that has this form; 0 if nothing but far-fetched readings give it."""
    if not w.known or not w.rs or w.top.lemma in _ONLY_LAST and not w.top.members:
        return 0
    best = 0
    for r in w.rs:
        if r.source == "kosha" and r.finite and corpus.form_count(w.text):
            return _COMMON * 3                               # namasyati: a verb made from a noun, and used
        if r.source == "forms" and r.krt not in ("a_noun", "in_agent", "aka") and not (r.members and r.krt not in ("", "ta")):
            used = entry_count(r.entry)
            if used < _COMMON and r.finite and r.verb:
                used = max(used, _in_other_voice(r))         # tfpyati, counted under tfpati
            best = max(best, used, 1)
    return min(best, _COMPOUND) if w.top.members else best


_ONLY_LAST = frozenset({"rAja", "saKa", "aha"})              # shapes that rAjan, saKi, ahan take only at the end of a compound
_BOTH_IN_FUTURE = frozenset({"vft", "vfD", "SfD", "syand", "kxp", "kfp"})
_ESTABLISHED = 20                                            # uses in old texts after which nobody should be asked about a form
_WEAK_READING = 0.2
_WELL_KNOWN = 30                                             # uses of the word one letter away
_COMPOUND = 20                                               # a compound nobody has used is a weaker reading than a common simple word
_CLEARER = 25                                                # the word meant must be this many times commoner than the one read


def _doubtful(w: W) -> bool:
    support = _support(w)
    return support < _COMMON * 3 and (w.top is None or w.top.lemma in _ONLY_LAST or corpus.form_count(w.text) < 10)


# ------------------------------------------------------------------ rAmena

def _retroflex_n(w: W) -> Finding | None:
    """rAmena for rAmeRa, bAlakeRa for bAlakena (8.4.1-2). Old editions print karmAni too: then only a question."""
    if len(w.text) < 4 or w.any(lambda r: r.source == "forms" and not r.members):
        return None
    without = (w.text[:i] + "n" + w.text[i + 1 :] for i, x in enumerate(w.text) if x == "R")
    for form in (sandhi.retroflex(w.text), *(f for f in without if sandhi.retroflex(f) == f)):
        if form != w.text and any(r.source == "forms" and not r.members for r in readings(form)):
            break
    else:
        return None
    at = [i for i, (a, b) in enumerate(zip(w.text, form, strict=True)) if a != b]
    turned = form[at[0]] == "R"
    second = {_second_member(r.lemma.replace("-", "")) for r in readings(form) if r.source == "forms" and not r.members} - {""} if turned else set()
    if second and not any(set(x) & set("kKgGN") for x in second):
        return None                                          # mitraBAvena, mitraBAveRa: both are right (8.4.11)
    ending = next((x for x in _WITH_N if w.text.endswith(x)), "")
    sure = not second and corpus.form_count(w.text) <= _MISPRINTS and min(at) >= len(w.text) - len(ending)       # rohanaH may be a name of today
    if not sure and corpus.form_count(form) < _WELL_KNOWN:
        return None
    say = _turns(form) if turned else \
        with_words("ण् तभी बनता है जब उसी शब्द में पहले र्, ऋ या ष् हो और बीच में कोई रोकने वाला वर्ण न हो। यहाँ ऐसा नहीं है, इसलिए {f}।",
                   "ṇ appears only if r, ṛ or ṣ comes earlier in the word and no blocking sound stands between. That is not so here, so {f}.", f=form)
    return Finding(
        "form.retroflex", "error" if sure else "check", w.i, with_words("{w}: न या ण?", "{w}: n or ṇ?", w=w.text),
        [bi("शब्द को ज़ोर से पढ़िए। उसमें र्, ऋ या ष् कहाँ है?", "Read the word aloud. Where is r, ṛ or ṣ in it?"),
         bi("राम से रामेण बनता है, पर बालक से बालकेन। दोनों में अंतर क्या है?", "Rāma gives rāmeṇa, but bālaka gives bālakena. What is the difference?")],
        explained(say, "8.4.1"), ("8.4.1", "8.4.2"), [_change(w, form)], confidence=0.95, weight=95)


def _turns(form: str) -> Bi:
    return with_words("एक ही शब्द में र्, ऋ या ष् के बाद का न् ण् बन जाता है, भले बीच में स्वर, य्, व्, ह्, क-वर्ग या प-वर्ग हो। इसलिए {f}।",
                      "In one word n becomes ṇ after r, ṛ or ṣ, even with vowels, y, v, h or sounds of the k and p rows between. So {f}.", f=form)


@lru_cache(maxsize=2_000)
def _second_member(lemma: str) -> str:
    """BAva in mitraBAva, "" for a simple word: the part that has no r or z of its own, if both parts are words."""
    if lemma.endswith("maya"):
        return "maya"
    for i in range(2, len(lemma) - 2):
        head, rest = lemma[:i], lemma[i:]
        for tail in (rest, *(v + rest[1:] for v in _MELTED.get(rest[0], ""))):
            if set(tail) & set("rfFz"):
                continue
            if any(e.pos in ("n", "adj") and e.count >= _WELL_KNOWN for e in dictionary.by_lemma(tail)) and (head in _WITH_R or any(e.pos in ("n", "adj", "name") for e in dictionary.by_lemma(head if tail is rest else head + "a"))):
                return tail
    return ""


_MELTED = {"A": "aA", "e": "iI", "o": "uU", "E": "eE", "O": "oO"}
_WITH_R = frozenset({"pra", "parA", "pari", "nir", "dur", "antar"})
_MISPRINTS = 3
_WITH_N = ("AnAm", "ARAm", "InAm", "IRAm", "UnAm", "URAm", "ena", "eRa", "Ani", "ARi", "inA", "iRA", "unA", "uRA")


# ------------------------------------------------------------------ AgatvA

_PREFIXES = frozenset("pra parA apa sam saM anu ava nis nir niH vi A ni aDi api ati su ud ut aBi prati pari upa".split())
_REAL = {"saM": "sam", "nir": "nis", "niH": "nis", "ut": "ud"}


def _prefix_with_tva(w: W) -> Finding | None:
    if not w.text.endswith(("tvA", "wvA", "DvA", "QvA")) or w.known and not w.all(lambda r: r.source == "guess" or r.krt != "tva" and bool(r.members)):
        return None
    for prefix, r in _split_tva(w.text):
        verb = r.verb.model_copy(update={"prefixes": [prefix, *r.verb.prefixes], "padas": [], "derived": r.derived})
        good = nonfinite(verb, "ya_absolutive")
        if not good:
            continue
        return Finding(
            "form.prefix-tva", "error", w.i, bi("उपसर्ग लगी धातु में -त्वा नहीं आता", "A verb with a prefix does not take -tvā"),
            [with_words("{w} के आगे क्या जुड़ा है?", "What stands at the front of {w}?", w=w.text),
             with_words("{p} जैसा उपसर्ग लगते ही “करके” का चिह्न बदल जाता है।", "Once a prefix like {p} is there, the ending for “having done” changes.", p=prefix)],
            explained(with_words("{w} में {p} उपसर्ग है, इसलिए अंत में -य आता है: {f}।", "{w} has the prefix {p}, so the ending is -ya: {f}.", w=w.text, p=prefix, f=good[0]), "voice.absolutive"),
            ("7.1.37", "voice.absolutive"), [_change(w, good[0])], confidence=0.96, weight=95)
    return None


def _change(w: W, form: str) -> Repair:
    return Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=form), (one(w, form),))


def _split_tva(word: str) -> Iterator[tuple[str, R]]:
    for i in range(1, min(6, len(word) - 3)):
        for split in sandhi.splits(word, i, context="prefix"):
            if split.left not in _PREFIXES:
                continue
            for r in readings(split.right):
                if r.krt == "tva" and r.verb is not None:
                    yield _REAL.get(split.left, split.left), r


# ------------------------------------------------------------------ the voice of a verb

def _wrong_pada(w: W, he: bool) -> Finding | None:
    """laBati, SoBanti, vijayati. A form that texts do use, or that a rule allows in a special sense, is only questioned."""
    if corpus.form_count(w.text) >= _ESTABLISHED and not (w.text.endswith("eta") and w.top.pada == "A" and w.top.finite) and not _far_rarer(w):
        return None                                          # except Baveta for Bavet: a final a too many
    finite = [r for r in w.rs if r.finite and r.voice == "active"]
    if any(r.verb and r.verb.root == "ram" and "upa" in r.verb.prefixes for r in finite):
        return None                                          # uparamati and uparamate are both right (1.3.84, 1.3.85)
    if any(r.verb and r.verb.root in _BOTH_IN_FUTURE and r.lakara in ("lrt", "lrn") or r.verb and r.verb.root in ("kxp", "kfp") and r.lakara == "lut" for r in finite):
        return None                                          # vartsyati and vartizyate (1.3.92, 1.3.93)
    if not finite or any(r.finite and r.voice != "active" for r in w.rs) or any(r.nominal and r.score > (0.5 if he else 0.3) * w.top.score for r in w.rs):
        return None
    if he and len(finite) > 1:                               # saH Baveta: not "you all"
        finite = [r for r in finite if (r.person, r.number) == (3, 1)] or finite
    note: Bi | None = None
    target, rare_twin = finite[0], False
    for r in finite:
        verb = _own_verb(r)
        if verb is None or r.lakara in ("lan", "lun") and _without_augment(w.text, r):
            return None
        twin = _commoner_middle(w.text, r)
        if twin is None and (not verb.padas or r.pada in verb.padas):
            return None                                      # not a question of voice
        own = {f.text.slp1: f for f in _cell(verb, r)}
        if w.text not in own:
            continue
        if own[w.text].status == "rare" and own[w.text].note:
            note, target = own[w.text].note, r
            break
        if twin is None:
            return None                                      # a regular form of a real verb
        target, rare_twin = twin, own[w.text].status != "rare"   # janizyAmi: regular for a verb hardly ever used
        break
    good = [f.text.slp1 for f in _cell(_own_verb(target), target) if f.text.slp1 != w.text and f.status in ("usual", "permitted")]
    if not good:
        return None
    seen = corpus.form_count(w.text) or _in_other_voice(finite[0])
    text = explained(with_words("इस धातु का सामान्य रूप {f} है, {w} नहीं।", "The usual form of this verb is {f}, not {w}.", w=w.text, f=good[0]), "verb.pada")
    if note is not None:
        text = bi(f"{text.hi} {note.hi}", f"{text.en} {note.en}")
    elif seen:
        text = bi(f"{text.hi} पुराने ग्रन्थों में ऐसे रूप मिलते हैं, इसलिए इसे पक्की गलती नहीं कहा जा सकता; फिर भी व्याकरण का रूप लिखना अच्छा है।",
                  f"{text.en} Old texts do have such forms, so it cannot be called a plain mistake; still, the regular form is the better choice.")
    ids = ("verb.pada-prefix", "verb.pada") if target.verb and target.verb.prefixes else ("verb.pada",)
    return Finding(
        "form.pada", "check" if seen or note is not None or rare_twin else "error", w.i, bi("क्रिया के अंत दूसरे समूह के हैं", "The verb has the endings of the other set"),
        [with_words("{w} के अंत को देखिए।", "Look at the ending of {w}.", w=w.text),
         bi("क्रियाओं के अंत दो तरह के हैं: -ति, -न्ति और -ते, -न्ते। यह क्रिया किस समूह की है?", "Verbs end in -ti, -nti or in -te, -nte. To which set does this verb belong?")],
        text, ids, [_change(w, good[0])], confidence=0.92, weight=88)


def _far_rarer(w: W) -> bool:
    """paSyate stands in verse now and then, but paSyati twenty times as often."""
    if not w.is_finite or w.top.voice != "active" or w.top.pada != "A":
        return False
    usual = max((corpus.form_count(f) for f in conjugate(replace(w.top, pada="P"))), default=0)
    return usual > 10 * corpus.form_count(w.text)


def _in_other_voice(r: R) -> int:
    """How often texts use this verb with these endings at all, in the commonest forms."""
    verb = r.verb.model_copy(update={"padas": [r.pada or "P"], "derived": r.derived})
    return sum(corpus.form_count(f.text.slp1) for lakara, number in (("lat", 1), ("lat", 3), ("lan", 1), ("vidhilin", 1), ("lot", 1)) for f in _cell(verb, replace(r, lakara=lakara, person=3, number=number))[:1])


def _own_verb(r: R) -> VerbSpec | None:
    """The verb with the voices that the dictionary gives it."""
    entry = dictionary.get(r.entry) if r.entry else None
    verb = entry.verb if entry and entry.verb else r.verb
    return verb if verb is None or verb.derived == r.derived else verb.model_copy(update={"derived": r.derived})


def _cell(verb: VerbSpec | None, r: R):
    if verb is None:
        return []
    try:
        return forms.conjugate_cell(verb, r.lakara, r.person, r.number, "active")
    except Exception:                                        # a root that the engine does not know
        return []


def _commoner_middle(text: str, r: R) -> R | None:
    """sahAmi exists for a rare twin of sah; the common verb has only sahe."""
    if r.verb is None or r.derived:
        return None
    name = "-".join([*r.verb.prefixes, r.verb.root])
    twins = [e for g in (1, 4, 6) if (e := dictionary.get(f"{name}.v{g}")) and e.id != r.entry and e.verb]
    best = max(twins, key=lambda e: e.count, default=None)
    if best is None or best.verb.padas != ["A"] or best.count < 10 * max(1, entry_count(r.entry)):
        return None
    if text not in {f.text.slp1 for f in _cell(best.verb.model_copy(update={"padas": ["P"]}), r)}:
        return None                                          # another present stem: prINAti beside prIyate
    return replace(r, entry=best.id, verb=best.verb)


def _without_augment(text: str, r: R) -> bool:
    """BEzIH, as it stands after mA."""
    try:
        return any(f.text.slp1 == text for f in forms.without_augment(_own_verb(r), r.lakara, r.person, r.number, None))
    except Exception:                                        # a root that the engine does not know
        return True


# ------------------------------------------------------------------ a known word with a foreign ending

def _misformed(c: Clause, w: W) -> Finding | None:
    support = _support(w)
    if any(r.source == "forms" and not r.members and r.krt in ("at", "ana", "ta", "tavat") and entry_count(r.entry) >= _COMMON for r in w.rs):
        return None
    options = [m for m in sorted(_meant(w.text), key=lambda m: (-m[2], -_alike(m[0], w.text), m[0])) if m[0] != w.text and (support == 0 or m[2] >= 2.0 and entry_count(m[1].entry) > _CLEARER * support)][:6]
    if not options:
        return None
    form, r, _ = _fitting(c, w, options)
    if r.finite and any(_other_class(x, r) for x in w.rs):
        return None
    good = [form, *(f for f, *_ in options if f != form)]
    known = w.known and bool(w.rs) or options[0][2] < 2.0 or r.krt == "ana"   # old epics have -antI for -amAnA
    label, ids = _what(r), _rule_for(r)
    return Finding(
        "form.ending", "check" if known else "error", w.i,
        with_words("{w}: क्या {f} कहना था?", "{w}: did you mean {f}?", w=w.text, f=form) if known else with_words("{w}: ऐसा रूप नहीं बनता", "{w}: there is no such form", w=w.text),
        [with_words("{w} के अंत को देखिए।", "Look at the ending of {w}.", w=w.text),
         with_words("मूल शब्द {l} है। उसके रूप दूसरे ढंग से चलते हैं।", "The base word is {l}. It follows another pattern.", l=r.lemma)],
        explained(with_words(f"{{w}} में दूसरे शब्दों वाला अंत लगा है। {{l}} का यह रूप ({label[0]}) है {{f}}।",
                             f"{{w}} has the ending of another group of words. This form of {{l}} ({label[1]}) is {{f}}.", w=w.text, l=r.lemma, f=form), *ids),
        ids, [_change(w, f) for f in good[:3]], confidence=0.75 if known else 0.9, weight=87)


def _other_class(a: R, b: R) -> bool:
    """boDati beside buDyate: the list of roots has budh in both classes, so both are right, however rare one is."""
    return a.source == "forms" and a.finite and not a.members and bool(a.verb and b.verb) and a.verb.root == b.verb.root and a.verb.gana != b.verb.gana and not a.verb.derived and (a.person, a.number, a.lakara) == (b.person, b.number, b.lakara)


def _what(r: R) -> tuple[str, str]:
    if r.finite:
        return NUMBER[r.number].hi, NUMBER[r.number].en
    if r.krt == "tva":
        return "“करके”", "“having done”"
    if r.krt == "tum":
        return "“करने के लिए”", "“to do”"
    return f"{CASE_SHORT[r.case].hi}, {NUMBER[r.number].hi}", f"{CASE_SHORT[r.case].en}, {NUMBER[r.number].en}"


def _rule_for(r: R) -> tuple[str, ...]:
    if r.finite:
        return ("verb.irregular", "verb.class")
    if r.krt in ("tva", "tum", "ana"):
        return ({"tva": "voice.absolutive", "tum": "voice.infinitive", "ana": "voice.present-participle"}[r.krt],)
    if r.pos == "pron":
        return ("pron.sarva" if r.lemma in ("sarva", "anya", "viSva", "eka") else "pron.tad",)
    if r.lemma.endswith(("pati", "saKi")):
        return ("noun.pati",)
    for ending, rule in (("A", "noun.aa"), ("I", "noun.ii"), ("i", "noun.i-u"), ("u", "noun.i-u"), ("f", "noun.r"), ("mat", "noun.mat"), ("vat", "noun.mat"), ("an", "noun.an"), ("in", "noun.in"), ("vas", "noun.vas")):
        if r.lemma.endswith(ending):
            return (rule,)
    return ("noun.endings",)


def _fitting(c: Clause, w: W, options: list[tuple[str, R, float]]) -> tuple[str, R, float]:
    """The option that suits the neighbours: a verb in the person of its subject."""
    subjects = [x for x in c if x is not w and x.only(1)]

    def score(m: tuple[str, R, float]) -> float:
        r, value = m[1], m[2]
        if r.finite and any(x is not w for x in c if x.is_finite):
            value -= 3                                       # karmaH karoti: not two verbs
        if r.finite and subjects:
            person = {"asmad": 1, "yuzmad": 2}.get(subjects[0].lemma, 3)
            value += 5 if (r.person, r.number) == (person, subjects[0].top.number) else 0
        if r.case == 1 and c.verb is not None and subjects and not any((r.gender, r.number) == (y.gender, y.number) for x in subjects for y in x.rs):
            value -= 2
        return value

    return max(options, key=score)


def _alike(a: str, b: str) -> int:
    """Letters that two forms share from the start: vidvAn is nearer to vidvAnaH than vidaH is."""
    return next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))


def _meant(word: str) -> Iterator[tuple[str, R, float]]:
    seen = set()
    for form, r, value in (*_meant_verb(word), *_meant_nominal(word)):
        if form not in seen and form != word:
            seen.add(form)
            yield form, r, value


@lru_cache(maxsize=4_000)
def _lemma_entries(stem: str) -> tuple[tuple[str, str, NominalSpec, int], ...]:
    return tuple((e.id, e.pos, e.nominal, e.count) for e in dictionary.by_lemma(stem) if e.nominal and e.count >= _COMMON)


def _possible_lemmas(base: str) -> set[str]:
    stems = {base + e for e in _STEM_ENDINGS}
    if base[-1] in _FINAL_STOPS:                             # samrAw-asya from the nominative samrAw
        stems |= {base[:-1] + x for x in _FINAL_STOPS[base[-1]]}
    if base.endswith("Ar"):                                  # SrotAr-An from SrotAraH
        stems.add(base[:-2] + "f")
    if base.endswith(("A", "An", "At")):                     # BagavAn-am, pitA-sya: built on the nominative
        stems |= {r.lemma for r in readings(base) if r.case == 1 and r.number == 1 and r.pos != "name"}
    return stems


@lru_cache(maxsize=2_000)
def _meant_nominal(word: str) -> tuple[tuple[str, R, float], ...]:
    out = []
    for ending, cells in _NOMINAL_ENDINGS.items():
        base = word.removesuffix(ending)
        if base == word or len(base) < 2:
            continue
        for stem in sorted(_possible_lemmas(base)):
            for entry, pos, spec, count in _lemma_entries(stem):
                if stem.endswith("a") and pos != "pron" and ending != "yAm":
                    continue                                 # the a-pattern is the one the endings come from
                for case, number, genders in cells:
                    for gender in sorted(set(spec.genders) & set(genders)):
                        try:
                            made = [f.text.slp1 for f in forms.decline_cell(spec, gender, case, number) if f.status in ("usual", "permitted")]
                        except Exception:
                            continue
                        if not made or word in made or made[0][:2] != word[:2] or len(made[0]) < len(base) - 1:
                            continue
                        r = R(stem, entry, pos, gender, case, number, 0, "", "", "", "", "", "", 0.5, "forms", None, 0)
                        exact = 2.0 if stem in (base, base + "a") else 1.0
                        out.append((made[0], r, exact + min(1.0, count / 2000) + 0.2 * len(ending) + {"m": 0.3, "f": -0.3}.get(gender, 0)))
    return tuple(out)


@lru_cache(maxsize=2_000)
def _meant_verb(word: str) -> tuple[tuple[str, R, float], ...]:
    out: list[tuple[str, R, float]] = []
    for ending, (person, number) in _PERSON_ENDINGS.items():
        base = word.removesuffix(ending)
        if base == word or len(base) < 2:
            continue
        for future in ("izy", "sy"):                         # paSyizyati, gacCizyati
            present = base.removesuffix(future)
            if present != base and len(present) > 1:
                for r in _present_of(present):
                    if present.removesuffix("a") == r.verb.root or corpus.form_count(present + future + "ati"):
                        continue                             # milizyati: made from the root itself, and in use
                    out += [(f, replace(r, lakara="lrt", person=person, number=number), 4.0) for f in conjugate(r, person=person, number=number, lakara="lrt")]
        for r in _present_of(base):
            out += [(f, replace(r, person=person, number=number), 3.0) for f in conjugate(r, person=person, number=number, lakara="lat", any_pada=True)]
    for krt, endings in (("tva", ("yitvA", "itvA", "tvA", "yatvA", "atvA")), ("tum", ("itum", "tum", "atum"))):
        for ending in endings:
            base = word.removesuffix(ending)
            if base == word or len(base) < 2:
                continue
            for r in (*_present_of(base), *_root_named(base)):
                want = "ya_absolutive" if krt == "tva" and r.verb.prefixes else krt
                out += [(f, replace(r, krt=krt, lakara=""), 3.5) for f in nonfinite(r.verb, want)]
    for ending, gender, case, number in (("antI", "f", 1, 1), ("antaH", "m", 1, 3), ("antam", "m", 2, 1), ("an", "m", 1, 1)):
        base = word.removesuffix(ending)                     # sevan for sevamAnaH
        if base != word and len(base) > 1:
            for r in _present_of(base):
                if r.verb.padas == ["A"]:
                    made = R(r.lemma, r.entry, "adj", gender, case, number, 0, "", "", "", "ana", "", "", 0.5, "forms", r.verb, 0)
                    out += [(f, made, 3.5) for f in participle(r, "ana", gender, case, number)]
    return tuple(out)


@lru_cache(maxsize=4_000)
def _present_of(base: str) -> tuple[R, ...]:
    """Verbs whose present is base + ti: karo-ti, gacCa-ti, SfRo-ti; or whose root shows in it: rod-, gam-."""
    out: list[R] = []
    for text in (base + "ati", base + "ti", base + "ate", base + "te", base.removesuffix("a") + "Ati"):
        out += [r for r in readings(text) if (r.lakara, r.person, r.number, r.voice, r.derived) == ("lat", 3, 1, "active", "") and r.verb and entry_count(r.entry) >= _COMMON]
    return tuple(dict.fromkeys(out)) if out else _root_named(base)


@lru_cache(maxsize=4_000)
def _root_named(base: str) -> tuple[R, ...]:
    base = base.removesuffix("a") if len(base) > 2 else base
    names = {base}
    for strong, weak in (("o", "u"), ("e", "i"), ("ar", "f"), ("A", "a"), ("av", "U"), ("ay", "I")):
        if strong in base:
            i = base.rindex(strong)
            names.add(base[:i] + weak + base[i + len(strong):])
    found = [e for name in names for gana in range(1, 11) if (e := dictionary.get(f"{name}.v{gana}")) and e.verb and e.count >= _COMMON]
    found.sort(key=lambda e: -e.count)
    return tuple(R(e.lemma.slp1, e.id, "v", "", 0, 1, 3, "lat", "active", "", "", "", "", 0.5, "forms", e.verb, 0) for e in found[:3])


# ------------------------------------------------------------------ sItAsya, karomaH: two words that are one wrong form

def _read_apart(s: S) -> Iterator[Finding]:
    """sItAsya read as sItA asya, karomaH as kaH omaH, SrotArAn as SrotA arAn. It may be meant so, hence only a question."""
    for a, w in zip(s.words, s.words[1:], strict=False):
        if a.end < w.start or not a.known or not w.known:
            continue
        whole = to_slp1(s.text[a.start : w.end], s.script)
        whole = whole[:-1] + "m" if whole.endswith("M") else whole
        turned = sandhi.retroflex(whole) if w.text == "na" else whole
        if turned != whole and any(r.source == "forms" and not r.members and r.lemma == a.lemma for r in readings(turned)):
            yield Finding(                                   # grAmena, read as grAme na
                "form.retroflex", "check", a.i, with_words("{w}: न या ण?", "{w}: n or ṇ?", w=whole),
                [bi("शब्द को ज़ोर से पढ़िए। उसमें र्, ऋ या ष् कहाँ है?", "Read the word aloud. Where is r, ṛ or ṣ in it?"),
                 with_words("एक शब्द कहना है या दो: {a} + {b}?", "Do you mean one word, or two: {a} + {b}?", a=a.text, b="na")],
                explained(_turns(turned), "8.4.1"), ("8.4.1", "8.4.2"),
                [Repair(with_words("{f} लिखिए", "Write {f}", f=turned), (Change(a.i, w.i, (turned,)),)), Repair(with_words("या अलग लिखिए: {a} {b}", "Or write two words: {a} {b}", a=a.text, b="na"), (Change(a.i, w.i, (a.text, "na")),))],
                related=(w.i,), confidence=0.9, weight=95)
            continue
        if w.indeclinable and w.text != "asya" or a.indeclinable:
            continue
        after = s.words[w.i + 1] if w.i + 1 < len(s.words) else None
        if fault := glued_fault(whole):
            form, say, rule = fault
            yield Finding(
                "form.ending", "check" if corpus.form_count(whole) else "error", a.i, with_words("{w}: ऐसा रूप नहीं बनता", "{w}: there is no such form", w=whole),
                [with_words("{w} किन टुकड़ों से बना है? कौन-सा टुकड़ा बदलना चाहिए?", "Which parts is {w} made of, and which should change?", w=whole)],
                explained(say, rule), (rule,), [Repair(with_words("{f} लिखिए", "Write {f}", f=form), (Change(a.i, w.i, (form,)),))], confidence=0.93, weight=97)
            continue
        if corpus.form_count(whole) or w.text == "asya" and (after is None or not after.is_nominal):
            continue
        found = [m for m in _meant(whole) if m[1].lemma == a.lemma or m[1].finite and m[2] >= 3.0 and w.top.score < 0.6]
        if not found:
            continue
        form, r, _ = max(found, key=lambda m: m[2])
        ids = _rule_for(r)
        yield Finding(
            "form.ending", "check", a.i, with_words("{w}: क्या {f} कहना था?", "{w}: did you mean {f}?", w=whole, f=form),
            [with_words("{w} के अंत को देखिए।", "Look at the ending of {w}.", w=whole), with_words("{a} के रूप दूसरे ढंग से चलते हैं।", "{a} follows another pattern.", a=r.lemma)],
            explained(with_words("जैसा लिखा है, उसे दो शब्द पढ़ा जाएगा: {a} + {b}। एक शब्द कहना हो तो {f}।", "As written this reads as two words, {a} + {b}. For one word write {f}.", a=a.text, b=w.text, f=form), *ids), ids,
            [Repair(with_words("{f} लिखिए", "Write {f}", f=form), (Change(a.i, w.i, (form,)),))], related=(w.i,), confidence=0.85, weight=97)


# ------------------------------------------------------------------ aprAviSan

def _augment_before_prefix(w: W) -> Finding | None:
    """apraviSan for prAviSan: the a- of the past stands between prefix and verb."""
    if not w.text.startswith("a") or len(w.text) < 6 or w.any(lambda r: r.finite or r.source == "forms" and not r.members):
        return None
    rest = w.text[1:]
    for i in range(1, min(6, len(rest) - 2)):
        for split in sandhi.splits(rest, i, context="prefix"):
            if split.left not in _PREFIXES:
                continue
            past = next((r for r in readings("a" + split.right) if r.lakara == "lan" and r.source == "forms" and entry_count(r.entry) >= _COMMON), None)
            if past is None:
                continue
            prefix = _REAL.get(split.left, split.left)
            right = sandhi.join(prefix, "a" + split.right, context="prefix")[0].text
            if right == w.text or not any(r.lakara == "lan" for r in readings(right)):
                continue
            return Finding(
                "form.augment", "check" if w.known else "error", w.i, bi("भूतकाल का “अ-” गलत जगह है", "The a- of the past is in the wrong place"),
                [with_words("{w} में उपसर्ग कौन-सा है, और धातु कहाँ से शुरू होती है?", "Which part of {w} is the prefix, and where does the verb begin?", w=w.text)],
                explained(with_words("“अ-” उपसर्ग {p} के बाद, धातु के ठीक पहले लगता है: {f}।", "The a- goes after the prefix {p}, right before the verb: {f}.", p=prefix, f=right), "tense.augment"), ("tense.augment", "tense.lan"), [_change(w, right)], confidence=0.93, weight=95)
    return None


# ------------------------------------------------------------------ words nobody knows

_SLIPS = {"S": "zs", "z": "Ss", "s": "Sz", "n": "RYN", "R": "n", "i": "I", "I": "i", "u": "U", "U": "u", "a": "A", "A": "a", "b": "v", "v": "b", "t": "wT", "w": "tW", "d": "qD", "q": "dQ",
          "T": "tW", "W": "Tw", "D": "dQ", "Q": "Dq", "k": "K", "K": "k", "g": "G", "G": "g", "c": "C", "C": "c", "j": "J", "J": "j", "p": "P", "P": "p", "B": "b", "f": "F", "e": "E", "E": "e",
          "o": "O", "O": "o", "m": "M", "M": "m"}
_EASY = frozenset("SzsnRiIuUbv")                            # sounds that Hindi speech hardly tells apart


@lru_cache(maxsize=2_000)
def near_words(word: str) -> tuple[str, ...]:
    """Known words one slip away, the commonest first."""
    made: dict[str, float] = {}

    def add(candidate: str, price: float) -> None:
        if candidate and candidate != word:
            made[candidate] = min(price, made.get(candidate, 9.0))

    for i, c in enumerate(word):
        for other in _SLIPS.get(c, ""):
            add(word[:i] + other + word[i + 1 :], 1.0 if c in _EASY else 1.4)
        if i and word[i - 1] == c:
            add(word[:i] + word[i + 1 :], 1.0)
        elif c not in "aAiIuUfeEoO" and 0 < i < len(word) - 1:
            add(word[: i + 1] + word[i:], 1.2)
    if word[-1] in "aAiIuUeEoO":
        add(word + "H", 1.0)
        add(word + "m", 1.2)
    if word[-1] == "a":
        add(word[:-1], 0.8)
    if word[-1] in "HM":
        add(word[:-1], 1.2)
    if word[-1] not in "aAiIuUeEoOHM":
        add(word + "a", 1.2)
        add(word + "aH", 1.4)
    for old, new, price in (("ri", "f", 1.0), ("f", "ri", 1.2), ("ru", "f", 1.0), ("f", "ru", 1.2), ("gy", "jY", 1.0), ("C", "kz", 1.0), ("kz", "C", 1.2), ("ArSIv", "ASIrv", 0.5), ("fpy", "fpay", 0.5)):
        if old in word:
            add(word.replace(old, new, 1), price)
    ranked = []
    for candidate, price in made.items():
        standing = sandhi.pausa(candidate)
        found = [a for a in dictionary.lookup_form(standing) if a.source == "forms"]
        if not found:
            continue
        uses = corpus.form_count(standing)
        common = max(entry_count(a.entry_id or "") for a in found)
        if uses or common > 20:
            ranked.append((min(3.0, uses / 20) + min(2.0, common / 500) - 2 * price, standing))
    ranked.sort(reverse=True)
    return tuple(dict.fromkeys(c for _, c in ranked[:4]))


def _unknown(w: W) -> Finding:
    near = near_words(w.text) if len(w.text) > 2 else ()
    hi = "इसका अर्थ यह नहीं कि शब्द गलत है: यह किसी का नाम हो सकता है, नया शब्द, या बहुत कम आने वाला रूप।"
    en = "That does not mean it is wrong. It may be a name, a new word or a rare form."
    say = with_words("क्या आप {f} लिखना चाहते थे? " + hi, "Did you mean {f}? " + en, f=near[0]) if near else bi(hi, en)
    hint = with_words("{w} के अक्षर एक-एक करके देखिए: श/ष/स, न/ण, इ/ई, उ/ऊ।", "Check the letters of {w} one by one: ś/ṣ/s, n/ṇ, i/ī, u/ū.", w=w.text) if near else bi("यदि यह नाम है तो इसे रहने दीजिए।", "If it is a name, leave it.")
    return Finding(
        "form.unknown", "unknown", w.i, with_words("{w}: यह शब्द मेरे पास नहीं है", "{w}: I do not know this word", w=w.text), [hint], say, ("script.letters",),
        [Repair(with_words("{f} लिखिए", "Write {f}", f=f), (one(w, f),)) for f in near[:3]], confidence=0.4 if w.top is not None else 0.6, weight=10)
