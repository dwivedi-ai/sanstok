# Open materials for a Sanskrit writing coach for Hindi speakers (as of 24 December 2026)

How to read this file:

- **[O]** = my own count or reading of a sample. Everything else is what the linked source says.
- "File 10" is `How to write correct Sanskrit/10_computational_landscape.md`. "File 03" is `03_learning_to_write.md`. Their content is referred to, not repeated.
- The columns **Personal / Free / Paid** give my reading of the stated terms for private use, free sharing and paid use. They are not legal advice.
  - **Yes** = the stated terms allow it.
  - **SA** = allowed, but what you share that builds on it must carry the same licence.
  - **No** = the stated terms forbid it.
  - **?** = no clear permission found, or sources conflict.
- "Personal: Yes" for no-licence items means private study on your own machine. It rests on India's fair-dealing rule for "private use, including research" ([Copyright Act, s. 52, 1999 text](https://www.wipo.int/wipolex/en/text/128097)).

**Shortest safe starting set (my recommendation, reasons below)**

| Need | Pick | Terms |
|---|---|---|
| Analysed texts, word frequencies, sandhi and compound examples, English glosses | Digital Corpus of Sanskrit (DCS) | CC BY 4.0 |
| Second Sanskrit-English dictionary | Vaidya 1889, Cologne file `lrv` | GPL-3.0 |
| Genders, declension tables, English-to-Sanskrit links | English Wiktionary | CC BY-SA 4.0 |
| Hindi meanings of roots, usage lines per verb | ashtadhyayi.com `dhatu` files | Free with credit |
| Everyday Hindi-Sanskrit sentences | Dayananda's *Saṃskṛtavākyaprabodha*; IN22 | Old work, wiki text CC BY-SA 4.0; CC BY 4.0 |
| Classical prose with facing Hindi | Hitopadeśa, Rameshvar Bhatt, 1917 scan | Old print; translator's death date still needed |
| Font | Shobhika or Tiro Devanagari Sanskrit | SIL OFL 1.1 |

**Main gap:** no Sanskrit-Hindi or Hindi-Sanskrit dictionary was found that is large, clean and clearly open.

## 1. Which Hindi-Sanskrit and Sanskrit-Hindi word data exist, and under what terms?

### Takeaway
The best Sanskrit-Hindi dictionary in digital form is Apte's, but its 1966 Hindi translation is marked all rights reserved, whatever licence the copies carry. For anything shared, use the root glosses from ashtadhyayi.com and Wiktionary, and build the rest.

### Cited Findings

| Material | Holds | Size, format | Terms as stated | Personal / Free / Paid |
|---|---|---|---|---|
| [ashtadhyayi.com `dhatu/data.txt`](https://github.com/ashtadhyayi-com/data/tree/master/dhatu) | Roots with class, pada, meaning in Sanskrit, English, Hindi | JSON, 2.5 MB; 2,259 roots, 2,006 with a Hindi gloss; 674 prefix + root senses in Hindi for 184 roots [O] | "You are free to use this data in your own projects provided that appropriate credits are mentioned wherever applicable." ([README](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/README.md)) No licence file | Yes / Yes / Yes, with credit; but see the warning on its `kosha` folder in section 7 |
| [Apte, Sanskrit-Hindi, Samsaadhanii copy](https://github.com/samsaadhanii/scl/tree/master/MT/data/hi/Apte_dict) | Headword, gender, etymology, numbered Hindi senses, citations | XML, 25 MB, about 27,000 headwords (estimate from one letter) [O] | Repository: [GPL version 2](https://raw.githubusercontent.com/samsaadhanii/scl/master/COPYING). The printed book: first edition 1966, all rights reserved by the publisher ([scan of the imprint page, uncorrected OCR](https://hi.wikisource.org/wiki/पृष्ठ:संस्कृत-हिन्दी_कोश.pdf/४)) | Yes / ? / ? |
| [Apte, Sanskrit-Hindi, indic-dict copy](https://github.com/indic-dict/stardict-sanskrit/tree/master/sa-head/other-indic-entries/apte-hi) | Same work, one line per sense | Babylon text, 19.6 MB | No licence found in the folder or repository | Yes / ? / ? |
| [AI4Bharat Indic Glossaries](https://github.com/AI4Bharat/Indic-Glossaries) | Modern and technical terms | Sanskrit-Hindi 111,155; English-Sanskrit 130,042 | "The datasets are licensed under : CC BY 4.0" ([README](https://raw.githubusercontent.com/AI4Bharat/Indic-Glossaries/master/README.md)) | Not obtainable: all six direct download links returned "AccessDenied" on 24 December 2026 [O] |
| [Sanskrit WordNet 1.4, IIT Bombay](https://www.cfilt.iitb.ac.in/wordnet/webswn/english_version.php) | Synonym sets linked to Hindi WordNet | Behind a form asking name, email and purpose; not downloaded | "released under GNU GPL 3.0 and the lexicon under GNU FDL"; "For commercial use, please write to" the authors | Yes / SA / ask |
| [Hindi WordNet 1.5](https://www.cfilt.iitb.ac.in/wordnet/webhwn/) | Hindi synonym sets | Same kind of form | Same GPL 3.0 and FDL wording | Yes / SA / ask |
| [pyiwn](https://github.com/cfiltnlp/pyiwn) (IndoWordNet in Python) | 18 languages, glosses, examples | Python package | [CC BY-SA 4.0 file](https://raw.githubusercontent.com/cfiltnlp/pyiwn/master/LICENSE.txt); README says the data is provided "for the purpose of research" | Yes / SA / ? |
| [IWN-En](https://github.com/cfiltnlp/IWN-En) (links to English WordNet) | Includes Sanskrit synsets | TSV | [CC BY-NC-SA 4.0](https://raw.githubusercontent.com/cfiltnlp/IWN-En/main/LICENSE) | Yes / SA / No |
| [CSTT glossaries](https://cstt.education.gov.in/) | Official Hindi and regional technical terms | Mostly documents | "may not be reproduced partially or fully, without due permission" ([archived policy](https://web.archive.org/web/20251208222754/http://www.cstt.education.gov.in/en/copyright-policy)) | Yes / No / No |
| [Bharatavani](https://bharatavani.in/sanskrit/dictionaries) | JNU Sanskrit-Hindi electronic dictionary, tatsama dictionary, picture glossary and others | Web search and pages | "shall never use this for any commercial activity"; "No person is permitted to adapt, translate, alter, summarize" ([policy](https://bharatavani.in/home/cop_pol)) | Read only / No / No |
| [Hindi Wiktionary](https://hi.wiktionary.org/) | Hindi-Hindi. Sanskrit is nearly absent: 32 pages in its Sanskrit category; 163,642 pages carry *Hindī Śabdasāgara* text [O] | 185,786 content pages | Site: [CC BY-SA 4.0](https://hi.wiktionary.org/w/api.php?action=query&meta=siteinfo&siprop=rightsinfo&format=json). Same dictionary at Chicago: "No part of this material ... without the permission of Nagari Pracarini Sabha" ([DSAL](https://dsal.uchicago.edu/dictionaries/dasa-hindi/)) | Yes / ? / ? |
| Chaturvedi Dwarka Prasad Sharma, [Sanskrit-Hindi dictionary, 1917](https://archive.org/details/in.ernet.dli.2015.313717) | Headword, gender, Hindi sense | Scan; its OCR text is unusable [O] | No terms on the item | Yes / ? / ? (see section 6) |
| Ram Sarup, [*Ādarśa Hindī-Saṃskṛta Kośa*](https://archive.org/details/CtmG_adarsh-hindi-sanskrit-kosh-by-ram-sarup-chowkhamba-vidya-bhavan-varanasi) | Hindi to Sanskrit, the direction a writer needs | Scan | Uploaded by a third party; author's dates not found | Yes / ? / ? |

- The Hindi Apte's own preface calls it the first Hindi translation of Apte's Student's Sanskrit-English Dictionary, with roughly 10,000 added words. It is signed only "translator". — [preface scan](https://hi.wikisource.org/wiki/पृष्ठ:संस्कृत-हिन्दी_कोश.pdf/६), [publisher's note](https://hi.wikisource.org/wiki/पृष्ठ:संस्कृत-हिन्दी_कोश.pdf/५)
- Ambuda says its Sanskrit-Hindi dictionary "comes from Professor Amba Kulkarni's Samsaadhanii project" — [Ambuda](https://ambuda.org/about/code-and-data)

### Inferences
- **A licence on a copy cannot free the original.** The GPL notice on Apte's Hindi text and the CC BY notice on the AI4Bharat set both sit on top of owners who say something stricter. Use them privately; do not redistribute without written consent.
- **The Hindi Apte may become free soon.** Works by an unnamed author are protected for 60 years after publication (section 6). For a 1966 first edition that ends on 31 December 2026. This fails if the translator was ever named, and it does not cover later additions. A lawyer should check before anyone relies on it.
- **A workable open route to Hindi:** join English Wiktionary's Sanskrit and Hindi entries through shared English senses and its "borrowed from Sanskrit" links, then have a person check the results. The false friends in file 03 show why spelling alone is not enough.
- The Sanskrit-Hindi root glosses are the most useful open Hindi data found, because verbs are where a Hindi speaker's guesses fail most.

### Gaps
- Apte's Hindi translator was not identified. One library-style search found no name.
- Sanskrit WordNet's size and quality were not checked, because the download asks for personal details.
- The Samsaadhanii word lists (`noun.txt`, `verb.txt`) were seen only in short samples.
- CSTT's live site had a certificate error, so its policy was read in a web archive copy.

## 2. Which Sanskrit-English word data are openly licensed, and how good is Wiktionary?

### Takeaway
Two useful files escape the Cologne non-commercial terms: the DCS dictionary (CC BY 4.0, about 164,000 glossed entries) and Vaidya's 1889 dictionary (GPL-3.0). Wiktionary is small but the best open source for gender and declension.

### Cited Findings

| Material | Holds | Size, format | Terms as stated | Personal / Free / Paid |
|---|---|---|---|---|
| [DCS `dictionary.csv`](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/lookup) | Lemma, gender or verb class, prefixes, English senses | Tab-separated, 10.7 MB; 180,457 rows, 164,492 with senses [O] | "The data in this directory are licensed under the Creative Commons BY 4.0 (CC BY 4.0) license." ([README](https://raw.githubusercontent.com/OliverHellwig/sanskrit/master/dcs/data/conllu/readme.md)) | Yes / Yes / Yes, with credit |
| [Vaidya, *Standard Sanskrit-English Dictionary*, 1889](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/lrv/lrv.txt) | Senses, gender, case government, literary examples | Tagged text, 7.1 MB; 44,439 full entries, 16,650 source citations [O] | "GNU GPL v3.0." ([header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/lrv/lrvheader.xml)) | Yes / SA / Yes, under GPL terms |
| [Lanman's reader vocabulary](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/lan/lan.txt) | Beginner vocabulary with etymology | 1.4 MB, 4,944 entries [O] | CC BY 4.0, but the same sentence adds "derivative work is distributed under the same license" ([header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/lan/lanheader.xml)) | Yes / Yes / Yes; share alike to be safe |
| [English Wiktionary, Sanskrit](https://en.wiktionary.org/wiki/Category:Sanskrit_lemmas) | See below | Extract: [141 MB JSONL](https://kaikki.org/dictionary/Sanskrit/index.html), from the 1 October 2026 dump; that file is marked "DEPRECATED", raw data is offered instead | [CC BY-SA 4.0](https://en.wiktionary.org/w/api.php?action=query&meta=siteinfo&siprop=rightsinfo&format=json) | Yes / SA / SA |
| [Sanskrit Wiktionary](https://sa.wiktionary.org/) | Machine-imported old dictionaries: Monier-Williams 187,486 pages, Śabdakalpadruma 67,233, Apte 49,469 [O] | 263,490 pages | Site says [CC BY-SA 4.0](https://sa.wiktionary.org/w/api.php?action=query&meta=siteinfo&siprop=rightsinfo&format=json); the Cologne files of these works say CC BY-NC-SA 3.0 (file 10) | Yes / ? / ? |

**Vaidya in use.** The entry for रुच् gives "to be agreeable, to please (generally with a dat., ... but sometimes with a gen.)", each with a quotation. That is the case information a writing coach needs. — [data file](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/lrv/lrv.txt)

**English Wiktionary: contents.** Category counts on 24 December 2026, from the [Wiktionary API](https://en.wiktionary.org/wiki/Category:Sanskrit_lemmas) [O]:

| Item | Count |
|---|---|
| Sanskrit lemmas | 10,638 |
| Nouns (masculine / feminine / neuter) | 6,121 (3,672 / 1,608 / 2,077) |
| Adjectives | 2,681 |
| Verbs; roots | 1,241; 826 |
| Lemmas with quotations; with made-up usage examples | 2,658; 211 |
| English entries with a Sanskrit translation; with a Hindi one | 4,312; 20,092 |

**English Wiktionary: quality.** From four 4 MB slices of the extract, 1,679 entries [O]:

| Check | Result |
|---|---|
| Nouns that show a gender | 659 of 672 (98%) |
| Nouns with a declension table | 569 of 672 (85%) |
| Verbs and roots with a conjugation table | 48 of 124 (39%) |
| Senses with an example or quotation | 421 of 3,532 (12%) |

### Inferences
- **Use DCS for breadth, Vaidya for usage, Wiktionary for forms.**
- The DCS glosses read like shortened Monier-Williams, with a few German notes left in. The 1899 book is out of copyright by age, but how the text reached DCS is not stated. Keep the credit line and note the question.
- Wiktionary's tables mix Vedic and classical forms and mark accents (for example काव्या beside काव्यानि). Filter these before showing them to a learner.
- GPL is written for software. Keep Vaidya in a separate file with its notice, so that its terms do not spread to the whole tool. Whether that is enough is a legal question.
- Old senses only: none of these three covers modern life words reliably.

### Gaps
- The slices are not a random sample, so the percentages are rough.
- L. R. Vaidya's death date was not found. The book is from 1889.
- DCS glosses were not checked against print.

## 3. Which texts with translations suit "translate, then compare with the original"?

### Takeaway
Old Hindi editions printed for students give the Sanskrit and the Hindi verse by verse, which is exactly the exercise needed. Take the Sanskrit from DCS (CC BY 4.0) rather than GRETIL, and treat each translation's rights on its own.

### Cited Findings

**A. The Sanskrit text**

| Source | Holds | Terms as stated | Personal / Free / Paid |
|---|---|---|---|
| [DCS](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files) | Hitopadeśa, Śatakatraya, Tantrākhyāyikā, Śukasaptati, Vetālapañcaviṃśatikā, Kathāsaritsāgara, Daśakumāracarita, Rāmāyaṇa and more; sentence by sentence, roman script | CC BY 4.0 (section 2) | Yes / Yes / Yes |
| [Sanskrit Wikisource](https://sa.wikisource.org/wiki/हितोपदेशः) | 20,472 content pages; Hitopadeśa, Pañcatantra, Śatakatraya in Devanagari | [CC BY-SA 4.0](https://sa.wikisource.org/w/api.php?action=query&meta=siteinfo&siprop=rightsinfo&format=json) | Yes / SA / SA |
| [GRETIL Hitopadeśa](http://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_nArAyaNa-hitopadeza.txt) | Roman text; header lists missing verses | "Attribution-NonCommercial-ShareAlike 4.0" | Yes / SA / No |
| [Ambuda](https://ambuda.org/about/terms) | Library with word analysis | "You may read and share texts on Ambuda"; much text [comes from GRETIL](https://ambuda.org/about/code-and-data) | Yes / Yes / ? |
| [J. Smith's Rāmāyaṇa](https://bombay.indology.info/ramayana/statement.html) | Complete text | No licence on the page; it "still contains many errors" | Yes / ? / ? |

**B. Sanskrit with Hindi**

| Work and translator | Holds | State of the digital text | Rights of the translation |
|---|---|---|---|
| **[Saṃskṛtavākyaprabodha](https://sa.wikisource.org/wiki/संस्कृतवाक्यप्रबोधः)**, Dayananda, 1879-80 | 816 everyday sentence pairs in 27 topics, about 5 Sanskrit words each [O]: school, food, illness, market, court | Clean, machine-readable, pairs split by `<>`; some typing slips | Author died [1883](https://en.wikipedia.org/wiki/Dayananda_Saraswati). Wiki text CC BY-SA 4.0 |
| **[Hitopadeśa](https://archive.org/details/MxRi_hitopadesh-of-narayan-pandit-with-bhasha-tika-by-pt.-rameshvar-bhatt-1917-nirnay-sagar-press)**, Rameshvar Bhatt, 1917 | Sanskrit, then Hindi, for each verse and prose sentence | OCR readable but needs correction [O] | Translator's death date not found |
| [Pañcatantra](https://archive.org/details/PanchatantraSanskritHindi-JpMishra1910), Jwala Prasad Mishra, 1910 | Same layout, whole work, 536 scanned pages | OCR readable but needs correction [O] | Died 1916 per [Wikidata](https://www.wikidata.org/wiki/Q92282922); a [duplicate record](https://www.wikidata.org/wiki/Q113722981) also lists 1973 |
| [Bhartṛhari's three Śatakas](https://archive.org/details/dJFC_shataka-trayam-of-bhartrihari-with-bhasha-tika-by-pt.-mihira-chandra-1894-khemraj), Mihir Chandra, 1894 | Verse, Sanskrit gloss, Hindi | Weak OCR [O] | Death date not found |
| [Bhartṛhari](https://archive.org/details/in.ernet.dli.2015.344476), Purohit Gopinath, 1896 | Verse, Hindi, explanation and English | OCR unusable [O] | Death date not found |
| [Rāmāyaṇa](https://archive.org/details/SP6308SachitraValmikiRamayanBalaKandaITr.DwarikaPrasadChaturvedi1923RamNarayanLalBooksellers), Dwarka Prasad Chaturvedi, 1923-29, about ten volumes | Verses, then Hindi with verse numbers | OCR fair [O] | Born about [1877](https://en.wikipedia.org/wiki/Chaturvedi_Dwarka_Prasad_Sharma); death date not found |
| [Raghuvaṃśa](https://hi.wikisource.org/wiki/रघुवंश) and [Meghadūta](https://hi.wikisource.org/wiki/मेघदूत_का_हिन्दी-गद्य_में_भावार्थ-बोधक_अनुवाद), Mahavir Prasad Dwivedi | Free, elegant Hindi prose; no Sanskrit beside it | Proofread: 350 of 354 and 63 of 63 pages [O] | Died [1938](https://en.wikipedia.org/wiki/Mahavir_Prasad_Dwivedi) |
| [Gītārahasya](https://hi.wikisource.org/wiki/विषयसूची:गीतारहस्य_अथवा_कर्मयोगशास्त्र.djvu), Tilak, Hindi by Madhavrao Sapre, 1917 | Long study of the Gītā in Hindi | 10 of 892 pages proofread [O] | Tilak died [1920](https://en.wikipedia.org/wiki/Bal_Gangadhar_Tilak), Sapre [1926](https://en.wikipedia.org/wiki/Madhavrao_Sapre) |
| [Gītā with Śaṅkara's commentary](https://hi.wikisource.org/wiki/विषयसूची:श्रीमद्‌भगवद्‌गीता.pdf), Harikrishnadas Goyandka, Gita Press, 1931 | Sanskrit and Hindi side by side | Raw OCR: 519 of 520 pages not proofread [O] | Death date not found; do not assume free |

**C. Sanskrit with English**

| Work and translator | Why useful | Rights of the translation |
|---|---|---|
| [Hitopadeśa, book 1](https://archive.org/details/firstbookofhitop00ml) and [books 2-4](https://archive.org/details/secondthirdfourt00ml), F. Max Müller, 1864-65 | Word-by-word gloss with grammar under every line, plus full translation: the best graded reader found | Died 1900 (dates on the archive record) |
| [Hitopadeśa, literal translation](https://archive.org/details/hitopadesanewlit00pincuoft), F. Pincott, 1880 | Literal, for students | Died 1896 (same) |
| [Pañcatantra](https://en.wikisource.org/wiki/The_Panchatantra_(Purnabhadra's_Recension_of_1199_CE)), A. W. Ryder, 1925 | Lively English, transcribed on Wikisource; loose, so not for word-level comparison | Died [1938](https://en.wikipedia.org/wiki/Arthur_W._Ryder) |
| [Rāmāyaṇa](https://en.wikisource.org/wiki/The_Ramayana), R. T. H. Griffith, 1870-74 | Verse translation; page notes unclear passages | Died [1906](https://en.wikipedia.org/wiki/Ralph_T._H._Griffith) |
| [Itihāsa](https://github.com/rahular/itihasa), M. N. Dutt's epics | 93,000 verse pairs, ready to use; faults in file 10 | Dutt died [1912](https://en.wikipedia.org/wiki/Manmatha_Nath_Dutt); no licence file in the repository |
| [Mitrasamgraha](https://github.com/dharmamitra/mitrasamgraha-dataset/blob/main/final_catalog.tsv) | Aligned pairs, for example Kale's Raghuvaṃśa (488) and Meghadūta (103), Tawney's Kathāsaritsāgara (12,515) | Its catalogue marks most files "cc0"; no evidence of the translators' consent is given |

**D. Modern sentences**

| Material | Holds | Terms as stated | Personal / Free / Paid |
|---|---|---|---|
| [IN22](https://github.com/AI4Bharat/IndicTrans2) | The same 1,024 general and 1,503 conversation sentences in 22 Indian languages, Hindi and Sanskrit included | "[CC-BY-4.0](https://raw.githubusercontent.com/AI4Bharat/IndicTrans2/main/README.md)"; the Hugging Face copies ask for a login | Yes / Yes / Yes |
| [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus) | News-style sentences, Hindi and Sanskrit included | CC BY-SA 4.0 tag; login needed | Yes / SA / SA |
| [Samasāmayik](https://github.com/karthika95/samasaamayik) | 92,196 Hindi-Sanskrit pairs: Chandamama, Mann ki Baat, Spoken Tutorials, NIOS | "released solely for research purposes" ([paper](https://arxiv.org/pdf/2603.24307)); no licence file | Yes / ? / No |
| [Tatoeba](https://tatoeba.org/en/downloads) | Only 167 Sanskrit sentences, 12 linked to Hindi, 154 to English [O] | "released under CC BY 2.0 FR" | Yes / Yes / Yes |

### Inferences
**Suggested order of exercises**

| Stage | Material | Exercise |
|---|---|---|
| 1 | Saṃskṛtavākyaprabodha | Hide the Sanskrit, translate the Hindi, compare |
| 2 | IN22 conversation set | Same, with modern topics |
| 3 | Hitopadeśa prose, Bhatt's Hindi | Same, one short story at a time |
| 4 | Pañcatantra, Mishra's Hindi | Longer passages |
| 5 | Śatakas, Rāmāyaṇa | Verse to prose order, then style |

- **The original is one good answer, not the only one.** The tool should accept other correct versions and show differences, not mark them wrong.
- The Hindi in these old books is dated and stays close to the Sanskrit. That helps comparison but does not teach natural modern Hindi. A light modern rewrite of the Hindi would be your own work.
- Correcting the OCR of one book, Bhatt's Hitopadeśa, would give the most value for the least labour.
- The archive.org "public domain" or CC0 marks were set by uploaders and prove nothing about rights.

### Gaps
- **Quality of Dayananda's Sanskrit:** I recall that contemporaries criticised errors in this book, but two searches found no source. A Sanskrit teacher should review the pairs before use.
- IN22's Sanskrit quality was not checked.
- The archive.org items were judged from one passage each.
- Gita Press's current permission policy was not checked.

## 4. Which data can power checking and suggestions?

### Takeaway
DCS alone can supply frequency lists, example sentences by verb, sandhi pairs and compound splits under CC BY 4.0. The specialised academic sets are better labelled but carry "research only" or "do not distribute" terms.

### Cited Findings

| Material | Holds | Size, format | Terms as stated | Personal / Free / Paid |
|---|---|---|---|---|
| [DCS CoNLL-U files](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu) | Each sentence as written, plus lemma, case, number, gender, tense, unsandhied form for part of the corpus, and compound members tagged `Case=Cpd` | 5,464,818 words; "verified by one annotator" | [CC BY 4.0](https://raw.githubusercontent.com/OliverHellwig/sanskrit/master/dcs/data/conllu/readme.md) | Yes / Yes / Yes |
| [DCS word senses](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/lookup) | Concept list, relations, and which words express each concept in which text | Three files, 3 to 15 MB | CC BY 4.0 (same page) | Yes / Yes / Yes |
| [ashtadhyayi.com `dhatuprayogas.txt`](https://github.com/ashtadhyayi-com/data/tree/master/dhatu) | Short quotations by root and verb form, with book and verse | JSON, 3.2 MB; 8,392 examples, 465 roots with at least one, 84 with 20 or more; mostly Rāmāyaṇa, Raghuvaṃśa, Gītā [O] | Free with credit (section 1) | Yes / Yes / Yes |
| [Vidyut](https://github.com/ambuda-org/vidyut) | Word generator, segmenter, metre and script tools, prebuilt word data | Zip download | "[License: MIT](https://raw.githubusercontent.com/ambuda-org/vidyut/main/README.md)" | Yes / Yes / Yes |
| [Samsaadhanii GOLD_DATA](https://github.com/samsaadhanii/scl/tree/master/GOLD_DATA) | Sandhi splits, compound types, word frequencies, and kāraka-labelled sentences, some taken from Apte's composition exercises | 81,429 sandhi lines; 59,326 compound lines; 27,704 word counts [O] | "the receiver of this data will not distribute it to others" ([notice](https://raw.githubusercontent.com/samsaadhanii/scl/master/GOLD_DATA/copyright)); contradicted by the repository's [GPL-2](https://raw.githubusercontent.com/samsaadhanii/scl/master/COPYING) | Yes / No / No |
| [SaCTI](https://github.com/frozentoad9/SaCTI-Sanskrit-Compound-Type-Identification), [DepNeCTI](https://github.com/yaswanth-iitkgp/DepNeCTI) | Compound-type data | Small repositories | No licence detected by GitHub | Yes / ? / ? |
| [ISCLS-19 compound types](https://github.com/Jivnesh/ISCLS-19) | Compound-type data and code | CSV | Apache-2.0 on the repository; source of the data not stated in the README | Yes / Yes / Yes, after checking the source |
| [learnsanskrit.org](https://learnsanskrit.org/) | Grammar guide in English | Web pages | "available under a CC BY 4.0 International license" | Yes / Yes / Yes |
| [Hindi word frequencies](https://github.com/hermitdave/FrequencyWords) | Hindi film-subtitle counts | Word and count | "[CC-by-sa-4.0 for content](https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/README.md)" | Yes / SA / SA |

SandhiKosh, the 2017 segmentation set and the UD treebanks are covered in file 10, section 7.

### Inferences
- **Make your own frequency list from DCS** and publish it with credit. File 03, section 6 already gives the coverage figures and the ten prose works to use.
- **Example finder:** filter DCS by verb lemma and keep short sentences from the prose works. This covers more verbs than the ashtadhyayi.com quotations, which average 3.5 words and are often fragments.
- **Sandhi drills:** pair each DCS sentence with its unsandhied forms. This avoids SandhiKosh and the restricted Samsaadhanii set.
- **Case checks:** no open set of verb + case patterns was found. Vaidya's dictionary notes and DCS counts can seed one, for a person to review.

### Gaps
- DCS's error rate was not measured here. See file 10, section 3 for what is published.
- Where the ashtadhyayi.com quotations came from, and who checked them, is not stated in the README.

## 5. Which fonts and speech tools are open and good enough?

### Takeaway
Shobhika and Tiro Devanagari Sanskrit are free for any use and draw traditional conjuncts best. Open Sanskrit speech exists, but the one well-documented system is made for chanting verse, not for reading prose.

### Cited Findings

**Fonts.** I drew 19 hard clusters with default settings (among them ङ्क्त, ङ्क्ष्व, द्ग्र, ष्ट्व) and counted those that broke apart with a visible virama [O].

| Font | Broken clusters of 19 | Terms as stated |
|---|---|---|
| [Shobhika](https://github.com/Sandhi-IITBombay/Shobhika) (IIT Bombay; regular, bold) | 0 | [SIL OFL 1.1](https://raw.githubusercontent.com/Sandhi-IITBombay/Shobhika/master/OFL.txt); "over 1100 conjunct characters", Vedic accents |
| [Tiro Devanagari Sanskrit](https://github.com/google/fonts/tree/main/ofl/tirodevanagarisanskrit) (regular, italic) | 1 (द्ध्र्य) | [SIL OFL 1.1](https://raw.githubusercontent.com/google/fonts/main/ofl/tirodevanagarisanskrit/OFL.txt); made for the Murty Classical Library |
| [Mukta](https://github.com/google/fonts/tree/main/ofl/mukta) | 8 | SIL OFL 1.1 |
| [Noto Serif Devanagari](https://github.com/google/fonts/tree/main/ofl/notoserifdevanagari) | 10 | [SIL OFL 1.1](https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifdevanagari/OFL.txt) |
| [Annapurna SIL](https://github.com/google/fonts/tree/main/ofl/annapurnasil) | 11 | [SIL OFL 1.1](https://raw.githubusercontent.com/google/fonts/main/ofl/annapurnasil/OFL.txt) |
| [Siddhanta](http://svayambhava.blogspot.com/p/siddhanta-devanagariunicode-open-type.html) | Not tested | CC BY-NC-ND 3.0; its page says it may be bundled free with commercial software but not sold |
| [Chandas](http://www.sanskritweb.net/cakram/) | Not tested | GNU GPL; 4,347 glyphs |

**Speech**

| Tool | Holds | Terms as stated | Personal / Free / Paid |
|---|---|---|---|
| [Vāgdhenu](https://github.com/prathoshap/vagdhenu) (2026) | Sanskrit verse chanting in the right metre, one voice. "Formal listening studies" are left for later ([paper](https://arxiv.org/pdf/2608.26146)) | Code and weights Apache-2.0; base model listed as MIT; [voice data](https://huggingface.co/datasets/prathoshap/vagdhenu-data) CC BY 4.0, about 5.3 hours | Yes / Yes / Yes |
| [Indic Parler-TTS](https://aikosh.indiaai.gov.in/home/models/details/ai4bharat_indic_parler_tts_text_to_speech_model.html) (AI4Bharat) | General speech in many Indian languages | Conflict: the government catalogue says MIT, [Hugging Face](https://huggingface.co/api/models?search=indic-parler-tts) tags it Apache-2.0. Access needs a login | Yes / Yes / Yes under either licence |
| [Spoken Sanskrit with transcripts](https://huggingface.co/datasets/aloreai/sanskrit-speech-transcripts) | 6.1 hours of talk and stories, 21,055 words, Devanagari transcripts | CC BY 4.0 | Yes / Yes / Yes |
| [eSpeak NG](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md) | Hindi is listed; Sanskrit is not | — | Not usable for Sanskrit as is |

### Inferences
- **Use Shobhika for reading and print, Tiro where an italic or a more literary look is wanted.** Allow extra line height, because their stacked conjuncts hang low.
- Learners from Hindi schoolbooks may find deep stacks hard at first. An option for simpler forms (Noto or Mukta) would help.
- Hindi speech engines drop final short *a* (राम as *rām*). Vāgdhenu's authors report the same trap and feed Sanskrit in Kannada script to avoid it ([README](https://github.com/prathoshap/vagdhenu)). Do not use a Hindi voice for Sanskrit.
- Speech is an extra, not a first need. The recorded talks may help more than synthetic voices.

### Gaps
- No Sanskrit output was listened to, so no judgement of sound quality is given.
- The Indic Parler-TTS model card was not read. The repository is gated, and a combined fetch that included a third-party copy of its card was blocked by the session's permission check. Whether Sanskrit is officially supported rests on search summaries only.
- Font tests used one rendering engine and default features. Other settings may join more clusters.

## 6. What do Indian copyright terms mean for the main candidates?

### Takeaway
In India protection runs for 60 years from the start of the year after the author's death, and a translation has its own term. In December 2026 that frees works whose author and translator both died in 1965 or earlier. Several useful Hindi translators' death dates could not be found.

### Cited Findings

**The rules** — [Copyright Act 1957, text as amended to 1999](https://www.wipo.int/wipolex/en/text/128097)

| Section | What it says |
|---|---|
| 22 | Copyright lasts "until sixty years from the beginning of the calendar year next following the year in which the author dies"; with joint authors, "the author who dies last" |
| 23 | Anonymous works: 60 years from the year after first publication, unless the author's identity is disclosed before then |
| 28 | Government works: 60 years from the year after first publication |
| 14 | The owner's rights include "to make any translation of the work" and to use such a translation |
| 52 | "Fair dealing" for "private use, including research" is not infringement |

- In the United States, works from 1930 became public domain on 1 January 2026 — [Library of Congress](https://blogs.loc.gov/copyright/2025/12/lifecycle-of-copyright-1930-works-in-the-public-domain/)

**Applied to the candidates** (end dates are my arithmetic)

| Person | Work here | Died | Indian term ended or ends |
|---|---|---|---|
| Dayananda Saraswati | Saṃskṛtavākyaprabodha | [1883](https://en.wikipedia.org/wiki/Dayananda_Saraswati) | Long ended |
| V. S. Apte | His own dictionaries and guide | [1892](https://en.wikipedia.org/wiki/Vaman_Shivram_Apte) | Long ended |
| R. T. H. Griffith | Rāmāyaṇa, English | [1906](https://en.wikipedia.org/wiki/Ralph_T._H._Griffith) | End of 1966 |
| M. N. Dutt | Epics, English | [1912](https://en.wikipedia.org/wiki/Manmatha_Nath_Dutt) | End of 1972 |
| Jwala Prasad Mishra | Pañcatantra, Hindi | [1916](https://www.wikidata.org/wiki/Q92282922), weak source | End of 1976 if correct |
| B. G. Tilak | Gītārahasya | [1920](https://en.wikipedia.org/wiki/Bal_Gangadhar_Tilak) | End of 1980 |
| C. H. Tawney | Kathāsaritsāgara, English | [1922](https://en.wikipedia.org/wiki/Charles_Henry_Tawney) | End of 1982 |
| Madhavrao Sapre | Gītārahasya, Hindi | [1926](https://en.wikipedia.org/wiki/Madhavrao_Sapre) | End of 1986 |
| Mahavir Prasad Dwivedi | Raghuvaṃśa, Meghadūta, Hindi | [1938](https://en.wikipedia.org/wiki/Mahavir_Prasad_Dwivedi) | End of 1998 |
| A. W. Ryder | Pañcatantra, English | [1938](https://en.wikipedia.org/wiki/Arthur_W._Ryder) | End of 1998 |
| Bhagavan Das | Gītā, English, with Annie Besant (d. [1933](https://en.wikipedia.org/wiki/Annie_Besant)) | [1958](https://en.wikipedia.org/wiki/Bhagwan_Das) | End of 2018 |
| S. D. Satwalekar | Vedic works; not a source used above | [1968](https://en.wikipedia.org/wiki/Shripad_Damodar_Satwalekar) | **End of 2028** |
| Hanuman Prasad Poddar | Gita Press editor; not a source used above | [1971](https://en.wikipedia.org/wiki/Hanuman_Prasad_Poddar) | **End of 2031** |
| Rameshvar Bhatt | Hitopadeśa, Hindi, 1917 | Not found | Open question |
| Dwarka Prasad Chaturvedi (b. about 1877) | Rāmāyaṇa, Hindi; dictionary | Not found | Open question |
| Mihir Chandra; Purohit Gopinath | Bhartṛhari, Hindi, 1894 and 1896 | Not found | Open question |
| M. R. Kale | Annotated English editions | Not found. Klaus Karttunen wrote in 2017 that he had not found the dates either ([INDOLOGY list](https://list.indology.info/pipermail/indology/2017-June/046168.html)) | Open question |
| Satyakam Vidyalankar | Pañcatantra, Hindi, 1952 | Not found | Treat as protected |

Charudeva Shastri and Kapildev Dwivedi are covered in file 03, section 5.

### Inferences
- **Low risk, not zero:** Bhatt, Mihir Chandra and Gopinath published as adults in 1894-1917. For protection to last today they would have had to live past 1965. That is unlikely for the 1890s authors, less so for Bhatt. Chaturvedi would have been 88 or older. One library record per person would settle it.
- **Hindi Wikisource's label on the 1952 Pañcatantra looks wrong.** The page carries a "public domain in India" tag ([page](https://hi.wikisource.org/wiki/पंचतन्त्र), [index showing translator and year](https://hi.wikisource.org/wiki/विषयसूची:पंचतन्त्र.pdf)), which needs a death by 1965. No such date was found.
- **New prefaces, notes and corrections in reprints have their own term.** Work from the oldest printing available.
- **Going public means more than one country.** Many countries use life + 70 years. Works published by 1930 are also safe in the United States, and 1931 works should follow on 1 January 2027.

### Gaps
- The Act was read in a 1999 consolidated text. The current official file did not open, so later amendments were not checked, including the 2012 one.
- Most death dates come from Wikipedia or Wikidata and need a second source before publication.
- Whether a plain transcription of an old book earns any new right in India was not researched.

## 7. What should be avoided, and why?

### Takeaway
Avoid anything whose owner forbids copying, even where another site offers the same data under a free label. The clearest cases are sanskritdocuments.org, Bharatavani, CSTT, the revised Apte and the Samsaadhanii gold data.

### Cited Findings

| Material | Reason, as stated | Use instead |
|---|---|---|
| [sanskritdocuments.org](https://sanskritdocuments.org/) files | For "personal study and research"; "ingestion of these formatted files for external websites, applications, or AI models is strictly prohibited without prior written permission" | DCS, Wikisource |
| Apte's revised Sanskrit-English dictionary, 1957-59 (Cologne `ap`) | No part may be stored or reproduced "without the permission of Prasad Prakashan" ([survey](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/docs/LICENSE_SURVEY.md)) | Vaidya, DCS |
| Cologne Monier-Williams, Apte 1890, Borooah and others, in a paid product | CC BY-NC-SA 3.0 (file 10, section 8) | Fine for personal and free share-alike use |
| Whole `kosha` folder of [ashtadhyayi.com data](https://github.com/ashtadhyayi-com/data/tree/master/kosha) | It bundles the Hindi Apte, Cologne files and others. The repository's general permission cannot override their terms | Only its `dhatu` files |
| Sanskrit Wiktionary's imported dictionaries | Same text is non-commercial at Cologne | English Wiktionary, Vaidya |
| Hindi Wiktionary's Śabdasāgara entries | Owner's notice forbids reproduction ([DSAL](https://dsal.uchicago.edu/dictionaries/dasa-hindi/)) | Hindi entries in English Wiktionary |
| [Bharatavani](https://bharatavani.in/home/cop_pol), [CSTT](https://web.archive.org/web/20251208222754/http://www.cstt.education.gov.in/en/copyright-policy) | No copying, adapting or commercial use; permission required | Cite and link to them |
| AI4Bharat glossaries | Files not reachable. Listed sources include Bharatavani and CSTT, whose own terms forbid this | Own reviewed list of modern words |
| Samsaadhanii GOLD_DATA in anything shared | Receiver may not pass it on | DCS |
| [Samasāmayik](https://arxiv.org/pdf/2603.24307) in anything shared | Research only; includes Chandamama stories and NIOS lessons | IN22, Saṃskṛtavākyaprabodha |
| GRETIL in a paid product | Non-commercial | DCS |
| 1952 Pañcatantra on Hindi Wikisource | Public-domain tag not supported | 1910 edition |
| Siddhanta font, if modified or sold | No derivatives, non-commercial | Shobhika, Tiro |

### Inferences
- **Keep three folders from the first day:** open for any use; share-alike or credit only; private only. Record source, link, licence wording and date for every file. Moving from personal to public is then a matter of dropping one folder.
- **Share-alike licences do not always mix.** GPL-2, GPL-3, CC BY-SA and CC BY-NC-SA data should stay in separate files, not be merged into one dictionary.
- **Private use is not the risk.** The risk starts when files, or large extracts from them, are shipped or shown to others.
- **Asking is realistic.** Four short letters could unlock most of the restricted value: Motilal Banarsidass (Hindi Apte), Amba Kulkarni (gold data), the Samasāmayik authors, and The Sanskrit Library with Thomas Malten (Cologne files).

### Gaps
- NCERT's and Gita Press's terms were not read.
- Written permission may already exist for some of the conflicting copies, but none was found stated.
