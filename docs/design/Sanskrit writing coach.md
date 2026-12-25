# Design proposal: a Sanskrit writing coach

**Status: approved 24 December 2026; built the same day.** How it is put together: [Backend architecture](Backend%20architecture.md). The screens are in [frontend](../../frontend/README.md).
The research is complete, and this draft has been checked against both reports.

## Purpose

You want to write your own thoughts in clear, powerful Sanskrit, in every form, so that people can read them long after you. The tool has three jobs, in this order:

1. **Make you a better writer.** You write; it finds mistakes, explains them and helps you improve the sentence.
2. **Keep what you write**, with everything a distant reader needs to understand it.
3. **Later, help others** do the same, and grow into the larger Sanskrit system you have in mind.

## Rules it must never break

1. **Never call correct Sanskrit wrong.** A coach that does this teaches errors. If it isn't sure, it says so.
2. **Every correction names its rule** and, where possible, shows a real example.
3. **You try first, but you can always ask for help at once.**
4. **It never replaces your words silently.** It offers; you choose.
5. **Your writing is yours.** It is stored on your computer as plain text and sent nowhere unless you turn that on.

## What using it is like

You want to say *बच्चे को फल अच्छा लगता है* and write:

> बालकं फलं रोचते ।

| Step | What you see |
|---|---|
| Hint 1 | Look again at **बालकम्**. |
| Hint 2 | The case is the problem. Who is being pleased? |
| Hint 3 | With रुच् "to please", the person pleased takes the dative (Pāṇini 1.4.33). Compare देवदत्ताय रोचते मोदकः. |
| Answer | बालकाय फलं रोचते । |

Beginners reach the answer in fewer steps; stronger writers get the hints first. Some days later it asks you for the same pattern in a new sentence. If you keep missing it, it comes back more often.

## Four modes

| Mode | What happens | Counts as progress |
|---|---|---|
| **Learn** | You write; it hints, explains and asks for a rewrite | Yes |
| **Alone** | You write with all help off, for 15 minutes every two weeks | Yes, this is the real measure |
| **Translate** | It drafts, you edit. Comes later, clearly labelled | No |
| **Preserve** | It packages a finished piece for future readers | – |

## How it checks a sentence

1. **Clean** the text: repair look-alike characters and wrong visarga signs.
2. **Read** it: split joined words and list every possible analysis of each word. *(This is the tokenizer you asked for. It keeps your original text untouched and stores the splits beside it.)*
3. **Choose** the reading that makes the whole sentence fit.
4. **Check** four things: word forms; agreement; the case each verb needs; known Hindi habits.
5. **Report** at one of three levels:

| Level | Meaning | Source |
|---|---|---|
| **Error** | No permitted reading makes this correct | Rules and tables |
| **Check this** | Unusual or disputed; both views are shown. For words shared with Hindi it asks which sense you mean | Rules, with the disagreement |
| **Suggestion** | Correct, but could be clearer or stronger | Style notes and model passages |

An unknown word is reported as "I don't know this word", never as an error.

## Making it powerful, not only correct

Once a sentence is correct, the coach can offer:

- the revision checklist from the research (hidden verbs behind *karoti*, buried main point, filler, long compounds, broken parallels);
- a passage by a great writer who did something similar;
- exercises the old teachers prescribed: reword while keeping the sense, fill gaps in a model line, combine sentences, translate and compare with the original.

**Style setting.** The default I propose is *lasting*: the simplicity of the official standard (short sentences, few compounds) with exact verbs and idioms from classical authors. *Simple* and *traditional* can be chosen instead. Grammar rules are the same in all three.

## Preserve

For each finished piece it makes one folder holding:

- **Head:** title, author, place, date in the Common Era and one Indian era; who it is for, what it is about, and why.
- **Text:** as you wrote it, plus a copy with words separated and a copy in Latin letters (IAST).
- **Help for the reader:** notes on new or shifted words, names and places; your own short explanation; Hindi and English translations.
- **Close:** a traditional closing note with title, author, version, length and the licence you choose.
- **Files:** plain Unicode text, and an archival PDF (PDF/A) that is tested by copying a line of Devanagari back out.
- **Safety:** checksums that reveal damage, and a reminder to keep three copies in different places, one of them offline.

It asks before attaching a public licence, because one can't be withdrawn. Diaries and letters that name living people deserve extra thought.

## Where a language model fits

Rules can check forms, agreement and case. They cannot tell whether a sentence says what you meant, or sounds natural. A language model can comment on that, but translation scores into Sanskrit are low (30.0 against 58.1 for Hindi on the same test), and no one has published what kinds of grammar mistakes they make. So:

- it is **optional** and off by default, because it would send your private writing to an outside service;
- everything it says appears as a *suggestion*, never as an *error*;
- any Sanskrit it proposes must pass the rule checks before you see it.

## What it is built from

| Part | Plan |
|---|---|
| Word forms and joining | Repair the early code. It matched 3,056 of 3,412 noun and pronoun forms, 368 of 371 regular verb forms and 1,023 of 1,023 standard sound joins |
| English sentence reader | Drop for now: 19 of 80 test sentences came out wrong, 7 without any warning |
| Reading and checking Sanskrit | New. Nothing in the early code does this |
| Which case each verb takes | The researched table of 253 entries |
| Dictionary | Start a new one, using the early list only as a checklist. Of its 1,092 entries, 1,040 are sound words, 9 are wrong and 43 doubtful, but it gives one Sanskrit word per English word, with no meanings, sources or alternatives. See below |
| Texts and word data | The Digital Corpus of Sanskrit (texts, word counts, split compounds, short English meanings; CC BY 4.0), English Wiktionary (genders, and tables once Vedic forms are filtered out; CC BY-SA 4.0), and root meanings in Hindi from ashtadhyayi.com (free with credit) |
| Translate-and-compare exercises | Everyday Hindi–Sanskrit pairs from Dayananda's *Saṃskṛtavākyaprabodha* (816, after a teacher's review) and IN22 (CC BY 4.0). Later, old student editions with Hindi translations, 1894 to 1929 (*Hitopadeśa*, *Pañcatantra*, Bhartṛhari), after correcting the scans and confirming each translator's death date |
| Font | Shobhika: it drew all 19 difficult letter clusters correctly in a test, and its licence allows sharing |
| Screen | A page in your browser that runs on your own computer, since it shows Devanagari properly |

Because you want others to use it, only material that may be shared freely goes in.

**What each dictionary entry holds:** the exact sense, with Hindi and English glosses; a warning if the Hindi word means something else; gender, or verb class and voice; the case each participant takes; whether it is classical, modern or disputed; ranked alternatives; a cited example; the source and its licence; and whether a person has reviewed it. It grows with the words you actually use, starting from the commonest.

**The main gap is Hindi.** No large, clean, openly licensed Sanskrit–Hindi dictionary was found. The Hindi meanings will have to be written for this project, a few hundred common words first.

**Kept out of anything shared:** the Cologne files of Apte, Monier-Williams and Borooah and the GRETIL texts (non-commercial), the 1966 Hindi Apte (rights reserved), Charudeva Shastri's books (protected in India to the end of 2047), sanskritdocuments.org (bans automated and AI use), and corpora marked for research only. Model passages are taken from the Digital Corpus or Wikisource instead.

## Order of building

| Step | You get | It is finished when |
|---|---|---|
| **1. Practice and journal** | A page where you translate a sentence and compare it with the original, write your own pieces, and take the timed "Alone" test. It needs no grammar checker, so it is useful at once and gives no verdicts that could be wrong | You can practise, write and save a piece, and see your three numbers over time |
| **2. Checker** | It finds and explains errors in what you write, with hints, and brings your mistakes back later | All tests below pass |
| **3. Style** | Model passages, idioms, checklist, and exercises that reuse a great writer's pattern | Each exercise can be done from start to finish |
| **4. Preserve** | Finished pieces packaged for the future | Another program can open the text, and Devanagari copies correctly out of the PDF |
| **5. Bigger system** | Hindi or English to Sanskrit help, verse, sharing with others | Decided after steps 1 to 4 |

Practice comes first because the research rates translate-and-compare the best exercise found, and it doesn't depend on the hardest part being finished. Steps 1 and 2 can be built side by side.

## How we will know the checker is right

My first tests came from memory and missed real errors, so these come from the sources instead:

1. **Every printed table** in the research becomes a test, noun and verb.
2. **Every accepted answer** in the level check must pass, and the usual wrong answers must be caught.
3. **Teachers' wrong and right pairs**, first sorted into error, disputed and preference, because respected teachers disagree on some. Real errors must be caught, disputed ones marked "check this", and every right version must pass.
4. **False alarms:** run it over correct prose by classical authors and count how often it complains. Proposed limit: "Error" on no more than 1 sentence in 100, with every case read by hand.
5. **A person who knows Sanskrit** reviews a sample of its explanations before others use it.

## What it will not do

- It won't judge meaning or beauty with certainty. Those stay suggestions.
- It won't accept every rare but correct form at first. Those show as "check this".
- It won't know every word at first, and its Hindi meanings will start small.
- It won't replace a teacher. It should make time with one more useful.

## Decisions for you

| Decision | My proposal |
|---|---|
| Default style | *Lasting*: simple sentences, classical idiom |
| Language of explanations | Hindi or English, switchable. **Which first?** |
| Language model | Off until you turn it on |
| Where your writing is stored | A private folder on your computer, left out of anything shared |
| Someone who knows Sanskrit well | Do you know a teacher or scholar who could review samples? |

## Sources

- Reports: [How to write correct Sanskrit](../reports/How%20to%20write%20correct%20Sanskrit.md), [Writing powerful Sanskrit](../reports/Writing%20powerful%20Sanskrit.md)
- Early code check: [grammar engine](../research_notes/Early%20code%20check/01_engine.md), [word list](../research_notes/Early%20code%20check/02_dictionary.md)
- [Poetics](../research_notes/Writing%20powerful%20Sanskrit/01_poetics_for_writers.md), [model prose](../research_notes/Writing%20powerful%20Sanskrit/02_model_prose_and_idiom.md), [learning to write](../research_notes/Writing%20powerful%20Sanskrit/03_learning_to_write.md), [forms and lasting texts](../research_notes/Writing%20powerful%20Sanskrit/04_genres_and_lasting_texts.md), [idioms and sayings](../research_notes/Writing%20powerful%20Sanskrit/05_idioms_maxims_sayings.md), [open materials](../research_notes/Writing%20powerful%20Sanskrit/06_open_materials.md)
