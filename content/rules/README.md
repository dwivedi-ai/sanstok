# Rule cards, case frames, false friends

Read them only through `sanstok.library` (`rule`, `rules`, `rule_ids`, `frames`, `frame_sets`, `false_friend`).

## Ids you can cite

An id is either a sutra number (`2.3.19`) or a name (`agree.adj-noun`). Ids do not change. A small sutra that is explained on another card resolves to that card: `rule("6.1.103")` returns `noun.a`.

| Group | Ids |
|---|---|
| Writing it down | `script.visarga` `script.anusvara` `script.halanta` `script.avagraha` `script.danda` `script.spaces` `script.letters` `script.digits` `script.doubling` `script.foreign` |
| Sandhi, general | `sandhi.when` `sandhi.pausa` `sandhi.gap` `sandhi.final-r` `sandhi.optional` `sandhi.compound` `sandhi.pragrhya` `sandhi.verse` |
| Cases, general | `case.role` `case.1` ... `case.8` `case.verb-frame` `case.word-frame` `case.goal` `case.time` `case.gen-for-dat` `case.material` `case.default` |
| Agreement | `agree.verb-subject` `agree.adj-noun` `agree.pred-noun` `agree.neuter-pred` `agree.relative` `agree.bhavat` `agree.and` `agree.or` `agree.mixed-gender` `agree.participle` `agree.numeral` `agree.dual` `agree.plural-only` |
| Gender | `gender.dictionary` `gender.hindi` `gender.surprise` |
| Verb | `tense.lat` `tense.lan` `tense.lrt` `tense.lot` `tense.vidhilin` `tense.lit` `tense.lut` `tense.lun` `tense.lrn` `tense.ashirlin` `tense.sma` `tense.augment` `tense.past-choice` `verb.pada` `verb.prefix` `verb.class` `verb.causative` `verb.polite` |
| Voice and participles | `voice.passive` `voice.impersonal` `voice.ta` `voice.tavat` `voice.present-participle` `voice.gerundive` `voice.absolutive` `voice.infinitive` `voice.absolute` |
| Negation | `neg.na` `neg.ma` `neg.double` `neg.nobody` `neg.neither` `neg.a-an` |
| Order | `order.basic` `order.clitic` `order.pronoun-clitic` `order.modifier` `order.postposition` `order.question` `order.ca` |
| Clauses | `clause.relative` `clause.condition` `clause.unreal` `clause.purpose` `clause.result` `clause.cause` `clause.time` `clause.concession` `clause.iti` |
| Being and having | `be.copula` `be.have` |
| Comparing | `compare.two` `compare.many` `compare.like` `compare.varam` |
| Compounds | `compound.general` `compound.tatpurusha` `compound.karmadharaya` `compound.dvigu` `compound.bahuvrihi` `compound.dvandva` `compound.avyayibhava` `compound.length` |
| Numbers, verse | `num.agree` `num.build` `num.ordinal` `num.date` `metre.weight` `metre.shloka` |
| How words are built | `noun.endings` `noun.strong` `noun.a` `noun.neuter` `noun.aa` `noun.i-u` `noun.ii` `noun.r` `noun.an` `noun.in` `noun.mat` `noun.pati` `pron.tad` `pron.aham` `pron.ayam` `pron.sarva` `fem.aa` `fem.ii` `word.tva` `word.having` `word.like` `word.adverb` `num.times` `verb.changed-present` `verb.irregular` `voice.ta-shape` |
| Hindi habits | `hindi.ne` `hindi.ko` `hindi.se` `hindi.ka` `hindi.mein-par` `hindi.ke-saath` `hindi.ke-liye` `hindi.raha-hai` `hindi.karna` `hindi.chahiye` `hindi.dual` `hindi.neuter` `hindi.false-friend` |
| Sutras | those for sandhi (6.1, 6.3, 8.2-8.4), roles and cases (1.4.23-55, 2.3), agreement (1.2.58-72, 1.4.21-22, 1.4.105-108), voice and participles (1.3, 3.1-3.4) that the research notes use |

## How the files are written

All Sanskrit is in Devanagari in the files and SLP1 in the program. Every text has `hi` and `en`.

**Cards** (`cards_*.yaml`)

| Key | Meaning |
|---|---|
| `id`, `level` | level 1 to 5: when a learner first needs the rule |
| `title`, `say` | plain words, for someone who knows no grammar |
| `detail` | the next step: exceptions, choices |
| `disputed` | both views, where authorities disagree |
| `sutra` | the text from `sutrapatha.tsv`; a named card shows its main sutra |
| `examples`, `wrong` | `sa`, `hi`, `en`, and either `source` or `composed: true` |
| `sources` | `<id> <place>`; ids are in `content/sources/library_grammar.yaml` |
| `see` | other cards |
| `covers` | sutras and older ids that this card also answers for |

In an example, `a + b = c` means “a and b are written together as c”. The sum shows words with a space where a learner needs to see the seam; common print closes most of these gaps (`script.spaces`).

**Frames** (`frames_verbs_*.yaml`, `frames_words_*.yaml`)

- `id` is a dictionary id, with `#sense` added when a word needs a frame of its own for one meaning. `same` lists other ids with the same frame.
- The subject is added by the program, so it is listed only when its question is unusual (`ruc`: “what is pleasing?”).
- **Several frames with the same role are alternatives for one participant.** A case is acceptable if any of them allows it: `accepted_cases(frames, role)`.
- `cases` has the preferred case first.
- `voice: passive` marks a meaning that belongs to the passive form only: *virudhyate* + instrumental “quarrels with”, beside *viruṇaddhi* + accusative “obstructs”. Every frame of the set then carries `Frame.voice`. `frames(id)` returns all frames with the cases of the active form; `frames(id, voice="active")` and `voice="passive"` return only what holds beside such a form, with the cases it asks for.
- A case that no frame mentions is not an error either. Time, place, distance, cause, manner and purpose can join any verb, and a verb without `frames` simply has no object.
- `status: rule` is the only ground for an error. `attested` (found in texts, not in the rule) and `disputed` may lower a score or raise a hint, never an error.
- `required` guides the composer (“this verb still needs …”). A missing required participant is not an error, because Sanskrit leaves out what is understood.
- `passive` gives the places, counted from 0 in the file, of the frames that can become the subject of the passive.
- `derived: causative` marks the frame of the causative of that root. Ask for it with `frames("dfS.v1", derived="causative")`. The last number of an id such as `dfS.v1.2` only counts entries, so it is not read as “causative”: without `derived`, the id is looked up in `derived_ids` of `roots.yaml` (the verbs of `content/glosses`), and any other id with such a number is answered with “unknown”. A causative without an entry gets the general frame, with status `attested` or `disputed`, never the frame of the plain verb.
- `pada` marks a meaning that exists only in one voice. It helps to choose a meaning and is not a ground for an error.

`frame_sets(id)` says where an answer comes from: `listed` (researched), `root` (same meaning as another verb, `like` in `roots.yaml`), `default` (the general rule for a verb with or without object), `unknown` (only the subject is known; the note says so). A prefix verb never inherits from its root without an entry in `roots.yaml`.

`frames_verbs_1` to `_4` come from the table in research note 06. `frames_verbs_5` holds the other verbs of `content/glosses`: an object is listed when Vaidya's dictionary or the root data calls the verb transitive, and the count of short lines in the Digital Corpus of Sanskrit is given beside it. Those counts ignore word order and compounds, so they are a check, not a proof.

**False friends** (`false_friends.yaml`): `kind` is `meaning` or `gender`. `warn: always` means the Hindi sense is not in the older dictionaries, `ask` means both senses exist, `gender` means only the gender differs. `instead` lists words for the Hindi sense.

## All cards

Generated list; a test compares it with the files. Sutras that share a card (`covers`) are not listed: `rule_ids(covered=True)` gives them.

**cards_01_sandhi_vowels.yaml** (45)

`sandhi.when` `sandhi.pausa` `sandhi.gap` `sandhi.final-r` `sandhi.optional` `sandhi.compound` `sandhi.pragrhya` `sandhi.verse` `1.1.1` `1.1.2` `1.1.5` `1.1.11` `1.1.12` `1.1.14` `1.1.15` `1.1.16` `1.4.109` `6.1.73` `6.1.74` `6.1.75` `6.1.77` `6.1.78` `6.1.87` `6.1.88` `6.1.89` `6.1.90` `6.1.91` `6.1.94` `6.1.95` `6.1.97` `6.1.101` `6.1.109` `6.1.113` `6.1.114` `6.1.122` `6.1.125` `6.1.127` `6.1.128` `6.1.132` `6.1.134` `6.1.137` `6.1.157` `6.3.109` `6.3.111` `6.3.112`

**cards_02_sandhi_consonants.yaml** (71)

`7.2.115` `7.2.117` `7.3.84` `7.3.86` `7.4.49` `8.2.1` `8.2.7` `8.2.23` `6.1.68` `8.2.26` `8.2.30` `7.3.52` `8.2.31` `8.2.36` `8.2.37` `8.2.39` `8.2.40` `8.2.41` `8.2.42` `8.2.62` `8.2.64` `8.2.66` `8.2.68` `8.2.72` `8.2.76` `8.2.82` `8.3.7` `8.3.14` `8.3.15` `8.3.16` `8.3.17` `8.3.19` `8.3.20` `8.3.22` `8.3.23` `8.3.24` `8.3.28` `8.3.31` `8.3.32` `8.3.33` `8.3.34` `8.3.35` `8.3.36` `8.3.37` `8.3.40` `8.3.41` `8.3.42` `8.3.45` `8.3.48` `8.3.59` `8.3.65` `8.3.80` `8.4.1` `8.4.2` `8.4.3` `8.4.14` `8.4.37` `8.4.40` `8.4.41` `8.4.42` `8.4.45` `8.4.46` `8.4.53` `8.4.55` `8.4.56` `8.4.58` `8.4.59` `8.4.60` `8.4.61` `8.4.62` `8.4.63`

**cards_03_roles.yaml** (29)

`case.role` `1.4.2` `1.4.24` `1.4.25` `1.4.26` `1.4.27` `1.4.28` `1.4.29` `1.4.30` `1.4.32` `1.4.33` `1.4.34` `1.4.35` `1.4.36` `1.4.37` `1.4.38` `1.4.39` `1.4.40` `1.4.42` `1.4.43` `1.4.45` `1.4.46` `1.4.48` `1.4.49` `1.4.51` `1.4.52` `1.4.53` `1.4.54` `1.4.55`

**cards_04_cases.yaml** (64)

`case.1` `case.2` `case.3` `case.4` `case.5` `case.6` `case.7` `case.8` `case.default` `case.verb-frame` `case.word-frame` `case.goal` `case.prati` `case.time` `case.material` `case.gen-for-dat` `2.3.1` `2.3.2` `2.3.4` `2.3.5` `2.3.6` `2.3.7` `2.3.8` `2.3.9` `2.3.10` `2.3.12` `2.3.13` `2.3.14` `2.3.16` `2.3.17` `2.3.18` `2.3.19` `2.3.20` `2.3.22` `2.3.23` `2.3.25` `2.3.26` `2.3.28` `2.3.29` `2.3.30` `2.3.32` `2.3.33` `2.3.34` `2.3.36` `2.3.37` `2.3.38` `2.3.39` `2.3.40` `2.3.41` `2.3.42` `2.3.45` `2.3.46` `2.3.47` `2.3.50` `2.3.52` `2.3.54` `2.3.60` `2.3.64` `2.3.65` `2.3.67` `2.3.69` `2.3.71` `2.3.72` `2.3.73`

**cards_05_agreement.yaml** (26)

`agree.verb-subject` `agree.adj-noun` `agree.pred-noun` `agree.neuter-pred` `agree.pronoun` `agree.relative` `agree.bhavat` `agree.and` `agree.or` `agree.mixed-gender` `agree.participle` `agree.numeral` `agree.dual` `agree.plural-only` `gender.dictionary` `gender.surprise` `gender.hindi` `1.4.22` `1.4.105` `1.2.58` `1.2.59` `1.2.64` `1.2.67` `1.2.69` `1.2.72` `3.4.78`

**cards_06_order_negation.yaml** (24)

`order.basic` `order.emphasis` `order.modifier` `order.postposition` `order.clitic` `order.pronoun-clitic` `order.question` `order.ca` `8.1.17` `8.1.20` `8.1.24` `8.1.72` `be.copula` `be.exist` `be.become` `be.have` `neg.na` `neg.ma` `neg.double` `neg.nobody` `neg.neither` `neg.a-an` `3.3.175` `6.4.74`

**cards_07_clauses.yaml** (16)

`clause.relative` `clause.condition` `clause.unreal` `clause.purpose` `clause.result` `clause.cause` `clause.time` `clause.concession` `clause.iti` `compare.two` `compare.many` `compare.like` `compare.varam` `5.3.55` `5.3.57` `3.3.139`

**cards_08_tenses.yaml** (16)

`tense.choice` `tense.lat` `tense.sma` `tense.past-choice` `tense.lan` `tense.augment` `tense.lrt` `tense.lut` `tense.lot` `tense.vidhilin` `3.3.157` `tense.lit` `tense.lun` `tense.lrn` `tense.ashirlin` `7.2.35`

**cards_09_verbs.yaml** (16)

`verb.class` `3.1.68` `3.1.73` `verb.pada` `1.3.72` `verb.pada-prefix` `1.3.17` `1.3.79` `verb.prefix` `1.4.60` `5.4.50` `verb.causative` `verb.desiderative` `verb.intensive` `verb.denominative` `verb.polite`

**cards_10_voice.yaml** (23)

`voice.passive` `voice.passive-stem` `3.1.66` `3.1.87` `voice.impersonal` `voice.ta` `3.4.70` `3.4.72` `voice.tavat` `voice.present-participle` `3.3.14` `3.2.107` `voice.gerundive` `3.1.97` `voice.absolutive` `7.1.37` `3.4.18` `voice.infinitive` `3.4.65` `3.3.126` `voice.absolute` `voice.action-noun` `voice.agent-noun`

**cards_11_compounds_writing.yaml** (29)

`compound.general` `compound.tatpurusha` `2.2.10` `compound.karmadharaya` `5.4.91` `compound.dvigu` `compound.bahuvrihi` `5.4.113` `compound.dvandva` `compound.avyayibhava` `compound.upapada` `compound.length` `script.letters` `script.final-a` `script.halanta` `script.visarga` `script.anusvara` `script.avagraha` `script.danda` `script.spaces` `script.doubling` `script.digits` `script.foreign` `num.agree` `num.build` `num.ordinal` `num.date` `metre.weight` `metre.shloka`

**cards_12_hindi.yaml** (18)

`hindi.postposition` `hindi.ko` `hindi.se` `hindi.ne` `hindi.ka` `hindi.mein-par` `hindi.ke-saath` `hindi.ke-liye` `hindi.ke-paas` `hindi.raha-hai` `hindi.karna` `hindi.chahiye` `hindi.ki` `hindi.dual` `hindi.neuter` `hindi.false-friend` `hindi.abstract` `hindi.ago`

**cards_13_forms.yaml** (40)

`noun.endings` `noun.strong` `noun.a` `noun.neuter` `noun.aa` `noun.i-u` `noun.ii` `noun.dhii` `noun.genitive-plural` `noun.r` `noun.an` `noun.in` `noun.mat` `noun.vas` `noun.anc` `noun.pati` `noun.go` `noun.shvan` `pron.tad` `pron.aham` `pron.ayam` `pron.sarva` `fem.aa` `fem.ii` `fem.wife` `fem.u` `fem.antii` `word.tva` `word.having` `word.like` `word.adverb` `num.times` `word.vrddhi` `verb.changed-present` `verb.asti-forms` `verb.irregular` `verb.perfect-forms` `verb.aorist-forms` `verb.causative-forms` `voice.ta-shape`
