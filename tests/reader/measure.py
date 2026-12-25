"""Scores the reader against the analysed sentences of the corpus (DCS). Not a test: run it by hand.

    uv run --no-sync python tests/reader/measure.py --part dev --n 100 --kind prose --text joined [--show]

A word here is what stands between two spaces when words are written apart, a compound being one word.
  words      the same word at the same place in the order of words
  lemma      ... and the first analysis has the same dictionary word (of a compound: the same last member)
  form       ... and the same case, number, gender, person, tense, voice and participle, as far as the corpus marks them
  possible   ... or some analysis of that word has all this (what the checker needs)
  cut right  sentences whose list of words is exactly the corpus's
  split      the same with every compound cut into its members, as in the published figures. The reader keeps compounds that the
             dictionary has; those the corpus never shows as one word are cut here, because the corpus always cuts them
  all right  sentences where every word is right in lemma and form
"""

from __future__ import annotations

import argparse
import time
from dataclasses import dataclass

from sanstok import corpus, sandhi
from sanstok.contracts import Analysis, Word
from sanstok.corpus import CorpusWord, GoldSentence
from sanstok.corpus.spelling import key
from sanstok.reader import lexicon, read, warm
from sanstok.reader.attested import same_form, same_word
from sanstok.reader.make import ONLY_MEMBERS
from sanstok.reader.segment import segment
from sanstok.text import deva


@dataclass
class Unit:
    """One written word of the corpus: its parts, and the analysis of the last."""
    parts: list[str]
    last: CorpusWord


def gold(s: GoldSentence) -> list[Unit]:
    out, parts = [], []
    for w in s.words:
        parts.append(w.form)
        if not w.member and w.form not in ONLY_MEMBERS:      # the corpus lists the a- of a-kfta and the su- of su-kfta as words
            out.append(Unit(parts, w))
            parts = []
    return out


def solid(parts: list[str]) -> str:
    whole = parts[0]
    for part in parts[1:]:
        whole = sandhi.join(whole, part, context="compound")[0].text
    return whole


def apart(s: GoldSentence, style: str = "") -> str:
    """The sentence with its words apart: finished words, compounds solid. `style` joins them again: lasting, traditional."""
    words = [solid(u.parts) for u in gold(s)]
    return sandhi.link(words, style=style).text if style else " ".join(words)


def texts(sentence: GoldSentence, how: str) -> str:
    return sentence.text if how == "joined" else apart(sentence, "" if how == "apart" else how)


def bare(word: str) -> str:
    """The spelling two words are compared in: as before a pause. The corpus writes tad- and sa, the reader tat- and saH."""
    word = sandhi.pausa(word)
    return key({"sa": "saH", "eza": "ezaH"}.get(word, word), None)


def pieces(w: Word) -> list[str]:
    whole = w.text.slp1
    best = w.analyses[w.chosen] if w.analyses else None
    if best is None or not (best.members or best.features.case and sum(lexicon.counts(whole)) == 0):
        return [whole]
    paths = segment(whole, 1, inside=True)
    return [p.text for p in paths[0].pieces] if paths else [whole]


def right_word(a: Analysis, u: Unit) -> bool:
    w = u.last
    if same_word(a, w.form, w.lemma, w.lemma_id, w.features):
        return True
    lemma, last = key(a.lemma.slp1, "n"), key(w.lemma, "n")  # the dictionary has the whole compound: rAjaputra beside putra
    return len(u.parts) > 1 and not a.members and (lemma.endswith(last[1:]) or bool(w.features.krt))


def right_form(a: Analysis, u: Unit) -> bool:
    return same_form(a.features, u.last.features)


@dataclass
class Tally:
    sentences: int = 0
    words: int = 0
    given: int = 0
    found: int = 0
    lemma: int = 0
    form: int = 0
    possible: int = 0
    cut: int = 0
    split: int = 0
    right: int = 0
    sure: int = 0
    sure_right: int = 0
    seconds: float = 0.0
    slowest: float = 0.0

    def show(self) -> str:
        w, s = max(1, self.words), max(1, self.sentences)
        return (f"{self.sentences} sentences, {self.words} words | words {self.found / w:.1%} (precision {self.found / max(1, self.given):.1%}) "
                f"lemma {self.lemma / w:.1%} form {self.form / w:.1%} possible {self.possible / w:.1%} | cut right {self.cut / s:.1%} "
                f"split {self.split / s:.1%} all right {self.right / s:.1%} | sure {self.sure / s:.1%}, of these right "
                f"{self.sure_right / max(1, self.sure):.1%} | {1000 * self.seconds / s:.0f} ms each, slowest {1000 * self.slowest:.0f}")


def matched(a: list[str], b: list[str]) -> list[tuple[int, int]]:
    """The longest common run of words, in order."""
    size = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            size[i][j] = size[i + 1][j + 1] + 1 if a[i] == b[j] else max(size[i + 1][j], size[i][j + 1])
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif size[i + 1][j] >= size[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


def score(sentence: GoldSentence, text: str, tally: Tally, show: bool = False) -> None:
    began = time.perf_counter()
    reading = read(text, "slp1")
    took = time.perf_counter() - began
    tally.seconds += took
    tally.slowest = max(tally.slowest, took)
    compare(sentence, [w for s in reading.sentences for w in s.words], all(s.certain for s in reading.sentences), tally, text if show else "")


def compare(sentence: GoldSentence, words: list[Word], sure: bool, tally: Tally, show: str = "") -> bool:
    """Adds one sentence to the tally. True if everything is right."""
    units = gold(sentence)
    a, b = [bare(w.text.slp1) for w in words], [bare(solid(u.parts)) for u in units]
    pairs = matched(a, b)
    wrong = []
    for i, j in pairs:
        best = words[i].analyses[words[i].chosen] if words[i].analyses else None
        lemma = best is not None and right_word(best, units[j])
        form = best is not None and right_form(best, units[j])
        possible = any(right_word(x, units[j]) and right_form(x, units[j]) for x in words[i].analyses)
        tally.lemma += lemma
        tally.form += lemma and form
        tally.possible += possible
        if not (lemma and form):
            last = units[j].last
            wrong.append(f"{b[j]}: corpus {last.lemma} {_say(last.features)}; here {_name(best)}{'' if possible else ' (not even possible)'}")
    cut = a == b
    parts, theirs = [bare(p) for w in words for p in pieces(w)], [bare(p) for u in units for p in u.parts]
    right = cut and not wrong
    tally.sentences += 1
    tally.words += len(b)
    tally.given += len(a)
    tally.found += len(pairs)
    tally.cut += cut
    tally.split += parts == theirs
    tally.right += right
    tally.sure += sure
    tally.sure_right += sure and right
    if show and not (right and parts == theirs):
        print(f"\n{'' if right else 'WRONG '}{deva(show)}\n{show}   [{sentence.work.title.en}]{' sure' if sure else ''}")
        if not cut:
            print("  corpus:", " ".join(b), "\n  here:  ", " ".join(a))
        if parts != theirs:
            print("  corpus members:", " ".join(theirs), "\n  here members:  ", " ".join(parts))
        for line in wrong:
            print("  -", line)
    return right


def _say(f) -> str:
    return " ".join(f"{k}={v}" for k, v in f.model_dump(exclude_none=True, exclude_defaults=True).items())


def _name(a: Analysis | None) -> str:
    return f"{a.lemma.slp1} {_say(a.features)} [{a.source}]" if a else "nothing"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", default="dev", choices=["dev", "held_out"])
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--skip", type=int, default=0)
    parser.add_argument("--kind", default="prose", choices=["prose", "verse"])
    parser.add_argument("--text", default="joined", choices=["joined", "apart", "lasting"])
    parser.add_argument("--other", action="store_true", help="texts that are not classical")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    warm()
    sample = corpus.gold_sample(args.skip + args.n, prose=args.kind == "prose", classical=not args.other, part=args.part)[args.skip:]
    tally = Tally()
    for sentence in sample:
        score(sentence, texts(sentence, args.text), tally, args.show)
    print(f"{args.part} {args.kind} {args.text}: {tally.show()}")


if __name__ == "__main__":
    main()
