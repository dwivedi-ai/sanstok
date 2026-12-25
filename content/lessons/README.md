# Lessons: format, skill names, style

The learner reads Hindi and Devanagari with ease and knows a few Sanskrit words. They cannot catch our mistakes, so every form and every accepted answer must be right.

**No Sanskrit teacher has read these lessons yet.** Composed sentences are marked `composed: true`.

## Files

| File | Holds |
|---|---|
| `syllabus.yaml` | All 105 lessons in order: `id title goal minutes needs words skills`, and `writer` (notes for whoever writes the lesson; never shown) |
| `skills.yaml` | Names of the skills in both languages |
| `A01.yaml` … | `id` and `steps` of one lesson. Everything else about the lesson comes from the syllabus |
| `placement.yaml` | The placement check |

The works the lessons rest on are in `content/sources/lessons.yaml`.

`tests/lessons/lesson_files.py` turns these files into `contracts.Lesson`. It is the reference for the rules below.

## A lesson file

```yaml
id: A07
steps:
  - {kind: explain, text: {hi: "…", en: "…"}}            # markdown
  - {kind: example, example: {text: "अहं ग्रामं गच्छामि।", meaning: {hi: "…", en: "…"}, composed: true}}
  - {kind: table, text: {…}, table: {entry: grAma.n, table: m, only: {case: [1, 2], number: [1]}}}
  - {kind: exercise, exercise: {id: A07-1, kind: choose, prompt: {…}, options: […], answers: ["1"], hints: [{…}], skills: [govern.gam]}}
  - {kind: read, example: {…}}                            # a short passage
  - {kind: rule, rule: case.goal}                         # a card of the rule library, for those who want more
  - {kind: write, text: {…}, exercise: {id: A07-11, kind: free_write, prompt: {…}, skills: [govern.gam]}}
```

- The fields are those of `contracts.Step` and `contracts.Exercise`, with one difference: **Sanskrit is typed in Devanagari**, because a teacher has to read these files. `example.text`, `exercise.show` and `exercise.answers` are converted by the loader (`Sa`, and SLP1 for answers).
- A table names an entry, one of its tables, and with `only` the cells to show. Never show a full table to someone who has met three of its cells.
- **In text, bold means Sanskrit and nothing else**: `**गच्छामि**`. An ending has a hyphen: `**-आमि**`. A mistake shown on purpose is struck out: `~~विद्यालये गच्छामि~~`.
- **A new word is introduced as `**गृहम्** = घर`**, or in a row of a markdown table. The tests use this to check that nothing appears before it is explained. In an `explain` step the word counts as known from then on; elsewhere only in that lesson.
- The bold words of the Hindi and the English must be the same words. A Hindi word quoted in the English text goes in curly quotes: “ऊपर”.
- Words stand apart, without sandhi, until C05. From C05 on the tests undo the joins with `sanstok.sandhi` before they look a word up. Write `ं` for a final म् before a consonant, `म्` before a vowel and at the end. Inside a word write the class nasal: सङ्गीतम्, चिन्ता.

## Exercises

| kind | `show` | `options` | `answers` |
|---|---|---|---|
| `choose` | optional | the choices | numbers of the right options, from "0". Each listed number is right by itself |
| `match` | – | `left\|right`, each pair correct; the program shuffles | all numbers |
| `order` | – | shuffled words | sentences |
| `type_form` | the word to change | – | forms |
| `fill` | sentence with `___` | – | only the missing words |
| `letter` | word with `_` for a missing letter or sign | – | the whole word |
| `to_sanskrit` | – (the sentence is in `prompt`) | – | sentences |
| `from_sanskrit` | the sentence | – | meanings, marked `hi:` or `en:` |
| `fix` | a sentence with one mistake | – | the right sentence |
| `free_write` | – | – | none |

**Answers must be complete.** Word order is free and there are synonyms, so an answer is a pattern:

| Written | Means |
|---|---|
| `(बालकः/शिशुः) हसति` | either word |
| `[अहम्] गच्छामि`, `[भवति/अस्ति]` | may be left out; either or neither |
| `न_गच्छामि`, `रामः_सीता_च` | these words stay together, in this order |
| `सः पठति। अहं लिखामि` | `।` ends a sentence: words move only inside their own sentence. The learner sees it, so write it only where a sentence ends |
| `यदा_अहं_पठामि तदा_त्वं_क्रीडसि`, `किन्तु_मोहनः_क्रीडति` | tie the words of a clause, so that its first word stays first |

The loader spells out the choices. `_` and the full stop (`.` in SLP1) stay in the loaded answer. **The grader must:**
1. ignore punctuation and spaces, and treat final ं and म् as the same;
2. accept the units of a sentence **in any order**, keeping words joined by `_` together (`same()` in the loader shows how);
3. accept correct sandhi between words (बालको गच्छति for बालकः गच्छति);
4. for `from_sanskrit`, compare loosely and, when unsure, show our meaning and let the learner judge;
5. never call an answer wrong only because it is not listed: if it reads as correct Sanskrit, show ours beside it and ask for the form being practised.

When an option of `choose` or `match` is a meaning, it holds both languages: `घर की ओर · towards home`.

Every graded exercise has at least one hint. A hint points to the word or the question to ask; it never contains the answer. `explain` is shown after an answer.

8 to 14 exercises of at least five kinds in each lesson, then one piece of real writing. The order is: recognise, form one word, write a sentence, repair a mistake. At least two exercises bring back earlier words or forms.

## The placement check

`placement.yaml` is a list of `items` and a `result` table. An item is an exercise with a few fields more:

| Field | Means |
|---|---|
| `stage` | the stage it belongs to, A to E |
| `tests` | the point the item is about, for the learner's report |
| `retry`, `ask` | `retry` lists correct Sanskrit that avoids the point. Never mark it wrong: show `ask`, which names the form wanted, and let the learner write again |
| `scored: false` | the two free pieces: they do not count towards the result |
| `sample`, `marking` | a model answer and what to look for, where a program cannot judge |

`result` says from the items passed where the learner starts.

## Skills

`<group>.<what>`; the full list is in `skills.yaml`.

- `case.<1..8>.<s|d|p>`: a case in singular, dual, plural. `tense.<lakara>[.<person>.<s|d|p>]`, persons in Western order.
- `stem.<class>-<gender>`: declension classes. `pron.*`, `krt.*`, `verb.*`, `voice.*`, `govern.*` (a word that demands a case), `agree.*`, `syntax.*`, `sandhi.*`, `compound.*`, `hindi.*` (Hindi habits), `script.*`, `num.*`, `time.*`, `write.*`, `style.*`, `figure.*`, `metre.*`.
- `word:<entry id>`: knowing one word.

`words` and `skills` in the syllabus say what a lesson **introduces**. A word is listed once, in the lesson that teaches it. The tests let a lesson use a form only if its word, case or tense has been introduced, or the form is explained on the spot.

## Style

- One new idea in a lesson. Start from what Hindi already gives, and say at once where Hindi misleads.
- Explain a term when it first appears, in plain words. The traditional name comes after the idea: "को … Sanskrit calls this द्वितीया".
- Hindi as a good Hindi teacher speaks, with आप; not translated from the English. The English says the same thing and need not follow it word for word.
- Warm, adult, brief. No praise, no exclamation marks, no childish examples.
- The learner may be a man or a woman: "जाता/जाती हूँ", गतवान् / गतवती.
- Examples are things a person would truly say.
- Rules and tables come from `docs/research_notes/`, never from memory. Where authorities differ, say so and accept both.
- Do not show forms that do not exist, except struck out or in a `fix`, and always with the right form beside them.
