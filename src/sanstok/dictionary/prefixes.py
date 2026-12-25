"""Verb prefixes: from the joined spelling of a source to the separate prefixes and the root."""

from __future__ import annotations

import re
from functools import lru_cache
from itertools import product

PREFIXES = ("pra", "parA", "apa", "sam", "anu", "ava", "nis", "dus", "vi", "A", "ni", "aDi", "api", "ati", "su", "ud", "aBi",
            "prati", "pari", "upa")
# Words that behave like prefixes with kf, BU, as, gam, DA (1.4.61 and following). Kept because everyday verbs use them.
PARTICLES = ("alam", "namas", "puras", "tiras", "Avis", "prAdus", "antar", "sAkzAt", "sat", "asat", "svI", "aNgI", "urI", "urarI",
             "astam", "Srat", "haste", "vaSe", "pi")                      # pi: api without its a, piDA
# What stands between a prefix and kf: samalaMkf, anuvazawkf, aBihiNkf. Taken apart only behind a prefix.
_BEHIND = ("alam", "vazaw", "hiM", "hum", "sat", "Srad", "pi", "Avis")
SAME = {"nir": "nis", "niH": "nis", "dur": "dus", "duH": "dus", "ut": "ud", "saM": "sam", "AN": "A", "Srad": "Srat", "SradD": "Srat",
        "namaH": "namas", "puraH": "puras", "tiraH": "tiras"}

_VOWELS = "aAiIuUfFeEoO"
_LONG = {"a": "A", "i": "I", "u": "U", "f": "F"}


def canonical(prefix: str) -> str:
    return SAME.get(prefix, prefix)


def _vowel_join(a: str, b: str) -> set[str]:
    x, y = a[-1], b[0]
    if x in "aA":
        base = a[:-1]
        if y in "aA":
            return {base + "A" + b[1:]}
        if y in "iI":
            return {base + "e" + b[1:]}
        if y in "uU":
            return {base + "o" + b[1:]}
        if y == "f":
            return {base + "Ar" + b[1:], base + "ar" + b[1:]}
        return {base + {"e": "E", "o": "O"}.get(y, y) + b[1:], base + y + b[1:]}      # prEzaRa, but also upezati (6.1.94)
    long = _LONG[x.lower() if x in "IU" else x]
    if y in (x, x.lower(), x.upper()):
        return {a[:-1] + long + b[1:]}
    return {a[:-1] + {"i": "y", "I": "y", "u": "v", "U": "v"}[x] + b}


def _nasal_forms(first: str) -> set[str]:
    row = {"k": "N", "K": "N", "g": "N", "G": "N", "c": "Y", "C": "Y", "j": "Y", "J": "Y", "w": "R", "q": "R", "t": "n", "T": "n",
           "d": "n", "D": "n", "n": "n"}
    return {"M", row.get(first, "m")}


def _d_final(b: str) -> set[str]:
    y = b[0]
    if y in "kKpPtTs":
        return {"t" + b, "d" + b} | ({"t" + b[1:]} if b[:2] in ("sT", "st") else set())
    if y in "cC":
        return {"c" + b}
    if y == "j":
        return {"j" + b}
    if y in "wWqQ":                                                       # 8.4.41: uqqI, to fly up
        return {("w" if y in "wW" else "q") + b, "d" + b}
    if y == "l":
        return {"l" + b}
    if y in "nm":
        return {"n" + b, "d" + b}
    if y == "h":
        return {"dD" + b[1:], "d" + b}
    if y == "S":
        return {"cC" + b[1:], "cS" + b[1:]}
    return {"d" + b}


def _s_final(b: str, vowel: str) -> set[str]:
    y = b[0]
    if y in "kKpP":
        return {"H" + b, ("z" if vowel in "iu" else "s") + b}
    if y in "cC":
        return {"S" + b}
    if y in "tT":
        return {"s" + b, "z" + {"t": "w", "T": "W"}[y] + b[1:]}
    if y in "Szs":
        return {"H" + b, y + b}
    if y == "r":
        return {""}
    return {"r" + b}


def _retroflex(joined: str, at: int, trigger: str) -> set[str]:
    """n becomes R after pra, parA, pari, nis (8.4.14); s becomes z after i, u (8.3.65)."""
    out = {joined}
    if "r" in trigger or trigger in ("nis", "dus"):
        m = re.match(r"([^nR]*?)n", joined[at:])
        if m and not re.search(r"[cCjJwWqQtTdDSsl]", m[1]):
            i = at + m.end() - 1
            out.add(joined[:i] + "R" + joined[i + 1:])
    if trigger[-1] in "iu" or trigger in ("nis", "dus"):
        for s in list(out):
            if s[at:at + 1] == "s" and s[at + 1:at + 2] not in ("m", "p", "r", "f"):
                nxt = {"t": "w", "T": "W", "n": "R"}.get(s[at + 1:at + 2], s[at + 1:at + 2])
                out.add(s[:at] + "z" + nxt + s[at + 2:])
    return out


@lru_cache(maxsize=60000)
def join(prefix: str, rest: str) -> frozenset[str]:
    """Every spelling in which a prefix and what follows it are found written together."""
    if not rest:
        return frozenset({prefix})
    last = prefix[-1]
    if last in _VOWELS and rest[0] in _VOWELS:
        return frozenset(_vowel_join(prefix, rest))
    if last in _VOWELS:
        doubled = {prefix + "c" + rest} if rest[0] == "C" else set()
        if prefix == "ava" and rest.startswith("stamB"):              # 8.3.68: avazwamB, to lean on
            doubled = {"avazwamB" + rest[5:]}
        if prefix == "pari" and rest[:2] == "kf":                         # 6.1.137, with z by 8.3.70: parizkf, to adorn
            doubled = {"pariz" + rest}
        return frozenset(_retroflex(prefix + rest, len(prefix), prefix) | doubled)
    body = prefix[:-1]
    if last == "m":
        if rest[0] in _VOWELS:
            return frozenset({prefix + rest})
        out = {body + n + rest for n in _nasal_forms(rest[0])}
        if rest[:2] == "kf" and prefix == "sam":                    # the s of 6.1.137
            out |= {"saMs" + rest, "sans" + rest}
        return frozenset(out)
    if last in "dt":
        return frozenset({body + "d" + rest} if rest[0] in _VOWELS else {body + x for x in _d_final(rest)})
    if last in "sr":
        if last == "s" and body[-1] == "a" and rest[0] in "gGjJqQdDbBnmyrlvh":        # tiras, puras, namas: tiroDA (6.1.114)
            return frozenset({body[:-1] + "o" + rest})
        if rest[0] in _VOWELS:
            joined = {body + "r" + rest}
        elif rest[0] == "r":
            joined = {body[:-1] + _LONG.get(body[-1], body[-1]) + rest}
        else:
            joined = {body + x for x in _s_final(rest, body[-1])}
        return frozenset(s for j in joined for s in _retroflex(j, len(prefix), prefix))
    return frozenset({prefix + rest})


def spellings(prefixes: tuple[str, ...], root: str) -> frozenset[str]:
    out = {root}
    for p in reversed(prefixes):
        out = {j for rest in out for j in join(p, rest)}
    return frozenset(out)


@lru_cache(maxsize=1)
def _sequences() -> dict[str, tuple[str, ...]]:
    """Joined prefix groups as dictionaries print them: samupA -> sam, upa, A."""
    table: dict[str, tuple[str, ...]] = {f"prAdu{end}": ("prAdus",) for end in "sHrz"}          # one word, not pra + A + dus
    ends = {"d": ("d", "t", "c", "j", "l", "n"), "m": ("m", "M"), "s": ("s", "H", "r", "z", "S")}
    for n in (1, 2, 3):
        for seq in product(PREFIXES, repeat=n):
            if len(set(seq)) < n:
                continue
            last = seq[-1]
            tails = [last[:-1] + e for e in ends.get(last[-1], (last[-1],))]
            for tail in tails:
                for s in _spell_group(seq[:-1], tail):
                    table.setdefault(s, seq)
    for p in PARTICLES:
        table.setdefault(p, (p,))
        table.setdefault(p[:-1] + "H" if p[-1] in "sr" else p, (p,))
        if p.endswith("s"):                                         # tiroDA, AvizkF, AvirBU
            for end in ("o",) if p.endswith("as") else ("iz", "ir", "uz", "ur"):
                if end[0] == p[-2] or end == "o":
                    table.setdefault(p[:-2] + end, (p,))
    for end in "zHr":
        table.setdefault("prAvi" + end, ("pra", "Avis"))
    return table


def _spell_group(head: tuple[str, ...], tail: str) -> set[str]:
    out = {tail}
    for p in reversed(head):
        out = {j for rest in out for j in join(p, rest)}
    return out


@lru_cache(maxsize=4000)
def split_group(joined: str) -> tuple[str, ...] | None:
    """The separate prefixes of a joined group, or None when it is not a group of prefixes."""
    return _sequences().get(joined) or _sequences().get(re.sub(r"M$", "m", joined)) or _one_by_one(joined)


def _one_by_one(joined: str) -> tuple[str, ...] | None:
    """Longer groups, a doubled prefix (upopa, 8.1.6) and a particle behind a prefix: the first prefix, then the rest."""
    for first in PREFIXES:
        for cut in range(max(1, len(first) - 1), len(first) + 1):
            for start in {"o": "u", "e": "i", "A": "aA", "I": "iI", "U": "uU"}.get(joined[cut:cut + 1], "") + joined[cut:cut + 1]:
                rest = start + joined[cut + 1:]
                if len(rest) < 2 or not any(joined == s or joined == re.sub(r"m$", "M", s) for s in join(first, rest)):
                    continue
                group = (canonical(rest),) if rest in _BEHIND else ("alam",) if rest == "alaM" else split_group(rest)
                if group and all(p in PREFIXES or p in _BEHIND or p in SAME.values() for p in group):
                    return (first, *group)
    return None


def usual(prefixes: tuple[str, ...], root: str, upadesha: str = "") -> str:
    """The one spelling to print as headword. z and R stand only where the Dhatupatha writes the root with them (8.3.65, 8.4.14)."""
    word = root
    for i, p in enumerate(reversed(prefixes)):
        begins = upadesha[:1] if i == 0 else ""
        turned = begins == "z" and (p[-1] in "iu" or p in ("nis", "dus")) or begins == "R" and ("r" in p or p == "nis")

        def cost(s: str, p: str = p, word: str = word, turned: bool = turned) -> tuple[bool, bool, bool, str]:
            plain = s.endswith(word[1:]) and s[-len(word):][:1] not in ("z", "R")
            return (plain if turned else not s.endswith(word[1:]) or s[-len(word):][:1] in set("zR") - {word[0]},
                    p == "ud" and s.startswith("ud") and word[0] in "kKpPtTwWqQsnmhS",
                    s.startswith("niH") and word[0] in "kKpP" or s.startswith("nis") and word[0] in "sS" or p[-1] in _VOWELS and word[0] == "C" and "cC" not in s, s)
        word = min(join(p, word), key=cost)
    return word
