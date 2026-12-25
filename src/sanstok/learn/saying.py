"""The meaning of a made sentence in Hindi and in English."""

from __future__ import annotations

from ..contracts import Bi
from .material import Verb
from .scenes import Scene, Who

# ------------------------------------------------------------------ Hindi verbs

_SPECIAL = {                                       # future I, he, you, they; command to तुम, to आप
    "दे": ("दूँगा", "देगा", "दोगे", "देंगे", "दो", "दीजिए"),
    "ले": ("लूँगा", "लेगा", "लोगे", "लेंगे", "लो", "लीजिए"),
    "पी": ("पिऊँगा", "पिएगा", "पिओगे", "पिएँगे", "पिओ", "पीजिए"),
    "हो": ("होऊँगा", "होगा", "होगे", "होंगे", "होओ", "होइए"),
    "कर": ("करूँगा", "करेगा", "करोगे", "करेंगे", "करो", "कीजिए"),
}


def _future(stem: str) -> tuple[str, ...]:
    head, _, last = stem.rpartition(" ")
    if last in _SPECIAL:
        made = _SPECIAL[last]
    elif last[-1] in "ाआो":
        made = tuple(last + x for x in ("ऊँगा", "एगा", "ओगे", "एँगे", "ओ", "इए"))
    else:
        made = tuple(last + x for x in ("ूँगा", "ेगा", "ोगे", "ेंगे", "ो", "िए"))
    return tuple(f"{head} {x}".strip() for x in made)


def past(verb: Verb) -> tuple[str, ...]:
    """one m, many m, one f, many f"""
    if verb.past:
        return verb.past
    if verb.hindi[-1] in "ाआो":
        return tuple(verb.hindi + x for x in ("या", "ए", "ई", "ईं"))
    if verb.hindi[-1] == "ी":
        return tuple(verb.hindi[:-1] + x for x in ("िया", "िए", "ी", "ीं"))
    if verb.hindi[-1] == "े":
        return tuple(verb.hindi[:-1] + x for x in ("िया", "िए", "ी", "ीं"))
    return tuple(verb.hindi + x for x in ("ा", "े", "ी", "ीं"))


# ------------------------------------------------------------------ Hindi

_PRONOUN_HI = {(1, 1): ("मैं", "मुझ", "मुझे"), (1, 2): ("हम दोनों", "हम दोनों", "हम दोनों को"), (1, 3): ("हम", "हम", "हमें"),
               (2, 1): ("तुम", "तुम", "तुम्हें"), (2, 2): ("तुम दोनों", "तुम दोनों", "तुम दोनों को"), (2, 3): ("तुम सब", "तुम सब", "तुम सबको"),
               (3, 1): ("वह", "उस", "उसे"), (3, 2): ("वे दोनों", "उन दोनों", "उन दोनों को"), (3, 3): ("वे", "उन", "उन्हें")}


def _polite_hi(who: Who) -> tuple[str, str, str]:
    you = {1: "आप", 2: "आप दोनों", 3: "आप सब"}[who.number]
    return you, you, you + ("को" if who.number != 2 else " को")


def hindi_who(who: Who, after: str = "", object_: bool = False) -> str:
    """A noun or pronoun with what belongs to it, in the form the next Hindi word asks for."""
    if who.pronoun:
        plain, oblique, to = _polite_hi(who) if who.polite else _PRONOUN_HI[who.person, who.number]
        if after == "को":
            return to
        if after == "ने":
            return {"मुझ": "मैंने", "उस": "उसने", "उन": "उन्होंने", "हम": "हमने", "तुम": "तुमने"}.get(oblique, f"{oblique} ने")
        if after in ("का", "के", "की") or after.startswith("के "):
            tail = after[2:]
            mine = {"मुझ": "मेर", "हम": "हमार", "तुम": "तुम्हार"}.get(oblique)
            return f"{mine}{ {'का': 'ा', 'के': 'े', 'की': 'ी'}[after[:2]] }{tail}" if mine else f"{oblique}{'' if ' ' not in oblique else ' '}{after}"
        return f"{oblique if after else plain} {after}".strip() if " " in oblique else f"{oblique}{after}" if after else plain
    noun = who.noun
    oblique = bool(after) or object_
    many = who.number > 1
    said = noun.hindi[2 * many + oblique]
    if who.count:
        said = f"{who.count[0]} {said}"
    elif who.number == 2:
        said = f"दोनों {said}"
    elif many and not oblique and noun.hindi[0] == noun.hindi[2]:
        said = f"कई {said}"
    if who.adjective:
        shape = 2 if noun.hindi_feminine else 1 if many or oblique else 0
        head, _, last = said.rpartition(" ")
        said = f"{head} {who.adjective.hindi[shape]} {last}".strip()
    if who.owner:
        belongs = "की" if noun.hindi_feminine else "के" if many or oblique else "का"
        said = f"{hindi_who(who.owner, belongs)} {said}"
    return f"{said} {after}".strip()


def _middle(scene: Scene) -> tuple[list[str], Who | None]:
    """What stands between doer and verb, and the thing the Hindi verb may agree with."""
    said, direct = [], None
    for place, x in scene.others:
        after = place.after or ("को" if place.role == "object" and not x.pronoun and x.noun.animate or place.role == "object" and x.pronoun else "")
        goal = place.role == "place" and not after
        if goal and x.number > 1:
            after = "को"
        if not after and not goal:
            direct = x
        said.append(hindi_who(x, after, object_=goal))
    return said, direct


def hindi_parts(scene: Scene) -> list[str]:
    return _middle(scene)[0]


def infinitive(scene: Scene) -> str:
    """पढ़ना, or पढ़नी where the thing done is feminine."""
    verb, direct = scene.verb, _middle(scene)[1]
    fixed_feminine = len(set(verb.past)) == 1 and verb.past[0].endswith("ी")
    return verb.hindi + ("नी" if fixed_feminine or direct and direct.feminine_hindi else "ने" if direct and direct.number > 1 else "ना")


def hindi(scene: Scene) -> str:
    verb, who, tense = scene.verb, scene.subject, scene.lakara
    said, direct = _middle(scene)
    if verb.liked:
        return " ".join([*said, hindi_who(who), _hindi_verb(scene, who, None), "।"]).replace(" ।", "।")
    if tense == "vidhilin":
        subject = hindi_who(who, "को")
    elif tense == "lan" and verb.ne:
        subject = hindi_who(who, "ने")
    else:
        subject = hindi_who(who)
    negative = ["नहीं"] if scene.negative else []
    when = [scene.adverb[1]] if scene.adverb else []
    return " ".join([*when, subject, *said, *negative, _hindi_verb(scene, who, direct)]) + "।"


def _hindi_verb(scene: Scene, who: Who, direct: Who | None) -> str:
    verb, tense = scene.verb, scene.lakara
    feminine = who.feminine_hindi
    many = who.number > 1 or who.polite or bool(who.noun and "honoured" in who.noun.groups)
    unsure = who.pronoun and who.person != 3       # मैं जाता/जाती हूँ
    if tense == "lat":
        copula = {1: "हैं" if many else "हूँ", 2: "हो", 3: "हैं" if many else "है"}[who.person]
        ending = "ती" if feminine else "ते" if many or who.person == 2 else "ता"
        said = f"{verb.hindi}{ending}"
        if unsure and not many:
            said += f"/{verb.hindi.split()[-1]}ती"
        return f"{said} {copula}"
    if tense == "lan":
        done = past(verb)
        if verb.ne:
            doer = direct
            return done[2 * doer.feminine_hindi + (doer.number > 1)] if doer else done[0]
        if unsure and who.number == 1:
            return f"{done[who.person == 2]}/{done[2]}"
        return done[2 * feminine + many]
    future = _future(verb.hindi)
    if tense == "lrt":
        said = future[2] if who.person == 2 else future[3] if many else future[0] if who.person == 1 else future[1]
        turned = said[:-1] + "ी"
        return turned if feminine else f"{said}/{turned.split()[-1]}" if unsure and who.number == 1 else said
    if tense == "lot":
        if who.person == 2 or who.polite:
            return future[5 if who.polite else 4]
        return (future[3] if many else future[0] if who.person == 1 else future[1])[:-2]
    return f"{infinitive(scene)} चाहिए"


# ------------------------------------------------------------------ English

_PRONOUN_EN = {(1, 1): ("I", "me", "my"), (1, 2): ("we two", "the two of us", "our"), (1, 3): ("we", "us", "our"),
               (2, 1): ("you", "you", "your"), (2, 2): ("you two", "you two", "your"), (2, 3): ("you all", "you all", "your"),
               (3, 1): ("he", "him", "his"), (3, 2): ("the two of them", "the two of them", "their"), (3, 3): ("they", "them", "their")}


def english_who(who: Who, subject: bool = False) -> str:
    if who.polite:
        return _PRONOUN_EN[2, who.number][0]
    if who.pronoun:
        if who.person == 3 and who.number == 1 and who.gender == "f":
            return "she" if subject else "her"
        return _PRONOUN_EN[who.person, who.number][0 if subject else 1]
    one, many = who.noun.english
    said = many if who.number > 1 else one
    if who.adjective:
        said = f"{who.adjective.english} {said}"
    if who.count:
        return f"{who.count[1]} {said}"
    if who.number == 2:
        said = f"two {said}"
    if who.owner:
        return f"{_owner(who.owner)} {said}"
    return said if not who.noun.counted else f"the {said}"


def _owner(who: Who) -> str:
    if who.polite:
        return "your"
    if who.pronoun:
        return "her" if who.person == 3 and who.number == 1 and who.gender == "f" else _PRONOUN_EN[who.person, who.number][2]
    said = english_who(who)
    return f"{said}'" if said.endswith("s") else f"{said}'s"


def english_parts(scene: Scene) -> list[str]:
    others = [" ".join(x for x in (place.before, english_who(w)) if x) for place, w in scene.others]
    if len(others) == 2 and scene.others[0][0].before == "to":
        return [others[1], others[0]]              # gives the fruit to the boy
    return others


def english(scene: Scene) -> str:
    verb, who, tense = scene.verb, scene.subject, scene.lakara
    others = english_parts(scene)
    if verb.liked:
        who = scene.others[0][1]
        others = [english_who(scene.subject)]
    subject = english_who(who, subject=True)
    alone = who.person == 3 and who.number == 1 and not who.polite
    base, he, past = verb.english
    be = base.startswith("be ")
    rest = base[3:]
    not_ = " not" if scene.negative else ""
    if tense == "lat":
        now = "am" if who.person == 1 and who.number == 1 else "is" if alone else "are"
        said = f"{now}{not_} {rest}" if be else f"{'does' if alone else 'do'} not {base}" if not_ else he if alone else base
    elif tense == "lan":
        then = "was" if who.person != 2 and who.number == 1 and not who.polite else "were"
        said = f"{then}{not_} {rest}" if be else f"did not {base}" if not_ else past
    elif tense == "lrt":
        said = f"will{not_} {base}"
    elif tense == "lot":
        parts = [base, *others] if who.person == 2 or who.polite else ["let", english_who(who), base, *others]
        return capital(" ".join(parts))
    else:
        said = f"should{not_} {base}"
    when = [scene.adverb[2]] if scene.adverb else []
    return capital(" ".join([subject, said, *others, *when]))


def capital(text: str) -> str:
    return text[0].upper() + text[1:] + "."


def meaning(scene: Scene) -> Bi:
    """What the sentence says, with a word on what Hindi or English leaves open."""
    who = scene.subject
    hi, en = hindi(scene), english(scene)
    if who.noun and "honoured" in who.noun.groups and who.number == 1 and not (scene.lakara == "lan" and scene.verb.ne) and scene.lakara != "vidhilin":
        hi += f" (एक {who.noun.hindi[0]})"
    hi_note, en_note = _which(who, scene.lakara) or next((_which(x, "") for _, w in scene.others for x in (w, w.owner) if x and _which(x, "")),
                                                         ("", ""))
    return Bi(hi=hi + hi_note, en=en + en_note)


def _which(who: Who, lakara: str) -> tuple[str, str] | None:
    """What a pronoun leaves open: a man or a woman, one or two."""
    if who.polite or who.pronoun and who.person == 3 and who.gender:
        hi, en = (" (पुरुष)", "a man") if who.gender == "m" else (" (स्त्री)", "a woman")
        if who.number > 1:
            en = en.removeprefix("a ").replace("an", "en")
        if who.polite:
            return hi, f" (politely, to {en})"
        return hi, f" ({en})" if who.number > 1 else ""
    if who.pronoun and who.person == 2:
        said = {1: " (you: one person)", 2: " (you: two people)", 3: " (you: several people)"}[who.number]
        return "", said if who.number == 1 or lakara == "lot" else ""
    return None
