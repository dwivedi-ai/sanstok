# UI design brief: what the screens must do

**For whoever designs the sanstok interface.** This lists features and behaviour. The look and layout are yours to decide. The frontend code is written afterwards, from the finished design.

**State on 24 December 2026:** the backend is being built. Design with the examples in this file; no working app is needed for that.

## The person using it

A native Hindi speaker who reads Devanagari easily and knows only a few words of Sanskrit. They want to learn from zero and end up writing essays, letters, speeches, stories and verse that people can read long after them. Others may use it later.

## Rules for every screen

1. **Hindi and English everywhere.** One switch, always in reach. All explanations arrive from the backend in both languages; buttons and menus need both too.
2. **Every Sanskrit word can be clicked**, in lessons, examples, passages, the dictionary and the person's own writing. A click opens the word panel (section 2).
3. **Simple first, detail on request.** Three layers: one plain sentence, then the rule, then the full step-by-step making of the word. Never open on a wall of grammar.
4. **Devanagari is the main script.** A switch adds Latin letters (IAST) below or beside it.
5. **Typing must be easy.** Accept Devanagari and Latin letters. When someone types without special marks ("namaste"), show the possible readings to pick from.
6. **Never change the person's text silently.** Offer; they choose. Everything can be undone.
7. **Don't rely on colour alone** for right, wrong or doubtful. Add a word or an icon.
8. **Say what isn't certain.** That no scholar has checked the meanings yet is said once, on the page of sources, not on every word. Where scholars disagree, show both views.
9. **Private.** It runs on the person's own computer, with no account. No analytics, no online fonts, no outside requests.

## The screens

### 1. Write (the main screen)

- A calm editor for Devanagari, saving automatically
- **Check** the text. Four kinds of mark: **error**, **check this** (unusual or disputed), **suggestion**, **unknown word** (never shown as a mistake)
- **When nothing is marked**, say "no mistake found", never "correct": the program does not check the meaning, and it misses some mistakes. Leave room for this short line and for the share of words it could read
- Click a mark to see: what is wrong, hints one at a time, the reason with its rule, then a button for each possible fix. "Show me the answer" is always available
- When two words are involved, such as an adjective and its noun, highlight both
- **Word-by-word view:** each word with its base word, form and meaning. Joined words are shown split. If a sentence can be read in several ways, let the person pick
- **What can I add?** The sentence's open places as questions (who? to whom? with what? where? when?), filled ones ticked, and suggestions with the exact form. One click inserts it
- **Change this sentence** in one click: past, future, plural, passive, negative, question and others. Show which words changed and why
- **Build a sentence:** choose a verb, fill in who and what, choose the tense, get the Sanskrit with a reason for each word
- Side access to the dictionary without leaving the text
- **Alone mode:** a 15-minute timer with all help hidden

### 2. Word panel (the one-click view)

- The word, its meaning in both languages, and what kind of word it is
- **Buttons for everything it can become**, in groups. For गम् (to go): present गच्छति, past अगच्छत्, future गमिष्यति, command गच्छतु, "having gone" गत्वा, "to go" गन्तुम्, "makes go" गमयति and more
- Show the few a beginner needs first; the rest under "more"
- A button opens its full table (person and number for verbs, case and number for nouns). On a phone the table must still be readable
- A table box can hold **several correct forms** (usual one first) or none
- Click any form to see **how it was made**: building blocks, one simple sentence, then the steps
- **Put this in my sentence**, and **Save to practise**

### 3. Dictionary

- One search box for Sanskrit (any script, any form of the word), Hindi and English
- Results as you type, commonest first. If a changed form was typed, say so: "गच्छति is a form of गम्"
- Word page: meanings, a warning when the Hindi word means something else, which cases a verb needs, examples with their source, similar words, related words, and the word panel
- A missing Hindi meaning shows the English one with a note, not an empty space
- Browse by learner level and by commonness

### 4. Learn

- A course map in five stages (A to E): done, next, and still ahead
- An optional placement check at the start
- A lesson player with seven kinds of step: explanation, example, table (often only part of one), exercise, reading, writing, rule
- Ten kinds of exercise: choose, match, put in order, type the form, fill the gap, into Sanskrit, from Sanskrit, fix the mistake, free writing, letters
- Four results for an answer (updated 24 December):
  - **right**, sometimes with "yours differs from ours and is right too"
  - **nearly right:** a small slip, named
  - **not yet**
  - **we cannot tell:** the answer is not on our list and may be right. Show it beside ours with two buttons, "it says the same" and "it says something else"
- Each result has a reason; hints come one at a time
- Extra practice on any one topic, freshly made

### 5. Review

- Items due today, one at a time: lesson items, saved words, and the person's own past mistakes
- A clear end ("done for today"). No guilt over missed days

### 6. Library

- **Model passages** by level: text, word-by-word meaning, translations that can be hidden, what makes it work, one exercise
- **Idioms, maxims and quotable lines**, searchable, with how to use them
- **Commonly misquoted sayings**, with the correct facts
- **Sentence patterns** from great writers to fill with one's own content
- **Grammar rules** as short cards: plain words, a right example, a wrong one

### 7. My writing

- All pieces: journal, letter, story, essay, speech, memoir, teaching, verse. Draft or finished; search and sort
- Start from a template with guiding questions
- Details of a piece: title, author, place, for whom, why, notes on words, own explanation, Hindi and English translations
- Earlier versions with restore; a trash folder with restore
- **Finish and preserve:** a guided page that shows what is still missing, lets the writer choose a licence (it warns that a public licence can't be withdrawn), previews the result and saves the package

### 8. Progress

- **Three numbers over time**, from the timed pieces written alone: speed, correctness, range
- Strengths and weak spots by topic, each linking to practice
- Words known, lessons done

### 9. Home

- One clear next step, then: continue the last piece, items due for review, and the timed piece when two weeks have passed

### 10. Settings and first start

- Language, script, text size, how fast hints lead to the answer, where the writing is kept
- **How words are joined** (added 24 December), three choices with the same sentence as an example:
  - simple, for beginners: बालिकाः गायन्ति
  - lasting, the usual choice once joining has been learnt: बालिका गायन्ति
  - traditional, every join written, for a finished piece
- First start: choose the language, then lesson 1 or the placement check
- A clear page when the language data is missing, with the command that installs it

## Every screen also needs

Loading, empty, nothing-found and backend-not-running states; keyboard use; screen-reader labels; light and dark; a layout that works on a phone.

## What the design should include

- Every screen above, for phone and computer, in light and dark
- The Write screen in these states: empty, writing, checked with marks, a mark opened with hints, a fix offered, nothing wrong found, and Alone mode
- The word panel for a verb, a noun, and a word that never changes
- A full verb table and a full noun table (8 cases by 3 numbers) on a phone
- One lesson from start to finish, with each of the ten exercise kinds, and the three results
- The four kinds of mark, and the loading, empty and error states
- Text styles for Devanagari, Latin letters with marks (ā ṛ ṣ ṃ), Hindi and English. Test Devanagari with tall and deep words such as र्त्स्न्य, ष्ट्र्य and कार्त्स्न्यम्. Hindi and English texts differ in length, so leave room
- Font for Sanskrit: Shobhika (free to share). It drew all 19 difficult letter clusters correctly in our test

## If it is designed in parts

1. Write, the word panel and the dictionary
2. Learn, Review and Home
3. My writing with preservation
4. Library and Progress

## For the later build (a designer can skip this)

- The backend is planned at `http://127.0.0.1` under `/api/v1`, JSON only, with its description at `/api/v1/openapi.json`. The routes are listed under "HTTP" in [Backend architecture](Backend%20architecture.md).
- **Text positions count Unicode code points; JavaScript counts UTF-16 units.** They differ after an emoji or a rare character, so convert, or marks will land in the wrong place.
- Two marked words can overlap by a letter where words are joined.
- Bilingual text is `{hi, en}`; Sanskrit is `{slp1, deva, iast}`. Show `deva` and `iast`. `slp1` is internal and must never appear on screen.
- Speed targets for the backend: word panel under 100 ms, checking a sentence under 300 ms. Check after a pause in typing, not at every key.
- Ship Shobhika (SIL OFL) with the app, and allow generous line height for marks above and below. Let the browser move the cursor by whole syllables; don't split a cluster to colour part of it.

The exact shapes are in `Frontend data shapes.json`, beside this file. They may still change a little, and the routes are not running yet.

| Screen | Main data shapes |
|---|---|
| Write | `CheckResult`, `Diagnostic`, `Fix`, `Reading`, `Advice`, `Suggestion`, `Change`, `SentenceSpec`, `Built` |
| Word panel | `Entry`, `Family`, `Transformation`, `Table`, `Cell`, `Derivation` |
| Dictionary | `SearchResult`, `Hit`, `Entry`, `Sense`, `Frame` |
| Learn, Review | `Lesson`, `Step`, `Exercise`, `Graded`, `Card` |
| Library | `RuleCard`; shapes for passages and idioms are still being written |
| My writing | `Piece`, `Gloss` |
| Progress | `Progress`, `Skill`, `Score` |
