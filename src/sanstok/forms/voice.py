"""Parasmaipada or atmanepada: which set of endings a verb takes when the subject is the doer.

Three layers, first match wins:
1. what the caller's `VerbSpec.padas` says. That is about the plain verb: a derived one follows its own rules
   (1.3.57-62, 1.3.74, 1.3.86-89), whatever its root does;
2. the table below: prefix and meaning (1.3.17-1.3.93), from note 04 §4, each row read against the Kashika;
3. the marker of the root in the Dhatupatha (1.3.12, 1.3.72, 1.3.78), which Vidyut reads.

"AP" and "PA" mean that meaning decides, or that the choice is free; the likelier one comes first.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from ..contracts import Bi
from . import engine
from .engine import Verb
from .roots import Root


@dataclass(frozen=True)
class Choice:
    pada: str                # "P" or "A"
    rule: str                # sutra
    note: Bi | None = None   # filled when both voices are possible
    listed: bool = True      # False: asked for by the caller, but the grammar does not give the verb this voice


@dataclass(frozen=True)
class Row:
    root: str
    gana: int
    prefixes: str            # the prefix next to the root, one of these; "-" none, "*" any other
    padas: str
    rule: str
    a: tuple[str, str] = ("", "")   # when atmanepada (Hindi, English), if meaning decides
    p: tuple[str, str] = ("", "")   # when parasmaipada


_OWN = ("जब काम का फल करने वाले को मिले", "when the doer gets the benefit")
_OTHER = ("जब फल किसी और को मिले, या यह बताना ज़रूरी न हो", "when someone else benefits, or it does not matter")
_NO_OBJECT = ("जब क्रिया का कर्म न हो", "when the verb has no object")
_OBJECT = ("जब क्रिया का कर्म हो", "when the verb has an object")
_ELSE = ("बाक़ी अर्थों में", "in other senses")

# A row with two padas and no texts is a free choice.
ROWS = [
    Row("viS", 6, "ni", "A", "1.3.17"),
    Row("krI", 9, "pari vi ava", "A", "1.3.18"),
    Row("ji", 1, "vi parA", "A", "1.3.19"),
    Row("dA", 3, "A", "A", "1.3.20"),
    Row("krIq", 1, "anu sam pari A", "A", "1.3.21"),
    Row("sTA", 1, "sam ava pra vi", "A", "1.3.22"),
    Row("sTA", 1, "-", "PA", "1.3.23", ("अपने मन की बात प्रकट करने, या किसी को निर्णायक मानने में", "of showing one's feelings, or of relying on someone's judgement"), _ELSE),
    Row("sTA", 1, "A", "PA", "1.3.22", ("जब अर्थ हो “प्रतिज्ञा के साथ मानना”", "in the sense “maintain, assert”"), _ELSE),
    Row("sTA", 1, "ud", "PA", "1.3.24", ("जब अर्थ हो “किसी काम के लिए जुटना”", "in the sense “strive for something”"),
        ("जब अर्थ हो “उठ खड़ा होना”", "in the sense “stand up, rise”")),
    Row("sTA", 1, "upa", "AP", "1.3.25", ("पूजा, मेल-मित्रता, या “उपस्थित होना” (बिना कर्म)", "worship, joining, making friends, or “be present” without an object"),
        ("जब अर्थ केवल “पास जाना” हो", "in the plain sense “go up to”")),
    Row("tap", 1, "ud vi", "AP", "1.3.27", ("बिना कर्म, या अपना ही अंग तपाना: “चमकना, तपना”", "without an object, or warming one's own body: “shine, glow”"),
        ("जब किसी और चीज़ को तपाया जाए", "when something else is heated")),
    Row("yam", 1, "A", "AP", "1.3.28", ("बिना कर्म, अपना अंग, या अपने लाभ के लिए", "without an object, of one's own body, or for one's own benefit"), _ELSE),
    Row("han", 2, "A", "PA", "1.3.28", ("बिना कर्म, या अपना ही अंग पीटना", "without an object, or striking one's own body"),
        ("जब किसी और को मारा जाए", "when someone or something else is struck")),
    Row("gam", 1, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("pracC", 6, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("pracC", 6, "A", "AP", "1.3.21", ("जब अर्थ हो “विदा माँगना”", "in the sense “take leave”"), _ELSE),
    Row("fcC", 6, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("svf", 1, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("f", 1, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("f", 3, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("Sru", 1, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("vid", 2, "sam", "AP", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("dfS", 1, "sam", "PA", "1.3.29", _NO_OBJECT, _OBJECT),
    Row("hve", 1, "ni sam upa vi", "A", "1.3.30"),
    Row("hve", 1, "A", "PA", "1.3.31", ("जब अर्थ हो “ललकारना”", "in the sense “challenge”"), ("जब अर्थ हो “बुलाना”", "in the sense “call”")),
    Row("kf", 8, "aDi", "PA", "1.3.33", ("जब अर्थ हो “दबा लेना, जीतना”", "in the sense “overcome”"), ("जब अर्थ हो “अधिकारी बनाना”", "in the sense “put in charge”")),
    Row("kf", 8, "vi", "PA", "1.3.34", ("आवाज़ निकालना, या बिना कर्म “बदल जाना”", "of making sounds, or without an object: “change”"),
        ("जब किसी चीज़ को बिगाड़ा या बदला जाए", "when something is changed or spoilt")),
    Row("kf", 8, "upa", "PA", "1.3.32", ("जब अर्थ हो “सेवा करना”, या फल अपने लिए हो", "in the sense “serve”, or for one's own benefit"), _ELSE),
    Row("kf", 8, "pra", "PA", "1.3.32", ("साहस, वर्णन या उपयोग के अर्थ में, या फल अपने लिए हो", "of daring, reciting or using, or for one's own benefit"), _ELSE),
    Row("kf", 8, "anu parA", "P", "1.3.79"),
    Row("nI", 1, "upa", "PA", "1.3.36", ("जब अर्थ हो “शिष्य बनाना, उपनयन करना”", "in the sense “initiate as a pupil”"), ("जब अर्थ हो “पास ले जाना”", "in the sense “bring near”")),
    Row("nI", 1, "vi", "PA", "1.3.36", ("जब अपना क्रोध आदि दूर किया जाए, या ऋण चुकाया जाए", "of getting rid of one's own anger and the like, or paying off a debt"), _ELSE),
    Row("kram", 1, "-", "PA", "1.3.43"),
    Row("kram", 1, "pra", "AP", "1.3.42", ("जब अर्थ हो “शुरू करना”", "in the sense “begin”"), ("जब अर्थ हो “चल पड़ना”", "in the sense “set out”")),
    Row("kram", 1, "upa", "AP", "1.3.42", ("जब अर्थ हो “शुरू करना”", "in the sense “begin”"), ("जब अर्थ हो “पास आना”", "in the sense “come near”")),
    Row("kram", 1, "parA", "AP", "1.3.39", ("जब बिना रुकावट, उत्साह से बढ़ना हो", "of advancing unhindered and with spirit"), _ELSE),
    Row("kram", 1, "A", "PA", "1.3.40", ("सूर्य, चन्द्र, तारे के उगने में", "of the rising of sun, moon or star"), ("जब अर्थ हो “चढ़ाई करना, क़दम रखना”", "in the sense “attack, step on”")),
    Row("kram", 1, "vi", "AP", "1.3.41", ("क़दम बढ़ाने, पराक्रम के अर्थ में", "of stepping, striding"), _ELSE),
    Row("jYA", 9, "-", "PA", "1.3.76", _OWN, _OTHER),
    Row("jYA", 9, "apa", "A", "1.3.44"),
    Row("jYA", 9, "prati", "A", "1.3.46"),
    Row("jYA", 9, "sam", "AP", "1.3.46", _ELSE, ("जब अर्थ हो “तड़प कर याद करना”", "in the sense “remember with longing”")),
    Row("vad", 1, "-", "PA", "1.3.47", ("जब अर्थ हो “चमक कर, अधिकार से बोलना” या “प्रयत्न करना”", "of brilliant or masterly speech, or effort"), _ELSE),
    Row("vad", 1, "vi", "AP", "1.3.47", ("जब अर्थ हो “झगड़ना, मतभेद होना”", "in the sense “dispute”"), _ELSE),
    Row("vad", 1, "upa", "AP", "1.3.47", ("जब अर्थ हो “मनाना, फुसलाना”", "in the sense “coax”"), _ELSE),
    Row("vad", 1, "anu", "PA", "1.3.49", ("बिना कर्म, मनुष्यों के मिलता-जुलता बोलने में", "without an object, of people speaking alike"), ("जब अर्थ हो “दोहराना”", "in the sense “repeat”")),
    Row("vad", 1, "apa", "AP", "1.3.73", _OWN, _OTHER),
    Row("gF", 6, "ava", "A", "1.3.51"),
    Row("gF", 6, "sam", "AP", "1.3.52", ("जब अर्थ हो “वचन देना, मान लेना”", "in the sense “promise, agree”"), ("जब अर्थ हो “निगलना”", "in the sense “swallow”")),
    Row("car", 1, "ud", "PA", "1.3.53", ("जब कर्म हो: “लाँघ कर जाना”", "with an object: “transgress, leave”"), ("बिना कर्म: “ऊपर उठना, निकलना”", "without an object: “rise, issue”")),
    Row("car", 1, "sam", "PA", "1.3.54", ("जब साथ में सवारी तृतीया में हो", "with the vehicle in the instrumental"), _ELSE),
    Row("yam", 1, "upa", "A", "1.3.56"),
    Row("yam", 1, "sam ud", "PA", "1.3.75", _OWN, ("जब फल किसी और को मिले, या बात ग्रन्थ की हो", "when someone else benefits, or of a book")),
    Row("yuj", 7, "sam", "PA", "1.3.72", _OWN, _OTHER),
    Row("yuj", 7, "pra upa ud ni anu aBi vi A aDi ati ava apa pari prati api", "A", "1.3.64"),
    Row("Buj", 7, "-", "AP", "1.3.66", ("जब अर्थ हो “खाना, भोगना”", "in the sense “eat, enjoy”"), ("जब अर्थ हो “रक्षा करना, राज करना”", "in the sense “protect, rule”")),
    Row("Buj", 7, "upa pari sam aBi anu", "A", "1.3.66"),
    Row("Buj", 7, "*", "AP", "1.3.66", ("जब अर्थ हो “खाना, भोगना”", "in the sense “eat, enjoy”"), ("जब अर्थ हो “रक्षा करना”", "in the sense “protect”")),
    Row("as", 4, "*", "PA", "1.3.30"),
    Row("Uh", 1, "*", "PA", "1.3.30"),
    Row("sajj", 1, "- *", "PA", "1.3.78"),
    Row("nAT", 1, "- *", "PA", "1.3.21", ("जब अर्थ हो “आशा रखना, चाहना”", "in the sense “hope for”"), _ELSE),
    Row("kzip", 6, "aBi prati ati", "P", "1.3.80"),
    Row("vah", 1, "pra", "P", "1.3.81"),
    Row("mfz", 4, "pari", "P", "1.3.82"),
    Row("ram", 1, "vi A pari", "P", "1.3.83"),
    Row("ram", 1, "upa", "PA", "1.3.85"),
]

# Where two prefixes together decide.
PAIRS = [
    Row("dA", 3, "vi A", "PA", "1.3.20", ("जब किसी और का मुँह खोला जाए", "when someone else's mouth is opened"), ("“मुँह खोलना” के अर्थ में", "in the sense “open the mouth”")),
    Row("vad", 1, "sam pra", "AP", "1.3.48", ("जब लोग एक साथ बोलें", "of people speaking together"), ("पशु-पक्षियों के लिए", "of animals and birds")),
    Row("vad", 1, "vi pra", "AP", "1.3.50"),
]

# 1.3.57-59. Otherwise a desiderative takes the voice of its verb (1.3.62).
_DESIDERATIVE_A = {"jYA": ("anu",), "Sru": ("prati", "A"), "smf": (), "dfS": ()}

# 1.3.86-88: causatives that are always parasmaipada. The third group, "verbs without an object whose doer is
# a living being", is open; these are its commonest members and the examples of the Kashika.
_CAUSATIVE_P = {"buD": "1.3.86", "yuD": "1.3.86", "naS": "1.3.86", "jan": "1.3.86", "pru": "1.3.86", "dru": "1.3.86",
                "sru": "1.3.86", "aS": "1.3.87", "Buj": "1.3.87", "gF": "1.3.87", "cal": "1.3.87", "kamp": "1.3.87",
                "cup": "1.3.87", "As": "1.3.88", "SI": "1.3.88"}

_BOTH_FREE = Bi(hi="परस्मैपद और आत्मनेपद दोनों ठीक हैं।", en="Both sets of endings (parasmaipada and atmanepada) are right.")
_BENEFIT = Bi(
    hi="यह धातु दोनों तरह के प्रत्यय लेती है। नियम से आत्मनेपद तब आता है जब फल करने वाले को मिले, पर अच्छे लेखक भी यह भेद हमेशा नहीं रखते।",
    en="This root takes both sets of endings. By rule the atmanepada set shows that the doer gets the benefit, "
       "but good authors do not always keep to this.")
_FRIGHTEN = Bi(hi="आत्मनेपद: जब डर या अचरज स्वयं करने वाले से हो। परस्मैपद: जब किसी साधन से डराया या चकित किया जाए।",
               en="Atmanepada: when the doer in person is what frightens or amazes. Parasmaipada: when it is done by some means.")
_RECIPROCAL = Bi(hi="आत्मनेपद तब, जब दो जन एक-दूसरे के साथ वही काम करें (अदला-बदली); नहीं तो धातु का अपना पद।",
                 en="Atmanepada when two sides do the action to each other; otherwise the root's own voice.")
_MOTION_OR_INJURY = {"gam", "sfp", "i", "yA", "han", "hiMs", "kram", "car", "Bid"}


def _meaning(row: Row) -> Bi | None:
    if len(row.padas) == 1:
        return None
    if not row.a[0]:
        return _BOTH_FREE
    return Bi(hi=f"आत्मनेपद: {row.a[0]}। परस्मैपद: {row.p[0]}।", en=f"Atmanepada: {row.a[1]}. Parasmaipada: {row.p[1]}.")


# Roots whose present-stem suffix decides: SIyate 1.3.60, ftIyate 3.1.29, panAyati 3.1.28.
_BY_SUFFIX = {"Sad": "A", "fti": "A", "pan": "P"}


@lru_cache(maxsize=4096)
def own_padas(root: Root) -> str:
    """The voices of the bare root. Its marker tells: N or a low accent, atmanepada; Y or a falling accent, both."""
    if root.gana == 10:                       # mantrayate; the mantrati without -ay- does not make it a verb in -ti
        given = {p: engine.finite(Verb(root), "lat", 3, 1, "active", p) for p in "PA"}
        return "".join(p for p in "PA" if any("aya" in t for t in given[p])) or "".join(p for p in "PA" if given[p])
    if root.name in _BY_SUFFIX:
        return _BY_SUFFIX[root.name]
    if re.search(r"(~\\r?z?|N)$", root.upadesha):
        return "A"
    return "PA" if re.search(r"(~\^r?z?|Y)$", root.upadesha) else "P"


@lru_cache(maxsize=1)
def _table() -> dict[tuple[str, int, tuple[str, ...]], Row]:
    out = {(r.root, r.gana, (p,) if p != "-" else ()): r for r in ROWS for p in r.prefixes.split()}
    return out | {(r.root, r.gana, tuple(r.prefixes.split())): r for r in PAIRS}


def _canonical(prefix: str) -> str:
    return {"AN": "A", "ut": "ud", "nir": "nis", "dur": "dus"}.get(prefix, prefix)


def _row(verb: Verb) -> Row | None:
    prefixes = tuple(_canonical(p) for p in verb.upasargas)
    keys = [prefixes[-2:], prefixes[-1:], ("*",)] if prefixes else [()]
    return next((_table()[k] for p in keys if (k := (verb.root.name, verb.root.gana, p)) in _table()), None)


@lru_cache(maxsize=8192)
def choose(verb: Verb, wanted: tuple[str, ...] = ()) -> tuple[Choice, ...]:
    """The voices of the active for this verb, the likelier first."""
    row = None if verb.derived == "causative" else _row(verb)
    if wanted:
        allowed = {c.pada: c for c in choose(verb)}
        return tuple(allowed.get(p, Choice(p, "", listed=False)) for p in wanted)
    name, prefix = verb.root.name, _canonical(verb.upasargas[-1]) if verb.upasargas else ""
    if verb.derived == "intensive":
        return (Choice("A", "1.3.12"),)
    if verb.derived == "desiderative" and name in _DESIDERATIVE_A and verb.root.gana != 4:
        if prefix in _DESIDERATIVE_A[name]:
            return (Choice("P", "1.3.58" if name == "jYA" else "1.3.59"),)
        return Choice("A", "1.3.57"), Choice("P", "", listed=False)      # epics write P too: DCS SuSrUz- A 38, P 22
    if verb.derived == "causative":
        if name in ("BI", "smi"):
            return Choice("A", "1.3.68", _FRIGHTEN), Choice("P", "1.3.74", _FRIGHTEN)
        if name in _CAUSATIVE_P and not (name == "gF" and verb.root.gana != 6):
            return (Choice("P", _CAUSATIVE_P[name]),)
        if name == "i" and verb.root.upadesha.endswith("N"):
            return (Choice("P", "1.3.86"),)
        return Choice("P", "1.3.74", _BENEFIT), Choice("A", "1.3.74", _BENEFIT)
    if row:
        note = _meaning(row)
        return tuple(Choice(p, row.rule, note) for p in row.padas)
    own = own_padas(verb.root)
    if tuple(_canonical(p) for p in verb.upasargas[-2:]) == ("vi", "ati") and name not in _MOTION_OR_INJURY and own != "A":
        return tuple(Choice(p, "1.3.14", _RECIPROCAL) for p in ("PA" if own == "P" else own))
    if own == "PA":
        return Choice("P", "1.3.72", _BENEFIT), Choice("A", "1.3.72", _BENEFIT)
    return tuple(Choice(p, "1.3.12" if p == "A" else "1.3.78") for p in own)


# Roots whose voice changes with the tense: dyut and its group, aorist (1.3.91); vft and its group, future (1.3.92);
# kfp (1.3.93); mf (1.3.61); Sad (1.3.60). Vidyut knows them.
_OPTIONAL = Bi(hi="इस काल में दोनों तरह के प्रत्यय ठीक हैं।", en="In this tense both sets of endings are right.")
_BY_TENSE = ({f"01.{n:04}": "1.3.91" for n in range(842, 862)} | {f"01.{n:04}": "1.3.92" for n in range(862, 866)}
             | {"01.0866": "1.3.93", "06.0139": "1.3.61", "01.0991": "1.3.60", "06.0164": "1.3.60"})


@lru_cache(maxsize=16384)
def in_tense(verb: Verb, lakara: str, wanted: tuple[str, ...] = ()) -> tuple[Choice, ...]:
    """Like `choose`, for one tense."""
    rule = _BY_TENSE.get(verb.root.code)
    if not rule or verb.derived not in ("", "desiderative"):
        return choose(verb, wanted)
    given = [p for p in "AP" if engine.finite(verb, lakara, 3, 1, "active", p)]
    if not given or set(wanted) & set(given):
        return choose(verb, wanted)                              # else mamAra, marizyati, although mf is asked for in A
    return tuple(Choice(p, rule if len(given) > 1 or p == "P" else "1.3.12", _OPTIONAL if len(given) > 1 else None)
                 for p in given)
