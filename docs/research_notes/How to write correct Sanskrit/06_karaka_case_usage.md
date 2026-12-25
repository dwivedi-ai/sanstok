# Kāraka theory and case usage (vibhakti) in Sanskrit

Target: Classical Sanskrit. Vedic-only uses are marked **[Vedic]**. Sanskrit is in IAST; Kāśikā, Siddhāntakaumudī, Speijer, Apte and Kale print Devanagari, and the transliteration here is mine. Examples from Speijer, Apte and Kale were read from page images, not from the scans' damaged text layer. Every sūtra number was looked up in the local file `data/vidyut/prakriya/sutrapatha.tsv`.

**Source codes used in tables** (full link once here; in tables the code links through the reference list at the end of the file):

- K = Kāśikā, by sūtra — [Kāśikā data file](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- SK = Siddhāntakaumudī, by sūtra — [Kaumudī data file](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Pr = literary verse that ashtadhyayi.com lists under a sūtra — [prayoga data file](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt)
- Sp = Speijer, *Sanskrit Syntax* (1886), by § — [scan](https://archive.org/details/SanskritSyntax)
- Ap = Apte, *Student's Guide to Sanskrit Composition* (1925), by § — [scan](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- Ka = Kale, *Higher Sanskrit Grammar*, by § — [scan](https://archive.org/details/highersanskritgr00kaleuoft)
- Wh = Whitney, *Sanskrit Grammar*, ch. IV, by § — [Wikisource](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV)
- KulT = Saṃsādhanī dependency tagging guidelines, July 2019 — [PDF](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)

**Case letters:** N nominative, A accusative, I instrumental, D dative, Ab ablative, G genitive, L locative. In frames, `/` = alternatives, `°` = attested but not the rule (or not taught by Pāṇini), `ᵛ` = Vedic only.

## 1. What are the six kārakas, and which special rules reassign a role?

### Takeaway
A kāraka is a participant's role in the action, not a case. Six roles are defined in 1.4.23–55, and about two dozen extra rules override the ordinary role for particular verbs ("fear" takes a source, "like" takes a recipient). Decide the role first, applying the override for the verb; only then pick the case.

### Cited Findings

**The six roles**

| Role | Sūtra and definition | Case when not already expressed | Example | Source |
|---|---|---|---|---|
| apādāna (source) | 1.4.24: the fixed point when something moves away | Ab (2.3.28) | *grāmād āgacchati* "comes from the village" | [K 1.4.24][K] |
| sampradāna (recipient) | 1.4.32: the one the agent aims at with the object | D (2.3.13) | *upādhyāyāya gāṃ dadāti* "gives a cow to the teacher" | [K 1.4.32][K] |
| karaṇa (instrument) | 1.4.42: the most effective means | I (2.3.18) | *dātreṇa lunāti* "cuts with a sickle" | [K 1.4.42][K] |
| adhikaraṇa (location) | 1.4.45: the support | L (2.3.36) | *kaṭe āste* "sits on the mat" | [K 1.4.45][K] |
| karman (object) | 1.4.49: what the agent most wants to reach; 1.4.50: also what is reached in the same way though unwanted | A (2.3.2) | *kaṭaṃ karoti* "makes a mat"; *viṣaṃ bhakṣayati* "eats poison" | [K 1.4.49][K]; [K 1.4.50][K] |
| kartṛ (agent) | 1.4.54: the independent one | I (2.3.18) | *devadattena kṛtam* "done by Devadatta" | [K 1.4.54][K]; [K 2.3.18][K] |
| hetu-kartṛ (causer) | 1.4.55: the one who prompts the agent; also called hetu | as agent of the causative | *kaṭaṃ kārayati* "has a mat made" | [K 1.4.55][K]; [K 3.1.26][K] |

- A kāraka must contribute to the action. In *vṛkṣasya parṇaṃ patati* "the tree's leaf falls", the tree is only the leaf's owner, so it is not a kāraka and takes the genitive — [Kāśikā on 1.4.23](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- The role depends on how the speaker presents the event, not on physical fact. The pot is agent in *sthālī pacati* "the pot cooks" — [Kāśikā on 1.4.54](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). The Saṃsādhanī guidelines tag the same way: they annotate only what the morphemes express — [Saṃsādhanī guidelines, sthālī pacati](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)
- One item gets only one of these names. Where two could apply, the one that comes later in the book wins (1.4.1–2) — [Kāśikā on 1.4.1](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 1.4.2](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). The Kaumudī uses this for *puṣpāṇi spṛhayati*: a thing wanted intensely is *karman*, because 1.4.49 comes later than 1.4.36 — [Siddhāntakaumudī on 1.4.36](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Location has three types: contact (*kaṭe āste* "sits on the mat"), scope (*mokṣe icchāsti* "there is a desire for release"), pervasion (*sarvasminn ātmāsti* "the self is in everything") — [Siddhāntakaumudī on 2.3.36](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- The ablative rule needs "separation", which may be mental: vārttika on 1.4.24 adds verbs of disgust, stopping and neglect: *adharmāj jugupsate* "shrinks from wrong", *adharmād viramati* "desists from wrong", *dharmāt pramādyati* "neglects duty" — [Kāśikā on 1.4.24](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- A vārttika widens the recipient to anyone aimed at by the *action itself*: *yuddhāya saṃnahyate* "arms for battle", *patye śete* "lies down for her husband" — [Kāśikā on 1.4.32](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)

**Rules that reassign a role**

| Sūtra | Verbs | Participant | Role → case | Example | Limits | Source |
|---|---|---|---|---|---|---|
| 1.4.25 | fear, protect | cause of fear | source → Ab | *caurebhyo bibheti* "fears thieves"; *caurebhyo rakṣati* | place of fear stays L: *araṇye bibheti* "is afraid in the forest" | [K 1.4.25][K] |
| 1.4.26 | *parā-ji* | what is unbearable | source → Ab | *adhyayanāt parājayate* "cannot bear study" | "defeat" takes A: *śatrūn parājayate* | [K 1.4.26][K] |
| 1.4.27 | keep off | what one wants to guard | source → Ab | *yavebhyo gā vārayati* "keeps cows off the barley" | — | [K 1.4.27][K] |
| 1.4.28 | hide | the one avoided | source → Ab | *upādhyāyād antardhatte* "hides from the teacher" | — | [K 1.4.28][K] |
| 1.4.29 | regular instruction | the teacher | source → Ab | *upādhyāyād adhīte* "studies under the teacher" | casual hearing: G, *naṭasya gāthāṃ śṛṇoti* | [K 1.4.29][K] |
| 1.4.30 | *jan* "be born" | material source | source → Ab | *gomayād vṛściko jāyate* "a scorpion comes from dung" | mother: L (Ap §77) | [K 1.4.30][K] |
| 1.4.31 | *pra-bhū* "arise" | first source | source → Ab | *himavato gaṅgā prabhavati* "the Ganges rises from the Himālaya" | — | [K 1.4.31][K] |
| 1.4.33 | *ruc* and synonyms | the one pleased | recipient → D | *devadattāya rocate modakaḥ* "Devadatta likes the sweet" | thing liked = N | [K 1.4.33][K] |
| 1.4.34 | *ślāgh, hnu, sthā, śap* | person to be informed | recipient → D | *devadattāya ślāghate* "flatters Devadatta" | plain praise: A | [K 1.4.34][K]; [Ka §821][Ka] |
| 1.4.35 | *dhāraya* "owe" | creditor | recipient → D | *devadattāya śataṃ dhārayati* "owes Devadatta a hundred" | — | [K 1.4.35][K] |
| 1.4.36 | *spṛh* | thing longed for | recipient → D | *puṣpebhyaḥ spṛhayati* "longs for flowers" | intense desire: A | [SK 1.4.36][SK] |
| 1.4.37 | *krudh, druh, īrṣy, asūya* and synonyms | target of the anger | recipient → D | *haraye krudhyati* "is angry with Hari" | *bhāryām īrṣyati* "guards his wife jealously" (she is not the target) | [SK 1.4.37][SK] |
| 1.4.38 | *krudh, druh* with a prefix | target | object → A | *krūram abhikrudhyati* | — | [SK 1.4.38][SK] |
| 1.4.39 | *rādh, īkṣ* | person whose fate is asked about | recipient → D | *devadattāya rādhyati* | — | [K 1.4.39][K] |
| 1.4.40 | *prati-śru, ā-śru* "promise" | the earlier asker | recipient → D | *viprāya gāṃ pratiśṛṇoti* "promises the brahmin a cow" | — | [SK 1.4.40][SK] |
| 1.4.41 | *anu-gṝ, prati-gṝ* | reciter being answered | recipient → D | *hotre 'nugṛṇāti* | ritual language | [K 1.4.41][K] |
| 1.4.43 | *div* "play" | dice | instrument or object → I / A | *akṣair / akṣān dīvyati* "plays dice" | — | [K 1.4.43][K] |
| 1.4.44 | *pari-krī* "hire" | wage | instrument or recipient → I / D | *śatena / śatāya parikrītaḥ* "hired for a hundred" | — | [K 1.4.44][K] |
| 1.4.46 | *adhi-* + *śī, sthā, ās* | place | object → A | *grāmam adhiśete* "lies in the village" | without *adhi*: L | [K 1.4.46][K] |
| 1.4.47 | *abhi-ni-viś* | place | object → A | *sanmārgam abhiniviśate* "keeps to the good path" | L sometimes: *pāpe 'bhiniveśaḥ* | [K 1.4.47][K]; [Ka §802][Ka] |
| 1.4.48 | *upa-, anu-, adhi-, ā-* + *vas* | place | object → A | *grāmam upavasati* "dwells in the village" | *upa-vas* "fast": L, *vane upavasati* | [K 1.4.48][K]; [Ka §803][Ka] |
| 1.4.51 | two-object verbs (below) | the other participant | object → A | *gāṃ dogdhi payaḥ* "milks the cow" | — | [K 1.4.51][K] |
| 1.4.52 | causatives of motion, knowing, eating, speech-content, intransitives | original agent | object → A | *gamayati māṇavakaṃ grāmam* "sends the boy to the village" | see below | [K 1.4.52][K] |
| 1.4.53 | causatives of *hṛ, kṛ* | original agent | optional → A / I | *kārayati bhṛtyaṃ / bhṛtyena kaṭam* "has the servant make a mat" | — | [K 1.4.53][K]; [Ka §809][Ka] |

- Vārttika for *yaj*: the offering becomes instrument and the deity object: *paśunā rudraṃ yajate* "sacrifices a beast to Rudra" — [Kāśikā on 1.4.32](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)

**Verbs with two objects (1.4.51)**
- The Kāśikā's list has eight roots: *duh, yāc, rudh, pracch, bhikṣ, ci, brū, śās* — [Kāśikā on 1.4.51](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- The Kaumudī's list has sixteen: *duh, yāc, pac, daṇḍ, rudh, pracch, ci, brū, śās, ji, math, muṣ*, plus *nī, hṛ, kṛṣ, vah*. It covers synonyms too, because the name depends on meaning (*bhikṣ, bhāṣ, abhi-dhā, vac*) — [Siddhāntakaumudī on 1.4.51](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- With several of these roots the second accusative is only a schoolbook pattern. Apte calls it very rare with *ci, muṣ, pac, manth, rudh, ji, kṛṣ, hṛ, vah* — [Apte §39](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925). Speijer says *ci, rudh, muṣ, math* are scarcely met with, but attests *ji, duh, daṇḍ* — [Speijer §46](https://archive.org/details/SanskritSyntax)
- In the passive, the first twelve roots put the person or source in the nominative; *nī, hṛ, kṛṣ, vah* put the thing moved in the nominative: *gopālena gauḥ dugdhaṃ duhyate* "the cow is milked of milk", *tena ajā grāmaṃ nīyate* "the goat is taken to the village" — [Apte §41](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §807](https://archive.org/details/highersanskritgr00kaleuoft); [Saṃsādhanī guidelines, karma](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)
- Vārttika: with an intransitive root, a region, a time, an action used as a time measure, or a distance counts as object: *kurūn svapiti* "sleeps in the Kuru land", *māsam āste* "stays a month", *godoham āste* "stays as long as it takes to milk a cow", *krośam āste* — [Siddhāntakaumudī on 1.4.51](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Another double accusative is object + predicate, with verbs of naming, choosing, making, appointing, calling, knowing, considering: *tvām āmananti prakṛtim* "they hold you to be Prakṛti" — [Apte §29](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)

**Who does what in a causative (1.4.52–53)**
- Accusative for the original agent: motion (*gamayati*), knowing (*bodhayati māṇavakaṃ dharmam*), eating (*bhojayati māṇavakam odanam*), roots whose object is speech (*adhyāpayati māṇavakaṃ vedam*), and intransitives (*āsayati devadattam*) — [Kāśikā on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- Instrumental for all others: *pācayaty odanaṃ devadattena* "has rice cooked by Devadatta" — [Kāśikā on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- Exceptions that take the instrumental: *nī* and *vah* (but *vah* takes the accusative if the causer is a driver: *vāhayati rathaṃ vāhān sūtaḥ*), *ad* and *khād*, *bhakṣ* when no harm is done — [Kāśikā on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Siddhāntakaumudī on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Added to the accusative group: *jalp* and similar speech verbs, *dṛś* (*darśayati hariṃ bhaktān*). *smṛ* and *ghrā* take the instrumental, because "knowing" in the rule means knowing in general; *śabdāyaya* also takes the instrumental — [Siddhāntakaumudī on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- With *abhi-vad* and *dṛś* in the middle voice the accusative is optional — [Kāśikā on 1.4.53](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Apte §45](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- A second layer of causation always adds an instrumental: *gamayati devadattena yajñadattaṃ viṣṇumitraḥ* "Viṣṇumitra has Devadatta make Yajñadatta go" — [Kāśikā on 1.4.52](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- With two-object roots, the original agent of the first group (*yāc* etc.) is instrumental: *vāmanena baliṃ vasudhāṃ yācayati* "makes Vāmana ask Bali for the earth" — [Apte §49](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §811](https://archive.org/details/highersanskritgr00kaleuoft)
- **Disagreement.** Speijer rejects this rule as a description of usage. He says the accusative appears when the causer pushes someone into acting, and the instrumental when the causer simply gets something done through someone — [Speijer §49](https://archive.org/details/SanskritSyntax). He also finds dative and genitive of the person commoner than the accusative with *darśaya* "show" and *śrāvaya* "recite to" — [Speijer §51](https://archive.org/details/SanskritSyntax)

### Inferences
- The list of override rules is short enough to store as data: verb + prefix + sense → role. Sense matters for at least *parā-ji*, *upa-vas*, *īrṣy*, *smṛ*, *śru*, *man*, *pra-mad*, *sthā*, *śap*, so the key has to be a sense, not only a root.
- For writing new prose, the two-object pattern is safe with *yāc, bhikṣ, pracch, brū, śās, nī, duh, daṇḍ, ji*. With *pac, ci, rudh, math, muṣ* the ordinary source or place case is the better choice, given the rarity both Apte and Speijer report.

### Gaps
- Cardona's studies of kārakas were not opened; only citations to them were seen. The Mahābhāṣya was read only as quoted by the Kāśikā, Kaumudī, Kale and Speijer.

## 2. How do roles become cases? (anabhihite, 2.3.1; active, passive, impersonal)

### Takeaway
The verb ending already names one participant: the agent in the active, the object in the passive, nobody in the impersonal. The named participant takes the nominative, and every other participant takes the case of its role.

### Cited Findings

**The principle**
- 2.3.1 *anabhihite*: the case endings of 2.3.2 onwards apply only to a role not yet expressed. It can be expressed by a finite ending (*kriyate kaṭaḥ* "a mat is made"), a kṛt suffix (*kṛtaḥ kaṭaḥ*), a taddhita (*śatyaḥ* "bought for a hundred"), or a compound (*prāptodako grāmaḥ* "a village the water has reached") — [Kāśikā on 2.3.1](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- A particle can express it too: *viṣavṛkṣo 'pi saṃvardhya svayaṃ chettum asāmpratam* "even a poison tree one has raised oneself should not be cut down", nominative although it is the object of cutting — [Siddhāntakaumudī on 2.3.2](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt); the verse is [Kumārasambhava 2.55, listed under 2.3.2](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt)
- The nominative itself (2.3.46) adds only the word's meaning, gender, measure or number: *uccaiḥ, kṛṣṇaḥ, śrīḥ, jñānam; taṭaḥ taṭī taṭam; droṇo vrīhiḥ; ekaḥ dvau bahavaḥ* — [Siddhāntakaumudī on 2.3.46](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Finite endings express the agent or the object, and for objectless verbs the agent or the bare action (3.4.69) — [Kāśikā on 3.4.69](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). Kṛtya suffixes, *-ta* and *khal*-type suffixes express the object or the bare action (3.4.70) — [Kāśikā on 3.4.70](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). Other kṛt suffixes express the agent (3.4.67) — [Kāśikā on 3.4.67](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- *-ta* may also express the agent with verbs of motion and intransitives, and with *śliṣ, śī, sthā, ās, vas, jan, ruh, jṝ* (3.4.72) — [Kāśikā on 3.4.72](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)

**Worked examples**

| Pattern | Agent | Object | Example | Source |
|---|---|---|---|---|
| Active finite | N | A | *gacchati grāmaṃ devadattaḥ* "Devadatta goes to the village" | [K 3.4.69][K] |
| Passive finite | I | N | *gamyate grāmo devadattena* "the village is gone to by Devadatta" | [K 3.4.69][K] |
| Impersonal finite | I | (none) | *āsyate devadattena* "there is sitting by Devadatta" | [K 3.4.69][K]; [K 1.3.13][K] |
| Agent + instrument in passive | I | N (instrument also I) | *rāmeṇa bāṇena hato vālī* "Vālin was killed by Rāma with an arrow" | [SK 2.3.18][SK]; [Ka §812][Ka] |
| *-ta*, transitive | I | N | *kṛtaḥ kaṭo bhavatā* "the mat was made by you" | [K 3.4.70][K] |
| *-ta*, motion verb | N, or I | A, or N | *gato devadatto grāmam; gato devadattena grāmaḥ; gataṃ devadattena* | [K 3.4.72][K] |
| *-ta*, place of the action | G | — | *idam eṣām āsitam* "this is where they sat" | [K 3.4.76][K]; [K 2.3.68][K] |
| *-ta* with present sense | G | N | *rājñāṃ mataḥ* "approved by kings" | [K 2.3.67][K] |
| Gerundive, transitive | I / G | N | *kartavyaḥ kaṭo bhavatā*; *bhavataḥ kaṭaḥ kartavyaḥ* "you must make a mat" | [K 3.4.70][K]; [K 2.3.71][K] |
| Gerundive, intransitive | I | — | *āsitavyaṃ bhavatā* "you must sit" | [K 3.4.70][K] |
| *khal* type (*su-, duṣ-, īṣat-*) | I | N | *īṣatkaraḥ kaṭo bhavatā* "the mat is easy for you to make" | [K 3.4.70][K]; [K 2.3.69][K] |
| Action noun | G (I) | G | *āścaryo gavāṃ doho 'gopena* "it is a wonder: cows milked by a non-cowherd" | [SK 2.3.66][SK] |
| Object as agent | N (= object) | — | *pacyata odanaḥ svayam eva* "the rice is cooking by itself" | [K 3.1.67][K] |
| Two-object verb, passive | I | one N, other A | *gopālena gauḥ dugdhaṃ duhyate* | [KulT][KulT] |
| Causative, passive | causer I | original agent N | *rāmo grāmaṃ gamyate* "Rāma is made to go to the village"; *bhṛtyaḥ kaṭaṃ kāryate* | [Ap §47][Ap]; [Ka §810][Ka] |
| Causative of knowing, eating, reciting, passive | causer I | either object N | *māṇavako dharmaṃ bodhyate* or *māṇavakaṃ dharmo bodhyate* | [Ap §47][Ap]; [Ka §810][Ka] |

- Transitive verbs do not form the impersonal passive with finite endings — [Kāśikā on 3.4.69](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- The subject rule used by the Saṃsādhanī parser matches: agent = nominative if expressed, otherwise instrumental, and possibly genitive with a kṛdanta; object = nominative if expressed, otherwise accusative, or genitive with a kṛdanta — [Saṃsādhanī guidelines, kartā, karma](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)

**Kāraka case against word-governed case**
- Maxim: *upapadavibhakteḥ kārakavibhaktir balīyasī* "a case due to a role beats a case due to an adjacent word". So *devān namaskaroti* has the accusative of the object, although bare *namaḥ* takes the dative — [Siddhāntakaumudī on 2.3.16](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt); [Apte §27](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §829](https://archive.org/details/highersanskritgr00kaleuoft)
- What is left, any relation that is not a role, is *śeṣa* and takes the genitive (2.3.50): *rājñaḥ puruṣaḥ* "the king's man". Roles too take the genitive when presented as mere relation: *satāṃ gatam* "the way of the good", *bhaje śambhoś caraṇayoḥ* "I worship at Śambhu's feet" — [Siddhāntakaumudī on 2.3.50](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)

**A theoretical dispute**
- The Cāndra grammar has no counterpart of 2.3.1. Patañjali already discussed whether the rule is needed, since "words are not used for meanings already conveyed" (*uktārthānām aprayogaḥ*) — [J. Indian Philosophy 2024, abstract and notes read](https://link.springer.com/article/10.1007/s10781-024-09564-w)

### Inferences
- Order of decisions that follows from these rules: (1) fix the verb sense and list its participants; (2) assign roles, applying overrides; (3) choose active, passive or impersonal; (4) put the expressed participant in N; (5) give each other role its case; (6) apply cases demanded by adjacent words, unless the noun already has a role case; (7) everything left is G.
- Because the passive is only a different choice at step 3, the verb table in section 4 needs to store just the active frame. The passive frame is computed: A → N, N → I. Two-object and causative verbs need the extra choice of which accusative becomes N, given in the table above.

### Gaps
- No corpus count was made of active against passive or of instrumental against genitive agents.

## 3. What is each case used for?

### Takeaway
Each case has one core role plus a closed list of further uses. The tables below list every use found in Aṣṭādhyāyī 2.3, with the additions of the vārttikas, Speijer, Apte and Kale. When a use is optional or disputed, the row says so.

### Cited Findings

**Nominative (prathamā)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Bare word meaning, gender, measure, number | nothing more to express | *kṛṣṇaḥ; taṭaḥ, taṭī, taṭam; droṇo vrīhiḥ* "a droṇa of rice" | [SK 2.3.46][SK] |
| Participant expressed by the verb | see section 2 | *hariḥ sevyate* "Hari is worshipped" | [SK 2.3.2][SK] |
| Name or predicate quoted with *iti* | with verbs of calling and knowing | *tam agniṣṭoma ity ācakṣate* "they call it Agniṣṭoma" | [Wh §268][Wh] |
| Distance between two places | the measure of space | *vanād grāmo yojanam* "the village is a yojana from the forest" (or L *yojane*) | [SK 1.4.31][SK]; [Ka §839][Ka] |
| With *dhik* "fie" | less usual than A; the vocative also occurs | see *dhik* in section 5 | [Ap §33][Ap] |

**Vocative (saṃbodhana)**
- Address uses the nominative endings (2.3.47); the form is called *āmantrita* (2.3.48), its singular *saṃbuddhi* (2.3.49) — [Kāśikā on 2.3.47](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 2.3.48](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 2.3.49](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). It is not a kāraka; the Saṃsādhanī scheme gives it a separate label, *sambodhyaḥ* — [Saṃsādhanī guidelines, sambodhyaḥ](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)
- *hā* "alas" may stand with a vocative instead of its accusative — [Apte §34](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)

**Accusative (dvitīyā)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Object | not expressed by the verb | *kaṭaṃ karoti* | [K 2.3.2][K] |
| Goal of motion | real motion: A or D. The road itself, or motion in thought: A only | *grāmaṃ / grāmāya gacchati*; *panthānaṃ gacchati*; *manasā hariṃ vrajati* | [K 2.3.12][K]; [SK 2.3.12][SK] |
| State reached | motion verb + abstract noun = "become" | *viṣādam agacchat* "fell into dejection", *smṛtiṃ yātaḥ* "came to mind" | [Ap §30][Ap] |
| Place with prefixed *śī, sthā, ās, vas, abhi-ni-viś* | 1.4.46–48 | *parvatam adhyāste* "sits on the mountain" | [K 1.4.46][K] |
| Object of an intransitive made transitive by its prefix | *anu-, ati-, upa-, prati-, adhi-* etc. | *gām anugacchati* "follows the cow" | [Sp §43][Sp]; [Ap §30][Ap] |
| Object of an "intransitive" used with an object | weep for, laugh at, rejoice at, fight, rain on, roam | *śatruṃ yudhyate* "fights the enemy" | [Sp §42][Sp] |
| Second object | 1.4.51 list | *māṇavakaṃ panthānaṃ pṛcchati* "asks the boy the way" | [K 1.4.51][K] |
| Object predicate | make, name, choose, consider | *tvām āmananti prakṛtim* | [Ap §29][Ap] |
| Causee | 1.4.52–53 | *bodhayati māṇavakaṃ dharmam* | [K 1.4.52][K] |
| Extent of time or space | unbroken coverage | *māsam adhīte* "studies for a month"; *krośaṃ kuṭilā nadī* "the river winds for a krośa" | [K 2.3.5][K] |
| With karmapravacanīyas and certain words | section 5 | *vṛkṣaṃ prati vidyotate vidyut* "lightning flashes towards the tree" | [K 2.3.8][K]; [K 1.4.90][K] |
| Adverb of manner | neuter singular | *stokaṃ muñcati* "lets go a little" | [K 2.3.33][K] |
| Agent noun in *-tṛ* expressing habit | suffix *tṛn*, not *tṛc* | *kartā kaṭān* "a (habitual) maker of mats" | [K 2.3.69][K]; [Ap §118][Ap] |

**Instrumental (tṛtīyā)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Agent | passive, impersonal, *-ta*, gerundive | *devadattena kṛtam* | [K 2.3.18][K] |
| Instrument | — | *paraśunā chinatti* "cuts with an axe" | [K 2.3.18][K] |
| Accompaniment | secondary participant, with or without *saha, sākam, sārdham, samam* | *putreṇa sahāgataḥ pitā* "the father came with his son" | [SK 2.3.19][SK] |
| Bodily defect | the defective limb, when it characterises the person | *akṣṇā kāṇaḥ* "blind in one eye", *pādena khañjaḥ* "lame in the foot" | [K 2.3.20][K] |
| Distinguishing mark | "known by" | *jaṭābhis tāpasaḥ* "an ascetic, to judge by his matted hair" | [SK 2.3.21][SK] |
| Cause or motive | thing able to bring a result | *vidyayā yaśaḥ* "fame through learning"; *adhyayanena vasati* "lives there for study" | [K 2.3.23][K]; [SK 2.3.23][SK] |
| Cause that is a quality | I or Ab; feminine nouns normally I | *jāḍyena / jāḍyād baddhaḥ* "bound through stupidity"; *buddhyā muktaḥ* | [SK 2.3.25][SK] |
| Time within which something is *completed* | result reached | *māsenānuvāko 'dhītaḥ* "the section was learned in a month" | [K 2.3.6][K] |
| Nature, manner, class (*prakṛtyādi*) | set list, open-ended | *prakṛtyā cāruḥ* "beautiful by nature", *prāyeṇa yājñikaḥ*, *gotreṇa gārgyaḥ*, *sukhena yāti* "goes comfortably" | [SK 2.3.18][SK] |
| Price | — | *śatena krītaḥ* "bought for a hundred"; *kiyatā mūlyena* "at what price?" | [Ka §817][Ka]; [Ap §51][Ap] |
| Vehicle, bearing part of the body | — | *rathena saṃcarate* "travels by chariot"; *skandhenovāha śvānam* "carried the dog on his shoulder" | [Ka §817][Ka]; [Ap §51][Ap] |
| Way taken | — | *katamena mārgeṇa* "by which road?" | [Sp §71][Sp] |
| Oath | thing sworn by | *bharatena śape* "I swear by Bharata" | [Ka §817][Ka] |
| Respect in which one excels or resembles | — | *svareṇa rāmabhadram anuharati* "resembles Rāmabhadra in voice" | [Ka §817][Ka] |
| Cause of joy, wonder, shame | *tuṣ, prī, vi-smi, lajj* | *svalpakena tuṣyati* "is content with little" | [Ka §817][Ka]; [Ap §54][Ap] |
| "What use" and "enough" | *kim, kāryam, arthaḥ, prayojanam, alam, kṛtam* | *alaṃ śrameṇa* "enough of toil"; *ko guṇaḥ* | [SK 2.3.23][SK]; [Ka §818][Ka]; [Ap §59][Ap] |
| Fullness, lack, separation | *pūrṇa, yukta, hīna, rahita, vi-yuj* | *arthena hīnaḥ* "without money" | [Ka §818][Ka]; [Sp §62][Sp] |
| *tulya, sadṛśa, sama* | or G | *tulyo devadattena* "equal to Devadatta" | [K 2.3.72][K] |
| *sam-jñā* | or A | *pitrā saṃjānīte* | [K 2.3.22][K] |
| Star name as a date | or L | *mūlena / mūle* "under the star Mūla" | [SK 2.3.45][SK] |
| Illicit recipient | vārttika, with *dāṇ* | *dāsyā saṃyacchate* | [SK 2.3.23][SK] |

**Dative (caturthī)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Recipient | — | *viprāya gāṃ dadāti* | [SK 2.3.13][SK] |
| Recipients by special rule | 1.4.33–41 | section 1 | [K 1.4.33][K] |
| Goal of real motion | or A | *grāmāya gacchati* | [K 2.3.12][K] |
| Purpose or material use (*tādarthye*) | vārttika | *yūpāya dāru* "wood for a post", *kāvyaṃ yaśase* "poetry for fame" | [K 2.3.13][K]; [Ap §65][Ap] |
| Object of an unspoken infinitive | — | *phalebhyo yāti* = "goes to fetch fruit" | [SK 2.3.14][SK]; [Ap §65][Ap] |
| Action noun used like an infinitive | — | *yāgāya yāti* "goes to sacrifice" | [SK 2.3.15][SK] |
| Result with *kḷp, sam-pad, jan* | vārttika | *bhaktir jñānāya kalpate* "devotion leads to knowledge" | [SK 1.4.44][SK]; [K 2.3.13][K] |
| Thing foretold by an omen | vārttika | *vātāya kapilā vidyut* "tawny lightning means wind" | [SK 1.4.44][SK]; [K 2.3.13][K] |
| *hita* "good for" | vārttika | *brāhmaṇāya hitam* | [SK 1.4.44][SK]; [K 2.3.13][K] |
| *namaḥ, svasti, svāhā, svadhā, alam* (= a match for), *vaṣaṭ* | — | *haraye namaḥ*, *svasti prajābhyaḥ*, *agnaye svāhā*, *alaṃ mallo mallāya* | [K 2.3.16][K]; [SK 2.3.16][SK] |
| Contemptuous comparison with *man* (class 4) | not animate, by the sūtra; A also possible | *na tvā tṛṇāya manye* "I don't think you worth a straw" | [K 2.3.17][K] |
| Blessing words *āyuṣya, madra, bhadra, kuśala, sukha, artha, hita* | or G | *kuśalaṃ devadattāya / devadattasya bhūyāt* | [K 2.3.73][K] |
| Verbs of telling and sending | *kath, khyā, śaṃs, cakṣ, ni-vid* caus., *pra-hi, vi-sṛj* | *ārye kathayāmi te bhūtārtham* | [Ap §68][Ap]; [Ka §830][Ka] |
| "Welcome, well-being" | — | *svāgataṃ devyai* "welcome to the queen" | [Ap §67][Ap] |

**Ablative (pañcamī)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Source, separation | — | *parvatād avarohati* "comes down from the mountain"; *dhāvato 'śvāt patati* "falls from a running horse" | [K 1.4.24][K]; [SK 2.3.28][SK] |
| Special sources | fear, protection, aversion, hiding, learning, origin | section 1 | [K 1.4.25][K] |
| Suppressed gerund | "having gone onto / looked at …" | *prāsādāt prekṣate* "looks from the palace"; *śvaśurāj jihreti* "is shy (on seeing) her father-in-law" | [SK 1.4.31][SK]; [Ka §838][Ka] |
| "From where?" question and answer | — | *kuto bhavān? pāṭaliputrāt* | [K 2.3.28][K]; [Ka §839][Ka] |
| Starting point of a measured distance or time | measure in N or L (space), L (time) | *vanād grāmo yojanaṃ yojane vā*; *kārttikyā āgrahāyaṇī māse* | [SK 1.4.31][SK]; [Ka §839][Ka] |
| Comparison | the two are separate groups | *māthurāḥ pāṭaliputrakebhya āḍhyatarāḥ* "the people of Mathurā are richer than those of Pāṭaliputra" | [K 2.3.42][K] |
| Comparison without a comparative | *ati-ric, vi-śiṣ*, *anūna* | *satyam evātiricyate* | [Ka §843][Ka]; [Ap §74][Ap] |
| Cause that is a quality; reason in argument | normally not feminine, but *nāsti ghaṭo 'nupalabdheḥ* "there is no pot, since none is perceived" (Ap §73 Obs.) | *jāḍyād baddhaḥ*; *dhūmād agnimān* "it has fire, because there is smoke" | [SK 2.3.25][SK] |
| Debt as cause | not when the debt is agent | *śatād baddhaḥ* "bound for a hundred" | [SK 2.3.24][SK] |
| Interval between two acts | or L | *adya bhuktvā dvyahe / dvyahād bhoktā* "having eaten today he will eat in two days" | [SK 2.3.7][SK] |
| *stoka, alpa, kṛcchra, katipaya* as means | not concrete; or I | *stokān / stokena muktaḥ* "released with little trouble" | [K 2.3.33][K] |
| *dūra, antika* and synonyms: thing measured from | or G | *dūraṃ grāmāt / grāmasya* | [K 2.3.34][K] |
| *dūra, antika* themselves as adverbs | A, Ab, I or L | *dūraṃ, dūrāt, dūreṇa, dūre grāmasya* | [K 2.3.35][K]; [K 2.3.36][K] |
| With *anya, ārāt, itara, ṛte*, direction words, *apa, pari, ā, prati* | section 5 | *ṛte devadattāt* "without Devadatta" | [K 2.3.29][K]; [K 2.3.10][K] |

**Genitive (ṣaṣṭhī)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Relation that is not a role | — | *rājñaḥ puruṣaḥ* | [SK 2.3.50][SK] |
| Agent and object of a kṛt noun | if both are present, G goes to the object | *kṛṣṇasya kṛtiḥ* "Kṛṣṇa's work"; *jagataḥ kartā* "maker of the world" | [SK 2.3.65][SK]; [SK 2.3.66][SK] |
| Both in G, or agent in I | vārttikas: always both G allowed with feminine nouns in *-ikā, -ā*; optional with other feminine nouns, and for some grammarians with all nouns | *śabdānām anuśāsanam ācāryeṇa / ācāryasya* "the teacher's instruction about words" | [SK 2.3.66][SK] |
| **Not** with *śatṛ/śānac*, desiderative *-u*, *-uka*, indeclinables (gerund, infinitive), *-ta/-tavat*, *khal* type, *tṛn* | object stays A, agent I | *kaṭaṃ kurvan*, *hariṃ didṛkṣuḥ*, *jagat sṛṣṭvā*, *viṣṇunā hatā daityāḥ* | [SK 2.3.69][SK] |
| **Not** with *-aka* of future sense, *-in* of future or debt | — | *kaṭaṃ kārako vrajati* "goes to make a mat"; *śataṃ dāyī* "owing a hundred" | [K 2.3.70][K] |
| Agent of a gerundive | or I | *bhavataḥ / bhavatā kaṭaḥ kartavyaḥ* | [K 2.3.71][K] |
| Agent of *-ta* with present sense | "think, know, honour" roots | *rājñāṃ mataḥ, buddhaḥ, pūjitaḥ* | [K 2.3.67][K] |
| Agent of *-ta* as abstract noun | neuter | *chātrasya hasitam* "the student's laughing" | [K 2.3.67][K] |
| Agent of *-ta* naming the place | — | *idam eṣām āsitam* | [K 2.3.68][K] |
| Object of *smṛ, day, īś* | as mere relation | *mātuḥ smarati* | [K 2.3.52][K] |
| Object of *jñā* (not "know"), *upa-s-kṛ, nāth* (wish), disease verbs, killing verbs | — | *caurasya rujati rogaḥ* "disease afflicts the thief" | [K 2.3.51][K]; [K 2.3.53][K]; [K 2.3.54][K]; [K 2.3.55][K]; [K 2.3.56][K] |
| Stake of *vy-ava-hṛ, paṇ, div* | optional if *div* has a prefix | *śatasya dīvyati* "stakes a hundred" | [K 2.3.57][K]; [K 2.3.58][K]; [K 2.3.59][K] |
| Selection from a group | or L | *nṛṇāṃ / nṛṣu brāhmaṇaḥ śreṣṭhaḥ* "the brahmin is best among men" | [SK 2.3.41][SK] |
| Time, with words meaning "so many times" | — | *pañcakṛtvo 'hno bhuṅkte* "eats five times a day" | [K 2.3.64][K] |
| *hetu* expressed | cause noun and *hetu* both G | *annasya hetor vasati* "stays for the sake of food" | [K 2.3.26][K] |
| Direction words in *-tas* and similar (*puraḥ, upari, dakṣiṇataḥ*) | — | *grāmasya upari* | [K 2.3.30][K] |
| *svāmin, īśvara, adhipati, dāyāda, sākṣin, pratibhū, prasūta* | or L | *gavāṃ / goṣu svāmī* "owner of cows" | [K 2.3.39][K] |
| *āyukta, kuśala* in sense of devotion | or L | *kuśalaḥ kaṭakaraṇasya / kaṭakaraṇe* | [K 2.3.40][K] |
| Possession ("have") | with *as, bhū* or none | *kati bhavataḥ putrāḥ* "how many sons have you?" | [Sp §130][Sp] |
| Genitive absolute | disregard | section 7 | [K 2.3.38][K] |
| "After such a time", "since" | with a participle | *adya daśamo māsas tātasyoparatasya* "it is the tenth month since father died" | [Ap §105][Ap]; [Sp §128][Sp] |
| Two genitives with *viśeṣa, antara* | "difference between" | *etāvān evāyuṣmataḥ śatakratoś ca viśeṣaḥ* "this is the only difference between you and Indra" | [Ap §106][Ap] |

**Locative (saptamī)**

| Use | Condition | Example | Source |
|---|---|---|---|
| Place, scope, pervasion | — | *sthālyāṃ pacati* "cooks in a pot" | [K 2.3.36][K] |
| Time when | point or period in which it happens | *rātrau śete* "sleeps at night"; *dvādaśe varṣe* "in the twelfth year" | [K 2.3.64][K]; [Wh §302][Wh] |
| Absolute | one action marks another | *goṣu duhyamānāsu gataḥ* "he left while the cows were being milked" | [K 2.3.37][K] |
| Object of *-in* participial adjectives | vārttika | *adhītī vyākaraṇe* "well read in grammar" | [K 2.3.36][K] |
| *sādhu, asādhu; nipuṇa* | good or bad *towards*; not with *prati* | *mātari sādhuḥ* "good to his mother" | [K 2.3.36][K]; [K 2.3.43][K] |
| Prize that is part of the victim | vārttika | *carmaṇi dvīpinaṃ hanti* "kills the leopard for its skin" | [K 2.3.36][K] |
| Selection from a group | or G | *goṣu kṛṣṇā bahukṣīrā* "among cows the black one gives most milk" | [SK 2.3.41][SK] |
| *prasita, utsuka* | or I | *nidrāyāṃ / nidrayā utsukaḥ* "eager for sleep" | [Ap §100][Ap]; [K 2.3.44][K] |
| Excess and lordship with *upa, adhi* | karmapravacanīya | *adhi brahmadatte pañcālāḥ* "the Pañcālas are under Brahmadatta" | [K 2.3.9][K] |
| Love, trust, respect, behaviour towards | *snih, anu-rañj, ram, vi-śvas, vṛt, vy-ava-hṛ*, *ādara* | *pitā putre snihyati* "a father loves his son" | [Ka §874][Ka]; [Ap §93][Ap]; [Ap §94][Ap] |
| Appoint, entrust, impart | *ni-yuj, vi-tṝ, ni-as, ā-ropaya* | *vitarati guruḥ prājñe vidyām* | [Ap §96][Ap]; [Ap §97][Ap] |
| Throw at, strike at, seize by | *kṣip, muc, as, pra-hṛ, grah* | *keśeṣu gṛhītvā* "seizing by the hair" | [Ap §97][Ap]; [Ap §98][Ap] |
| Goal of putting, falling, entering | *kṣip, pat, nyas, nidhā, pra-viś* | *papāta bhūmau* "fell to the ground" | [Sp §134][Sp] |
| Nearness (*sāmīpye saptamī*) | "at, by" without contact | *tava dvāri* "at your door" | [Sp §133][Sp] |
| Effect, with a word for "cause" | — | *vṛddhau kṣaye kāraṇam* "cause of growth and decay" | [Ap §95][Ap] |
| "In the sense of" (dictionaries) | — | meaning in L | [Ap §91][Ap] |
| Host or teacher one lives with | — | *gurau vasati* | [Sp §137][Sp]; [Wh §302][Wh] |

**Vedic-only case rules in 2.3**
- 2.3.3: object of *hu* in I or A: *yavāgvā / yavāgūm agnihotraṃ juhoti* **[Vedic]** — [Kāśikā on 2.3.3](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- 2.3.60: stake of *div* in A in Brāhmaṇa prose; 2.3.61: G for the oblation with *preṣya, brūhi*; 2.3.62: G for D in many places; 2.3.63: G for the instrument of *yaj* **[Vedic]** — [Kāśikā on 2.3.60](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 2.3.61](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 2.3.62](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Kāśikā on 2.3.63](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)

### Inferences
- The instrumental of time (2.3.6) and the accusative of time (2.3.5) divide English "for a month" from "in a month (and finished)". This is the one case choice that depends on whether the result was reached.
- Uses joined by "or" in the tables are free variants by rule, but not equally common; section 9 lists the ones where literature has a clear preference.

### Gaps
- None of the sources gives counts, so "or" in the tables says nothing about how often each variant occurs.

## 4. Which case does each verb take? (government table)

### Takeaway
The table gives 253 entries over 175 roots (all but two identified in the local dhātupāṭha), each with its case frame. Verbs whose frame differs from English are concentrated in a few groups: liking, anger, fear, remembering, helping, trusting, joining and separating. A prefix often changes the frame, usually from locative to accusative (*adhi-śī*) or from dative to accusative (*abhi-krudh*).

### Cited Findings

How to read a row:
- **Root** is the entry in the local dhātupāṭha file `data/vidyut/prakriya/dhatupatha.tsv`, written gaṇa.number (`01.1137` = class 1). `—` = not found there.
- **Frame** is for the active voice. The subject is always N and is not listed. `A / D` = either; `°` = attested but not the rule; `ᵛ` = Vedic only.
- Examples in brackets such as "(listed …)" mean that the source states the construction without a sentence that was recorded.
- The source column gives the place that supports the frame. A row with both a sūtra code and a Speijer or Apte code means rule and usage were both read.

**Motion and position**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *gam* | 01.1137 | *gacchati* | go | goal: A / D (real motion only); road: A; start: Ab; goal also L° | *grāmaṃ gacchati / grāmāya gacchati* "goes to the village"; *panthānaṃ gacchati* (road: A only) | anu-gam "follow" A; ā-gam "come" start Ab; sam-gam "meet, fit" I | [K 2.3.12][K]; [Ap §71][Ap]; [Sp §134][Sp] |
| *ā-gam* | 01.1137 | *āgacchati* | come | start: Ab; goal: A | *grāmād āgacchati* "comes from the village" | caus. āgamayati "learn from": teacher Ab | [K 1.4.24][K]; [K 1.4.29][K] |
| *anu-gam* | 01.1137 | *anugacchati* | follow, go after | object: A (passive possible) | *gām anugacchati* "follows the cow"; *anena gaur anugamyate* (passive) | prefix makes an intransitive transitive | [Sp §43][Sp] |
| *sam-gam* | 01.1137 | *saṃgacchate* | meet, join with | partner: I | *ratnaṃ ratnena saṃgacchate* "jewel joins jewel" | — | [Sp §60][Sp] |
| *vraj* | 01.0286 | *vrajati* | go | goal: A / D; purpose: D of action noun | *pākāya vrajati* "goes to cook"; *manasā hariṃ vrajati* (mental: A only) | — | [K 2.3.15][K]; [SK 2.3.12][SK] |
| *yā* | 02.0044 | *yāti* | go; with abstract noun "become" | goal: A / D; purpose: D; state reached: A | *phalebhyo yāti* "goes for fruit"; *nidrāṃ yayau* "fell asleep" | — | [Ka §828][Ka]; [Ka §800][Ka] |
| *i* | 02.0040 | *eti* | go | goal: A; manner of road: I | *manasā kṛṣṇam eti* "goes to Kṛṣṇa in thought"; *samenaiti* "goes evenly" | adhi-i "study" and "remember": see those rows; nir-i/gā "go out" Ab | [Ka §800][Ka]; [SK 2.3.18][SK] |
| *nir-gā* | 01.1101 | *(aor. niragāt)* | go out | start: Ab | *niragān nagaryāḥ* "went out of the city" | — | [Sp §94][Sp] |
| *pra-sthā* | 01.1077 | *pratiṣṭhate* | set out | goal: A + prati / L; purpose: D | *gṛhaṃ prati pratasthe* "set out homeward"; *nagare prasthitaḥ; samidāharaṇāya prasthitā vayam* | — | [Sp §179][Sp]; [Sp §134][Sp]; [Ap §65][Ap] |
| *pat* | 01.0979 | *patati* | fall | start: Ab; landing place: L | *dhāvato 'śvāt patati* "falls from a running horse"; *papāta bhūmau* "fell on the ground" | pra-ṇi-pat "bow to" A / D; abhi-pat A | [Ka §833][Ka]; [Sp §134][Sp] |
| *ava-ruh* | 01.0995 | *avarohati* | descend | start: Ab | *parvatād avarohati* "descends from the mountain" | — | [K 1.4.24][K] |
| *ā-ruh* | 01.0995 | *ārohati* | climb, mount | object: A / L | *acalatuṅgaśikharam āruroha* "climbed the peak"; *tarau ārūḍhā* (L) | caus. ā-ropaya "entrust": thing A + person L | [Ap §30][Ap]; [Sp §134][Sp] |
| *ava-tṝ* | 01.1124 | *avatarati* | go down | start: Ab; goal: A | *āndolikāyā avatīrya* "having got down from the swing"; *yamunākaccham avatīrṇaḥ* | vi-tṝ "impart": see row | [Sp §94][Sp]; [Ap §30][Ap] |
| *pra-viś* | 06.0160 | *praviśati* | enter | place: A / L | *gehaṃ praviśati; vahnau praviśāmi* "I shall enter the fire" | — | [SK 1.4.49][SK]; [Sp §134][Sp] |
| *upa-viś* | 06.0160 | *upaviśati* | sit down | seat: L | *āsane 'sminn upaviśa* "sit on this seat" | — | [Ka §802][Ka] |
| *abhi-ni-viś* | 06.0160 | *abhiniviśate* | be intent on, resort to | place/object: A (L rare) | *grāmam abhiniviśate; sanmārgam abhiniviśate; pāpe 'bhiniviśate* (rare) | needs both prefixes abhi+ni | [K 1.4.47][K]; [Ka §802][Ka] |
| *vi-car* | 01.0640 | *vicarati* | roam over | region: A | *vicacāra dāvam* "roamed the forest" | car + bhaikṣam A "live by begging" | [Ap §30][Ap]; [Sp §42][Sp] |
| *aṭ* | 01.0332 | *aṭati* | wander | region: A | *mahīm aṭan* "wandering over the earth" | — | [Ap §30][Ap]; [Sp §42][Sp] |
| *bhram* | 01.0985 | *bhramati* | roam | region walked over: A | (listed with aṭ as transitive when "walk over") | pari-bhram with samantāt + G | [Sp §42][Sp]; [Sp §186][Sp] |
| *anu-dhāv* | 01.0685 | *anudhāvati* | run after, follow | object: A | *ṛṣīṇāṃ vācam artho 'nudhāvati* "meaning follows the words of seers" | simple dhāv: mṛgayāṃ dhāvati "goes hunting" A | [Ap §30][Ap]; [Sp §42][Sp] |
| *bhraṃś* | 04.0138 | *bhraśyati / bhraṃśate* | fall from, lose | source: Ab | *sadācārād bhraṃśate* "falls from good conduct" | — | [Ka §833][Ka]; [Sp §62][Sp] |
| *cal* | 01.0924 | *calati* | waver from | source: Ab | *niścayān na cacāla* "did not swerve from his resolve" | — | [Sp §95][Sp] |
| *ati-kram* | 01.0545 | *atikrāmati* | transgress | object: A | (listed as transitive through its prefix) | upa-kram "begin": purpose D | [Sp §43][Sp] |
| *praty-ud-gam* | 01.1137 | *pratyudgacchati* | go to meet | object: A | (listed as transitive through its prefixes) | — | [Sp §43][Sp] |
| *ni-vṛt* | 01.0862 | *nivartate* | turn back, abstain | source: Ab | *nivarteta sarvamāṃsasya bhakṣaṇāt* "should abstain from eating any meat" | caus. nivartaya + A + Ab | [Ka §833][Ka]; [Sp §94][Sp] |
| *anu-vṛt* | 01.0862 | *anuvartate* | follow, comply with | object: A | *prabhucittam eva hi jano 'nuvartate* "people follow their lord's mind" | — | [Ap §30][Ap] |
| *sthā* | 01.1077 | *tiṣṭhati* | stand; abide by | place / rule obeyed: L | *na me śāsane tiṣṭhasi* "you do not obey my order" | adhi-sthā A; ātm. tiṣṭhate "declare oneself to" D, "take as arbiter" L | [Sp §138][Sp]; [K 1.3.23][K] |
| *sthā (ātm.)* | 01.1077 | *tiṣṭhate* | reveal one's feeling to | person: D; arbiter: L | *gopī kṛṣṇāya tiṣṭhate; tvayi tiṣṭhate* "leaves it to you to decide" | — | [SK 1.4.34][SK]; [K 1.3.23][K] |
| *adhi-sthā* | 01.1077 | *adhitiṣṭhati* | stand on, occupy | place: A | *grāmam adhitiṣṭhati; pātālam adhitiṣṭhati* (Ragh. 1.80) | adhi changes L to A | [K 1.4.46][K]; [Raghuvaṃśa 1.80][Pr] |
| *ās* | 02.0011 | *āste* | sit, stay | place: L; time/distance filled: A | *kaṭe āste* "sits on the mat"; *māsam āste* "stays a month" | adhi-ās A; upa-ās A | [K 1.4.45][K]; [SK 1.4.51][SK] |
| *adhi-ās* | 02.0011 | *adhyāste* | sit on, inhabit | place: A | *parvatam adhyāste; parṇaśālām adhyāsya* (Ragh. 1.95) | — | [K 1.4.46][K]; [Raghuvaṃśa 1.95][Pr] |
| *śī* | 02.0026 | *śete* | lie | place: L; person for whom: D | *patye śete* "lies down for her husband" | adhi-śī A | [K 1.4.32][K] |
| *adhi-śī* | 02.0026 | *adhiśete* | lie on | place: A | *grāmam adhiśete; śilāpaṭṭam adhiśayānā* "lying on a stone slab" | — | [K 1.4.46][K]; [Ka §801][Ka] |
| *svap* | 02.0063 | *svapiti* | sleep | place: L; region/time filled: A | *kurūn svapiti* "sleeps in the Kuru country"; *svapiti girigarbhe* | — | [SK 1.4.51][SK]; [Ka §864][Ka] |
| *vas* | 01.1160 | *vasati* | dwell | place, host: L; aim: I / D / G+hetoḥ; time: A | *gurau vasati* "lives with his teacher"; *adhyayanena vasati* "lives there to study"; *annasya hetor vasati* | upa-, anu-, adhi-, ā-vas A | [Sp §137][Sp]; [SK 2.3.23][SK]; [K 2.3.26][K] |
| *upa-/anu-/adhi-/ā-vas* | 01.1160 | *upavasati …* | dwell in | place: A | *grāmam upavasati senā* "the army is quartered in the village" | upa-vas "fast": place L (vane upavasati) | [K 1.4.48][K]; [Ka §803][Ka] |
| *ni-majj* | 06.0151 | *nimajjati* | sink into | place: L | *nimajjatīndoḥ kiraṇeṣv ivāṅkaḥ* "sinks like the spot in the moon's beams" | — | [Sp §134][Sp] |

**Being, becoming, arising**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *as / bhū* | 02.0060 | *asti / bhavati* | be; with G = "have" | predicate: N; possessor: G; thing conduced to: D | *kati bhavataḥ putrāḥ* "how many sons have you?"; *kāvyaṃ yaśase* "poetry is for fame" | pra-bhū, anu-bhū, sam-bhāvaya: see rows | [Sp §130][Sp]; [Ka §827][Ka] |
| *pra-bhū (arise)* | 01.0001 | *prabhavati* | originate | source: Ab | *himavato gaṅgā prabhavati* "the Ganges rises from the Himālaya" | — | [K 1.4.31][K] |
| *pra-bhū (master)* | 01.0001 | *prabhavati* | have power over | object: G | *prabhavati nijasya kanyakājanasya mahārājaḥ* "the king has power over his daughter" | "be able": infinitive | [Ap §113][Ap]; [Ka §850][Ka] |
| *pra-bhū (suffice)* | 01.0001 | *prabhavati* | be a match for, suffice | opponent/thing: D | *prabhavati mallo mallāya* "one wrestler is a match for another" | — | [Ap §67][Ap]; [Sp §85][Sp] |
| *anu-bhū* | 01.0001 | *anubhavati* | experience, enjoy | object: A | (listed as transitive through its prefix) | — | [Sp §43][Sp] |
| *jan* | 04.0044 | *jāyate* | be born | origin, cause: Ab; mother: L; result: D | *gomayād vṛściko jāyate* "the scorpion is born from dung"; *mātari/paradāreṣu jāyete L; mūtrāya jāyate yavāgūḥ* | — | [K 1.4.30][K]; [Ap §77][Ap]; [Ka §827][Ka] |
| *ut-pad* | 04.0065 | *utpadyate* | arise, be born | mother: L | *sā tasyām udapādi* "she was born of her" | — | [Sp §136][Sp]; [Ap §77][Ap] |
| *sam-pad* | 04.0065 | *saṃpadyate* | turn into, lead to | result: D | *bhaktir jñānāya saṃpadyate* "devotion leads to knowledge" | — | [Ka §827][Ka]; [Sp §85][Sp] |
| *kḷp* | 01.0866 | *kalpate* | result in, be fit for | result: D | *mūtrāya kalpate yavāgūḥ; kalpase rakṣaṇāya* "you are able to protect" | — | [K 2.3.13][K]; [Ap §66][Ap] |
| *yuj (pass.)* | 07.0007 | *yujyate* | befit | person: L / G | *trailokyasyāpi prabhutvaṃ tasmin yujyate* "even rule of three worlds suits him"; *na yujyate tava prāṇaparityāgaḥ* | upa-pad likewise L | [Ap §96][Ap]; [Sp §129][Sp] |
| *upa-pad* | 04.0065 | *upapadyate* | suit, be proper for | person: L (G) | *te guṇāḥ parasmin brahmaṇy upapadyante* "those attributes suit the supreme Brahman" | — | [Ap §96][Ap] |
| *gaṇ (pass.)* | 10.0391 | *gaṇyate* | be reckoned among | group: L; ground: Ab | *agaṇyatāmareṣu* "was counted among the gods"; *maunān mūrkhaḥ gaṇyate* | — | [Sp §136][Sp]; [Ka §843][Ka] |

**Giving, entrusting, trading**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *dā* | 03.0010 | *dadāti* | give | thing: A; recipient: D (G°, L°) | *upādhyāyāya gāṃ dadāti* "gives a cow to the teacher" | sam-pra-yam/dāṇ with I only for illicit gifts (dāsyā saṃprayacchate) | [K 1.4.32][K]; [Ka §819][Ka]; [Sp §60][Sp] |
| *pra-yam* | 01.1139 | *prayacchati* | give, hand over | thing: A; recipient: D (G°) | *anyāṃs tāvad daśa suvarṇān asyaiva prayaccha* (G) "give this very man ten more gold pieces" | prati + yam "give in exchange": thing A, counterpart Ab + prati | [Sp §132][Sp]; [K 2.3.11][K] |
| *arpaya (ṛ caus.)* | 01.1086 | *arpayati* | hand over | thing: A; recipient: D / G° | *sūtasyābharaṇāni dhanuś copanīyārpayati* (G) "hands the ornaments and bow to the driver" | — | [Sp §132][Sp] |
| *ā-ropaya (ruh caus.)* | 01.0995 | *āropayati* | place on, entrust | thing: A; bearer: L | *śukanāsanāmni mantriṇi rājyabhāram āropya* "having entrusted the kingdom to minister Śukanāsa" | — | [Ap §97][Ap] |
| *vi-tṝ* | 01.1124 | *vitarati* | bestow, impart | thing: A; recipient: L / D | *vitarati guruḥ prājñe vidyām* "a teacher imparts knowledge to the clever" | — | [Ap §97][Ap] |
| *ni-as* | 04.0106 | *nyasyati* | deposit, entrust, put | thing: A; place/person: L | *yogyasacive nyastaḥ samasto bharaḥ* "the whole burden is laid on a fit minister" | — | [Ap §97][Ap]; [Sp §134][Sp] |
| *ni-dhā* | 03.0011 | *nidadhāti* | put, place | thing: A; place: L | *tatraiva bhikṣāpātre nidhāya* "putting it in that begging bowl" | antar-dhā "hide" Ab | [Sp §134][Sp] |
| *dhāraya (dhṛ caus.)* | 01.1047 | *dhārayati* | owe | debt: A; creditor: D | *devadattāya śataṃ dhārayati* "owes Devadatta a hundred" | "hold/carry": A + I/L of support | [K 1.4.35][K]; [Ap §62][Ap] |
| *prati-śru / ā-śru* | 01.1092 | *pratiśṛṇoti / āśṛṇoti* | promise | thing: A; person asking: D | *viprāya gāṃ pratiśṛṇoti* "promises the brahmin a cow" | — | [SK 1.4.40][SK]; [Ap §64][Ap] |
| *prati-jñā* | 09.0043 | *pratijānāti* | promise, vow | person: D / L; undertaking: D | *tebhyaḥ pratijñāya nalaḥ* "Nala having promised them"; *sahasrākṣe pratijñāya* (L) | — | [Sp §81][Sp]; [Sp §145][Sp]; [Sp §90][Sp] |
| *krī* | 09.0001 | *krīṇāti* | buy | thing: A; price: I; seller: Ab / G+sakāśāt | *kiyatā mūlyena krītaṃ pustakam* "at what price was the book bought?" | vi-krī, pari-krī: see rows | [Ap §51][Ap]; [K 2.3.18][K]; [Sp §189][Sp] |
| *vi-krī* | 09.0001 | *vikrīṇīte* | sell | thing: A; buyer: L | *śarīraṃ vikrīya dhanavati* "having sold himself to a rich man" | — | [Sp §82][Sp]; [Sp §145][Sp] |
| *pari-krī* | 09.0001 | *parikrīṇīte* | hire for wages | person: A; wage: I / D | *śatena / śatāya parikrītaḥ* "hired for a hundred" | — | [K 1.4.44][K] |
| *paṇ* | 01.0507 | *paṇate* | stake, deal in | stake: G by rule; A more usual | *śatasya paṇate; paṇasva kṛṣṇāṃ pāñcālīm* (A) "stake Kṛṣṇā of Pañcāla" | — | [K 2.3.57][K]; [Ap §119][Ap] |
| *vy-ava-hṛ (stake)* | 01.1046 | *vyavaharati* | trade in, stake | amount: G | *śatasya vyavaharati* "deals in a hundred" | "behave towards" L: see row | [K 2.3.57][K] |
| *div* | 04.0001 | *dīvyati* | play (dice) | dice: A / I; stake: G | *akṣān / akṣair dīvyati* "plays dice"; *śatasya dīvyati* "stakes a hundred" | prati-div stake G / A; stake A in Brāhmaṇasᵛ (2.3.60) | [K 1.4.43][K]; [K 2.3.58][K]; [K 2.3.59][K] |
| *yaj* | 01.1157 | *yajate* | sacrifice to | deity: A; offering: I | *paśunā rudraṃ yajate* "offers a beast to Rudra" | offering in Gᵛ (2.3.63) | [K 1.4.32][K]; [Ap §60][Ap] |
| *hu* | 03.0001 | *juhoti* | offer in fire | oblation: A; (I / Aᵛ) | *yavāgvā / yavāgūm agnihotraṃ juhoti* (Veda only) | — | [K 2.3.3][K] |
| *grah* | 09.0071 | *gṛhṇāti* | take, seize | thing: A; giver: Ab; part seized: L; price: I | *gṛhṇīyāt sādhutaḥ* "should accept from a good man"; *keśeṣu gṛhītvā* "seizing by the hair" | prati-grah giver Ab / G° | [Sp §95][Sp]; [Ap §97][Ap]; [Sp §126][Sp] |
| *ā-dā* | 03.0010 | *ādatte* | take from | thing: A; giver: Ab | *kuto 'pi dhanikāt kiṃcid dravyam ādāya* "taking money from some rich man" | gerund ādāya = "with" + A | [Sp §95][Sp] |
| *ava-āp* | 05.0016 | *avāpnoti* | obtain | thing: A; giver: Ab | *mayā caitāny avāptāni tātāt* "I got these from my father" | — | [Sp §95][Sp] |
| *pari-ṇī* | 01.1049 | *pariṇayati* | marry | bride: A; family: Ab | *pariṇeṣyāmi kulād yādṛśatādṛśāt* "I will (not) marry out of just any family" | — | [Sp §95][Sp] |
| *ni-yuj* | 07.0007 | *niyuṅkte* | appoint | person: A; task: L / D | *ya imām āśramadharme niyuṅkte* "who sets her to hermitage duties"; *rāvaṇocchittaye devair niyojitaḥ* | — | [Ap §96][Ap]; [Sp §90][Sp] |
| *abhi-sic* | 06.0170 | *abhiṣiñcati* | anoint (to an office) | person: A; office: L | *taṃ yauvarājye 'bhiṣiktavān* "anointed him heir-apparent" | — | [Sp §146][Sp] |
| *pra-hi* | 05.0012 | *prahiṇoti* | send | thing/person: A; recipient: D; place: A | *harir asmai surāṅganāṃ prajighāya* "Indra sent him a nymph"; *mādhavaṃ padmāvatīṃ prahiṇvatā* (place A) | — | [Ka §830][Ka]; [Ap §69][Ap] |
| *vi-sṛj* | 06.0150 | *visṛjati* | send off, dispatch | thing/person: A; recipient: D (G°) | *bhojena dūto raghave visṛṣṭaḥ* "a messenger was sent to Raghu by Bhoja" | — | [Ap §69][Ap]; [Ap §101][Ap] |
| *pra-iṣ (caus.)* | 04.0022 | *preṣayati* | send | thing/person: A; recipient: L / G° | *paureṣu preṣayām āsa dūtān* "sent messengers to the citizens" | — | [Sp §134][Sp]; [Sp §132][Sp] |

**Speaking, asking, teaching, hearing**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *kath* | 10.0389 | *kathayati* | tell | thing: A; hearer: D (G°, prati+A); never two A | *ārye kathayāmi te bhūtārtham* "lady, I tell you the truth"; *maithilāya kathayāṃ babhūva* | — | [Ap §68][Ap]; [Sp §47][Sp]; [Ka §830][Ka] |
| *ni-vid (caus.)* | 02.0059 | *nivedayati* | report, make known | thing: A; hearer: D (G°); never two A | *upasthitāṃ homavelāṃ gurave nivedayāmi* "I report to my teacher that it is time for the oblation" | — | [Ka §830][Ka]; [Ap §68][Ap]; [Sp §47][Sp] |
| *ā-khyā* | 02.0055 | *ākhyāti* | tell | thing: A; hearer: D (G°) | *ākhyāhi me ko bhavān ugrarūpaḥ* "tell me who you are in this dread form" | — | [Ka §830][Ka]; [Sp §132][Sp] |
| *śaṃs* | 01.0829 | *śaṃsati* | tell, report | thing: A; hearer: D | (listed with kath as governing the dative) | ā-śaṃs "hope": see row | [Ap §68][Ap]; [Ka §830][Ka] |
| *ā-cakṣ* | 02.0007 | *ācaṣṭe* | tell | thing: A; hearer: D | (listed with kath as governing the dative) | — | [Ap §68][Ap]; [Ka §830][Ka] |
| *brū* | 02.0039 | *bravīti* | say, tell | content: A; hearer: A / D / G° / prati+A | *māṇavakaṃ dharmaṃ brūte* "tells the boy his duty" | — | [K 1.4.51][K]; [Sp §46][Sp]; [Sp §47][Sp] |
| *vac* | 02.0058 | *vakti* | say | content: A; hearer: A / D / G° / prati+A | *māṇavakaṃ dharmaṃ vakti* | — | [SK 1.4.51][SK]; [Sp §47][Sp] |
| *bhāṣ* | 01.0696 | *bhāṣate* | speak | content: A; hearer: A | *māṇavakaṃ dharmaṃ bhāṣate* | — | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *abhi-dhā* | 03.0011 | *abhidhatte* | tell, address | content: A; hearer: A | *māṇavakaṃ dharmam abhidhatte* | — | [SK 1.4.51][SK] |
| *vad* | 01.1164 | *vadati* | speak | content: A; person spoken about: G | *mamādoṣasyāpy evaṃ vadati* "speaks thus of me, though I am guiltless" | anu-vad ātm. "repeat after" G; sam-vad "correspond to" I; abhi-vad caus. "greet" A | [Sp §127][Sp] |
| *śās / anu-śās* | 02.0070 | *śāsti* | teach, instruct | subject: A; pupil: A; (pupil A + subject L) | *māṇavakaṃ dharmam anuśāsti* "teaches the boy his duty" | — | [K 1.4.51][K]; [Sp §46][Sp] |
| *ā-diś* | 06.0003 | *ādiśati* | command, enjoin | command: A; person: D (G°); task: D / L; never two A | *tena ca mama samādiṣṭam* (G) "and he directed me"; *duhitaram atithisatkārāyādiśya* "charging his daughter with receiving guests" | — | [Sp §47][Sp]; [Sp §132][Sp]; [Sp §90][Sp] |
| *prach* | 06.0149 | *pṛcchati* | ask (a question) | matter: A; person: A / Ab / G° | *māṇavakaṃ panthānaṃ pṛcchati* "asks the boy the way" | — | [K 1.4.51][K]; [Sp §47][Sp] |
| *yāc* | 01.1001 | *yācate* | beg | thing: A; person: A / Ab / G° | *baliṃ yācate vasudhām* "begs Bali for the earth"; *kenāmbho yācitaṃ bhūpāt* (Ab) | — | [SK 1.4.51][SK]; [Sp §95][Sp]; [Sp §126][Sp] |
| *bhikṣ* | 01.0690 | *bhikṣate* | beg | thing: A; person: A | *pauravaṃ gāṃ bhikṣate* "begs Paurava for a cow" | — | [K 1.4.51][K] |
| *pra-arth* | 10.0447 | *prārthayate* | request, sue for | thing: A; person asked: A / Ab; beneficiary: D | *tāṃ nandanāya prārthayate* "asks for her on Nandana's behalf" | — | [Ap §60][Ap]; [Sp §46][Sp] |
| *vṛ* | 09.0045 | *vṛṇīte / varayati* | choose, request | thing/person: A; person asked: A; role: A / L | *patitve varayām āsa tam* "chose him as husband" | — | [Sp §146][Sp]; [Sp §46][Sp]; [Ap §39][Ap] |
| *śru* | 01.1092 | *śṛṇoti* | hear | sound/thing: A; formal teacher or informant: Ab; performer or speaker: G | *naṭasya gāthāṃ śṛṇoti* "listens to the actor's song"; *svajanebhyaḥ sutavināśaṃ śrutvā* (Ab) | prati-/ā-śru "promise" D; desid. śuśrūṣ A | [K 1.4.29][K]; [Sp §95][Sp]; [Sp §126][Sp] |
| *śru (desid.)* | 01.1092 | *śuśrūṣate* | obey, attend on | person: A (G°, Dᵛ) | *śuśrūṣasva gurūn* "serve your elders" | — | [Sp §86][Sp]; [Sp §126][Sp] |
| *adhi-i (study)* | 02.0041 | *adhīte* | study, learn | subject: A; teacher: Ab | *upādhyāyād adhīte* "studies under the teacher" | caus. adhyāpaya A + A; agent noun adhītin + L | [K 1.4.29][K] |
| *śikṣ* | 01.0689 | *śikṣate* | learn | subject: A / L; teacher: Ab | *aśikṣatāstraṃ pitur eva* "learned weapons from his father"; *dhanuṣi śikṣate* "trains in archery" | — | [Raghuvaṃśa 3.31][Pr]; [Sp §142][Sp] |
| *adhy-āpaya (caus.)* | 02.0041 | *adhyāpayati* | teach | pupil: A; subject: A | *adhyāpayati māṇavakaṃ vedam* "teaches the boy the Veda" | — | [K 1.4.52][K]; [Sp §46][Sp] |
| *śap* | 01.1155 | *śapate / śapati* | swear; curse | person assured: D; oath by: I | *devadattāya śapate* "swears to Devadatta"; *putrair api śapāmahe* "we swear even by our sons" | — | [K 1.4.34][K]; [Sp §74][Sp]; [Ap §51][Ap] |
| *ślāgh* | 01.0122 | *ślāghate* | praise, flatter; boast | person to be impressed: D; person praised: A; boast of: I | *gopī kṛṣṇāya ślāghate; rājānaṃ ślāghate mantrī* (plain praise: A); *yaśasā ślāghase* (boast) | — | [SK 1.4.34][SK]; [Ka §821][Ka]; [Sp §74][Sp] |
| *hnu* | 02.0077 | *hnute* | hide (a thing) from | person: D; thing: A | *devadattāya hnute* "hides (it) from Devadatta" | apa-hnu likewise D | [K 1.4.34][K]; [Sp §83][Sp] |
| *anu-gṝ / prati-gṝ* | 09.0033 | *anugṛṇāti* | respond encouragingly (ritual) | reciter: D | *hotre 'nugṛṇāti* "calls the response to the Hotṛ" | technical ritual verb | [K 1.4.41][K]; [Sp §83][Sp] |
| *nam / pra-ṇam* | 01.1136 | *namati* | bow to | person: A / D (G°) | *tāṃ praṇanāma* "bowed to her"; *na praṇamanti devatābhyaḥ* "do not bow to the gods" | — | [Ap §67][Ap]; [Ka §829][Ka]; [Sp §42][Sp] |
| *pra-ṇi-pat* | 01.0979 | *praṇipatati* | prostrate before | person: A / D | *dhātāraṃ praṇipatya; tasmai praṇipatya nandī* | — | [Ap §67][Ap] |
| *namas-kṛ* | 08.0010 | *namaskaroti* | salute | person: A (D when "in order to please") | *namaskaroti devān* "salutes the gods"; *namaskurmo nṛsiṃhāya* | bare namaḥ always D | [SK 2.3.16][SK]; [SK 2.3.14][SK]; [Ap §67][Ap] |

**Liking, love, trust**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *ruc* | 01.0847 | *rocate* | be pleasing (thing liked = N) | person who likes: D | *devadattāya rocate modakaḥ* "Devadatta likes the sweet" | English subject and object swap | [K 1.4.33][K]; [Ap §61][Ap] |
| *svad* | 01.0018 | *svadate* | taste good to | person: D | *yajñadattāya svadate 'pūpaḥ* "Yajñadatta likes the cake" | — | [K 1.4.33][K] |
| *spṛh* | 10.0410 | *spṛhayati* | long for | thing: D; A when intensely desired; G° | *puṣpebhyaḥ spṛhayati* "longs for flowers"; *puṣpāṇi spṛhayati* | noun spṛhā: L usual, D found | [K 1.4.36][K]; [SK 1.4.36][SK]; [Ap §62][Ap] |
| *snih* | 04.0097 | *snihyati* | feel affection for | person: L | *pitā putre snihyati* "a father loves his son" | noun sneha + L | [Ka §874][Ka]; [Ap §94][Ap] |
| *anu-rañj* | 04.0063 | *anurajyate* | be attached to | person: L (A) | *aśuddhaprakṛtau rājñi janatā nānurajyate* "people do not love a king with corrupt ministers" | anurakta + L or A | [Ka §874][Ka]; [Ap §94][Ap] |
| *rañj* | 04.0063 | *rajyati* | cling to, delight in | person: L | *āḍhye rajyanti jananivahāḥ* "crowds cling to a rich man" | — | [Sp §139][Sp] |
| *abhi-laṣ* | 01.1033 | *abhilaṣati* | desire | object: L / A | *na khalu tāpasakanyakāyāṃ mamābhilāṣaḥ* (noun + L); *mānuṣān abhilaṣantī* (A) | — | [Ka §874][Ka]; [Ap §94][Ap] |
| *ram* | 01.0989 | *ramate* | take pleasure | object/place: L; companion: I (±saha) | *rahasi ramate* "delights in solitude"; *rataḥ śreyasi* "devoted to welfare" | vi-ram, upa-ram "stop": Ab | [Ka §874][Ka]; [Sp §74][Sp] |
| *krīḍ* | 01.0405 | *krīḍati* | play | companion/toy: I (±saha) | *krīḍan ramamāṇaḥ strībhir vā yānair vā* "playing and enjoying himself with women or carriages" | — | [Sp §74][Sp] |
| *prī* | 04.0039 | *prīyate* | be pleased | cause: I | *prīye tvayāham* "I am pleased with you" | prīta + L of person also (prīto 'smi jāmātari) | [Sp §74][Sp]; [Sp §148][Sp] |
| *tuṣ* | 04.0081 | *tuṣyati* | be satisfied | thing: I (G); person favoured: G | *kāpuruṣaḥ svalpakenāpi tuṣyati* "a mean man is content with very little"; *tutoṣa tasya muneḥ* | — | [Ap §54][Ap]; [Sp §123][Sp] |
| *tṛp* | 04.0092 | *tṛpyati* | be sated | thing: I / G / L | *nāgnis tṛpyati kāṣṭhānām* "fire is never sated with wood"; *phalānāṃ tṛptaḥ* | — | [Sp §123][Sp]; [SK 2.3.50][SK] |
| *pra-sad* | 01.0990 | *prasīdati* | be gracious to | person: G (L) | *prasīda naḥ prayācatām* "be gracious to us who beg" | — | [Sp §131][Sp] |
| *vi-śvas* | 02.0064 | *viśvasiti* | trust | person: L (G) | *puṃsi viśvasiti kutra kumārī* "when does a maiden trust a man?"; *na kasyacid viśvasiti* (G) | noun viśvāsa + L; + G called a deviation | [Ap §98][Ap]; [Sp §131][Sp]; [Ap §101][Ap] |
| *śrad-dhā* | 03.0011 | *śraddadhāti* | believe | thing believed: A; person trusted: G / L (Dᵛ) | *kaḥ śraddhāsyati bhūtārtham* "who will believe the truth?" | — | [Ap §98][Ap]; [Sp §86][Sp] |
| *ā-śaṃs* | 01.0829 | *āśaṃsate* | hope (for / in) | thing hoped for: D / A; ground of hope: L | *manorathāya nāśaṃse* "I do not hope for my wish"; *āśaṃsante surā asya dhanuṣi vijayam* | — | [Sp §89][Sp]; [Sp §139][Sp] |
| *lubh* | 04.0153 | *lubhyati* | covet | thing: D | *tathāpi rāmo lulubhe mṛgāya* "even so Rāma craved the deer" | — | [Sp §89][Sp] |
| *iṣ* | 06.0078 | *icchati* | want | thing: A; action: infinitive | *icchati striyam; icchati bhoktum* "wants to eat" | — | [Sp §89][Sp] |
| *ut-kaṇṭh* | 01.0297 | *utkaṇṭhate* | yearn for | person: G | *api bhavān utkaṇṭhate madayantikāyāḥ* "do you long for Madayantikā?" | — | [Sp §120][Sp] |
| *nand* | 01.0070 | *nandati* | rejoice (at) | object: A / I | (listed: intr. "rejoice", tr. "rejoice at") | — | [Sp §42][Sp]; [Sp §74][Sp] |

**Anger, fear, aversion, protection**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *krudh* | 04.0086 | *krudhyati* | be angry with | person: D (G°, L°, prati/upari) | *devadattāya krudhyati; haraye krudhyati* | with prefix: A (abhi-, sam-krudh) | [K 1.4.37][K]; [SK 1.4.37][SK]; [Sp §83][Sp] |
| *kup* | 04.0146 | *kupyati* | be angry with | person: D (G°/L°, upari) | *cukopa tasmai* (Ragh. 3.56) "grew angry with him" | — | [Raghuvaṃśa 3.56][Pr]; [Sp §83][Sp]; [Sp §171][Sp] |
| *abhi-/sam-krudh* | 04.0086 | *abhikrudhyati* | be angry with | person: A | *krūram abhikrudhyati; kiṃ māṃ saṃkrudhyasi* "why are you angry with me?" | — | [SK 1.4.38][SK]; [Ka §823][Ka] |
| *druh* | 04.0094 | *druhyati* | bear malice, injure | person: D (A°) | *haraye druhyati* | abhi-druh A (D° in Uttararāma. 7) | [SK 1.4.37][SK]; [Sp §83][Sp]; [Ka §823][Ka] |
| *abhi-druh* | 04.0094 | *abhidruhyati* | plot against, injure | person: A (D°) | *maccharīram abhidrogdhum* "to harm my person" | — | [K 1.4.38][K]; [Ap §63][Ap]; [Ka §823][Ka] |
| *īrṣy* | 01.0588 | *īrṣyati* | envy; guard jealously | person envied: D; person guarded: A | *haraye īrṣyati; bhāryām īrṣyati* "guards his wife jealously" | — | [SK 1.4.37][SK] |
| *asūya* | — | *asūyati* | find fault with, resent | person/thing: D (A°) | *asūyanti sacivopadeśāya* "they resent their ministers' advice" | — | [SK 1.4.37][SK]; [Sp §83][Sp] |
| *bhī* | 03.0002 | *bibheti* | fear | source: Ab (G°) | *caurebhyo bibheti* "fears thieves"; *tava sarve hi bibhyati* (G) | place where one is afraid stays L (araṇye bibheti) | [K 1.4.25][K]; [Sp §126][Sp] |
| *ud-vij* | 06.0009 | *udvijate* | shrink from | source: Ab (G°) | *tīkṣṇād udvijate* "shrinks from a harsh man" | — | [K 1.4.25][K]; [Ap §78][Ap]; [Sp §126][Sp] |
| *tras* | 04.0011 | *trasyati* | be frightened | source: Ab | *kaper atrāsiṣur nādāt* "were frightened at the monkey's roar" | — | [Ka §834][Ka]; [Ap §78][Ap] |
| *śaṅk / pari-śaṅk* | 01.0091 | *śaṅkate* | suspect, mistrust | source: Ab | *tṛṇabindoḥ pariśaṅkitaḥ* "wary of Tṛṇabindu" | — | [Ap §78][Ap]; [Sp §97][Sp] |
| *trai* | 01.1120 | *trāyate* | rescue | person: A; danger: Ab | *bhīmād duḥśāsanaṃ trātum* "to save Duḥśāsana from Bhīma" | — | [K 1.4.25][K]; [Ap §78][Ap] |
| *rakṣ* | 01.0746 | *rakṣati* | protect | person: A; danger: Ab | *caurebhyo rakṣati* "protects from thieves" | — | [K 1.4.25][K]; [Sp §97][Sp] |
| *pā (protect)* | 02.0051 | *pāti* | protect | person: A; danger: Ab | *adharmāt pāhi māṃ rājan* "protect me from wrong, O king" | — | [Sp §97][Sp] |
| *vāraya / ni-vāraya* | 10.0345 | *vārayati* | keep off, restrain | thing kept off: A; thing guarded: Ab | *yavebhyo gā vārayati* "keeps the cows off the barley" | — | [K 1.4.27][K]; [Ka §834][Ka] |
| *ni-ṣidh / prati-ṣidh* | 01.0050 | *niṣedhati* | forbid, hold back | person: A; activity: Ab | *mātrā tapaso niṣiddhā* "held back from austerity by her mother" | — | [Kumārasambhava 1.26][Pr]; [Sp §97][Sp] |
| *jugups* | 01.1125 | *jugupsate* | be disgusted at | thing: Ab (A° in later prose) | *adharmāj jugupsate* "shrinks from wrong" | — | [K 1.4.24][K]; [Sp §97][Sp] |
| *nir-vid* | 04.0067 | *nirvidyate* | be weary of | thing: Ab / I (A, G) | *mūṣakamāṃsasya nirviṇṇāham* "I am sick of mouse meat" (G) | — | [Sp §97][Sp]; [Sp §126][Sp] |
| *vi-ram* | 01.0989 | *viramati* | stop, desist | activity: Ab | *adharmād viramati; vatsaitasmād virama* "desist from this, child" | — | [K 1.4.24][K]; [Ap §76][Ap] |
| *upa-ram* | 01.0989 | *uparamati* | cease | activity: Ab | *yogād upararāma* "ceased from meditation" | — | [Sp §96][Sp] |
| *pra-mad* | 04.0105 | *pramādyati* | neglect | duty: Ab; "careless about" person: L | *dharmāt pramādyati; na pramādyanti pramadāsu vipaścitaḥ* | — | [K 1.4.24][K]; [Ap §76][Ap] |
| *muh* | 04.0095 | *muhyati* | go astray from | duty: Ab | *dharmān muhyati* "loses sight of duty" | — | [Ka §833][Ka]; [Ap §76][Ap] |
| *parā-ji (ātm.)* | 01.0642 | *parājayate* | find unbearable; defeat | thing unbearable: Ab; enemy defeated: A | *adhyayanāt parājayate* "cannot bear study"; *śatrūn parājayate* "defeats enemies" | meaning decides case | [K 1.4.26][K] |
| *antar-dhā* | 03.0011 | *antardhatte* | hide oneself | person avoided: Ab | *upādhyāyād antardhatte* "hides from the teacher" | — | [K 1.4.28][K] |
| *ni-lī* | 04.0034 | *nilīyate* | hide oneself | person avoided: Ab | *mātur nilīyate kṛṣṇaḥ* "Kṛṣṇa hides from his mother" | — | [SK 1.4.28][SK] |
| *hrī* | 03.0003 | *jihreti* | be shy before | person: Ab | *śvaśurāj jihreti* "is shy before her father-in-law" | — | [SK 1.4.31][SK] |
| *lajj* | 06.0011 | *lajjate* | be ashamed of | thing: I | *anena prāgalbhyena lajje* "I am ashamed of this boldness" | — | [Ap §54][Ap] |
| *vañc (caus.)* | 10.0227 | *vañcayati* | cheat out of | person: A; thing: Ab | *vañcayituṃ brāhmaṇaṃ chāgalāt* "to cheat the brahmin of his goat" | — | [Sp §96][Sp] |
| *ni-garh* | 01.0723 | *nigarhate* | disparage | thing: D (by "kriyayā" vārttika) | *śrāddhāya nigarhate* "speaks ill of the śrāddha" | — | [K 1.4.32][K] |

**Remembering, ruling, pitying, helping, harming**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *smṛ* | 01.1082 | *smarati* | remember | object: A (plain) / G (with longing, or relation only) | *mātuḥ smarati* "thinks (fondly) of his mother"; *smarasi tāny ahāni* "do you remember those days?" (A) | caus. person I (A when "with regret") | [K 2.3.52][K]; [Ap §113][Ap] |
| *vi-smṛ* | 01.1082 | *vismarati* | forget | object: A (G once, Bhaṭṭi 17.10) | (stated: "construed with acc.") | — | [Sp §120][Sp] |
| *adhi-i (remember)* | 02.0040 | *adhyeti* | think of | object: G | *adhyeti tava lakṣmaṇaḥ* "Lakṣmaṇa thinks of you" | — | [Ap §113][Ap]; [Ka §850][Ka] |
| *day* | 01.0553 | *dayate* | pity | object: G / A | *rāmasya dayamānaḥ* "pitying Rāma" | — | [K 2.3.52][K]; [Ka §850][Ka]; [Sp §120][Sp] |
| *īś* | 02.0010 | *īṣṭe* | be master of | object: G | *nāyaṃ gātrāṇām īṣṭe* "he has no control of his limbs" | adj. īśvara + G / L | [K 2.3.52][K]; [Ap §113][Ap] |
| *nāth* | 01.0007 | *nāthate* | wish for (blessing) | object: G | *dhanasya nāthate* "wishes for wealth" | "beg": A (māṇavakam upanāthati) | [K 2.3.55][K]; [Ka §852][Ka] |
| *anu-kṛ* | 08.0010 | *anukaroti* | imitate, resemble | model: G / A | *śyāmatayā bhagavato harer ivānukurvatīm; śailādhipasyānucakāra lakṣmīm* | — | [Ap §118][Ap]; [Sp §120][Sp] |
| *anu-hṛ* | 01.1046 | *anuharati* | take after | model: A / G; respect: I | *svareṇa pitaram anuharati* "resembles his father in voice"; *pitur anuharati* | — | [Ka §817][Ka]; [Sp §120][Sp] |
| *upa-kṛ* | 08.0010 | *upakaroti* | help | person: G / L | *mitrāṇām upakurvāṇaḥ* "helping his friends" | upa-s-kṛ "refine": G | [Sp §131][Sp] |
| *apa-kṛ* | 08.0010 | *apakaroti* | harm | person: G / L | *kiṃ mayā tasyās tavāpi cāpakṛtam* "what harm have I done to her or you?" | — | [Sp §131][Sp] |
| *apa-rādh* | 04.0077 | *aparādhyati* | offend, sin against | person: L (usual) / G | *kasminn api pūjārhe 'parāddhā śakuntalā; aparāddho 'smi tatrabhavataḥ kaṇvasya* (G) | — | [Ka §876][Ka]; [Ap §100][Ap] |
| *rādh* | 04.0077 | *rādhyati* | consult destiny for | person inquired about: D | *devadattāya rādhyati* "looks into Devadatta's fortune" | "become fit for" D | [K 1.4.39][K]; [Sp §85][Sp] |
| *kṣam* | 01.0510 | *kṣamate* | forgive, bear with | person: G (D° Bhaṭṭi 4.39) | *sarve tasya kṣamāmahe* "we all bear with him" | — | [Sp §82][Sp]; [Sp §127][Sp]; [Sp §131][Sp] |
| *upa-s-kṛ* | 08.0010 | *upaskurute* | impart a quality to | object: G | *edhodakasyopaskurute* "fuel heats the water" | — | [K 2.3.53][K]; [Ka §850][Ka] |
| *ruj* | 06.0152 | *rujati* | afflict (disease as subject) | sufferer: G; A when no disease noun, and with jvara/saṃtāpa | *caurasya rujati rogaḥ* "illness afflicts the thief"; *rujanti cetaḥ* (A, Kir. 1.37) | — | [K 2.3.54][K]; [Kirātārjunīya 1.37][Pr] |
| *ud-jas (caus.)* | 10.0184 | *ujjāsayati* | destroy, punish | victim: G | *caurasyojjāsayati* "punishes the thief" | — | [K 2.3.56][K]; [Śiśupālavadha 1.37][Pr] |
| *ni-/pra-han* | 02.0002 | *nihanti / prahanti* | strike down | victim: G by rule / A usual | *caurasya nihanti; uddhatān dviṣatas tasya nihantuḥ* (A) | simple han: A | [K 2.3.56][K]; [Śiśupālavadha 19.103][Pr] |
| *han* | 02.0002 | *hanti* | kill | victim: A; weapon: I; prize physically part of victim: L | *rāmeṇa bāṇena hato vālī; carmaṇi dvīpinaṃ hanti* "kills the leopard for its skin" | — | [SK 2.3.18][SK]; [K 2.3.36][K] |
| *piṣ* | 07.0015 | *pinaṣṭi* | crush | living victim: G; thing ground: A | *caurasya pinaṣṭi; dhānāḥ pinaṣṭi* "grinds grain" | — | [K 2.3.56][K] |
| *pra-hṛ* | 01.1046 | *praharati* | strike at | target: L | *na prahartum anāgasi* "not to strike the innocent" | — | [Ap §97][Ap]; [Sp §134][Sp] |
| *kṣip* | 06.0005 | *kṣipati* | throw | missile: A; target/place: L | *bandhane kṣiptvā* "having thrown into prison" | — | [Ap §98][Ap]; [Sp §134][Sp] |
| *as (throw)* | 04.0106 | *asyati* | throw | missile: A; target: L | *tasminn āsthad iṣīkāstram* "hurled the reed-weapon at him" | — | [Ap §98][Ap]; [Ka §875][Ka] |
| *muc* | 06.0166 | *muñcati* | release; shoot | thing: A; freed from: Ab; target: L | *tāṃ bandhanād vimucya* "freeing her from bonds"; *mṛgeṣu śarān mumukṣoḥ* "wishing to shoot arrows at the deer" | — | [Sp §96][Sp]; [Ap §98][Ap] |
| *vṛt (behave)* | 01.0862 | *vartate* | behave towards; abide by | person: L; rule: L; manner: I | *āryo 'smin vinayena vartatām* "sir, act courteously towards him" | — | [Ap §93][Ap]; [Sp §138][Sp] |
| *vy-ava-hṛ (behave)* | 01.1046 | *vyavaharati* | deal with | person: L; manner: I | *kathaṃ kāryavinimayena vyavaharati mayy anātmajñaḥ* | — | [Ap §93][Ap] |
| *sam-bhāvaya* | 01.0001 | *saṃbhāvayati* | expect of, credit with | thing: A; person: L / G | *sarvaṃ saṃbhāvayāmy asmin* "I expect everything of him" | — | [Sp §140][Sp]; [Sp §127][Sp] |

**Two-object verbs (thing A + second object A)**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *duh* | 02.0004 | *dogdhi* | milk | milk: A; cow: A (or Ab) | *gāṃ dogdhi payaḥ* "milks the cow (of) milk" | passive: cow → N | [K 1.4.51][K]; [Ap §41][Ap] |
| *pac* | 01.1151 | *pacati* | cook | product: A; material: A | *taṇḍulān odanaṃ pacati* "cooks rice-grains into rice" | second A very rare in literature | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *daṇḍ* | — (10) | *daṇḍayati* | fine | fine: A; person: A | *gargān śataṃ daṇḍayati* "fines the Gargas a hundred" | — | [SK 1.4.51][SK]; [Sp §46][Sp] |
| *ava-rudh* | 07.0001 | *avaruṇaddhi* | pen up | animal: A; pen: A (or L) | *vrajam avaruṇaddhi gām* "pens the cow in the fold" | second A very rare | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *ava-ci* | 05.0005 | *avacinoti* | gather | fruit: A; tree: A (or Ab) | *vṛkṣam avacinoti phalāni* "picks fruit from the tree" | second A very rare | [K 1.4.51][K]; [Ap §39][Ap] |
| *ji* | 01.0642 | *jayati* | win, conquer | person/stake: A (+ A); contest: I / L | *śataṃ jayati devadattam* "wins a hundred from Devadatta"; *yuddhe / yuddhena jitam* | parā-ji: see row | [SK 1.4.51][SK]; [Sp §74][Sp] |
| *math* | 09.0047 | *mathnāti* | churn | product: A; sea: A (or Ab) | *sudhāṃ kṣīranidhiṃ mathnāti* "churns nectar from the milk-ocean" | second A very rare | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *muṣ* | 09.0066 | *muṣṇāti* | rob | goods: A; victim: A (or Ab) | *devadattaṃ śataṃ muṣṇāti* "robs Devadatta of a hundred" | second A very rare | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *cur* | 10.0001 | *corayati* | steal | goods: A | *rāmo dhanaṃ corayati* "Rāma steals wealth" | caus. same form: agent I (govindena) | [Ap §48][Ap] |
| *nī* | 01.1049 | *nayati* | lead, take | thing: A; goal: A / L | *grāmam ajāṃ nayati* "takes the goat to the village" | passive: thing → N; caus. agent I | [SK 1.4.51][SK]; [Ap §41][Ap]; [Sp §134][Sp] |
| *hṛ* | 01.1046 | *harati* | carry off | thing: A; goal: A | *grāmam ajāṃ harati* | caus. agent A / I | [SK 1.4.51][SK]; [K 1.4.53][K] |
| *kṛṣ* | 01.1145 | *karṣati* | drag | thing: A; goal: A | *grāmam ajāṃ karṣati* | second A very rare | [SK 1.4.51][SK]; [Ap §39][Ap] |
| *vah* | 01.1159 | *vahati* | carry | thing: A; goal: A; body part/vehicle: I (L) | *sa śvānaṃ skandhenovāha* "he carried the dog on his shoulder" | caus. agent I, but A if the subject is a driver | [SK 1.4.51][SK]; [Ap §51][Ap]; [K 1.4.52][K] |

**Making, thinking, knowing, perceiving**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *kṛ* | 08.0010 | *karoti* | make, do; put | product: A; predicate: A; place put: L; with kim: I | *kaṭaṃ karoti; kumāraṃ netāraṃ kṛtvā* "having made Kumāra leader"; *kiṃ tayā kriyate dhenvā* "what is the use of that cow?" | caus. agent A / I | [K 1.4.49][K]; [Ka §798][Ka]; [Ap §59][Ap] |
| *man* | 04.0073 | *manyate* | consider | object: A; predicate: A; in contempt non-animate predicate: D | *na tvā tṛṇaṃ / tṛṇāya manye* "I don't think you worth a straw" | class 8 manute: A only | [K 2.3.17][K]; [Ap §70][Ap] |
| *ā-man (mnā)* | 01.1078 | *āmanati* | teach / hold to be | object: A; predicate: A | *tvām āmananti prakṛtim* "they hold you to be Prakṛti" | — | [Ap §29][Ap]; [Ka §798][Ka] |
| *jñā* | 09.0043 | *jānāti* | know | object: A; predicate: A | *jānāmi tvāṃ prakṛtipuruṣam* "I know you to be the chief minister" | sam-jñā A / I; prati-jñā "promise"; ātm. non-cognitive G | [Ap §29][Ap] |
| *jñā (ātm., non-cognitive)* | 09.0043 | *jānīte* | act by means of; mistake for | means: G | *sarpiṣo jānīte* "engages by means of ghee" (or "takes [it] for ghee") | two interpretations in Kāśikā | [K 2.3.51][K]; [Sp §121][Sp] |
| *sam-jñā* | 09.0043 | *saṃjānīte* | be in accord with, recognise | person: I / A | *pitrā / pitaraṃ saṃjānīte* "lives in harmony with his father" | "remember": A | [K 2.3.22][K]; [Ap §59][Ap] |
| *vid* | 02.0059 | *vetti* | know | object: A; predicate: A | *tvām eva puruṣaṃ viduḥ* "they know you as Puruṣa" | ni-vid caus. "report": see row | [Ka §798][Ka] |
| *dṛś* | 01.1143 | *paśyati* | see | object: A | *caurān paśyati* "sees thieves" (unwanted object is still A) | caus.: see darśaya | [K 1.4.50][K] |
| *īkṣ* | 01.0694 | *īkṣate* | look at; consult fate | object: A; person whose fate is read: D | *devadattāyekṣate* "examines Devadatta's fortune" | pra-īkṣ from a place: Ab (prāsādāt prekṣate) | [K 1.4.39][K]; [K 2.3.28][K] |
| *cint* | 10.0002 | *cintayati* | think of | object: A | (listed: tr. "think of, reflect") | with prati/upari "about" | [Sp §42][Sp]; [Sp §179][Sp] |
| *prati-bhā* | 02.0046 | *pratibhāti* | appear to, occur to | person: A | *bubhukṣitaṃ na pratibhāti kiṃcit* "nothing appeals to a hungry man" | māṃ prati pratibhāti also | [Ap §33][Ap]; [Sp §43][Sp]; [Sp §179][Sp] |

**Eating, using, serving, supporting**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *bhuj* | 07.0017 | *bhuṅkte* | eat | food: A; relish: I | *payasaudanaṃ bhuṅkte* "eats rice with milk" | caus. eater A | [K 1.4.49][K]; [K 1.4.52][K] |
| *bhakṣ* | 10.0033 | *bhakṣayati* | eat | food: A | *viṣaṃ bhakṣayati* "eats poison" | caus. eater I; A when it is destruction (balīvardān sasyam) | [K 1.4.50][K]; [K 1.4.52][K] |
| *pā (drink)* | 01.1074 | *pibati* | drink | liquid: A; vessel: L | *pibati surāṃ narakapāle 'pi* "drinks liquor even from a skull" | caus. drinker A (mātā bālaṃ kṣīraṃ pāyayati) | [Sp §136][Sp]; [KulT][KulT] |
| *sev* | 01.0574 | *sevate* | serve, worship | object: A | *hariḥ sevyate* "Hari is worshipped" (passive) | — | [Ka §797][Ka]; [SK 2.3.2][SK] |
| *bhaj* | 01.1153 | *bhajati* | worship; fall to the lot of | object: A; purpose: D | *muktaye hariṃ bhajati* "worships Hari for release"; *etan māṃ bhajati* "this falls to my share" | with G (bhaje śambhoś caraṇayoḥ) as mere relation | [SK 1.4.44][SK]; [Sp §42][Sp]; [SK 2.3.50][SK] |
| *upa-jīv* | 01.0643 | *upajīvati* | live off | person/means: A | (listed as transitive through its prefix) | simple jīv: I | [Sp §43][Sp]; [Sp §74][Sp] |
| *jīv* | 01.0643 | *jīvati* | live by | means: I (Ab) | *nakṣatrair yaś ca jīvati* "who lives by the stars (astrology)" | upa-/ā-jīv A | [Sp §74][Sp] |
| *ava-lamb / ā-lamb* | 01.0439 | *avalambate* | lean on, grasp | support: A | (stated: accusative is regular) | — | [Sp §43][Sp]; [Sp §139][Sp] |
| *ā-śri / sam-śri* | 01.1044 | *āśrayati* | resort to | refuge: A (L when literally lying on) | (stated: accusative regular, esp. "seek help"); *vṛkṣamūleṣu saṃśritāḥ* (L) | — | [Sp §139][Sp] |
| *anu-kamp* | 01.0435 | *anukampate* | pity | object: A | (listed as transitive through its prefix) | noun anukampā + L | [Sp §43][Sp] |
| *bandh* | 09.0044 | *badhnāti* | tie | thing: A; what it is tied to: L; means: I | *tatra vṛkṣe pāśaṃ babandha* "tied the noose to the tree" | — | [Sp §139][Sp] |
| *lag* | 01.0895 | *lagati* | stick to | object: L | *kasyacid grīvāyāṃ lagati* "hangs on someone's neck" | — | [Sp §139][Sp] |
| *śliṣ* | 04.0083 | *śliṣyati* | cling to | object: L; (ā-śliṣ "embrace" A) | *evaṃvidi pāpaṃ karma na śliṣyati* "evil does not stick to one who knows this"; *lakṣmīm āśliṣṭo hariḥ* (A) | — | [Sp §139][Sp]; [SK 3.4.72][SK] |
| *sañj* | 01.1142 | *sajati* | be attached to | object: L | *tasyām asau prāsajat* "he became attached to her" | adj. sakta + L / G | [Sp §139][Sp]; [Sp §124][Sp] |

**Joining, separating, filling, comparing**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *yuj / yojaya* | 07.0007 | *yunakti / yojayati* | join; endow with | thing/person: A; partner or gift: I | *ahaṃ tvāṃ śāsanaśatena yojayiṣyāmi* "I will endow you with a hundred grants" | ni-yuj "appoint", vi-yuj "separate": see rows | [Sp §60][Sp] |
| *miśraya* | 10.0466 | *miśrayati* | mix | thing: A; partner: I | *vācaṃ na miśrayati madvacobhiḥ* "does not join her words to mine" | — | [Sp §60][Sp] |
| *vi-yuj* | 07.0007 | *viyujyate* | be parted from | thing: I (prevails) / Ab | *prāṇair na viyuktaḥ* "was not parted from life"; *bhavadbhyo viyojitaḥ* (Ab) | — | [Sp §62][Sp]; [Sp §96][Sp] |
| *hā (pass.)* | 03.0009 | *hīyate* | be deprived of | thing: Ab; hīna "lacking" I | *patilokāc ca hīyate* "loses her husband's world" | — | [Sp §96][Sp]; [Ka §818][Ka] |
| *vi-rudh* | 07.0001 | *virudhyate* | quarrel with | opponent: I (±saha) | *virudhyate śatruṇā* | — | [Sp §59][Sp] |
| *yudh* | 04.0069 | *yudhyate* | fight | opponent: I (±saha) / A | *yudhyate śatruṇā / śatruṇā saha / śatrum* | — | [Sp §42][Sp] |
| *sam-vad* | 01.1164 | *saṃvadati* | match, correspond | standard: I | *asya mukhaṃ sītāyā mukhacandreṇa saṃvadati* "his face matches Sītā's moon-like face" | — | [Ap §52][Ap]; [Ka §817][Ka] |
| *pūraya (pṝ caus.)* | 10.0022 | *pūrayati* | fill | vessel: A; content: I (G rarer) | *saktubhiḥ … kalaśaḥ saṃpūritaḥ* "the pot was filled with barley-meal" | pass. pūryate + I / G | [Sp §74][Sp]; [Sp §123][Sp] |
| *ati-śī* | 02.0026 | *atiśete* | excel | rival: A; respect: I (L) | *pūrvān mahābhāga tayātiśeṣe* "you excel your forebears in that (devotion)" | — | [Ap §52][Ap]; [Ka §817][Ka] |
| *ati-ric (pass.)* | 07.0004 | *atiricyate* | surpass | rival: Ab | *aśvamedhasahasrebhyaḥ satyam evātiricyate* "truth outweighs a thousand horse-sacrifices" | — | [Ap §74][Ap]; [Ka §843][Ka] |
| *vi-śiṣ (pass.)* | 07.0014 | *viśiṣyate* | be better than | rival: Ab | *pūrvāhṇād aparāhṇo viśiṣyate* "afternoon is better than forenoon" | — | [Ap §74][Ap] |

**Feeling shown outwardly; weather**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *vi-smi* | 01.1099 | *vismayate* | be astonished at | cause: I | *ubhayor na tathā lokaḥ prāvīṇyena visiṣmiye* "people marvelled less at the skill of the two" | — | [Ap §54][Ap] |
| *has* | 01.0822 | *hasati* | laugh (at) | object: A / I | *jahāsa tena sa nṛpaḥ* "the king laughed at that" | — | [Sp §42][Sp]; [Sp §74][Sp] |
| *rud* | 02.0062 | *roditi* | weep (for) | object: A | (listed: intr. "weep", tr. "weep for") | — | [Sp §42][Sp] |
| *śuc* | 01.0210 | *śocati* | grieve (for) | object: A (I rare) | (stated: "commonly construed" with acc.) | — | [Sp §42][Sp]; [Sp §74][Sp] |
| *vṛṣ* | 01.0803 | *varṣati* | rain (upon) | target: A; substance: A / I | *rudhiradhārābhir varṣanto meghāḥ* "clouds raining streams of blood" | — | [Sp §42][Sp]; [Sp §74][Sp] |

**Striving, beginning, being able**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *yat* | 01.0030 | *yatate* | strive | aim: D / L / infinitive | *yatiṣye vaḥ sakhīpratyānayanāya* "I shall try to bring your friend back" | noun yatna + L | [Ap §65][Ap]; [Sp §89][Sp]; [Sp §146][Sp] |
| *śak* | 05.0017 | *śaknoti* | be able | action: infinitive (D of action noun) | *kathā kṣatriyasyākarṣaṇāyāśakat* "the tale was able to win over the warrior" | śakta "a match for" D / G; "able to" L | [Sp §90][Sp]; [Sp §146][Sp] |
| *pra-vṛt* | 01.0862 | *pravartate* | set about | action: D | *prāvartata śapathāya* "set about swearing an oath" | — | [Sp §90][Sp] |
| *upa-kram* | 01.0545 | *upakramate* | begin | action: D (inf.) | *citādhirohaṇāyopakramiṣyase* "you shall begin to mount the pyre" | — | [Sp §90][Sp] |
| *vy-ava-so* | 04.0042 | *vyavasyati* | resolve | action: D (inf.) | *tena jīvotsargāya vyavasitam* "he resolved to give up his life" | — | [Sp §90][Sp] |
| *saṃ-nah* | 04.0062 | *saṃnahyate* | arm oneself for | aim: D | *yuddhāya saṃnahyate* "arms for battle" | — | [K 1.4.32][K]; [Ap §60][Ap] |
| *lū* | 09.0016 | *lunāti* | cut | thing: A; tool: I; wage: I | *dātreṇa lunāti* "cuts with a sickle"; *vetanena dhānyaṃ lunāti* "reaps for wages" | — | [K 1.4.42][K]; [SK 2.3.36][SK] |

**Causatives with their own frame**

| Verb | Root | Form | Meaning | Frame | Example | Prefix or other change | Source |
|---|---|---|---|---|---|---|---|
| *darśaya (dṛś caus.)* | 01.1143 | *darśayati* | show | thing: A; person: A by rule / D / G° (ātm. A / I) | *darśayati hariṃ bhaktān; pratyabhijñānaratnaṃ ca rāmāyādarśayat kṛtī* (D, Ragh. 12.64) | D and G of the person are commoner in literature | [SK 1.4.52][SK]; [Ap §45][Ap]; [Sp §51][Sp] |
| *śrāvaya (śru caus.)* | 01.1092 | *śrāvayati* | make hear, recite to | thing: A; person: A / D / G° | *aśrāvayat pariṣadān kathām* "made the assembly hear the tale" | — | [Ka §808][Ka]; [Sp §51][Sp] |
| *gamaya (gam caus.)* | 01.1137 | *gamayati* | make go | goer: A; goal: A | *gamayati māṇavakaṃ grāmam* "sends the boy to the village" | second causer adds I | [K 1.4.52][K] |
| *bodhaya (budh caus.)* | 01.0994 | *bodhayati* | make know | knower: A; content: A | *bodhayati māṇavakaṃ dharmam* "teaches the boy his duty" | passive: either object → N | [K 1.4.52][K]; [Ap §47][Ap] |
| *bhojaya (bhuj caus.)* | 07.0017 | *bhojayati* | feed | eater: A; food: A | *bhojayati māṇavakam odanam* "feeds the boy rice" | but ad, khād caus.: eater I | [K 1.4.52][K] |
| *khādaya / ādaya* | 01.0051 | *khādayati / ādayate* | make eat | eater: I; food: A | *khādayaty annaṃ baṭunā* "makes the boy eat food" | exception to the eating rule | [SK 1.4.52][SK] |
| *āsaya (ās caus.)* | 02.0011 | *āsayati* | seat | sitter: A | *āsayati devadattam* "makes Devadatta sit" | all truly intransitive roots likewise | [K 1.4.52][K] |
| *pācaya (pac caus.)* | 01.1151 | *pācayati* | have cooked by | cook: I; food: A | *pācayaty odanaṃ devadattena* "has rice cooked by Devadatta" | default pattern for transitive roots | [K 1.4.52][K] |
| *kāraya / hāraya* | 08.0010 | *kārayati / hārayati* | have made / carried by | worker: A / I; thing: A | *kārayati bhṛtyaṃ / bhṛtyena kaṭam* "has the servant make a mat" | — | [K 1.4.53][K]; [Ka §809][Ka] |
| *smāraya (smṛ caus.)* | 01.1082 | *smārayati* | remind | person: I by rule; A when "with regret"; thing: A | *smārayati devadattena; candraguptadoṣā atikrāntapārthivaguṇān smārayanti prakṛtīḥ* (A) | — | [SK 1.4.52][SK]; [Ap §45][Ap] |
| *nāyaya / vāhaya* | 01.1049 | *nāyayati / vāhayati* | have led / carried | carrier: I; load: A; (driver as causer: draught animals A) | *vāhayati bhāraṃ bhṛtyena; vāhayati rathaṃ vāhān sūtaḥ* | — | [SK 1.4.52][SK] |
| *abhi-vādaya (ātm.)* | 01.1164 | *abhivādayate* | make salute | saluter: A / I; person saluted: A | *abhivādayate devaṃ bhaktaṃ / bhaktena* "makes the devotee salute the god" | — | [K 1.4.53][K]; [Ap §45][Ap] |

**Statements about groups of verbs**
- Verbs of telling take the hearer in the dative, but Speijer also finds the genitive and *prati* + accusative, and notes that *kathaya, vedaya, ādiś* never take two accusatives — [Speijer §47](https://archive.org/details/SanskritSyntax)
- Prefixes that make an intransitive verb transitive include *anu-, ati-, adhi-, upa-, prati-, abhi-, ava-, ā-*: *anu-gam, ati-kram, adhi-śī, upa-jīv, anu-bhū, ava-lamb* — [Speijer §43](https://archive.org/details/SanskritSyntax)
- Verbs of doing good or harm, trusting, forgiving (*upa-kṛ, apa-kṛ, apa-rādh, vi-śvas, kṣam, pra-sad*) take the genitive, with the locative as the competing case; the dative is "rarely, if at all" found — [Speijer §131](https://archive.org/details/SanskritSyntax)
- For *vi-smṛ* "forget" the genitive allowed for *smṛ* is attested only once, in the grammar-poem Bhaṭṭikāvya (17.10); use the accusative — [Speijer §120](https://archive.org/details/SanskritSyntax)
- The genitive with *jas, ni-/pra-han, naṭ, krath, piṣ* "injure" and with *ruj* "afflict" is archaic in practice — [Speijer §121](https://archive.org/details/SanskritSyntax). The rule itself applies only when the object is treated as mere relation; otherwise *cauram ujjāsayati* with accusative is correct — [Kāśikā on 2.3.56](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)

### Inferences
- Verbs where English and Sanskrit put different participants in subject position: *ruc, svad* (thing liked is subject), *as/bhū* + genitive for "have", *prati-bhā* "it occurs to me", *yujyate* "it befits". A translator has to swap roles here, not just pick a case.
- Suggested machine-readable fields, given what the rows need: root id, prefix list, voice (active / middle / causative / passive), sense, one slot per participant with an ordered list of cases, a status per case (rule, attested, Vedic), example, source.
- Where a row shows `D (G°)`, the dative is the safe choice for generated text: every authority accepts it, and Apte warns against the genitive (section 9).

### Gaps
- *asūya* and *daṇḍ* were not found in the local dhātupāṭha by search. *asūya* is a denominative and *daṇḍ* is normally counted in class 10; both points are from general knowledge, not from a source opened here.
- Rows marked "(listed …)" or "(stated …)" lack an example sentence.
- Ordinary transitive verbs that only take an accusative object (*tyaj, labh, stu, vand, nind* and the like) are left out: they follow the default of 2.3.2, and no source read here lists them separately.
- The table is not frequency-ranked. No treebank count of case frames was made, and the Saṃsādhanī verb-expectancy data was not found as an open file.

## 5. Which words demand a case of their own? (upapada-vibhakti)

### Takeaway
About 140 adverbs, postpositions and frozen forms (75 rows below) fix the case of the noun beside them. In prose they normally follow the noun (*tena vinā*, *gṛhaṃ prati*); *ā* "up to" always precedes it. Many also compound with the noun, which avoids the case question.

### Cited Findings

**Accusative**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *prati* | towards, about, per | *gṛhaṃ prati pratasthe* "set out for home"; *varṣaṃ prati* "every year" | most common of all; Ab only for "match" or "in exchange" | [Sp §179][Sp]; [K 1.4.90][K] |
| *anu* | after, along, according to | *japam anu prāvarṣat* "it rained upon the prayer" | also "inferior to": *anu hariṃ surāḥ*; Ab in epic | [SK 2.3.8][SK]; [Sp §164][Sp]; [Ap §37][Ap] |
| *abhi* | towards, before | *harim abhi vartate* "turns towards Hari" | grammarians' example | [SK 1.4.91][SK] |
| *pari* | towards, around | *vṛkṣaṃ pari vidyotate* | "except": Ab | [K 1.4.90][K] |
| *upa* | inferior to | *upa hariṃ surāḥ* "the gods are below Hari" | "in excess of": L, *upa khāryāṃ droṇaḥ* | [SK 1.4.87][SK]; [K 2.3.9][K] |
| *ati* | beyond, superior to | *ati devān kṛṣṇaḥ* | — | [SK 1.4.95][SK] |
| *antarā* | between | *antarā tvāṃ ca māṃ ca kamaṇḍaluḥ* "the pot is between you and me" | *ca* repeated; G occasionally | [K 2.3.4][K]; [Sp §166][Sp] |
| *antareṇa* | without; between; concerning | *antareṇa puruṣakāraṃ na kiṃcil labhyate* "without effort nothing is gained"; *bhavantam antareṇa* "about you" | G occasionally | [K 2.3.4][K]; [Ap §35][Ap]; [Sp §166][Sp] |
| *abhitaḥ, paritaḥ* | around | *parijano rājānam abhitaḥ sthitaḥ* "the attendants stood round the king"; *vedīṃ paritaḥ* | — | [Ap §34][Ap]; [K 2.3.2][K] |
| *samayā, nikaṣā* | near | *grāmaṃ samayā, nikaṣā* | — | [K 2.3.2][K]; [Ap §34][Ap] |
| *ubhayataḥ* | on both sides | *ubhayataḥ kṛṣṇaṃ gopāḥ* | — | [Ap §33][Ap]; [K 2.3.2][K] |
| *sarvataḥ, samantataḥ* | on all sides | *sarvataḥ kṛṣṇam* | *samantāt* takes G; G rare with *abhitaḥ, samantataḥ* | [Ap §33][Ap]; [Sp §186][Sp] |
| *upary upari, adhy adhi, adho 'dhaḥ* | just above, just over, just below | *upary upari grāmam* | G when nearness is not meant: *upary upari sarveṣām* "high above all" | [K 2.3.2][K]; [Ap §33][Ap] |
| *dhik* | shame on | *dhig devadattam* | N and vocative also occur | [K 2.3.2][K]; [Ap §33][Ap] |
| *hā* | alas for | *hā devadattam*; *hā bhagavaty arundhati* (vocative) | — | [K 2.3.2][K]; [Ap §34][Ap] |
| *yāvat* | as far as, until; during | *svagṛhaṃ yāvat* "as far as his house"; *prabhūtavarṣāṇi yāvat* "for many years" | Ab sometimes: *yāvat sūryodayāt* | [Sp §169][Sp] |
| *dakṣiṇena, uttareṇa* | to the south, north of | *dakṣiṇena vṛkṣavāṭikām* "south of the grove" | or G | [SK 2.3.31][SK]; [Ap §112][Ap] |
| *madhyena* | through the middle of | *drumajālāni madhyena jagāma* | — | [Sp §167][Sp] |
| *pareṇa* | beyond, past (space) | *pareṇa himavantam* "beyond the Himālaya" | time: Ab | [Sp §173][Sp] |
| *abhimukham, saṃmukham* | facing, towards | *svapurābhimukhaḥ pratasthe* | A or G when not compounded | [Sp §199][Sp] |
| *uddiśya* | aiming at, for | *svagṛham uddiśya prapalāyitaḥ* "fled towards home" | gerund used as preposition | [Sp §200][Sp] |
| *adhikṛtya, puraskṛtya* | about | *śakuntalām adhikṛtya bravīmi* "I am speaking of Śakuntalā" | gerund | [Sp §201][Sp] |
| *muktvā, varjayitvā, parityajya* | except | *dharmaṃ muktvā nānyā gatir asti* "there is no way but dharma" | gerund | [Sp §202][Sp] |
| *ādāya, gṛhītvā* | with (carrying) | *kuśān ādāya* "with kuśa grass" | gerund | [Sp §202][Sp] |

**Instrumental**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *saha, sākam, sārdham, samam* | together with | *putreṇa sahāgataḥ pitā* | may be left out: I alone can mean "with" | [SK 2.3.19][SK]; [Ap §58][Ap]; [Sp §184][Sp] |
| *alam* | enough of, no more | *alam ativistareṇa* "enough of prolixity" | also + gerund: *alam anyathā gṛhītvā* "do not misunderstand"; "match for": D | [Ap §57][Ap] |
| *kṛtam* | away with, enough of | *kṛtam aśvena* "away with the horse" | — | [Ap §57][Ap] |
| *kim, kāryam, arthaḥ, prayojanam, guṇaḥ* | what use, need | *devapādānāṃ sevakair na prayojanam* "Your Majesty has no need of servants" | thing I, person G | [Ap §59][Ap] |
| *vinā* | without | *ahaṃ tvayā vinā nātra vastuṃ śaknomi* "I cannot live here without you" | or A, or Ab; usually after its noun in prose | [Sp §182][Sp]; [SK 2.3.32][SK] |
| *pṛthak, nānā* | apart from | *pṛthag devadattena* | or Ab, A; Speijer found only Ab with *pṛthak*, nothing with *nānā* | [K 2.3.32][K]; [Sp §182][Sp] |

**Dative**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *namaḥ* | homage to | *haraye namaḥ* | *namas-kṛ*: A | [SK 2.3.16][SK] |
| *svasti* | well-being to | *svasti prajābhyaḥ* | — | [K 2.3.16][K] |
| *svāhā, svadhā, vaṣaṭ* | ritual calls | *agnaye svāhā, pitṛbhyaḥ svadhā, indrāya vaṣaṭ* | — | [SK 2.3.16][SK] |
| *alam, prabhu, samartha, śakta* | a match for | *daityebhyo harir alam* | *prabhu* etc. also G | [SK 2.3.16][SK] |
| *svāgatam* | welcome to | *svāgataṃ devyai* | — | [Ap §67][Ap] |
| *hitam, sukham* | good for, pleasant for | *brāhmaṇāya hitam* | *hita* also L, G | [Ap §66][Ap] |

**Ablative**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *ā* | up to; from | *ā kailāsāt* "as far as Kailāsa"; *ā mūlāt* "from the start" | always before the noun; or compounded: *āmaraṇam* | [Sp §168][Sp]; [Ap §84][Ap] |
| *prabhṛti, ārabhya* | since, starting from | *śaiśavāt prabhṛti* "since childhood"; *prathamāvalokadivasād ārabhya* "since the day of first seeing" | also with adverbs: *adya prabhṛti, tataḥ prabhṛti* | [Ap §82][Ap]; [Sp §170][Sp]; [SK 2.3.29][SK] |
| *bahiḥ* | outside | *purād bahiḥ* "outside the town" | G once (Daś. 77) | [Ap §82][Ap]; [Sp §181][Sp] |
| *ūrdhvam* | after | *ūrdhvaṃ mriye muhūrtāt* "I shall die in a moment" | "above" is rare | [Ap §82][Ap]; [Sp §174][Sp] |
| *anantaram* | immediately after | *pāṇipīḍanavidher anantaram* "right after the wedding" | often compounded: *tadanantaram* | [Ap §82][Ap]; [Sp §174][Sp] |
| *param, parataḥ, pareṇa* | after (time) | *asmāt param* "after this"; *muhūrtāt parataḥ* | G occasionally | [Ap §82][Ap]; [Sp §173][Sp] |
| *prāk, pūrvam* | before (time) | *abhigamanāt pūrvam* "before approaching"; *prāṅ nābhivardhanāt* | usual way to say "before" in time | [Sp §178][Sp]; [Ap §81][Ap] |
| *arvāk* | before, on this side of | *arvāk tryabdāt* "before three years" | — | [Sp §173][Sp] |
| *prāk, pratyak, udak* (place) | east, west, north of | *prāk pratyag vā grāmāt* | — | [SK 2.3.29][SK]; [Ap §81][Ap] |
| *dakṣiṇā, uttarā, dakṣiṇāhi, uttarāhi* | in the south, north of | *dakṣiṇā grāmāt* | — | [K 2.3.29][K] |
| *pūrva, uttara, para* | earlier, later, north of | *grāmāt pūrvaḥ*; *caitrāt pūrvaḥ phālgunaḥ* "Phālguna precedes Caitra" | part of a whole: G, *pūrvaṃ kāyasya* | [SK 2.3.29][SK] |
| *anya, bhinna, itara, vilakṣaṇa* | other than, different from | *anyo devadattāt* | — | [K 2.3.29][K] |
| *ṛte* | without, except | *kālidāsād ṛte* "except Kālidāsa" | A sometimes, mainly epic | [Sp §183][Sp]; [K 2.3.29][K] |
| *anyatra* | except | *anyatrānnāt* "except in food" | — | [Sp §183][Sp] |
| *ārāt* | near or far from | *ārād devadattāt* | overrides 2.3.34 | [K 2.3.29][K] |
| *apa, pari* | except, outside of | *apa trigartebhyo vṛṣṭo devaḥ* "it rained except in Trigarta" | grammarians' example | [K 2.3.10][K] |
| *prati* | match for; in exchange for | *pradyumnaḥ kṛṣṇāt prati*; *tilebhyaḥ prati yacchati māṣān* | Speijer found one literary case; literature uses A | [SK 2.3.11][SK]; [Sp §180][Sp] |

**Genitive**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *upari, upariṣṭāt* | above, on; after; about | *gatam upari ghanānām* "going above the clouds" | L, Ab, A occasionally; *upari* also with anger, dislike "at" | [Ap §112][Ap]; [Sp §171][Sp]; [Sp §172][Sp] |
| *adhaḥ, adhastāt* | under | *tarūṇām adhaḥ* "under the trees" | Ab sometimes: *vṛkṣād adhaḥ* | [Ap §112][Ap]; [Sp §163][Sp] |
| *puraḥ, purataḥ, purastāt, agre, agrataḥ* | in front of, in the presence of | *pituḥ puraḥ* "before his father"; *tasyā agre* | in time also G, but *prāk/pūrvam* + Ab is usual | [Ap §112][Ap]; [Sp §176][Sp]; [Sp §178][Sp] |
| *paścāt* | behind, after | *mama paścāt* "after me" | space and rank mostly | [Sp §175][Sp]; [Ap §112][Ap] |
| *pṛṣṭhataḥ, parokṣam* | behind the back of | *putrasya parokṣam* "without her son's knowledge" | — | [Sp §177][Sp] |
| *samakṣam, pratyakṣam* | in the sight of | *rājñaḥ samakṣam* "in the king's presence" | — | [Ap §116][Ap]; [Sp §177][Sp] |
| *dakṣiṇataḥ, uttarataḥ* | to the south, north of | *grāmasya dakṣiṇataḥ* | — | [K 2.3.30][K] |
| *samīpe, antike, sakāśe, saṃnidhau, pārśve, nikaṭe* | near; to (a person) | *citrāṅgasamīpe gataḥ* "went to Citrāṅga" | A or L = to; Ab (*sakāśāt*) = from; L = near | [Sp §188][Sp]; [Ap §112][Ap] |
| *sakāśāt* | from (a person) | *mātāpitror … antikāt* "from his parents" | with ask, receive, buy, learn | [Sp §189][Sp] |
| *dūram, dūrāt, dūre* | far from | *vanasya dūre* | or Ab | [SK 2.3.36][SK]; [K 2.3.34][K] |
| *madhye, antare, madhyāt* | in the middle of, among | *eteṣāṃ madhye kecit* "some of these" | — | [Ap §104][Ap]; [Sp §190][Sp]; [Sp §191][Sp] |
| *pāre* | on the far side of | *gaṅgāyāḥ pāre* | — | [Ka §862][Ka] |
| *kṛte* | for the sake of | *amīṣāṃ prāṇānāṃ kṛte* "for this life's sake" | often compounded | [Ap §116][Ap]; [Sp §193][Sp] |
| *hetoḥ* | because of | *alpasya hetoḥ* "for a trifle" | with a pronoun: *kasya hetoḥ* or *kena hetunā* | [Sp §193][Sp]; [SK 2.3.27][SK] |
| *artham, arthāya, arthe* | for | *jalārtham* "for water" | almost always compounded | [Sp §193][Sp] |
| *nimittam, nimittena, kāraṇāt* | because of | *tava kāraṇāt* "for your sake" | — | [Sp §193][Sp] |
| *samantāt* | all around | *tasya nyagrodhasya samantāt* | — | [Sp §186][Sp] |
| *vaśāt, balāt, dvāreṇa, mukhena, anusāreṇa* | by force of, by means of, according to | *svamatyanusāreṇa* "in my opinion" | mostly compounded | [Sp §195][Sp]; [Sp §196][Sp] |
| *dviḥ, triḥ, -kṛtvaḥ* | twice, thrice, n times in | *dvir ahnaḥ* "twice a day" | — | [Ap §114][Ap]; [K 2.3.64][K] |

**Locative**

| Word | Meaning | Example | Notes | Source |
|---|---|---|---|---|
| *antar* | inside | *antarveśmani* "inside the house" | often compounded; G occasionally | [Sp §165][Sp] |
| *adhi* (lordship) | under the rule of; ruling | *adhi pañcāleṣu brahmadattaḥ* | either owner or owned takes L | [K 1.4.97][K]; [K 2.3.9][K] |
| *upa* (excess) | more than | *upa khāryāṃ droṇaḥ* "a droṇa over a khārī" | — | [K 2.3.9][K] |

**Prefixes standing alone that do not change the case**
- *adhi* and *pari* when meaningless (*kuto 'dhyāgacchati* "where does he come from?"), *su* in praise (*susiktam*), *api* in five senses ("a drop of", possibility, permission, blame, addition), and optionally *adhi* with *kṛ*. They are named karmapravacanīya mainly for sound and accent effects — [Kāśikā on 1.4.93](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Siddhāntakaumudī on 1.4.94](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt); [Kāśikā on 1.4.96](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt); [Siddhāntakaumudī on 1.4.98](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)

**Cause words in any case**
- A vārttika lets *nimitta, kāraṇa, hetu, prayojana* appear with a pronoun in any case: *kiṃ nimittam, kena nimittena, kasmai nimittāya vasati* — [Kāśikā on 2.3.27](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). Without a pronoun, nominative and accusative are not used — [Siddhāntakaumudī on 2.3.27](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt)
- Apte limits this for real usage: *kena nimittena / kāraṇena / hetunā* and *kasmān nimittāt / kāraṇāt / hetoḥ* are usual; *ko hetuḥ vasasi* is not said; *kiṃnimittam, kiṃprayojanam, kimartham* are common — [Apte §108](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)

### Inferences
- For generated prose, prefer the word-and-case pairs attested in both a grammar and literature: *prati* A, *vinā* I, *saha* I, *prabhṛti* Ab, *anantaram* Ab, *prāk* Ab, *bahiḥ* Ab, *ṛte* Ab, *upari* G, *adhaḥ* G, *purataḥ* G, *samīpe* G, *madhye* G, *kṛte* G. Leave *apa, pari, upa, abhi, ati, su, api, nānā* as separate case-governing words out of the output; the sources illustrate them almost only with made-up examples.

### Gaps
- The accusative with *vinā* comes from splitting the sūtra according to the Kāśikā, but from carrying a word over from earlier rules according to the Kaumudī. The result is the same — both explanations are at 2.3.32 in the files linked above.
- Speijer's one Mahābhārata example of *prati* + ablative was taken by him from a dictionary, and was not checked in the epic itself.

## 6. Which adjectives govern a case?

### Takeaway
Most adjectives that need a complement take the genitive or the locative. Likeness takes instrumental or genitive, fullness and lack take instrumental, "good for" and "a match for" take dative, "other than" takes ablative.

### Cited Findings

| Adjective | Meaning | Case | Example | Source |
|---|---|---|---|---|
| *priya, vallabha* | dear to | G | *prakṛtyaiva priyā sītā rāmasyāsīt* "Sītā was by nature dear to Rāma" | [Ap §106][Ap]; [Sp §129][Sp] |
| *vipriya, anukūla, pratikūla* | unpleasant, favourable, adverse to | G | *ātmanaḥ pratikūlāni pareṣāṃ na samācaret* "do not do to others what is unpleasant to yourself" | [Sp §129][Sp] |
| *sadṛśa, tulya, sama, samāna* | like, equal to | I / G | *tulyo devadattena / devadattasya* | [K 2.3.72][K]; [Ap §117][Ap]; [Sp §61][Sp] |
| *tulā, upamā* (nouns) | comparison | G by rule; I in the poets | *kṛṣṇasya tulā nāsti*; *nabhasā tulāṃ samāruroha* (Ragh. 8.15) | [K 2.3.72][K]; [Ap §117][Ap]; [Ka §860][Ka] |
| *anurūpa, sadṛśa, ucita, yogya* | worthy of, fitting | G | *naitad anurūpaṃ bhavataḥ* "this is not worthy of you" | [Ap §117][Ap]; [Sp §129][Sp] |
| *yukta, upapanna* | fit for, proper in | L (G) | *yuktarūpam idaṃ tvayi* "this befits you"; *upapannam idaṃ viśeṣaṇaṃ vāyoḥ* (G) | [Ap §96][Ap]; [Sp §129][Sp] |
| *yukta, sahita, samāyukta, sanātha* | endowed with | I | *samāyukto 'py arthaiḥ* "though possessed of wealth" | [Ka §818][Ka]; [Sp §198][Sp] |
| *hīna, rahita, viyukta* | without | I (Ab) | *arthena hīnaḥ* "without money" | [Ka §818][Ka]; [Sp §62][Sp] |
| *hīna, adhika* + point of comparison | inferior, superior to someone | Ab, with the respect in I | *ayam aparasmād balena hīno 'dhiko vā* "he is weaker or stronger than the other" | [Ka §863][Ka] |
| *adhika* | more than | Ab / L; G and I attested | *loke lokād vādhiko hariḥ* | [SK 2.3.7][SK]; [Ka §863][Ka] |
| *pūrṇa* | full of | I / G | *pūrayati* frame, section 4 | [Sp §123][Sp]; [Sp §124][Sp] |
| *tṛpta* | sated with | G / I | *phalānāṃ tṛptaḥ* | [SK 2.3.50][SK]; [Sp §123][Sp] |
| *samartha, prabhu, śakta, paryāpta* | a match for, sufficient for | D / G | *śakto mallo mallāya*; *prabhur bubhūṣur bhuvanatrayasya* (G) | [K 2.3.16][K]; [SK 2.3.16][SK] |
| *śakta, asamartha* | able, unable to | L | (stated without a recorded example) | [Sp §146][Sp] |
| *hita* | good for | D; L and G also | *hitam āmayāvine* "good for a sick man" | [Ap §66][Ap] |
| *sukha, bhadra, kuśala, āyuṣya* in blessings | welfare to | D / G | *kuśalaṃ devadattāya bhūyāt* | [K 2.3.73][K] |
| *kuśala, nipuṇa, paṭu, pravīṇa, paṇḍita, śauṇḍa* | skilled in | L | *rāmo 'kṣadyūte nipuṇaḥ* "Rāma is good at dice" | [Ap §100][Ap] |
| *kuśala, āyukta* in sense of devotion | devoted to | L / G | *kuśalaḥ kaṭakaraṇe / kaṭakaraṇasya* | [K 2.3.40][K] |
| *dhūrta, kitava* | rogue at | L | (listed) | [Ap §100][Ap] |
| *vyāpṛta, āsakta, vyagra, tatpara* | busy with, intent on | L | *gṛhakarmaṇi vyāpṛtā* "busy with housework" | [Ap §100][Ap] |
| *prasita, utsuka* | eager for | L / I | *nidrāyāṃ / nidrayā utsukaḥ* | [K 2.3.44][K]; [Ap §100][Ap] |
| *sādhu, asādhu* | good, bad towards | L; *prati, pari, anu* + A | *mātari sādhuḥ*; *sādhur devadatto mātaraṃ prati* | [K 2.3.43][K] |
| *anurakta* | devoted to | L; A occasionally | *deve candragupte dṛḍham anuraktāḥ prakṛtayaḥ* "the subjects are firmly loyal to Candragupta" | [Ap §94][Ap] |
| *rata, nirata, bhakta* | delighting in, devoted to | L | (listed) | [Sp §148][Sp] |
| *adhītin, gṛhītin* | well read in, having mastered | L | *adhītī caturṣv āmnāyeṣu* "versed in the four Vedas" | [Ap §99][Ap] |
| *abhijña, anabhijña, kovida* | knowing, ignorant of | G; L sometimes | *anabhijño guṇānām* "not appreciating merits"; *kathāyām abhijñaḥ* | [Ap §113][Ap]; [Sp §124][Sp] |
| *svāmin, īśvara, adhipati, dāyāda, sākṣin, pratibhū, prasūta* | owner, lord, heir, witness, surety, born for | G / L | *gavāṃ / goṣu svāmī* | [K 2.3.39][K] |
| *āyatta* | dependent on | G | (listed) | [Sp §124][Sp] |
| *ucita* (accustomed to) | used to | G | (listed) | [Sp §124][Sp] |
| *anagha, anṛṇa* | guiltless towards, free of debt to | G | *pitṝṇām anṛṇaḥ* "quit of his debt to the ancestors" | [Sp §129][Sp] |
| *anya, itara, bhinna, para* | other than | Ab | *kṛṣṇād anyaḥ* | [Ap §81][Ap] |
| *anūna* | not inferior to | Ab | *caitrarathād anūne vṛndāvane* "in Vṛndāvana, no less than Caitraratha" | [Ap §74][Ap] |
| comparative in *-tara, -īyas* | more … than | Ab; I rarely | *satyād apy anṛtaṃ śreyaḥ* "falsehood is better even than truth"; *ko nu svantataro mayā* (I) | [Ap §74][Ap]; [Ka §863][Ka] |
| superlative | most … of | G / L | *dvijānāṃ brāhmaṇaḥ śreṣṭhaḥ* | [Ap §104][Ap]; [SK 2.3.41][SK] |
| ordinals, *anyatara, anyatama* | nth, one of | G | *tayos tṛtīyā* "third with those two" | [Ap §104][Ap] |
| *sukara, duṣkara, sulabha, durlabha* | easy, hard (for someone) | I by rule; G often | *īṣatkaraḥ kaṭo bhavatā*; *neyaṃ mama mahī durlabhā* "this earth is not hard for me to win" (G) | [K 2.3.69][K]; [Sp §129][Sp] |
| *dūra, vidūra, āsanna, antika* | far from, close to | Ab / G | *pratyāsanno mādhavīmaṇḍapasya* "close to the Mādhavī bower" (G) | [Ka §849][Ka]; [K 2.3.34][K] |
| *vimukha* | averse to | G | *ka evaṃ vimukho 'smākam* "who is so averse to us?" | [Sp §129][Sp] |
| *kāmuka* | lusting after | G, though other *-uka* words take A | *lakṣmyāḥ kāmukaḥ* | [SK 2.3.69][SK] |
| *-u* desideratives (*didṛkṣu, cikīrṣu*) | wanting to | A | *hariṃ didṛkṣuḥ* | [SK 2.3.69][SK] |

- Material and identity are not genitive in Sanskrit. "A pot of gold" is *hemapātram* or *haimaṃ pātram*, not *hemnaḥ pātram*; "in the month of Vaiśākha" is *vaiśākhe māse*; "the town of Bombay" is *muṃbāpurī* — [Apte §102](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)

### Inferences
- *yukta* and *śakta* have two senses with different cases: "endowed with" takes I and "fit" takes L or G; "a match for" takes D and "able to" takes L. The lexicon needs one entry per sense.

### Gaps
- Rows marked "(listed)" were read as members of a list, without a recorded example.

## 7. How do the locative and genitive absolutes work?

### Takeaway
A participle and its own subject, both in the locative, state the time or circumstance of the main action; the genitive does the same with an added sense of "in spite of". The subject of the absolute must differ from the subject of the main clause, and the safest prose does not mention it in the main clause at all.

### Cited Findings

**Formation**
- Rule 2.3.37: when one action marks the time of another, the thing connected with the first action takes the locative: *goṣu duhyamānāsu gataḥ* "he left while the cows were being milked"; *dugdhāsv āgataḥ* "he came when they had been milked" — [Kāśikā on 2.3.37](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt)
- The participle agrees with its subject in gender and number, and both stand in the same case — [Apte §120](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- The inner clause keeps its own cases: *kapibhir gṛhītāyāṃ laṅkāyāṃ rāmo 'yodhyāṃ nivavṛte* (passive, agent in I) or *kapiṣu laṅkāṃ gṛhītavatsu …* (active, object in A) "after the monkeys had taken Laṅkā, Rāma returned to Ayodhyā" — [Apte §120](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- Tense comes from the participle. The Saṃsādhanī guidelines tag three relations: earlier action with *-ta*, simultaneous with *śatṛ/śānac*, later with the future participle (*dhokṣyamāṇāsu*) — [Saṃsādhanī guidelines, bhāvalakṣaṇasaptamī](https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf)
- "Being" is left out, so two nouns or a noun and an adjective are enough: *nāthe kutas tvayy aśubhaṃ prajānām* "with you as lord, how could ill befall the people?" (Ragh. 5.13) — [Apte §123](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925). A redundant *sati* may also be added: *tathā kṛte sati* — [Whitney §303](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV)
- The subject may be an indeclinable or missing: *evaṃ gate* "this being so", *tathānuṣṭhite* "this done" — [Apte §124](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); *evaṃ sati* — [Speijer §368](https://archive.org/details/SanskritSyntax); *varṣati* "when it rains" — [Whitney §303](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV)
- "As soon as": add *eva* to the locative, or *-mātra* to the participle: *praviṣṭamātra eva tatrabhavati nirupaplavāni naḥ karmāṇi saṃvṛttāni* "no sooner had he stepped in than our rites were free of trouble" — [Apte §124](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §880](https://archive.org/details/highersanskritgr00kaleuoft)

**Meanings**
- Locative absolute: time, manner, cause, condition, concession. *kaḥ paurave vasumatīṃ śāsati avinayam ācarati* "who misbehaves while a Paurava rules the earth?"; *vacasy avasite tasmin* "when that speech was finished" — [Apte §121](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Speijer §365](https://archive.org/details/SanskritSyntax)
- Rule 2.3.38: genitive or locative when the action is done with disregard: *rudataḥ / rudati prāvrājīt* "he left home as a monk though (his family) wept" — [Kāśikā on 2.3.38](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). For this sense the genitive is the commoner of the two — [Kale §880](https://archive.org/details/highersanskritgr00kaleuoft)
- Genitive with disregard: *nandāḥ paśava iva hatāḥ paśyato rākṣasasya* "the Nandas were slaughtered like cattle while Rākṣasa looked on"; *paśyato 'pi me śyenenāpahṛtaḥ śiśuḥ* "a hawk carried off the child before my very eyes" — [Apte §122](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- Genitive with no disregard, only "while": *evaṃ tayoḥ parasparaṃ vadatoḥ sa rājā śayanam āsādya prasuptaḥ* "while the two were talking, the king went to bed and slept" — [Apte §123](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §879](https://archive.org/details/highersanskritgr00kaleuoft)

**Limits on the genitive absolute**
- Whitney: its subject is always a living being, and the participle is usually one of seeing, hearing or speaking. Disregard is often present, "though not prevailingly" — [Whitney §300](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV)
- Speijer (following de Saussure): the participle is durative, usually present, and the subject is a person; it is mostly found in set phrases; it is rare in older texts — [Speijer §369](https://archive.org/details/SanskritSyntax)
- Speijer separates a half-absolute genitive that still depends on a noun in the main clause: *evaṃ cintayatas tasya …* "as he was thinking thus, (his) …" — [Speijer §370](https://archive.org/details/SanskritSyntax)

**When not to use an absolute**
- Same subject in both clauses: use the gerund. *laṅkāṃ gṛhītvā rāmo 'yodhyāṃ nivavṛte* "having taken Laṅkā, Rāma returned" — [Apte §120](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §877](https://archive.org/details/highersanskritgr00kaleuoft)
- The participial noun has another role in the main clause: give it that case. Not *āgateṣu vipreṣu tebhyo dakṣiṇāṃ dehi* but *āgatebhyo viprebhyo dakṣiṇāṃ dehi* "give the fee to the brahmins who have come"; not *goṣu duhyamānāsu tā jalam apāyayat* but *duhyamānā gā jalam apāyayat* "he watered the cows being milked" — [Apte §125](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)
- A genitive reference back is fine: *mṛte 'smin rājñi tasya putro rājyam adhigamiṣyati* "when this king dies, his son will get the kingdom" — [Apte §125](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925)

**Disagreements**
- Repetition of the subject. Apte says the grammarians are silent, infers the ban from the definition and from the best authors, and admits counter-instances — [Apte §125](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925). Speijer says there is "no hindrance" to an absolute whose noun recurs in the main clause, and cites the Pañcatantra and Kathāsaritsāgara — [Speijer §371](https://archive.org/details/SanskritSyntax)
- Meaning of the genitive. The Kāśikā limits it to disregard — [Kāśikā on 2.3.38](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt). Whitney, Speijer, Apte and Kale all record plain "while" — [Whitney §300](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV); [Speijer §369](https://archive.org/details/SanskritSyntax); [Apte §123](https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925); [Kale §879](https://archive.org/details/highersanskritgr00kaleuoft)

### Inferences
- Choice procedure: same subject → gerund. Different subject, noun needed elsewhere in the clause (other than as a possessor) → participle in the needed case. Otherwise → locative absolute. Use the genitive only for an animate onlooker with a present participle and the sense "under the very eyes of, despite".
- The conflict between Apte and Speijer is one of style, not grammar. Following Apte is always acceptable to both.

### Gaps
- Speijer's absolutes chapter was read for its rules; examples credited to him here are only the fixed phrases.

## 8. How do English prepositions map to Sanskrit?

### Takeaway
No English preposition has one Sanskrit equivalent. Ask what the noun *does* (goal, recipient, tool, companion, cause, time span, topic); the tables give the case or word for each answer.

### Cited Findings

Each row cites the source of the Sanskrit construction. The English label is the source's own translation where it gives one, and otherwise mine.

**In, on, at, by (place and time)**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| in, on, at | place | L | *kaṭe āste* "sits on the mat" | [K 2.3.36][K] |
| at, by | near, not touching | L; or *samīpe, antike* + G | *tava dvāri* "at your door" | [Sp §133][Sp]; [Sp §188][Sp] |
| in, on | verb is *adhi-śī, adhi-sthā, adhi-ās, upa-vas* … | A | *parvatam adhyāste* "sits on the mountain" | [K 1.4.46][K]; [K 1.4.48][K] |
| at, in, on | time when | L | *rātrau śete* "sleeps at night" | [K 2.3.64][K] |
| in (three days) | finished within | I | *māsenānuvāko 'dhītaḥ* | [K 2.3.6][K] |
| in (three days) | after an interval, starting now | L / Ab | *dvyahe / dvyahād bhoktā* | [SK 2.3.7][SK] |
| in (a day), per | "n times a day" | G | *dvir ahno 'dhīte* "studies twice a day" | [K 2.3.64][K] |
| in | manner | I | *sukhena yāti* | [SK 2.3.18][SK] |
| in (voice, virtue) | respect in which one excels or resembles | I (L) | *svareṇa rāmabhadram anuharati* | [Ap §52][Ap] |
| in | skilled in, versed in | L | *adhītī vyākaraṇe* | [K 2.3.36][K] |
| in | trust in | L | *puṃsi viśvasiti* | [Ap §98][Ap] |
| in | blind in, lame in | I | *akṣṇā kāṇaḥ* | [SK 2.3.20][SK] |
| in front of | place | *purataḥ, agre* + G | *pituḥ puraḥ* | [Ap §112][Ap] |

**To, for**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| to | goal of real motion | A or D | *grāmaṃ / grāmāya gacchati* | [K 2.3.12][K] |
| to | goal in thought, or state reached | A only | *manasā hariṃ vrajati* | [SK 2.3.12][SK] |
| to, onto, into | end point of falling, throwing, putting | L | *papāta bhūmau* | [Sp §134][Sp] |
| to | a person one goes or is brought to | *samīpam / samīpe, antikam, sakāśam* + G | *mama pitroḥ saṃnidhim anaiṣam* "I took him to my parents" | [Sp §188][Sp] |
| to | recipient of giving, telling, sending | D | *viprāya gāṃ dadāti* | [SK 2.3.13][SK]; [Ap §68][Ap] |
| to | person taught or asked | A | *māṇavakaṃ dharmaṃ brūte* | [K 1.4.51][K] |
| to (it seems to me) | *prati-bhā* | A, or *prati* + A | *māṃ prati … pratibhāti* | [Sp §179][Sp] |
| to (pleasing to) | *ruc, svad* | D | *devadattāya rocate* | [K 1.4.33][K] |
| to (dear to, like, equal to) | adjective | G; G / I | *priyā rāmasya*; *tulyo devadattena* | [Ap §106][Ap]; [K 2.3.72][K] |
| to (do) | purpose with a verb of motion | infinitive, or D of action noun | *yāgāya yāti* | [SK 2.3.15][SK] |
| up to, as far as | limit | *ā* + Ab; *yāvat* + A | *ā kailāsāt*; *svagṛhaṃ yāvat* | [Ap §84][Ap]; [Sp §169][Sp] |
| for | purpose, use | D; *-artham* | *yūpāya dāru*; *jalārtham* | [Ap §65][Ap]; [Sp §193][Sp] |
| for (fetch) | object of an unspoken verb | D | *phalebhyo yāti* | [Ap §65][Ap] |
| for (a month, a mile) | duration, extent | A | *māsam adhīte* | [K 2.3.5][K] |
| for (a price) | exchange | I | *śatena krītaḥ* | [Ka §817][Ka] |
| for the sake of | motive | *kṛte, hetoḥ* + G | *alpasya hetoḥ* | [Sp §193][Sp]; [Ap §116][Ap] |
| for (the skin) | prize that is part of the victim | L | *carmaṇi dvīpinaṃ hanti* | [K 2.3.36][K] |
| for (you, it is hard) | *duṣkara, sukara* | I by rule, G often | *īṣatkaraḥ kaṭo bhavatā* | [K 2.3.69][K]; [Sp §129][Sp] |
| for (long for) | *spṛh* | D | *puṣpebhyaḥ spṛhayati* | [K 1.4.36][K] |
| enough for, a match for | sufficiency | *alam* + D | *daityebhyo harir alam* | [SK 2.3.16][SK] |

**From, since, until, through, during**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| from | separation, origin, fear, protection | Ab | *grāmād āgacchati* | [K 1.4.24][K] |
| from | a person, with receive, buy, ask, learn | Ab, or *sakāśāt* + G | *upādhyāyād adhīte*; *svāminaḥ sakāśāt* | [K 1.4.29][K]; [Sp §189][Sp] |
| from (hear) | speaker or performer | Ab (instruction) / G | *naṭasya gāthāṃ śṛṇoti* | [K 1.4.29][K]; [Sp §126][Sp] |
| from | cause that is a quality | Ab or I | *jāḍyād / jāḍyena baddhaḥ* | [SK 2.3.25][SK] |
| from … (four miles) | measured distance | Ab, with the measure in N or L | *vanād grāmo yojanam* | [SK 1.4.31][SK] |
| from among | choice | G / L, *madhyāt* | *teṣāṃ madhyāt kākaḥ provāca* "from among them the crow spoke" | [Sp §191][Sp]; [SK 2.3.41][SK] |
| since | starting point in time | *prabhṛti, ārabhya* + Ab; *ā* + Ab | *śaiśavāt prabhṛti* | [Ap §82][Ap]; [Sp §168][Sp] |
| since (it is ten months since …) | time elapsed since an event | noun + participle in G | *adya daśamo māsas tātasyoparatasya* | [Ap §105][Ap] |
| since, as (reason) | circumstance | absolute L | section 7 | [Ka §879][Ka] |
| until | limit | *ā* + Ab; *yāvat* + A | *ā prasavāt* "until the birth" | [Sp §168][Sp]; [Sp §169][Sp] |
| through (a place) | route | I; *madhyena* + A | *katamena mārgeṇa*; *ākāśamārgeṇa* "through the sky" | [Sp §71][Sp]; [Sp §167][Sp]; [Sp §196][Sp] |
| through | means, agency | I; *dvāreṇa, mukhena* | *devīmukhena* "through the queen" | [Sp §196][Sp] |
| through, throughout | whole period | A | *māsam adhīte* | [K 2.3.5][K] |
| during | whole length | A; *yāvat* + A | *prabhūtavarṣāṇi yāvat* | [Sp §169][Sp] |
| during | while something else happens | L absolute | *goṣu duhyamānāsu gataḥ* | [K 2.3.37][K] |

**With, by, without, against**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| with | companion | I + *saha, sārdham, sākam, samam* (or I alone) | *putreṇa sahāgataḥ pitā* | [SK 2.3.19][SK] |
| with | tool | I alone; *saha* with a tool is rare | *paraśunā chinatti* | [K 2.3.18][K]; [Sp §184][Sp] |
| with (matted hair) | mark by which one is known | I | *jaṭābhis tāpasaḥ* | [SK 2.3.21][SK] |
| with (carrying) | thing brought along | *ādāya, gṛhītvā* + A | *vittam ādāya samāyātaḥ* "came with the money" | [Sp §202][Sp] |
| with (filled, joined, endowed) | *pūraya, yuj, yukta* | I | *samāyukto 'py arthaiḥ* | [Ka §818][Ka]; [Sp §60][Sp] |
| with (pleased, content) | cause of feeling | I | *svalpakenāpi tuṣyati* | [Ap §54][Ap] |
| with (angry) | target | D | *haraye krudhyati* | [SK 1.4.37][SK] |
| with (staying with a host) | person's house | L | *gurau vasati* | [Sp §137][Sp] |
| with (you as lord) | attendant circumstance | L absolute | *nāthe tvayi* | [Ap §123][Ap] |
| by | agent of a passive | I | *devadattena kṛtam* | [K 2.3.18][K] |
| by | agent of "approved, honoured, known" in the present | G | *rājñāṃ pūjitaḥ* | [K 2.3.67][K] |
| by | agent of a gerundive | I / G | *bhavatā / bhavataḥ kartavyaḥ* | [K 2.3.71][K] |
| by (chariot, road) | vehicle, route | I | *rathena saṃcarate* | [Ka §817][Ka] |
| by (the hair) | part seized | L | *keśeṣu gṛhītvā* | [Ap §97][Ap] |
| by (nature, birth) | characteristic | I | *prakṛtyā cāruḥ* | [SK 2.3.18][SK] |
| by (I swear by) | oath | I | *bharatena śape* | [Ka §817][Ka] |
| without | absence of a person or thing | *vinā* + I (A, Ab); *antareṇa* + A | *tvayā vinā* | [Sp §182][Sp]; [Ap §35][Ap] |
| without | lacking a possession | *hīna, rahita* + I | *arthena hīnaḥ* | [Ka §818][Ka] |
| except, but for | exclusion | *ṛte, anyatra* + Ab; *muktvā, varjayitvā* + A | *dharmaṃ muktvā* | [Sp §183][Sp]; [Sp §202][Sp] |
| against | fight | I (±*saha*) or A | *yudhyate śatruṇā / śatrum* | [Sp §42][Sp] |
| against | hit, throw | L | *na prahartum anāgasi* | [Ap §97][Ap] |
| against | malice, anger | D; with a prefix A | *haraye druhyati* | [SK 1.4.37][SK]; [SK 1.4.38][SK] |
| against | offence | L (G) | *aparādh* row, section 4 | [Ap §100][Ap] |
| against (protect, guard) | danger | Ab | *caurebhyo rakṣati* | [K 1.4.25][K] |

**Of, about, than, like, as**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| of | possession, relation, part | G | *rājñaḥ puruṣaḥ*; *jalasya binduḥ* "a drop of water" | [SK 2.3.50][SK]; [Ap §104][Ap] |
| of | doer or object of a verbal noun | G | *jagataḥ kartā* | [SK 2.3.65][SK] |
| of | material, quality, name | compound or adjective, not G | *hemapātram; vaiśākhe māse* | [Ap §102][Ap] |
| of (afraid of) | fear | Ab | *caurebhyo bibheti* | [K 1.4.25][K] |
| of (ashamed of) | *lajj* | I | *anena prāgalbhyena lajje* | [Ap §54][Ap] |
| of (best of) | selection | G / L | *nṛṇāṃ śreṣṭhaḥ* | [SK 2.3.41][SK] |
| of (full of) | *pūrṇa* | I / G | — | [Sp §123][Sp] |
| about | topic of speech or thought | *adhikṛtya, uddiśya, prati, antareṇa* + A; *upari* + G; L of *viṣaya* | *śakuntalām adhikṛtya bravīmi* | [Sp §201][Sp]; [Sp §179][Sp]; [Ap §35][Ap]; [Sp §192][Sp] |
| about (speak of a person) | *vad* | G | *mamādoṣasyāpy evaṃ vadati* | [Sp §127][Sp] |
| about (think about) | *cint* | A, or *prati* + A | *sutāṃ prati* | [Sp §42][Sp]; [Sp §179][Sp] |
| than | comparison | Ab | *satyād apy anṛtaṃ śreyaḥ* | [Ap §74][Ap]; [K 2.3.42][K] |
| like | comparison of any two items | *iva* after the standard, both in the same case | "strong like a lion" pattern | [Sp §430][Sp] |
| like | adjective "similar" | *tulya, sadṛśa* + I / G | *tulyo devadattena* | [K 2.3.72][K] |
| like (act like) | same action | suffix *-vat* | *brāhmaṇavat* "like a brahmin" (P. 5.1.115) | [K 5.1.115][K] |
| like (as in Mathurā, as Devadatta's) | L or G standard | suffix *-vat* | *mathurāvat srughne prākāraḥ* "a wall in Srughna like Mathurā's" (P. 5.1.116) | [K 5.1.116][K] |
| as (regard as, make, call) | object predicate | second A; or N + *iti* | *jānāmi tvāṃ prakṛtipuruṣam* | [Ap §29][Ap]; [Wh §268][Wh] |
| as (choose as husband, install as heir) | office or role | L, or A | *yauvarājye 'bhiṣiktavān* | [Sp §146][Sp] |

**Between, among, under, over, before, after, around**

| English | Deciding condition | Sanskrit | Example | Source |
|---|---|---|---|---|
| between | two places or people | *antarā, antareṇa* + A … *ca* + A *ca*; *madhye* + G | *antarā tvāṃ ca māṃ ca* | [K 2.3.4][K]; [Sp §190][Sp] |
| between (difference) | *antara, viśeṣa* | two G | *āyuṣmataḥ śatakratoś ca viśeṣaḥ* | [Ap §106][Ap] |
| among | selection | G / L | *goṣu kṛṣṇā bahukṣīrā* | [SK 2.3.41][SK] |
| among | situated amid | L; *madhye* + G | *deveṣu* "among gods" | [Sp §133][Sp]; [Ap §104][Ap] |
| under | place | *adhaḥ* + G; *-tale* compound | *tarūṇām adhaḥ* | [Ap §112][Ap]; [Sp §192][Sp] |
| under (rule) | lordship | *adhi* + L | *adhi brahmadatte pañcālāḥ* | [K 2.3.9][K] |
| over, above | place | *upari* + G; just above: *upary upari* + A | *upari ghanānām* | [Ap §112][Ap]; [Ap §33][Ap] |
| over (power) | mastery | G with *īś, pra-bhū*; G / L with *svāmin* etc. | *prabhavati nijasya kanyakājanasya* | [Ka §850][Ka]; [K 2.3.39][K] |
| before | place, presence | *purataḥ, agre, samakṣam* + G | *rājñaḥ samakṣam* | [Ap §112][Ap]; [Ap §116][Ap] |
| before | time | *prāk, pūrvam* + Ab | *abhigamanāt pūrvam* | [Sp §178][Sp] |
| after | time | *param, anantaram, ūrdhvam* + Ab | *asmāt param* | [Ap §82][Ap] |
| after (doing) | same subject | gerund | *laṅkāṃ gṛhītvā* | [Ap §120][Ap] |
| after (another's doing) | different subject | L absolute with *-ta* | *dugdhāsv āgataḥ* | [K 2.3.37][K] |
| after | place, rank | *anu* + A; *paścāt* + G | *mama paścāt* | [Sp §164][Sp]; [Sp §175][Sp] |
| around | encircling | *abhitaḥ, paritaḥ, sarvataḥ* + A | *rājānam abhitaḥ* | [Ap §34][Ap] |
| around, about (a time or place) | approximate | *prati* + A | *phālgunaṃ … prati* "about Phālguna" | [Sp §179][Sp] |
| near | place | *samīpe* etc. + G; *nikaṣā, samayā* + A; *dūra/antika* words + G / Ab | *grāmasya antikam* | [K 2.3.34][K]; [Ap §34][Ap] |

### Inferences
- Four questions settle most cases: (1) Does the verb have a row in section 4 for this participant? If so, use it. (2) Is the noun tool, companion, recipient, source, place or time? Use the role case. (3) Does it depend on another noun? Use G, or a compound. (4) Otherwise use a word from section 5.
- "For" and "with" split the most ways, and both need the verb and the noun class (animate, time, price, tool) before a case can be chosen.
- "About" has no plain case that is always safe. *adhikṛtya* + A is unambiguous and attested in drama prose.

### Gaps
- "As" meaning "in the capacity of" (*-tvena, -rūpeṇa*) was not looked up in the sources opened here, so no rule is given.
- Approximate numbers ("about twenty") are not covered by the case chapters read.

## 9. Where does real usage depart from the sūtras?

### Takeaway
The biggest departure is the genitive spreading into the dative's place and, less often, the ablative's. Handbooks disagree on whether to copy it; the dative or ablative of the rule is always the safe choice.

### Cited Findings

| Topic | Rule | Usage recorded | Authorities' verdict | Source |
|---|---|---|---|---|
| Recipient | D, 2.3.13 | G very common: *kim asya bhikṣoḥ kriyatām* "what is to be done for this monk?"; *varān pradāyāsya* "having given him boons" | Speijer: allowed with every verb that takes the dative of the person concerned. Whitney: abounds in the later language. Apte: loose usage "even" of classical authors, "should not be imitated". | [Sp §131][Sp]; [Sp §132][Sp]; [Wh §297][Wh]; [Ap §101][Ap] |
| Purpose | D | G is not used for purpose | agreed | [Sp §132][Sp] |
| Source with ask, receive, hear, fear | Ab | G at times: *rājñaḥ pratigṛhṇāti*; *tava sarve hi bibhyati* | Speijer: Ab is regular; G spread "by abuse", especially in modern writers | [Sp §126][Sp] |
| Teacher against performer | Ab / G, 1.4.29 | not kept apart in practice | Speijer calls the commentators' distinction artificial | [Sp §95][Sp] |
| *jugups* | Ab, vārttika | A in later prose | Speijer: Ab is archaic | [Sp §97][Sp] |
| *pra-mad* | Ab, vārttika | L in the sense "careless about" | both accepted, by sense | [Ap §76][Ap]; [Ka §833][Ka] |
| *spṛh* | D, 1.4.36 | A | Kaumudī: A when the wish is intense. Kale: A where no longing is implied. The two explanations point opposite ways. | [SK 1.4.36][SK]; [Ka §822][Ka] |
| *druh, asūya* | D, 1.4.37 | A too | Speijer records both | [Sp §83][Sp] |
| *abhi-druh* | A, 1.4.38 | D in Uttararāmacarita 7 | exception noted | [Ka §823][Ka] |
| *śrad-dhā* | no sūtra read here | thing in A; person in G or L | Apte: A. Speijer: both. | [Ap §98][Ap]; [Sp §86][Sp] |
| *vi-śvas* | no sūtra read here | L usual, G found | Apte calls the genitive with *viśvāsa* a deviation | [Ap §98][Ap]; [Ap §101][Ap]; [Sp §131][Sp] |
| *smṛ* | G as relation, 2.3.52 | A for ordinary remembering | both correct, different sense | [K 2.3.52][K]; [Ap §113][Ap] |
| *īś* | G, 2.3.52 | rare | Speijer: "wholly obsolete" in classical Sanskrit. Apte quotes it from Kādambarī (*nāyaṃ gātrāṇām īṣṭe*), so "wholly" is too strong. | [Sp §118][Sp]; [Ap §113][Ap] |
| *tulā, upamā* | not I, 2.3.72 | I in Kālidāsa and Māgha (Kum. 5.34, Ragh. 8.15, Śiś. 1.4) | Apte: Pāṇini's ban is "against good usage" and Mallinātha's defence is "lame"; Kale agrees | [Ap §117][Ap]; [Ka §860][Ka] |
| Agent with *sukara, durlabha* | not G, 2.3.69 | G often: *dvitīyas tu sarvasyaiva sulabhaḥ* | Speijer records it as normal | [Sp §129][Sp] |
| Stake with *paṇ* | G, 2.3.57 | A more general | Apte | [Ap §119][Ap] |
| *ṛte* | Ab, 2.3.29 | A, chiefly epic | Speijer, Kale | [Sp §183][Sp]; [Ka §840][Ka] |
| *prati* "match for" | Ab, 2.3.11 | A | Speijer found one Ab in literature | [Sp §180][Sp] |
| *dūra, antika* | Ab or G, 2.3.34 | G more general; "near" + Ab hardly found | Apte, Speijer | [Ap §112][Ap]; [Sp §98][Sp] |
| Causee | A or I by verb class, 1.4.52 | depends on kind of causation; D and G with "show", "recite to" | Speijer disputes the rule | [Sp §49][Sp]; [Sp §51][Sp] |
| Goal of motion | A or D, 2.3.12 | L as well | Speijer lists L with go, send, enter, fall | [Sp §134][Sp] |
| Genitive absolute | disregard, 2.3.38 | plain "while" | section 7 | [Wh §300][Wh]; [Ap §123][Ap] |
| *hetoḥ* | G, 2.3.26 | same form | Speijer explains it as an ablative of cause, against the whole tradition; the form is the same, so output is unaffected | [Sp §193][Sp] |
| *ṛṇa* "debt" as cause | Ab, 2.3.24 | — | Speijer questions the traditional explanation | [Sp §102][Sp] |

- Many rare rules (stakes, *nāth*, *day*, *upa-s-kṛ*, D of goal) are illustrated in the prayoga file mainly from canto 8 of the Bhaṭṭikāvya, a poem written to illustrate grammar — [Bhaṭṭikāvya 8.121, listed under 2.3.57](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt); [Bhaṭṭikāvya 8.120, listed under 2.3.55](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt); [Bhaṭṭikāvya 8.96, listed under 2.3.12](https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt)
- Borooah, an Indian grammarian quoted by Speijer in a footnote, condemned the genitive for the dative as used "by pedantic writers" and "very ambiguous". Speijer answers that context normally settles the meaning, and that the idiom is old — [Speijer §132](https://archive.org/details/SanskritSyntax)
- Speijer suggests the ablative-like genitive spread because it is mostly found with participles and pronouns: *śṛṇu vadato mama* "hear me speak" — [Speijer §126](https://archive.org/details/SanskritSyntax)

### Inferences
- Policy that no authority objects to: use the sūtra's case wherever literature also has it; where literature has dropped it (*jugups* + Ab, stakes in G, *prati* + Ab, *īś* + G), either form is defensible, and the literary one reads more naturally.
- A checker should accept the variants in this table as correct but give the rule-based case when generating. In particular it should not flag genitive recipients in classical text as errors.
- Attestation only in the Bhaṭṭikāvya is a warning sign that a construction is schoolroom rather than living usage.

### Gaps
- Modern (20th–21st century) Sanskrit prose was not sampled. "Modern" in Speijer means late classical and medieval authors. How today's writers handle dative against genitive is unverified.
- Frequencies are the handbooks' impressions ("often", "rare"); no corpus count was made.
- Commentators later than the Kaumudī (Nāgeśa, Śabdenduśekhara and others) were not opened.

[K]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kashika.txt
[SK]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/kaumudi.txt
[Pr]: https://raw.githubusercontent.com/ashtadhyayi-com/data/master/sutraani/sutra_prayogas.txt
[Sp]: https://archive.org/details/SanskritSyntax
[Ap]: https://archive.org/details/StudentsGuideToSanskritComposition-VsApte1925
[Ka]: https://archive.org/details/highersanskritgr00kaleuoft
[Wh]: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IV
[KulT]: https://sanskrit.uohyd.ac.in/scl/GOLD_DATA/Tagging_Guidelines/Dependency_Tagset_July_2019_Eng.pdf
