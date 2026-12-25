"""One plain line for each word of a sentence we built: what it does there, and why it has this form."""

from __future__ import annotations

from ..contracts import Bi, Entry, Form, Sa
from .agreement import Agrees
from .roles import Placed
from .wording import CASES, GENDERS, HOW_MANY, NUMBERS, ROLES, TENSES, WHO, bi, krt, sentence
from .words import gloss


def _named(entry_id: str) -> Bi:
    word = gloss(entry_id)
    if entry_id.endswith(":causative"):
        return bi(f"“{word.hi}” का “करवाना” वाला रूप", f"“{word.en}”, in the form for having someone do it")
    return bi(f"“{word.hi}”", f"“{word.en}”")


def _shown(form: Sa) -> Bi:
    return bi(f": {form.deva}।", f": {form.iast}.")


def participant(word: Entry, role: str, placed: Placed, form: Form, *, forced: Bi | None = None) -> Bi:
    name, what, case = _named(word.id), ROLES.get(role, ROLES["other"]), CASES[placed.case]
    asked = placed.question
    if role != "agent" and placed.subject:
        line = bi(f"{name.hi} पर काम होता है, और इस वाक्य में ज़ोर उसी पर है। इसलिए {case.hi}",
                  f"{name.en} is what the action falls on, and this sentence puts the stress on it. So {case.en}")
    else:
        line = bi(f"{name.hi} यहाँ {what.hi} है ({asked.hi}), इसलिए {case.hi}", f"{name.en} is {what.en} here ({asked.en}), so {case.en}")
    many = _many(form.features.number)
    end = _shown(form.text)
    line = bi(f"{line.hi}{many.hi}{end.hi}", f"{line.en}{many.en}{end.en}")
    for note in (forced, placed.note):
        if note:
            line = with_note(line, sentence(note))
    return line


def _many(number: int | None) -> Bi:
    if number in (None, 1):
        return bi("", "")
    return bi(f"; {HOW_MANY[number].hi} हैं, इसलिए {NUMBERS[number].hi}", f"; there are {HOW_MANY[number].en}, so {NUMBERS[number].en}")


def adjective(word: Entry, noun: Entry, form: Form) -> Bi:
    name, head, f, end = _named(word.id), _named(noun.id), form.features, _shown(form.text)
    if f.gender is None:
        return bi(f"{name.hi} {head.hi} के साथ है और उसी की विभक्ति लेता है ({CASES[f.case].hi}){end.hi}",
                  f"{name.en} goes with {head.en} and takes its case ({CASES[f.case].en}){end.en}")
    return bi(f"{name.hi} {head.hi} के बारे में है, इसलिए उसी जैसा रूप: {GENDERS[f.gender].hi}, {CASES[f.case].hi}, {NUMBERS[f.number].hi}{end.hi}",
              f"{name.en} describes {head.en}, so it matches it: {GENDERS[f.gender].en}, {CASES[f.case].en}, {NUMBERS[f.number].en}{end.en}")


def beside_noun(word: Entry, noun: Entry, form: Form) -> Bi:
    """A noun beside a noun: rAjA daSaraTaH."""
    name, head, end = _named(word.id), _named(noun.id), _shown(form.text)
    return bi(f"{name.hi} और {head.hi} एक ही के लिए हैं, इसलिए दोनों की विभक्ति एक है{end.hi}",
              f"{name.en} and {head.en} are the same one, so both have the same case{end.en}")


def owner(word: Entry, noun: Entry, form: Form) -> Bi:
    name, head, end = _named(word.id), _named(noun.id), _shown(form.text)
    return bi(f"{head.hi} किसका? {name.hi} का। “का, के, की” के लिए {CASES[6].hi}{end.hi}",
              f"Whose {head.en}? Of {name.en}. For “of” or “’s”, {CASES[6].en}{end.en}")


def governed(word: Entry, by: Entry, placed: Placed, form: Form) -> Bi:
    """putreRa saha: the little word decides the case."""
    name, end = _named(word.id), _shown(form.text)
    return bi(f"“{by.lemma.deva}” ({gloss(by.id).hi}) के साथ {CASES[placed.case].hi} आती है, इसलिए {name.hi}{end.hi}",
              f"{by.lemma.iast} ({gloss(by.id).en}) takes {CASES[placed.case].en}, so {name.en}{end.en}")


def counted(word: Entry, noun: Entry, form: Form) -> Bi:
    name, head, end = _named(word.id), _named(noun.id), _shown(form.text)
    return bi(f"{name.hi}: बीस और उससे ऊपर की संख्या स्वयं एकवचन संज्ञा है। {head.hi} बहुवचन में रहता है, विभक्ति दोनों की एक{end.hi}",
              f"{name.en}: from twenty on a number is itself a singular noun. {head.en} stays plural, and both have the same case{end.en}")


def counted_of(noun: Entry, number: Entry, form: Form) -> Bi:
    name, count, end = _named(noun.id), _named(number.id), _shown(form.text)
    return bi(f"{count.hi} जैसी बड़ी संख्या “किसका” पूछती है, इसलिए {name.hi} {CASES[6].hi} बहुवचन में{end.hi}",
              f"A large number such as {count.en} asks “of what?”, so {name.en} is in the genitive plural{end.en}")


def predicate(word: Entry, subject: Entry | None, form: Form, case: int, noun: bool) -> Bi:
    name, end = _named(word.id), _shown(form.text)
    about = _named(subject.id) if subject else bi("करने वाले", "the doer")
    if case == 3:
        return bi(f"{name.hi} {about.hi} के बारे में है। यहाँ करने वाला तृतीया में है, इसलिए यह शब्द भी{end.hi}",
                  f"{name.en} says what {about.en} is. The doer is in the instrumental here, so this word is too{end.en}")
    if noun:
        return bi(f"{name.hi} बताता है कि {about.hi} क्या है, इसलिए दोनों प्रथमा में। लिंग अपना ही रहता है{end.hi}",
                  f"{name.en} says what {about.en} is, so both are in the nominative. It keeps its own gender{end.en}")
    f = form.features
    return bi(f"{name.hi} {about.hi} के बारे में है, इसलिए उसी जैसा रूप: {GENDERS[f.gender or 'm'].hi}, {NUMBERS[f.number].hi}{end.hi}",
              f"{name.en} describes {about.en}, so it matches it: {GENDERS[f.gender or 'm'].en}, {NUMBERS[f.number].en}{end.en}")


def particle(word: Entry, form: Form, why: Bi | None = None) -> Bi:
    name = _named(word.id)
    line = bi(f"{name.hi}। यह शब्द कभी नहीं बदलता।", f"{name.en}. This word never changes.")
    return bi(f"{line.hi} {why.hi}", f"{line.en} {why.en}") if why else line


def adverb(word: Entry, form: Form) -> Bi:
    name, end = _named(word.id), _shown(form.text)
    return bi(f"“कैसे?” बताने के लिए विशेषण नपुंसकलिंग, द्वितीया, एकवचन में आता है: {name.hi}{end.hi}",
              f"To say “how”, an adjective stands in the neuter, accusative, singular: {name.en}{end.en}")


# ------------------------------------------------------------------ the verb

def _who(agrees: Agrees) -> Bi:
    return WHO[agrees.person, agrees.number]


def verb(verb_id: str, form: Form, agrees: Agrees | None, *, alone: bool = False) -> Bi:
    """`agrees` is the subject; None for an impersonal verb. `alone` = no subject is written."""
    name, f, end = _named(verb_id), form.features, _shown(form.text)
    tense = TENSES[f.lakara]
    if agrees is None:
        return bi(f"{name.hi}, {tense.hi}। यहाँ केवल काम कहा गया है, इसलिए क्रिया सदा “वह, एक” वाले रूप में रहती है{end.hi}",
                  f"{name.en}, {tense.en}. Only the action is stated here, so the verb always keeps the form for “it, one”{end.en}")
    who = _who(agrees)
    if alone:
        return bi(f"{name.hi}, {tense.hi}। करने वाला क्रिया के रूप से ही पता चलता है: {who.hi}{end.hi}",
                  f"{name.en}, {tense.en}. The form itself shows who acts: {who.en}{end.en}")
    if f.voice == "passive":
        return bi(f"{name.hi}, {tense.hi}, कर्मवाच्य। क्रिया अब कर्म के साथ चलती है ({who.hi}){end.hi}",
                  f"{name.en}, {tense.en}, passive. The verb now agrees with what is acted on ({who.en}){end.en}")
    return bi(f"{name.hi}, {tense.hi}। क्रिया करने वाले के साथ चलती है ({who.hi}){end.hi}",
              f"{name.en}, {tense.en}. The verb agrees with the doer ({who.en}){end.en}")


def verb_form(verb_id: str, form: Form, agrees: Agrees | None, tells_doer: bool) -> Bi:
    """gatavAn, gataH, kartavyam."""
    name, f, end = _named(verb_id), form.features, _shown(form.text)
    kind = krt(f.krt)
    if agrees is None:
        return bi(f"{name.hi}, {kind.hi}। यहाँ कर्म नहीं है, इसलिए सदा नपुंसकलिंग एकवचन{end.hi}",
                  f"{name.en}, {kind.en}. There is no object here, so it is always neuter singular{end.en}")
    follows = bi("करने वाले", "the doer") if tells_doer else bi("कर्म", "what is acted on")
    return bi(f"{name.hi}, {kind.hi}। यह {follows.hi} के साथ संज्ञा की तरह चलता है: {GENDERS[f.gender].hi}, {NUMBERS[f.number].hi}{end.hi}",
              f"{name.en}, {kind.en}. It matches {follows.en} like an adjective: {GENDERS[f.gender].en}, {NUMBERS[f.number].en}{end.en}")


def helper(form: Form) -> Bi:
    tense = {"lan": bi("“था”: बात पहले की है", "“had been”: this was earlier still"),
             "vidhilin": bi("“होना चाहिए, हो सकता है”", "“may be, should be”"),
             "lrt": bi("“होगा”", "“will be”")}.get(form.features.lakara, bi("“है”", "“is”"))
    end = _shown(form.text)
    return bi(f"{tense.hi}{end.hi}", f"{tense.en}{end.en}")


JOINED = {
    "ca": bi("“और”। यह जोड़े हुए शब्दों में आख़िरी के बाद आता है, पहले कभी नहीं।", "“and”. It comes after the last of the joined words, never first."),
    "vA": bi("“या”। यह आख़िरी शब्द के बाद आता है, और क्रिया पास वाले शब्द के साथ चलती है।", "“or”. It comes after the last word, and the verb agrees with the word nearest to it."),
}
NA = bi("“नहीं”। क्रिया से ठीक पहले आता है।", "“not”. It stands right before the verb.")
MA = bi("“मत”। मना करने के लिए “न” नहीं, “मा” आता है।", "“don’t”. To forbid something we use mā, not na.")
AFTER_MA = bi("“मा” के बाद यह साहित्यिक भूतकाल का रूप है, आगे के “अ” के बिना; अर्थ भूतकाल का नहीं, मनाही का है। सरल गद्य में “मा” के साथ आज्ञा का रूप भी चलता है।",
              "After mā stands the literary past without its a- in front; the sense is not past, it forbids. Simple prose also uses mā with the command form.")
KIM = bi("हाँ या ना वाला प्रश्न “किम्” से शुरू होता है।", "A yes-or-no question begins with kim.")
API = bi("हाँ या ना वाला प्रश्न वाक्य के आरम्भ में “अपि” से भी बनता है।", "A yes-or-no question can also begin with api.")
IS_OPTIONAL = bi("“है” के लिए वर्तमान काल का यह शब्द छोड़ा भी जा सकता है।", "In the present this word for “is” may also be left out.")
ADDED_PRONOUN = bi("“-त, -तवत्” वाले रूप से पता नहीं चलता कि बात “मैं” की है या “तुम” की, इसलिए सर्वनाम लिखना पड़ता है।",
                   "A form in -ta or -tavat does not show “I” or “you”, so the pronoun has to be written.")
SMA = bi("वर्तमान काल के साथ “स्म” लगने पर अर्थ भूतकाल का हो जाता है।", "With the present tense, sma makes the sense past.")
THINGS_MIXED = bi("पुंलिंग और स्त्रीलिंग वस्तुएँ साथ हों तो आप्टे और काले पुंलिंग लिखते हैं, स्पाइयर नपुंसकलिंग। यहाँ पुंलिंग लिया गया है।",
                  "For a masculine and a feminine thing together Apte and Kale write the masculine, Speijer the neuter. Here it is masculine.")


def with_note(line: Bi, note: Bi) -> Bi:
    return bi(f"{line.hi} {note.hi}", f"{line.en} {note.en}")
