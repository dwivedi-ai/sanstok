# Sanskrit phonology and the complete system of sandhi

**How to read these notes.** Target is Classical Sanskrit; Vedic-only rules are marked **[Vedic]**. Transliteration is IAST. Sutra numbers were checked by script against the local file `data/vidyut/prakriya/sutrapatha.tsv`. What each source tag means:

- **[SK]** = Siddhānta-kaumudī, **[KV]** = Kāśikā-vṛtti, **[BM]** = Bālamanoramā, **[VT]** = vārttika list, **[Vasu]** = S. C. Vasu's English, **[GP]** = Gaṇapāṭha, **[SS]** = Śivasūtras, **[PS]** = Paribhāṣenduśekhara. All were read directly in the ashtadhyayi.com open data files. A tag such as "SK 8.3.15" means that commentary's entry on sutra 8.3.15.
- **[W2]**, **[W3]** = Whitney, *Sanskrit Grammar*, ch. II and III, read in full on Wikisource. "W3 §170" = section 170. Sections have page anchors, e.g. `.../Chapter_III#170`.
- **[Mac]** = Macdonell, *Sanskrit Grammar for Students*, 3rd ed. (OCR). **[Kale]** = Kale, *Higher Sanskrit Grammar* (OCR; the Devanagari is garbled, so only the English rule text was used).

**Status codes in the rule tables**

- **N** = obligatory (nitya) wherever the words are joined at all (see "When is sandhi obligatory").
- **V** = optional by the wording of the rule itself (vā, anyatarasyām, or a named teacher's view).
- **Default** = the variant I suggest a generator should print. This is my recommendation (an inference), based on what Whitney and Macdonell report as usual practice.

---

## 1. Sound classes: articulation, voicing, savarṇa, pratyāhāras, guṇa/vṛddhi, length, weight

### Takeaway
Every sandhi rule can be stated over a small feature table (place, contact, voice, aspiration, nasality, length) plus about 30 pratyāhāra sets. Pāṇini's rules are written in exactly those sets, so implementing the sets first makes the rest nearly a direct transcription.

### Cited Findings

**Place and manner**

| Place | Vowels | Stops (vl, vl-asp, vd, vd-asp, nasal) | Semivowel | Sibilant / other |
|---|---|---|---|---|
| kaṇṭha (throat) | a ā | k kh g gh ṅ | | h, ḥ |
| tālu (palate) | i ī | c ch j jh ñ | y | ś |
| mūrdhan (retroflex) | ṛ ṝ | ṭ ṭh ḍ ḍh ṇ | r | ṣ |
| danta (teeth) | ḷ | t th d dh n | l | s |
| oṣṭha (lips) | u ū | p ph b bh m | (v: teeth + lip) | upadhmānīya (ḫ before p, ph) |
| two places | e ai = throat + palate; o au = throat + lip | | | jihvāmūlīya (ẖ before k, kh) = tongue-root; anusvāra = nose |

- The table is the place list in the Siddhānta-kaumudī — [SK 1.1.9][SK]
- Contact: stops are full contact (spṛṣṭa), semivowels slight contact (īṣatspṛṣṭa), sibilants, h and vowels open (vivṛta). Short *a* is closed (saṃvṛta) in actual speech but treated as open during derivation, so that a and ā count as the same sound — [SK 1.1.9][SK]; the last sutra, 8.4.68 *a a*, restores the closed sound — [SK 8.4.68][SK]
- Voiceless: the stops k kh c ch ṭ ṭh t th p ph, the sibilants ś ṣ s, visarga, jihvāmūlīya, upadhmānīya. Everything else is voiced. Unaspirated: 1st, 3rd, 5th stop of each row and the semivowels — [SK 8.2.1][SK]
- Whitney agrees that the contrast is voice, not force — [W2 §34][W2]
- Disagreement on r: the Pāṇinian scheme makes it retroflex. None of the Prātiśākhyas does; most put it at the roots of the teeth. Its effect on n shows that retroflex is the right class for sandhi — [W2 §52][W2]
- v: Pāṇinian phonetics says teeth-and-lip, but its sandhi behaviour is that of w, related to u as y is to i — [W2 §57][W2]
- Visarga is never original. It stands for a final s or r, and Whitney says the other sandhi changes of s and r did not pass through visarga — [W2 §68][W2]. The Pāṇinian derivation *does* route voiceless cases through it (r → ḥ 8.3.15 → s 8.3.34) — [SK 8.3.34][SK]. The outputs are the same.

**Savarṇa (homogeneous sounds)**

- Two sounds are savarṇa if place and internal effort match (1.1.9). Vowels are never savarṇa with consonants (1.1.10). A vowel or semivowel named in a rule includes its savarṇas (1.1.69), unless it is marked with t (*at* = short a only, 1.1.70) — [SK 1.1.9, 1.1.10, 1.1.69, 1.1.70][SK]
- ṛ and ḷ count as savarṇa by a vārttika on 1.1.9 — [VT 1.1.9][VT]
- e/ai and o/au are *not* savarṇa with each other — [SK 1.1.69][SK]

**Śivasūtras and the pratyāhāras needed for sandhi**

- The 14 sutras: a i u ṇ · ṛ ḷ k · e o ṅ · ai au c · h y v r ṭ · l ṇ · ñ m ṅ ṇ n m · jh bh ñ · gh ḍh dh ṣ · j b g ḍ d ś · kh ph ch ṭh th c ṭ t v · k p y · ś ṣ s r · h l — [SS][SS]. A pratyāhāra runs from its first sound to the marker — [SK 1.1.71][SK]
- Expansions below were computed by script from that list (vowels include their long forms by 1.1.69):

| Set | Members | Plain meaning |
|---|---|---|
| ac | a i u ṛ ḷ e o ai au | vowels |
| hal | all consonants | consonants |
| ak / ik | a i u ṛ ḷ / i u ṛ ḷ | simple vowels / those except a |
| eṅ / ec / aic | e o / e o ai au / ai au | diphthongs |
| aṇ (first ṇ) | a i u | in 6.3.111 |
| aṇ, iṇ (second ṇ) | all vowels (iṇ: except a) + h y v r l | iṇ in the ṣ rules |
| yaṇ | y v r l | semivowels |
| yam / ñam / ṅam | y v r l + nasals / nasals / ṅ ṇ n | |
| yay | all consonants except ś ṣ s h | |
| yar | all consonants except h | |
| jhay | all non-nasal stops | |
| jhal / jhar | jhay + ś ṣ s h / jhay + ś ṣ s | |
| jhaṣ / bhaṣ | gh jh ḍh dh bh / same without jh | voiced aspirates |
| jaś / baś | j b g ḍ d / b g ḍ d | voiced unaspirated |
| jhaś | jhaṣ + jaś | voiced stops |
| khay / khar | voiceless stops / + ś ṣ s | voiceless |
| chav | c ch ṭ ṭh t th | |
| car | k c ṭ t p ś ṣ s | |
| śar | ś ṣ s | sibilants |
| haś / aś | voiced consonants / + vowels | |
| aṭ / am | vowels + h y v r / + l and nasals | |
| may | stops and nasals except ñ | |
| val | all consonants except y | |

**Guṇa, vṛddhi, length, weight**

| Simple | a ā | i ī | u ū | ṛ ṝ | ḷ |
|---|---|---|---|---|---|
| guṇa (1.1.2) | a | e | o | ar | al |
| vṛddhi (1.1.1) | ā | ai | au | ār | (āl) |

- Definitions 1.1.1 and 1.1.2; the substitution applies to i u ṛ ḷ unless stated otherwise, 1.1.3; a vowel replacing ṛ automatically brings r (and l for ḷ), 1.1.51 — [SK 1.1.1–1.1.3, 1.1.51][SK]; the same table at [W3 §235–236][W3]. Whitney notes that ṝ never occurs where guṇa or vṛddhi applies, and that ḷ never takes vṛddhi — [W3 §236a][W3]
- Vowel length: short 1 mora, long (and all diphthongs) 2, pluta 3; a consonant ½ — [W2 §76–78][W2]; defined at 1.2.27 (local sutra file)
- Syllable weight: a short vowel is light (1.4.10), but heavy before a consonant cluster (1.4.11); a long vowel is heavy (1.4.12) (local sutra file). Anusvāra and visarga count as full consonants for weight, and the last syllable of a verse quarter may count either way — [W2 §79][W2]

### Inferences
- Store sounds as phonemes (SLP1 or a feature vector), never as Devanagari code points: the rules see k + ṣ, not the ligature क्ष.
- Keep "underlying s / r" as distinct symbols until the last step, and print ḥ only at output. Whitney states his rules that way ([W3 §152][W3]).

### Gaps
- The Prātiśākhya texts were not opened; their views are reported through Whitney.

---

## 2. Permitted word-finals in pausa, and reduction of the rest

### Takeaway
Before a pause a word ends in a vowel or one of **k ṭ t p ṅ n m ḥ** (ṇ and l are allowed but very rare). Every other final must be reduced to one of these *before* external consonant sandhi applies, except that original s and r keep their identity.

### Cited Findings

- The eight usable finals are k, ṭ, t, p, ṅ, n, m, visarga — [Mac §27][Mac]. Whitney's frequency order: ḥ m n t k p ṭ, then sporadic ṅ l ṇ, plus ṃ as a substitute for m — [W3 §149][W3]. All vowels may be final, though ṝ and ḷ do not occur and ṛ is rare — [W3 §140][W3]
- Only one consonant may stand at the end; surplus consonants drop from the right (tudants → tudan). Exception: a stop belonging to the root stays after r (ūrk, amārṭ) — [W3 §150][W3]. In Pāṇini: 8.2.23 drops the last of a cluster, and 8.2.24 restricts that after r to s alone — [SK 8.2.23, 8.2.24][SK]
- External sandhi starts from the reduced form, except for s and r — [W3 §152][W3]; [Mac §27, §31][Mac]

**Reduction rules, in Pāṇini's own order (each step sees the output of earlier ones)**

| Step | Final | Becomes | Example | Pāṇini | Whitney |
|---|---|---|---|---|---|
| F0 | ending -s, -t, -s(i) left bare after a consonant (or -s after ī, ā of feminines) | dropped | vāc+s → vāc | 6.1.68 | §150 |
| F1 | cluster | last member dropped (after r only s drops) | bhavant+s → bhavan; ūrj → ūrk | 8.2.23, 8.2.24 | §150 |
| F2 | s or k as *first* member of a cluster | dropped | bhṛjj-type; kṣ → ṣ | 8.2.29 | §146 |
| F3 | c j (ch) | k | vāc → vāk; yuj → yuk | 8.2.30 | §142, 217, 219 |
| F4 | ś, ch, and the roots vraśc bhrasj sṛj mṛj yaj rāj bhrāj | ṣ (then ṭ by F9) | viś → viṭ; rāj → rāṭ; sṛj → -sṛṭ | 8.2.36 | §142, 145, 218–220 |
| F5 | h | ḍh (then ṭ) | lih → liṭ | 8.2.31 | §147, 222b |
| F5a | h of roots beginning with d | gh (then k) | duh → dhuk | 8.2.32 | §147, 222a |
| F5b | h of druh muh snuh snih | gh or ḍh | dhruk / dhruṭ | 8.2.33 | §223c |
| F5c | h of nah | dh (then t) | upānah → upānat | 8.2.34 | §223g |
| F6 | root shaped b/g/d … voiced aspirate, at word end | first consonant gains the lost aspiration | budh → bhut; duh → dhuk; guh → ghuṭ | 8.2.37 | §141a, 147, 155 |
| F7 | any non-nasal stop, ṣ | voiced unaspirated of its place | (feeds sandhi: vāg, liḍ, tad) | 8.2.39 | §141 |
| F8 | roots taking the zero-suffix *kvin* (dṛś, spṛś, diś, yuj, añc, ṛtvij, uṣṇih) | k-series | dik, dṛk, ṛtvik, uṣṇik, prāṅ | 8.2.62 | §218a, 219a |
| F8a | naś | k or ṭ | nak / naṭ | 8.2.63 | §218a |
| F8b | root-final m | n | praśām → praśān | 8.2.64 | §143a |
| F8c | -vas (participle), sraṃs, dhvaṃs, anaḍuh | d (then t) | vidvas+bhyām → vidvadbhyām | 8.2.72 | §168 |
| F8d | s, and *sajuṣ* | r(u) | rāmas → rāmar | 8.2.66 | §145, 170a |
| F8e | *ahan* 'day' | r(u); plain r when no case ending follows | ahobhyām; aharahaḥ, ahargaṇa | 8.2.68, 8.2.69 | §169a |
| F9 | r at pause or before a voiceless sound | ḥ | rāmaḥ, punaḥ | 8.3.15 | §144–145, 170a |
| F10 | voiced stop at pause | voiceless, optionally | vāk / vāg | 8.4.56 | §141b |

Pāṇini column verified in [SK][SK] and [KV][KV] under each number; Whitney column in [W3][W3].

- **Disagreement on final voicing.** Pāṇini allows both *vāk* and *vāg* at a pause — [KV 8.4.56][KV]. Whitney: "the great weight of authority, and the invariable practice of the manuscripts, favor the surd" — [W3 §141b][W3]. **Default: voiceless.**
- **Disagreement on s → t in roots** (dhvat, srat): prescribed by the grammarians, but Whitney finds no genuine examples — [W3 §145b, 168][W3]
- **kṣ**: grammarians prescribe ṭ; the only Rigvedic cases show k — [W3 §146][W3]
- The same reduction applies before the case endings bhyām, bhis, bhyas, su ("pada endings") — [W3 §111a][W3]; the stem there is a *pada* by 1.4.17 (local sutra file). Final n of a stem drops there too: rājan → rājabhiḥ, 8.2.7 — [SK 8.2.7][SK]

### Inferences
- Step order matters: F6 must see the voiced aspirate before F7 removes it.
- Which roots belong to F3 or F4, and F5 or F5a, is lexical. Store it as a root attribute.

### Gaps
- Some *kvin* words (diś, dṛś) are confirmed through Whitney's list and SK's examples; I did not open the sutra that lists all kvin roots.

---

## 3. External vowel sandhi: all cases

### Takeaway
Eight finals by thirteen initials give a small deterministic grid. The complications are the uncombinable (pragṛhya) vowels, a handful of lexical exceptions after preverbs, and the rule that a gap left by a dropped y or v is never closed.

### Cited Findings

**Grid (result written as one string; the space marks a gap that stays)**

| final ↓ / initial → | a | ā | i ī | u ū | ṛ | e | ai | o | au |
|---|---|---|---|---|---|---|---|---|---|
| **a ā** | ā | ā | e | o | ar | ai | ai | au | au |
| **i ī** | ya | yā | ī | yu yū | yṛ | ye | yai | yo | yau |
| **u ū** | va | vā | vi vī | ū | vṛ | ve | vai | vo | vau |
| **ṛ** | ra | rā | ri rī | ru rū | ṝ | re | rai | ro | rau |
| **e** | e ' | a ā | a i | a u | a ṛ | a e | a ai | a o | a au |
| **o** | o ' | a ā | a i | a u | a ṛ | a e | a ai | a o | a au |
| **ai** | ā a | ā ā | ā i | ā u | ā ṛ | ā e | ā ai | ā o | ā au |
| **au** | āva | āvā | āvi | āvu | āvṛ | āve | āvai | āvo | āvau |

| ID | Rule | Example | Pāṇini | Whitney | Status and default |
|---|---|---|---|---|---|
| V1 | same simple vowel → long | daitya+ari → daityāri; śrī+īśa → śrīśa | 6.1.101 | §126 | N |
| V2 | a/ā + i u ṛ (ḷ) → guṇa | upa+indra → upendra; gaṅgā+udaka → gaṅgodaka; mahā+ṛṣi → maharṣi | 6.1.87 (+1.1.51) | §127 | N |
| V3 | a/ā + e ai o au → vṛddhi | kṛṣṇa+ekatva → kṛṣṇaikatva; gaṅgā+ogha → gaṅgaugha | 6.1.88 | §127 | N |
| V4 | i u ṛ + unlike vowel → y v r | iti+āha → ity āha; madhu+iva → madhv iva | 6.1.77 | §129 | N in compounds; see V4a |
| V4a | same, but *left unjoined, with a long vowel shortened* | cakrī+atra → cakri atra | 6.1.127 | not described | V, not in compounds. Default: use V4 |
| V5 | word-final e o + a → a absorbed | hare+ava → hare 'va; te+api → te 'pi | 6.1.109 | §135 | N |
| V6 | e + other vowel → ay, y drops | te+āgatāḥ → ta āgatāḥ (or tay āgatāḥ) | 6.1.78, 8.3.19 | §132–133 | V. Default: drop y |
| V7 | o + other vowel → av, v drops | viṣṇo+iha → viṣṇa iha / viṣṇav iha | 6.1.78, 8.3.19 | §134a | V. Default: drop, but see below |
| V8 | ai + vowel → āy, y drops | tasmai+adadāt → tasmā adadāt; śriyai+arthaḥ → śriyā arthaḥ | 6.1.78, 8.3.19 | §133 | V. Default: drop y |
| V9 | au + vowel → āv | tau+eva → tāv eva (or tā eva) | 6.1.78, 8.3.19 | §134b | V. Default: **keep v** |
| V10 | a i u ṛ + ṛ → may stay apart, shortened | brahmā+ṛṣi → brahma ṛṣi / brahmarṣi; saptaṛṣi / saptarṣi | 6.1.128 | §127a (Vedic texts) | V, *also* in compounds. Default: join |

Sources for the table: [SK][SK] and [KV][KV] at each sutra number; [W3][W3] at each section; the same grid content in [Mac §18–22][Mac].

- **y/v dropping: three permitted forms.** Pāṇini allows full y/v, a lightly pronounced y/v (8.3.18, Śākaṭāyana) or loss (8.3.19, Śākalya) — [KV 8.3.18, 8.3.19][KV]; [Vasu 8.3.19][Vasu]. Whitney: "the uniform practice of the manuscripts, of every age" omits y after a and ā — [W3 §133a][W3]; but v of āv "is usually retained" — [W3 §134b][W3]. Macdonell states keep-āv, drop-y as the rule — [Mac §22][Mac]
- **The remaining gap is final.** After loss of y, v or s the vowels do not combine — [W3 §132, 175c, 177][W3]; [Mac §22a][Mac]; [Kale §24 note][Kale]. Pāṇini gets this from 8.2.1: the loss is invisible to the vowel rules — [KV 8.2.1][KV]

**Exceptions that replace the grid result**

| ID | Condition | Result | Example | Source |
|---|---|---|---|---|
| X1 | preverb in a/ā + root starting with ṛ | ār, not ar | pra+ṛcchati → prārcchati | 6.1.91 [SK][SK]; [W3 §137a][W3]. Optional if the verb is denominative, 6.1.92 |
| X2 | preverb in a/ā + root starting with e/o | plain e/o (preverb's vowel lost) | pra+ejate → prejate; upa+oṣati → upoṣati | 6.1.94 [SK][SK]; [W3 §137b][W3] |
| X3 | but before e-forms of *i* 'go' and *edh*, and *ūh* | vṛddhi | upa+eti → upaiti; upa+edhate → upaidhate; praṣṭhauhaḥ | 6.1.89 [SK][SK]; [W3 §137c][W3] |
| X4 | fixed vṛddhi words | | akṣauhiṇī, svaira/svairin, prauha, prauḍha, prauḍhi, praiṣa, praiṣya | vārttikas on 6.1.89 [SK][SK] |
| X5 | -ṛta 'affected by', as instrumental compound; ṛṇa after pra, vatsatara, kambala, vasana, ṛṇa, daśa | ār | sukhārta (but paramarta); prārṇa | vārttikas on 6.1.89 [SK][SK] |
| X6 | a/ā + *om*, or + a word already containing the preverb *ā* | only the second sound remains | śivāya+om → śivāyom; śiva+(ā+ihi=ehi) → śivehi | 6.1.95 [SK][SK] |
| X7 | a + *eva* when it is not restrictive ("I wonder where") | e | kva+eva → kveva (but tava+eva → tavaiva) | vārttika on 6.1.94 [SK][SK] |
| X8 | a + *otu* 'cat', *oṣṭha* 'lip' in a compound | o or au | bimboṣṭha / bimbauṣṭha | vārttika on 6.1.94 [VT][VT]; [W3 §137b][W3]; [Kale §21d][Kale] |
| X9 | word list *śakandhu*, etc. | second sound only | śakandhu, karkandhu, kulaṭā, sīmanta, manīṣā, patañjali, sāraṅga | vārttika on 6.1.94 [GP][GP] |
| X10 | augment a/ā + vowel of the root | vṛddhi, not guṇa | a+ita → aita; a+ubhnāt → aubhnāt | 6.1.90 [SK][SK]; [W3 §136a][W3] |
| X11 | *go* 'cow' at the end of a first member | before a: go agra / go'gra; before any vowel: gava- (gavāgra, gavājina); always in gavākṣa and gavendra | | 6.1.122–6.1.124 [SK][SK], [KV 6.1.123][KV] |
| X12 | sound-imitating word in -at + *iti* | -at drops | paṭat+iti → paṭiti (not for one-syllable words) | 6.1.98 [SK][SK] |
| X13 | particle *u* after a stop or nasal, before a vowel | v, optionally | kim+u+uktam → kimvuktam / kimu uktam | 8.3.33 [SK][SK] |
| X14 | ṛ+ṛ | ṝ, or short ṛ | hotṝkāra / hotṛkāra | vārttika on 6.1.101 [SK][SK] |
| X15 | a i u before a pause | may be nasalised | dadhi / dadhim̐ | 8.4.57 [SK][SK]. Default: no |

**Pragṛhya vowels: never combine before a vowel (6.1.125, obligatory)**

| Vowel | Example | Pāṇini | Whitney |
|---|---|---|---|
| ī ū e ending a **dual** (noun, pronoun or verb) | harī etau; viṣṇū imau; gaṅge amū; pacete imau | 1.1.11 | §138a |
| ī ū after the m of *adas* | amī īśāḥ; amū āsāte (but amuke 'tra) | 1.1.12 | §138b |
| a **particle of a single vowel**, except the preverb/limit *ā(ṅ)* | i indraḥ; u umeśaḥ; ā evaṃ nu manyase. Contrast ā+uṣṇam → oṣṇam 'slightly warm' | 1.1.14 | §138f |
| particle ending in o | aho īśāḥ; also atho, no, mo | 1.1.15 | §138c, f |
| vocative in -o before non-Vedic *iti* | viṣṇo iti (or viṣṇa iti, viṣṇav iti) | 1.1.16, optional | §134a |
| particle *u* before *iti* | u iti / viti / ūm̐ iti | 1.1.17, 1.1.18, optional | — |
| pluta vowel | ehi kṛṣṇa3 atra | 6.1.125 | §138e |
| **[Vedic]** asme, yuṣme, tve; locatives in ī, ū | somo gaurī adhi śritaḥ | 1.1.13, 1.1.19 | §138b, d |

Sources: [SK][SK] at each sutra; [W3][W3].

- After dual e a following a is *not* elided: yācete artham — [Mac §25][Mac]
- *maṇīva*, *dampatīva*, *rodasīva*: the Kāśikā says iva is an exception to dual ī; later grammarians reject that and read *va* 'like' instead — [SK 1.1.11][SK]; discussed at [Ambuda, Sāhityakaṇṭakoddhāra notes 33–37][Amb]

**Pluta (3-mora vowel)**

- Falls on the last vowel (with what follows it) of a sentence, high-toned (8.2.82): in answering a greeting (not to a Śūdra or a woman, 8.2.83), in calling from afar (8.2.84), on *he* and *hai* there (8.2.85) — [SK 8.2.82–8.2.86][SK]. SK reads 8.2.86 so that **all pluta is optional** ("sarvaḥ pluto vikalpyate") — [SK 8.2.86][SK]
- Diphthongs lengthen the a-part: e → a3i, o → a3u (8.2.106, 8.2.107), and that i/u becomes y/v before a vowel (8.2.108) — [SK][SK]. Rare: three cases in the Rigveda, fifteen in the Atharvaveda — [W2 §78a][W2]
- Before quoting *iti*, pluta behaves as an ordinary vowel: suśloka3+iti → suśloketi (6.1.129) — [SK][SK]

**[Vedic] vowel sandhi**

- Hiatus is common. The y/v conversion between words is real in only one case in fifty in the Rigveda and one in five in the Atharvaveda, though the text is written joined — [W3 §113b, 129e][W3]
- Loss of a after e/o is real only about 70 times in nearly 4500 — [W3 §135c][W3]. Pāṇini's Vedic exceptions: 6.1.115–6.1.121 — [SK 6.1.115–6.1.117][SK]

### Inferences
- A generator needs three morphological flags to avoid wrong vowel joins: **is_dual**, **is_particle**, **is_preverb**. Text alone cannot supply them: *kavī* + *imau* must stay apart, while *nadī* + *iyam* must become *nadīyam*.
- Safe default for vowels: V1–V6, V8 with loss, V9 with v, X1–X6, X10, pragṛhya always on, pluta off.

### Gaps
- V7 (vocative o before vowels other than a): Whitney says practice varies too much to state briefly ([W3 §134a][W3]). Macdonell prints the dropped form (prabha ehi, [Mac §21b][Mac]).

---

## 4. Visarga sandhi: all cases

### Takeaway
What is printed as ḥ is really s or r. After i, u, e and so on the two behave alike. After a and ā they differ, so words with original r (punar, prātar, antar …) must be listed in the lexicon.

### Cited Findings

**Grid** (V = any vowel other than a, ā; V̄ = lengthened)

| Next sound ↓ | -as | -ās | -Vs or -Vr | -ar (original r) | -ār (original r) |
|---|---|---|---|---|---|
| a | o ' | ā a | Vr a | ar a | ār a |
| other vowel | a (gap) | ā (gap) | Vr | ar | ār |
| voiced consonant except r | o | ā | Vr | ar | ār |
| r | o r | ā r | V̄ r | ā r | ā r |
| c ch | aś c | āś c | Vś c | aś c | āś c |
| ṭ ṭh | aṣ ṭ | āṣ ṭ | Vṣ ṭ | aṣ ṭ | āṣ ṭ |
| t th | as t | ās t | Vs t | as t | ās t |
| k kh | aḥ k | āḥ k | Vḥ k | aḥ k | āḥ k |
| p ph | aḥ p | āḥ p | Vḥ p | aḥ p | āḥ p |
| ś ṣ s | aḥ ś (aś ś) | āḥ ś | Vḥ ś | aḥ ś | āḥ ś |
| pause | aḥ | āḥ | Vḥ | aḥ | āḥ |

| ID | Rule | Example | Pāṇini | Whitney | Status and default |
|---|---|---|---|---|---|
| H1 | -as + a → o ' | śivas+arcyaḥ → śivo 'rcyaḥ | 8.2.66, 6.1.113, 6.1.87, 6.1.109 | §175a | N |
| H2 | -as + voiced consonant → o | śivas+vandyaḥ → śivo vandyaḥ | 6.1.114 | §175a | N |
| H3 | -as + other vowel → a, gap stays | kas+āste → ka āste (or kay āste) | 8.3.17, 8.3.19 | §175c | V as to y. Default: gap |
| H4 | -ās + vowel → ā, gap stays | devās+iha → devā iha (or devāy iha) | 8.3.17, 8.3.19 | §177 | V as to y. Default: gap |
| H5 | -ās + voiced consonant → ā | devās+yānti → devā yānti | 8.3.17, 8.3.22 | §177 | N |
| H6 | s after other vowels + voiced → r | agnis+atra → agnir atra | 8.2.66 | §174 | N |
| H7 | r before r → drops, a i u lengthen | punar+ramate → punā ramate; haris+ramyaḥ → harī ramyaḥ | 8.3.14, 6.3.111 | §179 | N |
| H8 | original r after a/ā + voiced → stays | prātar+atra → prātar atra; bhrātar+gaccha | (6.1.113, 6.1.114 do not apply: they name only *ru*) | §178b | N |
| H9 | + c ch / ṭ ṭh / t th → ś / ṣ / s | rāmas+cinoti → rāmaś cinoti; rāmaṣ ṭīkate | 8.3.15, 8.3.34, 8.4.40, 8.4.41 | §170b–c | N |
| H10 | + k kh / p ph → ḥ, or ẖ / ḫ | kaḥ karoti; kaḥ pacati | 8.3.37 | §170d | V. Default: ḥ |
| H11 | + ś ṣ s → ḥ, or same sibilant | hariḥ śete / hariś śete | 8.3.36 | §172 | V. Default: ḥ |
| H12 | + sibilant + voiceless stop: may also drop | rāmaḥ sthātā / rāmas sthātā / rāma sthātā | vārttika on 8.3.36 | §173a | V. Default: ḥ |
| H13 | + voiceless stop + sibilant (ts, kṣ, ps) → only ḥ | kaḥ tsaruḥ; vāsaḥ kṣaumam | 8.3.35 | §173b | N |

Sources: [SK][SK], [KV][KV], [VT][VT] at each sutra; [W3][W3] at each section; [Mac §43–47][Mac] agrees.

- H10: the special ẖ and ḫ signs are "unknown" in practice; ḥ is written — [W3 §170d][W3]; [W2 §69][W2]
- H11: manuscripts mostly write ḥ, though South Indian ones often write the sibilant, and European editors generally write ḥ — [W3 §172a][W3]. Macdonell calls the assimilated form undoubtedly the original one — [Mac §43 n.][Mac]

**Original-r words (must be listed)**

- punar, prātar, antar, svar, ahar (compound/bare form of ahan), dvār, vār; vocative singular of ṛ-stems (pitar, mātar, bhrātar); verb forms in r such as ajāgar — [Mac §46 n.][Mac]; also ūdhar and the numeral catur — [W3 §169a][W3]
- After any vowel but a, ā the difference has no effect — [W3 §169b][W3]
- **ahan**: r before anything but a case ending (aharahaḥ, ahargaṇa), but *ru* (so -o) before case endings (ahobhyām) and before rūpa, rātri, rathantara (ahorūpa, ahorātra) — [SK 8.2.68, 8.2.69][SK]. Before pati etc., r is optional: aharpati / ahaḥpati; also gīrpati, dhūrpati — [SK 8.2.69][SK]; list pati, gaṇa, putra — [GP][GP]

**Before the locative plural -su**

- Only *ru* (from s) becomes ḥ, not original r: payaḥsu / payassu, but gīrṣu, caturṣu — 8.3.16 [SK][SK]; [W3 §165][W3]

**saḥ, eṣaḥ**

- The ending drops before any consonant: sa śambhuḥ, eṣa viṣṇuḥ. Not in the -ka forms (eṣako rudraḥ), nor in a negative compound (asaḥ śivaḥ) — 6.1.132 [SK][SK]; [W3 §176a][W3]
- Before a: so 'ham, eṣo 'tra; before other vowels sa, eṣa with gap (sa indraḥ); at a pause saḥ, eṣaḥ — [Mac §48][Mac]
- For metre, *sa* may then fuse with the vowel: sa+eṣa → saiṣa dāśarathī rāmaḥ. Some restrict this to Vedic verse, others allow it in any verse — 6.1.134 [SK][SK]
- **[Vedic]** sya likewise, optionally, 6.1.133 (local sutra file); [W3 §176a][W3]

**bhoḥ, bhagoḥ, aghoḥ** (vocative particles in -s)

- Before vowels and voiced consonants the s disappears: bho acyuta, bho devāḥ, bhago namas te — 8.3.17, 8.3.20, 8.3.22 [SK][SK]; [W3 §174b][W3]; [Mac §49][Mac]

**Where s/ṣ is kept before k kh p ph (instead of ḥ)**

| Condition | Result | Examples | Pāṇini | Status |
|---|---|---|---|---|
| *namas*, *puras* as preverb-like words with kṛ etc. | s | namaskaroti, puraskaroti | 8.3.40 | puras always. namas only when it has *gati* status, which with kṛ is optional (1.4.74), so *namaḥ karoti* is also right |
| short i or u before ḥ, ḥ not from a suffix | ṣ | niṣpratyūha, āviṣkṛta, duṣkṛta (hence *niṣphala*, *niṣkāma*); **not** agniḥ karoti; not muhuḥ | 8.3.41 | N |
| *tiras* | s or ḥ | tiraskartā / tiraḥ kartā | 8.3.42 | V |
| dvis, tris, catur meaning "n times" | ṣ or ḥ | dviṣ karoti / dviḥ karoti (but catuṣkapāla always) | 8.3.43 | V |
| nouns in -is, -us, syntactically linked | ṣ or ḥ | sarpiṣ karoti / sarpiḥ karoti | 8.3.44 | V |
| -is, -us as first member of a compound | ṣ | sarpiṣkuṇḍikā, dhanuṣkapāla | 8.3.45 | N |
| **short** -as (not an indeclinable) in a compound before kṛ, kam, kaṃsa, kumbha, pātra, kuśā, karṇī | s | ayaskāra, payaskāma, ayaspātra | 8.3.46 | N |
| adhas, śiras + pada in a compound | s | adhaspada, śiraspada | 8.3.47 | N |
| suffixes -pāśa, -kalpa, -ka, -kāmya | s / ṣ | yaśaskalpa, sarpiṣka | 8.3.38, 8.3.39 | N |
| fixed list *kaskādi* (open-ended) | s / ṣ | kaskaḥ, **bhāskara**, ahaskara, śunaskarṇa, bhrātuṣputra, ayaskānta, medaspiṇḍa | 8.3.48 | N |
| **[Vedic]** many more | s / ṣ | vācaspatim, divas putra | 8.3.49–8.3.54 | mostly V |

Sources: [SK][SK] at each sutra; [KV 8.3.46][KV]; [GP, kaskādi][GP]; general statement [W3 §171][W3].

- **bhāskara is not covered by 8.3.46.** That rule needs short a. The Kāśikā says so explicitly and assigns bhāskara to the kaskādi list — [KV 8.3.46][KV]
- *taskara*, *bṛhaspati*, *vanaspati*, *prāyaścitta* are different again: there s is an *inserted* sound (suṭ), not a visarga — 6.1.157 and its vārttikas [SK][SK]
- Outside these lists, ḥ stays even in compounds: yaśaḥ karoti, punaḥkāra, svaḥkāma, gīḥkāra — [KV 8.3.46][KV]

### Inferences
- Lexicon needs a `final_r` flag, and generation from an s/r-final form, not from ḥ. Input typed by a user as "punaḥ" must be looked up first; otherwise *punaḥ + api* gives wrong *puno 'pi* instead of *punar api*.
- H10–H12 are pure style switches: put them in configuration, not in the rule core.

### Gaps
- Classical *vācaspati*: Whitney lists it as a normal later form ([W3 §171b][W3]), but the only sutra I found (8.3.53) is under a Vedic heading. I did not find the traditional justification for its classical use.

---

## 5. External consonant sandhi: all cases

### Takeaway
After the reduction in section 2 only k ṭ t p ṅ n m remain. The stops assimilate in voice (always), to nasals and h (optional in Pāṇini, nearly universal in practice). The dentals t and n also change place. n is the only consonant with many special cases.

### Cited Findings

**Grid for stops**

| Next ↓ | -k | -ṭ | -t | -p |
|---|---|---|---|---|
| vowel; g gh d dh b bh; y r v | g | ḍ | d | b |
| l | g | ḍ | **l** | b |
| j jh | g | ḍ | **j** | b |
| ḍ ḍh | g | ḍ | **ḍ** | b |
| n m (nasals) | ṅ (g) | ṇ (ḍ) | n (d) | m (b) |
| h | g gh (g h) | ḍ ḍh (ḍ h) | d dh (d h) | b bh (b h) |
| ś | k ś (k ch) | ṭ ś (ṭ ch) | **c ch** (c ś) | p ś (p ch) |
| c ch | k | ṭ | **c** | p |
| ṭ ṭh | k | ṭ | **ṭ** | p |
| s | k | ṭ (ṭ t s) | t | p |
| k kh p ph t th ṣ | k | ṭ | t | p |

(Variants allowed by the rules are in brackets.)

**Grid for nasals**

| Next ↓ | -n | -m | -ṅ |
|---|---|---|---|
| vowel, after a **short** vowel | nn | m | ṅṅ |
| vowel, after a long vowel | n | m | ṅ |
| k kh g gh | n | ṃ (ṅ) | ṅ |
| c ch | ṃś | ṃ (ñ) | ṅ |
| j jh | ñ | ṃ (ñ) | ṅ |
| ṭ ṭh | ṃṣ | ṃ (ṇ) | ṅ |
| ḍ ḍh | ṇ | ṃ (ṇ) | ṅ |
| t th | ṃs | ṃ (n) | ṅ |
| d dh n | n | ṃ (n) | ṅ |
| p ph b bh m | n | ṃ or m | ṅ |
| y v | n | ṃ (y̐, v̐) | ṅ |
| r | n | ṃ | ṅ |
| l | l̐ l | ṃ (l̐) | ṅ |
| ś | ñ ch (ñ ś, ñ c ś, ñ c ch) | ṃ | ṅ (ṅk) |
| ṣ | n | ṃ | ṅ (ṅk) |
| s | n (n t s) | ṃ | ṅ (ṅk) |
| h | n | ṃ | ṅ |

**Rules**

| ID | Rule | Example | Pāṇini | Whitney | Status and default |
|---|---|---|---|---|---|
| C1 | final stop voiced before any voiced sound | vāk+īśa → vāgīśa; cit+rūpa → cidrūpa | 8.2.39 | §157c, 159 | N |
| C2 | final stop voiceless before voiceless | tad+karoti → tat karoti | 8.4.55 | §159 | N |
| C3 | stop + nasal → nasal of its place | etad+murāri → etan murāri / etad murāri | 8.4.45 | §161 | V. Default: nasal |
| C3a | same before suffixes -maya, -mātra | cinmaya, tanmātra, vāṅmaya | vārttika on 8.4.45 | §161a | N |
| C4 | stop + h → voiced aspirate | vāk+hari → vāgghari / vāghari | 8.4.62 | §163 | V. Default: aspirate |
| C5 | t (d) n + palatal → palatal; + retroflex → retroflex | sat+cit → saccit; tat+ṭīkā → taṭṭīkā; śārṅgin+jaya → śārṅgiñ jaya | 8.4.40, 8.4.41 | §199a, 202 | N |
| C5a | t + ṣ: no change | san ṣaṣṭhaḥ | 8.4.43 | §197 | N |
| C5b | word-final ṭ ḍ do **not** affect a following dental | ṣaṭ te; ṣaṭ santaḥ | 8.4.42 | §199b | N; except -nām, navati, nagarī: ṣaṇṇām, ṣaṇṇavati, ṣaṇṇagarī |
| C6 | t + l → ll; n + l → nasal l + l | tad+laya → tallaya; vidvān+likhati → vidvām̐l likhati | 8.4.60 | §162, 206 | N |
| C7 | stop + ś → ś may become ch | tad+śiva → tacchiva / tacśiva; vāk śete / vāk chete | 8.4.63 | §203 | V. Default: after t yes, after k ṭ p no |
| C7a | …only if a vowel, semivowel, h or nasal follows ś | tacchlokena; but vāk ścyotati | 8.4.63 + vārttika | §203a | — |
| C8 | ṭ + s, n + s: a t may be inserted | ṣaṭ santaḥ / ṣaṭt santaḥ; san saḥ / sant saḥ | 8.3.29, 8.3.30 | §199e, 207 | V. Default: no |
| C9 | n + ś: t may be inserted → four spellings | sañ chambhuḥ, sañc chambhuḥ, sañc śambhuḥ, sañ śambhuḥ | 8.3.31, 8.4.40, 8.4.63, 8.4.65 | §203 | V. Default: ñ ch |
| C10 | ṅ, ṇ + sibilant: k, ṭ may be inserted | prāṅ ṣaṣṭhaḥ / prāṅk ṣaṣṭhaḥ | 8.3.28 | §211 | V. Default: no |
| C11 | ṅ ṇ n after a short vowel + vowel → doubled | pratyaṅṅ ātmā; san+acyuta → sann acyutaḥ | 8.3.32 | §210 | N |
| C12 | n + c ch ṭ ṭh t th → ṃ (or nasal vowel) + ś ṣ s | bhavān+cinoti → bhavāṃś cinoti; bhavāṃs tarati | 8.3.7, 8.3.2, 8.3.4, 8.3.15, 8.3.34 | §208 | N. Default: ṃ |
| C12a | not for *praśān*; not if a sibilant follows the stop | praśān tanoti; bhavān tsarukaḥ | 8.3.7 | — | N |
| C13 | m + any consonant → ṃ | hariṃ vande | 8.3.23 | §213 | N |
| C13a | ṃ + stop, nasal, y v l → may become the matching nasal | tvaṃ karoṣi / tvaṅ karoṣi; saṃyantā / say̐yantā | 8.4.59 | §213c–d | V. Default: ṃ |
| C13b | m + hm / hn / hy hv hl | kiṃ hmalayati / kim hmalayati; kin hnute | 8.3.26, 8.3.27 + vārttika | §213g | V. Default: ṃ |
| C13c | *samrāj* keeps m | samrāṭ | 8.3.25 | §213b | N |
| C14 | ch after a **short** vowel → cch | śiva+chāyā → śivacchāyā | 6.1.73 | §227 | N |
| C14a | ch after *ā*, *mā* → cch | ācchādayati; mā cchidat | 6.1.74 | §227a | N |
| C14b | ch after a long vowel: inside a word cch; at a word boundary optional | cecchidyate; lakṣmīcchāyā / lakṣmīchāyā | 6.1.75, 6.1.76 | §227a | N / V |
| C15 | *ud* + sthā, stambh → s lost | utthāna, uttambhana | 8.4.61 | §233c | N |
| C16 | *sam* + s-form of kṛ | saṃskartā, saṃsskartā, sam̐skartā | 8.3.5, 6.1.137 | — | N; spelling varies. Default: saṃsk- |
| C17 | *pum* + voiceless stop followed by vowel, semivowel or nasal | puṃskokila, puṃsputra (but puṃkṣīra) | 8.3.6 | — | N |

Sources: [SK][SK], [KV][KV], [VT][VT] at each sutra; [W3][W3]; [Mac §32–53][Mac].

Two minor fixed cases: *nṝn* before p may give nṝṃḥ pāhi (8.3.10); *kān kān* → kāṃskān (8.3.12) — [SK][SK].

**What practice does with the options**

- C3: the nasal is "almost invariably made in the manuscripts" — [W3 §161a][W3]; "in practice almost invariably" — [Mac §33][Mac]
- C4: the aspirated form is "almost invariably followed" — [W3 §163a][W3]
- C7, C9: manuscripts almost always write ch — [W3 §203][W3]; "in practice nearly always" — [Mac §53][Mac]
- C13 before labials: **disagreement.** Whitney says m stays unchanged before a labial stop — [W3 §213a][W3]. Pāṇini makes it ṃ before every consonant and then optionally m again (8.3.23, 8.4.59) — [KV 8.3.23, 8.4.59][KV]. Macdonell: optional, and the class nasal is "rarely made in European editions" — [Mac §42B][Mac]
- C6 for n + l is often ignored in manuscripts — [W3 §206a][W3]; n + j is often left unassimilated there, though all grammarians require it — [W3 §202c][W3]

**Optional doubling (do not print)**

- Pāṇini allows doubling of a consonant after r or h following a vowel (8.4.46, haryyanubhava) and before another consonant (8.4.47), with several dissenting teachers (8.4.50–8.4.52) — [SK][SK]. Modern editions leave it out everywhere — [W3 §228b][W3]
- Conversely a stop may be dropped between a consonant and a like stop (8.4.65) — [SK][SK]; [W3 §231][W3]. So *tattva/tatva*, *kārttika/kārtika* are spelling variants a reader must accept — [W3 §232a][W3]

**[Vedic]** -ān, -īn, -ūn before vowels → ā̐, ī̐r, ū̐r (8.3.9: devām̐ accha) — [SK 8.3.9][SK]; [W3 §209][W3]

### Inferences
- C12 also explains the opposite reading problem: *-āṃś ca* can only come from *-ān ca*.
- The ch in *c ch* (from t + ś) and in *cch* (from doubled ch) is the same string, so spelling cannot tell the two sources apart.

### Gaps
- Bucknell's printed sandhi tables were not accessible; the grids here were built from Pāṇini, Whitney and Macdonell instead.

---

## 6. Internal sandhi

### Takeaway
Inside a word, vowels, semivowels and nasals do **not** voice a preceding stop (*vāc-ya*, *ved-mi*). The rules that always matter are n → ṇ, s → ṣ, the aspirate rules, and the root-class behaviour of c/j/ś/h.

### Cited Findings

- Internal and external sandhi differ mainly in that a following vowel, semivowel or nasal does not voice the final consonant internally — [W3 §110, 157a][W3]

**6a. n → ṇ (ṇatva)**

| Part | Exact condition | Source |
|---|---|---|
| Trigger | r, ṣ (8.4.1), and ṛ ṝ (vārttika) earlier **in the same word** | [SK 8.4.1][SK]; [VT 8.4.1][VT]; [W3 §189][W3] |
| Transparent (may stand between, in any number) | vowels, h y v r, k-series, p-series, the preverb ā, anusvāra | 8.4.2 [SK][SK], [KV][KV] |
| Blocking | everything else: c-series, ṭ-series, t-series, l, ś, s | follows from 8.4.2; stated positively at [W3 §189][W3] ("a palatal (except y), a lingual, or a dental") |
| Target excluded: word-final n | rāmān, not *rāmāṇ | 8.4.37 [SK][SK] |
| Target excluded: n before a dental stop | kurvanti. n first becomes ṃ, then n again, and that result is invisible to 8.4.1 | [KV 8.4.58][KV]. Whitney's equivalent: n must be followed by a vowel or n m y v — [W3 §189][W3] |
| Fixed exceptions | kṣubhnāti, tṛpnoti, nṛtyati compounds, harinandana, girinagara, ācāryānī | *kṣubhnādi* 8.4.39 [GP][GP]; [W3 §195a][W3] |
| Another whole word in between | blocks: māṣakumbhavāpena, caturaṅgayogena | 8.4.38 [SK][SK] |

Examples: rāmeṇa, but arjunena (j blocks); puṣpāṇi; brahmaṇā; karaṇa; bṛṃhaṇa (Kāśikā).

*After a preverb* (pra, parā, pari, nir, dur, antar):

- Initial n of the root: praṇamati, praṇadati, pariṇīyate — 8.4.14 [SK][SK]; [W3 §192a][W3]. Roots that never do this: nard, nāṭ, nāth, nādh, nand, nakk, nṝ, nṛt — [SK 6.1.65][SK]; also naś when it becomes ṣ (pranaṣṭa) 8.4.36
- *dur* does not count as a preverb here: durbhavāni — vārttika, [SK 8.4.16][SK]. **Disagreement:** Whitney lists *dur* among the triggers (durṇaśa) — [W3 §192a][W3]
- Suffixes: prahiṇoti (8.4.15); 1st sg. imperative prabhavāṇi (8.4.16); ni before listed roots, praṇigadati (8.4.17), otherwise optional (8.4.18); an 'breathe', prāṇiti (8.4.19); han before a, prahaṇyāt but praghnanti (8.4.22); participial and nominal suffix n after a vowel, prayāṇīya (8.4.29); optional or barred for others (8.4.30–8.4.34) — [SK][SK]

**6b. s → ṣ (ṣatva)**

| Part | Exact condition | Source |
|---|---|---|
| Trigger, immediately before | any vowel **except a, ā**; or k-series; or r, l, y, v, h (*iṇ* + *ku*) | 8.3.57 [Vasu 8.3.59][Vasu]; [W3 §180][W3] |
| May stand between | one of: anusvāra from an inserted n, visarga, a sibilant: havīṃṣi, haviḥṣu | 8.3.58 [SK][SK]; [W3 §183][W3] |
| Which s | one that belongs to a **suffix** (rāmeṣu, vakṣyati) or is a **substitute** for a root's ṣ (siṣeva); plus roots śās, vas, ghas (uṣita, jakṣuḥ) | 8.3.59, 8.3.60 [SK][SK] |
| Not | word-final s (haris tatra); word-initial s (dadhi siñcati); suffix -sāt (agnisāt) | 8.3.55, 8.3.59, 8.3.111 [SK][SK] |
| Not | s followed by r (usra, tisraḥ), and certain roots (sṛp, sṛj, spṛś, spṛh, savana…) | 8.3.110 [SK][SK]; [W3 §181a][W3] |
| Not | puṃsu, hiṃs, niṃs (ṃ not from the insertion) | [SK 8.3.58][SK]; [W3 §183a][W3] |
| Desiderative | after a reduplication only for stu and causatives: tuṣṭūṣati, but sisikṣati | 8.3.61, 8.3.62 [SK][SK]; [W3 §184e][W3] |

- **Disagreement on l**: Pāṇini's set includes it; Whitney says the Prātiśākhyas give no such rule, and no real examples exist — [W3 §180b][W3]
- *After a preverb ending in i or u* (and nis, dus): listed roots su, sū, so, stu, stubh, sthā, sen, sidh, sic, sañj, svañj (8.3.65), sad except after prati (8.3.66), stambh (8.3.67), sev, sah, siv… after pari, ni, vi (8.3.70); works across the augment a (nyaṣedhat, 8.3.63) and reduplication (niṣiṣedha, 8.3.64) — [SK][SK]; [W3 §185][W3]

**6c. Aspirates**

| Rule | Statement | Example | Source |
|---|---|---|---|
| Deaspiration | an aspirate loses aspiration before a non-nasal stop or sibilant | | 8.4.53, 8.4.55 [SK][SK]; [W3 §153][W3] |
| Grassmann-type, in reduplication | the copy is unaspirated and short | bhū → babhūva; dhā → dadhāti | 8.4.54, 7.4.59 [SK][SK] |
| Throwback | root shaped [b g d … gh dh bh h] that loses its final aspiration **before s or dhv, or at word end** → first consonant aspirated | budh+sya → bhotsyate; duh+sya → dhokṣyate; guh → nighokṣyate; abhuddhvam | 8.2.37 [KV][KV]; [W3 §155][W3] |
| …not before t, th, dhi | aspiration goes forward instead | dugdha, not *dhugdha | [SK 8.2.37][SK]; [W3 §155f, 160b][W3] |
| dhā | throwback **also** before t, th | dhatte, dhatthaḥ, dhatse, dhaddhve | 8.2.38 [SK][SK]; [W3 §155e][W3] |
| **Bartholomae** | voiced aspirate + t/th → voiced stop + **dh** | labh+ta → labdha; budh+ta → buddha; rudh+tas → runddhaḥ | 8.2.40 + 8.4.53 [KV][KV]; [W3 §160][W3] |

- Roots with throwback: dagh, dah, dih, duh, druh, dṛṃh, guh, grah, bandh, bādh, budh, dabh — [W3 §155b][W3]. Vedic often lacks it (adukṣat) — [W3 §155d][W3]

**6d. Roots in h**

| Class | Before t th | Before s | Before bh, su, and final | Example set |
|---|---|---|---|---|
| duh-class (dah dih duh; druh muh snih optionally) | gdh | kṣ | g / kṣ / k | dugdha, dhokṣyati, dhugbhiḥ, dhuk |
| ruh-class (vah sah mih lih guh ruh dṛṃh tṛṃh bṛh) | **ḍh**, short vowel lengthened | kṣ | ḍ / ṭs / ṭ | rūḍha, rokṣyati, liḍbhiḥ, liṭ |
| nah | ddh | ts | d / ts / t | naddha, natsyati, upānat |

Sources: 8.2.31–8.2.34 [SK][SK]; [W3 §222–223][W3].

- Derivation of līḍha: lih+ta → liḍh+ta (8.2.31) → liḍh+dha (8.2.40) → liḍh+ḍha (8.4.41) → li+ḍha (8.3.13) → līḍha (6.3.111) — [SK][SK] at each
- ṛ is not lengthened (dṛḍha); vah and sah take o: voḍhum, soḍhum (6.3.112) — [SK 6.3.111, 6.3.112][SK]; [W3 §224a–b][W3]

**6e. Roots in c, j, ś, ch, ṣ, kṣ**

| Final | Before t th | Before s | Before dh | Before bh, su, final | Source |
|---|---|---|---|---|---|
| c | kt | kṣ | gdh | g / kṣ / k | 8.2.30; [W3 §217][W3] |
| j, yuj-class (yuj bhuj tyaj bhaj sañj rañj añj bhañj ruj vṛj majj vij nij …) | kt | kṣ | gdh | g / kṣ / k | 8.2.30; [W3 §219a][W3] |
| j, mṛj-class (yaj sṛj mṛj rāj bhrāj bhrajj vraj) | ṣṭ | kṣ | ḍḍh | ḍ / ṭs / ṭ | 8.2.36; [W3 §219b][W3] |
| ś | ṣṭ | kṣ | ḍḍh | ḍ / ṭs / ṭ (k for diś dṛś spṛś) | 8.2.36; [W3 §218][W3] |
| ch (prach) | ṣṭ | kṣ | | ḍ / ṭ | 8.2.36; [W3 §220][W3] |
| ṣ | ṣṭ | kṣ (8.2.41) | ḍḍh | ḍ / ṭs / ṭ | [W3 §226][W3] |
| kṣ (cakṣ, takṣ) | ṣṭ | kṣ | | ḍ / ṭ | 8.2.29; [W3 §221][W3] |

- c/j → k/g before suffixes with marker gh, and before -ṇya: pāka, tyāga, mārgya; 7.3.52 — [SK 7.3.52][SK]. Whitney lists the many cases both ways — [W3 §216][W3]
- **Disagreement**: Whitney puts *vraj* in the mṛj-class; Pāṇini's list 8.2.36 has *vraśc bhrasj sṛj mṛj yaj rāj bhrāj*, and *vraj* comes in only for *parivrāj* (parivrāṭ), by a separate rule that the vārttika file lists under 8.2.36 and SK cites as an Uṇādi rule — [VT 8.2.36][VT]; [SK 8.2.36][SK]

**6f. Dentals, nasals, s**

- After ṣ or ṭ-series inside a word, t th dh n → ṭ ṭh ḍh ṇ: iṣ+ta → iṣṭa, īḍ+te → īṭṭe (8.4.41) — [SK 8.4.41, 8.4.42][SK]; [W3 §197–198][W3]
- n after c/j → ñ: yajña, yācñā, rājñā (8.4.40), but not after ś: praśna, viśna (8.4.44) — [KV 8.4.40][KV]; [SK 8.4.44][SK]; [W3 §201][W3]
- n, m before a sibilant or h → ṃ (yaśāṃsi, ākraṃsyate); before a stop → its class nasal, **obligatory** inside a word (śānta, aṅkita, gumphita): 8.3.24, 8.4.58 — [SK][SK]; [W3 §204, 212][W3]. Root m → n before m, v: jaganvān, aganma (8.2.65) — [W3 §212a][W3]
- s between two stops drops, as in s-aorists: asaidh+s+tām → asaiddhām (8.2.26) — [SK 8.2.26][SK]; [W3 §233e][W3]. s of a root → t before s: vatsyati (7.4.49) — [SK][SK]; [W3 §167][W3]
- Past participle -ta → -na after r, d: jīrṇa, śīrṇa, bhinna, chinna (8.2.42) — [SK 8.2.42][SK]
- y and v drop before any consonant except y (6.1.66) — [SK][SK]
- i, u before root-final r/v + consonant lengthen: gīrbhiḥ, dīvyati, pūrṇa (8.2.76, 8.2.77; not in *kur*, *chur*, 8.2.79) — [SK][SK]; [W3 §245b][W3]

**6g. Vowels before suffixes**

| Situation | Result | Pāṇini | Example |
|---|---|---|---|
| final i u ṛ of a stem before a verbal suffix | guṇa | 7.3.84 | nī+tum → netum; bhū+a → bho+a |
| light penultimate i u ṛ | guṇa | 7.3.86 | budh → bodhati (but nind → nindati) |
| before suffix marked ñ or ṇ | vṛddhi of final vowel; of penultimate a | 7.2.115, 7.2.116 | kṛ → kāraka; paṭh → pāṭha |
| secondary suffix marked ñ or ṇ | vṛddhi of **first** vowel | 7.2.117 | śiva → śaiva |
| suffix marked k, g or ṅ | no guṇa or vṛddhi | 1.1.5 | bhūta, nīta |
| e o ai au + vowel | ay av āy āv (never dropped here) | 6.1.78 | bho+ati → bhavati; nai+aka → nāyaka |
| o au + suffix beginning with y | av āv | 6.1.79 | gavya, nāvya |
| i/ī, u/ū of a root (and *bhrū*, class-sign nu) + vowel suffix | iy, uv | 6.4.77 | śriyaḥ, bhruvaḥ, śaknuvanti |
| …but in a many-syllable stem not after a cluster | y, v | 6.4.82, 6.4.83 | pradhyaḥ, khalapvaḥ |
| final u + secondary suffix | o → av | 6.4.146 | bāhu → bāhavi |
| final i, a + secondary suffix or feminine ī | dropped | 6.4.148 | dakṣa → dākṣi |
| a + a/e/o of a suffix, non-final | second sound only | 6.1.97 | paca+anti → pacanti |

Sources: [SK][SK] at each sutra; [W3 §129a, 131, 136, 235–245][W3].

### Inferences
- n → ṇ needs a scan backwards from n with a fixed stop-set, applied after all other changes that insert or remove sounds but limited to one word. Code it as: *last trigger before n, with no blocker between; n not word-final; n not before a dental stop.*
- Preverb-triggered ṇ and ṣ depend on root lists. Do not generalise them by sound alone.

### Gaps
- The full list of exceptions for preverb ṣatva (8.3.65–8.3.119) is summarised, not reproduced. SK gives each.

---

## 7. Compound-internal sandhi compared with sentence sandhi

### Takeaway
A compound uses the *external* rules, because each member counts as a word. But joining is compulsory, the "stay apart" options mostly vanish, and there is an extra layer of ṣ, ṇ and retained-s rules.

### Cited Findings

| Point | Sentence | Compound | Source |
|---|---|---|---|
| Joining | writer's choice | obligatory | verse in [SK 8.4.18][SK]; [Kale §18a][Kale] |
| Which rule set | external | external | [W3 §109, 152][W3]; [Mac §16a][Mac] |
| i/u/ṛ + unlike vowel left apart (cakri atra) | allowed | **forbidden**: vāpyaśva only | vārttika on 6.1.127 [SK][SK] |
| a/i/u + ṛ left apart | allowed | allowed: saptaṛṣi / saptarṣi | [SK 6.1.128][SK] |
| Stem-final n | kept | **dropped**, and the vowels then join: rājan+puruṣa → rājapuruṣa; rājan+aśva → rājāśva | 8.2.7 [SK][SK]; [W3 §204b][W3]. The loss is hidden only from the rule types named in 8.2.2 — [KV 8.2.2][KV] |
| -as/-is/-us + k, p | ḥ | often s/ṣ (section 4 list) | 8.3.45–8.3.48 [SK][SK] |
| s → ṣ across the seam | no (dadhi siñcati, 8.3.111) | listed words: yudhiṣṭhira, agniṣṭoma, mātṛṣvasṛ, hariṣeṇa, suṣāman, goṣṭha-type | 8.3.80–8.3.101 [SK][SK]; [W3 §186][W3] |
| n → ṇ across the seam | no | conditional, below | 8.4.3–8.4.13 [SK][SK] |
| Extra s inserted | no | taskara, bṛhaspati, vanaspati, kiṣkindhā, āścarya, āspada, goṣpada | 6.1.145–6.1.157 [SK 6.1.157][SK] |
| Irregular | — | ṣoḍaśa, dūḍāśa, pṛṣodara | 6.3.109 [SK][SK]; [W3 §199d][W3] |
| Final vowel of first member lengthened | no | sporadic: viśvānara, ekādaśa, koṭarāvaṇa | [W3 §247][W3]; 6.3.117 (local sutra file) |
| *go* before a vowel | — | special forms: gavāgra, go'gra, gavendra | 6.1.122–6.1.124 [SK][SK] |

**n → ṇ across a compound seam**

- In names, if no g intervenes: druṇasa, śūrpaṇakhā-type (8.4.3), not ṛgayana
- vana 'forest': only after the listed words, e.g. agrevaṇa, pravaṇa, śaravaṇa-type (8.4.4, 8.4.5); optional after two- or three-syllable plant names, dūrvāvaṇa / dūrvāvana (8.4.6)
- ahna: pūrvāhṇa, sarvāhṇa (8.4.7)
- n in the case ending or stem-end of the second member: optional, māṣavāpeṇa / māṣavāpena (8.4.11)
- **obligatory** if the second member has one syllable (vṛtrahaṇau) or contains a k-series sound (harikāmeṇa) (8.4.12, 8.4.13)
- All from [SK 8.4.3–8.4.13][SK]

### Inferences
- A generator should call the same external engine for compounds with `join = required`, `hiatus_options = off`, plus a compound overlay (n-loss, kept s/ṣ, ṣ and ṇ lists).
- Ordinary descriptive compounds that are not names do not take ṇ from the first member's r, unless 8.4.11–8.4.13 applies. Default there: no ṇ for 8.4.11.

### Gaps
- *śūrpaṇakhā*, *śaravaṇa* and *goṣṭha* are given from general knowledge as illustrations of the cited rules. The SK passages I read use druṇasa, kārṣyavaṇa and dviṣṭha.

---

## 8. When is sandhi obligatory, when optional, and when is its absence an error?

### Takeaway
Inside a word, between preverb and root, and inside a compound, sandhi is always required, so its absence is a grammatical error. Between separate words of prose it depends on the writer's intention, so its absence is not an error. In verse, leaving it out within a half-line is a recognised literary fault.

### Cited Findings

**The verse**

> saṃhitaikapade nityā nityā dhātūpasargayoḥ |
> nityā samāse vākye tu sā vivakṣām apekṣate ||
>
> संहितैकपदे नित्या नित्या धातूपसर्गयोः । नित्या समासे वाक्ये तु सा विवक्षामपेक्षते ॥

"Close junction is obligatory within a single word, obligatory between root and preverb, obligatory in a compound; but in a sentence it depends on the speaker's intention."

- **Where it stands**: quoted (with *tad uktam*, "it has been said") in the Siddhānta-kaumudī under 8.4.18 — [SK 8.4.18][SK]. So Bhaṭṭoji quotes it; he did not write it.
- **Who wrote it**: the Bālamanoramā on that passage supplies *hariṇā iti śeṣaḥ*, "by Hari" — [BM 8.4.18][BM]. A modern editor reads this as an attribution to Bhartṛhari, and notes that the verse is **not found in the available Vākyapadīya** — [Ambuda, note 31][Amb]
- **Older witnesses**: Bhaṭṭoji's Śabdakaustubha calls it a rule of the ancients. Śaraṇadeva's Durghaṭavṛtti on 6.1.87 cites Rakṣita (Maitreyarakṣita, about early 12th c.) calling it only generally valid (*prāyika*). Māṇikyacandra (1160 CE) quotes it — [Ambuda, notes to that passage][Amb]
- Earlier still, the prose gloss on Vāmana 5.1.2 cites *saṃhitaikapade nityā dhātūpasargayoḥ iti* as traditional — [Vāmana, GRETIL][Vam]
- **Conclusion: author unknown.** It is not a sutra of Pāṇini. A text search of the ashtadhyayi.com vārttika and Mahābhāṣya files does not find its wording there either.
- A minority view goes further: the Durghaṭavṛtti passage says that even inside one word joining is not absolutely fixed (*ekapade 'pi saṃhitā anityā*). It is used there to excuse irregular attested forms — [Ambuda, same notes][Amb]
- Kale's grammar states the same four-way rule in English, citing SK — [Kale §18a][Kale]

**What the verse regulates**

- It regulates *saṃhitā*, defined as closest contact of sounds (1.4.109); the Kāśikā says a gap of half a mora — [KV 1.4.109][KV]. Rules under *saṃhitāyām* (6.1.72 and 8.2.108 onward) work only when that holds; otherwise *dadhi atra* is correct — [KV 6.1.72][KV]; [SK 8.2.108][SK]
- "Single word" there means an unanalysable word, since compounds are listed separately — [BM 8.4.18][BM]
- At a pause (1.4.110) no joining rule applies; only the pausal rules (8.3.15, 8.4.56) do — [SK 1.4.110, 8.3.15, 8.4.56][SK]

**By environment**

| Environment | Joining | If not joined |
|---|---|---|
| Inside a word (stem + ending) | obligatory | grammatical error |
| Preverb + verb (even though written as separate units) | obligatory | grammatical error |
| Compound | obligatory | grammatical error |
| Words in prose | writer's choice | correct, if each word has its pausal form |
| Words inside a half-verse | expected | fault *visandhi* |
| Between the two half-verses | not applied | correct |
| Pragṛhya and pluta vowels | **forbidden** | joining is the error |

- Daṇḍin, Kāvyādarśa 3.159: *na saṃhitāṃ vivakṣāmīty asaṃdhānaṃ padeṣu yat / tad visaṃdhīti nirdiṣṭaṃ na pragṛhyādihetukam* — leaving words unjoined with the excuse "I do not intend saṃhitā" is the fault *visandhi*, but not where a pragṛhya vowel causes it — [Daṇḍin, GRETIL][Dan]
- Vāmana 5.1.2: *nityā saṃhitaikapadavat pādeṣv ardhāntavarjam*, "in verse-quarters joining is obligatory as in one word, except at the end of the half" — [Vāmana, GRETIL][Vam]
- Mammaṭa: by choice, even once is a fault; from pragṛhya, only if repeated — quoted at [Ambuda][Amb]. The same note records a minority view that wilful non-joining is acceptable even in verse, and that Bhāmaha does not list it as a fault
- Epics and law-books seldom join the vowels between the first and second quarter of a line — [Mac §26][Mac]. Hiatus there is "tolerably frequent" in later verse — [W3 §125d][W3]

**What modern practice and scholarship say (disagreement)**

- Whitney: the full obligatory system between words "cannot but be suspected of being at least in part artificial", made from what in the living language were optional practices — [W3 §101a][W3]
- Hellwig: Sandhi rules are strictly deterministic and "must be applied", with a footnote that epic texts do not adhere strictly — [Hellwig 2015 §1.1][Hell]
- Reddy et al.: "Sandhi is an optional operation relied solely on the discretion of the writer" — [Reddy et al. 2018][Red]; likewise Krishna et al.: "it is the discretion of the composer" — [Krishna et al. 2017][Kri]
- These fit together: optional *whether* to join (prose), fixed *how* once you join.
- A teaching site: nearly all Sanskrit texts apply sandhi, and "if sandhi is applied in a text, we must write out all of the changes" — [learnsanskrit.org][Learn] (secondary)
- Macdonell adds a practical use: absence of sandhi marks a stop, as punctuation does elsewhere — [Mac §16][Mac]

### Inferences
- A writer aimed at wide readability can legitimately print *unjoined* prose, with three duties: (1) every compound, preverb-verb unit and inflected word is fully joined inside; (2) each word is in its correct pausal form (rāmaḥ, vāk, not rāmas, vāc); (3) one policy per sentence or clause, not a random mix.
- Suggested modes: **none** (pausal words), **light** (ṃ, visarga and -ḥ rules, but no vowel fusion), **full**. "Light" is my own proposal, not an attested standard. In verse, only "full" with a break at the half-line is acceptable.
- Checker severity: missing join inside word/compound/preverb = error; missing join between prose words = no message (or style note); missing join inside a half-verse = warning; a joined pragṛhya = error.

### Gaps
- I found no official style guide for modern simplified Sanskrit prose. A. Hastings, "Simplifying Sanskrit" (*Pragmatics* 13:4, 2003) is relevant, but the publisher refused access, so nothing is claimed from it. A claim that simple Sanskrit discourages heavy sandhi was seen only in a partisan forum post.
- I did not open the Śabdakaustubha, Durghaṭavṛtti or Kāvyaprakāśa; they are cited through the Ambuda edition's notes.

---

## 9. Order of rule application

### Takeaway
At one boundary several rules feed one another in Pāṇini's fixed order. Across boundaries each junction is computed independently, from the original words. The one real exception is a one-vowel word (chiefly the preverb ā), which must be joined to its own verb first.

### Cited Findings

**The ordering principles**

1. *pūrvatrāsiddham* 8.2.1: every rule from 8.2.1 to the end is invisible to all rules before it, and within that block each later rule is invisible to earlier ones. So the last three quarters run once, strictly in numerical order — [SK 8.2.1][SK]; [KV 8.2.1][KV]; [Vasu 8.2.1][Vasu]
2. In the earlier part, when two rules of equal strength clash, the later-numbered one wins (1.4.2) — [SK 1.4.2][SK]. The full ranking, each stronger than the one before: earlier < later < constant (nitya) < inner-conditioned (antaraṅga) < exception (apavāda) — paribhāṣā 38, [PS][PS]
3. An outer-conditioned operation does not exist for an inner-conditioned one (paribhāṣā 50) — [PS][PS]

**Feeding chains at one boundary**

| Input | Steps | Output | Source |
|---|---|---|---|
| tad + śivaḥ | d stays voiced (8.2.39) → j before ś (8.4.40) → c (8.4.55) → ś becomes ch (8.4.63) | tac chivaḥ | [SK 8.4.55, 8.4.63][SK] |
| bhavān + cinoti | n → r (8.3.7), ṃ added before it (8.3.4), r → ḥ (8.3.15), ḥ → s (8.3.34), s → ś (8.4.40) | bhavāṃś cinoti | [SK 8.3.7][SK] |
| śivas + arcyaḥ | s → ru (8.2.66) → u (6.1.113) → a+u = o (6.1.87) → o + a = o ' (6.1.109) | śivo 'rcyaḥ | [SK 6.1.104, 6.1.113][SK] |
| ṣaṣ + nām | ṣ → ḍ, n → ṇ, then ḍ → ṇ | ṣaṇṇām | [SK 8.4.42][SK]; called a "cascading effect" in [SandhiKosh][SKo] |
| śiva + chāyā | t inserted (6.1.73) → d → j → c | śivacchāyā | [SK 6.1.73][SK] |

**Blocking (one rule stops another)**

- *asmai uddhara* → asmā uddhara: the loss of y (8.3.19) is invisible to 6.1.87, so no *asmoddhara* — [KV 8.2.1][KV]
- *manas + ratha*: two rules compete for the r. 8.3.14 (drop and lengthen) is invisible to 6.1.114 (r → u), so the result is manoratha, not *manāratha* — [SK 1.4.2][SK]
- *kurvanti*: n → ṃ → n escapes ṇ, because the last n is invisible to 8.4.1 — [KV 8.4.58][KV]
- *kimu uktam → kimvuktam*: the new v does not turn m into ṃ — [SK 8.3.33][SK]

**Exceptions to 8.2.1**: the *ru* rule must be visible to 6.1.113 and 6.1.114, since these rules name *ru* — [SK 6.1.113][SK]; pluta must be visible to 6.1.125 — [KV 6.1.125][KV]; also 8.2.1 is not applied when doubling a form (vārttika) — [VT 8.2.1][VT]

**Several boundaries in a row**

- Normally a junction never sees another junction's result: gaps left by dropped y, v, s stay — [W3 §132, 175c, 177][W3]
- Where a word is a single vowel, order matters. *indra ā ihi*: Whitney joins indra+ā first, then +ihi, giving *indrehi*, and rejects *indraihi* (which would come from indra + ehi) — [W3 §127b][W3]
- Pāṇini reaches the same form from the other side: ā+ihi = ehi first (preverb and verb are the inner unit), then a special rule makes a+ehi → e: śiva+ehi → śivehi (6.1.95). SK says the vṛddhi form *avaihi* is plainly incorrect — [SK 6.1.95, 6.1.89][SK]
- Goldman's textbook: one must not subject the resulting hiatus to further sandhi — [Goldman notes §3.19][Gold]
- Real double sandhi is attested but irregular: *tato 'vāca* for tata uvāca — [W3 §133c, 176b][W3]; commentators label such forms *ārṣa*, "of the sages" — [INDOLOGY list, 2016][Indo] (seen in search summary only). saiṣa (6.1.134) is the one licensed type

### Inferences
**Algorithm for a sentence**
1. Build words by internal sandhi. Attach each preverb to its verb, and complete each compound.
2. Reduce each word's end (section 2), keeping s/r distinct and keeping the flags dual, particle, pluta, final_r.
3. For each adjacent pair not separated by a pause, compute the result from the *underlying* end of the left word and the *underlying* start of the right word.
4. Within the pair, run 6.1.x rules first, then the 8.2–8.4 rules once in numerical order.
5. Write all results at the same time; do not rescan.

- Why not a repeated left-to-right scan: a second pass would wrongly close *ta āgatāḥ* to *tāgatāḥ*.
- Why pairs are independent: normally each word supplies its last sound(s) to one junction and its first to another. Only a word shorter than that overlaps. Huet's formal model makes the same demand: rules must not overlap within one word ("weakly non-overlapping") for the segmenter to be proven correct — [Huet 2005 §10.1][Hu]

### Gaps
- I did not test the algorithm against a corpus.

---

## 10. Analysis direction: ambiguity when sandhi is undone

### Takeaway
Joining is nearly deterministic, but undoing it is not. Most surface junctions have two sources, fused vowels have four, and a published five-junction example has 625 splits. Only a lexicon and grammar can choose between them.

### Cited Findings

**Published figures**

| Figure | What it counts | Source |
|---|---|---|
| 5⁴ = **625** splits | the one short string *hāhākārāḥ*, using only the rules for ā | [Hellwig 2015 §1.1][Hell] |
| 6 readings of a single ā | a+a, a+ā, ā+a, ā+ā, end of a feminine first member, or no boundary at all | [Hellwig 2015 §1.1][Hell] |
| "billions" of analyses | a typical sentence, before filtering | [Huet & Kulkarni 2014][HK] |
| **2,802** sandhi rules (2,411 context-dependent) | external sandhi expanded for a finite-state segmenter | [Huet 2005 §9.3][Hu] |
| 164 potential, at most 2 actual | choices at the worst state (*parā*); real input cuts it down | [Huet 2005 §9.3][Hu] |
| **11.4** average solutions (240,942 for 21,127 test items); right one at average rank 4.71 | Heritage segmenter, lexicon-filtered | [Krishnan & Kulkarni 2020][KK] |
| 6.94 average; right one at rank 1.18, 98.3% in the top 3 | same, with corpus probabilities | [Krishnan & Kulkarni 2020][KK] |
| 90.96% of phonemes unchanged | share of positions with no boundary change | [Hellwig 2015, Table 2][Hell] |
| "about 281 sandhi rules" | another count of the same system | [Reddy et al. 2018][Red] |

- "Sandhi, while basically deterministic in generation, is strongly ambiguous in analysis" — [Huet 2005 §6.2][Hu]
- **Caution:** Reddy et al. attach the 625 figure to *gardabhaścāśvaśca*, citing Hellwig. Hellwig's paper gives it for *hāhākārāḥ* — compare [Red][Red] and [Hell][Hell]

**Tool accuracy on SandhiKosh (2018)**

| Corpus (items) | Joining: JNU / UoH / INRIA | Splitting: JNU / UoH / INRIA |
|---|---|---|
| Rule-based, internal (150) | 14.0 / 24.0 / 52.7 % | 6.8 / 18.0 / 2.0 % |
| Rule-based, external (132) | 28.8 / 29.5* / 50.8 % | 16.9 / 36.4 / 29.2 % |
| Literature (150) | 35.3 / 86.7 / 85.3 % | 8.7 / 65.3 / 67.3 % |
| Bhagavadgītā (1430) | 23.6 / 73.1 / 82.1 % | 4.9 / 45.5 / 70.8 % |
| UoH (9368) | 37.4 / 79.8 / 81.7 % | 10.0 / 68.2 / 69.3 % |
| Aṣṭādhyāyī (2700) | 16.9 / 64.9 / 65.2 % | 0.7 / 9.7 / 18.9 % |

— [SandhiKosh, Tables 2–3][SKo]. Percentages are as printed. Several do not match the counts printed beside them: UoH external joining 57/132 = 43.2% (printed 29.5*), INRIA Gītā joining 1184/1430 = 82.8% (printed 82.1), INRIA Gītā splitting 962/1430 = 67.3% (printed 70.8). Differences of 0.1–0.4 points occur elsewhere. The results are dated 22 February 2018.

- Failure causes the authors list: rules not implemented (*sa yogī* needs 6.1.132), optional rules (*kumāri atra*, 6.1.127), cascades (*ṣaṇṇavatiḥ*), and gaps in the validating lexicon — [SandhiKosh §6][SKo]

**Reverse table: what each surface junction can come from**

| Surface | Possible sources |
|---|---|
| ā | a+a, a+ā, ā+a, ā+ā, or no boundary |
| e / o | a/ā + i/ī; a/ā + u/ū (4 each); -o before a voiced consonant also from -as |
| ai / au | a/ā + e/ai; a/ā + o/au (4 each) |
| ar + consonant | a/ā + ṛ; or plain -ar |
| ī / ū | i/ī + i/ī; u/ū + u/ū (4 each) |
| y + V, v + V | i/ī; u/ū (āv also from au) |
| a + gap + V | -as, -e, (-o) |
| ā + gap + V | -ās, -ai, (-au) |
| ā + voiced consonant | -ās, or plain -ā; before r also -ar, -ār |
| e ' | e + a |
| o ' | -as + a, or o + a |
| ir, ur + voiced | -is/-ir, -us/-ur |
| ī r, ū r | -is, -ir, -īs, -īr + r (4) |
| ḥ, ś c, ṣ ṭ, s t | -s or -r |
| ṃ | m |
| ṃś c, ṃs t | -n |
| n n, n m | t or n; nn + vowel also from single -n after a short vowel |
| ṅ n / ṇ n / m m | k or ṅ / ṭ / p or m |
| c ch | t + ś, t + ch, or doubled ch |
| ñ ch | n + ś |
| c c, j j, ṭ ṭ, l l | t (d) |
| d dh, g gh, b bh | stop + h, or stop + dh / gh / bh |

(Derived by reversing sections 3–5.)

**Count from a rule table (my own calculation)**

- The project's data file `data/vidyut/sandhi/rules.csv` has 1,468 rules from 1,466 sound pairs to 859 distinct outputs. **578 outputs (67%) have more than one source**: 560 have two, 5 three, 13 four — computed from that local file. This understates real ambiguity, because it leaves out the "no boundary here" reading.

### Inferences
- **Two rows in that same data file conflict with the grammars** and would produce or accept wrong text if used unchecked (line numbers in the file):
  - line 1371, `n,h → d D` (tān + hi → *tād dhi*). Final n does not change before h — [Mac §36A.2][Mac]; [KV 8.4.62][KV] (*bhavān hasati*)
  - line 1370, `n,S → c C` (loses the nasal). It should be ñ ch — [SK 8.3.31][SK]. Line 1368 (ñ ś) is correct
- The file also **omits**: saḥ/eṣaḥ, pragṛhya blocking, final ṅ, kept s/ṣ before k and p, ch after a long vowel, and most optional variants. The ambiguity count above is therefore a floor.
- Its two rows for `n,l` (lines 1367, 1369) are only two spellings of the same result.
- Practical design: generate candidates from the reverse table, keep only those whose pieces are in the lexicon as inflected forms, then re-join and check that the original string comes back. The last step is cheap because joining is deterministic.
- To help human readers, prefer variants with a unique reading: ṃ rather than class nasals, avagraha always written, spaces kept wherever no vowels fuse.

### Gaps
- No published figure for average ambiguity *per junction type* was found, nor an average without lexicon filtering.
- Goyal & Huet's 2013/2016 interface papers were not opened.

---

[SK]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt
[KV]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt
[BM]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/balamanorama.txt
[VT]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/vartika.txt
[Vasu]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/vasu_english.txt
[GP]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/ganapath/data.txt
[SS]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/shivasutra/data.txt
[PS]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/paribhashendushekhar/data.txt
[W2]: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_II
[W3]: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_III
[Mac]: https://archive.org/details/sanskritgrammarf0000macd
[Kale]: https://archive.org/details/highersanskritgr00kaleuoft
[Amb]: https://ambuda.org/proofing/the-sahityakantakoddhara/download/text
[Dan]: https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_daNDin-kAvyAdarza-3.htm
[Vam]: https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_vAmana-kAvyAlaMkArasUtra.htm
[Hu]: https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf
[HK]: https://aclanthology.org/C14-2011.pdf
[KK]: https://arxiv.org/pdf/2005.06383
[Hell]: https://groups.google.com/group/sanskrit-programmers/attach/cb0e11432c862/ltc-004-hellwig.pdf?part=0.1
[Red]: https://arxiv.org/pdf/1802.06185
[Kri]: https://aclanthology.org/W17-2214.pdf
[SKo]: https://aclanthology.org/L18-1712.pdf
[Learn]: https://www.learnsanskrit.org/start/nouns/sandhi/
[Gold]: https://vishvasa.github.io/sanskrit/vyAkaraNam/goldman/03_sandhi
[Indo]: https://list.indology.info/pipermail/indology/2016-September/044084.html
