# Early engine check: what is right, wrong and missing in `src/sanstok/`

Read-only review. No file under `src`, `tests`, `scripts` or `data` was changed (checksums of 49 files compared before and after; the Kosha data files were not checksummed). The word lists in `lexicon/` were not reviewed. "Notes NN" means the files in `docs/research_notes/How to write correct Sanskrit/`.

## Verdicts

| Module | Correct? | Useful for checking a learner's sentence? | Verdict |
|---|---|---|---|
| `varna.py` | Yes. 16 of 16 lines scanned correctly | Yes: sound classes, syllable weights for metre | **Keep.** One-line fix |
| `sandhi.py` | Joining is strong: 1023 of 1023 grid defaults. The reverse direction crashes | Half: it can test "is this join allowed?", but cannot take a sentence apart | **Repair**, then build the splitter |
| `numbers.py` | Yes. Cardinals 100 of 100, ordinals 100 of 100 | Partly: no number-word → value, no accepted variants | **Keep.** Add variants and a reader |
| `morph.py` | Mostly. Nouns 3056 of 3412 cells; verbs 368 of 371 model cells, 210 of 235 irregular forms | Not yet: gives one form, never the full permitted set, and cannot analyse | **Repair** |
| `roots.py` | Data good; choice among same-spelled roots is wrong for common verbs | Partly: needs a sense key | **Repair** |
| `ir.py` | Yes. 80 of 80 clauses survived the JSON round trip | Yes, as the record of what the writer meant | **Keep.** Add missing constructions |
| `backend.py` | Mostly. 40 of 46 rule tests right (37 in the expected order) | Partly: its agreement and case rules are what a checker needs, but they are buried in generation code | **Repair** |
| `lipi.py` | Conversion yes; detection no | Essential entry point, and it misreads plain typing | **Repair** `detect` |
| `translit.py` | No. "Sita" → *siṭa* masculine, "John" → *johna* | Little | **Rewrite or drop** |
| `frontend_en.py` | 80 sentences: 45 good, 16 acceptable, 19 wrong (7 of them with no warning), 0 crashes | Little: it reads English, and a coach must read Sanskrit | **Rewrite**; do not extend |
| `tests/` | 65 of 65 pass | They cover only `morph` | **Keep**, extend |

**The main gap is not a bug.** No function in the engine takes a Sanskrit sentence as input. A checker needs four things that do not exist: a splitter, a word analyser, checks over the analysed words, and messages that name the rule. The generating parts can support it, because "is this form permitted?" can be answered by generating all permitted forms, but only after the repairs below.

## The most serious errors

Ordered by the harm to a learner. All were produced by running the code.

1. **Very common words come out wrong** (`morph.decline`). A checker built on this would mark the learner's correct form as an error.
   - *idam* neuter plural: *idāni* for **imāni**.
   - *śrī, dhī, bhū*: *śryau, dhyau, bhvau* for **śriyau, dhiyau, bhuvau** (15 cells each).
   - *eka* m./n.: *ekāya, ekāt, eke* for **ekasmai, ekasmāt, ekasmin**.
   - Comparatives in *-īyas*: *śreyāḥ, śreyasau* for **śreyān, śreyāṃsau**.
   - Genitive plural of *akṣi, asthi, dadhi, sakthi*: *akṣīṇām* for **akṣṇām**.
   - *viṃśati* singular: *viṃśatye, viṃśatyaḥ, viṃśatyau*, which match neither permitted set.
2. **The wrong root is picked silently** (`roots.root`, line 59 takes the first listing). *hā* "leave" gives *jihīte* for **jahāti**, *śās* "teach, rule" gives *śāste* for **śāsti**, *yam* gives *yamati* for **yacchati**. It also spoils the participle (*hāna* for **hīna**, *śāsta* for **śiṣṭa**, *yamita* for **yata**) and the absolutive (*hātvā* for **hitvā**). In the index 147 of 2441 name + class pairs have more than one listing.
3. **Voice ignores the prefix** (`morph.conjugate`, line 167 tries parasmaipada first). *saṃgacchati, ādadāti, bhunakti* ("eats") for **saṃgacchate, ādatte, bhuṅkte**. 10 of 47 prefix and voice tests fail, 9 of them on voice.
4. **Sandhi cannot be undone.** `sandhi.inverse_table()` stops with `KeyError: 'X'` (line 51), and the `Splitter` class named in the file's opening text does not exist.
5. **The English reader can reverse the meaning without a warning.** "Neither the king nor the queen came" → *rājā rājñī vā āgacchat*, "the king or the queen came". Its stated promise is that nothing is dropped silently.
6. **Words in original *-r* are joined wrongly.** *pitaḥ + atra* → *pito'tra* for **pitar atra**; the same for *mātaḥ, bhrātaḥ, ahaḥ, svaḥ, dvāḥ* unless the caller sets a flag. `backend.Pada.unit()` sets it only for *punaḥ, prātaḥ, antaḥ*. *bhoḥ + acyuta* → *bhor acyuta* for **bho acyuta**.
7. **Plain typing is read in the wrong scheme** (`lipi.detect`). Any text without diacritics counts as SLP1, so *gacchati* or *bhavati* typed in ordinary letters turns into other sounds. Of 226 real words without diacritics printed in the notes, 59 are misread.

## Module by module

### `morph.py`: repair

**Nouns, against the paradigm tables of notes 03** (independent of Vidyut: printed shabda tables compared there with a second source).

| Tables | Cells matching a listed form |
|---|---|
| Full paradigms | 2181 of 2488 |
| Principal-forms table, 23 stems | 137 of 184 |
| Pronouns | 738 of 740 |
| **Total** | **3056 of 3412** |

- All 356 mismatches are listed in Appendix A. 4 of the 356 are not real errors: *viṭtsu, tviṭtsu, liṭtsu* are permitted (8.3.29), and one *bhavat* cell is the participle/pronoun homonym.
- Not covered: the short-stem table 3.12, *kaścit*, *ena*, and the comparative tables in §8.
- Rows for *sīman* f. (24 cells, *sā*), *vidvas* n., *arvan, vṛtrahan, udac, pratyac* are wrong nearly throughout. They are rare, but the output looks normal, so the engine should refuse instead.
- Feminines: *mahatī, balinī, kartrī, sundarī* are right. *bhagavat, vidvas, śreyas* give *bhagavat, vidvāḥ, śreyāḥ* unless the caller supplies **bhagavatī, viduṣī, śreyasī**.

**Verbs, against notes 04**

| Test | Result | Independent of Vidyut? |
|---|---|---|
| Model paradigms (9 roots) | 368 of 371; the other 3 are the permitted spelling *rundhaḥ, rundha* | Yes, Whitney |
| Irregular forms | 210 of 235: 15 wrong homonym, 2 blessing-only forms (*dugdhāt, līḍhāt*), 8 permitted but odd (*āttha* for *bravīṣi*, *vidāṅkuru* for *viddhi*, *stavīti* for *stauti*) | Mostly; the *jāgṛ* row is partly Vidyut data |
| Principal parts, 45 roots × 5 | 217 of 225: 5 homonym (*hā, yam*), 3 permitted perfects in *babhūva* | **No.** The notes' table was generated by Vidyut |
| Passive examples | 30 of 32: *hā* wrong; *bhañj* not found under the key I used | Not traced |
| Causatives | 23 of 23 | Not traced |
| Past tense after a prefix | 10 of 10 | Yes |
| Voice with a prefix | 37 of 47 | Yes |

**Participles and the like, against notes 05**

| Form | Result | Where the expected forms came from |
|---|---|---|
| *-ta / -na* | 107 of 114 | 76 are printed in notes 05; I supplied 38 |
| Absolutive | 49 of 50 (*hātvā*) | 16 printed in notes 04–05; I supplied 34 |
| Infinitive | 27 of 27 | 4 printed; I supplied 23 |
| Present participles | 14 of 14 | Rules in notes 05 |

The 7 *-ta* misses: *hāna, śāsta, yamita* are wrong homonyms; *vidita* for *vid* class 6 (Vidyut also offers *vinna*); *pīta* for *pīna*, where my root choice is doubtful; *majj* and *lamb* not found under the keys I used. My own expected forms are weaker evidence than the printed ones.

Repairs:
- Return **every permitted form** with a mark for the usual one. `_pick` (line 69) throws the others away, so a correct *viṃśatau* or *tad* could be called wrong.
- Add stored tables for the stems in item 1 above and those in Appendix A. `_PLAIN_I` (line 35) lists *śrī, dhī, hrī, bhī* but only changes how they are passed on; it does not give the *-iy-* forms.
- Take voice from a table keyed by prefix, root and sense (notes 04 §4), not from a default.
- Fix the *-tāt* filter (line 76), which misses *-dhāt* and *-ḍhāt*.
- Raise an error for stems that have no reliable table.

**`derivation()`** returned 24 steps with sūtra numbers for *gacchati*. This is a real asset for explaining a form. I tried one verb only.

### `roots.py`: repair

- Key entries by sense, or return all listings and make the caller choose.
- `split_prefixes`: 15 of 28 right. It fails where a sound changes (*praṇam, niṣad, abhiṣic, saṃskṛ, utthā, pariṇī, pratiṣṭhā, duṣkṛ*), returns non-prefixes (*ut, nir* for *ud, nis*), and reads *uddhṛ* as *ut + dhṛ*. Replace it with a stored list of prefixed verbs, which the main report recommends for meaning anyway.

### `sandhi.py`: keep the joining rules, repair the exceptions, build the reverse

| Test against notes 02 | Result |
|---|---|
| Grid: vowels | 121 of 121 |
| Grid: visarga | 492 of 492 |
| Grid: stops | 164 of 164 |
| Grid: nasals | 246 of 246 |
| Named examples between words (60) | 54 right, 6 wrong |
| Named examples inside compounds (46) | 24 default, 2 permitted variant first, 7 offered but not first, 13 wrong |
| Named examples prefix + verb (15) | 3 default, 1 variant first, 1 offered but not first, 10 wrong |

- In 95 grid cells a variant the notes allow is missing (for example *kay āste*, *v̐* and *l̐* for *m* before *v* and *l*). A checker would reject those spellings.
- Wrong between words: *bhoḥ, bhagoḥ* + voiced (3), *śivāya + om*, *kva + eva* (only in one sense), *praśān + tanoti*.
- Wrong inside words: the changes *n → ṇ* and *s → ṣ* are not done (*praṇamati, niṣīdati, pūrvāhṇa*), nor listed exceptions such as *svaira, akṣauhiṇī, prejate, utthāna, saṃskaroti*. `morph.conjugate` gets most prefixed verbs right by another route.
- Unjoinable words (dual endings and the like): 5 of 5 right when the caller marks them. Without the mark *amī + īśāḥ* and *aho + api* are joined wrongly.
- Only one multi-word sentence was tried in each of the modes full, light and none; all three were right. The SandhiKosh evaluation script was not run, because the dataset is not on this machine.
- Each join carries its sūtra number, which is what a coach needs for its explanations.

Repairs: the `X` entry in `varna.LENGTHEN`; the exception lists; a full list of *-r* words including vocatives of *-ṛ* stems; the missing variants; then the splitter. The severity levels in notes 02 (error inside a word, no message between prose words, warning inside a half-verse) are not in the code.

### `numbers.py`: keep

- Cardinals 100 of 100 and ordinals 100 of 100 against notes 08 (3 of each differ only in how visarga is spelled). About 40 larger numbers follow the *adhika* pattern in the notes.
- Declined numerals, through `morph`: 155 of 168. 3 misses are the permitted *ṣaṭtsu*; the 10 real ones are *eka* and *viṃśati*.
- Missing: other accepted words (*ekonaviṃśati, dvicatvāriṃśat*), short ordinals, zero, and reading a number word back to its value.

### `ir.py` and `backend.py`: keep the first, repair the second

46 hand-built clauses taken from the rules and examples of notes 05–07: **37 exact, 3 right words in another permitted order, 6 wrong or not possible**.

| Failing case | Expected | Got |
|---|---|---|
| "I or he goes": nearest subject decides (07 §1) | *ahaṃ sa vā gacchati* | *… gacchāmi* |
| *-ta* of a motion verb with an active sense (3.4.72) | *devadatto grāmaṃ gataḥ* | only *devadattena grāmo gataḥ* |
| Predicate noun with an impersonal gerundive (07 §1) | *mayā anucareṇa bhavitavyam* | *mayā anucaraḥ bhavitavyam* |
| *lakṣa* takes the genitive (07 §1) | *gavāṃ lakṣam* | *lakṣaṃ gāvaḥ* |
| Passive present participle | *goṣu duhyamānāsu* | *duhānāsu goṣu* |
| *mā* + aorist without augment | *mā gamaḥ* | *mā agamaḥ* |

- Right: person and gender of joined subjects, passive and impersonal agreement, two-object verbs in both voices, causatives, *viṃśatiḥ* as a singular noun, absolutive, infinitive, locative absolute with *-ta*, conditional pairs.
- Compounds: 23 of 30. Wrong: *vācpati, vidvojana, śreyaḥkāma, namaḥkāra, duḥkara, niḥphala, puṃḥkokila*. The 30 expected forms are standard words I chose, not a printed table.
- Constructions with no slot in `ir.py`: *iti* and *cet* (possible only by misusing `Sub`), *tu* and *hi* in second place, *na … na*, relative clauses beyond the simple pair.
- The case frames of notes 06 §4 (253 entries) are not in `backend.py`; it uses whatever case it is given. **For a coach this table is the most valuable missing piece**, since choosing English-style cases is a typical learner error.
- For checking, move `vacana_of`, `person_of`, `linga_of` and `_role_case` into a rules module that both a generator and a checker can call.
- There is no function that returns the finished sentence; the caller must join the words.

### `frontend_en.py`: rewrite, and not first

| Set | Good | Acceptable | Wrong, reported | Wrong, silent | Crash |
|---|---|---|---|---|---|
| 45 simple sentences | 29 | 8 | 5 | 3 | 0 |
| 35 aimed at rules in notes 06–07 | 16 | 8 | 7 | 4 | 0 |
| **80 together** | **45** | **16** | **12** | **7** | **0** |

I judged these against notes 06 and 07; no second reader checked them. Every sentence is in Appendix B.

- It works better than its history suggests. *āmrāṇi mahyaṃ rocante, chātrā ācāryaṃ praśnam apṛcchan, yāṃ bālikām aham apaśyaṃ sā …* are all correct.
- The silent errors are the reason not to build on it: reversed meaning ("neither … nor"), a lost superlative, address read as "among", *saha* with anger, *vasati* "dwells" for "lives" (twice), and an English-shaped causative.
- Causes are of three kinds: the small English parser misreads the sentence ("cooks", "wept", "leaves"), the word is missing, or the pattern is not handled. Adding patterns fixes only the third.
- For "help me express this", notes 10 and the main report favour restricted input or a language model that proposes a role table which rules then check. `ir.py` fits that plan; this file does not.
- The options for *-tavat* past and polite *bhavat* worked in 7 of 8 sentences tried. "You (all) read the book" failed. The defaults (*laṅ*, *tvam*) are the opposite of the simple standard the main report leans towards.

### `varna.py`, `lipi.py`, `translit.py`

- `varna.weights`: 16 of 16 (nine metre definition lines from notes 08, four quarters of Gītā 1.1, three short words). `DIRGHA` contains `X` but `LENGTHEN` does not, which causes the crash above.
- `lipi`: every Sanskrit word in a set of 741 italic words from notes 02–05 survived IAST → SLP1 → IAST and the trip through Devanagari (12 failures, all English words). Not handled: a zero-width space, the typed bar `|` as a daṇḍa, Harvard-Kyoto and ITRANS input. Detection should ask, or test several readings against the word data.
- `translit`: results such as *siṭa, rama, kriśna, ḍelhi*, with wrong gender for women's names not on its short list. Names already in the word lists bypass it.

### `tests/`

65 tests, all passing, all on word forms. Nothing tests sandhi, numbers, scripts, `ir`, `backend` or `frontend_en`. The paradigm tables in notes 03 and 04 can be turned into tests directly.

## Can Vidyut's word data (the Kosha) supply the analysis?

Partly. It is already in `data/vidyut/kosha` and loads in about 0.3 s, but the engine uses it only to list roots.

| Question | Result |
|---|---|
| Does it know the correct noun and pronoun forms of notes 03? | 3227 of 3412 |
| Model verb forms of notes 04? | 371 of 371 |
| Irregular verb forms? | 233 of 236 (missing *ajāgaḥ* twice, *abibhaḥ*) |
| Of the 356 noun forms this engine gets wrong, how many does it accept as some word? | 321 |

- It lacks **śriyau, dhiyau, imāni, pumān**, so "not in the Kosha" cannot mean "wrong". The gaps are close to the generator's own, because both come from Vidyut.
- It accepts nearly any plausible string as a form of something, so "in the Kosha" cannot mean "right". The lemma, case and sentence must also fit.
- Use it to propose analyses, with the repaired tables from notes 03 as the authority.

## Suggested order of work, if the decision is to build on this code

1. Repair stems, homonyms and voice, and return all permitted forms; lock them with tests taken from notes 03 and 04.
2. Fix `lipi.detect` and the sandhi exceptions.
3. Build the reading direction: splitter, Kosha lookup plus the repaired tables.
4. Move agreement and case rules out of `backend.py`, add the case frames of notes 06 §4, and attach a rule and an explanation to each check.
5. Leave English input until the checker works.

This is my inference from the results, not something the notes prescribe.

## Appendix A: every noun and pronoun cell that does not match

Format: case.number, form(s) in notes 03 → form from `decline`. 356 cells, 46 stems.

- **akṣi n.** (1): G.pl akṣṇām → akṣīṇām
- **arvan m.** (22): N.du arvantau → arvāṇau; N.pl arvantaḥ → arvāṇaḥ; A.sg arvantam → arvāṇam; A.du arvantau → arvāṇau; A.pl arvataḥ → arvaṇaḥ; I.sg arvatā → arvaṇā; I.du arvadbhyām → arvabhyām; I.pl arvadbhiḥ → arvabhiḥ; D.sg arvate → arvaṇe; D.du arvadbhyām → arvabhyām; D.pl arvadbhyaḥ → arvabhyaḥ; Ab.sg arvataḥ → arvaṇaḥ; Ab.du arvadbhyām → arvabhyām; Ab.pl arvadbhyaḥ → arvabhyaḥ; G.sg arvataḥ → arvaṇaḥ; G.du arvatoḥ → arvaṇoḥ; G.pl arvatām → arvaṇām; L.sg arvati → arvaṇi; L.du arvatoḥ → arvaṇoḥ; L.pl arvatsu → arvasu; V.du arvantau → arvāṇau; V.pl arvantaḥ → arvāṇaḥ
- **aryaman m.** (6): N.du aryamaṇau → aryamāṇau; N.pl aryamaṇaḥ → aryamāṇaḥ; A.sg aryamaṇam → aryamāṇam; A.du aryamaṇau → aryamāṇau; V.du aryamaṇau → aryamāṇau; V.pl aryamaṇaḥ → aryamāṇaḥ
- **asthi n.** (1): G.pl asthnām → asthīnām
- **bhavat m.** (1): N.sg bhavan → bhavān
- **bhū f.** (15): N.du bhuvau → bhvau; N.pl bhuvaḥ → bhvaḥ; A.sg bhuvam → bhūm; A.du bhuvau → bhvau; A.pl bhuvaḥ → bhūḥ; I.sg bhuvā → bhvā; D.sg bhuve/bhuvai → bhvai; Ab.sg bhuvaḥ/bhuvāḥ → bhvāḥ; G.sg bhuvaḥ/bhuvāḥ → bhvāḥ; G.du bhuvoḥ → bhvoḥ; L.sg bhuvi/bhuvām → bhvām; L.du bhuvoḥ → bhvoḥ; V.sg bhūḥ → bhu; V.du bhuvau → bhvau; V.pl bhuvaḥ → bhvaḥ
- **dadhi n.** (1): G.pl dadhnām → dadhīnām
- **dhī f.** (15): N.du dhiyau → dhyau; N.pl dhiyaḥ → dhyaḥ; A.sg dhiyam → dhīm; A.du dhiyau → dhyau; A.pl dhiyaḥ → dhīḥ; I.sg dhiyā → dhyā; D.sg dhiye/dhiyai → dhyai; Ab.sg dhiyaḥ/dhiyāḥ → dhyāḥ; G.sg dhiyaḥ/dhiyāḥ → dhyāḥ; G.du dhiyoḥ → dhyoḥ; L.sg dhiyi/dhiyām → dhyām; L.du dhiyoḥ → dhyoḥ; V.sg dhīḥ → dhi; V.du dhiyau → dhyau; V.pl dhiyaḥ → dhyaḥ
- **doṣ m.** (9): N.sg doḥ → doṭ; I.du dorbhyām/doṣabhyām → doḍbhyām; I.pl dorbhiḥ/doṣabhiḥ → doḍbhiḥ; D.du dorbhyām/doṣabhyām → doḍbhyām; D.pl dorbhyaḥ/doṣabhyaḥ → doḍbhyaḥ; Ab.du dorbhyām/doṣabhyām → doḍbhyām; Ab.pl dorbhyaḥ/doṣabhyaḥ → doḍbhyaḥ; L.pl doḥṣu/doṣasu/doṣṣu → doṭtsu; V.sg doḥ → doṭ
- **druh m.** (4): N.sg dhruk/dhruṭ → druṭ; I.du dhruḍbhyām/dhrugbhyām → druḍbhyām; I.pl dhruḍbhiḥ/dhrugbhiḥ → druḍbhiḥ; L.pl dhruṭsu/dhrukṣu → druṭtsu
- **duh m.** (4): N.sg dhuk → duṭ; I.du dhugbhyām → duḍbhyām; I.pl dhugbhiḥ → duḍbhiḥ; L.pl dhukṣu → duṭtsu
- **dṛś f.** (4): N.sg dṛk → dṛṭ; I.du dṛgbhyām → dṛḍbhyām; I.pl dṛgbhiḥ → dṛḍbhiḥ; L.pl dṛkṣu → dṛṭtsu
- **gir f.** (4): N.sg gīḥ → giḥ; I.du gīrbhyām → girbhyām; I.pl gīrbhiḥ → girbhiḥ; L.pl gīrṣu → girṣu
- **idam n.** (2): N.pl imāni → idāni; A.pl imāni/enāni → idāni
- **jarā f.** (2): G.pl jarāṇām/jarasām → jaroṇām; L.sg jarāyām/jarasi → jarasām
- **khalapū m.** (8): A.sg khalapvam → khalapūm; A.pl khalapvaḥ → khalapūn; D.sg khalapve → khalapvai; Ab.sg khalapvaḥ → khalapvāḥ; G.sg khalapvaḥ → khalapvāḥ; G.pl khalapvām → khalapūnām; L.sg khalapvi → khalapvām; V.sg khalapūḥ → khalapu
- **lih m.** (1): L.pl liṭsu → liṭtsu
- **pacat n.** (3): N.du pacantī → pacatī; A.du pacantī → pacatī; V.du pacantī → pacatī
- **parivrāj m.** (4): N.sg parivrāṭ → parivrāk; I.du parivrāḍbhyām → parivrāgbhyām; I.pl parivrāḍbhiḥ → parivrāgbhiḥ; L.pl parivrāṭsu → parivrākṣu
- **pradhī m.** (10): A.sg pradhyam → pradhīm; A.pl pradhyaḥ → pradhīn; A.sg pradhyam → pradhīm; A.pl pradhyaḥ → pradhīn; D.sg pradhye → pradhyai; Ab.sg pradhyaḥ → pradhyāḥ; G.sg pradhyaḥ → pradhyāḥ; G.pl pradhyām → pradhīnām; L.sg pradhyi → pradhyām; V.sg pradhīḥ → pradhi
- **pratyac m.** (17): N.sg pratyaṅ → pratyak; N.du pratyañcau → pratyacau; N.pl pratyañcaḥ → pratyacaḥ; A.sg pratyañcam → pratyacam; A.du pratyañcau → pratyacau; A.pl pratīcaḥ → pratyacaḥ; I.sg pratīcā → pratyacā; D.sg pratīce → pratyace; Ab.sg pratīcaḥ → pratyacaḥ; G.sg pratīcaḥ → pratyacaḥ; G.du pratīcoḥ → pratyacoḥ; G.pl pratīcām → pratyacām; L.sg pratīci → pratyaci; L.du pratīcoḥ → pratyacoḥ; V.sg pratyaṅ → pratyak; V.du pratyañcau → pratyacau; V.pl pratyañcaḥ → pratyacaḥ
- **prāc m.** (8): N.sg prāṅ → prāk; N.du prāñcau → prācau; N.pl prāñcaḥ → prācaḥ; A.sg prāñcam → prācam; A.du prāñcau → prācau; V.sg prāṅ → prāk; V.du prāñcau → prācau; V.pl prāñcaḥ → prācaḥ
- **punarbhū f.** (2): A.sg punarbhvam → punarbhūm; A.pl punarbhvaḥ → punarbhūḥ
- **pur f.** (4): N.sg pūḥ → puḥ; I.du pūrbhyām → purbhyām; I.pl pūrbhiḥ → purbhiḥ; L.pl pūrṣu → purṣu
- **sajuṣ f.** (4): N.sg sajūḥ → sajuḥ; I.du sajūrbhyām → sajurbhyām; I.pl sajūrbhiḥ → sajurbhiḥ; L.pl sajūḥṣu/sajūṣṣu → sajuṣṣu
- **sakthi n.** (1): G.pl sakthnām → sakthīnām
- **samrāj m.** (4): N.sg samrāṭ → samrāk; I.du samrāḍbhyām → samrāgbhyām; I.pl samrāḍbhiḥ → samrāgbhiḥ; L.pl samrāṭsu → samrākṣu
- **senānī m.** (7): A.sg senānyam → senānīm; A.pl senānyaḥ → senānīn; D.sg senānye → senānyai; Ab.sg senānyaḥ → senānyāḥ; G.sg senānyaḥ → senānyāḥ; G.pl senānyām → senānīnām; V.sg senānīḥ → senāni
- **sudhī m.** (16): N.du sudhiyau → sudhyau; N.pl sudhiyaḥ → sudhyaḥ; A.sg sudhiyam → sudhīm; A.du sudhiyau → sudhyau; A.pl sudhiyaḥ → sudhīn; I.sg sudhiyā → sudhyā; D.sg sudhiye → sudhyai; Ab.sg sudhiyaḥ → sudhyāḥ; G.sg sudhiyaḥ → sudhyāḥ; G.du sudhiyoḥ → sudhyoḥ; G.pl sudhiyām → sudhīnām; L.sg sudhiyi → sudhyām; L.du sudhiyoḥ → sudhyoḥ; V.sg sudhīḥ → sudhi; V.du sudhiyau → sudhyau; V.pl sudhiyaḥ → sudhyaḥ
- **svayambhū m.** (16): N.du svayambhuvau → svayambhvau; N.pl svayambhuvaḥ → svayambhvaḥ; A.sg svayambhuvam → svayambhūm; A.du svayambhuvau → svayambhvau; A.pl svayambhuvaḥ → svayambhūn; I.sg svayambhuvā → svayambhvā; D.sg svayambhuve → svayambhvai; Ab.sg svayambhuvaḥ → svayambhvāḥ; G.sg svayambhuvaḥ → svayambhvāḥ; G.du svayambhuvoḥ → svayambhvoḥ; G.pl svayambhuvām → svayambhūnām; L.sg svayambhuvi → svayambhvām; L.du svayambhuvoḥ → svayambhvoḥ; V.sg svayambhūḥ → svayambhu; V.du svayambhuvau → svayambhvau; V.pl svayambhuvaḥ → svayambhvaḥ
- **sīman f.** (24): N.sg sīmā → sā; N.du sīmānau → se; N.pl sīmānaḥ → sāḥ; A.sg sīmānam → sām; A.du sīmānau → se; A.pl sīmnaḥ → sāḥ; I.sg sīmnā → sayā; I.du sīmabhyām → sābhyām; I.pl sīmabhiḥ → sābhiḥ; D.sg sīmne → sāyai; D.du sīmabhyām → sābhyām; D.pl sīmabhyaḥ → sābhyaḥ; Ab.sg sīmnaḥ → sāyāḥ; Ab.du sīmabhyām → sābhyām; Ab.pl sīmabhyaḥ → sābhyaḥ; G.sg sīmnaḥ → sāyāḥ; G.du sīmnoḥ → sayoḥ; G.pl sīmnām → sām; L.sg sīmni/sīmani → sāye; L.du sīmnoḥ → sayoḥ; L.pl sīmasu → sāsu; V.sg sīman → se; V.du sīmānau → se; V.pl sīmānaḥ → sāḥ
- **tiryac m.** (17): N.sg tiryaṅ → tiryak; N.du tiryañcau → tiryacau; N.pl tiryañcaḥ → tiryacaḥ; A.sg tiryañcam → tiryacam; A.du tiryañcau → tiryacau; A.pl tiraścaḥ → tiryacaḥ; I.sg tiraścā → tiryacā; D.sg tiraśce → tiryace; Ab.sg tiraścaḥ → tiryacaḥ; G.sg tiraścaḥ → tiryacaḥ; G.du tiraścoḥ → tiryacoḥ; G.pl tiraścām → tiryacām; L.sg tiraści → tiryaci; L.du tiraścoḥ → tiryacoḥ; V.sg tiryaṅ → tiryak; V.du tiryañcau → tiryacau; V.pl tiryañcaḥ → tiryacaḥ
- **tiryac n.** (11): N.du tiraścī → tiryacī; A.du tiraścī → tiryacī; I.sg tiraścā → tiryacā; D.sg tiraśce → tiryace; Ab.sg tiraścaḥ → tiryacaḥ; G.sg tiraścaḥ → tiryacaḥ; G.du tiraścoḥ → tiryacoḥ; G.pl tiraścām → tiryacām; L.sg tiraści → tiryaci; L.du tiraścoḥ → tiryacoḥ; V.du tiraścī → tiryacī
- **tviṣ f.** (1): L.pl tviṭsu → tviṭtsu
- **tādṛś m.** (4): N.sg tādṛk → tādṛṭ; I.du tādṛgbhyām → tādṛḍbhyām; I.pl tādṛgbhiḥ → tādṛḍbhiḥ; L.pl tādṛkṣu → tādṛṭtsu
- **udac m.** (17): N.sg udaṅ → udak; N.du udañcau → udacau; N.pl udañcaḥ → udacaḥ; A.sg udañcam → udacam; A.du udañcau → udacau; A.pl udīcaḥ → udacaḥ; I.sg udīcā → udacā; D.sg udīce → udace; Ab.sg udīcaḥ → udacaḥ; G.sg udīcaḥ → udacaḥ; G.du udīcoḥ → udacoḥ; G.pl udīcām → udacām; L.sg udīci → udaci; L.du udīcoḥ → udacoḥ; V.sg udaṅ → udak; V.du udañcau → udacau; V.pl udañcaḥ → udacaḥ
- **upānah f.** (4): N.sg upānat → upānaṭ; I.du upānadbhyām → upānaḍbhyām; I.pl upānadbhiḥ → upānaḍbhiḥ; L.pl upānatsu → upānaṭtsu
- **varṣābhū m.** (6): D.sg varṣābhve → varṣābhvai; Ab.sg varṣābhvaḥ → varṣābhvāḥ; G.sg varṣābhvaḥ → varṣābhvāḥ; G.pl varṣābhvām → varṣābhūṇām; L.sg varṣābhvi → varṣābhvām; V.sg varṣābhūḥ → varṣābhu
- **vidvas n.** (21): N.sg vidvat → vidvaḥ; N.du viduṣī → vidvasī; A.sg vidvat → vidvaḥ; A.du viduṣī → vidvasī; I.sg viduṣā → vidvasā; I.du vidvadbhyām → vidvobhyām; I.pl vidvadbhiḥ → vidvobhiḥ; D.sg viduṣe → vidvase; D.du vidvadbhyām → vidvobhyām; D.pl vidvadbhyaḥ → vidvobhyaḥ; Ab.sg viduṣaḥ → vidvasaḥ; Ab.du vidvadbhyām → vidvobhyām; Ab.pl vidvadbhyaḥ → vidvobhyaḥ; G.sg viduṣaḥ → vidvasaḥ; G.du viduṣoḥ → vidvasoḥ; G.pl viduṣām → vidvasām; L.sg viduṣi → vidvasi; L.du viduṣoḥ → vidvasoḥ; L.pl vidvatsu → vidvassu; V.sg vidvat → vidvaḥ; V.du viduṣī → vidvasī
- **viś m.** (1): L.pl viṭsu → viṭtsu
- **viśvapā m.** (7): A.pl viśvapaḥ → viśvapān; D.sg viśvape → viśvapai; Ab.sg viśvapaḥ → viśvapāḥ; G.sg viśvapaḥ → viśvapāḥ; G.du viśvapoḥ → viśvapauḥ; L.sg viśvapi → viśvape; L.du viśvapoḥ → viśvapauḥ
- **vṛtrahan m.** (14): N.du vṛtrahaṇau → vṛtrahāṇau; N.pl vṛtrahaṇaḥ → vṛtrahāṇaḥ; A.sg vṛtrahaṇam → vṛtrahāṇam; A.du vṛtrahaṇau → vṛtrahāṇau; A.pl vṛtraghnaḥ → vṛtrahṇaḥ; I.sg vṛtraghnā → vṛtrahṇā; D.sg vṛtraghne → vṛtrahṇe; Ab.sg vṛtraghnaḥ → vṛtrahṇaḥ; G.sg vṛtraghnaḥ → vṛtrahṇaḥ; G.du vṛtraghnoḥ → vṛtrahṇoḥ; G.pl vṛtraghnām → vṛtrahṇām; L.du vṛtraghnoḥ → vṛtrahṇoḥ; V.du vṛtrahaṇau → vṛtrahāṇau; V.pl vṛtrahaṇaḥ → vṛtrahāṇaḥ
- **yayī m.** (6): D.sg yayye → yayyai; Ab.sg yayyaḥ → yayyāḥ; G.sg yayyaḥ → yayyāḥ; G.pl yayyām → yayīnām; L.sg yayī → yayyām; V.sg yayīḥ → yayi
- **āśiṣ f.** (4): N.sg āśīḥ → āśiḥ; I.du āśīrbhyām → āśirbhyām; I.pl āśīrbhiḥ → āśirbhiḥ; L.pl āśīḥṣu/āśīṣṣu → āśiṣṣu
- **śreyas m.** (8): N.sg śreyān → śreyāḥ; N.du śreyāṃsau → śreyasau; N.pl śreyāṃsaḥ → śreyasaḥ; A.sg śreyāṃsam → śreyasam; A.du śreyāṃsau → śreyasau; V.sg śreyan → śreyaḥ; V.du śreyāṃsau → śreyasau; V.pl śreyāṃsaḥ → śreyasaḥ
- **śrī f.** (15): N.du śriyau → śryau; N.pl śriyaḥ → śryaḥ; A.sg śriyam → śrīm; A.du śriyau → śryau; A.pl śriyaḥ → śrīḥ; I.sg śriyā → śryā; D.sg śriye/śriyai → śryai; Ab.sg śriyaḥ/śriyāḥ → śryāḥ; G.sg śriyaḥ/śriyāḥ → śryāḥ; G.du śriyoḥ → śryoḥ; L.sg śriyi/śriyām → śryām; L.du śriyoḥ → śryoḥ; V.sg śrīḥ → śri; V.du śriyau → śryau; V.pl śriyaḥ → śryaḥ

## Appendix B: every English sentence tried

"Reported" means the module gave an error message; "silent" means it did not. *sva-*: the notes give *sva* for "one's own"; the output uses *mama, tava, tasya*.

**Set 1: 45 simple sentences**

| # | English | Output before joining | Verdict |
|---|---|---|---|
| 1 | Rama goes to the forest. | rāmaḥ vanam gacchati | good |
| 2 | The boy reads a book. | bālakaḥ pustakam paṭhati | good |
| 3 | I am a student. | aham chātraḥ asmi | good |
| 4 | She is beautiful. | sā sundarī asti | good |
| 5 | You are my friend. | tvam mama mitram asi | good |
| 6 | The king gave a cow to the teacher. | rājā ācāryāya gām adadāt | good |
| 7 | Sita cooks rice. | pācakaudanaḥ | wrong, reported: parse failed: “cooks” read as a noun |
| 8 | The two boys went home. | dvau bālakau gṛham agacchatām | good |
| 9 | I want to drink water. | aham jalam pātum icchāmi | good |
| 10 | We are going to the river. | vayam nadīm gacchāmaḥ | good |
| 11 | He came from the village. | saḥ grāmāt āgacchat | good |
| 12 | The girl is writing a letter with a pen. | bālikā lekhanyā patram likhati | good |
| 13 | Rama and Sita live in the forest. | rāmaḥ sītā ca vane vasataḥ | good |
| 14 | I have two sons. | dvau putrau mama staḥ | acceptable |
| 15 | There is a lion in the forest. | vane sthitaḥ siṃhaḥ asti | acceptable: redundant *sthitaḥ*; usual is *asti vane siṃhaḥ* |
| 16 | Do not go there. | tatra mā gaccha | acceptable: *mā* + imperative is disputed; *mā gamaḥ* is the classical form |
| 17 | Where are you going? | tvam kutra gacchasi | good |
| 18 | Who is that man? | saḥ naraḥ kaḥ asti | acceptable |
| 19 | What are you doing? | tvam kim karoṣi | good |
| 20 | The book was read by the boy. | bālakena pustakam paṭhitam | good |
| 21 | I will go tomorrow. | śvaḥ aham gamiṣyāmi | good |
| 22 | Please give me water. | kṛpayā mahyam jalam dehi | good |
| 23 | He is afraid of the lion. | saḥ siṃhasya saḥ asti | wrong, reported: “afraid” unknown, junk *saḥ*; needs *siṃhād bibheti* |
| 24 | I like mangoes. | āmrāṇi mahyam rocante | good |
| 25 | The teacher is angry with the student. | ācāryaḥ chātreṇa saha kruddhaḥ asti | wrong, **silent**: says “angry together with the student”; needs dative (1.4.37) |
| 26 | Having eaten, he went home. | saḥ khāditvā gṛham agacchat | good |
| 27 | If it rains, I will not go. | yadi devaḥ varṣati tarhi aham na gamiṣyāmi | good |
| 28 | The man who came yesterday is my father. | hyaḥ yaḥ naraḥ āgacchat saḥ mama pitā asti | good |
| 29 | Every day I read the Gita. | pratidinam aham gītām apaṭham | acceptable: English is ambiguous; the parser chose the past |
| 30 | Truth is better than falsehood. | satyam phalsehūḍ śobhanataram asti | wrong, reported: two faults: unknown word and case lost |
| 31 | He can speak Sanskrit. | saḥ saṃskṛtam vaditum śaknoti | good |
| 32 | You must do your duty. | tvam tava kartavyam avaśyam kuryāḥ | acceptable: gerundive is the usual shape; *sva-* for “your own” |
| 33 | My mother is cooking food in the kitchen. | mama mātā pākaśālāyām annam pacati | good |
| 34 | The students asked the teacher a question. | chātrāḥ ācāryam praśnam apṛcchan | good |
| 35 | He walks with his friend. | saḥ tasya mitreṇa saha calati | acceptable: *tasya* reads as someone else’s; *svamitreṇa* |
| 36 | Without water nobody lives. | ko'pi jalena vinā na vasati | wrong, **silent**: *vasati* = “dwells”; needs *jīvati* |
| 37 | The child was sleeping when I came. | yadā aham āgaccham tadā śiśuḥ asvapat | good |
| 38 | Twenty boys are playing in the garden. | viṃśatiḥ bālakāḥ udyāne krīḍanti | good |
| 39 | Knowledge gives humility. | jñānam humiliṭ dadāti | wrong, reported: unknown noun kept as nonsense |
| 40 | I am not hungry. | aham kṣudhitaḥ na asmi | good |
| 41 | May he live a hundred years. | saḥ śatam varṣāṇi vaset | wrong, **silent**: *vaset* = “may he dwell”; needs *jīvet* / *jīvyāt* |
| 42 | Time does not wait for anyone. | kālaḥ kaṃcit na pratīkṣate | good |
| 43 | What should I do? | aham kim kuryām | good |
| 44 | The trees have green leaves. | haritāni līv vṛkṣāṇām santi | wrong, reported: “leaves” read as “leave” |
| 45 | I think that he is right. | aham cintayāmi yat saḥ samīcīnaḥ asti | acceptable: *yat* without *iti* |

**Set 2: 35 sentences aimed at the rules in notes 06 and 07**

| # | English | Output before joining | Verdict |
|---|---|---|---|
| 1 | He protects the village from thieves. | saḥ corebhyaḥ grāmam rakṣati | good |
| 2 | The boy is afraid of the teacher. | bālakaḥ ācāryasya saḥ asti | wrong, reported: “afraid” unknown |
| 3 | He bowed to the teacher. | saḥ ācāryam anamat | good |
| 4 | Homage to Shiva. | śivāya sambaddham homaj | wrong, reported: *namaḥ* unknown; needs *śivāya namaḥ* |
| 5 | He told the story to the king. | saḥ rājñe kathām akathayat | good |
| 6 | The mother is angry at her son. | mātā tasyāḥ putre kruddhā asti | acceptable: locative is a recorded side form; dative is the rule |
| 7 | I trust my friend. | aham mama mitre viśvasimi | acceptable: *sva-* |
| 8 | You and I go home. | tvam aham ca gṛham gacchāvaḥ | good |
| 9 | The father and the daughter are happy. | pitā putrī ca prasannau staḥ | good |
| 10 | The work must be done by you. | tvayā kāryam avaśyam kriyeta | acceptable: gerundive is the usual shape |
| 11 | While the king was watching, the thief ran away. | yadā rājā apaśyat tadā coraḥ dūram adhāvat | acceptable: *yāvat … tāvat* or a locative absolute is closer to “while” |
| 12 | When the sun had set, the birds slept. | yadā sūryaḥ tadā khagāḥ asvapan | wrong, reported: verb missing |
| 13 | He is taller than his brother. | saḥ tasya bhrātuḥ unnatataraḥ asti | acceptable: *sva-* |
| 14 | Rama is the best of men. | rāmaḥ narāṇām śobhanāḥ asti | wrong, **silent**: superlative lost and predicate plural; needs *śreṣṭhaḥ* / *uttamaḥ* |
| 15 | Everyone wants happiness. | sarve sukham icchanti | good |
| 16 | I do not know what he said. | aham na jānāmi yat saḥ kim avadat | acceptable: *yat* + *kim* doubled |
| 17 | The river flows from the mountain. | nadī parvatāt vahati | good |
| 18 | Neither the king nor the queen came. | rājā rājñī vā āgacchat | wrong, **silent**: **meaning reversed**: “the king or the queen came” |
| 19 | Is he your brother? | kim saḥ tava bhrātā asti | good |
| 20 | They lived in the city for three years. | te trīṇi varṣāṇi nagare avasan | good |
| 21 | The girl whom I saw is his sister. | yām bālikām aham apaśyam sā tasya bhaginī asti | good |
| 22 | Let us go. | vayam gacchāma | good |
| 23 | He made the servant cook the food. | saḥ akarot yat sevakaḥ annam pacati | wrong, **silent**: word-for-word copy of English; needs the causative *sevakenānnam apācayat* |
| 24 | Do not be afraid. | saḥ mā edhi | wrong, reported: “afraid” unknown |
| 25 | The mind is restless. | manaḥ tat asti | wrong, reported: “restless” unknown |
| 26 | My heart is full of joy. | mama hṛdayam ānandasya pūrṇam asti | good |
| 27 | Children, listen to me. | śiśuṣu mām śṛṇu | wrong, **silent**: address turned into “among the children”; verb singular |
| 28 | Five girls sang two songs. | pañca bālikāḥ dve gīte agāyan | good |
| 29 | What is done cannot be undone. | na | wrong, reported: only *na* is left |
| 30 | Even the wise make mistakes. | prājñāḥ api doṣān kurvanti | good |
| 31 | He sat on the ground and wept. | saḥ bhūmyām vepṭ ca upāviśat | wrong, reported: “wept” read as a noun |
| 32 | Anger destroys wisdom. | krodhaḥ prajñām vināśayati | good |
| 33 | The house of my father is big. | mama pituḥ gṛham viśālam asti | good |
| 34 | I remember my mother. | aham mama mātaram smarāmi | acceptable: *sva-* |
| 35 | These flowers are for you. | etāni puṣpāṇi tubhyam santi | acceptable |

## Reproducing

Scripts, written for this check and not kept: `nom.py` + `nom_cmp.py` nouns; `sandhi_grid.py`, `sandhi_ex.py`, `sandhi_ex2.py` sandhi; `nums.py` numbers; `verb.py`, `verb2.py` verbs; `part.py` participles; `back.py` clauses and compounds; `sents.py`, `sents2.py` English; `small.py` scripts, metre, prefixes; `kosha2.py`, `last2.py` word data.
