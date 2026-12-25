# Meanings of the commonest words

One line for one meaning, for words that the dictionary knows from its sources but that had no Hindi. `content/glosses/` holds the full entries (gender, forms, near words, examples); a word stands in one of the two folders, never in both.

**Nobody who knows Sanskrit has reviewed these lines.** The Hindi was written by a machine from the sources named in each line. The dictionary marks every one `hi_by: sanstok`, `reviewed: false`.

## A line

```
id|hi|en|usage|source|where|note hi|note en
```

```
sUta.n|सारथि, रथ हाँकने वाला|charioteer|classical|vaidya|790
sUta.n|भाट, कथा सुनाने वाला|bard, teller of old stories|classical|dcs
apaha.adj|दूर करने वाला (समास के अंत में)|removing, destroying (at the end of a compound)|classical|vaidya|40
```

- `id`: the id of the dictionary entry, written exactly as there.
- A word with several meanings has several lines, one after another, the commonest in the old texts first. Three at most, four for a very common verb.
- `hi`, `en`: short glosses separated by commas, best first. Something in round brackets narrows the gloss and is ignored by search. No full stop, no semicolon. No Latin letters in `hi`, no Devanagari in `en`; Sanskrit words in `en` are in IAST.
- `usage`: `classical`, `vedic`, `modern`, `technical` or `disputed`.
- `source`: `vaidya` (with the page in `where`), `dcs` (the word list of the Digital Corpus of Sanskrit), `wiktionary`, `ashtadhyayi` (Dhātupāṭha).
- `note hi`, `note en`: optional, always both. Only for what a Hindi speaker would otherwise get wrong: a word whose Hindi meaning is different, or a case it takes.
- Lines beginning with `#` and empty lines are skipped.

Run `uv run --no-sync pytest tests/meanings -q` after a change.
