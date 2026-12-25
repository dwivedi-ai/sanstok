# Computational Sanskrit: what exists, how well it works, what can be reused (as of 22 December 2026)

## 1. Which word generators and analysers exist, and how reliable are they?

### Takeaway
vidyut-prakriya (MIT) is the strongest reusable component for producing Sanskrit words from grammatical specifications, but no accuracy percentage has been published for it and it has open bugs in real paradigms. The Heritage Platform and Samsaadhanii are the other two maintained full systems; their licences are more restrictive or less clear.

### Cited Findings

**vidyut (Ambuda)**
- It is a set of Rust crates with Python bindings: prakriya (word derivation), kosha (word lexicon), cheda (segmentation), sandhi, lipi (transliteration), chandas (metre). The README says "License: MIT". Last push seen: 2026-12-16 — [vidyut repository](https://github.com/ambuda-org/vidyut)
- vidyut-prakriya "currently implements more than 2,000 rules". It claims "excellent support" for nominal, verbal, kṛt and taddhita forms, and "moderate support for samāsas and weak support for accent rules" — [vidyut repository](https://github.com/ambuda-org/vidyut)
- The input must be fully specified (root, lakāra, person, number and so on). The program does not choose any of these for the caller — [Prasad, ISCLS 2024](https://aclanthology.org/2024.iscls-1.7.pdf)
- The authors describe about 25,000 source lines, just under 32,000 lines of tests and about 1.7 million snapshot examples. An informal benchmark puts it "almost three orders of magnitude faster than comparable open-source systems" — [Prasad, ISCLS 2024](https://aclanthology.org/2024.iscls-1.7.pdf)
- Stated limits: rule ordering is "ad-hoc", "We provide no explicit model of conflict resolution", anuvṛtti is not modelled, and some tests are disabled or marked TODO — [Prasad, ISCLS 2024](https://aclanthology.org/2024.iscls-1.7.pdf)
- Open issues seen on 2026-12-22 (35 open) include: samyac/tiryac/samrāj derived wrongly (#295); four rule-generation bugs in vidyut-sandhi, including n+ś and n+h copied from t, and no rules for final o (#275); eka not treated as a sarvanāma (#250); missing 7.3.44, which gives -ikā feminines (#247); wrong feminine of alpa (#229); root vīj missing (#181); kurvan missing from the kosha (#231) — [vidyut issues](https://github.com/ambuda-org/vidyut/issues)
- The published release, py-0.4.0, dates from 2025-01-22, so it is almost two years behind the repository — [vidyut releases](https://github.com/ambuda-org/vidyut/releases)
- vidyut-cheda uses a bigram part-of-speech and lemma-frequency model trained on the Digital Corpus of Sanskrit (DCS), at about 100 ślokas per second. Its README gives no accuracy figure — [vidyut-cheda README](https://github.com/ambuda-org/vidyut/tree/main/vidyut-cheda)

**Sanskrit Heritage Platform (Gérard Huet, INRIA)**
- Version 3.85, dated 2026-11-06. It offers declension, conjugation, sandhi, a segmenting reader and a tagged corpus. It is written in OCaml — [Heritage site](https://sanskrit.inria.fr/), [code](https://gitlab.inria.fr/huet/Heritage_Platform)
- Coverage limits in its own words: "We limit ourselves to classical Sanskrit, and do not cover precative, subjunctive, injunctive and conditional forms of the verbs." It does not generate primary nominal stems from roots, or secondary stems from primary ones, "because of overgeneration"; stems come from the lexicon — [Heritage linguistic resources](https://sanskrit.inria.fr/xml.html)
- Licence of the data: "All these linguistic data banks are Copyrighted Gérard Huet 1994-2026 ... Use of these linguistic resources is granted according to the Lesser General Public Licence for Linguistic Resources" (LGPLLR). The full morphology is downloadable as XML in WX and SLP1 — [Heritage linguistic resources](https://sanskrit.inria.fr/xml.html)
- Licence of the code: the site's LGPL statement is about the underlying Zen library: "The Zen library and its documentation are available as free software under the Gnu Lesser General Public License (LGPL)" — [Heritage site](https://sanskrit.inria.fr/)
- The Heritage_Platform repository has no licence file at its top level. Its source files carry an INRIA copyright line (for example `ML/sandhi.ml`: "©2019 Institut National de Recherche en Informatique et en Automatique") — [Heritage_Platform](https://gitlab.inria.fr/huet/Heritage_Platform)

**Samsaadhanii / SCL (University of Hyderabad)**
- It includes a morphological analyser and generator, sandhi joiner and splitter, compound generator, parser, sentence generator, Sanskrit-Hindi translation and an Aṣṭādhyāyī simulator. It is available as web forms or a Docker/Apache install; pushed 2026-12-03 — [SCL repository](https://github.com/samsaadhanii/scl), [web tools](https://sanskrit.uohyd.ac.in/scl/)
- Licence file: "GNU GENERAL PUBLIC LICENSE Version 2, June 1991" — [SCL COPYING](https://raw.githubusercontent.com/samsaadhanii/scl/master/COPYING)

**Others**
- sanskrit_parser: MIT, Python package plus REST API, pushed 2026-11-11. It warns: "Both over-generation (invalid forms/splits) and under-generation (missing valid forms/splits) are quite likely." — [sanskrit_parser](https://github.com/kmadathil/sanskrit_parser)
- SanskritVerb: PHP generator for verbs, nouns and sandhi; last push 2022-12-09; no licence detected — [SanskritVerb](https://github.com/drdhaval2785/SanskritVerb)
- PaniniVM (Kotlin, README badge Apache 2.0, commits on 2026-12-15) claims "1,124 executable Aṣṭādhyāyī sūtras from the 3,959-sūtra catalog", with an ordered trace of the rules applied. See section 6 — [PaniniVM](https://github.com/kaushalbx/PaniniVM)

**Independent accuracy test of sandhi tools (SandhiKosh, LREC 2018)**
- Exact string match, percent correct, for JNU / UoH (Samsaadhanii) / INRIA (Heritage). The figures describe the 2017-18 versions. All rows — [SandhiKosh paper](https://aclanthology.org/L18-1712.pdf)

| Test set | Joining: JNU / UoH / INRIA | Splitting: JNU / UoH / INRIA |
|---|---|---|
| Rule-based, internal sandhi | 14.0 / 24.0 / 52.7 | 6.8 / 18.0 / 2.0 |
| Rule-based, external sandhi | 28.8 / 29.5 / 50.8 | 16.9 / 36.4 / 29.2 |
| Literature (150 examples) | 35.3 / 86.7 / 85.3 | 8.7 / 65.3 / 67.3 |
| Bhagavadgītā | 23.6 / 73.1 / 82.1 | 4.9 / 45.5 / 70.8 |
| UoH corpus | 37.4 / 79.8 / 81.7 | 10.0 / 68.2 / 69.3 |
| Aṣṭādhyāyī | 16.9 / 64.9 / 65.2 | 0.7 / 9.7 / 18.9 |

- Splitters get credit if any one of their offered splits is right, so the splitting figures are upper bounds on single-answer accuracy — [SandhiKosh paper](https://aclanthology.org/L18-1712.pdf)
- Internal conflict: the paper's prose says UoH is best on the Literature and UoH corpora, which its own table does not show for every column — [SandhiKosh paper](https://aclanthology.org/L18-1712.pdf)

### Inferences
- An English-to-Sanskrit system can use vidyut-prakriya as its word-form back end. The hard decisions (root, voice, lakāra, stem, gender) remain with the caller.
- vidyut-sandhi should not be trusted for joining without its own test set, given issue #275.
- The Heritage data (LGPLLR) can serve as an independent check on vidyut forms. Two systems that agree give more confidence than either alone.
- Using Samsaadhanii code inside a distributed product brings GPL obligations. Calling it as a separate service or using it for offline checking is less entangling; this needs legal advice.

### Gaps
- No published accuracy percentage was found for vidyut-prakriya, vidyut-cheda or vidyut-sandhi.
- No post-2018 independent benchmark of the sandhi joiners was found.
- The Sanskrit Library's tools and terms were not opened. The JNU tools were seen only through SandhiKosh.
- The last two row labels in the splitting columns were inferred from table order, because the PDF text did not extract cleanly.
- The terms for the Heritage_Platform code itself (as opposed to Zen and the data) were not found in the files opened. Ask INRIA before reuse.

## 2. Can any system generate a Sanskrit sentence from a meaning representation?

### Takeaway
Yes. The Samsaadhanii sentence generator (2019) turns a table of stems, features and kāraka relations into an inflected sentence. It has no English front end, and the sections read give no accuracy percentage.

### Cited Findings
- **Input format.** Each row gives a word index, a stem with features (gender and number, or kṛt suffix, or lakāra), and a relation with the index of its head. Examples: `duryodhana {puṃ eka} — kartā 11` and `dṛś1 — pūrvakālaḥ 11`. The same format is the output of the group's dependency parser — [Kulkarni & Pai 2019](https://aclanthology.org/W19-7501.pdf)
- **Processing.** Four steps: assign case from the kāraka or an accompanying word (sūtras 2.3.2 to 2.3.50); copy case, gender and number to adjectives; compute person and number of the finite verb; map tense, aspect and mood to a lakāra — [Kulkarni & Pai 2019](https://aclanthology.org/W19-7501.pdf)
- **Evaluation.** "A list of around 1000 sentences is manually collected covering a wide range of syntactic phenomenon." Each was parsed, the parse was checked by hand, and the sentence was regenerated — [Kulkarni & Pai 2019](https://aclanthology.org/W19-7501.pdf)
- **Limits.** No taddhita generator and no feminine-suffix handler, so those stems must be supplied ready-made. Unknown words get a default paradigm. The user can pick the wrong relation (adhi+sthā needs karma, not adhikaraṇa). Genitive relations are under-specified. Causative agents were still in progress — [Kulkarni & Pai 2019](https://aclanthology.org/W19-7501.pdf)
- **Source code.** The OCaml source is in `skt_gen/Sentence` (including `sentence_generator.ml` and `input_from_parsed_struct.pl`) of a repository licensed under GPL v2 — [SCL sentence module](https://github.com/samsaadhanii/scl/tree/master/skt_gen/Sentence)
- **Successor work on the relation set.** Building the generator and parser "demanded a need for an enhancement as well as a revision of these relations". The revised set comes with tagging instructions and a treebank of around 4,000 sentences — [Kulkarni et al. 2020](https://aclanthology.org/2020.tlt-1.12.pdf)
- **Parser accuracy with that relation set.** On 1,858 sentences (8,244 tokens), exact match was 1,350 sentences, 86 failed, labelled attachment (LAS) averaged 85.5% and unlabelled (UAS) 91.5%. By source, LAS/UAS: grammar examples 89/97, ninth-grade textbook 82/89, learner material 88/92, Gītā verses (36 sentences) 70/76. Both answers are accepted where annotators may differ — [Kulkarni et al. 2020](https://aclanthology.org/2020.tlt-1.12.pdf)

### Inferences
- This input table is the best available model for a "compiler" intermediate representation. It is published, it is grounded in Pāṇini's sūtras, and it works in both directions (parser output equals generator input).
- That symmetry gives a self-check: generate a sentence, parse it, and compare relations. The check inherits the parser's own error rate (about 73% exact match, my arithmetic from 1,350/1,858).
- The missing piece is the step from English to this table: sense selection, relation labelling, voice and tense choice, and article/definiteness handling.

### Gaps
- No accuracy percentage for the generator was found in the sections read.
- No later generator paper, and no independent evaluation, was found.
- No published system linking an English parser or LLM to this format was found.

## 3. How well do segmentation, lemmatisation, tagging and parsing work?

### Takeaway
ByT5-Sanskrit is the strongest published general model: 90.11% of DCS 2018 sentences segmented perfectly. Joint segmentation, lemmatisation and tagging drops to about 61-74% perfect, so analysers are useful as checkers but are not a source of truth.

### Cited Findings

**Sentence segmentation, perfect match (PM) per sentence**

| Dataset | rcNN-SS | TransLIST | CharSS | ByT5-Sanskrit |
|---|---|---|---|---|
| DCS 2018 (509k sentences) | 85.2 | not reported | not reported | 90.11 |
| SIGHUM (99k) | 87.08 | 93.97 | 93.78 | 93.83 |
| Hackathon (89k) | 77.62 | 85.47 | 87.7 | 94.29 |

- Sources: rcNN-SS, TransLIST and ByT5-Sanskrit columns — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- Source: CharSS column (version of June 2025) — [CharSS](https://arxiv.org/pdf/2407.06331)

**Joint analysis (ByT5-Sanskrit, DCS April 2024, 601,403 sentences, test set skewed to Vedic), PM by sentence / paragraph**
- Segmentation 84.61 / 88.21; lemmatisation 79.88 / 83.96; segmentation plus morphology 63.86 / 74.38; all three together 61.27 / 74.31 — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- Of 150 disagreements examined, 80 (53.3%) were gold errors or valid alternatives. The main true errors were case endings that look the same — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- Forms without sandhi were not consistently recorded for "65.8% of all words in the DCS, primarily from classical Sanskrit"; a heuristic fills them in — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- "Our model currently does not adequately address the homonymy of words." 7.5% of DCS lemmata have a homonym — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- Availability: the paper states Apache 2.0, contradicted by the absence of any licence file or tag in the [repository](https://github.com/dharmamitra/byt5-sanskrit-analyzers) and on the [model page](https://huggingface.co/buddhist-nlp/byt5-sanskrit) — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)

**Single-word sandhi and compound splitting**
- UoH plus SandhiKosh, split accuracy: UoH tool 47.2, INRIA tool 59.9, DD-RNN 79.5, Sandhi Prakarana 86.8, CharSS (ByT5) 93.5 — [CharSS](https://arxiv.org/pdf/2407.06331)
- Gemma-3 4B fine-tuned: 87.7% exact match on about 2,000 held-out UoH pairs — [Gemma Sutras 2025](https://aclanthology.org/2025.winlp-main.35.pdf)
- A 0.55M-parameter compound segmenter, on 29,977 isolated words: 81.24% of words fully right, against 73.39% for ByT5-Sanskrit used without its normal sentence context. Its errors: nesting above four components 31%, rare sandhi 27%, boundary ambiguity 22%, annotation noise 20% — [Two-phase segmenter, ISCLS 2026](https://aclanthology.org/2026.iscls-1.6.pdf)

**Dependency parsing (UAS / LAS)**
- Prose treebank (about 1,500 train, 1,000 test sentences): 80.97 / 72.86. Śiśupālavadha: 81.08 / 74.37 in prose order, but 40.02 / 35.70 in verse order — [Sandhan et al.](https://arxiv.org/pdf/2004.08076)
- Vedic (24,807 sentences), ByT5-Sanskrit from surface text only: 86.54 / 81.54; with gold features 89.04 / 84.58 — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)

**Compound type identification**
- SaCTI reports a gain of 6.1 points accuracy and 7.7 points F1 over the previous best by using sentence context — [SaCTI 2022](https://arxiv.org/abs/2208.10310)
- DepNeCTI handles nested compounds and beats its best baseline by 13.1 F1 points on average — [DepNeCTI 2023](https://arxiv.org/abs/2310.09501)
- A rule-based version inside the Samsaadhanii parser observed 59 compound sub-types — [WSC-CSDH 2025](https://aclanthology.org/2025.wsc-csdh.7.pdf)

**LLMs and recent work**
- Padamitra (EMNLP Findings 2026, 31,316 triples): over-segmenting sandhi and samāsa is the dominant failure. Gold segmentation raises Meaning Faithfulness from 0.787 to 0.872, while predicted segmentation "adds little" — [Padamitra](https://aclanthology.org/2026.findings-emnlp.2007.pdf)
- Poetry-to-prose: ByT5-Sanskrit scores BLEU 38.63 (Mahābhārata) and 39.50 (Rāmāyaṇa), against 33.12 and 31.95 for the best fine-tuned LLM (Phi4-14B) — [2511.08145](https://arxiv.org/pdf/2511.08145)

**Can these numbers be compared?**
- Within one row of the first table (same dataset), broadly yes, although CharSS was trained and run separately from the other three. Across rows, no: these are different datasets — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920), [CharSS](https://arxiv.org/pdf/2407.06331)
- SandhiKosh "any offered answer counts" scores ([paper](https://aclanthology.org/L18-1712.pdf)), exact match on UoH pairs and sentence-level PM measure different things and must not be ranked together — [CharSS](https://arxiv.org/pdf/2407.06331)

### Inferences
- About half of the "errors" examined for the best model are not errors. PM above roughly 90% is therefore partly a measure of agreement with annotation conventions.
- For a writer tool, generation is easier to get right than analysis. Keeping the derivation (stem, ending, rule) at generation time avoids having to recover it later with a 61-74% analyser.
- Verse order halves parser accuracy, so plain prose output is easier to check by machine.

### Gaps
- Hellwig & Nehrdich 2018 (the rcNN-SS paper) was read only through later papers' tables.
- The Heritage segmenter validation against the DCS (WSC-CSDH 2023) did not extract and is unread.
- 9th ISCLS (20-22 January 2027) has listed papers that are not yet available, including "Switching the Convention", "Can Hunspell Handle Sanskrit Compounding?" and "Novelty-Stratified Evaluation of Sanskrit Compound Classification" — see [ISCLS papers](https://iscls.github.io/papers.html).

## 4. What do ML tokenizers do to Sanskrit, and what alternatives have been proposed?

### Takeaway
General tokenizers spend 1.2 to 8 times as many tokens on Sanskrit as on parallel English. Indic-tuned vocabularies narrow the gap, but no published tokenizer was found that is sandhi-aware, fully reversible and shown to improve downstream results.

### Cited Findings

**Token totals on parallel FLORES-200 text** — [tokenization-fairness data](https://raw.githubusercontent.com/AleksandarPetrov/tokenization-fairness/main/assets/tokenization_lengths_validated.csv)

| Tokenizer | Sanskrit | English | Ratio |
|---|---|---|---|
| MuRIL | 65,020 | 53,946 | 1.21 |
| NLLB | 83,318 | 59,548 | 1.40 |
| XLM-R | 85,075 | 59,656 | 1.43 |
| BLOOM | 86,484 | 53,174 | 1.63 |
| mT5 | 108,350 | 65,729 | 1.65 |
| ByT5 (bytes) | 682,390 | 259,396 | 2.63 |
| LLaMA (first generation) | 278,094 | 60,621 | 4.6 |
| Qwen | 246,157 | 53,726 | 4.6 |
| cl100k_base (GPT-4) | 264,225 | 52,835 | 5.0 |
| GPT-2 | 417,136 | 52,567 | 7.9 |

**Tokens per word (fertility), Sanskrit, newer tokenizers, lower is better** — [MUTANT, 2511.03237v2](https://arxiv.org/pdf/2511.03237v2)

| Tokenizer | Sanskrit | English |
|---|---|---|
| MUTANT-Indic | 2.59 | 1.12 |
| Gemma-3 | 3.37 | 1.39 |
| Sutra | 3.76 | 1.17 |
| Sarvam-2B | 3.78 | 1.66 |
| GPT-OSS | 3.89 | 1.33 |
| LLaMA-4 | 4.12 | 1.34 |
| Mistral-Nemo | 4.34 | 1.41 |
| Llama-3.2-1B | 4.86 | 1.35 |
| DeepSeek-R1 | 5.07 | 1.34 |
| Qwen3-32B | 8.04 | 1.41 |

- With 128k vocabularies trained for 17 Indian languages, Sanskrit fertility on the FLORES-200 dev set was 1.95 to 2.06, whichever way languages were clustered — [2506.17789](https://arxiv.org/pdf/2506.17789)
- In that study Unicode normalisation of nasal-plus-consonant spellings to anusvāra changed 2.88% of the words in the Sanskrit FLORES test text and lowered fertility slightly (for example 1.994 to 1.969) — [2506.17789](https://arxiv.org/pdf/2506.17789)
- IndicTrans2 uses separate vocabularies of 32K (English) and 128K (Indic) and converts Indic scripts to Devanagari — [Saamayik paper](https://arxiv.org/pdf/2305.14004)
- ByT5 sequences average 157 units against 30 for mBART on the same Sanskrit data — [Saamayik paper](https://arxiv.org/pdf/2305.14004)
- On 701 Gītā verses, characters per token were 1.13 for cl100k, 2.38 for o200k, 2.65 for Gemini and 5.07 for a Sanskrit SentencePiece model with 8k vocabulary. The paper concludes Sanskrit is token-efficient, but it compares terse verse with expanded translations — [2601.06142](https://arxiv.org/pdf/2601.06142)
- A 2024 study gives Sanskrit normalised sequence length 0.5 for GPT-4o, 1.083 for GPT-4, 0.583 for Llama 3.1 and 0.667 for SUTRA and Indic Gemma (lower is better) — [2411.12240](https://arxiv.org/pdf/2411.12240)

**Proposals aimed at Sanskrit**
- BHARATI (July 2026) resolves sandhi with the Heritage splitter before training. It reports 1.62 tokens per Sanskrit word, against 1.99 for mBART and 9.13 for GPT-2, on 70 sentences. A 500-sample check found about 87% of junctions right — [BHARATI](https://arxiv.org/pdf/2607.23319)
- n-akṣaras: using sequences of akṣaras as units "reduces the need for sandhi resolution, making it much easier to use on raw text". The test case was text reuse in Amarakośa commentaries, not language modelling — [n-akṣaras](https://arxiv.org/abs/2301.12969)
- Byte-level models give the best published segmentation and tagging (section 3) without a designed vocabulary — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- SentencePiece describes detokenisation as "a simple, lossless string join operation". Its model file also "contains the entire normalization rules", so losslessness is relative to the normalised text — [SentencePiece README](https://raw.githubusercontent.com/google/sentencepiece/master/README.md)

### Inferences
- **Lossless versus normalising is the main design choice.** Splitting sandhi before tokenising changes the text, and with about 87% correct junctions it cannot be undone reliably. A lossless design must store the surface string plus the split as annotation, or use reversible join operators.
- The token tables are not comparable with each other: one counts whole-corpus tokens, one counts tokens per whitespace word, and the corpora differ. "Tokens per word" also penalises Sanskrit for writing several words together.
- A tokenizer that shares units with the generator (stem, ending, sandhi join) is possible for text the system itself writes, because the true split is known. For third-party text it depends on a segmenter.
- Values in 2411.12240 look like multiples of 1/12, which suggests very short test samples. Treat them as weak evidence.

### Gaps
- No published figure was found for Claude's tokenizer on Sanskrit.
- No published test shows that sandhi-aware or morphology-aware tokenisation improves English-to-Sanskrit translation.
- Seen in search results only, not opened: the indictok-256k and indictok-acu model cards (akṣara-splitting rates), akshara-tokenizer on PyPI, and Constrained BPE (2504.10335, Hindi and Marathi).

## 5. How good is English-to-Sanskrit machine translation?

### Takeaway
It is weak, and clearly weaker than Sanskrit-to-English. The best published human rating found for English-to-Sanskrit is 3.68 out of 5 (IndicTrans2, 2023), and automatic metrics disagree about which system is best.

### Cited Findings

**IndicTrans2 study (TMLR, December 2023), columns NLLB-1.2B / NLLB-54B / IndicTrans2 / Google** — [IndicTrans2](https://arxiv.org/pdf/2305.16307)

| Test set | En→Sa chrF++ | En→Sa BLEU | Sa→En chrF++ | Sa→En BLEU |
|---|---|---|---|---|
| IN22-Gen | 25.5 / 28.1 / 38.8 / 32.0 | 3.7 / 4.3 / 11.1 / 5.5 | 48.2 / 51.3 / 54.8 / 53.8 | 24.2 / 27.2 / 29.8 / 28.6 |
| IN22-Conv | 26.4 / 30.3 / 35.5 / 32.8 | 2.8 / 4.7 / 6.3 / 5.2 | 38.9 / 40.2 / 48.3 / 49.2 | 17.8 / 17.2 / 26.1 / 26.7 |
| FLORES-200 | 25.8 / 27.1 / 31.6 / 31.3 | 2.2 / 2.3 / 3.2 / 3.4 | 47.8 / 50.7 / 51.6 / 51.2 | 23.3 / 26.1 / 26.6 / 25 |

- **Human evaluation, En→Sa**, XSTS scale 1-5 after calibration: Google 2.87, NLLB-54B 2.83, IndicTrans2 3.68 (before calibration 3.23, 3.19, 4.05) — [IndicTrans2](https://arxiv.org/pdf/2305.16307)

**Newer systems, En→Sa, FLORES subset of IndicGenBench, chrF++ (October 2026)** — [Table C.1, NVIDIA & AI4Bharat](https://arxiv.org/pdf/2610.26006)

| System | Sanskrit | Hindi, for scale |
|---|---|---|
| IndicTrans2 1B | 30.0 | 58.1 |
| Sarvam-Translate 4B | 29.5 | 57.3 |
| Gemma-4-31B-it (best setting) | 28.8 | 55.8 |
| TranslateGemma-12B / 27B | 26.0 / 25.5 | 50.5 / 51.7 |
| Qwen3.6-27B | 18.9 | 52.1 |

- So in October 2026 the 2023 IndicTrans2 model still led this comparison for Sanskrit — [NVIDIA & AI4Bharat](https://arxiv.org/pdf/2610.26006)

**Contemporary prose (Saamayik, 2024), BLEU / chrF** — [Saamayik](https://arxiv.org/pdf/2305.14004)

| Setting | ByT5 | mBART | IndicTrans (fine-tuned) | Google |
|---|---|---|---|---|
| En→Sa, in domain | 28.7 / 44.4 | 27.2 / 46.6 | 11.3 / 46.6 | not extracted |
| En→Sa, out of domain (Mann ki Baat) | 7 / 21.4 | 7.1 / 22.6 | 0.6 / 26.7 | 1.9 / 35 |
| Sa→En, in domain | 31.1 / 55.7 | not extracted | 37 / 58.2 | not extracted |
| Sa→En, out of domain | not extracted | not extracted | 14.5 / 42.7 (not fine-tuned) | 13.9 / 44.7 |

- Out of domain, BLEU ranks ByT5 and mBART above Google while chrF ranks Google first — [Saamayik](https://arxiv.org/pdf/2305.14004)
- Training on epic verse (Itihasa) instead gives only 4.3-4.6 BLEU on modern prose — [Saamayik](https://arxiv.org/pdf/2305.14004)
- A November 2026 study with IndicTrans2 on Saamayik: En→Sa 10.05 BLEU / 39.50 chrF; Sa→En 30.49 BLEU in domain and 16.42 out of domain — [2611.18605](https://arxiv.org/pdf/2611.18605)

**Verse (Itihasa, WAT 2021)**
- En→Sa best 7.59 BLEU / 24.3 chrF; statistical Moses 0.21 / 25.9; Sa→En best 7.49 BLEU — [Itihasa](https://aclanthology.org/2021.wat-1.22.pdf)

**LLMs**
- IndicGenBench 2024, FLORES, one-shot chrF: PaLM-2-L 34.3 En→Sa and 59.4 Sa→En; GPT-4 29.3 and 51.5 (column order inferred from neighbouring tables) — [IndicGenBench](https://arxiv.org/pdf/2404.16816)
- Mitrasamgraha (January 2026, **Sa→En only**), chrF / GEMBA: Google Translate 28.28 / 56.09; GPT-4o 32.63 / 82.37; Claude 3.7 Sonnet 33.42 / 86.24; Gemini 2.0 Flash 34.24 / 87.04; IndicTrans2 16.76 / 12.23 — [Mitrasamgraha](https://arxiv.org/pdf/2601.07314)
- MITRA-QWEN 9B publishes Tibetan→Sa and Chinese→Sa scores (GEMBA 81.4 and 79.3, LLM-judged) but none for En→Sa, and says directions into Sanskrit "are weaker" — [model card](https://huggingface.co/buddhist-nlp/mitra-qwen35-translate)

**Rule-based systems**
- EtranS (2012) handles simple and compound sentences, active or passive, in three tenses. Its authors tested five hundred sentences and report "ninety-nine percent of correctness for the small sentences and ninety percent accuracy for the extra-large sentences" — [EtranS](https://thesai.org/Downloads/SpecialIssueNo4/Paper_7-EtranS-A_Complete_Framework_for_English_To_Sanskrit_Machine_Translation.pdf)
- Mishra & Mishra's system combines rules with case-based reasoning and neural matching, and makes "limited use of syntax" with "limited parsing" of the English (abstracts only) — [2012 rule-based paper](https://doi.org/10.1504/ijaip.2012.048144), [2010 paper](https://doi.org/10.1504/ijkesdp.2010.037494)
- They also proposed part-of-speech-weighted BLEU and METEOR for En→Sa (abstract only) — [2012 evaluation paper](https://doi.org/10.1504/ijcaet.2012.047815)

**Do metrics match human judgement?**
- For Sanskrit-to-English, BLEU and chrF correlate weakly with experts; BLEURT and LLM-based GEMBA do much better. Seven human Gītā translations score only 25.2 BLEU / 44.0 chrF against each other — [Mitrasamgraha](https://arxiv.org/pdf/2601.07314)
- For English into Indian languages overall, XSTS had Spearman correlation 0.49 with BLEU, 0.12 with chrF++ and none with COMET. This is across languages, not specific to Sanskrit — [IndicTrans2](https://arxiv.org/pdf/2305.16307)
- For Sanskrit output in poetry-to-prose conversion, Kendall's Tau (word order) tracked one expert's ratings of 50 outputs (0.818) and BLEU did not — [2511.08145](https://arxiv.org/pdf/2511.08145)

**Error types**
- Google Translate, mostly Sa→En probes (2023): inconsistent output across variants, Hindi/Urdu words "totally absent in Sanskrit" used for chair, table and weather, unknown words mapped to similar-sounding ones, and sandhi and homonym ambiguity mishandled — [CLASP 2023](https://aclanthology.org/2023.clasp-1.16.pdf)
- Word-sense errors in Google's Gītā translation have a published taxonomy (Sa→En) — [ISCLS 2024](https://aclanthology.org/2024.iscls-1.2.pdf)

### Inferences
- Scores from different tables must not be compared. The test sets, chrF versus chrF++, tokenisation and direction all differ. IndicTrans2 alone gets 31.6 and 30.0 on FLORES-type En→Sa in two studies.
- One reference and free word order make BLEU a poor target for Sanskrit output. A system should be judged on grammatical checks plus expert ratings of meaning.
- EtranS's 99% is self-reported, on the authors' own sentences, with no shared test set. It shows that short controlled sentences are feasible, not that open text is.
- The evidence points towards a hybrid design. LLMs score well on meaning when reading Sanskrit, but nobody has published how correct their forms are when writing it. Deterministic generators produce forms but do not choose meanings.

### Gaps
- No human error annotation of modern LLM output for English-to-Sanskrit was found. This is the most important missing measurement.
- No En→Sa score for current Claude, GPT or Gemini models was found.
- Who judged EtranS's sentences, and how, was not stated in the passages read. Mishra & Mishra's full papers were not opened.
- Samasāmayik (92,196 Hindi-Sanskrit pairs) reports baselines, but the values did not extract — [Samasāmayik](https://arxiv.org/abs/2603.24307).

## 6. Is Sanskrit a formal language, an interlingua or a programming language?

### Takeaway
No for ordinary Sanskrit, which is ambiguous like any natural language. What Briggs praised in 1985 was the technical paraphrase style of the grammarians and logicians, and that style, with kāraka relations, is a sound basis for an intermediate representation.

### Cited Findings
- Briggs claims grammarians had "a method for paraphrasing Sanskrit in a manner that is identical not only in essence but in form with current work in Artificial Intelligence". He refers to "this specific, unambiguous form of Sanskrit", meaning the technical paraphrase — [Briggs 1985](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/download/466/402)
- Amba Kulkarni (2020): "Rick Briggs does not say ANYTHING about the suitability of 'SANSKRIT LANGUAGE' for computers" — [Indology list](https://list.indology.info/pipermail/indology/attachments/20200412/fd31c5f0/attachment.htm)
- Madhav Deshpande: "it is not the Sanskrit language as such, but the theories of language developed by Indian grammarians and philosophers that are useful in NLP" — [Indology list](https://list.indology.info/pipermail/indology/attachments/20200412/fd31c5f0/attachment.htm)
- Measured ambiguity: identical case endings are the main true error of the best analyser, and *veda* alone has four recorded lemmata — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)
- Kāraka relations are already used as a machine representation, for both parsing and generation — [Kulkarni et al. 2020](https://aclanthology.org/2020.tlt-1.12.pdf)

**Programming languages**
- **PaniniVM** is the closest to a "Sanskrit compiler". Source is written as stem plus affix, for example `द्वि + औट् त्रि + शस् च युज् + णिच् + लोट् + सिप्`. Case endings set data flow and verbal roots select operations. It requires that every valid program be grammatical Sanskrit under its rules — [PaniniVM](https://github.com/kaushalbx/PaniniVM)
- Its limit: it "accepts annotated morphological notation, not ordinary surface Sanskrit" — [PaniniVM](https://github.com/kaushalbx/PaniniVM)
- **Smrti** is a compiled language "based on Sanskrit vocabulary" with subject-object-verb statements, targeting x86_64 Linux — [Smrti](https://github.com/revanthnemtoor/smrti_lang)
- **Vedic** is an interpreter in Rust for "a Sanskrit programming language" — [Vedic](https://github.com/vedic-lang/vedic)

### Inferences
- "Compiler" fits this project if it means: English → checked meaning table → inflected words → sandhi and script. It does not fit if it means that Sanskrit output will be unambiguous to every reader.
- Smrti and Vedic appear to use Sanskrit words as keywords; they offer nothing for translation. PaniniVM's typed AST and rule trace are worth studying.
- If exact recovery of meaning matters, ship the kāraka table alongside the Sanskrit text.

### Gaps
- PaniniVM's claims come from its own README. No independent evaluation was found.
- Srihari, Rapaport & Kumar 1987, on Sanskrit-style knowledge representation, did not extract and is unverified.
- Other keyword languages (sanskritayam, sanskrit-py, panini-lang, Vak) were seen only in search results.

## 7. Which corpora exist, and what may be done with them?

### Takeaway
The DCS (CC BY 4.0) is the best openly licensed analysed corpus. Contemporary English-Sanskrit prose is scarce: Saamayik has about 53,000 pairs, and most other parallel data is verse, mined or machine-made.

### Cited Findings

**Parallel**

| Corpus | Size | Register | Licence as stated | Known problems |
|---|---|---|---|---|
| [Saamayik](https://github.com/ayushbits/Saamayik) | ~53,000 En-Sa | Modern prose: Spoken Tutorials 23,835; NIOS 11,356; Bible 7,838; Gitasopanam 5,885; Mann ki Baat 4,047 | "This dataset is released under the MIT License" ([card](https://huggingface.co/datasets/acomquest/Saamayik)) | Component rights may differ; the Bible part is an 1851 text |
| [Itihasa](https://github.com/rahular/itihasa) | 93,000 śloka pairs | Epic verse, archaic English | No licence file; Hugging Face tag apache-2.0 | OCR errors, typos |
| [Mitrasamgraha](https://github.com/dharmamitra/mitrasamgraha-dataset) | 391,548 pairs (paper) | Classical, wide range | No overall licence; catalogue marks 47 texts CC0 and two BY-NC-ND | OCR and alignment noise |
| [BPCC](https://github.com/AI4Bharat/IndicTrans2) | 278,374 Sanskrit pairs | Mostly mined | Mined CC0 ("no rights reserved"); human-translated Wiki and Daily parts CC-BY-4.0 | About 244,000 are filtered NLLB mined pairs |
| [Samasāmayik](https://arxiv.org/abs/2603.24307) | 92,196 **Hindi**-Sanskrit | Contemporary | Not found | No English side |

- BPCC Sanskrit counts (244.1k existing mined, 27.7k Wiki, 5.4k Daily; total 278,374) — [IndicTrans2](https://arxiv.org/pdf/2305.16307)
- NLLB's 3,095,396 mined En-Sa pairs shrank to 244,367 after quality filtering, so about 92% was discarded — [IndicTrans2](https://arxiv.org/pdf/2305.16307)
- IN22 test sets are CC-BY-4.0 and IndicTrans2 model checkpoints are MIT — [IndicTrans2 README](https://raw.githubusercontent.com/AI4Bharat/IndicTrans2/main/README.md)

**Monolingual**
- **DCS**: "licensed under the Creative Common BY 4.0 (CC BY 4.0) license"; the CoNLL-U release has 744,757 lines and 5,464,818 words with lemma and morphology, "verified by one annotator" — [DCS repository](https://github.com/OliverHellwig/sanskrit)
- **GRETIL**: sampled files (Amaruśataka, Meghadūta) carry "Distributed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License" — [GRETIL Meghadūta](http://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_kAlidAsa-meghadUta.xml)
- **Sangraha**: 14,892M Sanskrit tokens, of which 13,553M are synthetic (machine translated with IndicTrans2) and 1,329M come from verified sources — [Sangraha paper](https://arxiv.org/pdf/2403.06350). Card licence: cc-by-4.0 — [Sangraha card](https://huggingface.co/datasets/ai4bharat/sangraha)
- **Nemotron-Pretraining-Indic-v1** (October 2026) contains Sanskrit machine-translated from English by Bodhan-MT and filtered by a Gemma-4 judge, about 22.8 billion tokens — [2610.26006](https://arxiv.org/pdf/2610.26006)
- **Sanskrit Wikipedia**: 12,603 articles and about 3.55 million words on 2026-12-22 — [Wikipedia API](https://sa.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json)

**Treebanks and sandhi data**
- UD Vedic: 27,182 sentences, 206,440 tokens, CC BY-SA 4.0 — [UD Vedic](https://github.com/UniversalDependencies/UD_Sanskrit-Vedic)
- UD UFAL: 230 Pañcatantra sentences, 1,843 words, CC BY-SA 4.0 — [UD UFAL](https://github.com/UniversalDependencies/UD_Sanskrit-UFAL)
- SandhiKosh: "provided below free of cost for research purposes only" — [SandhiKosh README](https://raw.githubusercontent.com/sanskrit-sandhi/SandhiKosh/master/README.txt)
- "A Dataset for Sanskrit Word Segmentation" (2017): CC BY 4.0 — [Zenodo 803508](https://zenodo.org/records/803508)

### Inferences
- For commercial use, the cleanest set is DCS, the BPCC Wiki and Daily parts, UD (share-alike) and the 2017 segmentation dataset. GRETIL (non-commercial) and SandhiKosh (research only) should be kept out of a commercial product.
- A licence tag from an aggregator does not settle rights in the source texts. This affects Saamayik's Bible, NIOS and broadcast parts most.
- More than 90% of Sangraha's Sanskrit, and all of Nemotron's as described, is machine output. Training on it teaches translationese and the translator's errors, and it should not be used as evidence of correct usage.

### Gaps
- Not every GRETIL file was checked; terms may vary by file.
- The Hyderabad treebank's licence was not found.
- The Santham Sanskrit-Tamil corpus (ISCLS 2026) was not read.
- The Nemotron token figure is read from an unlabelled row; "billions" and the column meaning are inferred from the table's totals.

## 8. Which English-to-Sanskrit dictionaries can be used, and under what licence?

### Takeaway
The Cologne digital files of Apte, Monier-Williams and Borooah state **CC BY-NC-SA 3.0** in their own headers, so they are non-commercial unless the rights holders agree otherwise. The 19th-century books themselves are old enough to be public domain, so new transcriptions from scans are the safe commercial route.

### Cited Findings

**The three classic English-Sanskrit dictionaries (record counts are mine, from the data files)**

| Dictionary | Printed | Records | Header |
|---|---|---|---|
| Apte, *Student's English-Sanskrit Dictionary* (AE) | First ed. Poona 1884 | 11,359 | [aeheader.xml](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml) |
| Monier-Williams, *English and Sanskrit* (MWE) | London 1851 | 32,378 | [mweheader.xml](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/mwe/mweheader.xml) |
| Borooah (BOR) | Calcutta 1877-1881 | 24,609 | [borheader.xml](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/bor/borheader.xml) |

**What the licence text says**
- All three headers, and that of Monier-Williams' Sanskrit-English dictionary, read: "Copyright © 2014 The Sanskrit Library and Thomas Malten. All rights reserved other than those granted under the Creative Commons Attribution Non-Commercial Share Alike license ... by-nc-sa/3.0" and "Permission is granted to build upon this work non-commercially" — [AE header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml)
- The project now points to those headers: "the license is per dictionary: each dictionary's terms are stated in its own header file ... so check that file before reuse" — [Cologne guide, December 2026](https://sanskrit-lexicon.github.io/csl-guides/users/downloads-and-data)
- The guide's own licence file adds: "DICTIONARY DATA IS NOT COVERED BY THIS LICENSE" — [csl-guides LICENSE](https://raw.githubusercontent.com/sanskrit-lexicon/csl-guides/main/LICENSE)
- The project's audit of 4 December 2026 counts 46 dictionaries: 35 CC BY-NC-SA 3.0, 7 GPL-3.0, 2 CC BY 4.0 (lan, pwkvn), 1 all rights reserved (ap), 1 without metadata. It says "No dictionary header stated CC BY-SA 4.0" and calls itself a "metadata audit, not legal advice" — [LICENSE_SURVEY.md](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/docs/LICENSE_SURVEY.md)

**Conflicts on record**
- Until 4 December 2026 the same guide page said the dictionary repositories "carry a **CC BY-SA 4.0** license", contradicted by the [current page](https://sanskrit-lexicon.github.io/csl-guides/users/downloads-and-data) — [old revision](https://raw.githubusercontent.com/sanskrit-lexicon/csl-guides/2f2a311e7c551bfbb08d91ff45d0ed165f2c564c/docs/users/downloads-and-data.md)
- The separate Apte repository still says "License (digital edition): CC BY-SA 4.0", contradicted by the [AE header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml). The Borooah repository does the same — [ApteES](https://github.com/sanskrit-lexicon/ApteES), [BOR](https://github.com/sanskrit-lexicon/BOR)
- The AE source edition is also disputed: the header names a 1964 Motilal Banarsidass printing, contradicted by the README's "1920 edition" ([ApteES](https://github.com/sanskrit-lexicon/ApteES)) — [AE header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml)

**Modern vocabulary**
- AI4Bharat Indic Glossaries lists 130,042 English-Sanskrit entries and says "The datasets are licensed under: CC BY 4.0". Its sources include IndoWordNet, Bharatavani and CSTT — [Indic-Glossaries](https://github.com/AI4Bharat/Indic-Glossaries)
- Sanskrit WordNet 1.4 is offered for download by IIT Bombay; the page shows no licence — [Sanskrit WordNet](https://www.cfilt.iitb.ac.in/wordnet/webswn/index.php)
- The pyiwn tool for IndoWordNet has a CC BY-SA 4.0 licence file, contradicted by the "MIT" on [PyPI](https://pypi.org/project/pyiwn/) — [pyiwn LICENSE](https://raw.githubusercontent.com/cfiltnlp/pyiwn/master/LICENSE.txt)

### Inferences
- **Working rule:** treat the Cologne AE, MWE, BOR and MW files as non-commercial and share-alike. The CC BY-SA statements in sibling repositories are weaker evidence, because the project itself withdrew that wording and now defers to the headers. Written confirmation from The Sanskrit Library and Thomas Malten would settle it.
- **Public domain by age:** the texts of 1851, 1877-81 and 1884 (and Apte's posthumous 1914 edition) should be free of copyright in most countries. A later reprint's new preface or corrections may not be. This is reasoning from dates, not legal advice.
- Copying facts such as "word X is attested as a translation of Y" is different from copying the marked-up file. A licence review should decide where the line falls.
- None of the three covers technology, administration or modern life. Coinages need a separate, reviewed list with sources.

### Gaps
- The authors' death dates and each country's copyright term were not checked.
- How many of the 130,042 glossary entries come from IndoWordNet or CSTT, and whether those owners agreed to CC BY 4.0, is not stated.
- CSTT trilingual glossaries with Sanskrit are mentioned in a search summary of its 2023-24 report; they were not opened.
- No licensed digital copy of a modern spoken-Sanskrit dictionary (for example from Samskrita Bharati) was found.
- The LGPLLR Heritage dictionary is Sanskrit-French, so it does not fill this gap directly.

## 9. Which published gaps matter most for an English-to-Sanskrit system?

### Takeaway
Word formation is largely solved and reusable. The unsolved parts are English meaning → kāraka structure, choosing the right Sanskrit word, and measuring whether the Sanskrit output is correct.

### Cited Findings
- **No English front end.** The only published semantic-input generator found expects a person to supply stems, features and relations — [Kulkarni & Pai 2019](https://aclanthology.org/W19-7501.pdf)
- **Weak translation into Sanskrit.** The best system scores 30.0 chrF++ for Sanskrit against 58.1 for Hindi on the same benchmark — [NVIDIA & AI4Bharat 2026](https://arxiv.org/pdf/2610.26006)
- **No error study into Sanskrit.** The 2023 Google Translate study left English-to-Sanskrit to future work — [CLASP 2023](https://aclanthology.org/2023.clasp-1.16.pdf)
- **Metrics checked mainly for English output.** The expert-correlation study covers Sanskrit-to-English only — [Mitrasamgraha](https://arxiv.org/pdf/2601.07314)
- **Unmeasured generators.** vidyut-prakriya publishes test counts, not accuracy — [Prasad 2024](https://aclanthology.org/2024.iscls-1.7.pdf)
- **Little modern prose.** Saamayik has about 53,000 pairs, and models trained on it fall from 28.7 to 7 BLEU outside its domain (ByT5, En→Sa) — [Saamayik](https://arxiv.org/pdf/2305.14004)
- **Word sense.** Sense disambiguation works on dominant senses and is weak on secondary ones — [ISCLS 2026](https://aclanthology.org/2026.iscls-1.2.pdf)
- **Dictionary rights.** The main English-Sanskrit files are non-commercial — [AE header](https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/master/v02/ae/aeheader.xml)
- **Annotation conventions differ.** More than half of the examined "errors" of the best segmenter were gold errors or valid alternatives — [Nehrdich et al. 2024](https://arxiv.org/pdf/2409.13920)

### Inferences

Ranked by effect on a working system:

| Rank | Gap | What a project could do |
|---|---|---|
| 1 | English → kāraka table | Have a language model propose the table in the published format, then validate it with rules |
| 2 | Lexical choice and modern words | Build a reviewed English-sense → Sanskrit lexicon with gender, gaṇa, valency and a source for each entry |
| 3 | No test of correctness for Sanskrit output | Build a small expert-rated En→Sa test set with an error taxonomy (sense, kāraka, agreement, form, sandhi, idiom) |
| 4 | Generator accuracy unknown | Compare vidyut with Heritage data and record disagreements |
| 5 | Lossless sandhi-aware tokenizer | Keep surface text and store splits as reversible annotation |
| 6 | Little modern prose | Commission or license reviewed prose; do not rely on synthetic corpora |

- The most defensible architecture is hybrid: a model proposes meaning structure and word choice, deterministic grammar produces the forms, and a parser plus a human reader check the result.
- "Anyone can understand it" is a separate requirement from grammatical correctness. It argues for short prose sentences, light sandhi, short compounds and a gloss supplied with the text.

### Gaps
- The ranking is a judgement from the evidence above, not a published finding.
- "No system found" means not found in this search. Unpublished, commercial or Indian-language-only work may exist.
- Papers accepted for the January 2027 ISCLS, including "Generating Technical Terms in Sanskrit with LLMs" and "MITRA-lexicon", bear on gaps 1 and 2 and should be checked when released — [ISCLS papers](https://iscls.github.io/papers.html).
