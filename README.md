# sanstok

संस्कृत लिखना सीखिए: शून्य से, हिंदी के सहारे। Learn to write Sanskrit from zero, in Hindi and English.

![The writing desk: सीता वनम् गच्छन्ति is marked, with the reason and the fix beside it](docs/images/desk.webp)

- **Learn:** 105 lessons from the first word to essays and verse, with practice and daily review
- **Write:** in Devanagari or in Latin letters (`gacchati` → गच्छति), with a check that marks mistakes, explains the rule and offers the fix
- **See every form:** one click on a word shows its meaning and what it can become (गच्छति, अगच्छत्, गत्वा, गमयति …), and why
- **Look up:** a dictionary of about 164,000 entries, searched in Sanskrit, Hindi or English, in any form of the word
- **Decide what comes next:** what a sentence still needs, the same sentence in another tense or number, or a new one built from its meaning
- **Keep:** every earlier version of a piece, and a lasting package of it with a PDF and your translations

It runs on your own computer. There is no account, and nothing you write is sent anywhere.

> **No Sanskrit scholar has reviewed it yet.** The rules, forms and lessons were put together by a program from the sources below and tested against them. Many of the Hindi meanings were written by a machine. Trust it as a careful helper, not as an authority. Where it says "check this" or "unknown word", it means exactly that.

| A lesson, in Hindi | A word and its forms, by night |
|---|---|
| ![Lesson 1 in Hindi](docs/images/lesson.webp) | ![The verb गम् in the dictionary, with the forms of गच्छति](docs/images/forms.webp) |

## What it cannot do

- **It does not translate** free English or Hindi text into Sanskrit. You choose the verb, who, what and when, and it makes the sentence.
- **The check misses mistakes.** In trials on simple sentences it had not seen before it found about 70 to 80 of 100, and fewer in long ones. "No issues found" does not mean that a text is right.
- **It opens only on the computer it runs on.** The screens fit a phone, but a phone cannot reach the program.

## Install

You need [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org) 22 or newer, git, about 2.5 GB of free disk space (about 1 GB stays in use) and a network connection for the first time.

In a copy of this repository:

```bash
uv sync
uv run sanstok setup
uv run sanstok serve
```

Then open `http://127.0.0.1:8108` in your browser. The first page asks for your language and takes you to lesson 1.

`sanstok setup` downloads the language data and builds from it. It reads one source of 3 GB but keeps only about 30 MB of that. You can stop it at any time; run it again and it goes on after the last finished step. Besides the downloads, building took about half an hour on a busy laptop. Once it is done, sanstok needs no network.

While it runs, `sanstok serve` takes about 500 MB of memory at first, and up to about 1.1 GB after hundreds of words and long texts.

## Use

| Command | What it does |
|---|---|
| `uv run sanstok serve` | Runs the program for the browser at `http://127.0.0.1:8108`, open to this computer only |
| `uv run sanstok word गच्छति` | A word, its meaning and what it can become. Also takes `gacchati`, जाना or "to go" |
| `uv run sanstok check FILE` | Checks the Sanskrit in a text file |
| `uv run sanstok doctor` | Says what is here, what is missing and what is damaged |
| `uv run sanstok setup` | Fetches and builds what is missing, the screens too. `--again dictionary` makes one item anew; after a change to the screens, `--only pages` is enough |
| `uv run sanstok credits` | Whose work this stands on |

To work on the screens themselves, see [frontend/README.md](frontend/README.md).

## Where your writing is kept

In the folder `Sanstok` in your home folder, as plain files that any program can open:

| | |
|---|---|
| `pieces/` | One folder for each piece: `text.txt`, `about.yaml`, and every earlier version in `history/` |
| `trash/` | Pieces you deleted. Nothing is ever removed from here by the program |
| `packages/` | Finished pieces, packed to last: text, a page for reading, a PDF, translations, fingerprints |
| `learning/` | What you have practised, one line for each thing |
| `settings.json` | Language, text size and so on |

**Copy this folder to another place now and then.** The program cannot do that for you. To keep it elsewhere, set the variable `SANSTOK_USER` to another folder. The language data stands in `data/` (`SANSTOK_DATA`); it can always be made again.

Web pages from elsewhere cannot read any of this: the server answers only requests that come from this computer and from its own pages. Another person logged in to the same computer at the same time could reach it while it runs.

## For developers

- [Backend architecture](docs/design/Backend%20architecture.md): the modules and the rules they follow
- [API guide](docs/API%20guide.md): every route with a real request and answer, screen by screen
- [The screens](frontend/README.md): how the frontend is built, its folders and its rules
- `uv run pytest tests/<module>` runs the tests of one module, `npm test` in `frontend/` those of the screens
- [Research](docs/reports): what correct and powerful Sanskrit needs, with the sources, and the [notes](docs/research_notes) behind it

## Licences and credits

sanstok only uses material that may be shared. The terms of the parts differ:

| Part | Terms |
|---|---|
| The program and its documents: everything not named below | [MIT](LICENSE) |
| `content/`: the dictionary, lesson, rule and library files | [GNU GPL 3.0](content/LICENSE), because many lines rest on the digital text of Vaidya's dictionary, which comes under it |
| `src/sanstok/forms/roots.tsv` | Free to use with credit to [ashtadhyayi.com](https://ashtadhyayi.com) |
| `tests/corpus/fixture/`, and `src/sanstok/reader/weights.json`, which was learned from the same texts | CC BY 4.0, Digital Corpus of Sanskrit, Oliver Hellwig |
| `frontend/src/assets/fonts/` | [SIL Open Font License 1.1](frontend/src/assets/fonts/README.md) |

The dictionary that `sanstok setup` builds on your computer is not in this repository. It holds Wiktionary (CC BY-SA 4.0), corpus data (CC BY 4.0) and, in tables of its own that can be left out, Vaidya's dictionary (GNU GPL 3.0). Whoever passes it on must name the sources and keep these terms.

What you write with sanstok is yours; none of these terms touch it.

"Cited only" below means that a fact was checked there and no wording was taken.

<!-- credits: written by `sanstok credits --write`, do not edit -->
| Work | Licence or terms |
|---|---|
| [A. A. Macdonell, A Sanskrit Grammar for Students](https://archive.org/details/in.ernet.dli.2015.68144) | Used for facts only |
| [A. A. Macdonell, A Sanskrit Grammar for Students, by section](https://archive.org/details/sanskritgrammarf014425mbp) | cited only |
| [A. Kulkarni and others, study of word order in Sanskrit texts](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/sktsynOffprintAKulkarnietal.pdf) | cited only |
| [Adesope et al. 2017, practice tests compared with re-reading](https://doi.org/10.3102/0034654316689306) | Used for facts only |
| [Agnipurāṇa 336.20 and 336.36](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_agnipurANa.txt) | Old work; only its advice is described, no text is copied from this file |
| [Aitareya Brāhmaṇa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Aitareyabrāhmaṇa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [All India Radio, Sanskrit news bulletin of 24 March 2026 (modern usage)](https://www.newsonair.gov.in/wp-content/uploads/2026/03/Sanskrit.pdf) | cited only |
| [Appayya Dīkṣita, Kuvalayānanda](https://sa.wikisource.org/wiki/कुवलयानन्दः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Participle tables and attested verb forms of ashtadhyayi.com, used only to check our own](https://github.com/ashtadhyayi-com/data/tree/master/dhatu) | Free to use with credit; free to use with credit to ashtadhyayi.com |
| [Verses by classical authors, listed as examples for verbs on ashtadhyayi.com](https://github.com/ashtadhyayi-com/data) | Old work, out of copyright; see the repository for the e-text; ancient texts; list free to use with credit to ashtadhyayi.com; free to use with credit to ashtadhyayi.com |
| [Bhagavadgītā](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Mahābhārata) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Bhartṛhari, Śatakatraya: Nītiśataka (1), Śṛṅgāraśataka (2), Vairāgyaśataka (3)](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Śatakatraya) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Bhavabhūti, Uttararāmacarita](https://sa.wikisource.org/wiki/उत्तररामचरितम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Bhāgavatapurāṇa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Bhāgavatapurāṇa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Bhāravi, Kirātārjunīya](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Kirātārjunīya) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Bhāsa, Dūtavākya](https://sa.wikisource.org/wiki/दूतवाक्यम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Bhāsa, Svapnavāsavadatta](https://sa.wikisource.org/wiki/स्वप्नवासवदत्तम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Bāṇa, Harṣacarita](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Harṣacarita) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Bāṇa, Kādambarī](https://sa.wikisource.org/wiki/कादम्बरी-काशिनाथपाण्डुरङ्गः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Bṛhadāraṇyaka Upaniṣad](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Bṛhadāraṇyakopaniṣad) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [CBSE Sanskrit syllabus and NCERT class 10 textbook](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Sanskrit_SecP1_2026-27.pdf) | cited only |
| [Central Sanskrit University, Simple Standard Sanskrit guide, 2025: common misspellings and the wrong augment](https://sanskrit.nic.in/uploads/2025_12_16_SSS.pdf) | cited only; Used for facts only |
| [Charudeva Shastri, Anuvāda-kalā, 1956: departures from Sanskrit idiom, such as participle + अस्](https://archive.org/details/anuvada-kala-1956-prof.-charu-deva-shastri) | in copyright; single short phrases used as facts |
| [Charudeva Shastri, Vāgvyavahārādarśa and Prastāvataraṅgiṇī](https://archive.org/details/vAgvyavahArAdarshaH) | cited only |
| [Chāndogya Upaniṣad](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Chāndogyopaniṣad) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| content/names/indian.yaml: about 700 common given names, surnames and places, written from general knowledge for sanstok, not copied from a list | Own work |
| [Creative Commons, Frequently Asked Questions](https://creativecommons.org/faq/) | CC BY 4.0 |
| [Cāṇakyanīti](https://sa.wikisource.org/wiki/चाणक्यनीतिः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Daṇḍin, Daśakumāracarita](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Daśakumāracarita) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Daṇḍin, Kāvyādarśa 1.24 and 1.28](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_daNDin-kAvyAdarza-1-2.txt) | ancient text; cited only; Old work; only its advice is described, no text is copied from this file |
| [Declension tables of ashtadhyayi.com (9,007 words), used to check our own](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/shabda/data2.txt) | free to use with credit to ashtadhyayi.com |
| [Dictionaries of Hindi (McGregor, Bahri, Hindi Śabdasāgara), for the Hindi meaning and gender](https://dsal.uchicago.edu/dictionaries/dasa-hindi/) | cited only |
| [O. Hellwig, Digital Corpus of Sanskrit; counts that decide which permitted form comes first, and the list of nouns in -a and -ti (nouns.txt)](https://github.com/OliverHellwig/sanskrit) | CC BY 4.0; our own |
| [Dvātriṃśatputtalikā (Siṃhāsanadvātriṃśikā)](https://sa.wikisource.org/wiki/द्वात्रिंशत्पुत्तलिकासिंहासनम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [English Wiktionary, Sanskrit and Hindi entries and translation tables (extracted by wiktextract, kaikki.org)](https://en.wiktionary.org/wiki/Category:Sanskrit_lemmas) | CC BY-SA 4.0 |
| [F. Max Müller, A Sanskrit Grammar for Beginners, by section](https://archive.org/details/sanskritgrammarf00mluoft) | cited only |
| [G. A. Jacob, Laukikanyāyāñjali: a handful of popular maxims, parts 1-3](https://archive.org/details/PKEQ_laukika-nyaya-anjalih-a-handful-of-popular-maxims-current-in-sanskrit-literature) | old print, out of copyright |
| [G. Tubb and E. Boose, Scholastic Sanskrit, by section](https://archive.org/details/scholastic-sanskrit-a-manual-for-students) | cited only |
| [Garuḍapurāṇa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Garuḍapurāṇa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Gaṇapāṭha, the word lists that belong to the sūtras](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/ganapath/data.txt) | ancient text; list free to use with credit to ashtadhyayi.com; ancient text |
| [H. H. Hock, paper on Sanskrit word order, by section](https://sanskritlibrary.org/syntaxParis/papers/hock.pdf) | cited only |
| In none of the dictionaries above; made from words in them by the rule of Pāṇini named with each word | Own work |
| [Indian national calendar: month lengths and leap years (Wikipedia)](https://en.wikipedia.org/wiki/Indian_national_calendar) | Facts; page text CC BY-SA 4.0 |
| [J. S. Speijer, Sanskrit Syntax, 1886, by section](https://archive.org/details/sanskritsyntax00speigoog) | out of copyright |
| [J. S. Speijer, Sanskrit Syntax, 1886: what authors really write, against the strict rule; word order](https://archive.org/details/SanskritSyntaxSpeijerOCR) | out of copyright |
| [Jayadeva, Candrāloka](https://sa.wikisource.org/wiki/चन्द्रालोकः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Kapildev Dwivedi, Prārambhika Racanānuvāda-kaumudī: pairs of wrong and right phrases for Hindi speakers](https://archive.org/details/AnuvaadaPrarambhikaRachananuvadaKaumudi) | in copyright; single short phrases used as facts; In copyright; single short phrases used as facts, no exercises copied |
| [Kapildev Dwivedi, Racanānuvāda-kaumudī: pairs of wrong and right phrases for Hindi speakers](https://archive.org/details/RachnanuvadKaumudiKapildevDwivedi) | in copyright; single short phrases used as facts; In copyright; single short phrases used as facts, no exercises copied; cited only |
| [Kauṭilya, Arthaśāstra](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Arthaśāstra) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Kauṭilya, Arthaśāstra 2.10, on written documents](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_kauTilya-arthazAstra.txt) | Old work; only its advice is described, no text is copied from this file |
| [Kaṭha Upaniṣad](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Kaṭhopaniṣad) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Kim & Webb 2022, The effects of spaced practice on second language learning: spacing helps; growing and equal gaps did not differ](https://doi.org/10.1111/lang.12479) | Used for facts only |
| [Kālidāsa, Abhijñānaśākuntala](https://sa.wikisource.org/wiki/अभिज्ञानशाकुन्तलम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Kālidāsa, Kumārasaṃbhava](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Kumārasaṃbhava) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Kālidāsa, Meghadūta](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Meghadūta) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Kālidāsa, Mālavikāgnimitra](https://sa.wikisource.org/wiki/मालविकाग्निमित्रम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Kālidāsa, Raghuvaṃśa](https://sa.wikisource.org/wiki/रघुवंशम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Kāśikāvṛtti of Jayāditya and Vāmana, by sūtra number](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt) | ancient text; read on ashtadhyayi.com (free to use with credit); Old work, out of copyright; used for facts and single examples |
| [Kāśikāvṛtti on 3.4.72: तेन गतम् is correct](https://ashtadhyayi.com/sutraani/3/4/72) | Old work, out of copyright; used for facts and single examples |
| [L. R. Vaidya, The Standard Sanskrit-English Dictionary, 1889 (digitised by the Cologne Digital Sanskrit Lexicon)](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/lrv) | GNU GPL 3.0 |
| [L. R. Vaidya, The Standard Sanskrit-English Dictionary, 1889, by headword](https://github.com/sanskrit-lexicon) | GPL 3 (digital text); only single meanings are cited |
| [Lalitavistara](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Lalitavistara) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Liu & Tang 2025, repeating a writing task: a one-week gap worked best](https://doi.org/10.1177/13621688251381268) | Used for facts only |
| [M. Butt and T. Ahmed, paper on case markers in Hindi and Urdu](https://ling.sprachwiss.uni-konstanz.de/pages/home/butt/main/papers/butt-ahmed-final.pdf) | cited only |
| [M. R. Kale, A Higher Sanskrit Grammar, 7th edition: causatives (§808-810), agreement, syntax](https://archive.org/details/HigherSanskritGrammarKale7thEdition) | cited only; used for facts only; Used for facts only |
| [Mahopaniṣad](https://sa.wikisource.org/wiki/महोपनिषत्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Mammaṭa, Kāvyaprakāśa](https://sa.wikisource.org/wiki/काव्यप्रकाशः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Manusmṛti](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Manusmṛti) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Monier-Williams, A Sanskrit-English Dictionary, 1899: Sanskrit senses of words that mean something else in Hindi](https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php) | out of copyright; used for facts; cited only |
| [Muṇḍaka Upaniṣad](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Muṇḍakopaniṣad) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Māgha, Śiśupālavadha](https://sa.wikisource.org/wiki/शिशुपालवधम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [NCERT, Sanskrit textbook for class 10, chapter 10: how the hours are named (lesson B19)](http://ncert.nic.in/textbook/pdf/jsab110.pdf) | cited only |
| [Nārāyaṇa, Hitopadeśa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Hitopadeśa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Oliver Hellwig, Digital Corpus of Sanskrit (DCS), 2010–2024: word counts and the training sentences behind weights.json](https://github.com/OliverHellwig/sanskrit/tree/8aeed5a1343d0e48b64eb32af8c00e8c6eb29359/dcs/data/conllu) | CC BY 4.0 |
| [Oliver Hellwig, Digital Corpus of Sanskrit (DCS), word list and sense annotations, 2010–2024](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/lookup) | CC BY 4.0 |
| [P. Dwivedi and V. Chaturvedi, Saṃskṛta-Nibandha-Navanītam, 1973, introduction](https://archive.org/details/wsNZ_sanskrita-nibandha-navanitam-by-dr-paras-natha-dvivedi-and-vamshidhara-chaturved) | Modern book; only the names of the four parts are used, explained in our own words |
| [P. Scharf and M. Hyman, Linguistic Issues in Encoding Sanskrit (SLP1)](https://sanskritlibrary.org/Sanskrit/pub/lies_sl.pdf) | Used for facts only |
| [Panchal and Kulkarni 2019, on agreement of coordinated words](https://aclanthology.org/W19-7502v2.pdf) | cited only |
| [Patañjali, Mahābhāṣya, opening chapter](https://sa.wikisource.org/wiki/महाभाष्यम्/पस्पशाह्निकम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Pathak (ed.), Saṃskṛta Vāṅmaya kā Bṛhad Itihāsa VII, p. 530: a letter printed in the journal Saṃskṛtacandrikā](https://archive.org/details/uyqw-sanskrit-vangmaya-ka-brihat-ithas-vii-adhunik-sans) | Modern book; only short set phrases from the old letter are quoted |
| [Pañcatantra](https://sa.wikisource.org/wiki/पञ्चतन्त्रम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Pāṇini, Aṣṭādhyāyī, sūtra text: agreement 1.4.22 and 1.4.105-108, cases 1.4.24-55 and 2.3, voice 1.3, स and सो before a consonant 6.1.132-134, forms](https://ashtadhyayi.com/sutraani/) | ancient text; ancient text; used for facts and single examples; old text, out of copyright; used for facts and single examples; ancient text; read on ashtadhyayi.com (free to use with credit); old text, out of copyright; read on ashtadhyayi.com (free to use with credit); old text, out of copyright |
| [Pāṇinian Liṅgānuśāsana with the Siddhāntakaumudī comment, by rule](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/linganushasanam/data.txt) | ancient text; cited only |
| [Pāṇḍavagītā](https://sa.wikisource.org/wiki/पाण्डवगीता) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [R. Snell, "Ne Cracker", table of Hindi verbs that take ne](https://hindi.la.utexas.edu/wp-content/uploads/sites/8/2022/03/Ne_Cracker.pdf) | cited only |
| [R. Tripathi, Saṃskṛta Sāhitya kā Samagra Itihāsa IV, p. 2200: on Satya Vrat Shastri's published diary](https://archive.org/details/hvlo-sanskrit-sahitya-ka-samagra-itihas-chaturth-khanda) | Modern book; one fact is used |
| Research note 03, nominal inflection (paradigms, usual forms, gender, comparison) | our own |
| Research note 04, the finite verb (paradigms, voice, passive, derived verbs, prefixes) | our own |
| Research note 05, participles and other words made from verbs, §1-§5 | our own |
| Research note 08, numerals (cardinals and ordinals 1 to 100, declension) | our own |
| [Root list of ashtadhyayi.com, meanings in Hindi and English, transitivity, common roots (roots.tsv)](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/dhatu/data.txt) | free to use with credit to ashtadhyayi.com |
| [Date phrases in use: भारतम्, स्वातन्त्र्यदिनोत्सवः (Sanskrit Wikipedia); weekday in the locative: All India Radio bulletins](https://sa.wikipedia.org/wiki/भारतम्) | CC BY-SA 4.0; Set phrases; page text CC BY-SA 4.0 |
| sanstok research notes: dictionary check | Own work |
| sanstok research notes: idioms, maxims, sayings | Own work |
| sanstok research notes: learning to write, with a list of Hindi false friends | Own work |
| sanstok research notes: modern usage | Own work |
| sanstok research notes: numbers, dates, time; the section is named with each word | Own work |
| sanstok research notes: roles and cases | Own work |
| sanstok research notes: sentence syntax | Own work |
| [Sarveśvara Śarmā Peri, Madvṛttāntaḥ, Marburg 1999](https://archive.org/details/tocn_mad-vrittantah-kathamatha-cha-me-germany-desha-vasah-sanskrit-autobiography) | Modern book; one fact is used |
| [Shintani, Li & Ellis 2013, comprehension-based and production-based practice](https://doi.org/10.1111/lang.12001) | Used for facts only |
| [Shobhika font 1.05, IIT Bombay](https://github.com/Sandhi-IITBombay/Shobhika) | SIL Open Font License 1.1 |
| [Siddhāntakaumudī (ashtadhyayi.com data)](https://ashtadhyayi.com/) | Old work, out of copyright; used for facts and single examples |
| [Siddhāntakaumudī of Bhaṭṭoji Dīkṣita, by sūtra number](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt) | old text, out of copyright; read on ashtadhyayi.com (free to use with credit) |
| [Simple Standard Sanskrit, report](https://archive.org/details/simple-standard-sanskrit_202302) | cited only |
| [Somadeva, Kathāsaritsāgara](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Kathāsaritsāgara) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Table of case mismatches between Sanskrit and Hindi, Saṃsādhanī project](https://sanskrit.uohyd.ac.in/scl/) | cited only |
| [Tagging guidelines of the Saṃsādhanī project, University of Hyderabad](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf) | cited only |
| [तैत्तिरीयोपनिषत्, शिक्षावल्ली, अनुवाक 11 (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/तैत्तिरीयोपनिषदत्/शिक्षावल्ली) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0; Old work, out of copyright; page text CC BY-SA 4.0 |
| [Unicode Standard: Devanagari chart and chapter 12](https://www.unicode.org/versions/latest/core-spec/chapter-12/) | cited only; Used for facts only |
| [Tiro Devanagari Sanskrit font, The Indigo Project Authors](https://github.com/google/fonts/tree/main/ofl/tirodevanagarisanskrit) | SIL Open Font License 1.1 |
| [V. S. Apte, The Practical Sanskrit-English Dictionary, 1890](https://www.sanskrit-lexicon.uni-koeln.de/scans/AP90Scan/2020/web/webtc/indexcaller.php) | cited only |
| [V. S. Apte, The Student's Guide to Sanskrit Composition, §§427–437](https://archive.org/details/kri-292-a-students-guide-to-sanskrit-composition-12th-edition-1937-v.-s.-apte_202205) | Out of copyright (Apte died in 1892) |
| [V. S. Apte, The Student's Guide to Sanskrit Composition: agreement, passive of causatives (§47), order of adjectives (§405)](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925) | out of copyright |
| [Pāṇini, Aṣṭādhyāyī and Dhātupāṭha, with the derivation engine Vidyut 0.4.0 that applies them](https://github.com/ambuda-org/vidyut) | MIT; ancient text; Vidyut data MIT; ancient texts; Vidyut code and data MIT |
| [Vidyādhara Śāstrī, presidential address, Rajasthan Sanskrit Sahitya Sammelan, Kota, 26 December 1954](https://archive.org/details/rdwy-rajasthan-sanskrit-sahitya-sammelan-adhyakshiyam-a) | Modern text; only one-word and two-word set phrases are quoted |
| [Viśvanātha, Sāhityadarpaṇa](https://sa.wikisource.org/wiki/साहित्यदर्पणम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Viśvanātha, Sāhityadarpaṇa 6.314–336](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa.txt) | Old work; only its advice is described, no text is copied from this file |
| [Viṣṇupurāṇa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Viṣṇupurāṇa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Vyavahārasāhasrī: set phrases of greeting and courtesy (lessons A07 and B24)](https://sanskritdocuments.org/doc_z_misc_major_works/daily.html) | cited only; modern book, short set phrases |
| [Vyāsa, commentary on the Yogasūtra](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Yogasūtrabhāṣya) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Vācaspatya of Tārānātha, a Sanskrit dictionary of the 19th century](https://sa.wikisource.org/wiki/वाचस्पत्यम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Vālmīki, Rāmāyaṇa](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Rāmāyaṇa) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Vāmana, Kāvyālaṃkārasūtravṛtti](https://sa.wikisource.org/wiki/काव्यालङ्कारसूत्रवृत्तिः_(कामधेनुव्याख्यासहिता)) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Vāmana, Kāvyālaṅkārasūtra](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vAmana-kAvyAlaMkArasUtra.txt) | ancient text; cited only |
| [W. D. Whitney, Sanskrit Grammar, 2nd edition, 1889, by section](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)) | out of copyright |
| [W. D. Whitney, Sanskrit Grammar, chapters I-III (English Wikisource)](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29) | Public domain; page text CC BY-SA 4.0 |
| [W. D. Whitney, The Roots, Verb-forms and Primary Derivatives of the Sanskrit Language, 1885](https://archive.org/details/rootsverbformspr00whitrich) | out of copyright |
| [Yājñavalkyasmṛti](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Yājñavalkyasmṛti) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Yāska, Nirukta](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Nirukta) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
| [Śabdakalpadruma, a Sanskrit dictionary of the 19th century](https://sa.wikisource.org/wiki/शब्दकल्पद्रुमः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Śaṅkara, commentary on the Brahmasūtra](https://sa.wikisource.org/wiki/ब्रह्मसूत्रम्) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [Śukranīti](https://sa.wikisource.org/wiki/शुक्रनीतिसारः) | text in the public domain; Sanskrit Wikisource, CC BY-SA 4.0 |
| [अन्नम्भट्ट, तर्कसंग्रहः (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/तर्कसंग्रहः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [कल्हण, राजतरङ्गिणी, Bombay edition 1892 (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/पृष्ठम्:राजतरङ्गिणी_प्रथमो_भागः.djvu/१०) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [कालिदास, रघुवंशम् (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/रघुवंशम्/प्रथमः_सर्गः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [क्षेमेन्द्र, सुवृत्ततिलकम्, Kāvyamālā edition (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/सुवृत्ततिलकम्) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [भट्टनारायण, वेणीसंहारम्, अङ्क 3 (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/वेणीसंहारम्_(आङ्गलटिप्पणीसहितम्)/तृतीयोऽङ्कः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [भर्तृहरि, नीतिशतकम् (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/भर्तृहरिशतकत्रयी) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [भवभूति, उत्तररामचरितम्, अङ्क 4 (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/उत्तररामचरितम्_/चतुर्थोऽङ्कः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [मम्मट, काव्यप्रकाशः, उल्लास 7, quoting भवभूति, मालतीमाधवम् (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/काव्यप्रकाशः/सप्तमः_उल्लासः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [राजशेखर, काव्यमीमांसा (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/काव्यमीमांसा) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [वामन, काव्यालङ्कारसूत्रवृत्तिः, with the Kāmadhenu commentary (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/काव्यालङ्कारसूत्रवृत्तिः_(कामधेनुव्याख्यासहिता)/प्रथमाधिकरणम्/तृतीयोऽध्यायः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [श्रुतबोधः, with the Parīkṣopakāriṇī commentary; ascribed to Kālidāsa by tradition (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/श्रुतबोधः_(परीक्षोपकारिणीटीकासहितः)) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [सदानन्द, वेदान्तसारः (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/वेदान्तसारः) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [हितोपदेशः, मित्रलाभ, कथामुख (Sanskrit Wikisource)](https://sa.wikisource.org/wiki/हितोपदेशः०१) | Old work, out of copyright; page text CC BY-SA 4.0 |
| [Ṛgveda](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data/conllu/files/Ṛgveda) | text in the public domain; Digital Corpus of Sanskrit, CC BY 4.0 |
<!-- end of credits -->
