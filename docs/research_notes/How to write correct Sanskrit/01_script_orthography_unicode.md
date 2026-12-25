# How Sanskrit is written: Devanagari script, spelling conventions, punctuation and digital encoding

Conventions in these notes. Examples are given as Devanagari / *IAST* / `SLP1`. "§" is the section number of the grammar cited. "OCR" means I read a machine-scanned text whose English is legible but whose Devanagari is partly garbled, so I restored the Devanagari from the roman text next to it. Pāṇini's rules and the Kāśikā examples were read in the ashtadhyayi.com data. Unicode facts are from version 18.0 (September 2026) unless another version is named. Examples not attributed to a source are my own applications of the cited rule. Items marked "computed" were checked by running the Unicode 18 data files, Python's `unicodedata` (Unicode 17) or the published mapping tables through a throwaway check.

## 1. What is the full letter inventory for Sanskrit, with code points, and which Devanagari letters are not used in Sanskrit?

### Takeaway

Classical Sanskrit needs 13 or 14 vowels, 33 consonants, anusvāra, visarga, a rare candrabindu, the virāma and the avagraha, plus danda, double danda, ten digits, the abbreviation sign and om. Every one of these is a single code point in U+0900–U+097F. ळ, the jihvāmūlīya and upadhmānīya signs, and the accent marks are only needed for Vedic or for special editions. Nukta letters, short e/o and candra e/o should never appear in generated Sanskrit.

### Cited Findings

**Vowels**

Each vowel has an independent letter (used when no consonant precedes it) and, except for *a*, a dependent sign. Code points are from the [Unicode Devanagari chart](https://www.unicode.org/charts/PDF/U0900.pdf); IAST and SLP1 values are from [Wikipedia's comparison table](https://en.wikipedia.org/wiki/Devanagari_transliteration) and [Scharf & Hyman, Appendix B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf).

| IAST | SLP1 | Letter | Code | Sign | Code | With क |
|---|---|---|---|---|---|---|
| a | a | अ | 0905 | (inherent) | – | क |
| ā | A | आ | 0906 | ा | 093E | का |
| i | i | इ | 0907 | ि | 093F | कि |
| ī | I | ई | 0908 | ी | 0940 | की |
| u | u | उ | 0909 | ु | 0941 | कु |
| ū | U | ऊ | 090A | ू | 0942 | कू |
| ṛ | f | ऋ | 090B | ृ | 0943 | कृ |
| ṝ | F | ॠ | 0960 | ॄ | 0944 | कॄ |
| ḷ | x | ऌ | 090C | ॢ | 0962 | कॢ |
| ḹ | X | ॡ | 0961 | ॣ | 0963 | कॣ |
| e | e | ए | 090F | े | 0947 | के |
| ai | E | ऐ | 0910 | ै | 0948 | कै |
| o | o | ओ | 0913 | ो | 094B | को |
| au | O | औ | 0914 | ौ | 094C | कौ |

- Long ḹ "has no real occurrence" ([Whitney §10f](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I), [§23a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II)); it is "merely a grammatical invention" ([Max Müller 1870, §6, OCR](https://archive.org/details/sanskritgrammarf00mluoft)). An encoder must accept it because grammatical texts list it.
- The inherent vowel: a consonant letter written alone is read with *a*; any vowel sign replaces that *a*; virāma removes it ([Max Müller §§14–15, OCR](https://archive.org/details/sanskritgrammarf00mluoft)). क = *ka*, कि = *ki*, क् = *k*.
- An independent vowel letter can also stand inside a word when two vowels are in hiatus: प्रउग / *prauga* / `prauga`, तितउ / *titau* / `titau` ([Max Müller §13, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).

**Consonants**

Code points from the [Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf); the order is the native order, which is also dictionary order ([Whitney §§5, 7](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)). Format: letter code *iast* `slp1`.

| Class | Unvoiced | Unvoiced aspirate | Voiced | Voiced aspirate | Nasal |
|---|---|---|---|---|---|
| Velar | क 0915 *k* `k` | ख 0916 *kh* `K` | ग 0917 *g* `g` | घ 0918 *gh* `G` | ङ 0919 *ṅ* `N` |
| Palatal | च 091A *c* `c` | छ 091B *ch* `C` | ज 091C *j* `j` | झ 091D *jh* `J` | ञ 091E *ñ* `Y` |
| Retroflex | ट 091F *ṭ* `w` | ठ 0920 *ṭh* `W` | ड 0921 *ḍ* `q` | ढ 0922 *ḍh* `Q` | ण 0923 *ṇ* `R` |
| Dental | त 0924 *t* `t` | थ 0925 *th* `T` | द 0926 *d* `d` | ध 0927 *dh* `D` | न 0928 *n* `n` |
| Labial | प 092A *p* `p` | फ 092B *ph* `P` | ब 092C *b* `b` | भ 092D *bh* `B` | म 092E *m* `m` |

| Group | Letters |
|---|---|
| Semivowels | य 092F *y* `y`, र 0930 *r* `r`, ल 0932 *l* `l`, व 0935 *v* `v` |
| Sibilants | श 0936 *ś* `S`, ष 0937 *ṣ* `z`, स 0938 *s* `s` |
| Aspirate | ह 0939 *h* `h` |
| Vedic only | ळ 0933 *ḻ* `L` |

- ळ replaces ड between vowels in some Vedic schools, and ळ्ह replaces ढ ([Whitney §5a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I), [§54](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II); [Max Müller p. 4 n. 1, OCR](https://archive.org/details/sanskritgrammarf00mluoft)). SLP1 gives ळ्ह its own letter, `|` ([Scharf & Hyman, App. B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf)). Example: ईळे / *īḻe* / `ILe` for ईडे *īḍe* (Whitney §54).
- Letter counts differ by what is counted. Macdonell counts 48 ([§4, OCR](https://archive.org/details/in.ernet.dli.2015.367471)); Max Müller counts 50, with 37 consonants and 13 vowels ([§5, OCR](https://archive.org/details/sanskritgrammarf00mluoft)). The letters themselves are not in dispute.
- Letter names are the sound plus *-kāra*: अकार *akāra*, ककार *kakāra*. The letter र is called *repha* ([Whitney §18](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I); [Max Müller §12, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).

**Signs that attach to or follow a syllable**

| Sign | Code | Name | IAST | SLP1 | Rule |
|---|---|---|---|---|---|
| ं | 0902 | anusvāra | ṃ | M | Follows a vowel. See section 3. |
| ः | 0903 | visarga | ḥ | H | Follows a vowel. See section 4. |
| ँ | 0901 | candrabindu (anunāsika) | m̐ | ~ | Nasalised vowel, or nasalised य ल व. See section 3 for न् before ल. |
| ् | 094D | virāma | (none) | (none) | Removes the inherent *a*. |
| ऽ | 093D | avagraha | ' | ' | Marks an elided *a*. See section 4. |

- Sources for this table: [Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf), [Whitney §§11, 16](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I), [§§67–73](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II), [Scharf & Hyman App. B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf).
- Anusvāra always belongs to the preceding vowel and can never begin a syllable ([Monier-Williams 1877, §6, OCR](https://archive.org/details/practicalgrammar00moniuoft)).
- The ICANN label rules state the same well-formedness as machine rules: a vowel sign or virāma must follow a consonant (with optional nukta); anusvāra, visarga and candrabindu must follow a vowel letter, a consonant or a vowel sign; an independent vowel may not follow virāma ([ICANN Devanagari LGR, 2022](https://www.icann.org/sites/default/files/lgr/rz-lgr-5-devanagari-script-26may22-en.html)).

**Punctuation, digits, om**

- । 0964 danda, ॥ 0965 double danda, ॰ 0970 abbreviation sign, ॐ 0950 om, digits ०–९ 0966–096F ([Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf)).
- Digits in order: ० १ २ ३ ४ ५ ६ ७ ८ ९. They are place-value digits used as in Europe: २५ = 25 ([Whitney §17](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).

**Signs an encoder must accept but a Classical generator should not emit**

- Jihvāmūlīya ᳵ U+1CF5 (before क ख) and upadhmānīya ᳶ U+1CF6 (before प फ) ([Vedic Extensions chart](https://www.unicode.org/charts/PDF/U1CD0.pdf)). Manuscripts and printed texts "in general make no account of them" and write visarga ([Whitney §69](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II)). Max Müller and Monier-Williams also call them obsolete or rare ([Max Müller §7, OCR](https://archive.org/details/sanskritgrammarf00mluoft); [Monier-Williams §8b, OCR](https://archive.org/details/practicalgrammar00moniuoft)). Their general category is Lo (letter), not a mark ([UnicodeData](https://www.unicode.org/Public/UCD/latest/ucd/UnicodeData.txt)).
- Ardhavisarga U+1CF2 and U+1CF3, whose use the chart says is not limited to Vedic ([Vedic Extensions chart](https://www.unicode.org/charts/PDF/U1CD0.pdf)).
- Accents: U+0951 is named UDATTA but the chart says it is mostly used for svarita; U+0952 is anudātta ([Unicode chart](https://www.unicode.org/charts/PDF/U0900.pdf)). U+1CDA is the double svarita. Other tone marks, visarga marks and nasal signs are in U+1CD0–U+1CFF ([Vedic Extensions](https://www.unicode.org/charts/PDF/U1CD0.pdf)), and Sāmaveda number marks and spacing candrabindus are in U+A8E0–U+A8FF ([Devanagari Extended](https://www.unicode.org/charts/PDF/UA8E0.pdf)).
- Pluta (extra-long vowel) is written with the digit ३ after the vowel: आ३ ([Whitney §78](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II)). A tokenizer must therefore not assume a digit after a letter is always a number.
- A Vedic sign for compulsory anusvāra before sibilants, ह or र is described as read "gṃ" ([Wikner, *A Practical Sanskrit Introductory*, p. 63](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)).

**Devanagari letters not used for Sanskrit**

The [Unicode chart annotations](https://www.unicode.org/charts/PDF/U0900.pdf) assign these to other languages:

| Characters | Assigned to |
|---|---|
| 093C ़ nukta; 0958–095F क़ ख़ ग़ ज़ ड़ ढ़ फ़ य़ | Nukta extends the alphabet to new letters (Hindi, Urdu sounds) |
| 0929 ऩ, 0931 ऱ, 0934 ऴ | Transcribing Dravidian; ऱ also Marathi |
| 090D ऍ, 0911 ऑ, 0945 ॅ, 0949 ॉ, 0972 ॲ | Candra vowels (English sounds, Marathi) |
| 0904 ऄ, 090E ऎ, 0912 ऒ, 0946 ॆ, 094A ॊ | Short e and o: Awadhi, Kashmiri, Bihari, Dravidian transcription |
| 093A, 093B, 094F, 0956, 0957, 0973–0977 | Kashmiri, Bihari languages |
| 0955, 0979 | Avestan transliteration |
| 0978, 097A–097F | Marwari, Marathi, Sindhi, Limbu |
| 094E | Prishthamatra e, a historic variant |
| 0953, 0954 | Must not be used with Devanagari; listed as "Discouraged" in [DoNotEmit.txt](https://www.unicode.org/Public/UCD/latest/ucd/DoNotEmit.txt) in favour of 0300 and 0301 |

- Disagreement: the ICANN rules list Sanskrit among the reference languages for U+0945 ॅ (candra e sign) ([ICANN LGR](https://www.icann.org/sites/default/files/lgr/rz-lgr-5-devanagari-script-26may22-en.html)). Whitney's and Macdonell's alphabets have no such vowel ([Whitney §5](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I); [Macdonell §4, OCR](https://archive.org/details/in.ernet.dli.2015.367471)). I follow the grammars.

### Inferences

- Generator whitelist for Classical Sanskrit: 0901–0903, 0905–090C, 090F, 0910, 0913–0928, 092A–0930, 0932, 0935–0939, 093D–0944, 0947, 0948, 094B–094D, 0950, 0960–0970, and space. Add 0933 for ळ. Anything else in the block signals foreign words, Vedic, or an error.
- A lossless tokenizer should accept and pass through every code point, but flag those outside the whitelist.

### Gaps

- I found no corpus counts of how often candrabindu, ॠ or ऌ occur in real Classical text.
- The ICANN rules' reason for tying U+0945 to Sanskrit is not explained in the part I read.

## 2. How are conjuncts encoded and shaped, what does an extended grapheme cluster cover, and what encoding errors occur?

### Takeaway

A conjunct is always encoded as consonant + virāma + consonant in spoken order; the font chooses the shape. ZWJ and ZWNJ change only appearance and never the sound. Since Unicode 15.1 (2023) an extended grapheme cluster no longer breaks after a virāma that joins two Devanagari consonants, so it is now close to an akshara, but it still differs in three cases. NFC and NFD do not alter any normal Sanskrit Devanagari text, and they also do not repair the visually identical wrong encodings, so a separate repair table is needed.

### Cited Findings

**Encoding rules** ([Unicode Core Specification ch. 12, §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/))

1. Dead consonant = consonant + U+094D. A cluster is a chain of dead consonants ending in a live one: क्ष = 0915 094D 0937. Ligatures are not encoded as characters.
2. Text is stored in spoken order. The sign ि is stored after its consonant or cluster, although it is drawn to the left of the whole cluster (rule R15): त्रि = 0924 094D 0930 093F.
3. Never write consonant + virāma + independent vowel, or consonant + virāma + vowel sign, for a normal syllable. क् + इ is कि.
4. Rendering falls back in this order: conjunct ligature, half form, visible virāma. The code points stay the same. Whether a font forms the conjunct cannot be told from the text ([W3C, Devanagari gap analysis](https://www.w3.org/TR/deva-gap/)).
5. र before a consonant (र + ् + C) is drawn as repha, a hook above the cluster's base (rules R2, R4): अर्क / *arka* / `arka`, दीर्घ / *dīrgha* / `dIrGa`. Repha goes to the right of any other top mark: अर्कं ([Whitney §14](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I); [Max Müller §17, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).
6. र after a consonant (C + ् + र) is drawn as a stroke at the foot of the letter (rule R6): प्र *pra*, ग्र *gra*, त्र *tra*, ट्र *ṭra*, श्र *śra*.
7. र + ु and र + ू have special shapes: रु, रू (rule R14).
8. र followed by the vowel ṛ is stored as 0930 0943, रृ. It may look like repha above ऋ, but the standard says it must not be stored as र + virāma + ऋ (Table 12-6). Example: निरृति / *nirṛti* / `nirfti`. The older grammars describe only the look: ṛ "retains its initial form, and the r is written over it" ([Max Müller §13, OCR](https://archive.org/details/sanskritgrammarf00mluoft); [Whitney §14d](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
9. Mark order: consonant, nukta, virāma or vowel sign, then anusvāra/visarga/candrabindu, then accent last (rules R9, R10).

**Special ligatures to expect in fonts**

- क्ष *kṣa* (0915 094D 0937) and ज्ञ *jña* (091C 094D 091E) have shapes in which the parts are not recognisable ([Whitney §13g](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)). They are still plain sequences and must be tokenized as k+ṣ and j+ñ.
- Others in the standard's sample table include क्क क्त क्र ङ्क ञ्ज द्घ द्द द्ध द्ब द्भ द्म द्य द्व ट्ट ट्ठ त्त त्र न्न श्र ह्म ह्य ह्ल ह्व हृ स्त्र ([Core Spec Table 12-5](https://www.unicode.org/versions/latest/core-spec/chapter-12/)).
- Up to five consonants can stand in one cluster: र्त्स्न्य *rtsnya*, as in कार्त्स्न्य / *kārtsnya* / `kArtsnya` ([Whitney §15](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I); [Max Müller §16, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).
- Printers may use a visible virāma to avoid an awkward cluster, e.g. लिड्‌भिः / *liḍbhiḥ* / `liqBiH` ([Whitney §11a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)); Max Müller says the same of युङ्‌क्ते for युङ्क्ते ([§18, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).

**ZWNJ and ZWJ** ([Core Spec §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/))

| Sequence | Result | Sound |
|---|---|---|
| क + ् + ष | ligature क्ष | kṣa |
| क + ् + ZWNJ (200C) + ष | visible virāma क्‌ष | kṣa |
| क + ् + ZWJ (200D) + ष | half form क्‍ष | kṣa |
| र + ् + ZWJ | eyelash ra (used for Marathi) | r |

- ZWJ and ZWNJ "correspond to nothing either visual or linguistic" ([Scharf & Hyman p. 32](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)).
- A current Sanskrit digitisation project tells proofreaders not to encode ZWJ for typographic differences because it does not change the phonetics ([Ambuda proofing guide](https://ambuda.org/proofing/help/complete-guide)).
- They are the one thing a transliteration round trip loses: CLDR says Indic-to-Latin rules are reversible "with the exception of the ZWJ and ZWNJ" ([CLDR transliteration guidelines](https://cldr.unicode.org/index/cldr-spec/transliteration-guidelines)). The labels for the two joiners in that page's example table appear to be swapped compared with the Core Specification; follow the Core Specification.

**Extended grapheme clusters (UAX #29)**

- Default rules relevant here: no break before Extend or ZWJ (GB9), no break before a SpacingMark (GB9a), and the conjunct rule GB9c ([UAX #29](https://www.unicode.org/reports/tr29/)).
- History of GB9c. Before 15.1 a cluster ended after virāma, so क्ष counted as two. Version 15.1 added GB9c for Devanagari and five other scripts ([UAX #29 rev. 43](https://www.unicode.org/reports/tr29/tr29-43.html)). Version 18.0 restated it as `\p{InCB=Linker} \p{InCB=Extend}* × \p{InCB=Consonant}` ([UAX #29 rev. 49](https://www.unicode.org/reports/tr29/)). On my reading both wordings give the same result for ordinary Sanskrit clusters.
- The Linker for Devanagari is 094D. In Unicode 18 the signs 1CF5 and 1CF6 are also Linkers, so they join to the next consonant. InCB=Consonant covers 0915–0939, 0958–095F and 0978–097F. ZWJ is InCB=Extend; ZWNJ is not ([DerivedCoreProperties 18.0](https://www.unicode.org/Public/UCD/latest/ucd/DerivedCoreProperties.txt)).
- Which marks attach: ा ि ी ो ौ and ः are SpacingMark; ु ू ृ ॄ ॢ ॣ े ै ् ं ँ and the accents are Extend. All attach to the left ([GraphemeBreakProperty](https://www.unicode.org/Public/UCD/latest/ucd/auxiliary/GraphemeBreakProperty.txt)). Avagraha, dandas, digits, om and independent vowels start a new cluster.
- The official test file includes क्त, क्‍त with ZWJ and क्त्य as single clusters ([GraphemeBreakTest](https://www.unicode.org/Public/UCD/latest/ucd/auxiliary/GraphemeBreakTest.txt)).
- UAX #29 says aksharas are not fully covered by the default rules and that tailoring may depend on script, language or font ([UAX #29](https://www.unicode.org/reports/tr29/)). W3C calls the orthographic syllable the basic unit of Devanagari and says a visible virāma splits it ([W3C Devanagari requirements](https://www.w3.org/International/ilreq/devanagari/)).

**Cluster versus akshara** (computed with the 18.0 rules)

| Text | Extended grapheme clusters | Written aksharas |
|---|---|---|
| तत्त्वम् | त · त्त्व · म् | त · त्त्वम् |
| कार्त्स्न्यम् | का · र्त्स्न्य · म् | का · र्त्स्न्यम् |
| वाक्‌छेते (with ZWNJ) | वा · क्‌ · छे · ते | वा · क्‌छे · ते |
| प्रउगम् | प्र · उ · ग · म् | प्र · उ · गम् |
| रामः | रा · मः | रा · मः |

So the differences are: a word-final dead consonant is its own cluster; ZWNJ forces a break; and any library built on data before 15.1 breaks after every virāma.

**Normalization**

- The only Devanagari letters with decompositions are 0929, 0931, 0934 and 0958–095F ([UnicodeData](https://www.unicode.org/Public/UCD/latest/ucd/UnicodeData.txt), computed). 0958–095F are composition exclusions, so NFC also splits them: क़ becomes 0915 093C ([CompositionExclusions](https://www.unicode.org/Public/UCD/latest/ucd/CompositionExclusions.txt)). None of these is a Sanskrit letter.
- Combining classes: nukta 7, virāma 9, 0952 = 220, 0951 = 230; vowel signs, anusvāra and visarga are 0 ([UnicodeData](https://www.unicode.org/Public/UCD/latest/ucd/UnicodeData.txt)). So normalization reorders 0951 0952 to 0952 0951, but does not fix an accent typed before an anusvāra (computed).
- Roman text is where normalization matters. ā ī ū ṛ ṝ ḷ ḹ ṃ ṁ ḥ ṅ ñ ṭ ḍ ṇ ś ṣ ḻ all have single code points in NFC; r̥ r̥̄ l̥ l̥̄ and m̐ never do (computed). Always normalize roman input to one form before table lookup.

**Wrong encodings that look right**

The Core Specification lists these under "do not use" (Tables 12-1 to 12-3), and [DoNotEmit.txt](https://www.unicode.org/Public/UCD/latest/ucd/DoNotEmit.txt) gives them in machine-readable form. NFC leaves all of them unchanged (computed for अ+ा and ए+े).

| Wrong | Right |
|---|---|
| 0905 093E (अ + ा) | 0906 आ |
| 0930 094D 0907 (र् + इ) | 0908 ई |
| 0909 0941 (उ + ु) | 090A ऊ |
| 090F 0947 (ए + े) | 0910 ऐ |
| 0905 094B or 0906 0947 | 0913 ओ |
| 0905 094C or 0906 0948 | 0914 औ |
| C + 094D + 093E, with or without ZWJ (half form + ा), e.g. त् + ा | the full consonant, 0924 त |
| 0915 094D 0937 094D 093E | 0915 094D 0937 क्ष |

**Other errors worth repairing or flagging**

- `|` typed for danda and `:` typed for visarga. The Indic NLP Library converts both, and deletes ZWJ, ZWNJ and the soft hyphen ([indic_normalize.py](https://github.com/anoopkunchukuttan/indic_nlp_library/blob/master/indicnlp/normalize/indic_normalize.py)). It changes `:` after any character in the block, so a real colon after Devanagari would be corrupted.
- Two single dandas (0964 0964) typed for ॥; W3C says to use U+0965 ([W3C](https://www.w3.org/International/ilreq/devanagari/)). NFKC does not merge them (computed).
- ॐ spelled out during conversion. The common_maps authors warn that mapping ॐ to letters can corrupt sandhi ([common_maps](https://github.com/indic-transliteration/common_maps)).

### Inferences

- A lossless tokenizer should keep the original string, segment on code points, and store ZWJ/ZWNJ as "display" tokens with no sound value. Stripping them is safe for meaning but not for exact round trip.
- र्‍ (with ZWJ) in a Sanskrit file is likely a Marathi keyboard artefact.
- Repair order for input: NFC, DoNotEmit table, danda and visarga repair by context, then validity check with the rules in section 8.
- The generator should emit neither ZWJ nor ZWNJ by default.

### Gaps

- I found no published statistics on how common each encoding error is in Sanskrit corpora. The list above comes from standards and normalizer source code.
- Whether common fonts draw every Sanskrit cluster properly was not tested.

## 3. When is anusvāra written and when the class nasal (parasavarṇa)?

### Takeaway

Inside a word, write the class nasal before a stop (अङ्कित, not अंकित) and anusvāra only before श ष स ह. At word end before a consonant, both are correct by Pāṇini 8.4.59, and most printed books use anusvāra throughout. Final म् stays म् before a vowel and at a pause. Many printed Indian books use the dot for every nasal, so a reader must accept both spellings and a generator must pick one.

### Cited Findings

**The rules**

| Situation | Result | Rule | Example |
|---|---|---|---|
| Word-final म् + any consonant | ं | [8.3.23](https://ashtadhyayi.com/sutraani/8/3/23) | कुण्डं हसति / *kuṇḍaṃ hasati* / `kuRqaM hasati` |
| Word-final म् + vowel | म् stays and joins | [8.3.23](https://ashtadhyayi.com/sutraani/8/3/23) (does not apply) | किमत्र / *kimatra* / `kimatra` |
| Word-final म् at pause | म् stays | [Macdonell §10, OCR](https://archive.org/details/in.ernet.dli.2015.367471) | अहम् / *aham* / `aham` |
| Word-internal न् or म् + sibilant, ह or non-nasal stop | ं | [8.3.24](https://ashtadhyayi.com/sutraani/8/3/24) | यशांसि / *yaśāṃsi* / `yaSAMsi` |
| Word-internal म् or न् + semivowel or nasal | unchanged | [8.3.24](https://ashtadhyayi.com/sutraani/8/3/24) | गम्यते / *gamyate* / `gamyate` |
| That internal ं + stop or semivowel | class nasal, **required** | [8.4.58](https://ashtadhyayi.com/sutraani/8/4/58) | शङ्किता / *śaṅkitā* / `SaNkitA` |
| Word-final ं + stop or semivowel | class nasal, **optional** | [8.4.59](https://ashtadhyayi.com/sutraani/8/4/59) | तं कथम् or तङ्कथम् / *taṃ katham*, *taṅkatham* / `taM kaTam`, `taNkaTam` |

- Class nasal by following letter: ङ् before क ख ग घ; ञ् before च छ ज झ; ण् before ट ठ ड ढ; न् before त थ द ध; म् before प फ ब भ म. The Kāśikā's internal examples are शङ्किता, उञ्छिता, कुण्डिता, नन्दिता, कम्पिता ([8.4.58](https://ashtadhyayi.com/sutraani/8/4/58)).
- Since श ष स ह have no class nasal, anusvāra stays: वंश / *vaṃśa* / `vaMSa`, सिंह / *siṃha* / `siMha`, हंस / *haṃsa* / `haMsa`, धनूंषि / *dhanūṃṣi* / `DanUMzi` ([Max Müller §11, OCR](https://archive.org/details/sanskritgrammarf00mluoft); [Monier-Williams §6a, f, OCR](https://archive.org/details/practicalgrammar00moniuoft)).
- Before word-initial र only anusvāra is possible: तं रक्षति / *taṃ rakṣati* / `taM rakzati` ([Max Müller §10, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).
- Before word-initial य ल व, either anusvāra or a nasalised semivowel written with candrabindu ([Monier-Williams §7, OCR](https://archive.org/details/practicalgrammar00moniuoft); [Whitney §213](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- Exception: सम् before राज् keeps म्: सम्राट्, साम्राज्यम् ([8.3.25](https://ashtadhyayi.com/sutraani/8/3/25)).
- Before ह्म, म् may stay: किम् ह्मलयति ([8.3.26](https://ashtadhyayi.com/sutraani/8/3/26)).
- न् + ल gives nasalised ल्: महाँल्लुनाति / *mahām̐llunāti* ([8.4.60](https://ashtadhyayi.com/sutraani/8/4/60)); in print त्रीँल्लोकान् ([Whitney §206](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- Word-final न् is not replaced by anusvāra, except before च छ ट ठ त थ, where a sibilant is inserted: भवांश्चरति / *bhavāṃś carati* / `BavAMScarati` ([Monier-Williams §6d, OCR](https://archive.org/details/practicalgrammar00moniuoft); [8.3.7](https://ashtadhyayi.com/sutraani/8/3/7)).

**What authorities say about the shorthand dot inside words**

| Position | Source |
|---|---|
| अंकित for अङ्कित and कंपित for कम्पित are written "to save trouble, incorrectly" | [Macdonell §10, OCR](https://archive.org/details/in.ernet.dli.2015.367471) |
| "Slovenly and undesirable habit" of manuscripts and some printed texts; most printed texts write the nasal stop, except for an assimilated final *m* | [Whitney §73b](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II) |
| "Often" done "for the sake of more expeditious writing"; pronunciation unaffected | [Max Müller §8, OCR](https://archive.org/details/sanskritgrammarf00mluoft) |
| "Substitute anusvāra … sometimes used, for shortness" | [Monier-Williams §6b, OCR](https://archive.org/details/practicalgrammar00moniuoft) |

**What they say about word end before a stop**

| Position | Source |
|---|---|
| Prefer anusvāra always. The class nasal hides which word was meant: ताञ्जयति can be *tām jayati* "conquers her" or *tān jayati* "conquers them" | [Max Müller §77, OCR](https://archive.org/details/sanskritgrammarf00mluoft) |
| Anusvāra "generally used" between words (गृहं जगाम) but less usual where a prefix joins its verb (सञ्चय) | [Monier-Williams §60, OCR](https://archive.org/details/practicalgrammar00moniuoft) |
| Class nasal is the theory; editions generally write anusvāra | [Whitney §213](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III) |

**At a pause.** Macdonell calls अहं for sentence-final अहम् wrong ([§10, OCR](https://archive.org/details/in.ernet.dli.2015.367471)) and Monier-Williams calls it "less correctly" done ([§6c, OCR](https://archive.org/details/practicalgrammar00moniuoft)). Max Müller prints the dot at a pause throughout his own grammar "for the sake of brevity", but says it is pronounced *m*; he also reports that the Kaumāra grammarians allow anusvāra there ([§§8, 78, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).

**What editions do**

- Indological printed editions tend to write the class nasal inside simple words (कान्त, अङ्कित) but anusvāra where a prefix or compound member ends in *m* (संदेश, अस्तंगमित). This is one scholar's impression, posted as a question ([Buchholz, INDOLOGY list 2023](https://list.indology.info/pipermail/indology/2023-November/058446.html)).
- Poona and Benares editions write anusvāra everywhere between words; Nirnaya Sagar prints and lithographs use it even inside words, as in दंड ([Witzel, INDOLOGY list 1996](https://list.indology.info/pipermail/indology/1996-February/004154.html)). In the same thread von Simson argues for standardising on Pāṇini ([von Simson 1996](https://list.indology.info/pipermail/indology/1996-February/004013.html)).
- A modern teaching site treats संगः = सङ्गः, संजयः = सञ्जयः, संन्यासः = सन्न्यासः and संबन्धः = सम्बन्धः as the same word in two spellings ([learnsanskrit.org](https://learnsanskrit.org/guide/core/anusvara-and-visarga/)).
- The Monier-Williams dictionary uses the class nasal before stops but not before semivowels ([Wikner p. 64](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)).
- Library romanization converts anusvāra before a stop to the class nasal ([Library of Congress table, note 3](https://www.loc.gov/catdir/cpso/romanization/sanskrit.pdf)).

### Inferences

- न् before ल looks like the main source of candrabindu in Classical text, since every other use found here is optional or Vedic.
- Prefixes such as सम् count as separate *padas*, so सङ्गच्छति and संगच्छति are both licensed by 8.4.59. This explains the edition practice reported by Buchholz.
- Suggested generator default: (1) class nasal inside words; (2) anusvāra at word end before every consonant; (3) म् before vowels and at pause; (4) for सम् + stop and compounds, choose one and keep it. I would choose the class nasal inside a written word (सङ्गच्छति, सम्बन्ध) and anusvāra across a space.
- For search and comparison, fold both spellings to one key: replace anusvāra before a stop with the class nasal. Do not fold it before श ष स ह र. Keep the original, because the fold cannot be undone.

### Gaps

- Macdonell §42 describes how common the class nasal is in European editions, but the key word is lost in both scans I read.
- No published house style from a major Indian publisher was opened. The evidence on Poona, Benares and Nirnaya Sagar is from one list post.
- The DHARMA project transliteration guide and the Heidelberg edition guidelines were blocked by bot checks and not read.

## 4. What are the spelling choices for visarga before sibilants, doubling, tattva/tatva, and avagraha?

### Takeaway

Before श ष स write visarga (रामः शेते); the doubled sibilant (रामश्शेते) is equally grammatical and is noted especially in South Indian manuscripts. Do not double consonants after र. Spell double consonants by etymology: तत्त्व, सत्त्व, महत्त्व, दत्त्वा. Write one avagraha for an elided *a* after *e* or *o*; the double avagraha is optional and best avoided.

### Cited Findings

**Visarga before different sounds**

| Next sound | Written | Rule | Example |
|---|---|---|---|
| Pause | ः | [8.3.15](https://ashtadhyayi.com/sutraani/8/3/15) | रामः / *rāmaḥ* / `rAmaH` |
| क ख प फ | ः in practice; ᳵ ᳶ allowed | [8.3.37](https://ashtadhyayi.com/sutraani/8/3/37), [Whitney §170](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III) | रामः करोति / *rāmaḥ karoti* / `rAmaH karoti` |
| च छ | श् | [8.3.34](https://ashtadhyayi.com/sutraani/8/3/34) | रामश्च / *rāmaśca* / `rAmaSca` |
| ट ठ | ष् | [8.3.34](https://ashtadhyayi.com/sutraani/8/3/34) | रामष्टीकते / *rāmaṣṭīkate* / `rAmazwIkate` |
| त थ | स् | [8.3.34](https://ashtadhyayi.com/sutraani/8/3/34) | रामस्तत्र / *rāmastatra* / `rAmastatra` |
| Hard stop + sibilant (त्स, क्ष) | ः stays | [8.3.35](https://ashtadhyayi.com/sutraani/8/3/35) | पुरुषः त्सरुः / *puruṣaḥ tsaruḥ* / `puruzaH tsaruH` |
| श ष स | ः **or** same sibilant | [8.3.36](https://ashtadhyayi.com/sutraani/8/3/36) | वृक्षः शेते or वृक्षश्शेते / *vṛkṣaḥ śete*, *vṛkṣaśśete* / `vfkzaH Sete`, `vfkzaSSete` |
| Sibilant + hard stop (स्थ) | ः may also drop | [vārttika on 8.3.36](https://ashtadhyayi.com/sutraani/8/3/36) | वृक्षाः स्थातारः or वृक्षा स्थातारः |

- Before sibilants visarga is the prevalent spelling. Manuscripts, especially South Indian ones, "not infrequently" write the sibilant, and European editors generally use visarga ([Whitney §172](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- For dropping visarga before sibilant + hard stop, editions are "greatly at variance" ([Whitney §173a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- Some fixed words keep a sibilant before क and प: नमस्कार / *namaskāra* / `namaskAra`, वाचस्पति / *vācaspati* / `vAcaspati` ([Whitney §171](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)). Take these from a lexicon.
- र् is never doubled; the first drops and the vowel lengthens: पुना रमते / *punā ramate* / `punA ramate` ([Whitney §179](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).

**Doubling after र (and ह)**

- Pāṇini allows but does not require it: अर्कः or अर्क्कः ([8.4.46](https://ashtadhyayi.com/sutraani/8/4/46)). He records Śākalya's view that there is never doubling ([8.4.51](https://ashtadhyayi.com/sutraani/8/4/51)).
- Manuscripts and older Indian editions have कार्य्य, अर्त्थ, दीर्ग्घ; in later ones "the duplication is universally omitted" ([Whitney §228](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)). Lanman, writing in 1908, says nobody condemns an editor for leaving it out ([Lanman in Hertel's *Panchatantra*, HOS 11, p. xxxviii, OCR](https://archive.org/details/panchatantra00unkngoog)).
- When the double letter belongs to the word's formation it is correct, though often written single: कार्त्तिकेय, वार्त्तिक ([Whitney §228c](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).

**tt before v, and similar**

- Manuscripts almost always write दत्वा for दत्त्वा and तत्व for तत्त्व ([Whitney §232](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)). Optional loss of one of two like consonants after a consonant is covered by [8.4.65](https://ashtadhyayi.com/sutraani/8/4/65).
- Correct etymological spellings: तत्त्व / *tattva* / `tattva` (*tat* + *tva*), दत्त्वा / *dattvā* / `dattvA` (*dat* + *tvā*) ([Whitney §232](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).

**छ after a vowel**

- Required च्छ after a short vowel ([6.1.73](https://ashtadhyayi.com/sutraani/6/1/73)): इच्छति / *icchati* / `icCati`, and in compounds, स्वच्छाया. Also after a long vowel inside a word ([6.1.75](https://ashtadhyayi.com/sutraani/6/1/75)): म्लेच्छति / *mlecchati* / `mlecCati`. Optional after a word-final long vowel: कुटीच्छाया or कुटीछाया ([6.1.76](https://ashtadhyayi.com/sutraani/6/1/76)).
- Write च्छ, not छ्छ. Some manuscripts have छ्छ ([Whitney §227](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- श after a stop may become छ: वाक् शेते or वाक्छेते ([8.4.63](https://ashtadhyayi.com/sutraani/8/4/63)).

**Avagraha**

- Main use: initial अ is absorbed after a word ending in ए or ओ ([6.1.109](https://ashtadhyayi.com/sutraani/6/1/109)): अग्नेऽत्र / *agne'tra* / `agne'tra`; सोऽब्रवीत् / *so'bravīt* / `so'bravIt`.
- In printed texts, especially European ones, it is used only for this. In manuscripts its use varies ([Whitney §16a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)). "Most editions" use it this way ([Max Müller §20, OCR](https://archive.org/details/sanskritgrammarf00mluoft)).
- If the absorbed syllable had anusvāra: सो ऽंशुमान् or सों ऽशुमान् ([Whitney §16b](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- Double avagraha ऽऽ "sometimes" marks an initial आ merged into a preceding long ā ([Kale §13a, OCR](https://archive.org/details/HigherSanskritGrammarKale7thEdition); [Monier-Williams §10a, OCR](https://archive.org/details/practicalgrammar00moniuoft)). Example: सा ऽऽस्ते for सा + आस्ते ([learnsanskrit.org](https://learnsanskrit.org/guide/devanagari/numerals-and-punctuation/)).
- Calcutta prints sometimes use a single ऽ to show a merged ā, as in तथाऽपि, usually written तथापि ([Monier-Williams §10a, OCR](https://archive.org/details/practicalgrammar00moniuoft)). Lanman advises against avagraha for merged vowels, since no letter was elided ([HOS 11, p. xxxviii, OCR](https://archive.org/details/panchatantra00unkngoog)).
- Space before avagraha differs. Whitney prints ते ऽब्रुवन् with a space ([§16a](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)); the Kāśikā data prints अग्नेऽत्र without one ([6.1.109](https://ashtadhyayi.com/sutraani/6/1/109)). A 2017 Unicode list discussion says print normally shows no visible space there ([Unicode list](https://www.unicode.org/mail-arch/unicode-ml/y2017-m02/0023.html)).
- Transliteration: one apostrophe per avagraha, so ऽऽ is two ([Library of Congress table, note 4](https://www.loc.gov/catdir/cpso/romanization/sanskrit.pdf)).

### Inferences

- Generator defaults: visarga before all sibilants; never drop it before sibilant + stop; no doubling after र; etymological तत्त्व, सत्त्व, महत्त्व, दत्त्वा; च्छ; single avagraha without a space; no ऽऽ.
- Rule 8.4.65 applies after a consonant. It therefore licenses कार्तिकेय beside कार्त्तिकेय, but not तत्व for तत्त्व, where the *tt* follows a vowel.
- सत्त्व (*sat* + *tva*) and महत्त्व (*mahat* + *tva*) follow the same pattern as तत्त्व.
- Reader equivalences to accept: ः श = श्श; र्C = र्CC; त्त्व = त्व; ऽऽ or ऽ = merged vowel. The त्त्व/त्व case is unsafe to reverse blindly, because some words truly have single त्व (e.g. the suffix in देवत्व, or त्वम्).

### Gaps

- I did not open a source that states the derivation of सत्त्व or महत्त्व in so many words.
- The claim about South Indian printing today is Whitney's statement about manuscripts. I found no current survey.

## 5. Where are spaces written after sandhi?

### Takeaway

The common printed convention has one rule: after sandhi, put a space only after a word that ends in a vowel, anusvāra or visarga; otherwise join it to the next word. Compounds are always solid. Scholarly and beginners' books may also split after a final consonant by showing a virāma. Traditional manuscripts have no spaces at all. Spacing never changes the sound, so it should be a display setting applied after sandhi.

### Cited Findings

**Four conventions**

| Convention | Rule | Example |
|---|---|---|
| A. Continuous (manuscripts) | No spaces; a sentence is an unbroken chain of syllables ([Whitney §9a–b](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I); [Macdonell §16, OCR](https://archive.org/details/in.ernet.dli.2015.367471)) | अहंरुद्रेभिर्वसुभिश्चराम्यहम् |
| B. Common print | Join words "except after words ending in a vowel, anusvara or visarga" ([Wikner p. 83](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)) | अहं रुद्रेभिर्वसुभिश्चराम्यहम् |
| C. Virāma-split | Space wherever words can be split without changing their sound, using virāma ([Whitney §9d](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)) | अहं रुद्रेभिर् वसुभिश् चराम्य् अहम् |
| D. Roman | Words fully separated ([Whitney §9e](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)) | *ahaṃ rudrebhir vasubhiś carāmy aham* |

- An independent statement of B: include a space after a word that ends in a vowel if the next word starts with a consonant; this has been the common Devanagari print form since about 1800. Example: सुरैर्ब्रह्मर्षिभिश्चैव श्रुत्वा यदभिपूजितम्; in form C, सुरैर् ब्रह्मर्षिभिश् चैव ([Shreevatsa R., samskrita list 2019](https://groups.google.com/g/samskrita/c/S4cb2Sn4yO4)).
- Western practice goes further, separating words "so far as this can be done without changing the mode of writing them" ([Whitney §9c](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- A space is not a pause. The final still takes its sandhi form before the next word: रामो गच्छति, not रामः गच्छति ([Shreevatsa R. 2019](https://groups.google.com/g/samskrita/c/S4cb2Sn4yO4)). The pause form is used only where the speaker really stops ([Kale §13, OCR](https://archive.org/details/HigherSanskritGrammarKale7thEdition)).

**The case for and against splitting with virāma**

- Traditional position: virāma belongs only at the end of a sentence or clause ([Max Müller §19, OCR](https://archive.org/details/sanskritgrammarf00mluoft); [Wikner p. 83](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)).
- Lanman argues the other side: writing तमपि or तम् अपि is "simply a question of the habits of the scribes", since both sound the same. He notes that the 1889 Bombay *Mahābhārata* added spaces the 1878 one lacked, that S. P. Pandit's *Atharvaveda* splits freely with virāma, and that good manuscripts sometimes mark word division too ([HOS 11, pp. xxxv–xxxviii, OCR](https://archive.org/details/panchatantra00unkngoog)).
- Where two vowels have merged, words cannot be separated without changing the text; the split can only be marked ([Lanman, HOS 11, p. xxxviii, OCR](https://archive.org/details/panchatantra00unkngoog)).
- For roman text, ISO 15919 guidance recommends separating words written continuously in the original "provided they do not share a common character" ([Stone, ISO 15919 options](https://web.archive.org/web/20160418005418/http://homepage.ntlworld.com/stone-catend/trioprc.htm)).

**Sandhi in modern use**

- In modern living use sandhi "is often simply ignored where the clearness of expression might suffer" ([Lanman 1908, p. xxxix, OCR](https://archive.org/details/panchatantra00unkngoog)). Shreevatsa R. likewise describes it as optional between words in prose and required in verse ([2019](https://groups.google.com/g/samskrita/c/S4cb2Sn4yO4)).

### Inferences

Decision table for convention B, applied to the text after sandhi:

| Left word ends in | Right word begins with | Write | Example |
|---|---|---|---|
| vowel | consonant | space | रामो गच्छति / *rāmo gacchati* / `rAmo gacCati` |
| ं or ः | consonant | space | वनं गच्छति / *vanaṃ gacchati* / `vanaM gacCati` |
| vowel | vowel, hiatus kept | space | त आगताः / *ta āgatāḥ* / `ta AgatAH` |
| ए or ओ | elided अ | no space, avagraha | तेऽपि / *te'pi* / `te'pi` |
| vowel | vowel, merged | one written word | नास्ति / *nāsti* / `nAsti` |
| vowel turned to य् or व् | vowel | join | इत्यपि / *ityapi* / `ityapi` |
| consonant | vowel | join | वनमत्र / *vanamatra* / `vanamatra` |
| consonant | consonant | join | रामश्च / *rāmaśca* / `rAmaSca` |
| compound member | compound member | join | राजपुरुषः / *rājapuruṣaḥ* / `rAjapuruzaH` |

- "त आगताः" follows from the rule that such hiatus remains after the *s* or *y* drops ([Whitney §133](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_III)).
- Offer three output modes: B (default), C (for learners), and no-sandhi "simple" mode with full word spacing and pause forms.
- A space-delimited chunk is not a word. The tokenizer needs a chunk level (between spaces) and a word level (after sandhi splitting).
- Whether a virāma at the end of a chunk marks a sentence end or only convention C cannot be decided locally.

### Gaps

- I did not find a published style guide from a simple-Sanskrit organisation, so the third mode rests on list discussion and general description.
- No quantitative data on how often each convention is used today.

## 6. How are danda, verse numbers, western punctuation, hyphens, quotation, abbreviations and digits used?

### Takeaway

Use । at the end of a sentence or half-verse and ॥ at the end of a verse or paragraph, with verse numbers in Devanagari digits between two ॥. Quotation is marked by the word इति after the quoted words, so quote marks are optional. Commas, question marks and quote marks are modern additions that many current books accept.

### Cited Findings

**Danda and double danda**

- । marks the end of a half-verse or sentence; ॥ marks the end of a verse or paragraph ([Macdonell §9, OCR](https://archive.org/details/in.ernet.dli.2015.367471); [Wikner p. 63](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf); [Whitney §16d](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- Use U+0964 and U+0965 for these in all the main Indian scripts; they are not Devanagari-only ([Core Spec §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/)).
- In manuscripts, a clause that ended in a consonant could be closed by the virāma alone, with । kept for clauses ending in a vowel ([Monier-Williams §9, OCR](https://archive.org/details/practicalgrammar00moniuoft)). Prose scribes also used danda between clauses, and usage was inconsistent ([Lanman, HOS 11, pp. xxvi–xxvii, OCR](https://archive.org/details/panchatantra00unkngoog)).

**Verse layout and numbering**

- At the end of a verse ॥ is often written twice with the number between: ॥२०॥ ([Whitney §16d](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- W3C gives the typical sequence as double danda, space, number, double danda: ॥ १॥ ([W3C](https://www.w3.org/International/ilreq/devanagari/)).
- Layout for a two-line verse, following these rules (Bhagavadgītā 1.1, quoted from memory and not checked against an edition; it shows layout only):

```
धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः ।
मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय ॥ १॥
```

**Spacing around danda**

- W3C reports two styles: no space before and one after, or a space on both sides with no line break before the danda. A danda must not begin a line ([W3C](https://www.w3.org/International/ilreq/devanagari/)).

**Western punctuation**

- Modern texts use `!`, `,` and quote marks ([learnsanskrit.org](https://learnsanskrit.org/guide/devanagari/numerals-and-punctuation/)). Hindi and similar languages use comma and full stop, while danda is the more traditional sign ([Core Spec §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/)).
- An early Indian example: the 1904 Nirnaya Sagar *Brahmasūtra* edition used dashes, single quote marks for citations, and parentheses for references ([Lanman, HOS 11, p. xxvi, OCR](https://archive.org/details/panchatantra00unkngoog)).
- ISO 15919 keeps Latin punctuation unchanged and converts Indic digits to 0–9 ([Stone, ISO 15919 notes](https://web.archive.org/web/20160418005419/http://homepage.ntlworld.com/stone-catend/trinotes.htm)).

**Quotation**

- इति stands after the quoted words and is "the Sanskrit equivalent of inverted commas". There is no separate indirect speech: अश्वेन गच्छामि इति वदति / *aśvena gacchāmi iti vadati* / `aSvena gacCAmi iti vadati`, "'I am going by horse,' he says" or "He says that he is going by horse" ([Wikner p. 75](https://sanskritdocuments.org/learning_tutorial_wikner/wikner-rm.pdf)). With sandhi: गच्छामीति वदति.

**Hyphens**

- In digitised books it appears at line ends and between compound members ([Ambuda proofing guide](https://ambuda.org/proofing/help/complete-guide)). Editors of texts for learners have marked compound members with dots, strokes or hyphens ([Lanman, HOS 11, pp. xxxvi, xxxix, OCR](https://archive.org/details/panchatantra00unkngoog)).

**Abbreviations**

- ॰ (U+0970) shows that part of a word is left out and must be supplied: वीरसेनसुतस् ॰तम् ॰तेन, that is, *-sutam*, *-sutena* ([Whitney §16c](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)); गतम् ॰तेन for गतेन ([Macdonell §9, OCR](https://archive.org/details/in.ernet.dli.2015.367471)).

**Digits**

- Devanagari digits work positionally: १८९४ = 1894 ([Whitney §17](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)); १९४७ = 1947 ([learnsanskrit.org](https://learnsanskrit.org/guide/devanagari/numerals-and-punctuation/)).

### Inferences

- Generator defaults: prose sentence → space + । ; paragraph end or verse end → ॥; half-verse → ।; verse number in Devanagari digits; इति for reported speech without quote marks. Allow `?` and `,` as an option for modern prose.
- Use U+00A0 (no-break space) before । in final layout so that it cannot start a line, and strip it on input.
- Tokenizer: treat ॥ number ॥ as one verse-number unit with three parts.
- Do not confuse ॰ U+0970 with the digit ० U+0966 or with a degree sign.

### Gaps

- No authority was found that fixes one spacing style for danda in Sanskrit; W3C describes practice, mainly for Hindi and Marathi.
- Use of `?` in Sanskrit prose was not confirmed in a grammar.

## 7. What are the exact transliteration mappings, which are lossless, and why does computational work use SLP1?

### Takeaway

Use SLP1 inside the program and IAST or Devanagari at the edges. SLP1 and WX give each basic sound one ASCII character, so decoding never has to look ahead. IAST, ISO 15919, HK, ITRANS and Velthuis all confuse *a+i* with *ai* and *a+u* with *au* unless a separator is added, and HK and Velthuis have further clashes. The ambiguity of stop + *h* is harmless, because that sequence does not occur in Sanskrit.

### Cited Findings

**Mapping table**

Values from the [common_maps tables](https://github.com/indic-transliteration/common_maps), cross-checked with [Wikipedia's comparison table](https://en.wikipedia.org/wiki/Devanagari_transliteration). SLP1 is confirmed in [Scharf & Hyman App. B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf). ITRANS alternatives are from the [ITRANS chart](https://www.sanskritdocuments.org/processing_tools/itrans_short.txt).

| Deva | IAST | ISO 15919 | SLP1 | HK | ITRANS | Velthuis | WX |
|---|---|---|---|---|---|---|---|
| अ | a | a | a | a | a | a | a |
| आ | ā | ā | A | A | A, aa | aa | A |
| इ | i | i | i | i | i | i | i |
| ई | ī | ī | I | I | I, ii | ii | I |
| उ | u | u | u | u | u | u | u |
| ऊ | ū | ū | U | U | U, uu | uu | U |
| ऋ | ṛ | r̥ | f | R | RRi, R^i | .r | q |
| ॠ | ṝ | r̥̄ | F | RR | RRI, R^I | .rr | Q |
| ऌ | ḷ | l̥ | x | lR | LLi, L^i | .l | L |
| ॡ | ḹ | l̥̄ | X | lRR | LLI, L^I | .ll | LY |
| ए | e | ē (or e) | e | e | e | e | e |
| ऐ | ai | ai | E | ai | ai | ai | E |
| ओ | o | ō (or o) | o | o | o | o | o |
| औ | au | au | O | au | au | au | O |
| ं | ṃ | ṁ | M | M | M, .n | .m | M |
| ः | ḥ | ḥ | H | H | H | .h | H |
| ँ | m̐ | m̐ | ~ | ~ | .N | ~m | z |
| ऽ | ' | ’ | ' | ' | .a | .a | Z |
| क ख ग घ ङ | k kh g gh ṅ | k kh g gh ṅ | k K g G N | k kh g gh G | k kh g gh ~N | k kh g gh "n | k K g G f |
| च छ ज झ ञ | c ch j jh ñ | c ch j jh ñ | c C j J Y | c ch j jh J | ch Ch j jh ~n | c ch j jh ~n | c C j J F |
| ट ठ ड ढ ण | ṭ ṭh ḍ ḍh ṇ | ṭ ṭh ḍ ḍh ṇ | w W q Q R | T Th D Dh N | T Th D Dh N | .t .th .d .dh .n | t T d D N |
| त थ द ध न | t th d dh n | t th d dh n | t T d D n | t th d dh n | t th d dh n | t th d dh n | w W x X n |
| प फ ब भ म | p ph b bh m | p ph b bh m | p P b B m | p ph b bh m | p ph b bh m | p ph b bh m | p P b B m |
| य र ल व | y r l v | y r l v | y r l v | y r l v | y r l v | y r l v | y r l v |
| श ष स ह | ś ṣ s h | ś ṣ s h | S z s h | z S s h | sh Sh s h | "s .s s h | S R s h |
| ळ | ḻ | ḷ | L | L | L | L | lY |

- SLP1 extras: `Z` jihvāmūlīya, `V` upadhmānīya, `|` ळ्ह, `.` danda, `-` hyphen; `/` udātta, `\` anudātta, `^` svarita after the vowel; `3` pluta ([Scharf & Hyman App. B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf)). Double danda is `..` in [common_maps](https://github.com/indic-transliteration/common_maps).
- Library of Congress romanization uses ṃ, m̐, ḻ for ळ, ẖ for jihvāmūlīya and ḫ for upadhmānīya ([LoC table 2012](https://www.loc.gov/catdir/cpso/romanization/sanskrit.pdf)).
- Whitney writes *āi*, *āu* for ऐ औ, *ç* for श, and two anusvāra letters ([Whitney §5](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I), [§73](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II)); older roman texts need their own table.

**Disagreements between sources on the schemes**

- WX: Scharf & Hyman say it has no provision for ṝ and ḹ and use `L` for ऌ ([p. 37](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)); [Wikipedia](https://en.wikipedia.org/wiki/WX_notation) gives `Q` for ṝ and `LY` for ḹ. common_maps has yet another form for ḹ. Use Wikipedia's and treat these two letters as uncertain.
- HK: Scharf & Hyman list ṝ = q and ḹ = E ([pp. 36–45](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)), against the usual RR and lRR in [Wikipedia](https://en.wikipedia.org/wiki/Harvard-Kyoto) and common_maps.

**Ambiguities**

| Clash | Schemes | Real example | Remedy |
|---|---|---|---|
| ai = ऐ or अ+इ; au = औ or अ+उ | IAST, ISO, HK, ITRANS, Velthuis | प्रउग *prauga* (a+u) against प्रौढ *prauḍha* (au) ([Scharf & Hyman pp. 43–44](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)) | Write *praüga* with diaeresis ([same](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)); ISO inserts a colon ([Stone, notes](https://web.archive.org/web/20160418005419/http://homepage.ntlworld.com/stone-catend/trinotes.htm)) |
| kh, th … = aspirate or stop + h | All except SLP1 and WX | None: *h* never follows a consonant in Sanskrit ([Scharf & Hyman pp. 43–44](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)) | None needed |
| ḷ = ऌ in IAST, ळ in ISO | IAST against ISO | ईळे is *īḻe* (IAST), *īḷe* (ISO) ([Wikipedia comparison](https://en.wikipedia.org/wiki/Devanagari_transliteration)) | Declare the scheme; never guess per word |
| ṛ = ऋ in IAST, ड़ in ISO | IAST against ISO | Only matters for mixed Hindi text ([Wikipedia comparison](https://en.wikipedia.org/wiki/Devanagari_transliteration)) | Declare the scheme |

- HK is unambiguous for conversion to Devanagari apart from ai/au in hiatus ([Wikipedia, Harvard-Kyoto](https://en.wikipedia.org/wiki/Harvard-Kyoto)); see the computed result below for further clashes that are possible in principle.
- ISO 15919 has two anusvāra modes: always ṁ, or class nasal before stops. The strict mode excepts an anusvāra that comes from final *m* by sandhi ([Stone, options](https://web.archive.org/web/20160418005418/http://homepage.ntlworld.com/stone-catend/trioprc.htm)). Any mode that writes the class nasal loses the original spelling (संगः and सङ्गः both become *saṅgaḥ*).
- ISO states that its transliterations are case-insensitive ([Stone, notes](https://web.archive.org/web/20160418005419/http://homepage.ntlworld.com/stone-catend/trinotes.htm)). SLP1, HK, ITRANS and WX are case-sensitive, so never lowercase them.

**Collision test** (computed from the common_maps tables: every single letter and every pair of the 53 letters, looking for two different sequences with the same spelling)

| Scheme | Clashes found, ignoring aspirates and क्ष/ज्ञ |
|---|---|
| SLP1, WX | none |
| IAST, ISO | ai, au |
| ITRANS | ai, au; sh = श or स्+ह |
| HK | ai, au; RR = ॠ or ऋ+ऋ; lR = ऌ or ल्+ऋ; lRR = ॡ or ल्+ॠ |
| Velthuis | ai, au; aa, ii, uu = long vowel or two short ones; .rr = ॠ or ऋ+र; .ll = ॡ or ऌ+ल |

**Why SLP1**

- One ASCII character per Devanagari letter "eases reverse transliteration" ([Wikipedia comparison](https://en.wikipedia.org/wiki/Devanagari_transliteration)).
- Its designers aimed to encode phonetics, not graphics. Devanagari has two shapes for each vowel and an inherent *a* that must be cancelled, so neighbouring sounds are not neighbouring characters ([Scharf & Hyman pp. 113–115](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)).
- With accents and other modifiers SLP1 is not strictly prefix-free: "Nor does it satisfy the Fano condition" ([Scharf & Hyman App. B](https://www.sanskritlibrary.org/pub/SLP1LiesAppendixB.pdf)). This does not affect unaccented text.
- Tools: vidyut-lipi supports many schemes and is open source ([docs](https://docs.rs/vidyut-lipi/latest/vidyut_lipi/)).

**Devanagari ↔ SLP1 rules**

1. Consonant + vowel sign → consonant letter + vowel letter: कि → `ki`.
2. Consonant with no sign and no virāma → add `a`: क → `ka`.
3. Consonant + virāma → consonant only: क् → `k`.
4. Independent vowel → vowel letter: प्रउग → `prauga`; औ → `O`.
5. Reverse: a vowel after a consonant becomes a sign, any other vowel becomes an independent letter, and a consonant not followed by a vowel gets a virāma.

These follow from the inherent-vowel rules in [Core Spec §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/).

### Inferences

- SLP1 round trip is exact for well-formed Sanskrit Devanagari without ZWJ, ZWNJ or non-Sanskrit letters. To be lossless for any input, keep those in a side channel (position and code point) or keep the source string.
- One Devanagari spelling is not in sound order: in त्रीँल्लोकान् the candrabindu is stored after the vowel, while SLP1 marks nasalised *l* as `l~`. A character-by-character converter gives `trI~llokAn`; the phonetic form is `trIl~lokAn`. Pick one and convert back by the same rule.
- Three character clashes need care in mixed text. SLP1 `.` is danda, so a real full stop needs escaping. SLP1 `|` is ळ्ह but many people type `|` for danda. SLP1 `'` clashes with quote marks.
- In user input, assume IAST only if diacritics are present. Plain ASCII such as "tattva" or "rama" does not identify the scheme, so the user must choose it.
- Convert IAST *aï*, *aü* and ISO *a:i*, *a:u* to अइ, अउ.

### Gaps

- The text of ISO 15919 itself was not opened (paid standard). I used the author's archived web pages and Wikipedia.
- The original Velthuis manual was blocked; the Velthuis column rests on common_maps and Wikipedia.
- The original WX definition was not opened, which leaves the ṝ and ḹ codes unresolved.

## 8. What is an akshara and how is text segmented into aksharas?

### Takeaway

An akshara is the written syllable: an optional consonant cluster plus one vowel plus any anusvāra or visarga, or a vowel letter on its own. It can be found with one regular expression over code points. It follows spelling, not pronunciation, and it ignores word boundaries.

### Cited Findings

- The written unit is the akṣara, a vowel with the consonant or consonants before it ([Whitney §8](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)). A vowel alone, or consonants plus a vowel, is an akṣara ([Kale §11, OCR](https://archive.org/details/HigherSanskritGrammarKale7thEdition)).
- By this theory every syllable ends in a vowel, or in anusvāra or visarga. A final consonant is drawn to the next syllable, except at the end of a sentence or clause ([Monier-Williams §26, OCR](https://archive.org/details/practicalgrammar00moniuoft); [Whitney §9b](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- Whitney's own division of a line: अ हं रु द्रे भि र्व सु भि श्च रा म्य ह मा दि त्यै ([§9b](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_I)).
- Unicode defines the orthographic syllable as (((C)C)C)V and says it need not match a spoken syllable ([Core Spec §12.1](https://www.unicode.org/versions/latest/core-spec/chapter-12/)).
- Scharf & Hyman give the shape as zero to five consonants, one vowel, and an optional anusvāra, visarga, jihvāmūlīya or upadhmānīya ([p. 11](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf)).
- Metre does not use aksharas directly. A syllable is heavy if its vowel is long or is followed by two consonants, and anusvāra and visarga count as consonants here ([Whitney §79](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_II)).

### Inferences

**Character classes**

```
C  = 0915-0939 0958-095F 0978-097F        consonants
N  = 093C                                 nukta
H  = 094D                                 virama
J  = 200C 200D                            ZWNJ, ZWJ
V  = 0904-0914 0960 0961 0972-0977        independent vowels
M  = 093A 093B 093E-094C 094E 094F
     0955-0957 0962 0963                  vowel signs
B  = 0900-0903 0951-0954 and the
     combining marks of 1CD0-1CFF, A8E0-A8F1
                                          anusvara, visarga, candrabindu, accents
```

**Pattern**

```
akshara := C N? ( H J? C N? )* ( H J? | M? B* )
         | V B*
other   := any single code point (space, avagraha, danda, digit, om, Latin ...)
```

**Steps**

1. Repair or normalize a copy of the text (section 2). Keep the original offsets.
2. Match the pattern from left to right. It always advances, and joining the pieces gives back the input exactly.
3. If a piece ends in a virāma (a dead consonant), attach it to the previous akshara when there is one in the same chunk: वीत्, not वी · त्. For metre keep it separate.
4. Avagraha is its own token. It has no sound and no metrical weight.
5. For the traditional division across words, remove spaces first.
6. Flag any M, H or B that is matched as "other": it has no valid base, so the text is damaged.

I ran this pattern on 16 sample strings. All rejoined to the input exactly, and for the overlap with Whitney's line the pieces matched his:

| Input | Aksharas |
|---|---|
| अहं रुद्रेभिर्वसुभिश्चराम्यहम् | अ · हं · (space) · रु · द्रे · भि · र्व · सु · भि · श्च · रा · म्य · हम् |
| सोऽब्रवीत्। | सो · ऽ · ब्र · वीत् · । |
| त्रीँल्लोकान् | त्रीँ · ल्लो · कान् |
| निरृतिः | नि · रृ · तिः |
| संस्कृतम् | सं · स्कृ · तम् |
| अग्निमी॒ळे | अ · ग्नि · मी॒ · ळे |

**Token levels suggested by the evidence**

| Level | Unit | Lossless? |
|---|---|---|
| 0 | Code points of the source | Yes |
| 1 | Aksharas and other tokens | Yes, pieces rejoin exactly |
| 2 | Sounds (SLP1 characters) | Yes for well-formed text; ZWJ/ZWNJ need a side channel |
| 3 | Chunks between spaces | Yes, if spaces are kept |
| 4 | Words after sandhi splitting | No: splitting is a guess and must keep a link to level 3 |

- Example of level 4 being a guess: *-oḥ + a-* and *-oḥ + ra-* both come out as *-ora-*. Lanman gives this case and shows two leading Indian commentators and two European scholars dividing the same Ṛgveda words in opposite ways ([HOS 11, pp. xxxix–xli, OCR](https://archive.org/details/panchatantra00unkngoog)).
- To compute metre, convert to sounds (level 2) first, then apply Whitney §79.

### Gaps

- The pattern was checked on 16 strings, not on a corpus.
- Treatment of jihvāmūlīya and upadhmānīya (U+1CF5, U+1CF6) is not covered by the pattern. Unicode 18 joins them to the following consonant; Scharf & Hyman count them with the preceding syllable. Choose one before handling Vedic text.
