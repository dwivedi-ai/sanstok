"""Syllables and their weight, the basis of all Sanskrit metre (1.4.10-12; notes 08 B1)."""

from __future__ import annotations

from .sounds import CONSONANTS, LONG, MARKS, VOWELS


def syllables(slp1: str) -> list[str]:
    """Split into spoken syllables: a lone consonant opens the next one, a cluster is shared.

    Spaces, digits, dandas and the avagraha have no sound and are left out, so a whole line can be given.
    """
    sounds = "".join(c for c in slp1 if c in VOWELS or c in CONSONANTS or c in MARKS)
    nuclei = [i for i, c in enumerate(sounds) if c in VOWELS]
    if not nuclei:
        return [sounds] if sounds else []
    cuts = [0]
    for left, right in zip(nuclei, nuclei[1:]):
        start = left + 1
        while start < right and sounds[start] in MARKS:
            start += 1
        between = [k for k in range(start, right) if sounds[k] in CONSONANTS]
        if start > left + 1 or len(between) < 2:            # a mark, or nothing, already closes the syllable
            cuts.append(between[0] if between else right)
        else:
            first = between[0] + 1
            while sounds[first] in MARKS:                   # l~ is one sound
                first += 1
            cuts.append(first)
    cuts.append(len(sounds))
    return [sounds[a:b] for a, b in zip(cuts, cuts[1:])]


def weights(slp1: str) -> str:
    """L (light) or G (heavy) for each syllable. Join the words of the line by sandhi first.

    Heavy: a long vowel, or a short one closed by a consonant, anusvara or visarga. The last
    syllable of a verse line may count either way; that is for the metre checker to allow.
    """
    out = []
    for syllable in syllables(slp1):
        vowel = next((c for c in syllable if c in VOWELS), None)
        if vowel:
            closed = syllable.rstrip("~")[-1] not in VOWELS
            out.append("G" if vowel in LONG or closed else "L")
    return "".join(out)
