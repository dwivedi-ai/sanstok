"""One-click changes to a sentence. A change is offered only when every likely reading of the sentence gives the same result."""

from __future__ import annotations

import re
from collections.abc import Callable

from ..contracts import Bi, Change, Reading, Style
from .draft import Draft, Item, items, style_of
from .errors import CannotBuild
from .joined import causative, having_done
from .parse import Parsed, read
from .respell import NoChange
from .subject import gender, number, person, respectful
from .verbal import Make, active, negative, passive, past_tavat, positive, question, statement, tense
from .wording import bi

CHANGES: dict[str, tuple[Bi, Make]] = {
    "present": (bi("वर्तमान काल", "Present"), tense("lat")),
    "past": (bi("भूतकाल", "Past"), tense("lan")),
    "past-tavat": (bi("भूतकाल, सरल ढंग: -तवत्", "Past, the easy way: -tavat"), past_tavat),
    "future": (bi("भविष्यत् काल", "Future"), tense("lrt")),
    "command": (bi("आज्ञा या निवेदन", "Command or request"), tense("lot")),
    "should": (bi("चाहिए, या हो सकता है", "Should, or may"), tense("vidhilin")),
    "one": (bi("एक हो (एकवचन)", "One (singular)"), number(1)),
    "two": (bi("दो हों (द्विवचन)", "Two (dual)"), number(2)),
    "many": (bi("दो से अधिक हों (बहुवचन)", "More than two (plural)"), number(3)),
    "i": (bi("करने वाला “मैं”", "“I” do it"), person(1)),
    "you": (bi("करने वाला “तुम”", "“You” do it"), person(2)),
    "he": (bi("करने वाला “वह”", "“He” or “she” does it"), person(3)),
    "feminine": (bi("करने वाली स्त्री", "A woman does it"), gender("f")),
    "masculine": (bi("करने वाला पुरुष", "A man does it"), gender("m")),
    "respectful": (bi("अधिक आदर से: भवान्", "More respectful: bhavān"), respectful),
    "passive": (bi("कर्मवाच्य या भाववाच्य: “के द्वारा”", "Passive: done “by” someone"), passive),
    "active": (bi("कर्तृवाच्य: करने वाला मुख्य", "Active: the doer is the main word"), active),
    "negative": (bi("“नहीं” जोड़िए", "Make it negative"), negative),
    "positive": (bi("“नहीं” हटाइए", "Take out “not”"), positive),
    "question": (bi("हाँ या ना वाला प्रश्न", "Make it a yes-or-no question"), question),
    "statement": (bi("प्रश्न से साधारण वाक्य", "Make the question a statement"), statement),
    "causative": (bi("किसी से करवाना", "Have someone do it"), causative),
}
HAVING_DONE = "having-done"
_SPACED_MARK = re.compile(r"\s[।॥|.]")                       # some write a space before the full stop, most do not
_JOIN_TITLE = bi("दो वाक्यों का एक: “करके”", "Two sentences into one: “having done”")


def changes(sentence: str, style: Style = "lasting") -> list[Change]:
    """The changes that can be made to this sentence, each with its result and the reason for every word that changed.

    Two short sentences are offered as one with "having done". A longer text gets nothing: give one sentence at a time.
    `style` is the person's usual way of joining words, for a sentence that does not show it. Joined, "the girls sing" is
    bAlikA gAyanti and looks like one girl; who has not learnt joining needs bAlikAH, the "simple" style.
    """
    reading, found = read(sentence)
    if len(found) == 1:
        return [c for id, (title, make) in CHANGES.items() if (c := _agreed(sentence, reading, [[w] for w in found[0]], id, title, _single(make), style))]
    if len(found) == 2 and all(found):
        pairs = [[a, b] for a in found[0] for b in found[1]]
        joined = _agreed(sentence, reading, pairs, HAVING_DONE, _JOIN_TITLE, lambda draft, both: having_done(draft, *both), style)
        return [joined] if joined else []
    return []


def apply_change(sentence: str, change_id: str, style: Style = "lasting") -> Change:
    """One change by its id. Raises `CannotBuild` when it cannot be made for this sentence."""
    found = next((c for c in changes(sentence, style) if c.id == change_id), None)
    if found is None:
        raise CannotBuild("यह बदलाव इस वाक्य में ठीक से नहीं हो सकता।", "This change cannot be made correctly for this sentence.")
    return found


def _single(make: Make) -> Callable[[Draft, list[Parsed]], None]:
    return lambda draft, one: make(draft, one[0])


def _agreed(text: str, reading: Reading, ways: list[list[Parsed]], id: str, title: Bi, make: Callable[[Draft, list[Parsed]], None],
         style: Style) -> Change | None:
    """The change, if each way of reading the sentence allows it and all give the same words."""
    first: Change | None = None
    for way in ways:
        line = items(reading, [p.words for p in way])
        if line is None:
            return None
        made = _try(text, line, way, id, title, make, style)
        if made is None or first and made.result != first.result:
            return None
        first = first or made
    return first


def _left_behind(draft: Draft, p: Parsed, sentence: int) -> bool:
    """A noun has changed, and a word that may well belong to it has not."""
    settled = [p.verb, *(s for one in p.predicate for s in one.words())]
    loose = [s for s in p.words if s not in settled and s.f and s.f.pos != "ind" and s.lemma not in ("asmad", "yuzmad")   # "I" has one form
             and not draft.changed(s, sentence)]
    for one in [*p.subject, *p.predicate, *p.others]:
        if not draft.changed(one.head, sentence):
            continue
        f = one.head.f
        fits = {f.gender, None} if f.gender else {"m", "f", None}          # saMskftam beside aham does not describe "me"
        for s in loose:
            alike = any((case, number) == (f.case, f.number) and gender in fits for case, number, gender in s.like)
            if alike and s not in one.words():
                return True
    return False


def _try(text: str, line: list[Item], way: list[Parsed], id: str, title: Bi, make: Callable[[Draft, list[Parsed]], None],
         style: Style) -> Change | None:
    draft = Draft(line)
    try:
        make(draft, way)
    except (NoChange, CannotBuild):
        return None
    if any(_left_behind(draft, p, n) for n, p in enumerate(way)):
        return None
    return draft.finish(style_of(text, line, style), id, title, space=bool(_SPACED_MARK.search(text))) if draft.touched else None
