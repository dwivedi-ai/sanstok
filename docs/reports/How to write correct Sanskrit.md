# Rules inflect Sanskrit; people choose its words

To write correct Sanskrit you need a dictionary entry for every word, its gender or verb pattern above all, plus a large but finite set of rules that turn those entries into endings, joined sounds and word order. **The rules can be computed almost completely; choosing the right word, sense and sentence shape cannot.** That splits your compiler in two: the half from a stated meaning to finished Sanskrit is well understood and partly available as open software, while the half from English to that stated meaning has no published solution. No output will be readable by everyone, because only 24,821 people reported Sanskrit as a mother tongue in 2011, so the realistic goal is simple Sanskrit with glosses and a translation beside it. The official "simple standard" is the better default for that goal: words written apart, four main tense-moods, *bhavat* for "you", short active sentences. For the tokenizer, joining sounds is nearly deterministic but undoing it is not, so the safest design keeps the original text intact and stores word splits as notes on it. Two things need your decision before anything is built: which readers you write for, and whether the product is commercial, because the classic English–Sanskrit dictionaries are most credibly licensed for non-commercial use only.

## How to use this report

The report runs from letters to sentences, then to modern usage, existing software and design. Read it once in order; afterwards use the table to find a topic. It gives the core of each topic and links to the research notes, which hold the full tables.

| To look up | Go to | Full tables in the notes |
|---|---|---|
| Letters, encoding, spelling choices, transliteration | "Writing it down" | [file 01](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md) |
| Sound changes (sandhi) | "Sounds and sandhi" | [file 02](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md) |
| Noun, adjective and pronoun forms | "Nouns, adjectives and pronouns" | [file 03](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md) |
| Verb forms and tenses | "Verbs" | [file 04](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md) |
| Participles, infinitives, compounds, suffixes | "Participles, compounds and derived words" | [file 05](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md) |
| Which case to use | "Case usage" | [file 06](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md) |
| Word order, clauses, negation, questions | "Sentence structure" | [file 07](../research_notes/How%20to%20write%20correct%20Sanskrit/07_sentence_syntax.md) |
| Numbers, dates, time, metre | "Numbers, dates and metre" | [file 08](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md) |
| New words, names, English patterns, common errors | "Modern usage" | [file 09](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md) |
| Tools, corpora, licences | "What already exists" | [file 10](../research_notes/How%20to%20write%20correct%20Sanskrit/10_computational_landscape.md) |

Sanskrit is shown in Devanagari, then in Latin letters with diacritics, then in English. Three-part numbers such as 6.1.101 are Pāṇini's rules and link to the rule. "The notes" are the ten research files behind this report. **Three kinds of statement are kept apart**: what a cited source says; what the notes, or I, infer or recommend, which is always marked as such; and what could not be verified, which is collected near the end. An asterisk before a form (*\*kālejasya*) means that it is wrong.

## Writing it down: one sign per sound, plus six house-style choices

The sources describe Sanskrit written in **Devanagari**, and this report prints it that way with **IAST** (the scholarly Latin alphabet with dots and bars) beside it. Each sound has one Devanagari letter and one Unicode code point in the block U+0900–U+097F. Three ideas are enough to read the script. A consonant letter alone carries a built-in short *a*: क is *ka*. A vowel sign replaces that *a*: कि is *ki*. A small stroke, the **virāma**, removes it: क् is *k* ([Max Müller §§14–15](https://archive.org/details/sanskritgrammarf00mluoft)). A vowel with no consonant before it uses a separate full letter: अ *a*, इ *i*.

### The letters, with an ASCII code for each

| Group | Devanagari | IAST | SLP1 (one ASCII character per sound) |
|---|---|---|---|
| Simple vowels | अ आ इ ई उ ऊ ऋ ॠ ऌ | a ā i ī u ū ṛ ṝ ḷ | a A i I u U f F x |
| Diphthongs (always long) | ए ऐ ओ औ | e ai o au | e E o O |
| Throat stops, nasal | क ख ग घ ङ | k kh g gh ṅ | k K g G N |
| Palate | च छ ज झ ञ | c ch j jh ñ | c C j J Y |
| Tongue curled back (retroflex) | ट ठ ड ढ ण | ṭ ṭh ḍ ḍh ṇ | w W q Q R |
| Teeth (dental) | त थ द ध न | t th d dh n | t T d D n |
| Lips | प फ ब भ म | p ph b bh m | p P b B m |
| Semivowels | य र ल व | y r l v | y r l v |
| Sibilants, h | श ष स ह | ś ṣ s h | S z s h |
| Anusvāra (nasal dot), visarga (final breath) | ं ः | ṃ ḥ | M H |
| Avagraha (mark of a dropped *a*) | ऽ | ' | ' |

Values are from the [Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf), the [comparison table of schemes](https://en.wikipedia.org/wiki/Devanagari_transliteration) and [Scharf and Hyman's SLP1 definition](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf). The five stop columns run unvoiced, unvoiced aspirate, voiced, voiced aspirate, nasal, and nearly every sound rule below refers to those columns. Nukta letters (क़ फ़), short ऎ ऒ and candra ऍ ऑ belong to other languages according to the [Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf). The full inventory, the Vedic signs and a whitelist of permitted code points are in [notes 01 §1](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#1-what-is-the-full-letter-inventory-for-sanskrit-with-code-points-and-which-devanagari-letters-are-not-used-in-sanskrit).

### Encoding: store the spoken order and let the font draw it

A cluster is stored as consonant + virāma + consonant in the order it is spoken: क्ष *kṣa* is क + ् + ष. The short-*i* sign is stored after the consonant even though it is drawn to the left, and a र that begins a cluster is drawn as a hook on top, as in अर्क *arka* ([Unicode Core Specification §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/)). Two consequences matter for software.

First, **Unicode normalisation does not repair the common mis-encodings**. अ + ा looks exactly like आ, and NFC leaves it alone. Unicode publishes the full list of such pairs as [DoNotEmit.txt](https://www.unicode.org/Public/UCD/latest/ucd/DoNotEmit.txt), and an input cleaner needs it as a separate table ([notes 01 §2](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#2-how-are-conjuncts-encoded-and-shaped-what-does-an-extended-grapheme-cluster-cover-and-what-encoding-errors-occur)).

Second, "one user-visible character" is close to a written syllable but not equal to it. Since Unicode 15.1 a default grapheme cluster no longer breaks after a virāma that joins two Devanagari consonants ([UAX #29](https://www.unicode.org/reports/tr29/)). It still splits off a word-final consonant (त · त्त्व · म्, where the written syllables are त · त्त्वम्), and libraries built on older data break after every virāma. The written syllable, the **akṣara**, is a consonant cluster plus one vowel plus any ं or ः ([Whitney §8](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I#8)). One regular expression over code points finds it. The notes give that pattern, tested on 16 strings only ([notes 01 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#8-what-is-an-akshara-and-how-is-text-segmented-into-aksharas)).

### Six choices where correct writers differ

These are the points where two spellings are both defensible, so a generator must pick one and a reader must accept both. The "write" column is the notes' recommendation, not a rule laid down by a single authority.

| Choice | Write | Also accept on input | Basis |
|---|---|---|---|
| Nasal before a stop **inside** a word | the class nasal, i.e. the nasal of that stop's own row: अङ्कित *aṅkita* "marked" | अंकित | [8.4.58](https://ashtadhyayi.com/sutraani/8/4/58) makes it compulsory; Macdonell calls the dot here incorrect ([§10](https://archive.org/details/in.ernet.dli.2015.367471)), though Nirnaya Sagar prints use it ([Witzel 1996](https://list.indology.info/pipermail/indology/1996-February/004154.html)) |
| Final *m* **between** words | ं before a consonant, म् before a vowel or at a stop: तं कथम् *taṃ katham*, किमत्र *kimatra*, अहम् *aham* | तङ्कथम्; अहं at a stop | [8.3.23](https://ashtadhyayi.com/sutraani/8/3/23), optional [8.4.59](https://ashtadhyayi.com/sutraani/8/4/59). Max Müller prefers the dot because it does not hide which word was meant ([§77](https://archive.org/details/sanskritgrammarf00mluoft)) |
| Visarga before श ष स | keep it: रामः शेते *rāmaḥ śete* "Rāma lies down" | रामश्शेते | [8.3.36](https://ashtadhyayi.com/sutraani/8/3/36) allows both; [Whitney §172](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#172) calls visarga prevalent |
| Doubling | no doubling after र: अर्कः *arkaḥ* "sun". Keep double letters that belong to the word: तत्त्व *tattva* (from *tat* + *tva*) | अर्क्कः; तत्व | [8.4.46](https://ashtadhyayi.com/sutraani/8/4/46) is only an option; [Whitney §228](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#228), [Whitney §232](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#232) |
| Dropped *a* | one avagraha, no space: सोऽब्रवीत् *so'bravīt* "he said" | a space before ऽ; ऽऽ | [6.1.109](https://ashtadhyayi.com/sutraani/6/1/109); [Whitney §16](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I#16) |
| Spaces, once words have been joined by sound rules | a space only after a vowel, ं or ः; otherwise join: अहं रुद्रेभिर्वसुभिश्चराम्यहम् | a virāma and space after a final consonant; no spaces at all | common print since about 1800 ([Wikner p. 83](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf); [Shreevatsa R. 2019](https://groups.google.com/g/samskrita/c/S4cb2Sn4yO4)) |

The last row deserves a warning for anyone writing a tokenizer: **a string between two spaces is not a word**. That line has two chunks and five words: अहम्, रुद्रेभिः, वसुभिः, चरामि, अहम्. Compounds are always written solid. Text that skips sound-joining between words, as the modern simple standard recommends, does not have this problem.

Punctuation is light. A single bar । (**danda**, U+0964) ends a sentence or half-verse, and ॥ (U+0965) ends a verse or paragraph ([Whitney §16](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I#16); [Macdonell §9](https://archive.org/details/in.ernet.dli.2015.367471)). Quotation is marked by the word इति *iti* after the quoted words, so quote marks are optional ([Wikner p. 75](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)). Commas and quote marks are modern additions that current texts use ([learnsanskrit.org](https://learnsanskrit.org/guide/devanagari/numerals-and-punctuation/)); the notes found no grammar that confirms the question mark, although published modern prose prints it. Devanagari digits ०–९ work positionally ([Whitney §17](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I#17)).

### Transliteration: work in SLP1, show IAST or Devanagari

**SLP1 and WX gave no collisions when every pair of 53 letters was tested**, while IAST, ISO 15919, Harvard-Kyoto, ITRANS and Velthuis all confuse *a* + *i* with *ai* and *a* + *u* with *au* (a computed check, [notes 01 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#7-what-are-the-exact-transliteration-mappings-which-are-lossless-and-why-does-computational-work-use-slp1)). The case is real: प्रउग *praüga* has *a* + *u*, प्रौढ *prauḍha* has *au* ([Scharf and Hyman pp. 43–44](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)). SLP1 also puts neighbouring sounds in neighbouring characters, which Devanagari does not, because of the built-in *a*. Three cautions: SLP1 is case-sensitive, its `.` means danda, and plain ASCII input such as "rama" does not reveal which scheme the user had in mind, so ask. The full eight-scheme table is in [notes 01 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#7-what-are-the-exact-transliteration-mappings-which-are-lossless-and-why-does-computational-work-use-slp1).

## Sounds and sandhi: joining is computable, and between words it is optional in prose

**Sandhi** is the set of sound changes that happen where two sounds meet. Everything about it can be stated over a small table of sound properties. Voiceless sounds are the first two stop columns (क ख, च छ, ट ठ, त थ, प फ), the sibilants श ष स and visarga; all other sounds, vowels included, are voiced ([Siddhānta-kaumudī on 8.2.1](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)). Two vowel grades recur everywhere. **Guṇa** is the first strengthening of a vowel and **vṛddhi** the second:

| Plain | a ā | i ī | u ū | ṛ ṝ | ḷ |
|---|---|---|---|---|---|
| guṇa ([1.1.2](https://ashtadhyayi.com/sutraani/1/1/2)) | a | e | o | ar | al |
| vṛddhi ([1.1.1](https://ashtadhyayi.com/sutraani/1/1/1)) | ā | ai | au | ār | (āl) |

Numbers such as 1.1.2 are **sūtras**, the numbered rules of Pāṇini's grammar, which later grammars and most software cite.

### Where joining is compulsory and where it is the writer's choice

A traditional verse, quoted in the Siddhānta-kaumudī and of unknown authorship, settles the matter: joining is obligatory inside a word, between a verb prefix and its root, and inside a compound; in a sentence it depends on the speaker's intention ([Siddhānta-kaumudī on 8.4.18](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt); authorship discussed at [Ambuda note 31](https://ambuda.org/proofing/the-sahityakantakoddhara/download/text)). The practical table is:

| Place | Joining | If you leave it out |
|---|---|---|
| Inside a word; prefix + verb; inside a compound | compulsory | grammatical error |
| Between words in prose | writer's choice | correct, provided each word stands in its **pause form** (the shape it has before a stop) |
| Inside a half-verse | expected | a recognised literary fault ([Daṇḍin 3.159](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_daNDin-kAvyAdarza-3.htm); [Vāmana 5.1.2](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_vAmana-kAvyAlaMkArasUtra.htm)) |
| After certain vowels, chiefly dual endings in ī ū e | **forbidden** ([6.1.125](https://ashtadhyayi.com/sutraani/6/1/125), [1.1.11](https://ashtadhyayi.com/sutraani/1/1/11)) | joining is the error |

How much freedom prose really gives is disputed, and it is the first of the two disagreements that shape this project. The Central Sanskrit University's official simple standard leaves words unjoined and cites this same verse ([CSU pp. 53, 58–64](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). Charudeva Shastri, the most demanding modern teacher in the notes, replies that prose authors such as Bāṇa always joined within a sentence except at pauses, vocatives and lists ([Anuvāda-kalā](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri)). The verse and the commentary tradition make unjoined prose **grammatical**; Charudeva's evidence shows it is **not classical style**. For wide readability the evidence favours leaving words unjoined, with everything inside each word joined correctly.

### Pause forms: the eight sounds a word may end in

Before a stop a word ends in a vowel or in one of **k ṭ t p ṅ n m ḥ** ([Macdonell §27](https://archive.org/details/sanskritgrammarf0000macd)). Every other final is reduced first. A final cluster keeps only its first consonant ([8.2.23](https://ashtadhyayi.com/sutraani/8/2/23)); final *c* and *j* mostly become *k* (वाक् *vāk* "speech", from *vāc*); *ś*, and *j* in some listed roots, become *ṭ*; aspirates and voiced stops become plain voiceless ones; and *s* or *r* becomes visarga (रामः *rāmaḥ* "Rāma", from *rāmas*; पुनः *punaḥ* "again", from *punar*). Pāṇini allows *vāg* beside *vāk* at a pause, but Whitney reports that manuscripts invariably write the voiceless one ([Whitney §141](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#141)). The ordered reduction steps are in [notes 02 §2](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#2-permitted-word-finals-in-pausa-and-reduction-of-the-rest). Which roots take *k* and which *ṭ* is a property of the root and has to be stored.

**Unjoined modern prose needs only this step between words**: write each word in its pause form. The rest of this section matters for compounds, prefixes, verse, joined prose, and for reading anyone else's text.

### Vowel meets vowel

| Left + right | Result | Example | Rule |
|---|---|---|---|
| same simple vowel, long or short | one long vowel | daitya + ari → दैत्यारि *daityāri* "enemy of the demons" | [6.1.101](https://ashtadhyayi.com/sutraani/6/1/101) |
| a/ā + i, u, ṛ | guṇa: e, o, ar | gaṅgā + udaka → गङ्गोदक *gaṅgodaka* "Ganges water"; mahā + ṛṣi → महर्षि *maharṣi* "great seer" | [6.1.87](https://ashtadhyayi.com/sutraani/6/1/87) |
| a/ā + e/ai, o/au | ai, au | kṛṣṇa + ekatva → कृष्णैकत्व *kṛṣṇaikatva* "oneness with Kṛṣṇa" | [6.1.88](https://ashtadhyayi.com/sutraani/6/1/88) |
| i, u, ṛ + a different vowel | y, v, r | iti + āha → इत्याह *ity āha* "thus he says" | [6.1.77](https://ashtadhyayi.com/sutraani/6/1/77) |
| word-final e, o + a | the *a* drops, avagraha marks it | te + api → तेऽपि *te 'pi* "they too" | [6.1.109](https://ashtadhyayi.com/sutraani/6/1/109) |
| e + any other vowel | *a*, with a gap that stays open | te + āgatāḥ → त आगताः *ta āgatāḥ* "they have come" | [6.1.78](https://ashtadhyayi.com/sutraani/6/1/78), [8.3.19](https://ashtadhyayi.com/sutraani/8/3/19) |
| ai + vowel | *ā*, with a gap | tasmai + adadāt → तस्मा अददात् *tasmā adadāt* "he gave to him" | [6.1.78](https://ashtadhyayi.com/sutraani/6/1/78), [8.3.19](https://ashtadhyayi.com/sutraani/8/3/19) |
| au + vowel | *āv* | tau + eva → तावेव *tāv eva* "just those two" | [6.1.78](https://ashtadhyayi.com/sutraani/6/1/78) |

**A gap left by a dropped sound is never closed again** ([Whitney §132](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#132)), so a program must not rescan its own output. Three facts block a wrong join and cannot be read off the letters: whether the word is dual, whether it is a one-vowel particle, and whether it is a verb prefix. *kavī* + *imau* "these two poets" must stay apart, while *nadī* + *iyam* "this river" becomes *nadīyam* ([notes 02 §3](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#3-external-vowel-sandhi-all-cases)).

### Visarga is really *s* or *r*

What is printed ḥ stands for an underlying *s* or *r* ([Whitney §68](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II#68)), and the result depends on which one it was, on the vowel before it and on the sound after it.

| Before | -as | -ās | -is, -us etc. | -ar (original *r*) |
|---|---|---|---|---|
| a | -o ' : शिवोऽर्च्यः *śivo 'rcyaḥ* "Śiva is to be worshipped" | -ā, gap | -ir, -ur | -ar |
| another vowel | -a, gap: क आस्ते *ka āste* "who sits?" | -ā, gap: देवा इह *devā iha* "the gods are here" | -ir: अग्निरत्र *agnir atra* "the fire is here" | -ar: प्रातरत्र *prātar atra* "in the morning, here" |
| voiced consonant | -o: शिवो वन्द्यः *śivo vandyaḥ* "Śiva is to be honoured" | -ā: देवा यान्ति *devā yānti* "the gods go" | -ir, -ur | -ar |
| r | -o | -ā | *s* drops, vowel lengthens: हरी रम्यः *harī ramyaḥ* "Hari is lovely" | -ā: पुना रमते *punā ramate* "again he delights" |
| c ch / ṭ ṭh / t th | -aś / -aṣ / -as: रामश्चिनोति *rāmaś cinoti* "Rāma gathers" | the same | the same | the same |
| k kh p ph ś ṣ s, or a pause | -aḥ: कः करोति *kaḥ karoti* "who does it?" | -āḥ | -iḥ, -uḥ | -aḥ |

Rules: [8.2.66](https://ashtadhyayi.com/sutraani/8/2/66), [6.1.113](https://ashtadhyayi.com/sutraani/6/1/113), [6.1.114](https://ashtadhyayi.com/sutraani/6/1/114), [8.3.14](https://ashtadhyayi.com/sutraani/8/3/14), [8.3.15](https://ashtadhyayi.com/sutraani/8/3/15), [8.3.17](https://ashtadhyayi.com/sutraani/8/3/17), [8.3.34](https://ashtadhyayi.com/sutraani/8/3/34); the grid agrees with [Macdonell §§43–47](https://archive.org/details/sanskritgrammarf0000macd). Words in original *r* (punar, prātar, antar, svar, vocatives such as pitar) must be flagged in the dictionary, or *punaḥ + api* comes out as the wrong *puno 'pi* instead of *punar api*. Two everyday pronouns are special: सः *saḥ* "he" and एषः *eṣaḥ* "this one" lose their ending before every consonant (स शम्भुः *sa śambhuḥ* "he is Śambhu") but give सोऽहम् *so 'ham* "I am he" before *a* ([6.1.132](https://ashtadhyayi.com/sutraani/6/1/132); [Macdonell §48](https://archive.org/details/sanskritgrammarf0000macd)). Certain compounds and prefixes keep *s* or *ṣ* before *k* and *p*, as in भास्कर *bhāskara* "sun" and निष्फल *niṣphala* "fruitless"; these are lists ([notes 02 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#4-visarga-sandhi-all-cases)).

### Consonant meets consonant

| Final | Change | Example | Rule |
|---|---|---|---|
| any stop | voiced before a voiced sound, voiceless before a voiceless one | vāk + īśa → वागीश *vāgīśa* "lord of speech"; tad + karoti → तत्करोति *tat karoti* "he does that" | [8.2.39](https://ashtadhyayi.com/sutraani/8/2/39), [8.4.55](https://ashtadhyayi.com/sutraani/8/4/55) |
| any stop + nasal | becomes the nasal of its row (optional in the rule, near-universal in practice) | etad + murāri → *etan murāri* | [8.4.45](https://ashtadhyayi.com/sutraani/8/4/45); [Whitney §161](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#161) |
| stop + h | voiced aspirate pair | vāk + hari → वाग्घरि *vāgghari* | [8.4.62](https://ashtadhyayi.com/sutraani/8/4/62) |
| t, d | copies a following c, j, ṭ, ḍ, l | sat + cit → सच्चित् *saccit* "being and consciousness"; tad + laya → तल्लय *tallaya* "absorption in that" | [8.4.40](https://ashtadhyayi.com/sutraani/8/4/40), [8.4.41](https://ashtadhyayi.com/sutraani/8/4/41), [8.4.60](https://ashtadhyayi.com/sutraani/8/4/60) |
| t + ś | c ch | tad + śiva → तच्छिव *tacchiva* | [8.4.63](https://ashtadhyayi.com/sutraani/8/4/63) |
| n + c ch, ṭ ṭh, t th | ṃ plus ś, ṣ, s | bhavān + cinoti → भवांश्चिनोति *bhavāṃś cinoti* "you gather" | [8.3.7](https://ashtadhyayi.com/sutraani/8/3/7) |
| n + ś | ñ ch | san + śambhuḥ → *sañ chambhuḥ* | [8.3.31](https://ashtadhyayi.com/sutraani/8/3/31) |
| ṅ, ṇ, n after a short vowel, before a vowel | doubled | san + acyuta → सन्नच्युतः *sann acyutaḥ* | [8.3.32](https://ashtadhyayi.com/sutraani/8/3/32) |
| m + any consonant | ṃ | harim + vande → हरिं वन्दे *hariṃ vande* "I praise Hari" | [8.3.23](https://ashtadhyayi.com/sutraani/8/3/23) |
| short vowel + ch | cch | śiva + chāyā → शिवच्छाया *śivacchāyā* "Śiva's shadow" | [6.1.73](https://ashtadhyayi.com/sutraani/6/1/73) |

The complete grids for every pair, with all permitted variants, are in [notes 02 §5](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#5-external-consonant-sandhi-all-cases).

### Inside words: two long-distance rules catch every beginner

**n → ṇ.** An *n* becomes *ṇ* if *r, ṣ, ṛ* or *ṝ* stands earlier in the same word and nothing between them is a palatal (except *y*), a retroflex, a dental, *l*, *ś* or *s* ([8.4.1](https://ashtadhyayi.com/sutraani/8/4/1), [8.4.2](https://ashtadhyayi.com/sutraani/8/4/2); [Whitney §189](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#189)). So रामेण *rāmeṇa* "by Rāma" but अर्जुनेन *arjunena* "by Arjuna", where *j* blocks it. A word-final *n* is exempt: रामान् *rāmān* "the Rāmas (object)" ([8.4.37](https://ashtadhyayi.com/sutraani/8/4/37)).

**s → ṣ.** An *s* belonging to an ending or suffix becomes *ṣ* directly after any vowel except *a, ā*, or after *k* or *r*: रामेषु *rāmeṣu* "among the Rāmas", वक्ष्यति *vakṣyati* "he will say" ([8.3.57](https://ashtadhyayi.com/sutraani/8/3/57), [8.3.59](https://ashtadhyayi.com/sutraani/8/3/59)).

Both rules are mechanical inside an inflected word. After verb prefixes and across the seam of a compound they depend on lists of roots and words ([notes 02 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#6-internal-sandhi), [notes 02 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#7-compound-internal-sandhi-compared-with-sentence-sandhi)). Root-final *c, j, ś, ch, h* before endings also follow the class of the root rather than its sound: *labh* + *ta* → लब्ध *labdha* "obtained", *duh* + *ta* → दुग्ध *dugdha* "milked", but *lih* + *ta* → लीढ *līḍha* "licked" ([8.2.40](https://ashtadhyayi.com/sutraani/8/2/40); [Whitney §160](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#160), [Whitney §222](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III#222)).

### The order that gives correct results

The notes derive a five-step procedure from Pāṇini's ordering principle, that the last three quarters of his grammar run once in numerical order and are invisible to earlier rules ([8.2.1](https://ashtadhyayi.com/sutraani/8/2/1)). Build each word completely by the internal rules; reduce its end while keeping *s* and *r* distinct; compute each junction from the two **original** words; apply the 6.1 rules before the 8.2–8.4 rules; write all junctions at once and never rescan. The one real exception is a single-vowel word, chiefly the prefix *ā*, which must join its own verb first ([notes 02 §9](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#9-order-of-rule-application)). The notes did not test this procedure against a corpus.

## Nouns, adjectives and pronouns: the endings are rules, the gender is a dictionary fact

A Sanskrit noun is stored as a **stem** and takes one of 21 endings: eight cases times three numbers, with the vocative reusing nominative forms ([4.1.2](https://ashtadhyayi.com/sutraani/4/1/2), [2.3.47](https://ashtadhyayi.com/sutraani/2/3/47)). The three numbers are singular, **dual** (exactly two) and plural. The three genders are masculine, feminine and neuter. Which endings apply depends on the stem's last sound and its gender, so *stem + gender* is the key every dictionary entry needs.

| Case | Short label | First approximation |
|---|---|---|
| Nominative | N | subject |
| Accusative | A | direct object; goal of motion |
| Instrumental | I | by, with; the doer in a passive sentence |
| Dative | D | for, to |
| Ablative | Ab | from; because of; than |
| Genitive | G | of; "have" |
| Locative | L | in, on, at; when |
| Vocative | V | addressing someone |

### Four patterns carry most simple prose

The official simple standard tells writers to prefer masculine and neuter stems in *-a* and feminines in *-ā* and *-ī* ([CSU pp. 29–30](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). These are those patterns. The neuter in *-a* differs from the masculine only in nominative and accusative: फलम् *phalam* "fruit", dual फले *phale*, plural फलानि *phalāni*.

| | देव *deva* "god" m., singular | dual | plural |
|---|---|---|---|
| N | देवः *devaḥ* | देवौ *devau* | देवाः *devāḥ* |
| A | देवम् *devam* | देवौ *devau* | देवान् *devān* |
| I | देवेन *devena* | देवाभ्याम् *devābhyām* | देवैः *devaiḥ* |
| D | देवाय *devāya* | देवाभ्याम् *devābhyām* | देवेभ्यः *devebhyaḥ* |
| Ab | देवात् *devāt* | देवाभ्याम् *devābhyām* | देवेभ्यः *devebhyaḥ* |
| G | देवस्य *devasya* | देवयोः *devayoḥ* | देवानाम् *devānām* |
| L | देवे *deve* | देवयोः *devayoḥ* | देवेषु *deveṣu* |
| V | देव *deva* | देवौ *devau* | देवाः *devāḥ* |

| | माला *mālā* "garland" f., singular | plural | नदी *nadī* "river" f., singular | plural |
|---|---|---|---|---|
| N | माला *mālā* | मालाः *mālāḥ* | नदी *nadī* | नद्यः *nadyaḥ* |
| A | मालाम् *mālām* | मालाः *mālāḥ* | नदीम् *nadīm* | नदीः *nadīḥ* |
| I | मालया *mālayā* | मालाभिः *mālābhiḥ* | नद्या *nadyā* | नदीभिः *nadībhiḥ* |
| D | मालायै *mālāyai* | मालाभ्यः *mālābhyaḥ* | नद्यै *nadyai* | नदीभ्यः *nadībhyaḥ* |
| Ab | मालायाः *mālāyāḥ* | मालाभ्यः *mālābhyaḥ* | नद्याः *nadyāḥ* | नदीभ्यः *nadībhyaḥ* |
| G | मालायाः *mālāyāḥ* | मालानाम् *mālānām* | नद्याः *nadyāḥ* | नदीनाम् *nadīnām* |
| L | मालायाम् *mālāyām* | मालासु *mālāsu* | नद्याम् *nadyām* | नदीषु *nadīṣu* |
| V | माले *māle* | मालाः *mālāḥ* | नदि *nadi* | नद्यः *nadyaḥ* |

These come from the [ashtadhyayi.com tables](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/shabda/data2.txt), and all 24 cells of each agree with the [University of Hyderabad generator](https://sanskrit.uohyd.ac.in/scl/). The remaining classes (*-i, -u, -ṛ, -an, -in, -mat/-vat, -at, -vas, -yas, -as*, stops and others) are printed in full in [notes 03 §2](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#2-what-are-the-full-paradigms-for-each-stem-class), over 100 tables in all. The changes each class makes to the basic endings are listed rule by rule in [notes 03 §1](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#1-what-are-the-basic-endings-for-three-genders-three-numbers-and-eight-cases-and-how-do-they-join-the-stem).

### Stems that change grade

Many consonant stems have up to three shapes. The **strong** shape stands in the nominative, vocative and accusative singular and dual and the nominative plural (masculine and feminine); the **middle** shape before endings in *bh-* and *s-*; the **weakest** before the other vowel endings, including the accusative plural ([Whitney §311](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IV#311)). So *rājan* "king" gives राजानम् *rājānam* (A sg.), राजभिः *rājabhiḥ* (I pl.) and राज्ञा *rājñā* (I sg.). A generator can store three shapes per stem and look up the grid. The grid and 25 worked stems are in [notes 03 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#4-which-endings-take-the-strong-middle-and-weakest-stem). About thirty common nouns are irregular in ways only a stored entry can handle, among them *sakhi* "friend", *pati* "husband", *pathin* "road" and *ahan* "day" ([notes 03 §3](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#3-how-do-the-irregular-nouns-decline)).

### Gender cannot be computed

**Gender belongs to the word and has to come from a dictionary.** A native treatise, the Liṅgānuśāsana, gives about 190 rules that predict most cases from the suffix. The most reliable: *-ti* and *-tā* are feminine, action nouns in *-a* masculine, action nouns in *-ana* and abstracts in *-tva* neuter ([rules 9, 17, 36, 119, 121](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/linganushasanam/data.txt)). Meaning misleads. मित्रम् *mitram* "friend" is neuter ([rule 90](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/linganushasanam/data.txt)), दाराः *dārāḥ* "wife" is masculine and always plural ([rule 106](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/linganushasanam/data.txt)), and देवता *devatā* "deity" is feminine ([rule 17](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/linganushasanam/data.txt)). The notes did not check the rules' hit rate against a dictionary. Lists of exceptions, plural-only words and compound genders are in [notes 03 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#6-how-is-gender-assigned).

Making a feminine from a masculine is semi-regular. Consonant and *-ṛ* stems add *-ī* ([4.1.5](https://ashtadhyayi.com/sutraani/4/1/5): *kartṛ* "doer" → कर्त्री *kartrī*). Stems in *-a* take *-ā* unless their suffix or a word list calls for *-ī* ([4.1.4](https://ashtadhyayi.com/sutraani/4/1/4), [4.1.15](https://ashtadhyayi.com/sutraani/4/1/15)). Whitney warns that for *-a* stems the choice is "in great part" usage, not rule ([Whitney §332](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_V#332)). Store feminines in the dictionary ([notes 03 §5](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#5-how-is-the-feminine-formed)).

### Adjectives, comparison, pronouns

An adjective takes the gender, number and case of its noun and needs no tables of its own. "More" is *-tara* and "most" is *-tama*, which attach to any adjective ([5.3.55](https://ashtadhyayi.com/sutraani/5/3/55), [5.3.57](https://ashtadhyayi.com/sutraani/5/3/57)); about twenty common words use a second pattern instead, such as श्रेयस् *śreyas* "better" and श्रेष्ठ *śreṣṭha* "best" ([notes 03 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#8-how-are-comparative-and-superlative-formed)). The thing compared with stands in the ablative ([Kale §887](https://archive.org/details/highersanskritgr00kaleuoft)).

Pronouns share one pattern with special endings. The forms a simple text needs most:

| | I / we | you, polite (m.) | he, that (m.) | she, that (f.) |
|---|---|---|---|---|
| N sg. | अहम् *aham* | भवान् *bhavān* | सः *saḥ* | सा *sā* |
| A sg. | माम् *mām* | भवन्तम् *bhavantam* | तम् *tam* | ताम् *tām* |
| I sg. | मया *mayā* | भवता *bhavatā* | तेन *tena* | तया *tayā* |
| D sg. | मह्यम् *mahyam* | भवते *bhavate* | तस्मै *tasmai* | तस्यै *tasyai* |
| Ab sg. | मत् *mat* | भवतः *bhavataḥ* | तस्मात् *tasmāt* | तस्याः *tasyāḥ* |
| G sg. | मम *mama* | भवतः *bhavataḥ* | तस्य *tasya* | तस्याः *tasyāḥ* |
| L sg. | मयि *mayi* | भवति *bhavati* | तस्मिन् *tasmin* | तस्याम् *tasyām* |
| N pl. | वयम् *vayam* | भवन्तः *bhavantaḥ* | ते *te* | ताः *tāḥ* |
| G pl. | अस्माकम् *asmākam* | भवताम् *bhavatām* | तेषाम् *teṣām* | तासाम् *tāsām* |

The feminine of the polite "you" is भवती *bhavatī*, declined like *nadī*. **भवत् takes a third-person verb**: भवान् गच्छतु *bhavān gacchatu* "please go", never *gaccha* ([Whitney §456](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_V#456); [Macdonell §195c](https://archive.org/details/sanskritgrammarf014425mbp)). The short forms मे *me*, ते *te*, नः *naḥ*, वः *vaḥ* are banned at the start of a sentence and next to *ca* "and", *vā* "or" and *eva* "just" ([8.1.18](https://ashtadhyayi.com/sutraani/8/1/18), [8.1.24](https://ashtadhyayi.com/sutraani/8/1/24)), so a generator that always writes the long forms is always correct. Eight pronoun tables, the adjectives that follow them, reflexives and indefinites are in [notes 03 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#7-how-are-pronouns-declined-and-used).

Where the rules permit two forms, the notes counted both in the Digital Corpus of Sanskrit and recommend one, for example स्त्रियम् *striyam* "woman (object)" at 284 occurrences against *strīm* at 26 ([notes 03 §9](../research_notes/How%20to%20write%20correct%20Sanskrit/03_nominal_inflection.md#9-which-forms-have-permitted-variants-and-which-one-is-usual)). That corpus is mostly verse, and no modern prose was counted.

## Verbs: ten tense-moods exist, four or five are enough to write with

A verb is stored as a **root**, for example *gam* "go". From it come a stem and then an ending that shows person, number and **voice**. Traditional grammar names the tense-mood sets **lakāras**. Third person singular forms of *bhū* "be, become" show most of them.

| Lakāra | Western name | Meaning in Pāṇini | Form | For modern writing |
|---|---|---|---|---|
| laṭ | present | going on now; also habit and general truth | भवति *bhavati* | core |
| lṛṭ | simple future | any future | भविष्यति *bhaviṣyati* | core |
| loṭ | imperative | command, request, blessing | भवतु *bhavatu* | core |
| vidhiliṅ | optative | should, may, would; general rules | भवेत् *bhavet* | core (second level in the simple standard) |
| laṅ | imperfect | past, before today | अभवत् *abhavat* | standard prose; the simple standard avoids it by default |
| liṭ | perfect | past, not witnessed by the speaker | बभूव *babhūva* | legend, third person only |
| luṅ | aorist | past in general | अभूत् *abhūt* | literary; also in "don't" |
| luṭ | periphrastic future | future, not today | *-tā* type, e.g. दाता *dātā* "he will give" | skip |
| lṛṅ | conditional | would have, contrary to fact | अभविष्यत् *abhaviṣyat* | only for unreal conditions |
| āśīrliṅ | precative | blessing | भूयात् *bhūyāt* | formal blessings |

Sūtras and examples for each are in [notes 04 §2](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#2-what-are-the-ten-lak%C4%81ras-what-does-each-mean-and-which-is-used-when). An eleventh, the subjunctive *leṭ*, is Vedic only ([3.4.7](https://ashtadhyayi.com/sutraani/3/4/7)).

### Present-system forms: ten classes, one easy ending set

Roots fall into ten classes by how they build the stem used in present, imperfect, imperative and optative. **Classes 1, 4, 6 and 10 end in *-a* and share one ending set**; the other six alternate a strong and a weak stem. The easy group outnumbers all others by about 6:1 in the Hitopadeśa and 8:1 in the Śakuntalā ([Whitney §600](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IX#600)). The pattern, on *bhū*:

| | singular | dual | plural |
|---|---|---|---|
| Present, 3rd / 2nd / 1st | भवति *bhavati*, भवसि *bhavasi*, भवामि *bhavāmi* | भवतः *bhavataḥ*, भवथः *bhavathaḥ*, भवावः *bhavāvaḥ* | भवन्ति *bhavanti*, भवथ *bhavatha*, भवामः *bhavāmaḥ* |
| Imperfect | अभवत् *abhavat*, अभवः *abhavaḥ*, अभवम् *abhavam* | अभवताम् *abhavatām*, अभवतम् *abhavatam*, अभवाव *abhavāva* | अभवन् *abhavan*, अभवत *abhavata*, अभवाम *abhavāma* |
| Imperative | भवतु *bhavatu*, भव *bhava*, भवानि *bhavāni* | भवताम् *bhavatām*, भवतम् *bhavatam*, भवाव *bhavāva* | भवन्तु *bhavantu*, भवत *bhavata*, भवाम *bhavāma* |
| Optative | भवेत् *bhavet*, भवेः *bhaveḥ*, भवेयम् *bhaveyam* | भवेताम् *bhavetām*, भवेतम् *bhavetam*, भवेव *bhaveva* | भवेयुः *bhaveyuḥ*, भवेत *bhaveta*, भवेम *bhavema* |

([Whitney §735](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IX#735); middle-voice endings and classes 2, 3, 5, 7, 8 and 9 are in [notes 04 §1](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#1-how-are-the-ten-present-classes-formed-and-what-are-the-forms-of-the-model-and-irregular-roots).) The imperfect's initial *a-* is the **augment**. About 30 common roots need stored stems: *gam* → गच्छति *gacchati* "goes", *dṛś* → पश्यति *paśyati* "sees", *sthā* → तिष्ठति *tiṣṭhati* "stands", *pā* → पिबति *pibati* "drinks", *iṣ* → इच्छति *icchati* "wants" ([7.3.77](https://ashtadhyayi.com/sutraani/7/3/77), [7.3.78](https://ashtadhyayi.com/sutraani/7/3/78)). The irregular verb "be" is अस्ति *asti* "is", सन्ति *santi* "are", अस्मि *asmi* "I am", आसीत् *āsīt* "was", स्यात् *syāt* "may be", अस्तु *astu* "let it be" ([Whitney §636](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IX#636)).

Forms outside the present system are built from the root, and the main lexical fact there is whether a connecting *i* appears before the suffix. Compare करिष्यति *kariṣyati* "will do", which has it, with दास्यति *dāsyati* "will give", which does not. This has to be stored for each root and class; the closed lists and the principal parts of 45 common roots are in [notes 04 §3](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#3-how-are-the-perfect-aorist-future-precative-and-conditional-formed).

### Which past tense?

This is the second place where rule, usage and modern advice part company. Pāṇini separates three pasts: *laṅ* for before today, *liṭ* for the unwitnessed, *luṅ* in general ([3.2.110](https://ashtadhyayi.com/sutraani/3/2/110), [3.2.111](https://ashtadhyayi.com/sutraani/3/2/111), [3.2.115](https://ashtadhyayi.com/sutraani/3/2/115)). Whitney and Kale both find that later authors ignored the distinction ([Whitney §821](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_X#821); [Kale §925](https://archive.org/details/HigherSanskritGrammarKale7thEdition)). In three prose fable collections, sentences built on a past participle with no finite verb outnumber those with a finite past, for example 574 to 361 in the Hitopadeśa (the notes' own count on [DCS](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu)).

The simple standard goes further and expresses the past with a participle in *-tavat*: सः गतवान् *saḥ gatavān* "he went", feminine गतवती *gatavatī* ([CSU pp. 38–40](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). Its reason is practical: learners misplace the augment after a prefix and write *apratigacchat* for the correct प्रत्यगच्छत् *pratyagacchat* "went back". The cost is gender agreement. Two objections deserve weight. Charudeva Shastri keeps "has gone" (*gataḥ*) apart from "went" (*agacchat*) ([Anuvāda-kalā](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri)), while Apte treats the participles as the usual past of later Sanskrit ([§150](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)). And the active *-tavat* form is rare in the older corpus, 266 nominative forms against about 13,700 finite pasts, where the passive *-ta* participle dominates (notes' count on [DCS](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu)). The form is grammatical and modern, and it is the easiest to generate without error.

### Voice, passive, causative

**Parasmaipada** and **ātmanepada** are two sets of endings, often called active and middle. Which one a root takes is mostly a stored fact ([1.3.12](https://ashtadhyayi.com/sutraani/1/3/12), [1.3.78](https://ashtadhyayi.com/sutraani/1/3/78)). Certain prefixes override it, and those overrides are firm: *vi* + *ji* gives विजयते *vijayate* "conquers" ([1.3.19](https://ashtadhyayi.com/sutraani/1/3/19)), *vi* + *ram* gives विरमति *viramati* "stops" ([1.3.83](https://ashtadhyayi.com/sutraani/1/3/83)). The override table is in [notes 04 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#4-when-is-a-verb-parasmaipada-and-when-%C4%81tmanepada).

The **passive** adds *-ya-* to the weak root plus ātmanepada endings: क्रियते *kriyate* "is done", गम्यते *gamyate* "is gone to" ([3.1.67](https://ashtadhyayi.com/sutraani/3/1/67)). The doer goes into the instrumental and the verb agrees with the thing done: देवदत्तेन ग्रामो गम्यते *devadattena grāmo gamyate* "the village is gone to by Devadatta" ([Kāśikā on 3.4.69](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)). A verb with no object can be passive too, always in the third singular ([notes 04 §5](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#5-how-are-passive-and-impersonal-forms-made-and-when-does-prose-prefer-them)). The **causative** adds *-aya-*: *kṛ* "do" → कारयति *kārayati* "causes to do" ([3.1.26](https://ashtadhyayi.com/sutraani/3/1/26)). The person made to act stands in the accusative with verbs of motion, knowing, eating and speech and with intransitives, otherwise in the instrumental ([1.4.52](https://ashtadhyayi.com/sutraani/1/4/52)). Speijer finds usage follows meaning rather than that list ([§49](https://archive.org/details/sanskritsyntax00speigoog)); the notes did not test the two on a corpus ([notes 04 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#6-how-are-causative-desiderative-intensive-and-denominative-verbs-formed-and-used)).

### Prefixes, person, politeness, prohibition

A prefix sits directly before the verb and can replace its meaning: *hṛ* "take" gives प्रहरति *praharati* "strikes", विहरति *viharati* "plays", परिहरति *pariharati* "avoids" ([Kale §365](https://archive.org/details/HigherSanskritGrammarKale7thEdition)). **Each prefix + root pair therefore needs its own dictionary entry.** The augment goes between prefix and root (अन्वगच्छत् *anvagacchat* "followed"). A noun in *-ī* plus *kṛ* or *bhū* makes new verbs freely: शुक्लीकरोति *śuklīkaroti* "whitens" ([5.4.50](https://ashtadhyayi.com/sutraani/5/4/50)), which the notes recommend for coining modern terms, giving सरलीकरोति *saralīkaroti* "simplifies" ([notes 04 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#7-what-do-verbal-prefixes-do-and-where-do-the-augment-and-reduplication-go)).

The verb agrees with its subject in person and number, dual included, and "you" as *bhavat* counts as third person ([1.4.108](https://ashtadhyayi.com/sutraani/1/4/108)). Politeness rises from गच्छ *gaccha* "go!" to गच्छतु भवान् *gacchatu bhavān* "please go" to the passive imperative गम्यताम् *gamyatām* "let it be gone (please leave)" ([Speijer §349](https://archive.org/details/sanskritsyntax00speigoog)). For "don't", the classical form is *mā* plus an aorist without augment: मा गमः *mā gamaḥ* "do not go" ([3.3.175](https://ashtadhyayi.com/sutraani/3/3/175)). *Mā* plus imperative, मा गच्छ *mā gaccha*, is disputed: the Kāśikā rejects such combinations, Whitney calls it an ordinary later form ([Whitney §579](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_VIII#579)), and Speijer finds it little used. In eight texts the notes counted about 198 of the first kind and 42 of the second ([notes 04 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#8-how-do-person-number-politeness-and-prohibition-work)).

### What the simple standard keeps

It uses laṭ, lṛṭ, loṭ and vidhiliṅ, puts the past in *-tavat* (allowing *laṅ* for prefixless verbs only at its advanced level, [CSU p. 28](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)), replaces "you" with *bhavat*, and avoids the dual at first, so four forms per tense cover nearly everything: *paṭhati, paṭhanti, paṭhāmi, paṭhāmaḥ* "he reads, they read, I read, we read" ([Simple Standard Sanskrit report §2.3](https://archive.org/details/simple-standard-sanskrit_202302)). Nearly all of this selects from Pāṇini rather than breaking him. The exception is a plural verb for exactly two agents, which Pāṇini allows only in the first person ([1.2.59](https://ashtadhyayi.com/sutraani/1/2/59); [notes 04 §9](../research_notes/How%20to%20write%20correct%20Sanskrit/04_finite_verb.md#9-which-forms-does-simple-modern-sanskrit-actually-use)).

## Participles, compounds and derived words do the work English gives to clauses

Written Sanskrit leans on words made from verbs. Four of these forms replace whole English clauses, and each has one hard condition that a generator can check.

| Form | Example | Replaces | Hard condition |
|---|---|---|---|
| Past participle *-ta* / *-na* | कृतम् *kṛtam* "done", गतः *gataḥ* "gone" | past tense | From a transitive verb it is **passive**: doer in the instrumental, participle agreeing with the object. From verbs of motion and intransitives it may be active: *gato devadatto grāmam* "Devadatta has gone to the village" ([Kāśikā on 3.4.70, 3.4.72](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)) |
| Past active participle *-tavat* | कृतवान् *kṛtavān* "(he) did" | past tense | always active; object in the accusative ([Kāśikā on 2.3.69](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)) |
| Gerundive *-tavya, -anīya, -ya* | कर्तव्यम् *kartavyam* "to be done" | must, should | passive; doer in the instrumental or genitive ([3.1.96](https://ashtadhyayi.com/sutraani/3/1/96), [2.3.71](https://ashtadhyayi.com/sutraani/2/3/71)) |
| Absolutive *-tvā*, or *-ya* after a prefix | भुक्त्वा व्रजति *bhuktvā vrajati* "having eaten, he goes" | after doing, and then | **same doer as the main verb**, earlier action ([3.4.21](https://ashtadhyayi.com/sutraani/3/4/21), [7.1.37](https://ashtadhyayi.com/sutraani/7/1/37)) |
| Infinitive *-tum* | इच्छति भोक्तुम् *icchati bhoktum* "he wants to eat" | to do | same doer; only after licensed words, never a subject or object ([3.3.158](https://ashtadhyayi.com/sutraani/3/3/158), [3.4.65](https://ashtadhyayi.com/sutraani/3/4/65); [Apte §173](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte)) |

The absolutive is the workhorse of narrative, and it chains: स्नात्वा पीत्वा भुक्त्वा दत्त्वा व्रजति *snātvā pītvā bhuktvā dattvā vrajati* "having bathed, drunk, eaten and given, he goes" ([Kāśikā on 3.4.21](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)). When the doers differ, use a **locative absolute**, a noun and participle both in the locative: भुक्तवति ब्राह्मणे व्रजति देवदत्तः *bhuktavati brāhmaṇe vrajati devadattaḥ* "when the brahmin has eaten, Devadatta goes" (same source). Comparing the two doers is a mechanical test, and the notes expect it to catch the commonest learner error.

The infinitive is narrower than in English. "I want him to go" cannot be *tvāṃ gantum icchāmi* ([Apte §175](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte)); say इच्छामि भुञ्जीत भवान् *icchāmi bhuñjīta bhavān* "I wish that you would eat", with an optative ([3.3.157](https://ashtadhyayi.com/sutraani/3/3/157)). "Getting up early is healthy" needs a noun in *-ana*, not an infinitive.

Two more limits matter. A present participle in the nominative does not mean "is doing", so the English progressive becomes the plain present ([Apte §142](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte)). And which roots take *-na* instead of *-ta* (भिन्न *bhinna* "broken", पूर्ण *pūrṇa* "full") or change shape (उक्त *ukta* "said" from *vac*, सुप्त *supta* "asleep" from *svap*) follows rules plus about 100 exceptions, which the notes suggest storing. The rule tables are in [notes 05 §1](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md#1-participles-formation-declension-agreement-use-as-predicates-active--ta) to [notes 05 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md#4-infinitive--tum-and-its-substitutes).

### Making nouns, abstracts and adverbs

Some suffixes attach freely and can be left to rules. *-ana* names the action (शयनम् *śayanam* "sleeping"), *-tṛ* and *-aka* name the doer (कर्तृ *kartṛ*, कारक *kāraka* "doer"; [3.1.133](https://ashtadhyayi.com/sutraani/3/1/133)), *-tva* and *-tā* make abstracts (अश्वत्व *aśvatva* "horse-ness"; [5.1.119](https://ashtadhyayi.com/sutraani/5/1/119)), *-vat* and *-mat* mean "having" and *-maya* "made of". Others follow long word lists and need a dictionary: *-ika, -īya, -ya, -a, -eya*, which mean roughly "relating to" ([notes 05 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md#6-taddhita-suffixes-needed-for-writing)). The object or doer of an action noun stands in the genitive; if both appear, the object is genitive and the doer instrumental ([2.3.65](https://ashtadhyayi.com/sutraani/2/3/65), [2.3.66](https://ashtadhyayi.com/sutraani/2/3/66)).

Any adjective becomes an adverb in the neuter accusative singular: शीघ्रम् *śīghram* "quickly", सत्यम् *satyam* "truly" ([Whitney §1111](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI#1111)). For "like", *-vat* compares actions (ब्राह्मणवद् वर्तते *brāhmaṇavad vartate* "he behaves like a brahmin", [5.1.115](https://ashtadhyayi.com/sutraani/5/1/115)); for likeness between things the notes recommend *iva* or *-sadṛśa*.

### Compounds: four families, one rule about meaning

A **compound** joins bare stems and inflects only the last. It is everywhere: about every fifth word in a 400,000-word corpus ([Satuluri 2015 p. 6](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf)).

| Family | Meaning | Example |
|---|---|---|
| Tatpuruṣa | the first word limits the last, in any case relation | राजपुरुषः *rājapuruṣaḥ* "king's man" ([2.2.8](https://ashtadhyayi.com/sutraani/2/2/8)) |
| Karmadhāraya (a kind of tatpuruṣa) | adjective + noun, or comparison | नीलोत्पलम् *nīlotpalam* "blue lotus" ([2.1.57](https://ashtadhyayi.com/sutraani/2/1/57)) |
| Bahuvrīhi | describes something outside itself, and agrees with it | विशालाक्षः *viśālākṣaḥ* "(one) whose eyes are large" ([5.4.113](https://ashtadhyayi.com/sutraani/5/4/113)) |
| Dvandva | "and" | मातापितरौ *mātāpitarau* "mother and father" ([2.2.34](https://ashtadhyayi.com/sutraani/2/2/34)) |
| Avyayībhāva | indeclinable adverb | उपकुम्भम् *upakumbham* "near the pot" ([2.4.83](https://ashtadhyayi.com/sutraani/2/4/83)) |

Only words that belong together in meaning may be compounded ([2.1.1](https://ashtadhyayi.com/sutraani/2/1/1)). Patañjali's test case is the outside modifier: *mahat kaṣṭaṃ śritaḥ* "fallen into great hardship" cannot become *mahat kaṣṭaśritaḥ*, because "great" would be left modifying half a compound ([Mahābhāṣya on 2.1.1](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_pataJjali-vyAkaraNamahAbhASya.txt)). He allows exceptions where the sense stays plain, as in *devadattasya gurukulam* "Devadatta's teacher's house", so a checker can flag the pattern but not settle it. Some genitive compounds are banned outright, for example with ordinals and superlatives ([2.2.10](https://ashtadhyayi.com/sutraani/2/2/10), [2.2.11](https://ashtadhyayi.com/sutraani/2/2/11)), and some last members change shape (महाराजः *mahārājaḥ* "great king", not *-rājā*; [5.4.91](https://ashtadhyayi.com/sutraani/5/4/91)).

How much to compound is style. The tradition itself names a prose with none (*muktaka*), one with short compounds (*cūrṇaka*) and one with long ones (*utkalikāprāya*) ([Sāhityadarpaṇa 6.330–332](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt)). Bhāmaha, a classical critic, says writers who want clarity avoid many compounds, and calls clear a poem understood by everyone "from the learned to women and children" ([2.1–3](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_bhAmaha-kAvyAlaMkAra.txt)). The simple standard allows only established compounds, such as विश्वविद्यालयः *viśvavidyālayaḥ* "university" ([CSU pp. 57–58](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). **For wide readability the notes propose at most one compound per clause and two stems per compound**; that figure is the notes' judgement, since no source gives a number ([notes 05 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md#8-compound-or-separate-words-length-style-asamartha)). The compound-type rules, bans and final-member changes are in [notes 05 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/05_derivation_compounds_nonfinite.md#7-compounds), and Satuluri's thesis shows how much is mechanical: of about 400 compound sūtras he implemented, about 90 need information beyond the forms, such as meaning or context ([pp. 8, 84](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf)).

## Case usage: decide the role first, because the verb can overrule English

Cases are the part of Sanskrit where translating word by word from English fails most often. The grammar offers a clean way through. It separates a participant's **role** in the action (**kāraka**) from the **case** (**vibhakti**) that shows it, and it defines six roles ([1.4.23](https://ashtadhyayi.com/sutraani/1/4/23) onwards):

| Role | Who or what | Case, if not already expressed | Example |
|---|---|---|---|
| agent (*kartṛ*) | the independent doer | instrumental | देवदत्तेन कृतम् *devadattena kṛtam* "done by Devadatta" |
| object (*karman*) | what the agent most wants to reach | accusative | कटं करोति *kaṭaṃ karoti* "makes a mat" |
| instrument (*karaṇa*) | the most effective means | instrumental | दात्रेण लुनाति *dātreṇa lunāti* "cuts with a sickle" |
| recipient (*sampradāna*) | the one the giving is aimed at | dative | उपाध्यायाय गां ददाति *upādhyāyāya gāṃ dadāti* "gives a cow to the teacher" |
| source (*apādāna*) | the fixed point of a separation | ablative | ग्रामाद् आगच्छति *grāmād āgacchati* "comes from the village" |
| location (*adhikaraṇa*) | the support | locative | कटे आस्ते *kaṭe āste* "sits on the mat" |

Definitions and examples are from the [Kāśikā on 1.4.24–54](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). The words "if not already expressed" carry the whole system of voice. **The verb ending names one participant, which then stands in the nominative**: the agent in the active, the object in the passive, nobody in the impersonal ([2.3.1](https://ashtadhyayi.com/sutraani/2/3/1), [3.4.69](https://ashtadhyayi.com/sutraani/3/4/69)). So गच्छति ग्रामं देवदत्तः *gacchati grāmaṃ devadattaḥ* "Devadatta goes to the village" becomes गम्यते ग्रामो देवदत्तेन *gamyate grāmo devadattena* "the village is gone to by Devadatta" with no other change. A program needs to store only the active pattern of each verb and can compute the passive. Any relation that is not a role takes the **genitive**: राज्ञः पुरुषः *rājñaḥ puruṣaḥ* "the king's man" ([2.3.50](https://ashtadhyayi.com/sutraani/2/3/50)).

### What each case covers beyond its core role

| Case | The further uses that ordinary prose needs |
|---|---|
| Accusative | goal of motion, where the dative is also allowed (*grāmaṃ / grāmāya gacchati*, [2.3.12](https://ashtadhyayi.com/sutraani/2/3/12)); unbroken length of time or space: मासम् अधीते *māsam adhīte* "studies for a month" ([2.3.5](https://ashtadhyayi.com/sutraani/2/3/5)); the second object of ask, tell, teach, lead |
| Instrumental | companion, with or without *saha*: पुत्रेण सहागतः पिता *putreṇa sahāgataḥ pitā* "the father came with his son" ([2.3.19](https://ashtadhyayi.com/sutraani/2/3/19)); time within which something is *finished*: मासेनानुवाकोऽधीतः *māsenānuvāko 'dhītaḥ* "the section was learned in a month" ([2.3.6](https://ashtadhyayi.com/sutraani/2/3/6)); cause; price: शतेन क्रीतः *śatena krītaḥ* "bought for a hundred"; manner |
| Dative | purpose: यूपाय दारु *yūpāya dāru* "wood for a post"; person pleased, angered at or told; after *namaḥ*: हरये नमः *haraye namaḥ* "homage to Hari" ([2.3.16](https://ashtadhyayi.com/sutraani/2/3/16)) |
| Ablative | cause of fear, thing protected from, teacher learned from ([1.4.25](https://ashtadhyayi.com/sutraani/1/4/25), [1.4.29](https://ashtadhyayi.com/sutraani/1/4/29)); "than" ([2.3.42](https://ashtadhyayi.com/sutraani/2/3/42)); reason in an argument: धूमादग्निमान् *dhūmād agnimān* "it has fire, because there is smoke" |
| Genitive | possession, including "have": कति भवतः पुत्राः *kati bhavataḥ putrāḥ* "how many sons have you?" ([Speijer §130](https://archive.org/details/SanskritSyntax)); object or doer of an action noun ([2.3.65](https://ashtadhyayi.com/sutraani/2/3/65)); selection from a group, where the locative is equal ([2.3.41](https://ashtadhyayi.com/sutraani/2/3/41)) |
| Locative | time when: रात्रौ शेते *rātrau śete* "sleeps at night"; love, trust and skill directed at someone: पिता पुत्रे स्निह्यति *pitā putre snihyati* "a father loves his son" ([Kale §874](https://archive.org/details/highersanskritgr00kaleuoft)); end point of falling, throwing, putting: पपात भूमौ *papāta bhūmau* "fell to the ground" ([Speijer §134](https://archive.org/details/SanskritSyntax)) |

The full lists run to about 100 uses with their conditions ([notes 06 §3](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#3-what-is-each-case-used-for)). One contrast deserves attention because English hides it: "for a month" is accusative, "in a month, and finished" is instrumental.

### Verbs that change the pattern

A verb's sense can assign a participant a role that English would not expect. **Case frames therefore have to be stored for each verb sense, including its prefix**. The notes hold 253 entries over 175 roots ([notes 06 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#4-which-case-does-each-verb-take-government-table)); these are the ones a beginner's text meets first.

| Meaning | Pattern | Example |
|---|---|---|
| like | the thing liked is the **subject**, the person is dative | देवदत्ताय रोचते मोदकः *devadattāya rocate modakaḥ* "Devadatta likes the sweet" ([1.4.33](https://ashtadhyayi.com/sutraani/1/4/33)) |
| be angry with | person dative; with a prefix, accusative | हरये क्रुध्यति *haraye krudhyati* "is angry with Hari" ([1.4.37](https://ashtadhyayi.com/sutraani/1/4/37), [1.4.38](https://ashtadhyayi.com/sutraani/1/4/38)) |
| fear; protect from | ablative | चौरेभ्यो बिभेति *caurebhyo bibheti* "fears thieves" ([1.4.25](https://ashtadhyayi.com/sutraani/1/4/25)) |
| ask; tell; teach | two accusatives (person and matter) | माणवकं पन्थानं पृच्छति *māṇavakaṃ panthānaṃ pṛcchati* "asks the boy the way" ([1.4.51](https://ashtadhyayi.com/sutraani/1/4/51)) |
| *kathayati, nivedayati* "tell, report" | hearer dative, never two accusatives | *ārye kathayāmi te bhūtārtham* "lady, I tell you the truth" ([Apte §68](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Speijer §47](https://archive.org/details/SanskritSyntax)) |
| trust | person locative | *puṃsi viśvasiti* "trusts a man" ([Apte §98](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)) |
| help, harm | person genitive or locative | मित्राणामुपकुर्वाणः *mitrāṇām upakurvāṇaḥ* "helping his friends" ([Speijer §131](https://archive.org/details/SanskritSyntax)) |
| remember | accusative; genitive for longing | मातुः स्मरति *mātuḥ smarati* "thinks fondly of his mother" ([2.3.52](https://ashtadhyayi.com/sutraani/2/3/52)) |
| sit, lie, stand, dwell **with** *adhi-* (dwell also *upa-, anu-, ā-*) | place accusative, not locative | पर्वतमध्यास्ते *parvatam adhyāste* "sits on the mountain" ([1.4.46](https://ashtadhyayi.com/sutraani/1/4/46), [1.4.48](https://ashtadhyayi.com/sutraani/1/4/48)) |
| make someone do | doer accusative with verbs of motion, knowing, eating, reciting and intransitives; otherwise instrumental | गमयति माणवकं ग्रामम् *gamayati māṇavakaṃ grāmam* "sends the boy to the village"; पाचयत्योदनं देवदत्तेन *pācayaty odanaṃ devadattena* "has rice cooked by Devadatta" ([1.4.52](https://ashtadhyayi.com/sutraani/1/4/52)) |

Speijer rejects the causative rule as a description of usage and says the case depends on whether the doer is pushed or merely used ([§49](https://archive.org/details/SanskritSyntax)). The rule remains the safe choice for generated text, because no authority calls its output wrong.

### Words that demand a case, and English prepositions

Sanskrit has no true prepositions. About 140 adverbs and frozen forms fix the case of a neighbouring noun, normally standing after it. The notes recommend writing only with pairs that both a grammar and real literature attest: *prati* "towards" with the accusative; *saha* "with" and *vinā* "without" with the instrumental; *prabhṛti* "since", *anantaram* "after", *prāk* "before", *bahiḥ* "outside" and *ṛte* "except" with the ablative; *upari* "above", *adhaḥ* "under", *purataḥ* "in front of", *samīpe* "near", *madhye* "amid" and *kṛte* "for the sake of" with the genitive ([notes 06 §5](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#5-which-words-demand-a-case-of-their-own-upapada-vibhakti)). When a role case and a word-governed case compete, the role wins: *namaḥ* alone takes the dative, but देवान्नमस्करोति *devān namaskaroti* "salutes the gods" has an object ([Siddhānta-kaumudī on 2.3.16](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)).

**No English preposition has a single equivalent.** "With" alone splits at least eight ways:

| English "with" | Sanskrit |
|---|---|
| with his son | instrumental + *saha* |
| with an axe | instrumental alone: परशुना छिनत्ति *paraśunā chinatti* "cuts with an axe" |
| came with the money (carrying) | *ādāya* + accusative: वित्तम् आदाय समायातः *vittam ādāya samāyātaḥ* |
| angry with Hari | dative |
| content with little | instrumental: *svalpakena tuṣyati* |
| staying with a teacher | locative: गुरौ वसति *gurau vasati* |
| filled or endowed with | instrumental with *pūrṇa, yukta* |
| with you as lord | locative absolute: *nāthe tvayi* |

The notes give the same treatment to every common preposition ([notes 06 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#8-how-do-english-prepositions-map-to-sanskrit)) and reduce the choice to four questions, which is an inference from the rules rather than a published procedure. Does the verb's own pattern cover this participant? If not, is the noun a tool, companion, recipient, source, place or time? If not, does it depend on another noun, which gives the genitive or a compound? Only then look for an adverb such as *samīpe*. "Of" has its own trap: material and names are not genitive, so "a golden pot" is हेमपात्रम् *hemapātram* and "in the month of Vaiśākha" is वैशाखे मासे *vaiśākhe māse* ([Apte §102](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)).

Two adjectives show why the dictionary needs one entry per sense. *yukta* takes the instrumental as "endowed with" but the locative as "fit for"; *śakta* takes the dative as "a match for" but the locative as "able to" ([notes 06 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#6-which-adjectives-govern-a-case)).

### Where usage and rule part company

The largest drift is the genitive taking the dative's place for a recipient. Speijer accepts it with every verb of giving and telling, and Whitney says it abounds in the later language, while Apte says it "should not be imitated" ([Speijer §§131–132](https://archive.org/details/SanskritSyntax); [Whitney §297](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IV#297); [Apte §101](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). For this project the evidence favours **generating the dative and accepting the genitive on input**, since no authority objects to the dative. The same policy settles most of the 24 topics on which the notes record a gap between rule and usage ([notes 06 §9](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#9-where-does-real-usage-depart-from-the-s%C5%ABtras)).

For absolutes, the safe procedure is short. Same doer: absolutive in *-tvā*. Different doer, and the noun has a job in the main clause: put the participle in that noun's case, as in आगतेभ्यो विप्रेभ्यो दक्षिणां देहि *āgatebhyo viprebhyo dakṣiṇāṃ dehi* "give the fee to the brahmins who have come" ([Apte §125](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). Otherwise: locative absolute. The genitive absolute is for a living onlooker who is ignored, "under his very eyes" ([2.3.38](https://ashtadhyayi.com/sutraani/2/3/38); [Whitney §300](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_IV#300)). Details are in [notes 06 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#7-how-do-the-locative-and-genitive-absolutes-work).

## Sentence structure: order is flexible, a few positions are not

### The default order

Patañjali says words are formed first and then combined "as one likes", so *āhara pātram* and *pātram āhara* "bring the vessel" are equal ([Speijer §15 n.1](https://archive.org/details/SanskritSyntaxSpeijerOCR)). Practice is much narrower. In a sample from Patañjali himself, 35 ordinary finite clauses ended in the verb and none began with it; the dialogue of the dramatist Kālidāsa is about 65% verb-final ([Hock 2013 §3.1](https://sanskritlibrary.org/syntaxParis/papers/hock.pdf)). The order that satisfies the handbooks is **connective, vocative, time and place, subject, other participants, object, manner or negation, verb**, with every modifier before the word it modifies. That sequence is the notes' merger of [Apte §400](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925), [Speijer §16](https://archive.org/details/SanskritSyntaxSpeijerOCR) and [Panchal and Kulkarni 2019 §5](https://aclanthology.org/W19-7502v2.pdf), the last tuned on about 400 verses and 50 prose sentences.

What is genuinely free is moving a word to the front for emphasis or to link back to the last sentence. What is not free: words of different clauses are never interleaved ([Kulkarni et al. pp. 269–270](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/sktsynOffprintAKulkarnietal.pdf)), and these words have fixed places.

| Word | Place |
|---|---|
| *ca* "and", *vā* "or", *tu* "but", *hi* "for", *cet* "if" | **never first**: after the word they join or the first word of the clause ([Apte §412](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)) |
| *mā, me, tvā, te, nau, vām, naḥ, vaḥ* (short pronouns) | never first, never directly before *ca, vā, eva* ([8.1.24](https://ashtadhyayi.com/sutraani/8/1/24); [Apte §127](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)) |
| *eva* "only, just", *api* "also", *iva* "like" | right after the word they affect |
| *atha* "now", *athavā* "or rather", *kiṃ tu* "but", *tataḥ* "then", *tasmāt* "therefore" | first |
| relative and question words | first in their clause |
| *saha* "with", *vinā* "without", *prati* "towards" | after their noun |
| *na* "not" | directly before the word denied, or before the verb for the whole sentence ([Speijer §401](https://archive.org/details/SanskritSyntaxSpeijerOCR)) |
| *iti* | directly after the words quoted |

With three or more items *ca* normally appears once, after the last ([Speijer §422](https://archive.org/details/SanskritSyntaxSpeijerOCR)). Since *na* before the denied word is the rule, "not all" is *na sarve* and "all … not" is *sarve na*; the notes derive this pair rather than quote it.

### Agreement

A finite verb agrees with its subject in person and number, and an adjective or participle agrees with its noun in gender, number and case. The verb follows the subject even when the predicate is a noun: तस्मात् सखा त्वम् असि *tasmāt sakhā tvam asi* "so you are a friend" ([Apte §11](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). The polite भवान् *bhavān* "you" always takes a third-person verb ([Apte §128](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). Joined subjects add up, first person outranking second and second outranking third: अहं च देवदत्तश् च पचावः *ahaṃ ca devadattaś ca pacāvaḥ* "Devadatta and I cook", with a first-person dual verb ([Speijer §28](https://archive.org/details/SanskritSyntaxSpeijerOCR)). Subjects joined by "or" take the nearest one's number and person ([Apte §§14–16](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)).

Agreement across mixed genders is where the authorities split. All accept masculine for a man and a woman together, and neuter once any neuter noun is in the group. For a masculine and a feminine *thing* Speijer says neuter, while Apte and Kale say masculine ([Speijer §28b](https://archive.org/details/SanskritSyntaxSpeijerOCR); [Apte §21](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §789](https://archive.org/details/HigherSanskritGrammarKale7thEdition)). Generated text can avoid the question by repeating the adjective or adding a summing word such as *etad dvayam* "this pair".

### "Is", "there is" and "have"

With a noun or adjective predicate in the present the verb is normally left out: तरुणोऽश्वः *taruṇo 'śvaḥ* "the horse is young" ([Speijer §2](https://archive.org/details/SanskritSyntaxSpeijerOCR)). It returns when "be" means "exist", or when tense or mood must show. For existence use *asti* or *vidyate*, often first: अस्ति गोदावरीतीरे विशालः शाल्मलीतरुः *asti godāvarītīre viśālaḥ śālmalītaruḥ* "on the bank of the Godāvarī there is a broad silk-cotton tree" ([Apte §407](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). *bhavati* means "becomes, serves as" and *vartate* "is (in a place or state)" ([Speijer §3](https://archive.org/details/SanskritSyntaxSpeijerOCR)). "Have" is the owner in the genitive with the thing as subject. If no finite verb is present, the pronoun must be: अहं कृतवान् *ahaṃ kṛtavān* "I did", never bare *kṛtavān* ([Speijer §11](https://archive.org/details/SanskritSyntaxSpeijerOCR)).

### Subordinate clauses come in pairs

Sanskrit builds complex sentences from two complete clauses side by side. **A *ya-* word opens the first and a *ta-* word answers in the second.** A relative clause never sits inside the main clause as in English ([Apte §381](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Hock §3.2](https://sanskritlibrary.org/syntaxParis/papers/hock.pdf)).

| English | Pair | Example |
|---|---|---|
| who, which | *yaḥ … saḥ* | बुद्धिर्यस्य बलं तस्य *buddhir yasya balaṃ tasya* "who has wit has strength" ([Apte §23](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)) |
| when | *yadā … tadā* | |
| where | *yatra … tatra* | |
| as, so | *yathā … tathā* | यथा वृक्षस्तथा फलम् *yathā vṛkṣas tathā phalam* "as the tree, so the fruit" ([Apte §297](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)) |
| while, until, as soon as | *yāvat … tāvat* | |
| because | *yataḥ … tataḥ*, or *hi* second in a following clause | |
| although | *yady api … tathāpi* | |
| if | *yadi … tarhi* | see below |

The relative takes gender and number from the noun it refers to and case from its own clause. The mood of a condition carries its reality. An open condition uses the present or future. A merely supposed one uses the optative in both halves: यद्यत्र स भवेत्तन्मया सहागच्छेत् *yady atra sa bhavet tan mayā sahāgacchet* "if he were here, he would come with me" ([Apte §240](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). A known-false one uses the conditional in both: यदि तत्पुस्तकं ग्रन्थालयेऽभविष्यत्तर्हि तद्युष्मभ्यमदास्यत *yadi tat pustakaṃ granthālaye 'bhaviṣyat tarhi tad yuṣmabhyam adāsyata* "if that book had been in the library, it would have been given to you" ([Apte §216](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). Speijer allows the optative there too ([§347](https://archive.org/details/SanskritSyntaxSpeijerOCR)), but nobody faults the conditional.

Purpose is an infinitive or *-artham* "for the sake of" when the doer is the same, otherwise *yathā* or *yena* with the present or optative ([Speijer §§468–471](https://archive.org/details/SanskritSyntaxSpeijerOCR)). *yathā* and *yena* can also mean "with the result that", so add *tathā* in the main clause and a past tense for real results.

### Reported speech, negation, questions

**Quote the original words unchanged and close with *iti*.** Person and tense do not shift: आगमिष्यामीत्यवादीः *āgamiṣyāmīty avādīḥ* "you said you would come" is literally "'I will come', you said" ([Speijer §492](https://archive.org/details/SanskritSyntaxSpeijerOCR)). The same frame carries thoughts, reasons and wishes. A compiler must therefore undo English indirect speech, and in "he said that he was ill" it must know who "he" is.

Two negatives make a strong affirmative, so "nobody" is one *na* with an indefinite, *na kaścit* ([Speijer §§282, 406](https://archive.org/details/SanskritSyntaxSpeijerOCR)). Prohibition uses *mā* with a special past form, as in *mā bhaiṣīḥ* "do not fear", or the simpler *alam* with the instrumental, *alaṃ bhayena* ([Speijer §353](https://archive.org/details/SanskritSyntaxSpeijerOCR)).

Question words come first. Yes/no questions open with *api*, which is neutral, or *kim*, which in classical prose often expects "no"; without a particle the verb comes first ([Speijer §412](https://archive.org/details/SanskritSyntaxSpeijerOCR); [Apte §263](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). Conversation today often ends the question with *vā* instead: भवतः समयावकाशः अस्ति वा *bhavataḥ samayāvakāśaḥ asti vā* "do you have time?" ([phrasebook](https://sanskritdocuments.org/doc_z_misc_major_works/daily.html)). "More than" is a comparative with the ablative, "most" a superlative with the genitive or locative, and "better A than B" is *varam* A *na* B, both nominative: वरं प्राणत्यागो न पुनरधमानामुपगमः *varaṃ prāṇatyāgo na punar adhamānām upagamaḥ* "better to give up life than to approach the base" ([Apte §301](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)). **"Too … to" has no fixed formula in any source opened**; the notes suggest *atīva* "very" plus *ato … na śaknoti* "therefore cannot".

### What natural prose looks like

Speijer's portrait of the style is few finite verbs, chained absolutives, *-ta* participles for the past, direct speech, relative before main clause, and a liking for the passive ([§14](https://archive.org/details/SanskritSyntaxSpeijerOCR)). The simple standard departs from it on one point by preferring the active ([notes 09 §1](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#1-what-is-simple-standard-sanskrit-who-defines-it-and-what-does-it-allow)). For readers' sake the notes suggest one main predicate per sentence with at most two or three absolutives before it. That limit is a judgement, since no data on sentence length was found ([notes 07 §12](../research_notes/How%20to%20write%20correct%20Sanskrit/07_sentence_syntax.md#12-style-what-natural-prose-looks-like)). Particles, word-order variants and further clause types are in [notes 07 §2](../research_notes/How%20to%20write%20correct%20Sanskrit/07_sentence_syntax.md#2-word-order-what-is-normal-what-is-free-what-is-not) to [notes 07 §11](../research_notes/How%20to%20write%20correct%20Sanskrit/07_sentence_syntax.md#11-comparison-asas-sothat-tooto-superlatives).

## Numbers, dates and metre: three small systems that rules can handle completely

### Numbers

**The smaller part comes first**: 21 is एकविंशतिः *ekaviṃśatiḥ*, one-twenty. Three rules generate most of the list to 100. *dvi, tri, aṣṭan* become *dvā, trayas, aṣṭā* before 10, 20 and 30 (द्वादश *dvādaśa* "12", त्रयोविंशतिः *trayoviṃśatiḥ* "23"); either set is allowed from 40 on; and only *dvi-, tri-, aṣṭa-* stand before 80, 100 and 1000 ([6.3.47](https://ashtadhyayi.com/sutraani/6/3/47), [6.3.48](https://ashtadhyayi.com/sutraani/6/3/48), [6.3.49](https://ashtadhyayi.com/sutraani/6/3/49)). The complete table with variants is in [notes 08 §A1](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#a1-what-are-the-cardinals-1100-and-the-higher-units-which-variants-are-allowed-and-how-are-numbers-above-100-built).

How a number behaves in the sentence depends on its size ([Whitney §486](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_VI#486); [Kale §167](https://archive.org/details/HigherSanskritGrammarKale7thEdition)):

| Number | Behaviour | Example |
|---|---|---|
| 1–4 | adjective: agrees in gender, number and case | त्रयः *trayaḥ* "3", masculine; तिस्रः *tisraḥ*, feminine; त्रीणि *trīṇi*, neuter |
| 5–19 | plural, agrees in case, no gender | पञ्च *pañca*, पञ्चभिः *pañcabhiḥ* |
| 20 and up | a **singular noun**; the thing counted is plural, in the same case or in the genitive | शतं दासीः *śataṃ dāsīḥ* or शतं दासीनाम् *śataṃ dāsīnām* "a hundred servant women" |

Above 100 use **smaller part + *adhika* "more by" + larger part**: पञ्चाधिकं शतम् *pañcādhikaṃ śatam* "105" ([Whitney §478](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_VI#478)). Avoid the bare compound: *aṣṭaśatam* can mean 108 or 800, and only the lost Vedic accent told them apart ([Whitney §481](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_VI#481)). Ordinals from 1st to 10th are irregular and must be listed. From 20th up a form in *-tama* is always correct, as in विंशतितमः *viṃśatitamaḥ* "20th" ([5.2.56](https://ashtadhyayi.com/sutraani/5/2/56), [5.2.57](https://ashtadhyayi.com/sutraani/5/2/57)). In modern use only *lakṣa* (100,000) and *koṭi* (10 million) are common among the higher units, and digits are grouped the Indian way ([Whitney §475](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_VI#475)).

Decimals and percentages are modern conventions with no style authority. News bulletins use दशमलव *daśamalava* for the point and प्रतिशतम् *pratiśatam* for percent, reading the decimals as a whole number: 6.3% is षड् दशमलव त्रिप्रतिशतम् *ṣaḍ daśamalava tripratiśatam* ([All India Radio, May 2025](https://www.newsonair.gov.in/wp-content/uploads/2025/05/sanskrit-nsd.pdf)). Sanskrit Wikipedia reads them digit by digit ([example](https://sa.wikipedia.org/wiki/वरुण-ग्रहः)). The notes prefer the second, because the first cannot show a leading zero. Declensions, fractions and "times" words are in [notes 08 §A2](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#a2-how-are-numerals-declined-and-how-do-they-combine-with-nouns-including-kati-zero-decimals-negatives-fractions-percentages) and [notes 08 §A3](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#a3-what-are-the-ordinals-the-times-fold-each-adverbs-the-collectives-and-the-distributives).

### Dates, clock time and measures

These patterns are attested in All India Radio bulletins, Sanskrit Wikipedia and a national school textbook. They are **usage, not a published standard**, and the notes list mistakes found in all but the textbook.

| Meaning | Pattern | Example |
|---|---|---|
| on 4 May | month + *māsasya* + ordinal and *dināṅke* in the locative | मई-मासस्य चतुर्थे दिनाङ्के *maī-māsasya caturthe dināṅke* ([AIR, March 2026](https://www.newsonair.gov.in/wp-content/uploads/2026/03/Sanskrit.pdf)) |
| in 1947 | digits + *tame varṣe* | १९४७ तमे वर्षे *1947 tame varṣe* ([Sanskrit Wikipedia](https://sa.wikipedia.org/wiki/भारतम्)); the pattern gave 1,626 hits there ([search](https://sa.wikipedia.org/wiki/Special:Search)) |
| on Sunday | locative | रविवासरे *ravivāsare* ([AIR, May 2025](https://www.newsonair.gov.in/wp-content/uploads/2025/05/sanskrit-nsd.pdf)) |
| at 10:30; 7:15; 4:45 | *sārdha-* "plus half", *sapāda-* "plus a quarter", *pādona-* "less a quarter" + hour + *vādana* | सार्धदशवादने *sārdhadaśavādane*, सपादसप्तवादनम् *sapādasaptavādanam*, पादोनपञ्चवादनम् *pādonapañcavādanam* ([NCERT class 10](http://ncert.nic.in/textbook/pdf/jsab110.pdf)) |
| 2,000 years ago | ablative + *pūrvam* | २००० वर्षेभ्यः पूर्वम् *2000 varṣebhyaḥ pūrvam* ([Sanskrit Wikipedia](https://sa.wikipedia.org/wiki/वैशाली)); Charudeva Shastri rejects this pattern, see below |
| 17 years old | number + *varṣīya* (modern) or *varṣa* (Pāṇinian, [5.1.89](https://ashtadhyayi.com/sutraani/5/1/89)) | १७ वर्षीयः *17 varṣīyaḥ* ([Sanskrit Wikipedia](https://sa.wikipedia.org/wiki/अरिस्टाटल्)) |
| 8,848 m | unit transliterated + *mita* "measuring" | ८८४८ मीटर्मितम् *8848 mīṭarmitam* ([Sanskrit Wikipedia](https://sa.wikipedia.org/wiki/पर्वताः)) |

Two notes files disagree on "ago". File 08 records the ablative with *pūrvam* as normal modern usage, while file 09 quotes Charudeva Shastri calling *itaḥ ṣaḍbhyo māsebhyaḥ pūrvam* wrong for "six months ago"; he writes अद्य षष्ठे मासि *adya ṣaṣṭhe māsi*, literally "today in the sixth month" ([Anuvāda-kalā](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri)). The modern pattern is the better understood of the two and the traditional one is the safer before a strict reader, so this is one more register choice.

Spellings of the Gregorian months vary, so pick one set; the Sanskrit Wikipedia page titles form a complete one. To convert eras, add 78 to a Śaka year (79 for January to March) or subtract 57 from a Vikrama year (56 early in the year). Those offsets rest on Wikipedia only ([Śaka](https://en.wikipedia.org/wiki/Indian_national_calendar), [Vikrama](https://en.wikipedia.org/wiki/Vikram_Samvat)). Templates for full dates are in [notes 08 §A5](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#a5-how-are-weekdays-months-dates-years-and-eras-written-and-what-do-modern-broadcasts-and-publications-do) and for time and duration in [notes 08 §A6](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#a6-how-are-clock-time-duration-age-ago-and-from--to-expressed).

### Metre

Sanskrit verse counts syllable weight, not stress. A syllable is **heavy** (guru) if its vowel is long, or if a short vowel is followed by two or more consonants, anusvāra or visarga; otherwise it is **light** (laghu) ([1.4.10](https://ashtadhyayi.com/sutraani/1/4/10), [1.4.11](https://ashtadhyayi.com/sutraani/1/4/11), [1.4.12](https://ashtadhyayi.com/sutraani/1/4/12); [Whitney §79](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II#79)). Weigh the line after sandhi and across word breaks, because joining changes both the count and the weights: *na asti* is light-heavy-light, *nāsti* is heavy-light. The last syllable of a line may usually count as either.

The everyday verse form is the **śloka**: four quarters of eight syllables. With L for light, G for heavy and x for either, the form that is always correct is:

| Quarter | Syllables 1–4 | Syllables 5–8 |
|---|---|---|
| 1 and 3 | free, but 2 and 3 not both light | L G G x |
| 2 and 4 | the same, and 2–4 not G L G | L G L x |

This is the *pathyā*, about 89% of 2,579 half-verses counted in four classical poets ([Macdonell App. II](https://archive.org/details/in.ernet.dli.2015.68144)). Four other endings, the *vipulās*, are allowed in quarters 1 and 3 under conditions on which the sources differ ([notes 08 §B3](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#b3-what-exactly-is-the-%C5%9Bloka-anu%E1%B9%A3%E1%B9%ADubh-pathy%C4%81-vipul%C4%81-and-constraints-per-position)). **When composing, produce only pathyā; when checking, accept the vipulās too**, or the checker will reject 11–17% of genuine half-verses.

Other metres are fixed strings of weights written in eight three-syllable groups. The notes tabulate 24 of them with their pauses ([notes 08 §B4](../research_notes/How%20to%20write%20correct%20Sanskrit/08_numerals_dates_metre.md#b4-what-are-the-patterns-and-caesuras-of-the-other-main-metres-and-of-%C4%81ry%C4%81)), and one family, *āryā*, counts syllable lengths instead. Checking metre is essentially solved: published tools identify clean verse at about 98–99%, for example 1,018 of 1,031 verses in one text ([Melnad, Goyal and Scharf 2015](https://www.sanskritlibrary.org/pub/sktsynOffprintMelnadetal.pdf)). Composing in metre is not, since it needs synonyms of known weight and free word order, and no source opened evaluates it.

## Modern usage: grammar will not tell you which word to use or how to recast the sentence

### New words are unsettled

Common modern things have between two and six competing Sanskrit names. The notes counted them in published translations and compared them with the official standard and Sanskrit Wikipedia ([notes 09 §3](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#3-how-are-new-words-foreign-names-and-untranslatable-words-handled)).

| English | Best supported | Competitors |
|---|---|---|
| computer | सङ्गणकम् *saṅgaṇakam* | *gaṇaka*, *kampyūṭara* |
| internet | अन्तर्जालम् *antarjālam* | *jālapuṭam*, which is the word in the official standard ([CSU pp. 79–82](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)) |
| website | जालपुटम् *jālapuṭam* | *jālasthala*, *jālasthāna* |
| telephone; mobile | दूरवाणी *dūravāṇī*; चलदूरवाणी *caladūravāṇī* | *dūrabhāṣa*; *jaṅgamadūrabhāṣa* |
| file; software | सञ्चिका *sañcikā*; तन्त्रांशः *tantrāṃśaḥ* | *phail* |
| government; hospital; bank | सर्वकारः *sarvakāraḥ*; चिकित्सालयः *cikitsālayaḥ*; वित्तकोषः *vittakoṣaḥ* | *praśāsana, śāsana*; *rugṇālaya* |
| email, car, video, democracy | no clear winner | |

The trap is *jālapuṭam*: "internet" in the official book, "website" in 155 of 187 lines of the largest modern translation set ([Sāmayik data](https://github.com/ayushbits/saamayik)). No authority can be appealed to yet. The government terminology commission listed its English–Hindi–Sanskrit glossaries as "work under progress" in 2023–24 ([annual report](https://web.archive.org/web/20250417201042/https://cstt.education.gov.in/sites/default/files/annual-report-2023-24..pdf)). So **every project needs its own fixed glossary**, with one Sanskrit word per English sense and the English word in brackets at first use, which is also what modern technical translators do.

Foreign common nouns may not simply be given Sanskrit endings: *\*kālejasya* "of the college" is rejected ([CSU pp. 74–75](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). Practice for software terms is to leave the English word undeclined and let a form of *iti* carry the case, as in *selection itīdam*. Names are different. The official standard wants them declined, which often means adding *-a* (लिङ्कनः *liṅkanaḥ* "Lincoln", डेविडः *ḍeviḍaḥ* "David"), or a declinable tail for awkward ones (मास्कोनगरम् *māskonagaram* "Moscow city") ([CSU pp. 66–76](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf)). Sanskrit Wikipedia instead keeps a bare final consonant in titles, as in काङ्ग्रेस् *kāṅgres* ([title rules](https://sa.wikipedia.org/wiki/विकिपीडिया:लेखस्य_शीर्षकम्)). Its rules for foreign sounds are the only published ones the notes found: spell by sound, use class nasals, use no dotted letters ([notes 09 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#4-how-are-english-and-other-foreign-sounds-spelled-in-sanskrit-devanagari)).

### English patterns and their Sanskrit shapes

| English | Sanskrit | Example or warning |
|---|---|---|
| a, the | nothing; *tad* "that" can do the work of "the" | [Perry §230](https://archive.org/details/cu31924011121690) |
| is doing | simple present | स पाठमधीते *sa pāṭham adhīte* "he is studying the lesson", not *\*adhīyāno 'sti* ([Apte §219](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)) |
| was doing, used to | present + *sma* | अहं ध्यायामि स्म *ahaṃ dhyāyāmi sma* ([Sāmayik](https://github.com/ayushbits/saamayik)) |
| can | *śak* + infinitive | अहं योद्धुं न शक्नोमि *ahaṃ yoddhuṃ na śaknomi* "I cannot fight" ([Sāmayik](https://github.com/ayushbits/saamayik)) |
| must | gerundive, doer in the instrumental | त्वयेदमध्येतव्यम् *tvayedam adhyetavyam* "you must study this" ([Apte §236](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)) |
| may, might | optative *syāt* | एवं स्यात् *evaṃ syāt* "it may be so" ([Apte §235](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)) |
| want to do; want someone to do | infinitive; a clause with *iti* or an optative | *\*tvāṃ gantum icchāmi* is wrong ([Apte §175](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)) |
| like | dative of the person + *rocate* | एतद् मह्यं न रोचते *etad mahyaṃ na rocate* "I don't like this" ([phrasebook](https://sanskritdocuments.org/doc_z_misc_major_works/daily.html)) |
| before; without doing | *yāvan na*; negative absolutive | सीतामदृष्ट्वा एव *sītām adṛṣṭvā eva* "without even seeing Sītā" ([Sāmayik](https://github.com/ayushbits/saamayik)) |
| each other | परस्परम् *parasparam*, unchanging | |
| not only … but also | *na kevalam … api tu* | |

Many sentences have to be recast before any table applies. "He got a fever" is तं ज्वरो जग्राह *taṃ jvaro jagrāha* "fever seized him", and "he broke his leg" is भग्नस्तस्य पादः *bhagnas tasya pādaḥ* "his leg is broken" ([Charudeva Shastri](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri)). The notes hold about 100 such mappings ([notes 09 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#6-how-is-each-english-construction-rendered)), plus greetings, polite forms and letter formats built on *bhavān* ([notes 09 §5](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#5-what-are-the-set-forms-for-greetings-politeness-address-and-letters)).

Two notes files treat "is doing" differently, and the sources explain why. File 05 reports that a participle with *āste* or *tiṣṭhati* expresses an action that *keeps on* ([Apte §145](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205)). File 09 reports that a participle with *asti* for a plain English progressive is wrong ([Apte §219](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205); [Charudeva Shastri](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri)). Both are right about different meanings, so the default for "is doing" is the simple present.

### Known errors make a ready checklist

Charudeva Shastri's list of learner errors traces most of them to thinking in Hindi: the participle progressive, instrumental or ablative for "for four days", an infinitive whose doer differs, *cet* at the head of a clause, genders copied from Hindi, singular for always-plural nouns such as *prāṇāḥ* "life" ([notes 09 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#7-what-typical-errors-appear-in-learners-and-machine-made-sanskrit)). Most can be caught by rule.

**Published modern text is not a clean model.** In the textbook part of the Sāmayik corpus the notes estimate that 17.6% of the "Sanskrit" lines contain Hindi function words, and 6,125 lines use a typed colon in place of visarga ([Sāmayik data](https://github.com/ayushbits/saamayik); the counts and the marker list are the notes' own). The radio addresses in the same corpus are the best sample of modern public prose, though rich in compounds and joined words.

## Which Sanskrit: the official simple standard is the better default for wide readership

The largest decision is not technical. Two respected positions define good modern Sanskrit differently, and a writer must choose.

| Point | Official simple standard (Central Sanskrit University) | Traditional teachers, chiefly Charudeva Shastri |
|---|---|---|
| Joining between words | none, except fused everyday forms such as नास्ति *nāsti*, तथापि *tathāpi*, कोऽपि *ko'pi* (p. 53) | freedom not to join is "extremely limited"; join except at pauses, vocatives and lists |
| Tense and mood | present, future, imperative, and optative above beginner level (pp. 28, 41–44) | no such limit; a 2024 critic attacks cutting ten tense-moods to four ([thread](https://groups.google.com/g/samvadah/c/9gxLRKvaP8A)) |
| Past | participle in *-tavat* or *-ta* (pp. 28, 38–40) | ग्रामं गतः *grāmaṃ gataḥ* "has gone" and ग्राममगच्छत् *grāmam agacchat* "went" are different statements |
| "You" | भवान् *bhavān* with a third-person verb (pp. 33–35) | no statement by Charudeva in the notes; the same critic objects to losing the second person "even when it is mandatory" |
| Two of something | avoid the dual: बालकद्वयमस्ति *bālakadvayam asti* "there is a pair of boys" (pp. 35–37) | dual required |
| Verbs outside the easy classes | noun + *karoti*: शयनं करोति *śayanaṃ karoti* for *śete* "lies down" (pp. 28, 45–50) | discouraged; *\*lajjāṃ karoti* for "is ashamed" is wrong, say लज्जाम् अनुभवति *lajjām anubhavati* |
| Voice, compounds | mostly active; established compounds only (pp. 55–58) | no compounds until trained |

Page numbers refer to [Saralamānakasaṃskṛtam, 3rd ed. 2025](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf); the right-hand column is [Anuvāda-kalā, 1956](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri). The official book insists that this is "simple Sanskrit, not simplified Sanskrit" (pp. 9–10): every form must still satisfy Pāṇini. Its own before-and-after pair shows the effect. The joined विद्यालयेऽस्मिन् ममाप्येकश्छात्रोऽध्ययनङ्करोति becomes विद्यालये अस्मिन् मम अपि एकः छात्रः अध्ययनं करोति *vidyālaye asmin mama api ekaḥ chātraḥ adhyayanaṃ karoti* "in this school a student of mine is studying" (p. 53).

One conflict between the notes files can now be settled. File 09 says the standard excludes the simple past tense *laṅ*; file 04, working from an older copy, says it is allowed at the advanced level for verbs without a prefix. I checked both editions. **Page 28 of the 2025 edition contains the same sentence as the older one**: the optative and, for verbs without a prefix, *laṅ* "can be used at the advanced level". The later discussion on pages 38–44 then recommends doing without it. Both files are right about different passages, and the working rule is: avoid *laṅ* by default, permit it for prefixless verbs in an advanced setting.

**For this project the evidence favours the official profile, with two amendments.** It targets exactly the goal stated for the project, comprehension by a non-specialist (p. 26). It has institutional standing, published rules and page numbers a test can cite. Modern public prose already follows part of it: in the prime minister's translated radio addresses *tvam*-type forms appear once and *bhavān*-type forms 228 times (the notes' count on [Sāmayik](https://github.com/ayushbits/saamayik)). It also shrinks the number of forms a reader must know. The first amendment follows Charudeva: never use noun + *karoti* for emotions. The second is a caution about the dual: "avoid" should mean rephrase, as the book itself does with *-dvayam* or with "we" in the plural (pp. 35–37). A plural noun for two things is still an error, since Speijer found only about three exceptions, all poetic ([§26](https://archive.org/details/SanskritSyntaxSpeijerOCR)).

What the evidence does not support is calling the traditional position mistaken. Charudeva describes classical prose accurately. If the readers are scholars, or the text is literary, the traditional profile is the right one, and the grammar underneath is the same. That suggests treating register as a setting with separate rules, not as a property of the language.

### "Anyone can understand it" cannot be met by Sanskrit alone

The 2011 census recorded **24,821** mother-tongue speakers ([Census C-16](https://censusindia.gov.in/nada/index.php/catalog/42458/download/46089/C-16_25062018.pdf)) and about 3.1 million people naming Sanskrit as a second or third language. The researcher who analysed those figures calls them "more aspirational than literal" ([McCartney 2022](https://edizionicafoscari.it/media/pdf/article/bhasha/2022/1/art-10.30687-bhasha-2785-5953-2022-01-007_d1wEIw4.pdf)). The official book says speakers of Indian languages can follow simple Sanskrit because sentence structure is shared (p. 24), but the notes found no controlled test of that claim. The realistic version of the goal, by the notes' inference, is a package: simple Sanskrit with words written apart, a gloss on each uncommon or coined word, and a full translation beside it. For readers with no Indian language, the translation does most of the work.

## What already exists: word-building is reusable, translation is weak, dictionary rights are the bottleneck

### Software

| Tool | What it does | Licence as stated | Known limits |
|---|---|---|---|
| [Vidyut](https://github.com/ambuda-org/vidyut) (Rust, Python bindings) | builds nouns, verbs, participles and derived words from a full specification; also sandhi, transliteration, metre and word splitting | MIT | no published accuracy figure; [open issues](https://github.com/ambuda-org/vidyut/issues) include *eka* not treated as a pronoun, wrong feminines in *-ikā*, and four errors in its sandhi rules; compounds only "moderate"; the packaged release dates from [January 2025](https://github.com/ambuda-org/vidyut/releases) |
| [Heritage Platform](https://gitlab.inria.fr/huet/Heritage_Platform) (INRIA) | declension, conjugation, sandhi, reader; full form tables as XML | data [LGPLLR](https://sanskrit.inria.fr/xml.html); no licence file found for the code | omits conditional and precative forms; does not derive nouns from roots |
| [Saṃsādhanī / SCL](https://github.com/samsaadhanii/scl) (Hyderabad) | analyser, generator, sandhi, parser and a **sentence generator** | [GPL v2](https://raw.githubusercontent.com/samsaadhanii/scl/master/COPYING) | needs ready-made feminine and derived stems |
| [sanskrit_parser](https://github.com/kmadathil/sanskrit_parser) | splitting and parsing | MIT | warns that over- and under-generation are "quite likely" |

**Vidyut is the strongest reusable part**: more than 2,000 of Pāṇini's rules, about 1.7 million snapshot tests and a permissive licence ([Prasad 2024](https://aclanthology.org/2024.iscls-1.7.pdf)). It takes root, tense, person and number as input and chooses none of them. The most relevant precedent is SCL's sentence generator. It takes a table of stems, features and kāraka relations and returns an inflected sentence, and the same table is the output of the group's parser ([Kulkarni and Pai 2019](https://aclanthology.org/W19-7501.pdf)). That is already the back half of the compiler described in this project. No published system links English to that table.

### How well machines translate and analyse

**Translation from English into Sanskrit is weak.** On one shared benchmark the best system scores 30.0 for Sanskrit against 58.1 for Hindi (chrF++, a character-overlap score out of 100), and in October 2026 a 2023 model was still in front ([NVIDIA and AI4Bharat](https://arxiv.org/pdf/2610.26006)). The best human rating found is 3.68 out of 5 ([IndicTrans2](https://arxiv.org/pdf/2305.16307)). An older rule-based system reports 99% correctness on short sentences, but on its authors' own sentences and with no shared test ([EtranS 2012](https://thesai.org/Downloads/SpecialIssueNo4/Paper_7-EtranS-A_Complete_Framework_for_English_To_Sanskrit_Machine_Translation.pdf)). Language models score well when *reading* Sanskrit into English ([Mitrasaṃgraha](https://arxiv.org/pdf/2601.07314)). **Nobody has published how often their forms are right when writing it**, which the notes call the most important missing measurement.

Analysis is better but not a judge. The best general model splits 90.1% of sentences in the main corpus perfectly; asked for splitting, dictionary form and grammar together it falls to 61–74%, and about half of the disagreements examined were faults or valid alternatives in the reference data ([Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)). The SCL parser matched its reference exactly on 1,350 of 1,858 sentences ([Kulkarni et al. 2020](https://aclanthology.org/2020.tlt-1.12.pdf)).

### Data and licences

| Resource | Size | Licence as stated | Caution |
|---|---|---|---|
| [Digital Corpus of Sanskrit](https://github.com/OliverHellwig/sanskrit) | 5.46 million analysed words | CC BY 4.0 | mostly verse; checked by one annotator |
| [Sāmayik](https://huggingface.co/datasets/acomquest/Saamayik) | about 53,000 English–Sanskrit pairs of modern prose | MIT | rights in the component texts may differ; needs cleaning |
| [BPCC](https://github.com/AI4Bharat/IndicTrans2) | 278,374 pairs | mined part CC0, human part CC BY 4.0 | about 244,000 are machine-mined |
| [AI4Bharat glossaries](https://github.com/AI4Bharat/Indic-Glossaries) | 130,042 English–Sanskrit entries | CC BY 4.0 | whether the upstream owners agreed is not stated |
| [SandhiKosh](https://raw.githubusercontent.com/sanskrit-sandhi/SandhiKosh/master/README.txt) | sandhi test set | "research purposes only" | keep out of a commercial product |
| [GRETIL texts](http://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_kAlidAsa-meghadUta.xml) | classical library | CC BY-NC-SA 4.0 in the files sampled | non-commercial |
| [Sangraha](https://arxiv.org/pdf/2403.06350) | 14.9 billion Sanskrit tokens | CC BY 4.0 | over 90% is machine-translated; not evidence of correct usage |

One source quoted in this report has a stricter notice. The spoken-Sanskrit phrasebook page forbids ingestion of its files into AI models without written permission ([notice](https://sanskritdocuments.org/doc_z_misc_major_works/daily.html)), so it may be cited but should not be loaded into a model.

### The Cologne dictionary licence

The three classic English-to-Sanskrit dictionaries exist as clean data from the Cologne project: [Apte](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml) (11,359 records), [Monier-Williams](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/mwe/mweheader.xml) (32,378) and [Borooah](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/bor/borheader.xml) (24,609). Two statements about their licence have been in circulation. The header inside each data file reserves all rights beyond **CC BY-NC-SA 3.0**, a non-commercial, share-alike licence, with copyright to The Sanskrit Library and Thomas Malten. The project's guide said **CC BY-SA 4.0**, which allows commercial use, until 4 December 2026 ([old version](https://raw.githubusercontent.com/sanskrit-lexicon/csl-guides/2f2a311e7c551bfbb08d91ff45d0ed165f2c564c/docs/users/downloads-and-data.md)), and the separate [Apte](https://github.com/sanskrit-lexicon/ApteES) and [Borooah](https://github.com/sanskrit-lexicon/BOR) repositories still say so.

**The evidence favours the non-commercial reading.** The project's own audit of 4 December 2026 found 35 of 46 dictionaries under CC BY-NC-SA 3.0 and none under CC BY-SA 4.0 ([survey](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/docs/LICENSE_SURVEY.md)), and the guide now tells users to follow each header ([current page](https://sanskrit-lexicon.github.io/csl-guides/users/downloads-and-data)). I re-read the Apte header and the survey on 22 December 2026 and they say this. The audit calls itself "not legal advice", and only written confirmation from the rights holders would settle it.

The books themselves date from 1851, 1877–81 and 1884, so their *text* is probably out of copyright. A new transcription from page scans would then avoid the question. That is reasoning from dates; the notes did not check authors' death dates or national terms. None of the three covers modern technology or administration, and no licensed digital copy of a modern spoken-Sanskrit dictionary was found.

## What this means for the compiler: the second half is computable, the first half is a judgement

The word "compiler" fits this problem in one direction only. Once someone has decided what an English sentence means and which Sanskrit words carry it, the route to correct Sanskrit is rule-governed. Deciding is not. Everything in this section is the notes' inference or mine from the evidence above, offered as options.

### What is mechanical, what is stored, what needs judgement

| Step | By rule | From a dictionary | Needs judgement |
|---|---|---|---|
| Understand the English | – | – | word sense, who "he" is, time and attitude, idiom |
| Recast the sentence | – | a table of about 100 patterns helps ([notes 09 §6](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#6-how-is-each-english-construction-rendered)) | "he got a fever" → "fever seized him" |
| Choose words | – | sense → word, with gender, stem, register, source | near-synonyms; modern terms with no settled name |
| Assign roles and cases | role → case; active → passive | case frame per verb sense and prefix ([notes 06 §4](../research_notes/How%20to%20write%20correct%20Sanskrit/06_karaka_case_usage.md#4-which-case-does-each-verb-take-government-table)) | which sense is meant; genitive relations |
| Agreement | person, number, gender, case | gender of every noun | mixed-gender groups (or avoid them) |
| Build word forms | endings, most stems, secondary suffixes | verb class, voice, connecting *i*, irregular stems, feminines | – |
| Compounds | joining, final-member changes, many bans | which compounds are established | whether the parts belong together in meaning |
| Order the words | default order, fixed positions | – | emphasis |
| Join sounds and write | everything except listed exceptions | original *r*, dual endings, prefix lists | whether to join between words |

Three consequences follow. **The dictionary is the main asset**: each word needs its sense, stem, gender, verb class and voice, case frame, register and a source. The engine should keep the choices it made, because recovering them from finished text means relying on an analyser that is fully right on only 61–74% of sentences. And wherever authorities disagree, the option nobody objects to is usually available: dative recipients, conditional in both halves of an unreal condition, long pronoun forms, *pathyā* verse, *-tama* ordinals.

### Three ways to build the front half

| Option | Strength | Cost |
|---|---|---|
| **Controlled English**: the writer uses restricted patterns and picks senses from a list | the most predictable and testable; meaning is confirmed by the person who knows it | limits what can be said; the writer must learn it |
| **Language model proposes, rules dispose**: a model turns free English into a table of roles, senses and tense, which rules check and a person can inspect | accepts ordinary English; errors are visible before any Sanskrit is produced | no published system or accuracy figure exists for this step; sense errors can pass every grammar check |
| **End-to-end translation**, then checking | least work to start | best scores into Sanskrit are low; a checker finds bad forms but not wrong meanings; nothing explains a choice |

The first two share an intermediate table, so they can be combined: begin with controlled input and widen it later. The evidence favours a visible intermediate meaning over end-to-end translation, because the published numbers for translation into Sanskrit are poor and there is no study of its errors. The best model for that table is the kāraka format of the Saṃsādhanī generator, which is published, grounded in the sūtras and readable by an existing parser ([Kulkarni and Pai 2019](https://aclanthology.org/W19-7501.pdf)). If exact meaning matters to readers, the table itself can be shipped with the text.

A caution about the popular claim that Sanskrit is an unambiguous language for computers. The 1985 article behind it praised the grammarians' technical paraphrase style, "this specific, unambiguous form of Sanskrit" ([Briggs](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/download/466/402)). Ordinary Sanskrit is ambiguous like any language: identical case endings are the main true error of the best analyser. **Sanskrit output will not carry meaning more exactly than the English did.**

### Options for the word-building half

Vidyut is MIT-licensed, fast and the most complete, with known bugs and no accuracy figure. SCL has the only sentence generator but is GPL v2, which affects a distributed product; calling it as a separate service or using it only for offline checks is less entangling, and that needs legal advice. Heritage offers full form tables under LGPLLR but omits some verb forms. Writing the inflection tables from scratch is feasible for the simple standard's small subset and gives full control, at the price of repeating work and testing. A mixed arrangement is also open: generate with one system and check against another.

Whichever is chosen, two warnings from the notes apply. Vidyut's sentence-level sandhi has four open rule bugs, and the project's own copy of its sandhi table (`data/vidyut/sandhi/rules.csv`) has two wrong rows, lines 1370 and 1371, and lacks the exceptions for *saḥ/eṣaḥ* and dual endings ([notes 02 §10](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#10-analysis-direction-ambiguity-when-sandhi-is-undone)). In the simple standard this hardly matters, since words are not joined; for verse or joined prose it does.

### Options for the dictionary

This is where the licence question bites, and none of the routes is complete by itself.

| Source | What it gives | Rights | Gap |
|---|---|---|---|
| Cologne files of Apte, Monier-Williams, Borooah | tens of thousands of English headwords with literary Sanskrit | non-commercial on the best reading | nothing modern; senses not structured for software |
| A new transcription of the same books from scans | the same text | probably free to use, by the age of the books | large typing and checking effort |
| AI4Bharat glossaries | 130,042 entries, including modern terms | CC BY 4.0 as stated; upstream consent unclear | quality and origin of each entry unknown |
| The case-frame and pattern tables in the notes | 253 verb entries, about 100 sentence patterns, each with a source | compiled from cited grammars | small; not ranked by frequency |
| Your own glossary, grown with the texts you write | exactly the fields needed, with a source and a reviewer per entry | yours | slow; needs a Sanskrit expert |

The notes rank a reviewed sense-to-word dictionary second among the gaps in existing work, just after the English-to-meaning step ([notes 10 §9](../research_notes/How%20to%20write%20correct%20Sanskrit/10_computational_landscape.md#9-which-published-gaps-matter-most-for-an-english-to-sanskrit-system)). A small own glossary checked against the other sources is the only route that is clean in both rights and quality, but its cost is a person's time, not code. **The licence choice should come first**, because entries copied from a non-commercial source are hard to remove later.

## What this means for the tokenizer: keep the surface text and treat words as an annotation

"Tokenizer" can mean two different tools, and they have different answers.

**A linguistic tokenizer** finds the words. For text the compiler wrote, the answer is already known and only has to be saved. For anyone else's text it is a guess, because joining is nearly deterministic and undoing it is not. One surface *ā* has six possible readings, and the single string *hāhākārāḥ* has 625 splits by the rules for *ā* alone ([Hellwig 2015](https://groups.google.com/group/sanskrit-programmers/attach/cb0e11432c862/ltc-004-hellwig.pdf?part=0.1)). In the project's rule table 578 of 859 results, 67%, have more than one source ([notes 02 §10](../research_notes/How%20to%20write%20correct%20Sanskrit/02_phonology_sandhi.md#10-analysis-direction-ambiguity-when-sandhi-is-undone)). Dictionaries and statistics tame this: with corpus probabilities the Heritage splitter ranks the right answer in its top three 98.3% of the time ([Krishnan and Kulkarni 2020](https://arxiv.org/pdf/2005.06383)).

**A model tokenizer** cuts text into units for a language model, and here the problem is cost. On parallel text, common tokenizers spend from 1.2 to 7.9 times as many tokens on Sanskrit as on English; GPT-4's spends 5.0 times ([tokenization-fairness data](https://raw.githubusercontent.com/AleksandarPetrov/tokenization-fairness/main/assets/tokenization_lengths_validated.csv)). Splitting sandhi first brought one experiment down to 1.62 tokens per word, but only about 87% of its junctions were right on a 500-sample check ([BHARATI 2026](https://arxiv.org/pdf/2607.23319)). **No published tokenizer was found that is sandhi-aware, fully reversible and shown to improve translation.**

The two needs meet in a layered representation, which the notes derive from the script and sandhi evidence:

| Level | Unit | Can the text be rebuilt exactly? |
|---|---|---|
| 0 | code points as received | yes |
| 1 | written syllables (akṣaras) | yes; one pattern finds them, tested on 16 strings ([notes 01 §8](../research_notes/How%20to%20write%20correct%20Sanskrit/01_script_orthography_unicode.md#8-what-is-an-akshara-and-how-is-text-segmented-into-aksharas)) |
| 2 | sounds, one SLP1 character each | yes for well-formed text |
| 3 | chunks between spaces | yes, if spaces are kept |
| 4 | words, and below them stem + ending | **no**: a guess that must point back to level 3 |

The central design choice is lossless versus normalising.

| Option | For | Against |
|---|---|---|
| Byte or character units | nothing to design; lossless; byte models hold the best published analysis scores ([Nehrdich et al.](https://arxiv.org/pdf/2409.13920)) | 2.6 times English on the same text |
| Akṣara units or akṣara sequences | lossless, no sandhi step; proposed for raw text ([n-akṣaras](https://arxiv.org/abs/2301.12969)) | tested for text reuse, not for language modelling |
| Learned subwords (BPE, SentencePiece) | standard tools; tokens per word fall to about 2 with vocabularies trained on Indian languages ([2025 study](https://arxiv.org/pdf/2506.17789)) | cuts ignore word and sandhi boundaries; lossless only relative to its own normalisation ([SentencePiece](https://raw.githubusercontent.com/google/sentencepiece/master/README.md)) |
| Split sandhi first, then subwords | shorter sequences; units match dictionary words | changes the text; about one junction in eight wrong in the experiment above; cannot be undone |
| Keep the surface, store splits beside it as annotation | lossless and word-aware; exact for the compiler's own output | more complex; unproven benefit |

If the readers are people and not models, the last option fits best, because it can never damage the text and it lets a reader see the split. If the aim is to train or feed a language model, measure before committing: no published evidence shows that word-aware units help translation into Sanskrit. For splitting other people's text the notes suggest a loop: generate candidates, keep those whose pieces are known inflected forms, re-join them and compare with the original. The last step is cheap and catches a whole class of errors.

One link between the two systems is worth using. The compiler can make its own output easy to tokenize by writing words apart, always writing the avagraha, and preferring the dot ं to an assimilated nasal between words. Those are also the choices that help human readers.

## How correctness could be tested without trusting the system that wrote it

A generator that is checked only by its own rules will confirm its own mistakes. Each layer therefore needs a second source.

| Layer | Independent evidence | What it cannot show |
|---|---|---|
| Spelling and encoding | Unicode's DoNotEmit list; code-point whitelist; round trip Devanagari ↔ SLP1 | whether the word exists |
| Word forms | compare two engines (Vidyut and Heritage or SCL) and inspect every disagreement; printed paradigms in the notes; attested forms in DCS | both may share an error or a gap |
| Sound joining | the examples printed by the Kāśikā and grammars; re-splitting; SandhiKosh for research use only | optional variants look like errors |
| Case and agreement | the 253-row verb table; the SCL parser applied to the output | the parser itself matches exactly on about 73% of sentences |
| Idiom | Charudeva's right/wrong pairs as a regression list ([notes 09 §7](../research_notes/How%20to%20write%20correct%20Sanskrit/09_modern_usage_english_mapping.md#7-what-typical-errors-appear-in-learners-and-machine-made-sanskrit)); the official book's checklist | whether the sentence is natural |
| Meaning | back-translation by a system that did not write it; a person who reads both languages | small losses that survive the round trip |
| Comprehension | ask real readers of the intended group what the text says | – |

Automatic translation scores are a poor target. Word order is free and one reference translation cannot cover the valid answers; seven human translations of one Sanskrit text agree with each other at only 25.2 BLEU, in the Sanskrit-to-English direction ([Mitrasaṃgraha](https://arxiv.org/pdf/2601.07314)). The notes recommend a small expert-rated English-to-Sanskrit set with errors labelled by type: sense, role, agreement, form, sandhi, idiom. **Nothing like it is published, so it would be the most valuable thing this project could add.** A useful early trial is to run the official book's before-and-after sentences and Charudeva's corrected pairs through the system, since both come with an authority's answer.

## Decisions only you can make

The research can inform these but not settle them. They are ordered by how much depends on them.

| Decision | Why it matters | What the evidence suggests |
|---|---|---|
| Who is the reader? | "Anyone" is not reachable by Sanskrit alone | school-level readers and speakers of Sanskrit-rich Indian languages, with gloss and translation for the rest |
| Which register? | decides joining, dual, "you", past tense, dictionary labels | the official simple standard with the two amendments above; a traditional profile if scholars or literature are the audience |
| Is the product commercial, and will it be distributed? | rules in or out the Cologne dictionaries, GRETIL, SandhiKosh and GPL code | if undecided, build only on MIT, CC0 and CC BY material and add the rest later |
| How free may the English be? | sets the size of the unsolved half | start controlled and widen |
| Who approves words and sentences? | no automatic test covers meaning or idiom | at least one competent Sanskrit reader for the glossary and the test set |
| Whose word for new things? | "internet", "email" and names have no agreed form | your own fixed list, with sources and the English in brackets |
| Is the tokenizer for people or for a language model? | the two lead to different designs | annotation over intact text for people; measured experiments for a model |
| Are verse, joined prose or old texts in scope? | they need the full sandhi and metre machinery | leave them out of a first version |
| Which house style? | six spelling choices, digits, punctuation, month names | the "write" column in the script section |

## Open questions and unverified points that matter

### Where the notes disagree with each other

| Point | Files | Resolution |
|---|---|---|
| Does the simple standard allow the imperfect *laṅ*? | 04 says at advanced level; 09 says no | settled above from p. 28 of the book: avoided by default, allowed for prefixless verbs at the advanced level |
| Is there an official guide to simplified Sanskrit? | 01 and 02 found none; 09 found one | 09 is right |
| Participle + "be" for continuous action | 05 allows, 09 forbids | different meanings: "keeps on doing" against "is doing" |
| "Two years ago" with *pūrvam* | 08 attests it, 09 quotes a teacher rejecting it | unresolved; modern usage against traditional idiom |
| ऑ and ऍ | 01 leaves them out of its permitted set; 09 cites a rule allowing them in titles | not Sanskrit letters, tolerable in foreign names only |
| Corpus counts of participle against finite past | 05 says none exist; 04 supplies them | use the counts in 04 |
| Three details inside file 02: *dur-* as a trigger of ṇ, *m* before a labial, the root *vraj* | Whitney against Pāṇini | both positions are recorded there; following Pāṇini is consistent with the rest of the rules |
| Yes/no questions | 07 prefers *api* or *kim* first; 09 shows a final *vā* in the spoken phrasebook | register: written against conversational |

### What was not verified

The most consequential gap is that **no measurement exists of how correct machine-written Sanskrit is**, by any system. After that come these. No accuracy figure is published for Vidyut. No controlled study shows who understands simple Sanskrit, and no current count of Sanskrit students was found. The notes' counts of preferred variants come from the Digital Corpus of Sanskrit, which is mostly verse, so what modern prose prefers is largely unmeasured, including dative against genitive for recipients. The case-frame table is not ranked by frequency.

Several sources were read at one remove. The Heritage engine was read as source code and not run. Apte, Kale and Charudeva Shastri were partly read from damaged scans, so an example should be checked against the page before it is reprinted. Era offsets rest on Wikipedia, and the rules for the *vipulā* verse endings reach the notes through secondary summaries. Hastings's 2003 study, Charudeva's *Vāgvyavahārādarśa* and all government Sanskrit glossaries were not opened.

Some things have no rule at all in any source opened: "too … to", passives such as "was laughed at", punctuation beyond the danda, decimals and percentages, e-mail conventions. The procedures the notes propose, including the order of sandhi steps, the akṣara pattern and the limits on compounds and absolutives, are reasoned from sources and have not been tested on a corpus. Finally, the licence statements here are what the files say, not legal advice.

New papers may close some of this soon. A conference in January 2027 lists work on generating technical terms in Sanskrit with language models and on a new lexicon ([programme](https://iscls.github.io/papers.html)).

## Conclusion

The research turns one large question into two of very different kinds. How to form, join and arrange Sanskrit words was answered by the traditional grammarians, and much of the answer is already in open software. How to say a modern English sentence in Sanskrit that a particular reader will follow has not been answered, by grammarians, committees or machines. A project that spends its effort on the first will rebuild what exists. One that spends it on a sourced dictionary, a visible statement of meaning and a small test set judged by people will be working on the part that is missing.

It also changes what a first milestone should prove. A few dozen everyday sentences, with a glossary someone has approved, words written apart, and both the intended meaning and the translation shown, would test every hard assumption in this report: that the register is readable, that the case frames are right, and that readers understand what was meant. If those readers stumble, no amount of grammar will repair it, and it is far cheaper to learn that before anything larger is built.
