"""Which case each participant takes: from the frame of the verb, then the voice.

The frames are the library's (notes 06). What is added here: the cases any verb may have beside it, the passive, and
the few things we refuse because the reader could not tell who does what.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import lru_cache
from typing import NamedTuple

from .. import library
from ..contracts import Bi, Case, Derived, Frame, Voice
from ..library import FrameSet
from .errors import CannotBuild
from .wording import CASES, bi

# Cases a participant may take beside any verb: means and cause 2.3.18, 2.3.23; for whose sake 2.3.13; starting point
# 2.3.28; place and time 2.3.36, 2.3.64, how long 2.3.5, within what time 2.3.6; companion 2.3.19.
ANYWHERE: dict[str, tuple[Case, ...]] = {
    "instrument": (3, 5), "recipient": (4,), "source": (5,), "place": (7,), "time": (7, 2, 3), "companion": (3,),
}
_ASK = {
    "instrument": bi("किससे?", "with what? by what?"), "recipient": bi("किसके लिए?", "for whom?"),
    "source": bi("कहाँ से, किससे?", "from where? from whom?"), "place": bi("कहाँ?", "where?"),
    "time": bi("कब?", "when?"), "companion": bi("किसके साथ?", "with whom?"),
}
_CARD = {1: "2.3.46", 2: "2.3.2", 3: "2.3.18", 4: "2.3.13", 5: "2.3.28", 6: "2.3.50", 7: "2.3.36", 8: "2.3.47"}

# 3.4.72: with these -ta may tell of the doer: verbs of motion, verbs without an object, and seven named roots.
_MOTION = frozenset({"gam", "yA", "i", "vraj", "car", "cal", "kram", "pat", "DAv", "viS", "sf", "ruh", "Ap"})
_NAMED = frozenset({"Sliz", "SI", "sTA", "As", "vas", "jan", "ruh", "jF"})
_AP_WITH = "pra"                                             # prAptaH is active, plain AptaH is not (notes 05)
_AS_WHAT = frozenset({"kf.v8", "man.v4", "A-mnA.v1", "jYA.v9", "vid.v2", "pac.v1", "prati-vac.v2"})
_SAME_TO_A_LEARNER = {"object": "content", "content": "object"}
_CAUSEE_AS_SUBJECT = frozenset({"kf.v8", "hf.v1"})           # 1.4.53 lets these two take the one made to act as object


class Placed(NamedTuple):
    """The answer for one participant."""
    case: Case
    question: Bi
    rules: tuple[str, ...]
    note: Bi | None = None
    subject: bool = False


def split_id(verb_id: str) -> tuple[str, Derived]:
    plain, _, derived = verb_id.partition(":")
    return plain, derived or ""


@lru_cache(maxsize=2048)
def frame_sets(verb_id: str) -> tuple[FrameSet, ...]:
    plain, derived = split_id(verb_id)
    return tuple(library.frame_sets(plain, derived=derived))


def takes_object(verb_id: str) -> bool | None:
    """Has the verb something it acts on? None when nobody has looked."""
    sets = frame_sets(verb_id)
    if not sets or sets[0].basis == "unknown":
        return None
    return any(f.role in ("object", "content") and 2 in f.cases and f.status == "rule" or i in s.passive
               for s in sets for i, f in enumerate(s.frames))


def ta_tells_doer(verb_id: str, root: str, prefixes: list[str]) -> bool:
    """gataH "has gone": may -ta agree with the doer? (3.4.72, notes 05)"""
    if split_id(verb_id)[1]:
        return False
    if root == "Ap":
        return prefixes[-1:] == [_AP_WITH]
    return root in _MOTION or root in _NAMED or takes_object(verb_id) is False


# ------------------------------------------------------------------ choosing the meaning

def _frame_for(one: FrameSet, role: str, taken: set[int]) -> int | None:
    if role == "causee":
        return _causee(one)
    found = [i for i, f in enumerate(one.frames) if f.role == role and i not in taken]
    return min(found, key=lambda i: one.frames[i].status == "attested", default=None)


def _causee(one: FrameSet) -> int | None:
    """The one made to act: "whom does one get to do it?", else the one shown or told, else the object (1.4.52)."""
    for role in ("other", "recipient", "object"):
        for index, frame in enumerate(one.frames):
            if frame.role == role and not frame.question.en.startswith("through"):    # through whom: a go-between
                return index
    return None


def _match(one: FrameSet, wanted: list[str]) -> dict[str, int]:
    """Role -> index of its frame, for the roles this meaning of the verb knows."""
    found: dict[str, int] = {}
    for role in sorted(wanted, key=lambda r: r != "causee"):   # the one made to act first: the thing may then be "content"
        index = _frame_for(one, role, set(found.values()))
        if index is None and role in _SAME_TO_A_LEARNER:      # satyaM vadati: "what?" is the content of saying
            index = _frame_for(one, _SAME_TO_A_LEARNER[role], set(found.values()))
        if index is not None:
            found[role] = index
    return found


def choose(verb_id: str, wanted: list[str], voice: Voice) -> tuple[FrameSet, dict[str, int]]:
    """The meaning of the verb that has a place for the most participants, the first listed one among equals.

    A special meaning with endings of its own must be the only one with room for a word: "the king stands" is tizWati, for
    tizWate "reveals his feelings" (1.3.23), and "knows with the mind" is no jAnIte (2.3.51).
    """
    sets = [s for s in frame_sets(verb_id) if s.voice in (None, voice)]
    if not sets:
        raise CannotBuild("इस क्रिया का यह रूप इस अर्थ में नहीं आता।", "This verb is not used this way.")

    def rank(one: FrameSet) -> tuple[int, bool, int]:
        match = _match(one, wanted)
        special = one is not sets[0] and one.pada is not None
        fits = sum(not special or role not in ANYWHERE for role in match)
        missing = sum(f.required and f.role != "agent" and i not in match.values() for i, f in enumerate(one.frames))
        return -fits, special, missing
    best = min(sets, key=rank)
    return best, _match(best, wanted)


# ------------------------------------------------------------------ cases

def place(verb_id: str, wanted: Mapping[str, Case | None], voice: Voice) -> tuple[FrameSet, dict[str, Placed]]:
    """The case of every participant. `wanted` maps each role to the case the writer insists on, or None."""
    one, match = choose(verb_id, [r for r in wanted if r != "agent"], voice)
    placed = {role: _active(one, role, match.get(role), insisted) for role, insisted in wanted.items()}
    if voice != "active":
        placed = _turned(one, match, placed, voice)
    return one, placed


def _active(one: FrameSet, role: str, index: int | None, insisted: Case | None) -> Placed:
    if role == "agent":
        if insisted not in (None, 1):
            raise CannotBuild("करने वाला इस वाक्य में प्रथमा विभक्ति में ही आएगा।", "The doer can only be in the nominative here.")
        return Placed(1, one.frames[0].question, ("2.3.46",), subject=True)
    if index is not None:
        frame = one.frames[index]
        allowed = [c for f in one.frames if f.role == frame.role for c in f.cases]
        if insisted is None or insisted in allowed:
            case = insisted or frame.cases[0]
            return Placed(case, frame.question, _rules(one, frame, case), frame.note)
    if role in ANYWHERE and (insisted is None or insisted in ANYWHERE[role]):
        case = insisted or ANYWHERE[role][0]
        return Placed(case, _ASK[role], (f"case.{case}",))
    if index is not None:
        frame = one.frames[index]
        names = [CASES[c] for c in frame.cases]
        raise CannotBuild(f"इस क्रिया के साथ यहाँ {' या '.join(n.hi for n in names)} आती है, {CASES[insisted].hi} नहीं।",
                          f"With this verb this place takes {' or '.join(n.en for n in names)}, not {CASES[insisted].en}.")
    if role in ("object", "content") and one.basis == "unknown":
        return Placed(2, bi("किसे, क्या?", "whom? what?"), ("2.3.2",), bi(
            "इस क्रिया के साथ कौन-सी विभक्ति आती है, यह हमारी सूची में नहीं है। यहाँ सामान्य नियम लगाया गया है, इसलिए पुस्तक में एक बार देख लीजिए।",
            "Our list does not say which case this verb takes. This follows the general rule, so check it in a book."))
    questions = [f.question for f in one.frames]
    asked = " ".join(dict.fromkeys(q.hi for q in questions)), " ".join(dict.fromkeys(q.en for q in questions))
    if role in ("object", "content", "causee"):
        raise CannotBuild(f"इस क्रिया का कर्म नहीं होता: इसका काम किसी और पर नहीं पड़ता। इसके प्रश्न हैं: {asked[0]}",
                          f"This verb has no object: its action does not fall on anything else. Its questions are: {asked[1]}")
    raise CannotBuild(f"इस क्रिया के साथ यह जगह नहीं होती। इसके प्रश्न हैं: {asked[0]}", f"This verb has no such place. Its questions are: {asked[1]}")


def _rules(one: FrameSet, frame: Frame, case: Case) -> tuple[str, ...]:
    if frame.role in ("object", "content") and case == 2:
        return ("2.3.2",)
    special = tuple(r for r in one.rules if r[:1].isdigit() and r != "2.3.2")
    return special[:1] or (_CARD[case],)


# ------------------------------------------------------------------ passive

_BY_WHOM = bi("किसके द्वारा?", "by whom?")


def _turned(one: FrameSet, match: dict[str, int], placed: dict[str, Placed], voice: Voice) -> dict[str, Placed]:
    """The doer goes to the instrumental, and what is acted on becomes the subject (2.3.18, 3.4.69)."""
    result = dict(placed)
    if "agent" in result:
        result["agent"] = Placed(3, _BY_WHOM, ("2.3.18",))
    subject = _subject(one, match, placed)
    if voice == "impersonal":
        if subject:
            raise CannotBuild("यहाँ कर्म है, इसलिए भाववाच्य नहीं, कर्मवाच्य बनेगा।", "There is an object, so choose the passive, not the impersonal.")
        return result
    if subject is None:
        raise CannotBuild("कर्मवाच्य के लिए बताइए कि काम किस पर हुआ। कर्म न हो तो भाववाच्य चुनिए।",
                          "For the passive, say what the action falls on. If there is nothing, choose the impersonal.")
    if "content" in placed and subject != "content" and one.id.partition("#")[0] in _AS_WHAT:
        raise CannotBuild("“किस रूप में” वाले शब्द के साथ कर्मवाच्य हम नहीं बनाते।", "We do not make the passive of “consider as” or “turn into” sentences.")
    if "causee" in placed and subject != "causee" and placed["causee"].case == 3 and "agent" in placed:
        raise CannotBuild("यहाँ दो शब्द “के द्वारा” वाले हो जाएँगे और पता नहीं चलेगा कि किसने करवाया और किसने किया। कर्तृवाच्य में लिखिए।",
                          "Two words would stand in the “by” case and nobody could tell who ordered and who did it. Use the active.")
    for role, was in placed.items():
        if role != subject and role not in ("agent", "content") and was.case == 2 and 4 in _all_cases(one, match.get(role)):
            result[role] = was._replace(case=4, rules=("2.3.13",))
    was = placed[subject]
    result[subject] = Placed(1, was.question, ("voice.passive",), was.note, subject=True)
    return result


def _all_cases(one: FrameSet, index: int | None) -> list[Case]:
    return one.frames[index].cases if index is not None else []


def _subject(one: FrameSet, match: dict[str, int], placed: dict[str, Placed]) -> str | None:
    if one.derived == "causative" and "causee" in match and one.id.partition("#")[0] in _CAUSEE_AS_SUBJECT:
        return "causee"
    for index in one.passive:
        role = next((r for r, i in match.items() if i == index), None)
        if role and placed[role].case in (2, 4):
            return role
    left = [r for r in ("object", "content") if r in placed and placed[r].case == 2]
    return left[0] if len(left) == 1 else None
