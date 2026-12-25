"""Anything may be typed: no input may raise, and the calls the reader and the editor make must be quick."""

import random
import time

from sanstok.sandhi import compound, join, link, number_value, pausa, splits
from sanstok.sandhi.shapes import CONTEXTS

LETTERS = "aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshLMH~' .1?"


def test_odd_input_never_raises():
    rng = random.Random(5)
    for _ in range(500):
        words = ["".join(rng.choices(LETTERS, k=rng.randint(0, 4))) for _ in range(4)]
        for context in CONTEXTS:
            join(words[0], words[1], context=context)
        for style in ("simple", "lasting", "traditional"):
            link(words, None, style)
        for i in range(-1, len(words[0] + words[1]) + 2):
            splits(words[0] + words[1], i)
        compound(words)
        pausa(words[2])
        number_value(words[3])


def test_speed():
    """A long chunk of Meghaduta 1.1, cut at every place, and a sentence joined."""
    chunk = "kaScitkAntAvirahaguruRAsvADikArAtpramattaHSApenAstaNgamitamahimAvarzaBogyeRaBartuH"
    splits(chunk, 3, "sentence"), splits(chunk, 3, "compound")          # the tables are made at the first call
    start = time.perf_counter()
    for i in range(len(chunk) + 1):
        splits(chunk, i, "sentence")
        splits(chunk, i, "compound")
    assert time.perf_counter() - start < 0.25
    start = time.perf_counter()
    link(["rAmaH", "vanam", "gacCati", "iti", "Aha", "saH"] * 10, None, "traditional")
    assert time.perf_counter() - start < 0.05
