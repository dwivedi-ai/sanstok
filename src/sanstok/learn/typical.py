"""Mistakes that teachers report from Hindi speakers: Dwivedi's wrong and right pairs, as collected in the notes
"Writing powerful Sanskrit/03_learning_to_write", section 8, and the traps of section 10. SLP1.
"""

from __future__ import annotations

# A form that does not exist, and what it was meant to be. rAjena is right at the end of a compound: mahArAjena (5.4.91).
WRONG_FORMS: dict[str, frozenset[str]] = {
    wrong: frozenset(right.split())
    for wrong, right in {
        "rAjena": "rAjYA",
        "budDinA": "budDyA",
        "DanavAnasya": "DanavataH",
        "pAtvA": "pItvA",
        "paSyatvA": "dfzwvA",
        "marati": "mriyate",
        "vidvAnatA": "vidvattA vidvattvam",
        "mahAnatA": "mahattA mahattvam",
        "sOndaryatA": "sOndaryam",
    }.items()
}
