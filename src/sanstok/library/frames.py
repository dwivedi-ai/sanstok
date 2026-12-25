"""Case frames: which participants a word calls for, and the case that shows each of them.

`frames` answers with a flat list for the checker and the composer. `frame_sets` keeps the senses of a
word apart and says where the answer comes from (`basis`), so that a general rule is never mistaken for
a researched entry.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from ..contracts import Bi, Derived, Example, Frame, Pada, Source, Voice
from ._load import bi, example, read, read_map, source

# listed: a researched entry. root: taken over from a verb of the same meaning. default: the general rule for verbs
# with or without an object. unknown: we do not know, only the subject is given.
Basis = Literal["listed", "root", "default", "unknown"]

_VERB_ID = re.compile(r"(?:(?P<prefixes>[A-Za-z-]+)-)?(?P<root>[A-Za-z]+)\.v(?P<gana>\d+)(?P<counter>\.\d+)?")
_PREFIX = {"nir": "nis", "dur": "dus", "ut": "ud"}


class FrameSet(BaseModel):
    """The frames of one word in one meaning."""

    model_config = ConfigDict(extra="forbid")
    id: str                             # "parA-ji.v1#defeat"
    sense: Bi | None = None
    derived: Derived = ""
    pada: Pada | None = None            # set when the meaning exists only in this pada
    voice: Voice | None = None          # set when the meaning exists only in this voice: yujyate "it befits"
    position: Literal["", "before", "after", "any"] = ""   # where the word stands beside its noun
    frames: list[Frame]
    passive: list[int] = []             # frames that can become the subject of the passive
    rules: list[str] = []
    examples: list[Example] = []
    sources: list[Source] = []
    note: Bi | None = None
    basis: Basis = "listed"


def _frame(item: dict[str, Any], questions: dict[str, Any], voice: Voice | None) -> Frame:
    ask = item["ask"]
    return Frame(
        role=item["role"],
        cases=item["cases"],
        question=bi(questions[ask] if isinstance(ask, str) else ask),
        required=item.get("required", False),
        status=item.get("status", "rule"),
        voice=voice,
        note=bi(item.get("note")),
    )


def _agent(voice: Voice | None = None) -> Frame:
    return Frame(role="agent", cases=[1], question=bi(read_questions()["who"]), required=True, voice=voice)


@lru_cache(maxsize=1)
def read_questions() -> dict[str, Any]:
    return read_map("questions.yaml")


def _set(item: dict[str, Any]) -> FrameSet:
    voice = item.get("voice")
    listed = [_frame(f, read_questions(), voice) for f in item["frames"]]
    is_verb = _VERB_ID.fullmatch(item["id"].partition("#")[0]) is not None
    shift = 0
    if is_verb and not any(f.role == "agent" for f in listed):
        listed.insert(0, _agent(voice))
        shift = 1
    return FrameSet(
        id=item["id"],
        sense=bi(item.get("means")),
        derived=item.get("derived", ""),
        pada=item.get("pada"),
        voice=voice,
        position=item.get("position", ""),
        frames=listed,
        passive=[i + shift for i in item.get("passive", [])],
        rules=item.get("rules", []),
        examples=[example(e) for e in item.get("examples", [])],
        sources=[source(s) for s in item["sources"]],
        note=bi(item.get("note")),
    )


@lru_cache(maxsize=1)
def _table() -> dict[str, list[FrameSet]]:
    table: dict[str, list[FrameSet]] = {}
    for item in read("frames_*.yaml"):
        one = _set(item)
        for entry_id in [item["id"], *item.get("same", [])]:
            table.setdefault(_normal(entry_id.partition("#")[0])[0], []).append(one)
    return table


@lru_cache(maxsize=1)
def _roots() -> dict[str, Any]:
    """Transitivity of verbs, spelling variants, and prefix verbs that take the frame of another verb."""
    data = read_map("roots.yaml")
    return {
        "transitive": {*data["transitive"], *data["prefixed_transitive"]},
        "intransitive": {*data["intransitive"], *data["prefixed_intransitive"]},
        "both": set(data["both"]),
        "alias": data["alias"],
        "like": data["like"],
        "derived_ids": data["derived_ids"],
    }


def _normal(entry_id: str) -> tuple[str, str | None]:
    """The key used in our tables, and for a prefix verb the key of its bare root."""
    match = _VERB_ID.fullmatch(entry_id)
    if not match:
        return entry_id, None                # a word with a counter, kAraRa.n.2 "killing", is another word
    bare = f"{match['root']}.v{match['gana']}"
    bare = _roots()["alias"].get(bare, bare)
    if not match["prefixes"]:
        return bare, None
    prefixes = "-".join(_PREFIX.get(p, p) for p in match["prefixes"].split("-"))
    return f"{prefixes}-{bare}", bare


def _word_keys(key: str) -> list[str]:
    """Indeclinables may be listed with final s, r or H: punar, punaH."""
    stem, dot, pos = key.rpartition(".")
    if stem.endswith("H"):
        return [key, f"{stem[:-1]}s{dot}{pos}", f"{stem[:-1]}r{dot}{pos}"]
    if stem.endswith(("s", "r")):
        return [key, f"{stem[:-1]}H{dot}{pos}"]
    return [key]


_DEFAULT_SOURCES = [Source(id="dhatu_data", where="karma"), Source(id="kaumudi", where="2.3.2")]


def _kind(key: str) -> str | None:
    roots = _roots()
    key = roots["like"].get(key, key)
    return next((k for k in ("transitive", "intransitive", "both") if key in roots[k]), None)


def _default(key: str, derived: Derived) -> FrameSet | None:
    """The general rule. For a causative, desiderative or intensive nobody studied it is a hint, never ground for an error."""
    ask, kind = read_questions(), _kind(key)
    if not kind:
        return None
    listed = [_agent()]
    status: Literal["rule", "attested"] = "attested" if derived else "rule"
    if derived == "causative" and kind == "intransitive":      # 1.4.52: the one made to act becomes the object
        listed.append(Frame(role="object", cases=[2], question=bi(ask["whomwhat"]), required=True, status=status))
    elif derived == "causative":
        listed.append(Frame(role="other", cases=[3, 2], question=bi(ask["made_to"]), status="disputed", note=bi(ask["note_causee"])))
    if kind != "intransitive":
        listed.append(Frame(role="object", cases=[2], question=bi(ask["whomwhat"]), required=kind == "transitive", status=status))
    passive = [i for i, f in enumerate(listed) if f.cases[0] == 2]
    rules = ["2.3.2", *(["1.4.52"] if derived == "causative" else [])] if len(listed) > 1 else ["2.3.46"]
    return FrameSet(id=key, derived=derived, frames=listed, passive=passive[:1], rules=rules,
                    sources=_DEFAULT_SOURCES, note=bi(ask[f"note_{kind}"]), basis="default")


def _unknown(key: str, derived: Derived, note: str) -> list[FrameSet]:
    return [FrameSet(id=key, derived=derived, frames=[_agent()], note=bi(read_questions()[note]), basis="unknown")]


def _verb_sets(entry_id: str, counted: bool, derived: Derived | None) -> list[FrameSet]:
    key, _ = _normal(entry_id)
    if derived is None:
        derived = _roots()["derived_ids"].get(entry_id) if counted else ""
    if counted and not derived:                                    # dfS.v1.2 may be a causative or another root spelled alike
        return _unknown(key, "", "note_counter")
    found = _table().get(key, [])
    listed = [s for s in found if s.derived == derived]
    if not listed and not derived and key.endswith(".v10"):
        listed = [s for s in found if s.derived == "causative"]    # DArayati is class 10 in one book, causative in another
    if listed:
        return listed
    model = _roots()["like"].get(key)
    if model and not derived:
        note = bi(read_questions()["note_as_root"])
        return [s.model_copy(update={"basis": "root", "note": note}) for s in _verb_sets(model, False, "")]
    default = _default(key, derived)
    return [default] if default else _unknown(key, derived, "note_unknown")


def frame_sets(entry_id: str, *, derived: Derived | None = None) -> list[FrameSet]:
    """The frames of a word, one set per meaning, with the basis of each answer. Empty = the word governs nothing we know of.

    Say `derived="causative"` for a causative: the last number of an id such as dfS.v1.2 only counts entries. Without
    `derived` such an id is looked up in `derived_ids` (the verbs of content/glosses); if it is not there, the answer is
    "unknown", never the frame of the plain verb.
    """
    match = _VERB_ID.fullmatch(entry_id)
    if match:
        return _verb_sets(entry_id, match["counter"] is not None, derived)
    return next((found for name in _word_keys(_normal(entry_id)[0]) if (found := _table().get(name))), [])


def _in_voice(one: FrameSet, voice: Voice | None) -> list[Frame]:
    """The frames as they stand beside a form in this voice; none if the meaning does not exist in it."""
    if not voice or one.voice == voice:
        return one.frames
    if one.voice:
        return []
    return one.frames if voice == "active" else _passive(one)


def _passive(one: FrameSet) -> list[Frame]:
    """Agent to the instrumental, object to the nominative (3.4.69, 2.3.1, 2.3.18)."""
    result = []
    for i, frame in enumerate(one.frames):
        if frame.role == "agent":
            frame = frame.model_copy(update={"cases": [3], "question": bi(read_questions()["by_whom"]), "required": False})
        elif i in one.passive:
            cases = [1] if len(one.passive) == 1 else [1, 2]
            frame = frame.model_copy(update={"cases": cases})
        result.append(frame)
    return result


def _in_sense(frame: Frame, sense: Bi | None) -> Frame:
    if sense is None:
        return frame
    hi, en = f"अर्थ: {sense.hi}।", f"Meaning: {sense.en}."
    if frame.note:
        hi, en = f"{hi} {frame.note.hi}", f"{en} {frame.note.en}"
    return frame.model_copy(update={"note": Bi(hi=hi, en=en)})


def frames(entry_id: str, *, derived: Derived | None = None, voice: Voice | None = None) -> list[Frame]:
    """All frames of a word in one list.

    Frames with the same role are alternatives for one participant: a case is acceptable if any of them
    allows it. Only a frame with status "rule" is a ground for reporting an error. When a word has several
    meanings, the note of each frame says which meaning it belongs to.

    Without `voice` you get every frame with the cases of the active form, and `Frame.voice` marks those that hold in
    one voice only. `derived` is explained in `frame_sets`. With `voice` you get the frames that hold beside such a form, with the cases it asks for.
    """
    sets = frame_sets(entry_id, derived=derived)
    result: list[Frame] = []
    for one in sets:
        for frame in _in_voice(one, voice):
            if len(sets) > 1 and frame.role != "agent":
                frame = _in_sense(frame, one.sense)
            if frame not in result:
                result.append(frame)
    return result


def accepted_cases(listed: list[Frame], role: str) -> set[int]:
    """Every case some frame allows for this role."""
    return {case for frame in listed if frame.role == role for case in frame.cases}


def frame_ids() -> list[str]:
    """Ids of all researched entries (general defaults not included)."""
    return list(_table())
