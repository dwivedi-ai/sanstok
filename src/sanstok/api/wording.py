"""Short names the screens need in both languages: kinds of words, topics."""

from __future__ import annotations

from ..contracts import Bi, Entry


def _bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


_KINDS = {
    "n": _bi("संज्ञा", "noun"), "adj": _bi("विशेषण", "adjective"), "pron": _bi("सर्वनाम", "pronoun"), "num": _bi("संख्या", "number word"),
    "v": _bi("क्रिया", "verb"), "ind": _bi("अव्यय (कभी नहीं बदलता)", "unchanging word"), "name": _bi("नाम", "name"),
    "prefix": _bi("उपसर्ग", "prefix"),
}
_GENDERS = {"m": _bi("पुंलिंग", "masculine"), "f": _bi("स्त्रीलिंग", "feminine"), "n": _bi("नपुंसकलिंग", "neuter")}

_TOPICS = {
    "adjectives": _bi("विशेषण", "Describing words"), "animals": _bi("पशु-पक्षी", "Animals"), "art": _bi("कला", "Art"),
    "beauty": _bi("सुंदरता", "Beauty"), "being": _bi("होना", "Being"), "body": _bi("शरीर", "The body"),
    "change": _bi("बदलाव", "Change"), "childhood": _bi("बचपन", "Childhood"), "color": _bi("रंग", "Colours"),
    "conflict": _bi("झगड़ा और युद्ध", "Conflict"), "death": _bi("मृत्यु", "Death"), "dress": _bi("कपड़े और गहने", "Clothes and ornaments"),
    "family": _bi("परिवार", "Family"), "faults": _bi("दोष", "Faults"), "feelings": _bi("मन के भाव", "Feelings"),
    "food": _bi("खाना-पीना", "Food and drink"), "future": _bi("भविष्य", "The future"), "giving": _bi("देना-लेना", "Giving and taking"),
    "home": _bi("घर", "Home"), "hope": _bi("आशा", "Hope"), "knowing": _bi("जानना", "Knowing"), "language": _bi("भाषा", "Language"),
    "learning": _bi("पढ़ाई", "Learning"), "life": _bi("जीवन", "Life"), "light": _bi("प्रकाश", "Light"),
    "linking": _bi("जोड़ने वाले शब्द", "Linking words"), "manner": _bi("कैसे, किस ढंग से", "How, in what way"),
    "memory": _bi("याद", "Memory"), "modern": _bi("आज की चीज़ें", "Modern things"), "motion": _bi("आना-जाना", "Movement"),
    "names": _bi("नाम", "Names"), "nature": _bi("प्रकृति", "Nature"), "number": _bi("गिनती", "Numbers"), "people": _bi("लोग", "People"),
    "places": _bi("जगहें", "Places"), "play": _bi("खेल", "Play"), "question": _bi("सवाल के शब्द", "Question words"),
    "religion": _bi("धर्म", "Religion"), "rest": _bi("आराम", "Rest"), "senses": _bi("देखना, सुनना, छूना", "The senses"),
    "size": _bi("आकार", "Size"), "society": _bi("समाज", "Society"), "speech": _bi("बोलना", "Speaking"), "things": _bi("चीज़ें", "Things"),
    "thinking": _bi("सोचना", "Thinking"), "time": _bi("समय", "Time"), "trade": _bi("व्यापार", "Trade"), "travel": _bi("यात्रा", "Travel"),
    "trust": _bi("भरोसा", "Trust"), "virtue": _bi("अच्छे गुण", "Virtues"), "water": _bi("पानी", "Water"), "wish": _bi("इच्छा", "Wishes"),
    "work": _bi("काम", "Work"),
}


NOUNS_FROM_VERBS = {
    "ana_noun": _bi("क्रिया से बनी संज्ञा, -अन: करना", "noun of action in -ana: the doing"),
    "ti_noun": _bi("क्रिया से बनी संज्ञा, -ति: करना", "noun of action in -ti: the doing"),
    "a_noun": _bi("क्रिया से बनी संज्ञा, -अ: करना", "noun of action in -a: the doing"),
    "tr": _bi("करने वाला, -तृ", "the doer, in -tṛ"), "aka": _bi("करने वाला, -अक", "the doer, in -aka"),
    "in_agent": _bi("करने वाला, -इन्", "the doer, in -in"),
}


def kind_of(entry: Entry) -> Bi:
    """पुंलिंग संज्ञा / masculine noun."""
    kind = _KINDS[entry.pos]
    if entry.pos not in ("n", "name") or entry.nominal is None or len(entry.nominal.genders) != 1:
        return kind
    gender = _GENDERS[entry.nominal.genders[0]]
    return _bi(f"{gender.hi} {kind.hi}", f"{gender.en} {kind.en}")


def topic(name: str) -> Bi:
    return _TOPICS.get(name, _bi(name, name))
