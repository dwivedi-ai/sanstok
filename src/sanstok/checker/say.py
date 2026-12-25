"""The words of the checker: names of cases, numbers and persons for someone who knows no grammar, and small helpers.

Hindi and English say the same thing. A grammar word is explained where it is used, and the plain sentence of the rule card
follows the finding, so that the text of a rule is written in one place only.
"""

from __future__ import annotations

from .. import library
from ..contracts import Bi
from ..text import deva, iast


def bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


def q(slp1: str) -> tuple[str, str]:
    """A Sanskrit word inside a sentence, for each language."""
    return f"“{deva(slp1)}”", f"“{iast(slp1)}”"


def with_words(hi: str, en: str, **words: str) -> Bi:
    """Fills {a}, {b} ... with Sanskrit words, in Devanagari for Hindi and in Latin letters for English."""
    shown = {k: q(v) for k, v in words.items()}
    return Bi(hi=hi.format(**{k: v[0] for k, v in shown.items()}), en=en.format(**{k: v[1] for k, v in shown.items()}))


CASE = {
    1: bi("पहली विभक्ति (प्रथमा, करने वाला)", "nominative (the doer)"),
    2: bi("दूसरी विभक्ति (द्वितीया, जिस पर काम हो: “को”)", "accusative (the thing acted on)"),
    3: bi("तीसरी विभक्ति (तृतीया: “से, के द्वारा”)", "instrumental (“by, with”)"),
    4: bi("चौथी विभक्ति (चतुर्थी: “के लिए, को”)", "dative (“for, to”)"),
    5: bi("पाँचवीं विभक्ति (पञ्चमी: जहाँ से अलग हो, “से”)", "ablative (“from”)"),
    6: bi("छठी विभक्ति (षष्ठी: “का, के, की”)", "genitive (“of”)"),
    7: bi("सातवीं विभक्ति (सप्तमी: “में, पर”)", "locative (“in, on”)"),
    8: bi("सम्बोधन (पुकारना: “हे”)", "vocative (calling someone)"),
}
CASE_SHORT = {
    1: bi("प्रथमा", "nominative"), 2: bi("द्वितीया", "accusative"), 3: bi("तृतीया", "instrumental"), 4: bi("चतुर्थी", "dative"),
    5: bi("पञ्चमी", "ablative"), 6: bi("षष्ठी", "genitive"), 7: bi("सप्तमी", "locative"), 8: bi("सम्बोधन", "vocative"),
}
NUMBER = {1: bi("एकवचन (एक)", "singular (one)"), 2: bi("द्विवचन (दो)", "dual (two)"), 3: bi("बहुवचन (तीन या अधिक)", "plural (three or more)")}
GENDER = {"m": bi("पुल्लिंग", "masculine"), "f": bi("स्त्रीलिंग", "feminine"), "n": bi("नपुंसकलिंग", "neuter"), "": bi("", "")}
PERSON = {1: bi("“मैं/हम” वाला रूप", "“I/we” form"), 2: bi("“तुम” वाला रूप", "“you” form"), 3: bi("“वह/वे” वाला रूप", "“he/they” form")}


def rule_text(*ids: str) -> tuple[str, str]:
    """The plain sentence of the first of these rule cards."""
    for i in ids:
        card = library.rule(i)
        if card:
            return card.say.hi, card.say.en
    return "", ""


def explained(what: Bi, *rules: str) -> Bi:
    """What is wrong here, then the rule."""
    hi, en = rule_text(*rules)
    return Bi(hi=f"{what.hi} {hi}".strip(), en=f"{what.en} {en}".strip())
