# Early code check 2: the hand-made English–Sanskrit word list

Checked 24 December 2026. Files: `src/sanstok/lexicon/` nouns, adjectives, verbs, adverbs, phrases (1,092 entries). Nothing in the project was changed except this file.

## Result

| File | Entries | Right | Wrong | Doubtful | of these, modern use only | Needs sense split |
|---|---|---|---|---|---|---|
| nouns | 601 | 578 | 1 | 22 | 9 | 44 |
| adjectives | 164 | 156 | 1 | 7 | 4 | 19 |
| verbs | 213 | 199 | 5 | 9 | 0 | 29 |
| adverbs | 92 | 89 | 2 | 1 | 0 | 6 |
| phrases | 22 | 18 | 0 | 4 | 0 | 1 |
| **All** | **1,092** | **1,040** | **9** | **43** | **13** | **99** |

Right + wrong + doubtful = all. "Needs sense split" overlaps with them: 92 of the 99 are otherwise right.

- **Right**: the word exists in the dictionaries (or is an accepted modern word) and carries this English sense. It does not mean the word is the best one for good prose.
- **Wrong**: dictionaries or grammar contradict the entry and I found nothing in its favour.
- **Doubtful**: it has some support, but a better choice exists. "Modern use only" means the classical dictionaries give the word another main sense, or lack it, while modern texts do use it. For lasting Sanskrit these 13 should be replaced too.

**Recommendation: start a new, sourced, sense-based dictionary.** Use this list only as a checklist of English headwords and of word pairs already checked. The words themselves are mostly sound. What fails is the format: one English word gives one Sanskrit word, with no sense, register, alternatives or source, so editing rows cannot make it a coach's dictionary.

## How it was checked

- By script, for every noun, adjective and verb: presence, gender, feminine, class and voice in Monier-Williams 1899 (MW) and Apte 1890 (Ap90), and whether three English–Sanskrit dictionaries offer the word: Apte 1884 (AE), Monier-Williams 1851 (MWE), Borooah (BO). Every verb was conjugated with the project's own code.
- By eye: the script's one-line digest for each of those entries, then the dictionary articles for the suspicious words (well over 100). Adverbs and phrases were judged by eye, with dictionary articles read only for the unclear ones. The verdicts are my judgement, not a script's.
- Case frames were compared with notes 06 §4 and §6 for the verbs that looked suspicious.
- Corpus counts: Digital Corpus of Sanskrit (DCS), 5,801,761 tokens. Participles are filed under the root there, so some adjectives look absent.
- "Modern corpus" = Spoken Tutorials, Mann Ki Baat, Gītā Sopānam and Bible parts of [Sāmayik](https://github.com/ayushbits/saamayik), 41,605 line pairs. "6 of 8" means: of 8 lines with the English word, 6 have the Sanskrit string. This is a string search, so read it as a rough guide.
- 18 + 18 short sentences were run through the engine to see what the suspect entries really produce. Outputs quoted below are from those runs.

Dictionary data: [Cologne files](https://github.com/sanskrit-lexicon/csl-orig), whose MW header states CC BY-NC-SA 3.0. They were used only to check facts. Numbers after the abbreviations are pages.

## Wrong (9)

| File | English | Entry | Use instead | Why | Source |
|---|---|---|---|---|---|
| nouns | parent | `pitf m.` | *pitarau* (dual) for “parents”, or *mātāpitarau*; one parent = *pitṛ* or *mātṛ* | The engine turns “The parents see the son” into *pitaraḥ putram paśyanti*, “the fathers / ancestors see”. | MW 626 (du. = parents, pl. = forefathers); AE 330; Kāśikā 1.2.70 (notes 05) |
| adjectives | sour | `Amla` | *amla* | Long A is a misspelling here. Engine output: *āmram āmlam asti*. | MW 84; Ap90 155; AE 437; MWE 761; BO 663; DCS: amla ADJ 932, Amla 2 (noun) |
| verbs | sacrifice | `yaj, object A, “to X” D` | deity A, offering I: *ajena indraṃ yajati* | Frame reversed. Engine output: *indrāya ajam yajati*. | Kāśikā 1.4.32; Apte §60 (notes 06 row yaj); MW 838 |
| verbs | sell | `krI vi, “to X” D` | buyer L: *rājñi odanaṃ vikrīṇīte* | Speijer says this verb seems to avoid the dative altogether. | Speijer §82 (p. 60, read directly) and §145 |
| verbs | meet | `mil, object A` | *saṃgacchate* + I, or *milati* + I (with or without *saha*) | mil is intransitive. Engine output: *rāmaḥ rājānam milati*. | MW 817; Charudeva Shastri lists tam aham amilam as an error (notes 09 §7); Speijer §60 for saṃgam |
| verbs | talk | `BAz sam, “to X” D` | I with or without *saha* (converse), or A (address) | Engine output: *bālikā ācāryāya sambhāṣate*. | MW 1178 |
| verbs | find | `vid 6` | present *vindati* is right; participle *vitta* or *vinna*, gerund *vittvā*; or use *labh*, *prāp* | The past forms are those of “know”: engine gives *suvarṇaṃ viditam* (the gold is known) and *viditvā* (having known). | MW 964–965 (vinna, vitta “found”; vidita “known”); Ap90 974 |
| adverbs | alone | `ekAkI (fixed form)` | an adjective agreeing with the subject: *ekākī, ekākinī, ekākinaḥ* | Engine output: *sītā ekākī vasati*; must be *ekākinī*. | MW 231 (ekākin mfn.); same word is already right in adjectives.txt |
| adverbs | quite | `kiYcit` | *atyantam, atīva* (very) or *sarvathā* (entirely) | kiñcit means “somewhat, a little”. (For “quite hot” the front end uses *atīva* by itself, so the bad entry is not always reached.) | AP kiṃcit; AE 374; MWE 651; BO 567 |

## Doubtful: modern use only (13)

These look like Hindi or like modern spoken-Sanskrit teaching vocabulary. A modern reader will understand them; a classical reader will not, or will take the other sense.

| English | Entry | Better | Why | Source |
|---|---|---|---|---|
| chair | `Asanda m.` | *āsandī* f. or *pīṭha* n. | MW and Ap90 give āsanda only as a name of Viṣṇu; modern texts do use it | MW 160; Ap90 268; AE, MWE, BO; modern corpus 4 of 9 |
| plate | `sTAlikA f.` | *sthāla* n., *pātra* n. | in none of the dictionaries checked; compare Hindi thālī | MW 1262; Ap90 1149; AE 345; MWE 598; modern corpus 6 of 8 |
| driver | `cAlaka m.` | *sārathi, yantṛ, vāhaka* m. | dictionary sense: a restive elephant | MW 394; Ap90 491; AE; MWE 210; BO 222; modern corpus 14 of 23 |
| class | `kakzA f.` | *varga* m. | dictionary senses: enclosing wall, orbit, girdle | MW 241; AE 59; MWE; BO 123; notes, learning file §10; modern corpus 11 of 542 (varga 18) |
| classroom | `kakzA f.` | *pāṭhaprakoṣṭha* m. (transparent compound, my proposal) or *pāṭhaśālā* | MW has “private chamber”; and it is the same word as “class” | MW 241 |
| problem | `samasyA f.` | *praśna* m. (question), *kṛcchra* n. or *kaṣṭa* n. (difficulty) | dictionary sense: a verse-part set for completion, still needed in that sense for verse practice | MW 1158; Ap90 1095; AE 362; MWE 627; BO 546; modern corpus 42 of 48 |
| idea | `vicAra m.` | *mati* f., *kalpanā* f.; opinion *mata* n.; intention *abhiprāya* m. | vicāra is deliberation; right for “thought” | MW 958; AE 212; MWE 356; BO 358, 709; modern corpus 8 of 25 (kalpanā 8) |
| hour | `GaRwA f.` | *horā* f. for the length of time | dictionary sense: bell (also in this list as “bell”) | MW 375, 1306; modern corpus: horā 10, ghaṇṭā 3 of 22; notes 08 attest ghaṇṭā |
| apple | `sevaPala n.` | *ātāphala* n. (dictionary makers' word) or keep, marked modern | MW has sevi / seva only from lexicographers | MW 1247; AE; BO |
| easy | `sarala` | *sukara* (to do), *sulabha* (to get), *sugama* (to follow) | sarala = straight, honest, simple; fine for “simple” | MW 1182, 1220, 1222; MWE 216; BO 228; modern corpus 11 of 43 |
| next | `agrima` | *anantara, para*; of time *āgāmin* | dictionary senses: foremost; preceding | MW 6, 25, 129; AE 306; MWE 532; BO 471; modern corpus 228 of 729 |
| important | `mahattvapUrRa` | *guru, mahat, pradhāna* | in none of the dictionaries | MWE 367; BO 366; modern corpus 36 of 114 |
| clean | `svacCa` | *nirmala, śuddha, śuci* | mainly clear, transparent | MW 1279; AE 60; MWE 99; BO 123 |

## Doubtful: other (30)

**Nouns**

| English | Entry | Better | Why | Source |
|---|---|---|---|---|
| poem | `kavitA f.` | *kāvya* n.; one stanza *padya* n. or *śloka* m. | mainly “poetry, poetic style”; “a poem” only on Wilson's authority | MW 264; Ap90 389; modern corpus: kavitā 6, kāvya 5 of 17 |
| plant | `pAdapa m.` | *oṣadhi* f., *udbhid* m. | means tree | MW 617; AE 345; MWE 598; BO 525 |
| citizen | `nAgarika m.` | *paura* m. | townsman, also “courtly, cunning”; usual in modern prose | MW 534; BO 122 (nāgarika “rare”); DCS paura 484, nāgarika 19; modern corpus 23 of 40 |
| programmer | `kramAdeSaka m.` | none supported; use a phrase or leave out | no source found, 0 in the modern corpus | all dictionaries; modern corpus |
| government | `SAsana n.` | body: *sarvakāra* m. (modern); act of ruling: *śāsana* n. | – | notes 09 §3 (sarvakāra 127, śāsana 5); BO; MWE |
| plan | `yojanA f.` | *upāya* m., *kalpanā* f., *saṃkalpa* m. | dictionary sense: joining, construing | MW 858; AE 345; MWE 597; BO 525; modern corpus 6 of 21 |
| taste | `ruci f.` | flavour *rasa, svāda* m.; liking *ruci* f. | – | AE 463; MWE; BO 701 |
| technology | `tantrajYAna n.` | *pravidhi* m. (best attested here), modern | – | modern corpus: pravidhi 12, tantrajñāna 2 of 30 |
| email | `vipatra n.` | no clear winner | – | notes 09 §3 (vipatra 5, ī-mail spellings 21 in Spoken Tutorials) |
| car | `kArayAna n.` | no clear winner | – | notes 09 §3 |
| website | `jAlasTAna n.` | *jālapuṭa* n. | weakest of the competing coinages | notes 09 §3 (jālapuṭa 158, jālasthāna 2) |
| delhi | `dehalI f.` | *dillī* f. | common noun dehalī = threshold; both names are in use | MW 497; CSU in notes 09 §3; modern corpus: dillī 6, dehalī 5 |
| coconut | `nArikela n.` | *nārikela* m., or *nārikelaphala* n. for the fruit | gender | MW 537; Ap90 616 (m.) |

**Verbs**

| English | Entry | Better | Why | Source |
|---|---|---|---|---|
| order | `diS A, person in A` | command A, person D (or G); or *ājñāpayati* + person A | person A is implied by passives such as *ādiṣṭaḥ asmi*, so not flatly wrong | Speijer §§47, 132 (notes 06); Ap90 237 |
| command | `diS A, person in A` | as “order” | – | same |
| invite | `mantr 10 ni → nimantrayati` | *nimantrayate* | ātmanepada is the main form | MW 550; Ap90 624 |
| meditate | `DyE, marked intr` | takes an object in A: *śivaṃ dhyāyati* | the flag is wrong, though the engine still gave *ātmānaṃ dhyāsyati* | MW 521; Ap90 602 |
| discuss | `carc 1 → carcati` | *vicārayati*; or *carcayati* | class 1 = abuse, censure | MW 390; Ap90 487; DCS 1 |
| search | `iz 4 anu` | present and gerund right; participle should be *anviṣṭa*, engine gives *anviṣita* | – | MW 47 |
| seek | `iz 4 anu` | as “search” | – | MW 47 |
| jump | `kUrd 1` | *plu, utplu* | rare; not in AE, MWE or BO under jump | AE 244; MWE 422; BO 399; DCS kūrd 4, utplu 40, plu 301 |
| translate | `vad 1 anu` | *bhāṣāntarīkṛ* (dictionary makers), or keep, marked modern | dictionary sense: repeat, say after | MW 38; MWE; BO |

**Adjectives, adverbs, phrases**

| English | Entry | Better | Why | Source |
|---|---|---|---|---|
| happy | `prasanna` | *sukhin, hṛṣṭa* | clear, gracious, pleased; fits “glad” | AE 196 (not listed; listed under glad); MWE 331; BO 334 |
| unhappy | `Kinna` | *duḥkhita, duḥkhin* | weary, dejected; fits “sad” (AE 405) | AE 481; MWE 820; BO 733; DCS duḥkhita 544 |
| english | `ANgla` | keep, marked modern; language = *āṅglabhāṣā* f.; give the feminine | not in the dictionaries | — |
| ago | `pUrvam` | *itaḥ ṣaṭsu māseṣu* type: *itaḥ* + time in L | Charudeva Shastri lists “itaḥ ṣaṇmāsān / ṣaḍbhyo māsebhyaḥ pūrvam” as errors; the engine produces the second | notes 09 §7 |
| you are welcome | `svAgatam` | rephrase, e.g. *na kaścit kleśaḥ* (my proposal) | svāgatam greets an arrival; it is not a reply to thanks | Ap90 1162; AE 493; BO 758 |
| goodbye | `punar milAmaH` | *śubhāḥ te panthānaḥ*; *śivam astu* | means “see you again” | notes 09 §5; BO 267 |
| bye | `punar milAmaH` | as “goodbye” | – | notes 09 §5 |
| good evening | `SuBasAyam` | *namaste, namaskāraḥ* | no source found | notes 09 §5 (absent) |

## Modern coinages that can stay, marked "modern" (39)

computer *saṅgaṇaka*, internet *antarjāla*, phone *dūravāṇī*, telephone *dūravāṇī*, television *dūradarśana*, software *tantrāṃśa*, file *sañcikā*, bus *lokayāna*, train *relayāna*, plane *vimāna*, airplane *vimāna*, hospital *cikitsālaya*, electricity *vidyut*, newspaper *vārtāpatra*, democracy *prajātantra*, election *nirvācana*, judge *nyāyādhīśa*, scientist *vaijñānika*, engineer *abhiyantṛ*, photo *chāyācitra*, movie *calaccitra*, film *calaccitra*, table *utpīṭhikā*, bicycle *dvicakrikā*, environment *paryāvaraṇa*, century *śatābdī*, college *mahāvidyālaya*, university *viśvavidyālaya*, office *kāryālaya*, library *pustakālaya*, program *kāryakrama*, paper *kāgada*, culture *saṃskṛti*, energy *ūrjā*, minute *nimeṣa*, airport *vimānapattana*, station *sthānaka*, restaurant *bhojanālaya*, tea *cāya*.

- Best-supported or attested in notes 09 §3: *saṅgaṇaka, antarjāla, dūradarśana, tantrāṃśa, sañcikā, lokayāna, relayāna, vimāna, cikitsālaya, vidyut, vārtāpatra, dūravāṇī*. For "telephone" *dūrabhāṣa* is commoner in Mann Ki Baat (17).
- "democracy": no clear winner between *prajātantra* and *lokatantra* (notes 09).
- Thin evidence, a few lines only: *vimānapattana, sthānaka, bhojanālaya, cāya*. MWE and BO suggest *cahā* for tea.
- "energy" *ūrjā*, "culture" *saṃskṛti* and "minute" *nimeṣa* are old words with a new sense.

## Needs a sense split (99)

Most of these words were checked in the dictionaries, but the grouping into senses is mine and each needs a source before use.

**Nouns (44)**

- bank: river *tīra, kūla*; money *vittakoṣa* (modern)
- capital: city *rājadhānī*; money *mūladhana*
- letter: message *patra, lekha*; character *akṣara, varṇa*
- object: thing *vastu, padārtha*; aim *prayojana*; grammar *karman*
- order: command *ādeśa, ājñā*; sequence *krama*
- practice: repetition *abhyāsa*; custom *ācāra, vyavahāra*
- power: ability *śakti*; strength *bala*; authority *prabhutva, adhikāra*
- property: possessions *sampatti, dhana*; attribute *dharma, guṇa*
- youth: person *yuvan*; time of life *yauvana*
- monk: Buddhist *bhikṣu*; Hindu renouncer *yati, saṃnyāsin*
- teacher: of a subject *adhyāpaka, upādhyāya*; preceptor *ācārya, guru*
- second: unit of time *vikalā, vipala*; moment *kṣaṇa*
- light: radiance *prakāśa, jyotis*; lamp *dīpa*
- spring: season *vasanta*; water *utsa, prasravaṇa*
- age: years lived *vayas*; epoch *yuga*
- life: living *jīvana, jīvita*; span *āyus*
- rice: cooked *odana*; grain *taṇḍula*; crop *śāli, vrīhi*
- image: picture *citra*; idol *pratimā*; reflection *pratibimba*
- meeting: assembly *sabhā*; encounter *samāgama*
- area: region *pradeśa*; measure *kṣetraphala*
- direction: quarter *diś*; instruction *nirdeśa*
- law: rule *niyama, vidhi*; sacred law *dharma*
- virtue: goodness *dharma*; good quality *guṇa*
- merit: religious *puṇya*; excellence *guṇa*
- store: shop *āpaṇa*; stock *koṣa, saṃgraha*
- job: task *kārya*; livelihood *vṛtti*
- bharat: country *bhārata* n.; person *bharata* m.
- god: deity *deva*; God *īśvara*
- brahma: the god *brahman* m.; the Absolute *brahman* n.
- love: affection *sneha, preman*; erotic *kāma*; devotion *bhakti*
- reason: cause *kāraṇa, hetu*; faculty *buddhi*; argument *yukti*
- speech: a talk *bhāṣaṇa*; faculty *vāc*
- way: road *mārga*; manner *prakāra, rīti*
- weight: load *bhāra*; heaviness *gurutva*
- class: group *varga*; social *jāti, varṇa*; lesson *pāṭha*
- government: body *sarvakāra* (modern); act *śāsana*
- taste: flavour *rasa, svāda*; liking *ruci*
- system: arrangement *vyavasthā*; method *paddhati, rīti*; school *darśana, tantra*
- mistake: false belief *bhrama, bhrānti*; slip *pramāda, skhalita*; fault *doṣa*
- error: as “mistake”
- idea: notion *mati, kalpanā*; opinion *mata*; intention *abhiprāya*
- plan: means *upāya*; design *kalpanā*; resolve *saṃkalpa*
- leg: shank *jaṅghā*; whole leg *pāda*
- program: event *kāryakrama*; software: no supported word found

**Adjectives (19)**

- good: fine *śobhana*; morally *sādhu, sat*
- bad: wicked *duṣṭa*; poor in quality *hīna, asādhu*
- old: things *purātana, jīrṇa*; people *vṛddha*
- wrong: improper *anucita*; mistaken *bhrānta, aśuddha*; unjust *anyāyya*
- right: correct *samīcīna*; proper *ucita*; right-hand *dakṣiṇa*
- hard: to do *duṣkara*; to the touch *kaṭhina, dṛḍha*
- light: in weight *laghu*; bright *ujjvala*
- dark: colour *kṛṣṇa*; without light *tamasvat*
- same: identical *sa eva*; alike *samāna, tulya*
- small: in size *alpa, kṣudra*; light, slight *laghu*
- tall: things *ucca, unnata*; people *prāṃśu, dīrgha*
- free: independent *svatantra*; released *mukta*
- certain: sure *niścita*; “a certain” *kaścit*
- few: “a few” *katipaya*; “few, little” *alpa*
- proud: arrogant *garvita*; self-respecting *mānin*
- sharp: edge *tīkṣṇa*; mind *nipuṇa, kuśāgra*
- poor: needy *daridra*; pitiable *dīna*
- happy: content *sukhin*; delighted *hṛṣṭa*; pleased, gracious *prasanna*
- easy: to do *sukara*; to get *sulabha*; to follow *sugama*

**Verbs (29)**

- live: dwell *vas*; be alive *jīv*
- leave: give up *tyaj*; depart *nirgam, prasthā*
- wake: be awake *jāgṛ*; wake up *prabudh*
- rise: stand up *utthā*; sun *udi*
- ask: question *pracch*; request *yāc, prārth*
- call: summon *āhve*; name *abhidhā*
- bear: carry *vah*; endure *sah*
- keep: put *sthāpay*; hold, preserve *dhāray, rakṣ*
- play: game *krīḍ*; instrument *vāday*
- cry: weep *rud*; shout *kruś*
- burn: set on fire *dah*; be on fire *jval*
- shake: tremble *kamp*; make shake *kampay, dhū*
- stop: cease *viram*; hold back *nivāray, rudh*
- spread: extend itself *prasṛ*; spread something *tan, vistāray*
- appear: seem *dṛśyate, pratibhā*; come into view *āvirbhū, prādurbhū*
- think: reflect *cint*; hold an opinion *man*
- save: protect *rakṣ*; store up *saṃci*
- break: break something *bhañj, bhid*; break by itself: passive *bhidyate*
- get: obtain *labh*; become *bhū*
- ride: mount *āruh*; travel by *yā* + I
- love: be fond of *snih*; desire *kāmay*
- open: open something *udghāṭay*; blossom *vikas*
- study: learn a text *adhī*; read aloud *paṭh*
- teach: *adhyāpay*; make recite *pāṭhay*
- believe: trust a person *viśvas* + L; hold true *śraddhā* + A
- drive: a vehicle *vāhay*; set moving *cālay*
- eat: take a meal *bhuj* (7, ātm.); chew *khād*
- grow: get bigger *vṛdh*; make bigger *vardhay*
- increase: as “grow”

**Adverbs (6)**

- once: one time *sakṛt*; in the past *ekadā, purā*
- so: therefore *ataḥ*; in this way *evam*; to such a degree *tathā*
- before: earlier *pūrvam*; in front *purataḥ, agre*
- just: only *eva*; just now *adhunā eva*
- back: again *punaḥ*; back to the start *prati-* on the verb
- together: jointly *militvā, sambhūya*; with *saha*; in one place *ekatra*

**Phrases (1)**

- how are you: to a man *katham asti bhavān*; to a woman *katham asti bhavatī*

## Right, but worth a note

- Commoner words exist for: merchant (*vaṇij*, DCS 668), reply (*prativac* 577 against *prativad* 14), rejoice (*hṛṣ*), sick (*rogin, ātura*), rich (*dhanin*), success (*siddhi* 2,287 against *sāphalya* 22), often (*asakṛt, bahuśaḥ*), salute (*praṇam, namaskṛ*).
- crocodile *makara*: AE allows it, but *nakra* and *kumbhīra* are unambiguous; *makara* is mainly a sea-monster.
- half *ardha* m.: neuter when it means an exact half (notes 08, on P. 2.2.2).
- honest *satyavādin*: allowed by AE and MWE, but its plain sense is "truthful"; *ṛju, sarala* are closer.
- please *kṛpayā*: a modern formula (notes 09 §5). Classical: *arhasi* + infinitive, or a passive imperative.
- perhaps and sometimes both give *kadācit*. AE and MWE allow both, but the reader cannot tell which is meant.
- necessary *āvaśyaka*: right as an adjective; for "X is needed" Charudeva Shastri wants *apekṣita* (notes 09 §7).
- nowadays *adyatve*: looks modern but MW has *adyatva* "the present time" from Patañjali.
- Missing feminines: *mṛdu, guru, laghu, ṛju, āṅgla*. All feminines given agree with MW, Ap90 or a rule.

**One gap in notes 06.** For *kṣam* "forgive" the notes give the person only in G (D rare). AE 1884 says it also takes the person in the accusative, and BO says it is the only such verb that can. So the entry was kept as right; the notes row should mention both.

## Found on the way

- `frequency()` gives wrong or no counts. In `data/vidyut/cheda/model.msgpack` 88,718 lemmas share 52,285 ids; 15,030 ids carry more than one lemma, and the function keeps only the last. *nara, jana, deva, gaja* return nothing.
- `scripts/check_lexicon.py` tests only that a word exists and inflects. It cannot catch any error listed here.
- `lexicon/__init__.py` promises a fallback to Apte 1884 in `data/apte.json`. That file is not there.
- "Six months ago" came out as *ṣaḍbhyaḥ mābhyaḥ pūrvam*: a rare optional ablative of *māsa* that few readers will recognise.

## Fields missing for a writing coach

| Field | Why |
|---|---|
| Sense id and short English sense | 99 entries need it |
| Hindi gloss, and a "false friend" flag with the Hindi sense | *samasyā, kakṣā, cālaka, vicāra, yojanā* mislead a Hindi speaker because they feel right |
| Gender with variants; "plural only", "dual for pairs" | parents; *dārāḥ, prāṇāḥ, āpaḥ* |
| Feminine stem, always filled in | five missing now |
| Root id, prefixes, voice, irregular participles | find, search, invite |
| Case frame: one slot per participant, each marked rule / attested / Vedic | 4 of the 5 wrong verbs; the present two slots (`obj`, `to`) hold one case each, with no alternatives and no source |
| Register: classical, technical, modern, coinage, dictionary-only | the user wants lasting Sanskrit |
| Alternatives, ranked, with the difference in meaning | a coach must offer choices |
| Corpus frequency, with the corpus named | *vaṇij* against *vyāpārin* |
| Example sentence with exact citation | proof of the sense and frame |
| Source, page and licence | none is recorded now |
| Review status: who checked it, when | separates checked from remembered |

## Repair or start again?

Start again. Suggested order:

1. Take the English headwords and the entries marked right as candidates, not as facts.
2. Build senses first for the words the user really writes with, then add Sanskrit words with a source for each.
3. Take verb frames from notes 06 §4, not from this list.
4. Decide the licence question before copying any dictionary text. Facts such as gender, class and page can be recorded in our own words.

If the old code is kept running meanwhile, fix the 9 wrong entries and the 13 modern-only ones. Four verbs need only their options changed: sacrifice `obj=3,to=2`, sell `to=7`, meet `obj=3`, talk `to=3`. I tried these in memory, without touching the files, and the engine then gave *rāmaḥ indram ajena yajati*, *vyāpārī rājani odanaṃ vikrīṇīte*, *rāmaḥ rājñā milati* and *sītā rājñyā samabhāṣata*.

## Not done

- The 1,040 "right" entries were not each read in full in a dictionary; most were passed on the one-line digest. Some weak choices may remain among them.
- Case frames of verbs that looked normal were not each traced to a source.
- The phrasebook cited in notes 09 refused an automated download (HTTP 403); I relied on the notes for it.
