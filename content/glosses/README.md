# Core vocabulary: the file format

About 1,900 hand-made Sanskrit words with meanings in Hindi and English. The dictionary builder reads every `*.yaml` in this folder; `tests/glosses/` checks their form.

**Nobody who knows Sanskrit has reviewed these entries.** The meanings were written by a machine from the sources named below, and every sense says so: `hi_by: sanstok`, `reviewed: false`. A teacher who has checked a sense changes that to `true` and adds their name in `reviewed_by`.

## Files

One file per topic: `people_family.yaml`, `body.yaml`, `verbs_motion.yaml`, `modern.yaml` … Each is a map with two keys:

```yaml
about: {hi: परिवार और लोग, en: Family and people}
entries: [ ... ]
```

Read all files and join the `entries`. An id occurs once in the whole folder. Edit the files by hand and run `uv run --no-sync pytest tests/glosses -q` afterwards.

## An entry

The fields, shown on a shortened entry (`near` and `false_friend` are added to it here for illustration):

```yaml
- id: ruc.v1                      # the rule in sanstok.contracts
  lemma: ruc                      # SLP1
  pos: v                          # n adj pron num v ind name
  verb: {root: ruc, gana: 1, prefixes: [], upadesha: 'ruca~\', padas: [A]}
  present: rocate                 # verbs only: he/she/it, present tense
  level: 1                        # 1 (first weeks) to 5
  topics: [feelings]
  false_friend: {hi: ..., en: ...}     # only if a Hindi speaker would be misled about meaning or gender
  near:                           # words close in meaning, and how they differ
    - {id: iz.v6, hi: ..., en: ...}
  related: [ruci.n]               # same root or family
  checked: [vaidya, dcs_lookup, ashtadhyayi, vidyut_kosha]
  senses:
    - id: ruc.v1#1
      hi: अच्छा लगना, पसंद आना
      en: to please, to be liked
      usage: classical            # classical modern disputed vedic technical
      cases: {hi: ..., en: ...}   # which cases the word takes, in plain words
      note: {hi: ..., en: ...}
      examples:
        - {sa: bAlakAya modakaH rocate, hi: ..., en: ..., composed: true}
      source: {id: vaidya, where: 'ruc, p. 612'}
      hi_by: sanstok
      reviewed: false
```

Always present: `id lemma pos level topics checked senses`, and in a sense `id hi en usage source hi_by reviewed`. Everything else appears only when it says something.

`topics`, `checked`, `present`, `near` and `cases` have no field of their own in `contracts.Entry` and `contracts.Sense`. The explanation in `near` is lost if a reader keeps only the ids.

### Spelling

- A nasal before a stop is written with the letter of its class: `saNkoca`, `sanDi`, `sampad`. Before other consonants it is `M`: `saMvad`.
- Adverbs keep their final `s` or `r`: `Svas`, `punar`, `namas`, as in the lessons and rules.
- `sa` in examples is SLP1, word by word, **without sandhi between words**: visarga as `H`, no full stop. Use `sandhi.link` to join them.

### Nouns, adjectives, pronouns, numerals, names

`nominal` holds the fields of `contracts.NominalSpec` except `pos`:

```yaml
nominal: {stem: mahat, genders: [m, f, n], feminine: mahatI}
nominal: {stem: dAra, genders: [m], only_number: 3}
```

- `genders`: for a noun, the genders it may have, the usual one first. For an adjective always `[m, f, n]`.
- `feminine`: the feminine stem of every adjective, filled in even when it is regular.

The gender follows the DCS word list where Vaidya's digital file disagrees with it. That file has many wrong genders (*maraṇa*, *gamana* masculine; *jaya*, *lekha* neuter).

### Verbs

`verb` holds the fields of `contracts.VerbSpec`; `padas` lists the voices in which the verb is used in this sense, the usual one first.

- `gana` is the class in the Dhātupāṭha, as Vidyut has it. It can differ from Western dictionaries: *śṛṇoti* is `Sru.v1`, not class 5.
- `upadesha` is the Dhātupāṭha spelling. It tells apart roots that look alike.
- `prefixes` are in traditional spelling: `ud` (not `ut`), `nis`, `dus`, `sam`, `A` … `Srad` in *śraddadhāti* is treated the same way.
- Causatives with a meaning of their own (दिखाना, रखना) are separate entries with `derived: causative`. Their id is the id of the plain verb with `.2`, and their lemma is the stem: `dfS.v1.2`, lemma `darSay`. Desideratives end in `.3`: `kf.v8.3`, lemma `cikIrz`. **Match a verb by root, gana, prefixes and derived, not by the number in the id.**
- `cases` is an explanation for the reader. The case frames in `content/rules` decide what the checker does.

### Senses

- One sense, one meaning. A word with two everyday meanings has two senses, the commoner first.
- `hi` and `en` hold short glosses separated by commas, best first. Something in round brackets narrows a gloss and should be ignored by search: `उठना (सोकर)`.
- `usage`: `classical` = in the old literature in this sense. `modern` = accepted today, absent or different in the old literature. `disputed` = in use, but authorities object or several words compete; `note` says what to prefer.

### Examples

- `composed: true` without `source`: written for sanstok. They were compared with the DCS corpus, and lines found there as quotations now carry their source; a short everyday sentence may still coincide with an old one.
- `source` and `composed: false`: a quotation, with the sandhi undone.
- `source` and `composed: true`: adapted from that line.

## What `source` and `checked` mean

- `source` of a sense: a place where this meaning, or a word for it, is found. `id` is a key in `content/sources/glosses.yaml`; `where` is a headword and page (Vaidya), a word number (DCS), a root number (ashtadhyayi.com) or a section of a research note. A script chose most of them because the article shares a word with the English gloss. For senses where it found none, the article was read or a note is cited.
- `checked` of an entry: where a script found the word. For nouns the gender had to agree with Vaidya; for a verb `ashtadhyayi` confirms only the root, not the verb with its prefix; `vidyut_kosha` only knows the form. An empty list means a modern coinage known from the research notes.

Neither says that a person approved the Hindi or English.

## What the tests do not cover

Whether a gloss is right, whether the Hindi sounds natural, and whether an example is a good sentence. The tests check form, ids, links, legal genders and classes, that every cited page exists, and that every word of every example can be formed.
