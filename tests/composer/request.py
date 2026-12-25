"""The short notation of the case files: "gam.v1 lan not agent=bAlaka.n*3+sundara.adj place=vana.n +adya.ind"."""

from __future__ import annotations

from sanstok.contracts import Part, SentenceSpec

LAKARAS = {"lat", "lan", "lrt", "lot", "vidhilin", "lit", "lut", "lun", "lrn", "ashirlin"}
VOICES = {"passive", "impersonal"}


def request(text: str) -> SentenceSpec:
    verb, *rest = text.split()
    given: dict = {"verb": verb, "parts": [], "adverbs": []}
    for word in rest:
        if word in LAKARAS:
            given["lakara"] = word
        elif word in VOICES:
            given["voice"] = word
        elif word in ("p1", "p2"):
            given["person"] = int(word[1])
        elif word.startswith("krt:"):
            given["krt"] = word[4:]
        elif word == "not":
            given["negative"] = True
        elif word == "ask":
            given["question"] = True
        elif word.startswith("+"):
            given["adverbs"].append(word[1:])
        else:
            given["parts"].append(_part(word))
    return SentenceSpec(**given)


def _part(word: str) -> Part:
    role, _, rest = word.partition("=")
    rest, _, case = rest.partition("@")
    rest, _, number = rest.partition("*")
    entry_id, *adjectives = rest.split("+")
    return Part(role=role, entry_id=entry_id, adjectives=adjectives, number=int(number or 1), case=int(case) if case else None)


def rows(path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [[cell.strip() for cell in line.split(" | ")] for line in lines if line.strip() and not line.startswith("#")]
