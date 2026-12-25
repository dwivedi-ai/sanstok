# The literary library: format and rules

What good Sanskrit sounds like, and how to borrow it. `src/sanstok/library/texts.py` reads these files.

**No Sanskrit teacher has read these files yet.**

| File | Holds |
|---|---|
| `idioms.yaml` | Set phrases: noun and verb that belong together, fixed turns of speech |
| `maxims.yaml` | *Nyāyas*, proverb-like pictures that settle a point |
| `sayings.yaml` | Lines worth quoting |
| `misquoted.yaml` | Popular sayings that are often altered or credited to the wrong book, with the facts |
| `passages/*.yaml` | Glossed passages: `reader` (graded reading) and `model` (a piece to imitate) |
| `patterns.yaml` | Sentence frames from great writers, to fill with one's own content |
| `faults.yaml`, `figures.yaml` | Ten faults to look for, eight figures of speech to learn first |
| `checklist.yaml` | Steps for revising a finished piece |
| `tags.yaml` | Every tag, with its name in both languages |

Sources are named in `content/sources/library_texts.yaml`.

## Rules

- `check: checked` means: these words were found at this place in the open edition that `source.url` points to. Anything else is `unchecked`, and a note or the correction says what is known.
- Verse numbers are those of the linked edition. A printed book may differ by one or two.
- Text comes from open sources only: the Digital Corpus of Sanskrit, Sanskrit Wikisource, old prints. Both translations are our own.
- `composed: true` marks Sanskrit written for sanstok. It is always `unchecked`, stays simple, writes its words apart without sandhi, and must pass our own form engine.
- Where a passage leaves words out, it prints `…`. Where it corrects a misprint of the open copy, `note` says so.

## A passage

```yaml
- id: trini-ratnani
  level: 1                      # 1 = two or three short sentences, 5 = art prose
  kind: reader
  title: {hi: …, en: …}
  text: पृथिव्यां त्रीणि रत्नानि …   # words apart where Devanagari allows it; । ॥ … stand alone
  words:                        # every word of the text, in order
    - {at: पृथिव्यां, word: पृथिव्याम्, lemma: पृथिवी, form: n.f.7.1, hi: पृथ्वी पर, en: on the earth}
  translation: {hi: …, en: …}
  works: [{hi: …, en: …}]       # what makes it work
  exercise: {hi: …, en: …}
```

`at` is the written chunk and is left out when it equals `word`. When sandhi joins words, they share one chunk: तथैव gives two entries, both with `at: तथैव`. `parts` lists the members of a compound.

## Form codes

| Code | Meaning |
|---|---|
| `n.m.1.1` | noun, masculine (`m f n`), case 1–8 (8 = vocative), number 1–3 |
| `adj` `pron` `num` `name` | the same, for adjectives, pronouns, numbers, names; `pron.-.6.1` = no gender |
| `v.lat.3.1` | verb: tense or mood, person (1 = I, 2 = you, 3 = he, she, it), number |
| `v.ta.m.1.1` | participle: suffix, gender, case, number |
| `v.tva` `v.ya_absolutive` `v.tum` | having done; the same after a prefix; to do |
| `ind` | word that never changes |

Tenses and moods: `lat lan lrt lot vidhilin lit lun lut lrn ashirlin`. Suffixes: `ta tavat at ana ya_passive tavya aniya ya_gerundive`. Added at the end where needed: `.pass .imp` (voice), `.caus .des .int` (derived verb), `.comp .sup` (degree), `.P .A` (pada). The lemma of a verb is its root, with its prefixes: `उप-गम्`.
