# Derivation, compounds and non-finite forms

How to read the citations: "Kāśikā x.y.z" and "S.-kaumudī x.y.z" mean the commentary text on that sutra was read (from the data repository behind ashtadhyayi.com, whose page is linked). "Aṣṭ. x.y.z" means only the sutra wording was checked, against the local `sutrapatha.tsv`. Every sutra number below was machine-checked to exist in that file. Whitney, Speijer, Apte and Macdonell are cited by section. Text marked "own example" is not taken from a source.

## 1. Participles: formation, declension, agreement, use as predicates; active -ta

### Takeaway
- The default past-tense predicate for a writer is the -ta/-na participle: passive for transitive roots (agent in the instrumental), active for motion and intransitive roots (agent in the nominative). -tavat is always active and is the safe choice for an active past with an object.
- Only past participles stand alone as main predicates. A nominative present participle does not mean "is doing"; use the finite present, or participle + āste / tiṣṭhati / vartate.
- -na replaces -ta by a mostly closed rule set (8.2.42–61). Store the irregular participles as a lookup table and compute the rest.

### Cited Findings

**Past participle -ta: formation**
- -ta and -tavat together are called niṣṭhā and are used for past time — [Aṣṭ. 1.1.26](https://ashtadhyayi.com/sutraani/1/1/26), [3.2.102](https://ashtadhyayi.com/sutraani/3/2/102).
- -ta attaches to the root in its weakest form — [Whitney §952-954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). The suffix is kit, which blocks guṇa and vṛddhi — [Aṣṭ. 1.1.5](https://ashtadhyayi.com/sutraani/1/1/5). The main weakenings are:

| Change | Examples | Source |
|---|---|---|
| penultimate nasal dropped | akta, baddha, daṣṭa, srasta | [Whitney §954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 6.4.24](https://ashtadhyayi.com/sutraani/6/4/24) |
| samprasāraṇa | ukta, uṣṭa, upta, ūḍha, supta, iṣṭa, viddha, pṛṣṭa | [Whitney §954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 6.1.15](https://ashtadhyayi.com/sutraani/6/1/15), [6.1.16](https://ashtadhyayi.com/sutraani/6/1/16) |
| final m/n lost | gata, nata, yata, rata, kṣata, tata, mata, hata | [Whitney §954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 6.4.37](https://ashtadhyayi.com/sutraani/6/4/37) |
| ā > ī | gīta, pīta, dhīta | [Whitney §954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 6.4.66](https://ashtadhyayi.com/sutraani/6/4/66) |
| ā > i | sthita, mita, śita, chita; hita from dhā | [Whitney §954](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 7.4.40](https://ashtadhyayi.com/sutraani/7/4/40), [7.4.42](https://ashtadhyayi.com/sutraani/7/4/42) |
| -am/-an lengthened | kānta, krānta, klānta, kṣānta, dānta, bhrānta, vānta, śānta, śrānta; khāta, jāta, sāta | [Whitney §955](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 6.4.15](https://ashtadhyayi.com/sutraani/6/4/15), [6.4.42](https://ashtadhyayi.com/sutraani/6/4/42) |
| dā | datta; with a vowel-final prefix -tta (ātta, pratta) | [Whitney §955](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 7.4.46](https://ashtadhyayi.com/sutraani/7/4/46), [7.4.47](https://ashtadhyayi.com/sutraani/7/4/47) |
| single irregulars | śiṣṭa (śās), jagdha, dyūta, syūta, mugdha or mūḍha | [Whitney §954-955](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII) |

- Linking i (iṭ): general rule 7.2.35 adds i before a consonant-initial ārdhadhātuka suffix — [Aṣṭ. 7.2.35](https://ashtadhyayi.com/sutraani/7/2/35). For -ta it is blocked for:
  - monosyllabic roots marked anudātta in the Dhātupāṭha — [Aṣṭ. 7.2.10](https://ashtadhyayi.com/sutraani/7/2/10)
  - śri and roots ending in u/ū/ṛ/ṝ before a kit suffix — [Aṣṭ. 7.2.11](https://ashtadhyayi.com/sutraani/7/2/11)
  - śvi and roots with marker ī — [Aṣṭ. 7.2.14](https://ashtadhyayi.com/sutraani/7/2/14)
  - any root for which i is optional elsewhere — [Aṣṭ. 7.2.15](https://ashtadhyayi.com/sutraani/7/2/15)
  - roots with marker ā, optional when impersonal or inceptive — [Aṣṭ. 7.2.16](https://ashtadhyayi.com/sutraani/7/2/16), [7.2.17](https://ashtadhyayi.com/sutraani/7/2/17)
- vas "dwell" and kṣudh do take i (uṣita, kṣudhita) — [Aṣṭ. 7.2.52](https://ashtadhyayi.com/sutraani/7/2/52). grah has long ī: gṛhīta — [Whitney §956](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). śī keeps guṇa: śayita — [Whitney §956](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- Causatives and other -i stems drop the -i before -ita (kārita type) — [Aṣṭ. 6.4.52](https://ashtadhyayi.com/sutraani/6/4/52).
- Lexicalised forms without i are listed in 7.2.18–34 (kṣubdha, svānta, dhvānta, lagna and others) — [Aṣṭ. 7.2.18](https://ashtadhyayi.com/sutraani/7/2/18).

**-na participles (complete rule set, 8.2.42–61)**

| Rule | Roots and forms | Source |
|---|---|---|
| after r or d (the d also becomes n) | āstīrṇa, viśīrṇa, nigīrṇa; bhinna, chinna. Not carita or mudita, where i intervenes | [Kāśikā 8.2.42](https://ashtadhyayi.com/sutraani/8/2/42) |
| roots in -ā that begin with a cluster containing y/r/l/v | pradrāṇa, mlāna, glāna. Not yāta, snāta | [Kāśikā 8.2.43](https://ashtadhyayi.com/sutraani/8/2/43) |
| the lū group (class 9) | lūna, dhūna, jīna. pūna only for "destroyed", otherwise pūta. The action noun is also in -ni (lūni, kīrṇi) | [Kāśikā 8.2.44](https://ashtadhyayi.com/sutraani/8/2/44) |
| roots with marker o | lagna, udvigna, pīna, sūna, dūna, dīna, ḍīna, līna, rīṇa, vrīṇa | [Kāśikā 8.2.45](https://ashtadhyayi.com/sutraani/8/2/45) |
| kṣi, long form only | kṣīṇa | [Kāśikā 8.2.46](https://ashtadhyayi.com/sutraani/8/2/46) |
| śyā, not of cold touch | śīna "congealed" but śīta "cold" | [Kāśikā 8.2.47](https://ashtadhyayi.com/sutraani/8/2/47) |
| añc, not with an ablative | samakna but udakta | [Kāśikā 8.2.48](https://ashtadhyayi.com/sutraani/8/2/48) |
| div, not of gambling | dyūna but dyūta | [Kāśikā 8.2.49](https://ashtadhyayi.com/sutraani/8/2/49) |
| nir-vā, not of wind | nirvāṇa but nirvāta | [Kāśikā 8.2.50](https://ashtadhyayi.com/sutraani/8/2/50) |
| other substitutes | śuṣka, pakva, kṣāma, prastīma (or prastīta) | [Kāśikā 8.2.51](https://ashtadhyayi.com/sutraani/8/2/51), [8.2.52](https://ashtadhyayi.com/sutraani/8/2/52), [8.2.53](https://ashtadhyayi.com/sutraani/8/2/53), [8.2.54](https://ashtadhyayi.com/sutraani/8/2/54) |
| fixed forms without prefix | phulla, kṣība, kṛśa, ullāgha | [Kāśikā 8.2.55](https://ashtadhyayi.com/sutraani/8/2/55) |
| optional | nunna/nutta, vinna/vitta, samunna/samutta, trāṇa/trāta, ghrāṇa/ghrāta, hrīṇa/hrīta | [Kāśikā 8.2.56](https://ashtadhyayi.com/sutraani/8/2/56) |
| exempt: never -na | dhyāta, khyāta, pūrta, mūrta, matta | [Kāśikā 8.2.57](https://ashtadhyayi.com/sutraani/8/2/57) |
| meaning-bound | vitta "wealth, famed"; bhitta "fragment"; ṛṇa "debt" | [Kāśikā 8.2.58](https://ashtadhyayi.com/sutraani/8/2/58), [8.2.59](https://ashtadhyayi.com/sutraani/8/2/59), [8.2.60](https://ashtadhyayi.com/sutraani/8/2/60) |
| Vedic only | the forms of 8.2.61 | [Aṣṭ. 8.2.61](https://ashtadhyayi.com/sutraani/8/2/61) |

- The different roots vid give four participles: vetti → vidita; vidyate → vinna; vintte → vinna or vitta; vindati → vitta — [Kāśikā 8.2.56](https://ashtadhyayi.com/sutraani/8/2/56).
- The local Dhātupāṭha marks these with o: sphūrj, pyāy, vai, śvi, hā (both), vij, laj, lasj, vraśc, masj, ruj, bhuj (bend), bhañj, laḍ — [vidyut-prakriya data, from ashtadhyayi.com](https://github.com/ashtadhyayi-com/data). A gaṇa rule adds the svādi group of class 4.
- Whitney's list of -na participles, usable as a test set — [Whitney §957](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII):
  - ā and ī/i/u roots: glāna, drāṇa, mlāna, vāna, śyāna, styāna, hīna, dīna; kṣīṇa, ḍīna, pīna, līna, śīna, hrīṇa, dūna, lūna, śūna
  - ṝ roots: kīrṇa, gīrṇa, jīrṇa, tīrṇa, dīrṇa, pūrṇa, śīrṇa, stīrṇa, īrṇa, cīrṇa, gūrṇa, cūrṇa
  - j/c/g roots: bhagna, bhugna, magna, rugṇa, vigna, vṛkṇa, lagna
  - d roots: unna, klinna, kṣuṇṇa, khinna, channa, chinna, tunna, tṛṇṇa, nunna, panna, bhinna, vinna, śanna, sanna, skanna, syanna, svinna, hanna
- Treated as participles though formed differently: pakva, kṣāma, kṛśa, phulla, śuṣka — [Whitney §958](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).

**Voice and meaning of -ta**
- -ta normally expresses the object or the bare action, never the agent — [Kāśikā 3.4.70](https://ashtadhyayi.com/sutraani/3/4/70). Transitive roots therefore give a passive, intransitive roots an "indefinite past active" (gata, bhūta, patita) — [Whitney §952](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- **Active -ta (3.4.72):** motion roots, intransitives, and śliṣ, śī, sthā, ās, vas, jan, ruh, jṝ may use -ta for the agent as well as for the object or the action. All three are correct: gato devadatto grāmam; gato devadattena grāmaḥ; gataṃ devadattena — [Kāśikā 3.4.72](https://ashtadhyayi.com/sutraani/3/4/72). The named roots are listed because they become transitive with prefixes, e.g. ārūḍho vṛkṣaṃ bhavān — [Kāśikā 3.4.72](https://ashtadhyayi.com/sutraani/3/4/72).
- -ta for an action just begun may also be active: prakṛtaḥ kaṭaṃ devadattaḥ — [Kāśikā 3.4.71](https://ashtadhyayi.com/sutraani/3/4/71).
- -ta may denote the place of the action with motion, eating and rest verbs (idam eṣām āsitam, agent in the genitive) — [Kāśikā 3.4.76](https://ashtadhyayi.com/sutraani/3/4/76), [Aṣṭ. 2.3.68](https://ashtadhyayi.com/sutraani/2/3/68).
- With roots of wishing, knowing and honouring, -ta has present sense and a genitive agent: rājñāṃ mataḥ, iṣṭaḥ, buddhaḥ, jñātaḥ, pūjitaḥ — [Kāśikā 3.2.188](https://ashtadhyayi.com/sutraani/3/2/188), [Kāśikā 2.3.67](https://ashtadhyayi.com/sutraani/2/3/67).
- The neuter -ta is also an abstract noun (hasitam "laughter") — [Aṣṭ. 3.3.114](https://ashtadhyayi.com/sutraani/3/3/114). In that use Apte allows no instrumental agent — [Apte §153](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- Usage goes beyond the rule: Speijer lists transitive actives such as pīta, prāpta, vismṛta, vibhakta, praviṣṭa — [Speijer §360](https://archive.org/details/SanskritSyntaxSpeijerOCR). Apte notes the same in Kālidāsa and treats it as an exception — [Apte §152](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- To give an intransitive root a transitive participle, use the causative: pātita "thrown" beside patita "fallen" — [Speijer §360](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Some -ta forms express a present completed state (sthita type) — [Speijer §361](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**-tavat**
- Formed by adding -vat to the -ta/-na participle. It declines like other -vat stems (feminine -vatī) — [Whitney §959-960](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- It is active only, never passive — [Speijer §360](https://archive.org/details/SanskritSyntaxSpeijerOCR). It is mainly predicative, often with no copula, and is later used from intransitives too (gatavatī) — [Whitney §960](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- Its object is accusative, because the genitive is barred with niṣṭhā forms — [Kāśikā 2.3.69](https://ashtadhyayi.com/sutraani/2/3/69).

**Present participles -at (P.) and -māna/-āna (Ā. and passive)**
- They replace the present tense when the word agrees with something not in the nominative: pacantaṃ devadattaṃ paśya, pacatā kṛtam — [Kāśikā 3.2.124](https://ashtadhyayi.com/sutraani/3/2/124). They are also used in address, and for an attendant circumstance or a cause: śayānā bhuñjate yavanāḥ; arjayan vasati — [Aṣṭ. 3.2.125](https://ashtadhyayi.com/sutraani/3/2/125), [Kāśikā 3.2.126](https://ashtadhyayi.com/sutraani/3/2/126).
- -māna follows a-stems (āna gets an m), and ās gives āsīna — [Aṣṭ. 7.2.82](https://ashtadhyayi.com/sutraani/7/2/82), [7.2.83](https://ashtadhyayi.com/sutraani/7/2/83). Otherwise -āna.
- -at declines with a strong stem in -ant; feminine in -ī is from the ugit rule — [Aṣṭ. 4.1.6](https://ashtadhyayi.com/sutraani/4/1/6). -māna/-āna decline as a-stems with feminine -ā — [Aṣṭ. 4.1.4](https://ashtadhyayi.com/sutraani/4/1/4).
- They mark simultaneous action only. For an earlier action use the absolutive: "having climbed the mountain, they rested" needs āruhya, not a present participle — [Apte §142](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- **Not a predicate:** Apte says a nominative present participle cannot stand for "is doing" — [Apte §142](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). Kāśikā's counterexample is devadattaḥ pacati, though it admits san brāhmaṇaḥ and the like in some cases — [Kāśikā 3.2.124](https://ashtadhyayi.com/sutraani/3/2/124).
- Continuous action: participle + ās, sthā, vṛt, bhū or as — [Apte §145](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte), [Speijer §378](https://archive.org/details/SanskritSyntaxSpeijerOCR). Also with verbs of being ashamed — [Apte §146](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). mā + present participle can express a curse or strong wish (mā jīvan) — [Apte §147](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).

**Future participles -iṣyat / -iṣyamāṇa**
- Built on the future stem. Obligatory instead of the future when not agreeing with a nominative, optional otherwise: kariṣyantaṃ devadattaṃ paśya — [Kāśikā 3.3.14](https://ashtadhyayi.com/sutraani/3/3/14). They mean "about to" or "intending to" — [Apte §148](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte) and can express purpose — [Speijer §362](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**Perfect participles -vas / -āna**
- Taught as Vedic (chandasi liṭ), then kvasu in the common language for sad, vas and śru, plus the ready-made upeyivān, anāśvān, anūcāna — [Aṣṭ. 3.2.105](https://ashtadhyayi.com/sutraani/3/2/105), [3.2.106](https://ashtadhyayi.com/sutraani/3/2/106), [3.2.107](https://ashtadhyayi.com/sutraani/3/2/107), [3.2.108](https://ashtadhyayi.com/sutraani/3/2/108), [3.2.109](https://ashtadhyayi.com/sutraani/3/2/109).
- Speijer: classical prose keeps only a handful, epic and kāvya more; the middle -āna perfect is obsolete — [Speijer §359](https://archive.org/details/SanskritSyntaxSpeijerOCR). Apte calls them rare — [Apte §149](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- vidvas "knowing" is a present-sense form taught separately and is fully current — [Aṣṭ. 7.1.36](https://ashtadhyayi.com/sutraani/7/1/36).

**Agreement, auxiliaries, clause functions**
- Participles agree in gender, number and case with their noun — [Apte §141](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte), [Speijer §365](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Only past participles replace a finite verb without an auxiliary. In the first and second person, dropping the auxiliary normally requires an expressed pronoun — [Speijer §376](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- -ta + asti or bhavati is a perfect; + āsīt a pluperfect; + syāt a potential; + bhaviṣyati a future perfect — [Speijer §377](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Impersonal neuter with an instrumental agent is regular for intransitives: gataṃ devadattena — [Kāśikā 3.4.72](https://ashtadhyayi.com/sutraani/3/4/72), [Apte §151](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- Later Sanskrit prefers participles to finite past tenses — [Apte §150](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- A participle can stand for a relative, temporal, causal, concessive (+ api) or conditional clause — [Speijer §362](https://archive.org/details/SanskritSyntaxSpeijerOCR). With its own separate subject it goes into the locative absolute, or the genitive absolute — [Speijer §365-371](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- After verbs of seeing, hearing, knowing and wishing, Sanskrit uses an accusative with participle where English uses object + infinitive. In the passive both become nominative — [Speijer §374](https://archive.org/details/SanskritSyntaxSpeijerOCR).

### Inferences
- Choosing the past predicate:
  1. Transitive and the English is active: -tavat (agent nominative, object accusative), or turn it round into -ta (agent instrumental, participle agreeing with the object). The second is the more usual literary shape (own judgement, consistent with [Apte §150](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte)).
  2. Motion or intransitive root: active -ta with nominative agent.
  3. Agent unknown or unimportant: -ta agreeing with the object, no agent.
  4. First or second person: write the pronoun or add asmi/asi.
- Treat transitive active uses such as vismṛta as recognisable input but do not generate them, except prāpta, praviṣṭa, ārūḍha and other verbs of motion or prefixed 3.4.72 roots.
- Store for every root: participle string, allomorph source rule, and voice class (passive / active / both). Rules plus a list of about 100 exceptions should cover ordinary writing.

### Gaps
- Speijer's and Apte's Sanskrit examples are garbled in the OCR; their English statements were read, but examples were not copied except where confirmed in another source.
- Kale's own list of -na participles was not read (its Devanagari is unreadable in the OCR).
- No corpus count of -ta versus finite past tenses was found.

## 2. Gerundives (-tavya, -anīya, -ya)

### Takeaway
- All three mean "to be done, must be done, fit to be done". They are passive, agree with the object, and take an agent in the instrumental or the genitive. -tavya can be formed from any root; -ya is the one that needs a rule table.
- For intransitive roots use the neuter singular impersonally: bhavatā gantavyam (own example of the pattern in [Apte §155](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte)).

### Cited Findings

**Formation**
- tavya and anīya attach to any root: kartavya, karaṇīya — [Kāśikā 3.1.96](https://ashtadhyayi.com/sutraani/3/1/96). -tavya follows the infinitive in guṇa and linking i; -anīya follows the -ana noun — [Whitney §961-966](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- -ya has three Pāṇinian sources:

| Suffix | Condition | Examples | Source |
|---|---|---|---|
| yat | roots ending in a vowel; final ā becomes e | geya, peya, ceya, jeya | [Kāśikā 3.1.97](https://ashtadhyayi.com/sutraani/3/1/97), [Aṣṭ. 6.4.65](https://ashtadhyayi.com/sutraani/6/4/65) |
| yat | roots in a labial with short a before it | śapya, labhya (but pākya, vākya, kopya, gopya are from ṇyat) | [Kāśikā 3.1.98](https://ashtadhyayi.com/sutraani/3/1/98) |
| yat | śak, sah; gad, mad, car, yam without prefix | rule only | [Aṣṭ. 3.1.99](https://ashtadhyayi.com/sutraani/3/1/99), [3.1.100](https://ashtadhyayi.com/sutraani/3/1/100) |
| kyap (no guṇa; t added after a short vowel) | i, stu, śās, vṛ, ādṛ, juṣ | itya, stutya, śiṣya, vṛtya, ādṛtya, juṣya | [Kāśikā 3.1.109](https://ashtadhyayi.com/sutraani/3/1/109), [Aṣṭ. 6.1.71](https://ashtadhyayi.com/sutraani/6/1/71) |
| kyap | penultimate ṛ, except kḷp and cṛt | vṛtya, vṛdhya | [Kāśikā 3.1.110](https://ashtadhyayi.com/sutraani/3/1/110) |
| kyap or ṇyat | kṛ and vṛṣ | kṛtya or kārya; vṛṣya or varṣya | [Kāśikā 3.1.120](https://ashtadhyayi.com/sutraani/3/1/120) |
| ṇyat (vṛddhi) | roots in ṛ/ṝ or a consonant: the default | kārya, hārya, dhārya, vākya, pākya | [Kāśikā 3.1.124](https://ashtadhyayi.com/sutraani/3/1/124) |
| ṇyat | roots in u/ū when necessity is stressed | lāvya against ordinary lavya | [Kāśikā 3.1.125](https://ashtadhyayi.com/sutraani/3/1/125) |

- Before ṇyat a final c/j becomes k/g — [Aṣṭ. 7.3.52](https://ashtadhyayi.com/sutraani/7/3/52). It stays palatal when the sense is necessity, and in vācya "to be said" (vākya = "sentence") and bhojya "food" — [Aṣṭ. 7.3.65](https://ashtadhyayi.com/sutraani/7/3/65), [7.3.67](https://ashtadhyayi.com/sutraani/7/3/67), [7.3.69](https://ashtadhyayi.com/sutraani/7/3/69).
- Vedic only: gerundives in -tva, -enya, -āyya — [Whitney §966](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).

**Meaning**
- Command, permission, right moment — [Kāśikā 3.3.163](https://ashtadhyayi.com/sutraani/3/3/163). Fitness or deserving — [Kāśikā 3.3.169](https://ashtadhyayi.com/sutraani/3/3/169). Necessity and debt: bhavatā śataṃ dātavyam — [Kāśikā 3.3.171](https://ashtadhyayi.com/sutraani/3/3/171). Ability — [Aṣṭ. 3.3.172](https://ashtadhyayi.com/sutraani/3/3/172).
- Speijer adds probability ("must be") and near future, especially with bhavitavya and bhāvya — [Speijer §357](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Impersonal bhavitavyam / bhāvyam take the agent in the instrumental, and the predicate noun is then also instrumental — [Apte §155-157](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).

**Agent case**
- Agent in the genitive or instrumental: bhavatā kaṭaḥ kartavyaḥ or bhavataḥ kaṭaḥ kartavyaḥ — [Kāśikā 2.3.71](https://ashtadhyayi.com/sutraani/2/3/71).
- When both agent and object could be genitive, the genitive is barred for both: netavyā grāmam ajā devadattena — [Kāśikā 2.3.71](https://ashtadhyayi.com/sutraani/2/3/71).
- bhavya, geya, pravacanīya, upasthānīya, janya, āplāvya, āpātya may also be active — [Aṣṭ. 3.4.68](https://ashtadhyayi.com/sutraani/3/4/68).
- Compounds of an instrumental with a gerundive are for exaggerated praise or blame (kākapeyā nadī), and only with yat/ṇyat forms — [Kāśikā 2.1.33](https://ashtadhyayi.com/sutraani/2/1/33). A genitive does not compound with -tavya, but does with the twin suffix -tavyat, which differs only in accent, so svakartavyam is correct — [S.-kaumudī 2.2.11](https://ashtadhyayi.com/sutraani/2/2/11). In unaccented writing the ban has no effect.

### Inferences
- Default mapping: "must / should" → -tavya; "worth doing, admirable" → -anīya; "can be done / object of" and established adjectives (labhya, jñeya, kārya) → -ya. The three-way split of meaning is a drafting preference, not a rule in the sources, which give all three the same range.
- Prefer the instrumental agent: it can never be confused with a possessor.

### Gaps
- No source read quantifies the instrumental against the genitive agent.
- 3.1.101–119 contain further word-specific forms (avadya, paṇya, varya and others); their commentary was not read in full.

## 3. Absolutive (-tvā, -ya/-tya, -am)

### Takeaway
- Unprefixed root: -tvā. Prefixed or otherwise compounded (not with a-/an-): -ya, or -tya after a short vowel. The absolutive's agent must be the main verb's agent, and its action comes first.
- If the agents differ, use a locative absolute or a separate clause.

### Cited Findings

**Formation**
- -tvā becomes -ya when compounded, except after the negative: prakṛtya but akṛtvā — [Kāśikā 7.1.37](https://ashtadhyayi.com/sutraani/7/1/37). A t is inserted after a short root vowel: vijitya — [Aṣṭ. 6.1.71](https://ashtadhyayi.com/sutraani/6/1/71).
- -tvā is kit and mostly matches the -ta participle in shape — [Whitney §989-991](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). Linking i is optional for some roots — [Aṣṭ. 7.2.50](https://ashtadhyayi.com/sutraani/7/2/50), [7.2.54](https://ashtadhyayi.com/sutraani/7/2/54), [7.2.55](https://ashtadhyayi.com/sutraani/7/2/55), [7.2.56](https://ashtadhyayi.com/sutraani/7/2/56); with i, guṇa often returns — [Aṣṭ. 1.2.18](https://ashtadhyayi.com/sutraani/1/2/18).
- Nasal roots before -ya: praṇatya or praṇamya — [Aṣṭ. 6.4.38](https://ashtadhyayi.com/sutraani/6/4/38). Causatives with a light syllable before the last consonant keep -ay-: praṇamayya — [Aṣṭ. 6.4.56](https://ashtadhyayi.com/sutraani/6/4/56); otherwise -i is dropped — [Aṣṭ. 6.4.51](https://ashtadhyayi.com/sutraani/6/4/51).
- ā-roots do not take ī before -ya — [Aṣṭ. 6.4.69](https://ashtadhyayi.com/sutraani/6/4/69). hā "leave" gives hitvā — [Aṣṭ. 7.4.43](https://ashtadhyayi.com/sutraani/7/4/43).
- Vedic only: -tvā with a prefix — [Aṣṭ. 7.1.38](https://ashtadhyayi.com/sutraani/7/1/38); -tvī, -tvāya — [Whitney §993](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). Epic only (avoid): -ya on bare roots (gṛhya, uṣya) and -tvā on prefixed ones (nivedayitvā) — [Whitney §990](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- cvi words and other gati words count as prefixes, so -ya: śuklīkṛtya, ūrīkṛtya — [Kāśikā 1.4.61](https://ashtadhyayi.com/sutraani/1/4/61).

**Syntax**
- Same agent, earlier action: bhuktvā vrajati. The rule's dual is not restrictive, so chains are fine: snātvā pītvā bhuktvā dattvā vrajati. Wrong when agents differ: bhuktavati brāhmaṇe vrajati devadattaḥ — [Kāśikā 3.4.21](https://ashtadhyayi.com/sutraani/3/4/21).
- Listed exceptions to "earlier": āsyaṃ vyādāya svapiti, cakṣuḥ saṃmīlya hasati (simultaneous) — [Kāśikā 3.4.21](https://ashtadhyayi.com/sutraani/3/4/21).
- The agent is the logical subject, in whatever case it stands: nominative in active clauses, instrumental in passive ones, sometimes genitive, locative or dative, or a general unexpressed person — [Speijer §379-381](https://archive.org/details/SanskritSyntaxSpeijerOCR), [Whitney §994](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).
- Keep the order of events when chaining — [Apte §158-161](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). With different agents use the locative absolute — [Apte §158-161](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- Absolutive + sthā, ās or vṛt expresses a continuing state — [Speijer §381](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- alam and khalu + absolutive mean "enough of, don't": alaṃ kṛtvā — [Kāśikā 3.4.18](https://ashtadhyayi.com/sutraani/3/4/18). The instrumental noun is equally good: alaṃ rodanena — [Kāśikā 3.4.18](https://ashtadhyayi.com/sutraani/3/4/18).
- Absolutives that work as prepositions: adhikṛtya "about", ādāya "with", uddiśya "towards", ārabhya "from", muktvā, vihāya, varjayitvā "except" — [Whitney §994](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).

**-am (ṇamul)**
- For repetition, doubled: bhojaṃ bhojaṃ vrajati, or bhuktvā bhuktvā — [Aṣṭ. 3.4.22](https://ashtadhyayi.com/sutraani/3/4/22). Otherwise it lives in fixed idioms (3.4.24–64): svāduṃkāram, anyathākāram, jīvagrāham and verbs repeating the same root — [Aṣṭ. 3.4.26](https://ashtadhyayi.com/sutraani/3/4/26), [3.4.27](https://ashtadhyayi.com/sutraani/3/4/27), [3.4.36](https://ashtadhyayi.com/sutraani/3/4/36), [3.4.46](https://ashtadhyayi.com/sutraani/3/4/46).
- Final vowels take vṛddhi and ā-roots add y — [Whitney §995](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Aṣṭ. 7.3.33](https://ashtadhyayi.com/sutraani/7/3/33). Whitney calls it rare later — [Whitney §995](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).

**Disagreements**
- 3.4.19 (udīcāṃ māṅo vyatīhāre): Speijer disputes the traditional reading — [Speijer §379-381](https://archive.org/details/SanskritSyntaxSpeijerOCR). It has no practical effect on prose.

### Inferences
- Generation check: resolve the logical agent of the main clause (instrumental if passive), compare with the absolutive's agent, and reject on mismatch. This one test catches the commonest learner error.
- Limit chains to three or four absolutives, then start a new sentence (own judgement for clarity).
- Do not generate -am except the doubled form and stored idioms.

### Gaps
- No source read states a maximum chain length.
- A full list of roots with optional i before -tvā was not compiled; 7.2.50–56 and 1.2.18–26 are the places to encode.

## 4. Infinitive (-tum) and its substitutes

### Takeaway
- Use -tum only (a) for purpose with a verb of motion or doing, (b) after verbs of wishing with the same agent, (c) after the 3.4.65 verbs (śak, dhṛṣ, jñā, glā, ghaṭ, rabh, labh, kram, sah, arh, and "be"), (d) after "able, enough" words, (e) after kāla, samaya, velā.
- It is never a subject or object noun, and there is no accusative + infinitive.

### Cited Findings

**Formation**
- Guṇa root + (i)tum — [Whitney §968](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). i is optional for iṣ, sah, lubh, ruṣ, riṣ — [Aṣṭ. 7.2.48](https://ashtadhyayi.com/sutraani/7/2/48). The other infinitives (-tave, -tavai, -dhyai, -toḥ and so on) are Vedic — [Aṣṭ. 3.4.9](https://ashtadhyayi.com/sutraani/3/4/9), [Whitney §970](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII).

**Licensing**

| Context | Example | Source |
|---|---|---|
| purpose of another action (future sense) | bhoktuṃ vrajati = bhojako vrajati | [Kāśikā 3.3.10](https://ashtadhyayi.com/sutraani/3/3/10) |
| wishing, same agent only | icchati bhoktum | [Kāśikā 3.3.158](https://ashtadhyayi.com/sutraani/3/3/158) |
| kāla, samaya, velā (also anehas) | kālo bhoktum | [Kāśikā 3.3.167](https://ashtadhyayi.com/sutraani/3/3/167), [S.-kaumudī 3.3.167](https://ashtadhyayi.com/sutraani/3/3/167) |
| śak, dhṛṣ, jñā, glā, ghaṭ, rabh, labh, kram, sah, arh, and as/bhū/vid "be" | śaknoti bhoktum; asti bhoktum | [Kāśikā 3.4.65](https://ashtadhyayi.com/sutraani/3/4/65) |
| alam, paryāpta, samartha and similar "capable" | samartho bhoktum | [Kāśikā 3.4.66](https://ashtadhyayi.com/sutraani/3/4/66) |

- **Disagreement:** Bhaṭṭoji restricts "words of that meaning" in 3.4.65 to "be" only — [S.-kaumudī 3.4.65](https://ashtadhyayi.com/sutraani/3/4/65). Apte argues that synonyms of all the listed verbs must be accepted, because good authors use them — [Apte §176](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- Not licensed: subject or object of a sentence. "Getting up early is healthy" needs an action noun (utthānam); "I heard him speak" needs a participle — [Apte §173](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte), [Speijer §383-390](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**"Wants him to go" (different agents)**
- *tvāṃ gantum icchāmi* is wrong in that sense — [Apte §175](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). Kāśikā gives the participle: devadattaṃ bhuñjānam icchati yajñadattaḥ — [Kāśikā 3.3.158](https://ashtadhyayi.com/sutraani/3/3/158).
- Or a finite optative or imperative beside the verb of wishing: icchāmi bhuñjīta bhavān / icchāmi bhuṅktāṃ bhavān — [Kāśikā 3.3.157](https://ashtadhyayi.com/sutraani/3/3/157). With the same agent an optative + iti is also possible: bhuñjīyetīcchati — [Kāśikā 3.3.159](https://ashtadhyayi.com/sutraani/3/3/159).

**Passive infinitives**
- The infinitive has no voice; the governing word shows it — [Whitney §988](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Speijer §387-389](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- With śak: tyaktuṃ na śakyate; śakyam avāptum — [Whitney §988](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII). śakya can agree with the object in the nominative, or stay neuter śakyam with a nominative object, or take an accusative object with an instrumental agent — [Speijer §387-389](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- śakita has passive sense, śakta active — [Speijer §387-389](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- With yukta: three constructions again (neuter + accusative, neuter + nominative, agreeing). The agent is instrumental or, more often, genitive. nyāyya works the same way — [Speijer §387-389](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- arhasi + infinitive is a polite request; na yujyate + infinitive "it is not proper" — [Apte §179-180](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).

**"Easy to do", "hard to do"**
- Not an infinitive. Use su-, dus- or īṣat- + root in -a (khal): sukaraḥ, duṣkaraḥ, īṣatkaraḥ kaṭo bhavatā. The agent is instrumental — [Kāśikā 3.3.126](https://ashtadhyayi.com/sutraani/3/3/126), [Kāśikā 2.3.69](https://ashtadhyayi.com/sutraani/2/3/69). Roots in ā take -ana: supāna, duṣpāna, sudāna — [Kāśikā 3.3.128](https://ashtadhyayi.com/sutraani/3/3/128).

**-tu-kāma**
- Before kāma and manas the final m is dropped: vaktukāma, vaktumanas — [Whitney §968](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XIII), [Apte §181](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). Speijer says only these two compound with an infinitive — [Speijer §385](https://archive.org/details/SanskritSyntaxSpeijerOCR).

### Inferences
- Translating an English infinitive, test in this order: subject/object → -ana noun; "easy/hard to" → su-/dus-; different agent → participle, optative or causative; purpose → -tum, or -ana + artham / dative; otherwise check the licensing list.
- Prefer agreeing śakya with a nominative object (sa draṣṭuṃ śakyaḥ), since all sources accept it.

### Gaps
- Causative ("he makes him go") as a rendering of "wants him to go" is common sense but was not found stated in the sources read.
- Speijer's individual citations for śakyam + accusative could not be checked because of OCR damage.

## 5. Action and agent nouns, and the case of their arguments

### Takeaway
- Safest productive nouns: -ana (neuter, "doing X") from any root, -tṛ or -aka (agent) from any root, -in for habit or as a compound final. -a (masculine) and -ti (feminine) are common but should be looked up.
- Default case of both agent and object with these nouns is the genitive. If both are expressed, object genitive and agent instrumental. Participles, -tvā, -tum, -ta/-tavat, -u, -uka and habitual -tṛ (tṛn) keep the accusative object.

### Cited Findings

**Action nouns**

| Suffix | Gender | Use and examples | Source |
|---|---|---|---|
| -ana (lyuṭ) | n. | the action: hasanam, śayanam, āsanam; also instrument or place: godohanī, saktudhānī | [Kāśikā 3.3.115](https://ashtadhyayi.com/sutraani/3/3/115), [3.3.117](https://ashtadhyayi.com/sutraani/3/3/117) |
| -a (ghañ), with vṛddhi or guṇa and c/j > k/g | m. | pāka, tyāga, rāga; also a non-agent participant as a name: āhāra, prāsa | [Kāśikā 3.3.18](https://ashtadhyayi.com/sutraani/3/3/18), [3.3.19](https://ashtadhyayi.com/sutraani/3/3/19), [Aṣṭ. 7.3.52](https://ashtadhyayi.com/sutraani/7/3/52) |
| -a (ac), roots in i/ī | m. | caya, jaya, kṣaya | [Kāśikā 3.3.56](https://ashtadhyayi.com/sutraani/3/3/56) |
| -a (ap), roots in ṝ or u/ū | m. | kara, śara, stava, lava | [Kāśikā 3.3.57](https://ashtadhyayi.com/sutraani/3/3/57) |
| -ti (ktin) | f. | kṛti, citi, mati, stuti, iṣṭi, śruti, āpti, labdhi | [Kāśikā 3.3.94](https://ashtadhyayi.com/sutraani/3/3/94) |
| -ā, from derived stems | f. | cikīrṣā, jihīrṣā, putrīyā | [Kāśikā 3.3.102](https://ashtadhyayi.com/sutraani/3/3/102) |
| -ā, heavy roots ending in a consonant | f. | īhā, ūhā (but bhakti, nīti) | [Kāśikā 3.3.103](https://ashtadhyayi.com/sutraani/3/3/103) |
| -anā (yuc), from causatives and ās, śranth | f. | kāraṇā, hāraṇā, āsanā | [Kāśikā 3.3.107](https://ashtadhyayi.com/sutraani/3/3/107) |
| -na (naṅ) | m. | yajña, yatna, praśna type | [Aṣṭ. 3.3.90](https://ashtadhyayi.com/sutraani/3/3/90) |

**Agent nouns**

| Suffix | Use and examples | Source |
|---|---|---|
| -aka (ṇvul), -tṛ (tṛc) | any root: kāraka, kartṛ; hāraka, hartṛ | [Kāśikā 3.1.133](https://ashtadhyayi.com/sutraani/3/1/133) |
| -ana, -in, -a | from the nandi, grahi and pac lists: nandana, grāhin, paca | [Kāśikā 3.1.134](https://ashtadhyayi.com/sutraani/3/1/134) |
| -a (ka) | roots with penult i/u/ṛ, and jñā, prī, kṝ: budha, jña, priya | [Kāśikā 3.1.135](https://ashtadhyayi.com/sutraani/3/1/135) |
| -a (aṇ) with an object in compound | kumbhakāra, nagarakāra, vedādhyāya; not with gam or dṛś (no *grāmagāma*) | [Kāśikā 3.2.1](https://ashtadhyayi.com/sutraani/3/2/1) |
| -in (ṇini) with a noun in compound, for habit | uṣṇabhojin, śītabhojin; also "does well": sādhukārin | [Kāśikā 3.2.78](https://ashtadhyayi.com/sutraani/3/2/78) |
| -tṛ (tṛn) for habit, duty, skill; takes an accusative | kartā kaṭān; vaditā janāpavādān | [Kāśikā 3.2.135](https://ashtadhyayi.com/sutraani/3/2/135) |
| -iṣṇu | listed roots, habitual | [Aṣṭ. 3.2.136](https://ashtadhyayi.com/sutraani/3/2/136) |
| -u, from desideratives | cikīrṣu type; "wishing to" | [Aṣṭ. 3.2.168](https://ashtadhyayi.com/sutraani/3/2/168) |
| -aka for purpose (future) | bhojako vrajati | [Kāśikā 3.3.10](https://ashtadhyayi.com/sutraani/3/3/10) |

- Agent nouns in -tṛ are made freely at every period and also build the periphrastic future — [Whitney §1182](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII).

**Case of arguments (2.3.65–71)**

| Rule | Effect | Source |
|---|---|---|
| 2.3.65 | agent or object of a kṛt noun: genitive | [Kāśikā 2.3.65](https://ashtadhyayi.com/sutraani/2/3/65) |
| 2.3.66 | both expressed: only the object is genitive, agent instrumental: āścaryo gavāṃ doho 'gopālakena | [Kāśikā 2.3.66](https://ashtadhyayi.com/sutraani/2/3/66) |
| 2.3.67 | -ta with present sense: genitive agent, rājñāṃ mataḥ | [Kāśikā 2.3.67](https://ashtadhyayi.com/sutraani/2/3/67) |
| 2.3.68 | -ta denoting place: genitive | [Aṣṭ. 2.3.68](https://ashtadhyayi.com/sutraani/2/3/68) |
| 2.3.69 | no genitive with participles that replace a tense, -u, -uka, indeclinables (-tvā, -tum), -ta/-tavat, khal words, and tṛn. The object is accusative, the agent instrumental | [Kāśikā 2.3.69](https://ashtadhyayi.com/sutraani/2/3/69) |
| exceptions to 2.3.69 | dāsyāḥ kāmukaḥ; dviṣ + present participle takes either case | [Kāśikā 2.3.69](https://ashtadhyayi.com/sutraani/2/3/69) |
| 2.3.70 | no genitive with future -aka, or with -in for future or debt: kaṭaṃ kārako vrajati, grāmaṃ gamī, śataṃ dāyī. Ordinary yavānāṃ lāvakaḥ keeps it | [Kāśikā 2.3.70](https://ashtadhyayi.com/sutraani/2/3/70) |
| 2.3.71 | gerundive: genitive or instrumental agent | [Kāśikā 2.3.71](https://ashtadhyayi.com/sutraani/2/3/71) |

### Inferences
- For "the X-ing of Y by Z" generate Y-genitive + -ana + Z-instrumental.
- For a stable class label or profession use -aka or an upapada compound in -kāra/-in; for a one-off doer use -tṛ with a genitive object (jagataḥ kartā, own example).
- -ti and ghañ nouns often have lexicalised meanings, so generate them from a dictionary list and fall back to -ana.

### Gaps
- The exact feminine forms of agent nouns (kartrī, kārikā) were not traced to a rule read here, beyond [Whitney §1182](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII) for -trī.
- 3.3.18–130 contain many root-specific rules; only the general ones were read.

## 6. Taddhita suffixes needed for writing

### Takeaway
- Generate freely: -tva, -tā (abstract), -vat/-mat and -in (possession), -vat "like", -tara/-tama, -maya, -tas, cvi + kṛ/bhū, -śas and -dhā with numbers. Look up: -ika, -īya, -ya, -a, -eya, -iman, -ka, -vin.
- Suffixes with marker ñ, ṇ or k cause vṛddhi of the first vowel. The rest do not.

### Cited Findings

**Stem changes**
- First-vowel vṛddhi before suffixes marked ñ/ṇ or k: gārgya, aupagava — [Kāśikā 7.2.117](https://ashtadhyayi.com/sutraani/7/2/117), [Aṣṭ. 7.2.118](https://ashtadhyayi.com/sutraani/7/2/118).
- If the first vowel follows a word-final y or v made by sandhi, no vṛddhi; insert ai or au instead: vaiyākaraṇa (vi-ākaraṇa), sauvaśva — [Kāśikā 7.3.3](https://ashtadhyayi.com/sutraani/7/3/3).
- Some compounds take vṛddhi in both members — [Kāśikā 7.3.20](https://ashtadhyayi.com/sutraani/7/3/20), [Aṣṭ. 7.3.19](https://ashtadhyayi.com/sutraani/7/3/19), [7.3.21](https://ashtadhyayi.com/sutraani/7/3/21).
- Before a vowel or y suffix, final a/ā/i/ī drops and u becomes o (av) — [Aṣṭ. 6.4.148](https://ashtadhyayi.com/sutraani/6/4/148), [6.4.146](https://ashtadhyayi.com/sutraani/6/4/146), [Whitney §1203](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII). Final -n with its vowel drops — [Aṣṭ. 6.4.144](https://ashtadhyayi.com/sutraani/6/4/144).
- Whitney's list of vṛddhi-causing suffixes: -a, -ya, -i, -āyana, -eya, -īya, -aka, -ika — [Whitney §1204](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII). Note that -īya and -ya also occur without vṛddhi, depending on the Pāṇinian suffix.

**Suffix table**

| Suffix | Adds | Condition and examples | vṛddhi | Source |
|---|---|---|---|---|
| -tva n., -tā f. | "-ness" | any noun or adjective: aśvatva, aśvatā, gotva | no | [Kāśikā 5.1.119](https://ashtadhyayi.com/sutraani/5/1/119), [Whitney §1236-1239](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII) |
| -iman m. | quality | pṛthu group and colours, optional: prathiman, mradiman, śukliman; -tva/-tā always possible | no | [Kāśikā 5.1.122](https://ashtadhyayi.com/sutraani/5/1/122), [5.1.123](https://ashtadhyayi.com/sutraani/5/1/123) |
| -ya n. (ṣyañ) | quality or action | colours, dṛḍha group, quality words, brāhmaṇa group: śauklya, dārḍhya, jāḍya, brāhmaṇya | yes | [Kāśikā 5.1.123](https://ashtadhyayi.com/sutraani/5/1/123), [5.1.124](https://ashtadhyayi.com/sutraani/5/1/124) |
| -mat / -vat | "having" | gomat, vṛkṣavat | no | [Kāśikā 5.2.94](https://ashtadhyayi.com/sutraani/5/2/94) |
| -in, -ika | "having" | after short -a: daṇḍin, daṇḍika, chattrin; -vat also allowed. Not after -ā (śraddhāvat), one-syllable stems, class names, or a locative sense | no | [Kāśikā 5.2.115](https://ashtadhyayi.com/sutraani/5/2/115) |
| -vin | "having" | -as stems, māyā, medhā, sraj: yaśasvin, tapasvin, medhāvin, sragvin | no | [Kāśikā 5.2.121](https://ashtadhyayi.com/sutraani/5/2/121) |
| -ita | "in which X has appeared" | tāraka group: tārakita, puṣpita | no | [Kāśikā 5.2.36](https://ashtadhyayi.com/sutraani/5/2/36) |
| -vat (indeclinable) | "like", of an **action** | brāhmaṇavad vartate; not for likeness of quality or thing (*putravat sthūlaḥ* is excluded) | no | [Kāśikā 5.1.115](https://ashtadhyayi.com/sutraani/5/1/115) |
| -vat (indeclinable) | "as in / as of" | mathurāvat srughne prākāraḥ; devadattavat | no | [Kāśikā 5.1.116](https://ashtadhyayi.com/sutraani/5/1/116) |
| -a (aṇ) | descent, "belonging to", "studies" | aupagava; chāndasa, vaiyākaraṇa | yes | [Kāśikā 4.1.92](https://ashtadhyayi.com/sutraani/4/1/92), [4.3.120](https://ashtadhyayi.com/sutraani/4/3/120), [4.2.59](https://ashtadhyayi.com/sutraani/4/2/59) |
| -ika (ṭhak/ṭhañ) | "with, by, of time" and more | ākṣika, ābhrika; māsika, sāṃvatsarika; dhārmika, vaidika | yes | [Kāśikā 4.4.2](https://ashtadhyayi.com/sutraani/4/4/2), [4.3.11](https://ashtadhyayi.com/sutraani/4/3/11), [Whitney §1222](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII) |
| -īya (cha) | "relating to", "good for" | stems whose first vowel is ā/ai/au: śālīya, gārgīya; "good for": vatsīya | no | [Kāśikā 4.2.114](https://ashtadhyayi.com/sutraani/4/2/114), [5.1.5](https://ashtadhyayi.com/sutraani/5/1/5) |
| -ya (yat) | "skilled in, fit for", "good for" | karmaṇya, sāmanya, śaraṇya; gavya, haviṣya | no | [Kāśikā 4.4.98](https://ashtadhyayi.com/sutraani/4/4/98), [5.1.5](https://ashtadhyayi.com/sutraani/5/1/5) |
| -maya (f. -ī) | "made of", "full of" | aśmamaya (optional beside āśmana), not for food or clothing; annamaya "abounding in food" | no | [Kāśikā 4.3.143](https://ashtadhyayi.com/sutraani/4/3/143), [5.4.21](https://ashtadhyayi.com/sutraani/5/4/21), [Whitney §1225](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII) |
| -tana | "of that time" | sāyaṃtana, ciraṃtana, divātana | no | [Kāśikā 4.3.23](https://ashtadhyayi.com/sutraani/4/3/23) |
| -tya | "of that place" | tatratya, dākṣiṇātya | no | [Whitney §1245](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII), [Aṣṭ. 4.2.104](https://ashtadhyayi.com/sutraani/4/2/104) |
| -tas | "from", also general | from pronouns and bahu: kutas, tatas, bahutas; after nouns āditas, madhyatas, pārśvatas (open list) | no | [Kāśikā 5.3.7](https://ashtadhyayi.com/sutraani/5/3/7), [5.4.44](https://ashtadhyayi.com/sutraani/5/4/44) |
| -tra | "in" | pronouns and bahu: kutra, tatra, bahutra; irregular iha, kva | no | [Kāśikā 5.3.10](https://ashtadhyayi.com/sutraani/5/3/10), [Aṣṭ. 5.3.11](https://ashtadhyayi.com/sutraani/5/3/11), [5.3.12](https://ashtadhyayi.com/sutraani/5/3/12) |
| -dā | "at that time" | sarvadā, ekadā, anyadā, kadā, yadā, tadā; also idānīm, adhunā | no | [Kāśikā 5.3.15](https://ashtadhyayi.com/sutraani/5/3/15), [Aṣṭ. 5.3.17](https://ashtadhyayi.com/sutraani/5/3/17), [5.3.18](https://ashtadhyayi.com/sutraani/5/3/18) |
| -thā | "in that way" | tathā, yathā, sarvathā; irregular ittham, katham | no | [Kāśikā 5.3.23](https://ashtadhyayi.com/sutraani/5/3/23), [Aṣṭ. 5.3.24](https://ashtadhyayi.com/sutraani/5/3/24), [5.3.25](https://ashtadhyayi.com/sutraani/5/3/25) |
| -dhā | "in n ways" | ekadhā, dvidhā, pañcadhā | no | [Kāśikā 5.3.42](https://ashtadhyayi.com/sutraani/5/3/42) |
| -kṛtvas, -s | "n times" | pañcakṛtvaḥ type; dviḥ, triḥ, catuḥ; sakṛt "once" | no | [Aṣṭ. 5.4.17](https://ashtadhyayi.com/sutraani/5/4/17), [5.4.18](https://ashtadhyayi.com/sutraani/5/4/18), [5.4.19](https://ashtadhyayi.com/sutraani/5/4/19) |
| -śas | "by, each" | bahuśaḥ, alpaśaḥ; dviśaḥ, pādaśaḥ | no | [Kāśikā 5.4.42](https://ashtadhyayi.com/sutraani/5/4/42), [5.4.43](https://ashtadhyayi.com/sutraani/5/4/43) |
| -tara, -tama | comparative (of two), superlative | āḍhyatara, āḍhyatama; from any adjective | no | [Kāśikā 5.3.55](https://ashtadhyayi.com/sutraani/5/3/55), [5.3.57](https://ashtadhyayi.com/sutraani/5/3/57) |
| -īyas, -iṣṭha | the same | only from words naming a quality: paṭīyas, laghiṣṭha (not *pācakīyas*) | no | [Kāśikā 5.3.58](https://ashtadhyayi.com/sutraani/5/3/58) |
| -tarām, -tamām | on verbs and indeclinables | pacatitarām, uccaistarām | no | [Kāśikā 5.4.11](https://ashtadhyayi.com/sutraani/5/4/11), [Aṣṭ. 5.3.56](https://ashtadhyayi.com/sutraani/5/3/56) |
| -kalpa, -deśya, -deśīya | "almost" | paṭukalpa, paṭudeśīya | no | [Kāśikā 5.3.67](https://ashtadhyayi.com/sutraani/5/3/67) |
| -ka | unknown, contempt, pity, smallness | aśvaka, putraka, tailaka; indeclinables and pronouns insert -ak-: uccakaiḥ, sarvake | no | [Kāśikā 5.3.73](https://ashtadhyayi.com/sutraani/5/3/73), [5.3.74](https://ashtadhyayi.com/sutraani/5/3/74), [5.3.76](https://ashtadhyayi.com/sutraani/5/3/76), [5.3.85](https://ashtadhyayi.com/sutraani/5/3/85), [5.3.71](https://ashtadhyayi.com/sutraani/5/3/71) |
| cvi + kṛ, bhū, as | "make / become X that was not X" | śuklīkaroti, ghaṭībhavati | no | [Kāśikā 5.4.50](https://ashtadhyayi.com/sutraani/5/4/50) |
| -sāt + kṛ/bhū/as | "turn wholly into" | agnisād bhavati, udakasād bhavati; optional beside cvi | no | [Kāśikā 5.4.52](https://ashtadhyayi.com/sutraani/5/4/52) |

- -mat becomes -vat after m or a/ā, or when m or a/ā is the second-last sound: vṛkṣavat, mālāvat, yaśasvat, lakṣmīvat type (śamīvat); but agnimat, vāyumat. The yava group is exempt (yavamat, bhūmimat, ūrmimat) — [Kāśikā 8.2.9](https://ashtadhyayi.com/sutraani/8/2/9).
- cvi: final a/ā becomes ī — [Kāśikā 7.4.32](https://ashtadhyayi.com/sutraani/7/4/32). The result is a gati, so absolutive -ya and compounding apply — [Kāśikā 1.4.61](https://ashtadhyayi.com/sutraani/1/4/61).
- Suppletive comparatives (śreyas, jyāyas, nedīyas, sādhīyas, kanīyas) come from 5.3.60–64 — [Aṣṭ. 5.3.60](https://ashtadhyayi.com/sutraani/5/3/60), [5.3.61](https://ashtadhyayi.com/sutraani/5/3/61), [5.3.62](https://ashtadhyayi.com/sutraani/5/3/62), [5.3.63](https://ashtadhyayi.com/sutraani/5/3/63), [5.3.64](https://ashtadhyayi.com/sutraani/5/3/64).
- A feminine adjective returns to its masculine stem before -tara, -tama, -tas, -tra, -kalpa and similar — [Aṣṭ. 6.3.35](https://ashtadhyayi.com/sutraani/6/3/35).
- Productivity: Whitney describes -in as formed "almost unlimitedly" from a-stems — [Whitney §1230](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII); -tva and -tā have "the specific office" of making abstracts in the later language — [Whitney §1236](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII); -ka and -vat/-mat are also very free — [Whitney §1222](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII), [Whitney §1233](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVII).

### Inferences
- Rule for "like": action → X-vat; quality or thing → X iva, X-sadṛśa, X-tulya or a comparison compound (section 7).
- Choose -tva by default for abstracts, because its neuter declension is simple and never clashes with a feminine adjective. -tā suits philosophical and personal qualities; the two are interchangeable by rule.
- For "relating to X" a genitive or a compound is always safe. Use a vṛddhi adjective only if it is in the dictionary.

### Gaps
- Which of -ika, -īya, -a, -ya a given noun takes is governed by long word lists (gaṇas) in 4.1–5.1; these were not enumerated.
- Productivity statements come from Whitney's description, not counts.

## 7. Compounds

### Takeaway
- Four families: avyayībhāva (first member leads, indeclinable), tatpuruṣa including karmadhāraya and dvigu (last member leads and gives gender), bahuvrīhi (adjective describing something outside), dvandva (all members equal).
- Any member that is a noun or adjective appears as a bare stem. Then apply, in order: first-member change, last-member change (samāsānta), sandhi, gender, number.
- A compound is allowed only between words that directly construe with each other (2.1.1), and genitive compounds have a list of bans (2.2.10–16).

### Cited Findings

**General rules**
- Only semantically connected words compound — [Kāśikā 2.1.1](https://ashtadhyayi.com/sutraani/2/1/1). Compounding is generally optional from 2.1.11 on; obligatory for the types in 2.2.17–19 and for most avyayībhāvas — [Aṣṭ. 2.1.11](https://ashtadhyayi.com/sutraani/2/1/11), [Kāśikā 2.2.18](https://ashtadhyayi.com/sutraani/2/2/18), [2.2.19](https://ashtadhyayi.com/sutraani/2/2/19). Satuluri lists 2.1.5–10 and 2.2.17–20 as the obligatory ranges — [Satuluri 2015 p. 15](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).
- Inner case endings drop — [Aṣṭ. 2.4.71](https://ashtadhyayi.com/sutraani/2/4/71). The result is a new nominal stem — [Aṣṭ. 1.2.46](https://ashtadhyayi.com/sutraani/1/2/46).
- The member named in the nominative by the rule is "upasarjana" and goes first — [Aṣṭ. 1.2.43](https://ashtadhyayi.com/sutraani/1/2/43), [Aṣṭ. 2.2.30](https://ashtadhyayi.com/sutraani/2/2/30).
- All compounds divide into two parts at each level; only dvandva joins more than two at once — [Whitney §1247-1248](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII). Tradition also allows bahuvrīhis of several words — [Kāśikā 2.2.24](https://ashtadhyayi.com/sutraani/2/2/24).
- First member: weak or middle stem; -an and -in stems lose n (rājan > rāja-) — [Whitney §1249](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII), [Aṣṭ. 8.2.7](https://ashtadhyayi.com/sutraani/8/2/7).
- A final feminine or go-word that has become subordinate is shortened: citragu, niṣkauśāmbi, atimāla — [Aṣṭ. 1.2.48](https://ashtadhyayi.com/sutraani/1/2/48).

**A. Avyayībhāva**
- Condition: an indeclinable + noun in the meanings of 2.1.6 (case sense, near, abundance, lack, absence, past, after, according to, in order, together with, up to the end, and others) — [Aṣṭ. 2.1.6](https://ashtadhyayi.com/sutraani/2/1/6). Also yāvat, prati, pari, ā, abhi, pāre, madhye — [Aṣṭ. 2.1.8](https://ashtadhyayi.com/sutraani/2/1/8), [2.1.12](https://ashtadhyayi.com/sutraani/2/1/12), [2.1.13](https://ashtadhyayi.com/sutraani/2/1/13), [2.1.14](https://ashtadhyayi.com/sutraani/2/1/14), [2.1.18](https://ashtadhyayi.com/sutraani/2/1/18). yathā does not form one when it means mere similarity — [Aṣṭ. 2.1.7](https://ashtadhyayi.com/sutraani/2/1/7).
- Form: neuter and indeclinable — [Kāśikā 2.4.18](https://ashtadhyayi.com/sutraani/2/4/18), [Aṣṭ. 1.1.41](https://ashtadhyayi.com/sutraani/1/1/41). -a stems take -am in every case except the ablative (upakumbham, upakumbhāt); instrumental and locative optionally — [Aṣṭ. 2.4.83](https://ashtadhyayi.com/sutraani/2/4/83), [2.4.84](https://ashtadhyayi.com/sutraani/2/4/84). Long finals shorten (adhistri) — [Aṣṭ. 1.2.47](https://ashtadhyayi.com/sutraani/1/2/47), [Kāśikā 2.4.18](https://ashtadhyayi.com/sutraani/2/4/18).
- saha becomes sa, except with time words — [Aṣṭ. 6.3.81](https://ashtadhyayi.com/sutraani/6/3/81).
- Last member: śarad group adds -a (upaśaradam, pratyakṣam); -an stems become -am (uparājam, adhyātmam), optional for neuters (upacarma/upacarmam) — [Kāśikā 5.4.107](https://ashtadhyayi.com/sutraani/5/4/107), [5.4.108](https://ashtadhyayi.com/sutraani/5/4/108), [5.4.109](https://ashtadhyayi.com/sutraani/5/4/109).
- Productive for writers: yathā- (yathāśakti type), yāvat-, prati- (distributive), sa- (sādaram) — [Whitney §1313](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII).

**B. Tatpuruṣa by case**

| Case | Licensed last members | Examples | Source |
|---|---|---|---|
| acc. | śrita, atīta, patita, gata, atyasta, prāpta, āpanna; gamin, gāmin, bubhukṣu | grāmagāmin, odanabubhukṣu; duration muhūrtasukha | [Kāśikā 2.1.24](https://ashtadhyayi.com/sutraani/2/1/24), [Aṣṭ. 2.1.28](https://ashtadhyayi.com/sutraani/2/1/28), [2.1.29](https://ashtadhyayi.com/sutraani/2/1/29) |
| instr. | a quality caused by it, artha; pūrva, sadṛśa, sama, ūna-words, kalaha, nipuṇa, miśra, ślakṣṇa | śaṅkulākhaṇḍa, dhānyārtha | [Kāśikā 2.1.30](https://ashtadhyayi.com/sutraani/2/1/30), [2.1.31](https://ashtadhyayi.com/sutraani/2/1/31) |
| instr. | agent or instrument + kṛt word | ahihata, nakhanirbhinna; not with -tavat | [Kāśikā 2.1.32](https://ashtadhyayi.com/sutraani/2/1/32) |
| dat. | material for a product; artha, bali, hita, sukha, rakṣita | yūpadāru; dvijārtha (obligatory, agrees with its noun). Not *randhanasthālī* in the dative sense | [Kāśikā 2.1.36](https://ashtadhyayi.com/sutraani/2/1/36) |
| abl. | bhaya, bhīta, bhīti, bhī | vṛkabhaya, vṛkabhīta; also accepted: grāmanirgata, adharmajugupsu | [Kāśikā 2.1.37](https://ashtadhyayi.com/sutraani/2/1/37) |
| abl. | apeta, apoḍha, mukta, patita, apatrasta, in some cases only | sukhāpeta, svargapatita; not prāsādāt patitaḥ | [Kāśikā 2.1.38](https://ashtadhyayi.com/sutraani/2/1/38) |
| abl. kept | stoka, antika, dūra words, kṛcchra + -ta | stokānmukta, dūrādāgata | [Kāśikā 2.1.39](https://ashtadhyayi.com/sutraani/2/1/39), [Aṣṭ. 6.3.2](https://ashtadhyayi.com/sutraani/6/3/2) |
| gen. | any noun, with the bans below | rājapuruṣa | [Aṣṭ. 2.2.8](https://ashtadhyayi.com/sutraani/2/2/8) |
| loc. | śauṇḍa group: dhūrta, pravīṇa, paṇḍita, kuśala, capala, nipuṇa; siddha, śuṣka, pakva, bandha | akṣaśauṇḍa, ātapaśuṣka, sthālīpakva | [Kāśikā 2.1.40](https://ashtadhyayi.com/sutraani/2/1/40), [2.1.41](https://ashtadhyayi.com/sutraani/2/1/41) |
| part first | pūrva, apara, adhara, uttara, ardha + whole | pūrvakāya, ardhapippalī | [Kāśikā 2.2.1](https://ashtadhyayi.com/sutraani/2/2/1), [2.2.2](https://ashtadhyayi.com/sutraani/2/2/2) |

- **Banned genitives:**
  - partitive: manuṣyāṇāṃ śūratamaḥ — [Kāśikā 2.2.10](https://ashtadhyayi.com/sutraani/2/2/10)
  - with ordinals (chātrāṇāṃ pañcamaḥ), quality nouns (kākasya kārṣṇyam), words of satiety, present participles, indeclinables, -tavya (but not -tavyat, see section 2) — [Kāśikā 2.2.11](https://ashtadhyayi.com/sutraani/2/2/11), [S.-kaumudī 2.2.11](https://ashtadhyayi.com/sutraani/2/2/11)
  - agent genitive with present-sense -ta: rājñāṃ mataḥ — [Kāśikā 2.2.12](https://ashtadhyayi.com/sutraani/2/2/12)
  - object genitive when the agent is also expressed — [Kāśikā 2.2.14](https://ashtadhyayi.com/sutraani/2/2/14)
  - with -tṛ and -aka agent nouns — [Kāśikā 2.2.15](https://ashtadhyayi.com/sutraani/2/2/15), [2.2.16](https://ashtadhyayi.com/sutraani/2/2/16). Exceptions: the yājaka group, which includes pūjaka, paricāraka, adhyāpaka, hotṛ and bhartṛ ("husband", bhūbhartā) — [Kāśikā 2.2.9](https://ashtadhyayi.com/sutraani/2/2/9), [S.-kaumudī 2.2.15](https://ashtadhyayi.com/sutraani/2/2/15). Smell and taste qualities also compound: candanagandha — [Kāśikā 2.2.9](https://ashtadhyayi.com/sutraani/2/2/9). The compound is obligatory for games and trades (dantalekhaka) — [Kāśikā 2.2.17](https://ashtadhyayi.com/sutraani/2/2/17)
- **Disagreements on the bans:**
  - Quality nouns: the Kaumudī says the ban is not constant (arthagauravam, buddhimāndyam are good), and limits the indeclinable ban to kṛt forms (tadupari is good) — [S.-kaumudī 2.2.11](https://ashtadhyayi.com/sutraani/2/2/11). Vāmana also rules on patrapītimā-type compounds, treating them as slips — [Vāmana 5.2.18](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vAmana-kAvyAlaMkArasUtra.txt).
  - -tṛ and -aka: Kāśikā and Kaumudī assign 2.2.15 and 2.2.16 in opposite ways, with the same net ban — [Kāśikā 2.2.15](https://ashtadhyayi.com/sutraani/2/2/15), [S.-kaumudī 2.2.15](https://ashtadhyayi.com/sutraani/2/2/15). Bhāmaha tells poets never to use a genitive compounded with -tṛ or -aka, even citing authorities — [Bhāmaha 6.36-37](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_bhAmaha-kAvyAlaMkAra.txt). Kaiyaṭa, reported in the Kaumudī, justifies ghaṭanirmātṛ and tribhuvanavidhātṛ as relational genitives — [S.-kaumudī 2.2.15](https://ashtadhyayi.com/sutraani/2/2/15). Speijer observes that literature does use them — [Speijer §216-217](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**C. Karmadhāraya**
- Qualifier + qualified, mostly optional: nīlotpala; obligatory in names (kṛṣṇasarpa); never in rāmo jāmadagnyaḥ — [Kāśikā 2.1.57](https://ashtadhyayi.com/sutraani/2/1/57).
- Always first: pūrva-kāla words, eka, sarva, jarat, purāṇa, nava, kevala — [Kāśikā 2.1.49](https://ashtadhyayi.com/sutraani/2/1/49); sat, mahat, parama, uttama, utkṛṣṭa with what is praised — [Kāśikā 2.1.61](https://ashtadhyayi.com/sutraani/2/1/61).
- Comparison: standard + shared quality (śastrīśyāmā) — [Kāśikā 2.1.55](https://ashtadhyayi.com/sutraani/2/1/55); person + vyāghra-type word, only if the quality is not named (puruṣavyāghra) — [Kāśikā 2.1.56](https://ashtadhyayi.com/sutraani/2/1/56). Praise words after: vṛndāraka, nāga, kuñjara — [Aṣṭ. 2.1.62](https://ashtadhyayi.com/sutraani/2/1/62).
- Done and undone: kṛtākṛtam. The śākapārthiva type drops a middle word — [Kāśikā 2.1.60](https://ashtadhyayi.com/sutraani/2/1/60).
- mahat becomes mahā- when both words refer to the same thing (mahārāja), not in mahatputra "son of a great one" — [Kāśikā 6.3.46](https://ashtadhyayi.com/sutraani/6/3/46).
- A feminine first member takes its masculine form — [Kāśikā 6.3.42](https://ashtadhyayi.com/sutraani/6/3/42). ku becomes kad- before a vowel (kadaśva) and kā- before patha/akṣa or in the sense "slightly" (kāmadhura) — [Kāśikā 6.3.101](https://ashtadhyayi.com/sutraani/6/3/101), [6.3.104](https://ashtadhyayi.com/sutraani/6/3/104), [6.3.105](https://ashtadhyayi.com/sutraani/6/3/105).

**D. Dvigu (number first)**
- Allowed before a taddhita, before a further member, or for a group — [Aṣṭ. 2.1.51](https://ashtadhyayi.com/sutraani/2/1/51), [2.1.52](https://ashtadhyayi.com/sutraani/2/1/52). A group is singular and neuter (pañcagavam) — [Aṣṭ. 2.4.1](https://ashtadhyayi.com/sutraani/2/4/1), [2.4.17](https://ashtadhyayi.com/sutraani/2/4/17); -a finals are normally feminine -ī (pañcapūlī), except the pātra group (tribhuvanam, caturyugam) — [Kāśikā 2.4.17](https://ashtadhyayi.com/sutraani/2/4/17).

**E. Negative (nañ)**
- a- before consonants, an- before vowels: anaśva — [Aṣṭ. 2.2.6](https://ashtadhyayi.com/sutraani/2/2/6), [6.3.73](https://ashtadhyayi.com/sutraani/6/3/73), [Kāśikā 6.3.74](https://ashtadhyayi.com/sutraani/6/3/74). Fixed exceptions keep na-: nakṣatra, nakha, napuṃsaka — [Kāśikā 6.3.75](https://ashtadhyayi.com/sutraani/6/3/75). Final additions are blocked (arājan) — [Kāśikā 5.4.71](https://ashtadhyayi.com/sutraani/5/4/71), optional for path (apatha/apanthan) — [Aṣṭ. 5.4.72](https://ashtadhyayi.com/sutraani/5/4/72).

**F. Prefix and upapada compounds**
- ku, gati words and prefixes compound obligatorily: prācārya, atikhaṭva, niṣkauśāmbi — [Kāśikā 2.2.18](https://ashtadhyayi.com/sutraani/2/2/18).
- A noun governed by a kṛt suffix rule compounds obligatorily with the kṛt word: kumbhakāra — [Kāśikā 2.2.19](https://ashtadhyayi.com/sutraani/2/2/19), [Aṣṭ. 3.1.92](https://ashtadhyayi.com/sutraani/3/1/92). In these the second member need not exist alone.
- Before kha suffixes the first member is shortened and m added: kāliṃmanyā, dviṣaṃtapa — [Kāśikā 6.3.66](https://ashtadhyayi.com/sutraani/6/3/66), [6.3.67](https://ashtadhyayi.com/sutraani/6/3/67).

**G. Final-member changes in tatpuruṣa**

| Final | Becomes | Examples | Source |
|---|---|---|---|
| rājan, ahan, sakhi | -rāja, -aha, -sakha | mahārāja, paramāha, rājasakha | [Kāśikā 5.4.91](https://ashtadhyayi.com/sutraani/5/4/91) |
| ahan after sarva, part words, numbers, indeclinables | -ahna | sarvāhṇa, pūrvāhṇa; not in a group: dvyaha | [Kāśikā 5.4.88](https://ashtadhyayi.com/sutraani/5/4/88), [5.4.89](https://ashtadhyayi.com/sutraani/5/4/89) |
| ahan after eka, uttama, puṇya | -aha | ekāha, puṇyāham | [Kāśikā 5.4.90](https://ashtadhyayi.com/sutraani/5/4/90), [Kāśikā 2.4.18](https://ashtadhyayi.com/sutraani/2/4/18) |
| rātri after ahar, sarva, part, number, puṇya | -rātra (m.) | ahorātra, sarvarātra, dvirātra | [Kāśikā 5.4.87](https://ashtadhyayi.com/sutraani/5/4/87), [Aṣṭ. 2.4.29](https://ashtadhyayi.com/sutraani/2/4/29) |
| go | -gava | paramagava | [Kāśikā 5.4.92](https://ashtadhyayi.com/sutraani/5/4/92) |
| ṛc, pur, ap, dhur, pathin | add -a | ardharca, jalapatha, dvīpa | [Kāśikā 5.4.74](https://ashtadhyayi.com/sutraani/5/4/74) |
| path after a number or indeclinable | neuter | tripatham, supatham | [Kāśikā 2.4.18](https://ashtadhyayi.com/sutraani/2/4/18) |
| akṣi, not of a real eye | -akṣa | puṣkarākṣa, gavākṣa | [Kāśikā 5.4.76](https://ashtadhyayi.com/sutraani/5/4/76) |
| after su-, ati- of praise | no change | surājan (but paramarāja) | [Kāśikā 5.4.69](https://ashtadhyayi.com/sutraani/5/4/69) |

**H. Bahuvrīhi**
- Condition: two or more words describing something else, in any relation except nominative: prāptodaka (grāma), ūḍharatha, uddhṛtaudanā, citragu — [Kāśikā 2.2.24](https://ashtadhyayi.com/sutraani/2/2/24). Also numbers (dvitra, upadaśa), directions, saha (saputra) — [Kāśikā 2.2.25](https://ashtadhyayi.com/sutraani/2/2/25), [Aṣṭ. 2.2.26](https://ashtadhyayi.com/sutraani/2/2/26), [2.2.28](https://ashtadhyayi.com/sutraani/2/2/28).
- Order: locative or qualifier first — [Kāśikā 2.2.35](https://ashtadhyayi.com/sutraani/2/2/35); -ta first (kṛtakaṭa), except after class, time and pleasure words (māsajāta) and with weapons (daṇḍapāṇi) — [Kāśikā 2.2.36](https://ashtadhyayi.com/sutraani/2/2/36).
- First member: mahā- — [Kāśikā 6.3.46](https://ashtadhyayi.com/sutraani/6/3/46); feminine to masculine (darśanīyabhārya), except ordinals, the priya group, -ū stems, -k-penult (pācikābhārya) and names — [Kāśikā 6.3.34](https://ashtadhyayi.com/sutraani/6/3/34), [Aṣṭ. 6.3.37](https://ashtadhyayi.com/sutraani/6/3/37), [6.3.38](https://ashtadhyayi.com/sutraani/6/3/38). saha or sa — [Aṣṭ. 6.3.82](https://ashtadhyayi.com/sutraani/6/3/82).
- Last member:

| Final | Becomes | Examples | Source |
|---|---|---|---|
| akṣi, sakthi (body part) | -akṣa (f. -ī), -saktha | viśālākṣa | [Kāśikā 5.4.113](https://ashtadhyayi.com/sutraani/5/4/113) |
| prajā, medhā after a-/dus-/su- | -prajas, -medhas | sumedhas, durmedhas | [Kāśikā 5.4.122](https://ashtadhyayi.com/sutraani/5/4/122) |
| dharma after one word | -dharman | priyadharman | [Kāśikā 5.4.124](https://ashtadhyayi.com/sutraani/5/4/124) |
| gandha after ut-, pūti-, su-, surabhi- | -gandhi | sugandhi (natural smell) | [Kāśikā 5.4.135](https://ashtadhyayi.com/sutraani/5/4/135) |
| pāda after a comparison, number, su- | -pad | vyāghrapad, dvipad | [Kāśikā 5.4.138](https://ashtadhyayi.com/sutraani/5/4/138), [Aṣṭ. 5.4.140](https://ashtadhyayi.com/sutraani/5/4/140) |
| danta after number or su-, of age | -dat | dvidat | [Kāśikā 5.4.141](https://ashtadhyayi.com/sutraani/5/4/141) |
| hṛdaya | -hṛd | suhṛd "friend", durhṛd "enemy" | [Kāśikā 5.4.150](https://ashtadhyayi.com/sutraani/5/4/150) |
| uras group | + -ka | vyūḍhoraska | [Kāśikā 5.4.151](https://ashtadhyayi.com/sutraani/5/4/151) |
| -ī/-ū feminines, -ṛ stems | + -ka | bahukartṛka | [Kāśikā 5.4.153](https://ashtadhyayi.com/sutraani/5/4/153) |
| -in, in the feminine | + -ka | rule only | [Aṣṭ. 5.4.152](https://ashtadhyayi.com/sutraani/5/4/152) |
| anything else | optional -ka | bahumālaka or bahumāla type | [Aṣṭ. 5.4.154](https://ashtadhyayi.com/sutraani/5/4/154) |

- Number and gender follow the thing described — [Speijer §222](https://archive.org/details/SanskritSyntaxSpeijerOCR), [Satuluri 2015 p. 18](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).
- Semi-suffixes that end bahuvrīhis or tatpuruṣas: -ādi, -prabhṛti "and so on", -pūrva "with … before", -mātra "only", -prāya "mostly", -rūpa, -antara "another", -artha "for" — [Whitney §1302](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII), [Speijer §229](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**I. Dvandva**
- Only joint or collective "and" compounds; plain addition ("worship God and the teacher") does not, for lack of connection — [S.-kaumudī 2.2.29](https://ashtadhyayi.com/sutraani/2/2/29).
- Itaretara: dual or plural, gender of the last member — [Aṣṭ. 2.4.26](https://ashtadhyayi.com/sutraani/2/4/26). Samāhāra: neuter singular — [Aṣṭ. 2.4.17](https://ashtadhyayi.com/sutraani/2/4/17).
- Samāhāra is obligatory for body parts, instruments and players, army parts — [Aṣṭ. 2.4.2](https://ashtadhyayi.com/sutraani/2/4/2); non-living class nouns — [Aṣṭ. 2.4.6](https://ashtadhyayi.com/sutraani/2/4/6); small creatures and natural enemies — [Aṣṭ. 2.4.8](https://ashtadhyayi.com/sutraani/2/4/8), [2.4.9](https://ashtadhyayi.com/sutraani/2/4/9). Optional for trees, animals, grains, birds and similar — [Aṣṭ. 2.4.12](https://ashtadhyayi.com/sutraani/2/4/12). Barred when a number is stated — [Kāśikā 2.4.15](https://ashtadhyayi.com/sutraani/2/4/15).
- Order: i/u stems first — [Aṣṭ. 2.2.32](https://ashtadhyayi.com/sutraani/2/2/32); vowel-initial with -a final first — [Aṣṭ. 2.2.33](https://ashtadhyayi.com/sutraani/2/2/33); fewer syllables first — [Aṣṭ. 2.2.34](https://ashtadhyayi.com/sutraani/2/2/34); more honoured first (mātāpitarau), elder first, castes and seasons in order — [Kāśikā 2.2.34](https://ashtadhyayi.com/sutraani/2/2/34). With many members order is free (śaṅkhadundubhivīṇāḥ or vīṇāśaṅkhadundubhayaḥ) — [Kāśikā 2.2.34](https://ashtadhyayi.com/sutraani/2/2/34).
- ṛ-stems before another take ā: hotāpotārau, mātāpitarau — [Kāśikā 6.3.25](https://ashtadhyayi.com/sutraani/6/3/25). Collectives ending in c-group, d, ṣ, h add -a: vāktvacam, chattropānaham — [Kāśikā 5.4.106](https://ashtadhyayi.com/sutraani/5/4/106).
- One word standing for both: pitarau beside mātāpitarau — [Kāśikā 1.2.70](https://ashtadhyayi.com/sutraani/1/2/70).
- Whitney notes adjective dvandvas as rare — [Whitney §1257](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII). A class is not joined with one of its own members — [Speijer §206](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**J. Aluk (case ending kept)**
- Fixed sets: stokād- etc., ojasā/sahasā/ambhasā/tamasā, ātmane-/parasmai-pada, names like yudhiṣṭhira, abuse, kinship (pituḥputra), and variably before kṛt words (stamberama, karṇejapa) — [Aṣṭ. 6.3.1](https://ashtadhyayi.com/sutraani/6/3/1), [6.3.2](https://ashtadhyayi.com/sutraani/6/3/2), [6.3.3](https://ashtadhyayi.com/sutraani/6/3/3), [6.3.7](https://ashtadhyayi.com/sutraani/6/3/7), [6.3.8](https://ashtadhyayi.com/sutraani/6/3/8), [6.3.9](https://ashtadhyayi.com/sutraani/6/3/9), [6.3.21](https://ashtadhyayi.com/sutraani/6/3/21), [6.3.23](https://ashtadhyayi.com/sutraani/6/3/23), [Kāśikā 6.3.14](https://ashtadhyayi.com/sutraani/6/3/14). Treat as lexical.

**K. Gender of tatpuruṣa and dvandva**
- Last member's gender — [Aṣṭ. 2.4.26](https://ashtadhyayi.com/sutraani/2/4/26). Neuter for listed types such as -chāyā (mass shade) and -sabhā after a king word — [Aṣṭ. 2.4.22](https://ashtadhyayi.com/sutraani/2/4/22), [2.4.23](https://ashtadhyayi.com/sutraani/2/4/23). Forms in -rātra, -ahna, -aha are masculine — [Aṣṭ. 2.4.29](https://ashtadhyayi.com/sutraani/2/4/29).

**L. Implementation evidence**
- Satuluri implemented generation from about 400 compound sutras; most are pattern matching, about 90 need extra information (morphology, meaning, context) — [Satuluri 2015 p. 8](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf), [Satuluri 2015 p. 84](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).
- Steps used: paraphrase, samāsānta, stem status, order, case-drop, first-member change, last-member change, pada changes, sandhi, gender, number, accent, inflection — [Satuluri 2015 p. 14-19](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).
- Disagreement on where samāsānta enters: Patañjali and Nāgeśa attach it to the whole paraphrase, Dīkṣita to the last member (needed for dvipurī, dvidhurī). Satuluri follows Patañjali — [Satuluri 2015 p. 23-29](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).
- Limits: binary compounds only; gender, number and accent not built; tested on about 500 examples, final forms matching — [Satuluri 2015 p. 81-86](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf).

### Inferences
- Pipeline for a writer: check that the pair is licensed → check bans → stem first member → apply first-member table → last-member table → sandhi → gender/number → decline.
- Safe generation set: genitive tatpuruṣa outside the bans; instrumental + -ta; adjective karmadhāraya; mahā-; a-/an-; su-/dus-; bahuvrīhi with adjective or -ta + noun; two-member dvandva; yathā-, prati-, sa- adverbs; X-artham, X-ādi, X-rūpa.
- For banned genitives, output separate words. If a -tṛ/-aka compound is wanted, use an upapada compound (kumbhakāra pattern) instead.

### Gaps
- Examples marked "type" illustrate the rule but were not read in the cited passage.
- Accent (6.2) was left out. Kale's compound chapter was only partly readable.
- Tests of the recent neural compound analysers (DepNeCTI, 2023; a 2025 World Sanskrit Conference paper) were seen only as search snippets.

## 8. Compound or separate words? Length, style, asamartha

### Takeaway
- For clear prose: two members freely, three when one pair is a familiar unit, more only in technical or ornate style. If a reader could group it two ways, split it.
- Do not compound a word that has its own modifier outside the compound, unless the meaning stays obvious.

### Cited Findings

**When it is a free choice**
- Compounding is optional for most types, so "king's man" may be rājñaḥ puruṣaḥ or rājapuruṣaḥ — [Aṣṭ. 2.1.11](https://ashtadhyayi.com/sutraani/2/1/11). Speijer: the speaker is at liberty to be more "synthetical" or more "analytical" — [Speijer §230-231](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Compounds are extremely frequent: about every fifth word in a 400,000-word corpus — [Satuluri 2015 p. 6](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Pavan_PhD.pdf). Apte calls them "the very essence of Sanskrit" — [Apte §354](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte). Macdonell notes they replace whole analytic constructions — [Macdonell §185](https://archive.org/details/sanskritgrammarf014425mbp).

**Length by style**

| Style | Compounding | Source |
|---|---|---|
| Veda, Brāhmaṇa | rarely more than two members | [Whitney §1246](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII) |
| Vaidarbhī verse | none, or few and short; Rudraṭa (as quoted): at most one compounded word | [Sāhityadarpaṇa 9.2-3](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |
| Pāñcālī | five or six words compounded | [Sāhityadarpaṇa 9.4](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |
| Gauḍī | rich in compounds | [Sāhityadarpaṇa 9.3-4](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |
| prose, muktaka | no compounds | [Sāhityadarpaṇa 6.330-332](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |
| prose, cūrṇaka | short compounds | [Sāhityadarpaṇa 6.330-332](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |
| prose, utkalikāprāya | long compounds | [Sāhityadarpaṇa 6.330-332](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt) |

- For 9.4, the Vijñapriyā commentary takes "five or six words" differently, as referring to sounds — [Sāhityadarpaṇa 9.4](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt). The plain reading is given above.
- Vāmana: pure Vaidarbhī has no compounds; his quality "sweetness" is having words separate, directed against long compounds — [Vāmana 1.2.19](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vAmana-kAvyAlaMkArasUtra.txt), [Vāmana 3.1.21](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vAmana-kAvyAlaMkArasUtra.txt). Gauḍī is compound-heavy — [Vāmana 1.2.12](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vAmana-kAvyAlaMkArasUtra.txt).
- Daṇḍin: abundance of compounds (ojas) is "the life of prose" — [Kāvyādarśa 1.80](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_daNDin-kAvyAdarza-1-2.txt).
- Bhāmaha: those who want sweetness and clarity do not use many compounded words; some who want force compound many. A clear poem is one understood by everyone from the learned to women and children — [Bhāmaha 2.1-3](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_bhAmaha-kAvyAlaMkAra.txt).
- Later ornate prose reaches "a cumbrous and difficult aggregate" — [Whitney §1246](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII). Such compounds need "a good deal of training" to read — [Speijer §231](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**Advice for clarity**
- Apte: extend a noun phrase only while the sense does not become complicated or unintelligible; when it would, split the sentence into two or more. He names Bāṇa, Daṇḍin and Subandhu as excessive — [Apte §356](https://archive.org/details/the-students-guide-to-sanskrit-composition-1929-apte).
- Speijer: strings of metaphor compounds are tedious without good taste — [Speijer §220](https://archive.org/details/SanskritSyntaxSpeijerOCR). Avoid a bahuvrīhi that reads as a common karmadhāraya — [Speijer §224](https://archive.org/details/SanskritSyntaxSpeijerOCR).

**Asamartha (outside modifier) errors**
- Patañjali: a word that depends on something outside is not connected enough to compound (sāpekṣam asamartham). The main member may still have outside modifiers: rājapuruṣo darśanīyaḥ is good — [Mahābhāṣya on 2.1.1](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_pataJjali-vyAkaraNamahAbhASya.txt).
- Proposed rule: words with their own modifier do not compound, and a compounded word takes no modifier. So mahat kaṣṭaṃ śritaḥ, not *mahat kaṣṭaśritaḥ* — [Mahābhāṣya on 2.1.1](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_pataJjali-vyAkaraNamahAbhASya.txt).
- But devadattasya gurukulam, devadattasya guruputraḥ, devadattasya dāsabhāryā are good. Patañjali's final test is whether the compound conveys the same meaning as the phrase (gamaka); where it does, compound — [Mahābhāṣya on 2.1.1](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_pataJjali-vyAkaraNamahAbhASya.txt).
- Bālamanoramā: *ṛddhasya rājapuruṣaḥ* ("servant of a rich king") fails. Relationship words such as guru always need a complement, so they are excepted, citing Bhartṛhari — [Bālamanoramā 2.1.1](https://ashtadhyayi.com/sutraani/2/1/1).
- Negatives with the verb inside (asūryampaśyāni mukhāni, aśrāddhabhojī) are accepted — [Mahābhāṣya on 2.1.1](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_pataJjali-vyAkaraNamahAbhASya.txt).
- **Disagreement:** Whitney lists the loose construction as "by no means rare" in later texts (syandane dattadṛṣṭiḥ, jyotiṣāṃ madhyacārī) — [Whitney §1316](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVIII). Speijer calls it consistent with the spirit of the language — [Speijer §231](https://archive.org/details/SanskritSyntaxSpeijerOCR). Modern linguists treat it as a real feature of Sanskrit — [LINGUINDIC, Compounding](https://linguindic.com/data/browse/linguisticnotions/13/).

### Inferences
- **Decision rule for a writer:**
  1. Fixed term, name, or class → compound.
  2. Plain possessor or material, no modifiers on it → compound is fine.
  3. First word has its own adjective, number, demonstrative or relative → separate words. Exception: relationship words (guru, putra, pitṛ, bhāryā).
  4. The first word is new information, contrasted, or referred to again by a pronoun → separate words.
  5. Grammatical number or case of the first word matters and context does not give it → separate words.
  6. The compound could be read as both bahuvrīhi and karmadhāraya → separate words, or add -ka, or use yasya … saḥ.
  7. Longer than three stems → split, or use a relative clause.
- For "anyone can understand it" writing, target the cūrṇaka to muktaka range: average at most one compound per clause and two stems per compound (own proposal; the styles are from [Sāhityadarpaṇa 6.330-332](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_vizvanAthakavirAja-sAhityadarpaNa-comm.txt)).
- Checker: flag an outside genitive or adjective that could attach to a non-final member.

### Gaps
- No modern style guide with a numeric limit was found. The figures 2–3 are a judgement drawn from the traditional labels.
- Apte §354 refers to limits set by grammarians on length, but the OCR is too damaged to read.
- Rudraṭa's own text was not opened; it is quoted in the Sāhityadarpaṇa.

## 9. Indeclinables, and adverbs from adjectives

### Takeaway
- To make an adverb from an adjective, use the neuter accusative singular (mṛdu, satyam, śīghram). This works for every adjective and every bahuvrīhi.
- Everything else is a closed list plus the taddhita adverbs of section 6.

### Cited Findings

**Definition and classes**
- Indeclinables (avyaya) are: the svar group and particles — [Aṣṭ. 1.1.37](https://ashtadhyayi.com/sutraani/1/1/37); taddhita words that do not take all cases (tatas, tatra, tadā, sarvadā) — [Kāśikā 1.1.38](https://ashtadhyayi.com/sutraani/1/1/38); kṛt words in -m or a diphthong (-tum, -am) — [Aṣṭ. 1.1.39](https://ashtadhyayi.com/sutraani/1/1/39); -tvā, -tos, -kas — [Aṣṭ. 1.1.40](https://ashtadhyayi.com/sutraani/1/1/40); avyayībhāvas — [Aṣṭ. 1.1.41](https://ashtadhyayi.com/sutraani/1/1/41). Their case endings drop — [Aṣṭ. 2.4.82](https://ashtadhyayi.com/sutraani/2/4/82).
- Particles (nipāta) are the ca group, when not naming a thing, and the pra group — [Aṣṭ. 1.4.56](https://ashtadhyayi.com/sutraani/1/4/56), [1.4.57](https://ashtadhyayi.com/sutraani/1/4/57), [1.4.58](https://ashtadhyayi.com/sutraani/1/4/58). The pra group are upasargas with a verb, gati with cvi and similar — [Aṣṭ. 1.4.59](https://ashtadhyayi.com/sutraani/1/4/59), [1.4.60](https://ashtadhyayi.com/sutraani/1/4/60), [1.4.61](https://ashtadhyayi.com/sutraani/1/4/61); some govern a case as karmapravacanīya — [Aṣṭ. 1.4.83](https://ashtadhyayi.com/sutraani/1/4/83).

**Working list**

| Class | Items | Source |
|---|---|---|
| and / or | ca, vā (never first in a clause); tathā, api, tatas, kiṃ ca | [Whitney §1133](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| but, for, if | tu; hi; ced, yadi | [Whitney §1133](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI), [Whitney §1111](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| relative and correlative | yatra … tatra, yadā … tadā, yathā … tathā, yatas … tatas | [Whitney §1132](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| emphasis | eva, khalu, kila, nūnam, nanu, nāma | [Speijer §394-398](https://archive.org/details/SanskritSyntaxSpeijerOCR), [Whitney §1122](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| yes | bāḍham, atha kim | [Speijer §394-398](https://archive.org/details/SanskritSyntaxSpeijerOCR) |
| negation | na; mā for prohibition; prefix a-/an- | [Whitney §1121-1122](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| quality prefixes | su- "well", dus- "ill", sa- "with" | [Whitney §1121](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| quotation, comparison | iti, iva | [Whitney §1102](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| with instr. | saha, sākam, sārdham, samam; vinā (also acc., abl.) | [Whitney §1127-1129](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| with abl. | bahis, purā, ṛte, prāk, ūrdhvam, ā | [Whitney §1128](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| with acc. | prati, anu, abhitas, paritas, antareṇa, abhimukham | [Whitney §1129](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| with gen. | agre, madhye, kṛte, arthe, upari, adhas, samakṣam | [Whitney §1130](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |
| interjections | aho, hā, dhik, bhoḥ, are, ayi, ahaha, svasti, sādhu, diṣṭyā, kaṣṭam | [Whitney §1135](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI) |

- Classical Sanskrit has no true class of prepositions; the prefixes with noun-governing use are mainly prati, anu, ā — [Whitney §1123](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI), [Whitney §1125](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI). No conjunction class either: subordination is done by compounds, absolutives, iti and case forms of abstract nouns — [Whitney §1131](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI).

**Adverbs from adjectives and nouns**
- Neuter accusative singular of adjectives, "in unlimited numbers": satyam, ciram, nityam, prakāśam — [Whitney §1111](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI). Traditionally a kriyāviśeṣaṇa is neuter: mṛdu pacati, śobhanaṃ pacati — [Kāśikā 2.4.18](https://ashtadhyayi.com/sutraani/2/4/18). Bahuvrīhis do the same — [Speijer §240](https://archive.org/details/SanskritSyntaxSpeijerOCR).
- Instrumental: sukhena, prāyeṇa, viśeṣeṇa, aśeṣeṇa, sahasā, śanaiḥ, uccaiḥ, nīcaiḥ — [Whitney §1112](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI).
- Ablative and others: dūrāt, balāt, cirāt, cirāya, cirasya — [Whitney §1113-1116](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI).
- -vat for "like", with the noun understood in any case the context needs — [Speijer §241](https://archive.org/details/SanskritSyntaxSpeijerOCR), [Kāśikā 5.1.115](https://ashtadhyayi.com/sutraani/5/1/115).
- Comparative adverbs: neuter -taram, or -tarām on particles and verbs — [Whitney §1111](https://en.wikisource.org/wiki/Sanskrit_Grammar_%28Whitney%29/Chapter_XVI), [Kāśikā 5.4.11](https://ashtadhyayi.com/sutraani/5/4/11).

### Inferences
- "X-ly" → neuter accusative of X. "With X-ness" (manner) → instrumental of the noun (sukhena), or sa- + noun (sādaram). "X-wise, by X" → -śas or -tas.
- Place ca and vā after the first word they join; never clause-initial. eva directly follows the word it stresses.

### Gaps
- The full svar and ca gaṇa lists were not printed; they are in the gaṇapāṭha.
- Meanings and placement of individual particles belong to the syntax topic and were not researched in depth.
