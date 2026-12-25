# API guide for the frontend

Every route, screen by screen in the order of the [UI design brief](design/UI%20design%20brief.md), each with a real request and answer. The examples are written by calling the program (`uv run python tests/api/examples.py`); long lists and texts are cut with "…", and in `features` the fields that are null or empty are left out here.

The exact shape of every request and answer is in the OpenAPI file at `http://127.0.0.1:8108/api/v1/openapi.json`. Generate TypeScript types from it rather than copying shapes from this page.

## Start here

- **Run it:** `uv run sanstok serve`, then ask `http://127.0.0.1:8108/api/v1/health`.
- **Your own address during development** has to be allowed: `uv run sanstok serve --frontend http://localhost:5173`. Only addresses on this computer are accepted.
- **JSON only.** Send `Content-Type: application/json` with every body. The largest body is 4 MB; `/check` and the `/read` routes take up to 20,000 characters, one sentence up to 2,000.
- **Unknown fields are refused** with 422, so a misspelt name is noticed at once.

### Two languages

- Text for the person is always `{"hi": "…", "en": "…"}`, both filled in. Show the one chosen in the settings. Switching needs no new request.
- The one exception: lines quoted from old texts often have no translation. Their `meaning` can be empty, or have English only, with an empty `hi`. Show what is there, or only the Sanskrit.
- A word without a Hindi meaning has `hindi_missing: true`, and `meaning.hi` holds the English. Show it with a small note.
- `reviewed: false` means that no one who knows Sanskrit has checked the meaning yet. That is true of every meaning so far, so the pages say it once, under "Sources and licences".

### Sanskrit

Sanskrit is always `{"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"}`.

- Show `deva`, and `iast` too when the person has switched on Latin letters.
- **Never show `slp1`.** It is the program's own spelling, used in ids and sent back in a few requests.
- Everything the person types may be Devanagari or Latin letters. Fixes and inserted words come back in the script of the text.

### Ids

`gam.v1`, `deva.n` and `A-gam.v1` are ids of dictionary words. Capital and small letters differ. Keep an id as it is; never build one yourself. Percent-encode it in addresses.

### Positions in a text

`start`, `end`, `cursor` and `related` count **Unicode code points** from 0; `end` is the place after the last one. JavaScript strings, selections and editors count UTF-16 units, which differ after an emoji or a letter of an old script. Always convert:

```js
/** Positions of the API (code points) <-> positions in a JavaScript string (UTF-16 units). */
function positions(text) {
  const units = [0];
  for (const character of text) units.push(units[units.length - 1] + character.length);
  return {
    toJs: point => units[point],
    fromJs: unit => units.findIndex(u => u >= unit),
  };
}
```

```js
const p = positions(text);
const marked = text.slice(p.toJs(mark.start), p.toJs(mark.end));
const cursor = p.fromJs(textarea.selectionStart);
```

- Positions belong to the text **as it was sent**. If the person has typed since, ask again before you use them.
- Send the text exactly as it stands in the editor. Don't trim or normalise it.
- When a fix has several `edits`, apply them from the last to the first, or the later places shift.

### When something goes wrong

Every error has the same shape. `code` is for the program and stays the same; `message` is for the person. For `request.invalid`, `fields` names the values that were not right.

```json
{"error": {"code": "piece.not_found", "message": {"hi": "…", "en": "…"}, "fields": []}}
```

| Status | Codes | What to do |
|---|---|---|
| 400 | `request.not_json`, `request.unreadable`, `piece.bad_id` | A mistake in the frontend |
| 403 | `host.not_local`, `origin.not_allowed` | The page's address is not allowed: see `--frontend` above |
| 404 | `route.not_found`, `word.not_found`, `form.not_found`, `table.not_found`, `lesson.not_found`, `exercise.not_found`, `skill.not_found`, `card.not_found`, `rule.not_found`, `passage.not_found`, `template.not_found`, `piece.not_found` | Show the message |
| 405 | `route.method` | A mistake in the frontend |
| 409 | `piece.changed_elsewhere`, `piece.exists` | See [Saving](#saving) |
| 409 | `card.not_due` | The card is already done today: ask `/review` again |
| 409 | `sample.running` | A timed piece is already running: open it with `/samples/running` |
| 413 | `request.too_large` | Show the message |
| 415 | `request.not_json` | The `Content-Type` is missing |
| 422 | `request.invalid`, `table.nothing_left`, `compose.cannot_build`, `piece.other_id`, `piece.use_samples`, `piece.empty`, `licence.unknown`, `export.bad_folder` | Show the message |
| 423 | `alone.running` | Help is off while the person writes alone |
| 500 | `internal` | A fault in the program. Saved writing is safe |
| 503 | `data.missing` | The page "the language data is missing", with the command from the message |
| 503 | `part.unavailable`, `pdf.unavailable` | This part does not work now; the others do. Try again after `Retry-After` seconds |
| 507 | `storage.failed` | The disk is full or cannot be written. Keep the text on the screen; an answer to an exercise was not counted |

If there is no answer at all, the program is not running. Say so, keep what was typed, and ask `/health` every few seconds.

### Starting

The program answers `/health` at once and opens its parts in the background, which takes some seconds. A request that needs a part which is still opening simply waits for it, so there is no need to hold the person back.

#### `GET /health`

`status`: `starting`, then `ready`, or `limited` when something is missing or failed. `data` is what `sanstok setup` provides; a `state` of `missing` there belongs on the page "the language data is missing".

<!-- example health -->
```http
GET /api/v1/health
```
```json
{
  "status": "starting",
  "message": {"hi": "प्रोग्राम खुल रहा है।", "en": "The program is starting."},
  "version": "0.1.0",
  "parts": [
    {"name": "text", "title": {"hi": "लिपियाँ", "en": "Scripts"}, "state": "waiting", "message": {"hi": "अभी खुलना बाकी है", "en": "not opened yet"}, "seconds": null},
    {
      "name": "writing",
      "title": {"hi": "आपकी रचनाएँ", "en": "Your writing"},
      "state": "waiting",
      "message": {"hi": "अभी खुलना बाकी है", "en": "not opened yet"},
      "seconds": null
    },
    "… 8 more"
  ],
  "data": [
    {"key": "vidyut", "title": {"hi": "व्याकरण का इंजन (Vidyut)", "en": "Grammar engine data (Vidyut)"}, "state": "there"},
    {"key": "fonts", "title": {"hi": "छपाई के फ़ॉन्ट", "en": "Fonts for printing"}, "state": "there"},
    "… 6 more"
  ]
}
```
<!-- end -->

## 1. Write

A good order while someone types: save after a pause of a second or two, and check when they press the button or stop for longer. Drop an answer if the text has changed since you asked.

**`style`** is optional in `/check` and all `/compose` requests: the person's usual way of joining words, used where the text does not show it. `simple` keeps words apart (बालिकाः गायन्ति), `lasting` also joins a final visarga (बालिका गायन्ति), `traditional` joins by every rule, as old books do. Better leave it out: the program then takes the setting, or, when the person has chosen none, `simple` until they have learnt to join and `lasting` after that. If you do send it, send the same one to `/compose/changes` and `/compose/changes/apply`.

#### `POST /check`

- `diagnostics` are the marks. `level` is `error`, `check` (unusual or disputed), `suggestion` or `unknown`. An unknown word is never a mistake.
- Show `title` first, then `hints` one at a time, then `explain` with its `rules` (open them with `/library/rules/{id}`), then a button for each of the `fixes`. "Show me the answer" may jump to the fixes at any time.
- `related` holds the other places involved, such as the noun an adjective belongs to. Highlight them too.
- `fixes[].result` is the whole sentence after the fix, for a preview. Apply the `edits` to the text.
- No marks does not prove that a text is right. Say "nothing wrong found", and show `understood`, the share of the words the program could read.
- `level` (1 to 5) is optional.

<!-- example check_text -->
```http
POST /api/v1/check
{"text": "बालकः विद्यालयं गच्छति। अहं गच्छति।"}
```
```json
{
  "reading": {
    "text": "बालकः विद्यालयं गच्छति। अहं गच्छति।",
    "script": "devanagari",
    "tokens": [{"start": 0, "end": 5, "text": "बालकः", "kind": "word"}, {"start": 5, "end": 6, "text": " ", "kind": "space"}, "… 9 more"],
    "sentences": [
      {
        "start": 0,
        "end": 23,
        "words": [
          {
            "index": 0,
            "start": 0,
            "end": 5,
            "text": {"slp1": "bAlakaH", "deva": "बालकः", "iast": "bālakaḥ"},
            "surface": "बालकः",
            "analyses": [
              {
                "lemma": {"slp1": "bAlaka", "deva": "बालक", "iast": "bālaka"},
                "entry_id": "bAlaka.n",
                "features": {"pos": "n", "gender": "m", "case": 1, "number": 1},
                "verb": null,
                "members": [],
                "score": 0.51811,
                "source": "forms"
              },
              "… 3 more"
            ],
            "chosen": 0,
            "sandhi": []
          },
          "… 2 more"
        ],
        "score": -16.546,
        "alternatives": [],
        "certain": true
      },
      {
        "start": 24,
        "end": 35,
        "words": [
          {
            "index": 0,
            "start": 24,
            "end": 27,
            "text": {"slp1": "aham", "deva": "अहम्", "iast": "aham"},
            "surface": "अहं",
            "analyses": [
              {
                "lemma": {"slp1": "asmad", "deva": "अस्मद्", "iast": "asmad"},
                "entry_id": "asmad.pron",
                "features": {"pos": "pron", "case": 1, "number": 1},
                "verb": null,
                "members": [],
                "score": 0.93966,
                "source": "forms"
              },
              "… 4 more"
            ],
            "chosen": 0,
            "sandhi": [{"id": "8.3.23"}]
          },
          "… 1 more"
        ],
        "score": -7.751,
        "alternatives": [],
        "certain": true
      }
    ]
  },
  "diagnostics": [
    {
      "code": "agree.person",
      "level": "error",
      "start": 28,
      "end": 34,
      "related": [[24, 27]],
      "title": {"hi": "क्रिया कर्ता से मेल नहीं खाती", "en": "The verb does not match its subject"},
      "hints": [{"hi": "“गच्छति” को फिर देखिए।", "en": "Look at “gacchati” again."}, "… 1 more"],
      "explain": {
        "hi": "“अहम्” के साथ क्रिया का “मैं/हम” वाला रूप, एकवचन (एक) आता है, पर “गच्छति” वैसा रूप नहीं है …",
        "en": "“aham” needs the “I/we” form of the verb, singular (one), and “gacchati” is not that form. …"
      },
      "rules": [{"id": "1.4.105"}, "… 1 more"],
      "fixes": [
        {
          "label": {"hi": "“गच्छति” को “गच्छामि” कर दीजिए", "en": "Change “gacchati” to “gacchāmi”"},
          "edits": [{"start": 28, "end": 34, "text": "गच्छामि"}],
          "result": "अहं गच्छामि।"
        }
      ],
      "example": {
        "text": {"slp1": "ahaM gacCAmi", "deva": "अहं गच्छामि", "iast": "ahaṃ gacchāmi"},
        "meaning": {"hi": "मैं जाता हूँ।", "en": "I go."},
        "source": null,
        "composed": true
      },
      "confidence": 0.97
    }
  ],
  "ok": false,
  "understood": 1.0,
  "summary": {"hi": "1 जगह गलती है।", "en": "1 mistake."},
  "score": {
    "words": 5,
    "clauses": 2,
    "accuracy": 0.75,
    "distinct_words": 4,
    "range": {"cases": 2, "tenses": 1, "participles": 0, "persons": 1, "voices": 1, "derived_verbs": 0, "compounds": 0}
  }
}
```
<!-- end -->

#### `POST /mistakes`

Send a mark back when the person has opened it or used its fix, with the sentence it stands in. It returns later as practice. `diagnostic` goes back exactly as `/check` gave it.

<!-- example record_mistake -->
```http
POST /api/v1/mistakes
{
  "diagnostic": {
    "code": "agree.person",
    "level": "error",
    "start": 28,
    "end": 34,
    "related": [[24, 27]],
    "title": {"hi": "क्रिया कर्ता से मेल नहीं खाती", "en": "The verb does not match its subject"},
    "hints": [
      {"hi": "“गच्छति” को फिर देखिए।", "en": "Look at “gacchati” again."},
      {"hi": "वाक्य में काम कौन कर रहा है? “अहम्”। उसके साथ क्रिया का अंत कैसा होता है?", "en": "Who is doing it? “aham”. Which verb ending goes with that?"}
    ],
    "explain": {
      "hi": "“अहम्” के साथ क्रिया का “मैं/हम” वाला रूप, एकवचन (एक) आता है, पर “गच्छति” वैसा रूप नहीं है …",
      "en": "“aham” needs the “I/we” form of the verb, singular (one), and “gacchati” is not that form. …"
    },
    "rules": [{"id": "1.4.105"}, {"id": "agree.verb-subject"}],
    "fixes": [
      {
        "label": {"hi": "“गच्छति” को “गच्छामि” कर दीजिए", "en": "Change “gacchati” to “gacchāmi”"},
        "edits": [{"start": 28, "end": 34, "text": "गच्छामि"}],
        "result": "अहं गच्छामि।"
      }
    ],
    "example": {
      "text": {"slp1": "ahaM gacCAmi", "deva": "अहं गच्छामि", "iast": "ahaṃ gacchāmi"},
      "meaning": {"hi": "मैं जाता हूँ।", "en": "I go."},
      "source": null,
      "composed": true
    },
    "confidence": 0.97
  },
  "sentence": "अहं गच्छति।"
}
```
```json
{"stage": "A", "lessons_done": [], "next_lesson": "A01", "due": 0, "words_known": 0, "skills": [], "samples": []}
```
<!-- end -->

#### `POST /read/words`

The word-by-word view. Joined words are already split: `surface` is what was written, `text` the word standing alone, `base` the dictionary word, `form` its form in words.

- When `certain` is false, offer the other `readings` and let the person pick.
- `sure: false` marks an unknown word or a guess.

<!-- example read_words -->
```http
POST /api/v1/read/words
{"text": "रामो वनं गच्छति।"}
```
```json
{
  "text": "रामो वनं गच्छति।",
  "script": "devanagari",
  "sentences": [
    {
      "start": 0,
      "end": 16,
      "text": "रामो वनं गच्छति।",
      "certain": true,
      "readings": [
        {
          "words": [
            {
              "index": 0,
              "start": 0,
              "end": 4,
              "surface": "रामो",
              "text": {"slp1": "rAmaH", "deva": "रामः", "iast": "rāmaḥ"},
              "base": {"slp1": "ram", "deva": "रम्", "iast": "ram"},
              "word": {
                "id": "ram.v1",
                "lemma": {"slp1": "ram", "deva": "रम्", "iast": "ram"},
                "kind": {"hi": "क्रिया", "en": "verb"},
                "meaning": {"hi": "रमना, मन लगना, आनंद लेना", "en": "to enjoy oneself, to delight in"},
                "hindi_missing": false,
                "reviewed": false,
                "level": 3,
                "rank": 509
              },
              "form": {"hi": "क्रिया से बनी संज्ञा, -अ: करना, पुंलिंग, प्रथमा एकवचन", "en": "noun of action in -a: the doing, masculine, nominative singular"},
              "features": {"pos": "adj", "gender": "m", "case": 1, "number": 1, "krt": "a_noun"},
              "members": [],
              "joined_by": [{"id": "8.2.66"}, "… 2 more"],
              "sure": true,
              "others": [
                {
                  "features": {"pos": "name", "gender": "m", "case": 1, "number": 1},
                  "form": {"hi": "पुंलिंग, प्रथमा एकवचन", "en": "masculine, nominative singular"},
                  "word": {
                    "id": "rAma.name",
                    "lemma": {"slp1": "rAma", "deva": "राम", "iast": "rāma"},
                    "kind": {"hi": "पुंलिंग नाम", "en": "masculine name"},
                    "meaning": {"hi": "राम", "en": "Rama"},
                    "hindi_missing": false,
                    "reviewed": false,
                    "level": 1,
                    "rank": 174
                  },
                  "lemma": {"slp1": "rAma", "deva": "राम", "iast": "rāma"},
                  "sure": true
                },
                "… 3 more"
              ]
            },
            "… 2 more"
          ]
        }
      ]
    }
  ]
}
```
<!-- end -->

#### `POST /read`

The same reading with every analysis, as the program uses it. The screens hardly need it.

<!-- example read_text -->
```http
POST /api/v1/read
{"text": "रामो वनं गच्छति।"}
```
```json
{
  "text": "रामो वनं गच्छति।",
  "script": "devanagari",
  "tokens": [{"start": 0, "end": 4, "text": "रामो", "kind": "word"}, {"start": 4, "end": 5, "text": " ", "kind": "space"}, "… 4 more"],
  "sentences": [
    {
      "start": 0,
      "end": 16,
      "words": [
        {
          "index": 0,
          "start": 0,
          "end": 4,
          "text": {"slp1": "rAmaH", "deva": "रामः", "iast": "rāmaḥ"},
          "surface": "रामो",
          "analyses": [
            {
              "lemma": {"slp1": "rAma", "deva": "राम", "iast": "rāma"},
              "entry_id": "rAma.name",
              "features": {"pos": "name", "gender": "m", "case": 1, "number": 1},
              "verb": null,
              "members": [],
              "score": 0.42041,
              "source": "forms"
            },
            "… 4 more"
          ],
          "chosen": 1,
          "sandhi": [{"id": "8.2.66"}, "… 2 more"]
        },
        "… 2 more"
      ],
      "score": -11.518,
      "alternatives": [],
      "certain": true
    }
  ]
}
```
<!-- end -->

#### `GET /text/readings`

What Latin letters without marks may mean, to pick from. Spellings that are words come first, the commonest before the rest.

<!-- example typed_readings -->
```http
GET /api/v1/text/readings?q=namaste
```
```json
{"script": "plain", "readings": [{"slp1": "namaste", "deva": "नमस्ते", "iast": "namaste"}, {"slp1": "nAmaste", "deva": "नामस्ते", "iast": "nāmaste"}, "… 38 more"]}
```
<!-- end -->

#### `POST /compose/advice`

"What can I add?" for the sentence at `cursor`. `slots` are its places as questions; `filled_by` is the index of the word that fills one, or null. `suggestions` are words with their exact form, each with `edits` and the `result`.

<!-- example advise -->
```http
POST /api/v1/compose/advice
{"text": "बालकः गच्छति।", "cursor": 6}
```
```json
{
  "slots": [
    {"role": "agent", "question": {"hi": "कौन?", "en": "who?"}, "cases": [1], "required": true, "filled_by": 0},
    {"role": "place", "question": {"hi": "कहाँ?", "en": "where to?"}, "cases": [2, 4], "required": true, "filled_by": null},
    "… 5 more"
  ],
  "suggestions": [
    {
      "text": {"slp1": "gfham", "deva": "गृहम्", "iast": "gṛham"},
      "entry_id": "gfha.n",
      "features": {"pos": "n", "gender": "n", "case": 2, "number": 1},
      "why": {"hi": "“घर”: कहाँ? इस प्रश्न का उत्तर द्वितीया विभक्ति में आता है।", "en": "“house” answers “where to?”, so it takes the accusative, the 2nd case."},
      "edits": [{"start": 6, "end": 12, "text": "गृहं गच्छति"}],
      "result": "बालकः गृहं गच्छति"
    },
    {
      "text": {"slp1": "vanam", "deva": "वनम्", "iast": "vanam"},
      "entry_id": "vana.n",
      "features": {"pos": "n", "gender": "n", "case": 2, "number": 1},
      "why": {"hi": "“जंगल”: कहाँ? इस प्रश्न का उत्तर द्वितीया विभक्ति में आता है।", "en": "“forest” answers “where to?”, so it takes the accusative, the 2nd case."},
      "edits": [{"start": 6, "end": 12, "text": "वनं गच्छति"}],
      "result": "बालकः वनं गच्छति"
    },
    "… 9 more"
  ]
}
```
<!-- end -->

#### `POST /compose/insert`

"Put this in my sentence" from the word panel: the clicked form goes in at `cursor`, joined in the style of the text.

<!-- example insert_form -->
```http
POST /api/v1/compose/insert
{"text": "बालकः गच्छति।", "cursor": 6, "entry_id": "grAma.n", "features": {"pos": "n", "gender": "m", "case": 2, "number": 1}}
```
```json
{
  "text": {"slp1": "grAmam", "deva": "ग्रामम्", "iast": "grāmam"},
  "entry_id": "grAma.n",
  "features": {"pos": "n", "gender": "m", "case": 2, "number": 1},
  "why": {"hi": "“गाँव”: द्वितीया विभक्ति, एकवचन।", "en": "“village”: accusative singular."},
  "edits": [{"start": 6, "end": 12, "text": "ग्रामं गच्छति"}],
  "result": "बालकः ग्रामं गच्छति।"
}
```
<!-- end -->

#### `POST /compose/changes`

"Change this sentence." Only changes that are certain are offered, so the list can be empty: then say that this sentence cannot be changed with one click. `changed` holds old word, new word and why.

<!-- example list_changes -->
```http
POST /api/v1/compose/changes
{"sentence": "बालकः फलं खादति।"}
```
```json
[
  {
    "id": "past",
    "title": {"hi": "भूतकाल", "en": "Past"},
    "result": {"slp1": "bAlakaH Palam aKAdat.", "deva": "बालकः फलम् अखादत्।", "iast": "bālakaḥ phalam akhādat."},
    "changed": [[{"slp1": "KAdati", "deva": "खादति", "iast": "khādati"}, "… 2 more"]]
  },
  {
    "id": "past-tavat",
    "title": {"hi": "भूतकाल, सरल ढंग: -तवत्", "en": "Past, the easy way: -tavat"},
    "result": {"slp1": "bAlakaH PalaM KAditavAn.", "deva": "बालकः फलं खादितवान्।", "iast": "bālakaḥ phalaṃ khāditavān."},
    "changed": [[{"slp1": "KAdati", "deva": "खादति", "iast": "khādati"}, "… 2 more"]]
  },
  "… 12 more"
]
```
<!-- end -->

#### `POST /compose/changes/apply`

One change by its `id`, if you did not keep the list.

<!-- example apply_change -->
```http
POST /api/v1/compose/changes/apply
{"sentence": "बालकः फलं खादति।", "change_id": "past"}
```
```json
{
  "id": "past",
  "title": {"hi": "भूतकाल", "en": "Past"},
  "result": {"slp1": "bAlakaH Palam aKAdat.", "deva": "बालकः फलम् अखादत्।", "iast": "bālakaḥ phalam akhādat."},
  "changed": [[{"slp1": "KAdati", "deva": "खादति", "iast": "khādati"}, "… 2 more"]]
}
```
<!-- end -->

#### `POST /compose/build`

"Build a sentence." Choose a verb with the dictionary, ask `/words/{id}/frames` for its questions, fill the parts, choose the tense.

- `lakara`: `lat` present, `lan` past, `lrt` future, `lot` command, `vidhilin` should.
- `number`: 1 one, 2 two, 3 many. `person`: 1 I, 2 you, 3 he, she, it.
- If the person uses the sentence, save the piece with `helped: true`.

<!-- example build_sentence -->
```http
POST /api/v1/compose/build
{"spec": {"verb": "KAd.v1", "lakara": "lat", "parts": [{"role": "agent", "entry_id": "bAlaka.n"}, {"role": "object", "entry_id": "Pala.n", "number": 3}]}}
```
```json
{
  "text": {"slp1": "bAlakaH PalAni KAdati", "deva": "बालकः फलानि खादति", "iast": "bālakaḥ phalāni khādati"},
  "words": [
    {
      "text": {"slp1": "bAlakaH", "deva": "बालकः", "iast": "bālakaḥ"},
      "features": {"pos": "n", "gender": "m", "case": 1, "number": 1},
      "status": "usual",
      "attested": null,
      "rules": [{"id": "2.3.46"}, "… 1 more"],
      "note": null
    },
    {
      "text": {"slp1": "PalAni", "deva": "फलानि", "iast": "phalāni"},
      "features": {"pos": "n", "gender": "n", "case": 2, "number": 3},
      "status": "usual",
      "attested": null,
      "rules": [{"id": "2.3.2"}, "… 3 more"],
      "note": null
    },
    "… 1 more"
  ],
  "why": [
    {"hi": "“लड़का” यहाँ काम करने वाला है (कौन?), इसलिए प्रथमा विभक्ति: बालकः।", "en": "“boy” is the doer here (who?), so the nominative, the 1st case: bālakaḥ."},
    {
      "hi": "“फल” यहाँ कर्म (जिस पर काम हो) है (क्या?), इसलिए द्वितीया विभक्ति; दो से अधिक हैं, इसलिए ब …",
      "en": "“fruit” is the object, what the action falls on, here (what?), so the accusative, the 2nd  …"
    },
    "… 1 more"
  ]
}
```
<!-- end -->

### Alone mode

A timed piece without help. While its clock runs, `/check`, `/read`, `/read/words` and every `/compose` route answer 423 `alone.running`. The dictionary still answers, so the page itself has to hide it.

#### `POST /samples`

Starts the clock and makes a piece to write in. Save it as usual with `PUT /pieces/{id}`.

<!-- example start_sample -->
```http
POST /api/v1/samples
{"title": "अद्य", "minutes": 15}
```
```json
{
  "sample": {
    "piece_id": "2026-12-24-adya",
    "started": "2026-12-24T18:43:50+05:30",
    "minutes": 15,
    "ended": "",
    "seconds": null,
    "words": null,
    "words_per_minute": null,
    "late": false,
    "version": null,
    "accuracy": null,
    "range": {}
  },
  "piece": {
    "id": "2026-12-24-adya",
    "kind": "sample",
    "title": "अद्य",
    "text": "",
    "created": "2026-12-24T18:43:50+05:30",
    "updated": "2026-12-24T18:43:50+05:30",
    "author": "",
    "place": "",
    "audience": "",
    "purpose": "",
    "vikrama_date": "",
    "translation_hi": "",
    "translation_en": "",
    "explanation": "",
    "glosses": [],
    "licence": "",
    "status": "draft",
    "helped": false,
    "version": 1
  },
  "seconds_left": 899
}
```
<!-- end -->

#### `GET /samples/running`

For a page that was closed and opened again. `running` is null when no clock runs.

<!-- example running_sample -->
```http
GET /api/v1/samples/running
```
```json
{
  "running": {
    "sample": {
      "piece_id": "2026-12-24-adya",
      "started": "2026-12-24T18:43:50+05:30",
      "minutes": 15,
      "ended": "",
      "seconds": null,
      "words": null,
      "words_per_minute": null,
      "late": false,
      "version": null,
      "accuracy": null,
      "range": {}
    },
    "piece": {
      "id": "2026-12-24-adya",
      "kind": "sample",
      "title": "अद्य",
      "text": "",
      "created": "2026-12-24T18:43:50+05:30",
      "updated": "2026-12-24T18:43:50+05:30",
      "author": "",
      "place": "",
      "audience": "",
      "purpose": "",
      "vikrama_date": "",
      "translation_hi": "",
      "translation_en": "",
      "explanation": "",
      "glosses": [],
      "licence": "",
      "status": "draft",
      "helped": false,
      "version": 1
    },
    "seconds_left": 899
  }
}
```
<!-- end -->

#### `POST /samples/{piece_id}/end`

Send it when the time is up or the person stops, with the last text. The answer has the three numbers: `words_per_minute`, `accuracy` (0 to 1) and `range`. When `late` is true, only what was saved in time was measured; the rest is kept. `version` is the version of the piece that was measured. `accuracy` is null if the check could not run; it is filled in later. A piece that nobody ends is closed ten minutes after its time.

<!-- example end_sample -->
```http
POST /api/v1/samples/2026-12-24-adya/end
{"text": "अद्य अहं गृहं गच्छामि। तत्र माता अस्ति।"}
```
```json
{
  "piece_id": "2026-12-24-adya",
  "started": "2026-12-24T18:43:50+05:30",
  "minutes": 15,
  "ended": "2026-12-24T18:43:50+05:30",
  "seconds": 1,
  "words": 7,
  "words_per_minute": 420.0,
  "late": false,
  "version": 2,
  "accuracy": 1.0,
  "range": {"cases": 2, "tenses": 1, "participles": 0, "persons": 2, "voices": 1, "derived_verbs": 0, "compounds": 0}
}
```
<!-- end -->

#### `GET /samples`

All timed pieces, oldest first.

<!-- example list_samples -->
```http
GET /api/v1/samples
```
```json
[
  {
    "piece_id": "2026-12-24-adya",
    "started": "2026-12-24T18:43:50+05:30",
    "minutes": 15,
    "ended": "2026-12-24T18:43:50+05:30",
    "seconds": 1,
    "words": 7,
    "words_per_minute": 420.0,
    "late": false,
    "version": 2,
    "accuracy": 1.0,
    "range": {"cases": 2, "tenses": 1, "participles": 0, "persons": 2, "voices": 1, "derived_verbs": 0, "compounds": 0}
  }
]
```
<!-- end -->

## 2. Word panel

Every Sanskrit word on every screen can be clicked. If you already have the id, go straight to `/words/{id}`; otherwise ask `/words/find` with the word as it stands.

#### `GET /words/find`

What a clicked word is. A joined word comes apart: नास्ति is न and अस्ति. The answer has the shape of `/read/words`.

<!-- example find_word -->
```http
GET /api/v1/words/find?q=नास्ति
```
```json
{
  "text": "नास्ति",
  "script": "devanagari",
  "sentences": [
    {
      "start": 0,
      "end": 6,
      "text": "नास्ति",
      "certain": true,
      "readings": [
        {
          "words": [
            {
              "index": 0,
              "start": 0,
              "end": 2,
              "surface": "ना",
              "text": {"slp1": "na", "deva": "न", "iast": "na"},
              "base": {"slp1": "na", "deva": "न", "iast": "na"},
              "word": {
                "id": "na.ind",
                "lemma": {"slp1": "na", "deva": "न", "iast": "na"},
                "kind": {"hi": "अव्यय (कभी नहीं बदलता)", "en": "unchanging word"},
                "meaning": {"hi": "नहीं, न", "en": "not, no"},
                "hindi_missing": false,
                "reviewed": false,
                "level": 1,
                "rank": 5
              },
              "form": {"hi": "अव्यय (बदलता नहीं)", "en": "never changes"},
              "features": {"pos": "ind"},
              "members": [],
              "joined_by": [{"id": "6.1.101"}],
              "sure": true,
              "others": []
            },
            "… 1 more"
          ]
        }
      ]
    }
  ]
}
```
<!-- end -->

#### `GET /words/{entry_id}`

Everything the panel shows when it opens.

- `family.transformations` are the buttons: `title`, the form on the button in `sample.text`, and `group` to arrange them by.
- These are the ones a beginner needs. When `more` is true, "more" fetches the family with `upto=5`.
- `table` on a button is the id of the table it opens, or null.
- A word that never changes, such as न, has a single button and no table.

<!-- example open_word -->
```http
GET /api/v1/words/gam.v1
```
```json
{
  "entry": {
    "id": "gam.v1",
    "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
    "pos": "v",
    "nominal": null,
    "verb": {"root": "gam", "gana": 1, "prefixes": [], "upadesha": "ga\\mx~", "padas": ["P"], "derived": ""},
    "senses": [
      {
        "id": "gam.v1#1",
        "en": "to go",
        "hi": "जाना",
        "hi_by": "sanstok",
        "usage": "classical",
        "note": null,
        "case_note": {
          "hi": "जहाँ जाना हो, वह द्वितीया (रामम्) में; चलकर जाने के अर्थ में चतुर्थी (रामाय) भी ठीक। सप्तमी नहीं।",
          "en": "The place you go to is in the accusative (rāmam); the dative is also right for real moveme …"
        },
        "frames": [{"role": "agent", "cases": [1], "question": {"hi": "कौन?", "en": "who?"}, "required": true, "status": "rule", "voice": null, "note": null}, "… 4 more"],
        "examples": [
          {
            "text": {"slp1": "bAlakaH grAmam gacCati", "deva": "बालकः ग्रामम् गच्छति", "iast": "bālakaḥ grāmam gacchati"},
            "meaning": {"hi": "लड़का गाँव जाता है।", "en": "The boy goes to the village."},
            "source": null,
            "composed": true
          }
        ],
        "source": {"id": "vaidya", "where": "gam, p. 235", "url": ""},
        "reviewed": false
      },
      {
        "id": "gam.v1#2",
        "en": "to pass (of time)",
        "hi": "बीतना (समय)",
        "hi_by": "sanstok",
        "usage": "classical",
        "note": null,
        "case_note": null,
        "frames": [],
        "examples": [
          {
            "text": {"slp1": "kAlaH SIGram gacCati", "deva": "कालः शीघ्रम् गच्छति", "iast": "kālaḥ śīghram gacchati"},
            "meaning": {"hi": "समय जल्दी बीतता है।", "en": "Time passes quickly."},
            "source": null,
            "composed": true
          }
        ],
        "source": {"id": "vaidya", "where": "gam, p. 235", "url": ""},
        "reviewed": false
      },
      "… 30 more"
    ],
    "count": 18772,
    "rank": 31,
    "level": 1,
    "false_friend": null,
    "synonyms": ["yA.v2", "i.v2", "pra-yA.v2", "gA.v1"],
    "near": [{"entry_id": "yA.v2", "difference": {"hi": "अर्थ वही; पुस्तकों में अधिक, बोलचाल में गम्", "en": "same meaning; more literary, while gam is the everyday word"}}],
    "topics": ["motion"],
    "related": ["gati.n", "gam.v1.2", "… 20 more"],
    "parts": []
  },
  "kind": {"hi": "क्रिया", "en": "verb"},
  "hindi_missing": false,
  "family": {
    "entry_id": "gam.v1",
    "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
    "transformations": [
      {
        "id": "lat",
        "group": "tense",
        "title": {"hi": "वर्तमान", "en": "Present"},
        "explain": {
          "hi": "जो अभी हो रहा है, रोज़ होता है, या हमेशा सच है। व्याकरण में नाम: लट् लकार।",
          "en": "What is happening now, happens regularly, or is always true. Name in grammar: laṭ."
        },
        "sample": {
          "text": {"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"},
          "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lat", "pada": "P", "voice": "active"},
          "status": "usual",
          "attested": null,
          "rules": [{"id": "1.3.78"}],
          "note": null
        },
        "level": 1,
        "table": "lat.P.active"
      },
      {
        "id": "lan",
        "group": "tense",
        "title": {"hi": "भूतकाल", "en": "Past"},
        "explain": {
          "hi": "जो बीत चुका: “गया, पढ़ा”। शब्द के आगे “अ” जुड़ता है। व्याकरण में नाम: लङ् लकार।",
          "en": "What is over: “went, read”. An a- is added in front of the root. Name in grammar: laṅ."
        },
        "sample": {
          "text": {"slp1": "agacCat", "deva": "अगच्छत्", "iast": "agacchat"},
          "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lan", "pada": "P", "voice": "active"},
          "status": "usual",
          "attested": null,
          "rules": [{"id": "1.3.78"}],
          "note": null
        },
        "level": 1,
        "table": "lan.P.active"
      },
      "… 16 more"
    ],
    "tables": []
  },
  "more": true,
  "in_practice": false
}
```
<!-- end -->

#### `GET /words/{entry_id}/family`

The buttons up to a learner level; `upto=5` is all of them. `tables=true` adds every table, up to 800 KB for a verb: fetch single tables instead.

<!-- example word_family -->
```http
GET /api/v1/words/gam.v1/family?upto=5
```
```json
{
  "entry_id": "gam.v1",
  "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
  "transformations": [
    {
      "id": "lat",
      "group": "tense",
      "title": {"hi": "वर्तमान", "en": "Present"},
      "explain": {
        "hi": "जो अभी हो रहा है, रोज़ होता है, या हमेशा सच है। व्याकरण में नाम: लट् लकार।",
        "en": "What is happening now, happens regularly, or is always true. Name in grammar: laṭ."
      },
      "sample": {
        "text": {"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"},
        "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lat", "pada": "P", "voice": "active"},
        "status": "usual",
        "attested": null,
        "rules": [{"id": "1.3.78"}],
        "note": null
      },
      "level": 1,
      "table": "lat.P.active"
    },
    {
      "id": "lan",
      "group": "tense",
      "title": {"hi": "भूतकाल", "en": "Past"},
      "explain": {
        "hi": "जो बीत चुका: “गया, पढ़ा”। शब्द के आगे “अ” जुड़ता है। व्याकरण में नाम: लङ् लकार।",
        "en": "What is over: “went, read”. An a- is added in front of the root. Name in grammar: laṅ."
      },
      "sample": {
        "text": {"slp1": "agacCat", "deva": "अगच्छत्", "iast": "agacchat"},
        "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lan", "pada": "P", "voice": "active"},
        "status": "usual",
        "attested": null,
        "rules": [{"id": "1.3.78"}],
        "note": null
      },
      "level": 1,
      "table": "lan.P.active"
    },
    "… 48 more"
  ],
  "tables": []
}
```
<!-- end -->

#### `GET /words/{entry_id}/tables/{table_id}`

One table: `cells[row][column]`. A box can hold several correct `forms`, the usual one first, or none: then that form does not exist. `case`, `number` and `person` can each be given several times and keep only a part of the table.

<!-- example word_table -->
```http
GET /api/v1/words/deva.n/tables/m?case=1&case=2&number=1&number=3
```
```json
{
  "id": "m",
  "title": {"hi": "देव: पुंलिंग", "en": "deva: masculine"},
  "explain": {
    "hi": "“अ” पर समाप्त शब्द, जैसे “राम, फल”। सबसे अधिक शब्द इसी तरह चलते हैं। हर पंक्ति बताती है कि …",
    "en": "Words ending in -a, such as rāma, phala. Most words follow this pattern. Each row says wha …"
  },
  "rows": [
    {"hi": "कौन, क्या (करने वाला) — प्रथमा", "en": "who, what (the doer) — nominative, 1st"},
    {"hi": "किसे, क्या; को (जिस पर काम हो) — द्वितीया", "en": "whom, what (the object) — accusative, 2nd"}
  ],
  "columns": [{"hi": "एक — एकवचन", "en": "one — singular"}, {"hi": "दो से अधिक — बहुवचन", "en": "more than two — plural"}],
  "cells": [
    [
      {
        "features": {"pos": "n", "gender": "m", "case": 1, "number": 1},
        "label": {"hi": "कौन, क्या (करने वाला); एक (प्रथमा एकवचन)", "en": "who, what (the doer); one (nominative, 1st, singular)"},
        "forms": [
          {
            "text": {"slp1": "devaH", "deva": "देवः", "iast": "devaḥ"},
            "features": {"pos": "n", "gender": "m", "case": 1, "number": 1},
            "status": "usual",
            "attested": null,
            "rules": [{"id": "4.1.2"}],
            "note": null
          }
        ]
      },
      "… 1 more"
    ],
    [
      {
        "features": {"pos": "n", "gender": "m", "case": 2, "number": 1},
        "label": {"hi": "किसे, क्या; को (जिस पर काम हो); एक (द्वितीया एकवचन)", "en": "whom, what (the object); one (accusative, 2nd, singular)"},
        "forms": [
          {
            "text": {"slp1": "devam", "deva": "देवम्", "iast": "devam"},
            "features": {"pos": "n", "gender": "m", "case": 2, "number": 1},
            "status": "usual",
            "attested": null,
            "rules": [{"id": "6.1.107"}],
            "note": null
          }
        ]
      },
      "… 1 more"
    ]
  ]
}
```
<!-- end -->

#### `POST /words/{entry_id}/explain`

How a form was made: `parts`, one `simple` sentence, then the `steps`. Send the `features` of the clicked form, and its `text.slp1` when the box holds several forms.

<!-- example explain_form -->
```http
POST /api/v1/words/gam.v1/explain
{"features": {"pos": "v", "lakara": "lat", "person": 3, "number": 1, "voice": "active", "pada": "P"}, "text": "gacCati"}
```
```json
{
  "form": {
    "text": {"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"},
    "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lat", "pada": "P", "voice": "active"},
    "status": "usual",
    "attested": null,
    "rules": [{"id": "1.3.78"}],
    "note": null
  },
  "parts": [[{"slp1": "gam", "deva": "गम्", "iast": "gam"}, "… 1 more"], [{"slp1": "a", "deva": "अ", "iast": "a"}, "… 1 more"], "… 1 more"],
  "simple": {
    "hi": "“गच्छति” “गम्” (जाना) का वह रूप है जो “वर्तमान” बताता है; काम करने वाला: “वह”।",
    "en": "“gacchati” is the “present” form of gam (to go); the doer is “he, she, it”."
  },
  "steps": [
    {
      "rule": {"id": "3.2.123"},
      "before": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
      "after": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
      "say": {
        "hi": "हमें “वर्तमान” का रूप चाहिए। जो अभी हो रहा है, रोज़ होता है, या हमेशा सच है। व्याकरण में न …",
        "en": "We want the “present” form. What is happening now, happens regularly, or is always true. N …"
      }
    },
    {
      "rule": {"id": "3.4.78"},
      "before": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
      "after": {"slp1": "gam + ti", "deva": "गम् + ति", "iast": "gam + ti"},
      "say": {"hi": "“कौन, कितने” बताने वाला अंतिम टुकड़ा जुड़ता है। यहाँ: “वह”।", "en": "The last piece is added: it tells who acts and how many. Here: “he, she, it”."}
    },
    "… 4 more"
  ]
}
```
<!-- end -->

#### `POST /words/describe`

Features in words, for a label you don't have yet. Same order as sent.

<!-- example describe_forms -->
```http
POST /api/v1/words/describe
{"features": [{"pos": "n", "gender": "m", "case": 2, "number": 1}, {"pos": "v", "lakara": "lat", "person": 3, "number": 1, "voice": "active", "pada": "P"}]}
```
```json
[
  {"hi": "पुंलिंग, द्वितीया एकवचन", "en": "masculine, accusative singular"},
  {"hi": "लट् (वर्तमान), प्रथम पुरुष (वह, वे), एकवचन", "en": "present, he, she, it / they, singular"}
]
```
<!-- end -->

#### `PUT /words/{entry_id}/practice`

"Save to practise": the word comes back from tomorrow on. `in_practice` in the panel says whether it is saved already.

<!-- example save_word -->
```http
PUT /api/v1/words/gam.v1/practice
```
```json
{
  "id": "gam.v1",
  "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
  "kind": {"hi": "क्रिया", "en": "verb"},
  "meaning": {"hi": "जाना", "en": "to go"},
  "hindi_missing": false,
  "reviewed": false,
  "level": 1,
  "rank": 31
}
```
<!-- end -->

#### `DELETE /words/{entry_id}/practice`

Take it out again.

<!-- example drop_word -->
```http
DELETE /api/v1/words/gam.v1/practice
```
```json
{
  "id": "gam.v1",
  "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
  "kind": {"hi": "क्रिया", "en": "verb"},
  "meaning": {"hi": "जाना", "en": "to go"},
  "hindi_missing": false,
  "reviewed": false,
  "level": 1,
  "rank": 31
}
```
<!-- end -->

## 3. Dictionary

#### `GET /dictionary/search`

One box for everything: Sanskrit in any script and any form, Hindi, English. The commonest words come first. Suitable for results as you type; wait about 150 ms between requests.

- `matched: "form"` means a changed form was typed, and `form` holds it: "गच्छति is a form of गम्".
- `read_as` tells how Latin letters were understood.
- `lang=hi` or `lang=en` keeps to meanings in that language, for a word that is both, such as "jal".

<!-- example search_dictionary -->
```http
GET /api/v1/dictionary/search?q=गच्छति&limit=2
```
```json
{
  "query": "गच्छति",
  "read_as": [{"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"}],
  "hits": [
    {
      "entry": {
        "id": "gam.v1",
        "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
        "pos": "v",
        "nominal": null,
        "verb": {"root": "gam", "gana": 1, "prefixes": [], "upadesha": "ga\\mx~", "padas": ["P"], "derived": ""},
        "senses": [
          {
            "id": "gam.v1#1",
            "en": "to go",
            "hi": "जाना",
            "hi_by": "sanstok",
            "usage": "classical",
            "note": null,
            "case_note": {
              "hi": "जहाँ जाना हो, वह द्वितीया (रामम्) में; चलकर जाने के अर्थ में चतुर्थी (रामाय) भी ठीक। सप्तमी नहीं।",
              "en": "The place you go to is in the accusative (rāmam); the dative is also right for real moveme …"
            },
            "frames": [{"role": "agent", "cases": [1], "question": {"hi": "कौन?", "en": "who?"}, "required": true, "status": "rule", "voice": null, "note": null}, "… 4 more"],
            "examples": [
              {
                "text": {"slp1": "bAlakaH grAmam gacCati", "deva": "बालकः ग्रामम् गच्छति", "iast": "bālakaḥ grāmam gacchati"},
                "meaning": {"hi": "लड़का गाँव जाता है।", "en": "The boy goes to the village."},
                "source": null,
                "composed": true
              }
            ],
            "source": {"id": "vaidya", "where": "gam, p. 235", "url": ""},
            "reviewed": false
          },
          "… 31 more"
        ],
        "count": 18772,
        "rank": 31,
        "level": 1,
        "false_friend": null,
        "synonyms": ["yA.v2", "i.v2", "pra-yA.v2", "gA.v1"],
        "near": [{"entry_id": "yA.v2", "difference": {"hi": "अर्थ वही; पुस्तकों में अधिक, बोलचाल में गम्", "en": "same meaning; more literary, while gam is the everyday word"}}],
        "topics": ["motion"],
        "related": ["gati.n", "… 21 more"],
        "parts": []
      },
      "matched": "form",
      "form": {
        "text": {"slp1": "gacCati", "deva": "गच्छति", "iast": "gacchati"},
        "features": {"pos": "v", "number": 1, "person": 3, "lakara": "lat", "pada": "P", "voice": "active"},
        "status": "usual",
        "attested": null,
        "rules": [],
        "note": null
      },
      "score": 0.96
    },
    {
      "entry": {
        "id": "doza.n",
        "lemma": {"slp1": "doza", "deva": "दोष", "iast": "doṣa"},
        "pos": "n",
        "nominal": {"stem": "doza", "pos": "n", "genders": ["m"], "feminine": "", "only_number": null, "klass": ""},
        "verb": null,
        "senses": [
          {
            "id": "doza.n#1",
            "en": "fault, defect",
            "hi": "दोष, ऐब, ग़लती",
            "hi_by": "sanstok",
            "usage": "classical",
            "note": null,
            "case_note": null,
            "frames": [],
            "examples": [
              {
                "text": {
                  "slp1": "rAjemdranepaTyaviDAnaSoBA tasyoditAsIt punaruktadozA",
                  "deva": "राजेम्द्रनेपथ्यविधानशोभा तस्योदितासीत् पुनरुक्तदोषा",
                  "iast": "rājemdranepathyavidhānaśobhā tasyoditāsīt punaruktadoṣā"
                },
                "meaning": {"hi": "", "en": ""},
                "source": {"id": "vaidya", "where": "Vaidya, R.xiv.9, M.i.107, viii.205", "url": ""},
                "composed": false
              }
            ],
            "source": {"id": "vaidya", "where": "doza, p. 345", "url": ""},
            "reviewed": false
          },
          "… 39 more"
        ],
        "count": 4727,
        "rank": 125,
        "level": 2,
        "false_friend": null,
        "synonyms": [],
        "near": [],
        "topics": ["faults"],
        "related": ["duz.v4"],
        "parts": []
      },
      "matched": "fuzzy",
      "form": null,
      "score": 0.5297
    }
  ]
}
```
<!-- end -->

#### `GET /dictionary/{entry_id}`

The page of one word.

- `false_friend`: a warning when the Hindi word means something else.
- `case_note` of a meaning: which cases a verb needs, in plain words.
- `synonyms`, `related` and `parts` are ids: `/words?id=…&id=…` turns them into lines to show. `near` explains how a similar word differs.

<!-- example get_entry -->
```http
GET /api/v1/dictionary/deva.n
```
```json
{
  "id": "deva.n",
  "lemma": {"slp1": "deva", "deva": "देव", "iast": "deva"},
  "pos": "n",
  "nominal": {"stem": "deva", "pos": "n", "genders": ["m"], "feminine": "", "only_number": null, "klass": ""},
  "verb": null,
  "senses": [
    {
      "id": "deva.n#1",
      "en": "god, deity",
      "hi": "देवता",
      "hi_by": "sanstok",
      "usage": "classical",
      "note": null,
      "case_note": null,
      "frames": [],
      "examples": [
        {
          "text": {"slp1": "BaktaH devam namati", "deva": "भक्तः देवम् नमति", "iast": "bhaktaḥ devam namati"},
          "meaning": {"hi": "भक्त देवता को प्रणाम करता है।", "en": "The devotee bows to the god."},
          "source": null,
          "composed": true
        }
      ],
      "source": {"id": "vaidya", "where": "deva, p. 342", "url": ""},
      "reviewed": false
    },
    {
      "id": "deva.n#2",
      "en": "Hindu deity",
      "hi": "",
      "hi_by": "",
      "usage": "",
      "note": null,
      "case_note": null,
      "frames": [],
      "examples": [],
      "source": {"id": "dcs", "where": "tagged senses", "url": ""},
      "reviewed": false
    },
    "… 28 more"
  ],
  "count": 23444,
  "rank": 24,
  "level": 1,
  "false_friend": null,
  "synonyms": [],
  "near": [],
  "topics": ["religion"],
  "related": ["div.v4"],
  "parts": []
}
```
<!-- end -->

#### `GET /words`

Several words in one line each, up to 100 at a time. Ids that are not found are left out.

<!-- example list_words -->
```http
GET /api/v1/words?id=deva.n&id=mitra.n
```
```json
[
  {
    "id": "deva.n",
    "lemma": {"slp1": "deva", "deva": "देव", "iast": "deva"},
    "kind": {"hi": "पुंलिंग संज्ञा", "en": "masculine noun"},
    "meaning": {"hi": "देवता", "en": "god, deity"},
    "hindi_missing": false,
    "reviewed": false,
    "level": 1,
    "rank": 24
  },
  {
    "id": "mitra.n",
    "lemma": {"slp1": "mitra", "deva": "मित्र", "iast": "mitra"},
    "kind": {"hi": "नपुंसकलिंग संज्ञा", "en": "neuter noun"},
    "meaning": {"hi": "मित्र, दोस्त", "en": "friend"},
    "hindi_missing": false,
    "reviewed": false,
    "level": 1,
    "rank": 368
  }
]
```
<!-- end -->

#### `GET /words/by-lemma`

The dictionary words with this basic form. Passages give a `lemma`, not an id.

<!-- example find_lemma -->
```http
GET /api/v1/words/by-lemma?q=mitra
```
```json
[
  {
    "id": "mitra.n",
    "lemma": {"slp1": "mitra", "deva": "मित्र", "iast": "mitra"},
    "kind": {"hi": "नपुंसकलिंग संज्ञा", "en": "neuter noun"},
    "meaning": {"hi": "मित्र, दोस्त", "en": "friend"},
    "hindi_missing": false,
    "reviewed": false,
    "level": 1,
    "rank": 368
  }
]
```
<!-- end -->

#### `GET /words/{entry_id}/examples`

Lines from old texts with the word, without translation. `hits` count in `text.slp1`; to highlight in Devanagari, look for the word instead.

<!-- example word_examples -->
```http
GET /api/v1/words/gam.v1/examples?limit=2
```
```json
[
  {
    "text": {"slp1": "punar na tatra gamizyAmi", "deva": "पुनर् न तत्र गमिष्यामि", "iast": "punar na tatra gamiṣyāmi"},
    "hits": [[15, 24]],
    "work": {"hi": "हितोपदेश", "en": "Hitopadeśa"},
    "author": {"hi": "नारायण", "en": "Nārāyaṇa"},
    "location": "Hitop, 3, 17.6",
    "prose": true,
    "source": "dcs"
  },
  {
    "text": {"slp1": "tad anena saha na gacCAmi", "deva": "तद् अनेन सह न गच्छामि", "iast": "tad anena saha na gacchāmi"},
    "hits": [[18, 25]],
    "work": {"hi": "हितोपदेश", "en": "Hitopadeśa"},
    "author": {"hi": "नारायण", "en": "Nārāyaṇa"},
    "location": "Hitop, 3, 22.5",
    "prose": true,
    "source": "dcs"
  }
]
```
<!-- end -->

#### `GET /words/{entry_id}/frames`

What a verb asks for, as questions with their cases. For "Build a sentence".

<!-- example word_frames -->
```http
GET /api/v1/words/gam.v1/frames?voice=active
```
```json
[
  {"role": "agent", "cases": [1], "question": {"hi": "कौन?", "en": "who?"}, "required": true, "status": "rule", "voice": null, "note": null},
  {
    "role": "place",
    "cases": [2, 4],
    "question": {"hi": "कहाँ?", "en": "where to?"},
    "required": true,
    "status": "rule",
    "voice": null,
    "note": {
      "hi": "सचमुच चलकर जाना हो तो द्वितीया या चतुर्थी; मन से जाना हो या रास्ता बताना हो तो केवल द्वितीया",
      "en": "for real movement, accusative or dative; for going in thought, or for the road itself, onl …"
    }
  },
  "… 3 more"
]
```
<!-- end -->

#### `GET /dictionary/browse`

By learner level (1 to 5), by topic, or both; the commonest first. Go on with `offset` while `more` is true.

<!-- example browse_dictionary -->
```http
GET /api/v1/dictionary/browse?level=1&topic=nature&limit=2
```
```json
{
  "words": [
    {
      "id": "agni.n",
      "lemma": {"slp1": "agni", "deva": "अग्नि", "iast": "agni"},
      "kind": {"hi": "पुंलिंग संज्ञा", "en": "masculine noun"},
      "meaning": {"hi": "आग, अग्नि", "en": "fire"},
      "hindi_missing": false,
      "reviewed": false,
      "level": 1,
      "rank": 29
    },
    {
      "id": "Pala.n",
      "lemma": {"slp1": "Pala", "deva": "फल", "iast": "phala"},
      "kind": {"hi": "नपुंसकलिंग संज्ञा", "en": "neuter noun"},
      "meaning": {"hi": "फल", "en": "fruit"},
      "hindi_missing": false,
      "reviewed": false,
      "level": 1,
      "rank": 85
    }
  ],
  "more": true
}
```
<!-- end -->

#### `GET /dictionary/topics`

The topics to browse by.

<!-- example list_topics -->
```http
GET /api/v1/dictionary/topics
```
```json
[{"id": "virtue", "title": {"hi": "अच्छे गुण", "en": "Virtues"}, "words": 157}, {"id": "work", "title": {"hi": "काम", "en": "Work"}, "words": 157}, "… 51 more"]
```
<!-- end -->

## 4. Learn

#### `GET /lessons`

The course map. `state` of a lesson: `done`, `next`, `open`, or `coming` when it is not written yet.

<!-- example course_map -->
```http
GET /api/v1/lessons?stage=A
```
```json
{
  "next_lesson": "A01",
  "stages": [
    {
      "id": "A",
      "title": {"hi": "नींव", "en": "Foundations"},
      "goal": {"hi": "आप अपने दिन के बारे में छोटे, सही वाक्य लिख लेंगे।", "en": "You can write short, correct sentences about your own day."},
      "done": 0,
      "lessons": [
        {
          "id": "A01",
          "title": {"hi": "आज मैं लिखता हूँ", "en": "Today I write"},
          "goal": {"hi": "आप अपने बारे में एक सच्चा वाक्य लिख सकेंगे।", "en": "You can write one true sentence about yourself."},
          "minutes": 15,
          "skills": ["tense.lat.1.s", "script.final-a", "syntax.negation"],
          "words": 9,
          "state": "next"
        },
        "… 19 more"
      ]
    }
  ]
}
```
<!-- end -->

#### `GET /lessons/{lesson_id}`

A lesson is a list of `steps`; `kind` says which part is filled.

| `kind` | Show |
|---|---|
| `explain` | `text`, in Markdown |
| `example` | `example`: Sanskrit and meaning. Some have a `text` to stand above it |
| `table` | `text` above, then `table`: fetch `/words/{entry}/tables/{table}`, with each value of `only` in the address: `?case=1&case=2&number=1` |
| `exercise` | `exercise` |
| `read` | `text` above, then `example`: a short passage to read. Show its `meaning` only when the learner asks for it. (`passage`, an id for `/library/passages/{passage}`, is empty in every lesson so far) |
| `write` | `text` as the task, and `exercise` if there is one |
| `rule` | `rule`: fetch `/library/rules/{rule}` |

**Options** of an exercise come apart by language: `options[].text` has `hi` and `en`. They may hold `**bold**` Markdown. For `match`, `left` is the left half and `text` the right one. `answers` is always empty; ask `/exercises/answer` when the learner wants to see them.

<!-- example get_lesson -->
```http
GET /api/v1/lessons/A07
```
```json
{
  "id": "A07",
  "stage": "A",
  "order": 7,
  "title": {"hi": "कहाँ जाते हैं", "en": "Where we go"},
  "goal": {"hi": "आप लिख सकेंगे कि कौन कहाँ जाता और कहाँ आता है।", "en": "You can write where someone goes and comes."},
  "minutes": 20,
  "needs": ["A06"],
  "words": ["vidyAlaya.n", "grAma.n", "… 8 more"],
  "skills": ["govern.gam"],
  "steps": [
    {
      "kind": "explain",
      "text": {
        "hi": "\"मैं विद्यालय जाता हूँ।\" हिन्दी में \"विद्यालय\" पर कोई चिह्न नहीं, इसलिए मन करता है कि संस् …",
        "en": "\"I go to school.\" Hindi puts no mark on the place, so one is tempted to use the form that  …"
      },
      "example": null,
      "table": null,
      "exercise": null,
      "passage": null,
      "rule": null
    },
    {
      "kind": "explain",
      "text": {
        "hi": "### जगहें\n\n| पुल्लिंग | नपुंसक |\n|---|---|\n| **विद्यालयः** (विद्यालय) | **नगरम्** (नगर, शह …",
        "en": "### Places\n\n| Masculine | Neuter |\n|---|---|\n| **विद्यालयः** (school) | **नगरम्** (town, c …"
      },
      "example": null,
      "table": null,
      "exercise": null,
      "passage": null,
      "rule": null
    },
    "… 15 more"
  ]
}
```
<!-- end -->

#### `POST /exercises/grade`

What to send as `answer`:

| `kind` of the exercise | `answer` |
|---|---|
| `choose` | The number of the option, as text: `"0"` |
| `match` | The options come as right pairs: shuffle the right halves on the screen, but keep their numbers. Send those numbers in the order of the left halves: `[0, 2, 1]` |
| `order` | The words in the chosen order: `["अहं", "पठामि"]` |
| all others | What was typed, in any script |

`lang` is the language of a typed meaning, `help` the number of hints opened.

What comes back as `outcome`:

| `outcome` | Meaning |
|---|---|
| `right` | Right. Other correct answers count too |
| `nearly` | A small slip: show `graded.message` and `graded.expected` |
| `not_yet` | Show the message and offer the hints |
| `you_decide` | The program cannot tell. Show both answers, ask "do they mean the same?", and send the decision to `/exercises/settle` |
| `saved` | Free writing that could not be checked, or in which too many words are unknown: kept, but not marked and not counted |

`graded.verdict` says it more finely: `also` is right though not on our list, `other` is right but not the form being practised. The message explains both.

<!-- example grade_exercise -->
```http
POST /api/v1/exercises/grade
{"exercise_id": "A01-8", "answer": "sadA paThAmi", "lang": "hi", "help": 0}
```
```json
{
  "graded": {"correct": true, "close": false, "verdict": "right", "message": {"hi": "सही।", "en": "Right."}, "expected": [], "diagnostics": []},
  "outcome": "right",
  "recorded": true
}
```
<!-- end -->

#### `POST /exercises/settle`

After `you_decide`: `graded` as it came, and `same` as the learner decided. Nothing is counted until this is sent.

<!-- example settle_exercise -->
```http
POST /api/v1/exercises/settle
{
  "exercise_id": "A01-7",
  "graded": {
    "correct": false,
    "close": false,
    "verdict": "unsure",
    "message": {"hi": "हमारा उत्तर: आज मैं नहीं जाता", "en": "Our answer: Today I do not go"},
    "expected": [],
    "diagnostics": [
      {
        "code": "answer.unlisted",
        "level": "check",
        "start": 0,
        "end": 0,
        "title": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"},
        "hints": [],
        "explain": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"},
        "rules": [],
        "confidence": 0.5
      }
    ]
  },
  "same": true
}
```
```json
{
  "graded": {
    "correct": true,
    "close": false,
    "verdict": "right",
    "message": {"hi": "हमारा उत्तर: आज मैं नहीं जाता", "en": "Our answer: Today I do not go"},
    "expected": [],
    "diagnostics": []
  },
  "outcome": "right",
  "recorded": true
}
```
<!-- end -->

#### `GET /exercises/answer`

"Show me the answer": `sanskrit`, `options`, `pairs` or `meanings`, depending on the kind.

<!-- example show_answer -->
```http
GET /api/v1/exercises/answer?exercise_id=A01-8
```
```json
{
  "sanskrit": [{"slp1": "aham sadA paWAmi", "deva": "अहम् सदा पठामि", "iast": "aham sadā paṭhāmi"}, {"slp1": "sadA paWAmi", "deva": "सदा पठामि", "iast": "sadā paṭhāmi"}],
  "options": [],
  "pairs": [],
  "meanings": null,
  "explain": null
}
```
<!-- end -->

#### `POST /lessons/{lesson_id}/complete`

When the last step is done. The words and skills of the lesson start coming back tomorrow.

<!-- example complete_lesson -->
```http
POST /api/v1/lessons/A01/complete
```
```json
{
  "stage": "A",
  "lessons_done": ["A01"],
  "next_lesson": "A02",
  "due": 0,
  "words_known": 2,
  "skills": [
    {"id": "syntax.negation", "title": {"hi": "न और निषेध", "en": "negation"}, "strength": 0.5, "seen": 1, "last": "2026-12-24"},
    {"id": "tense.lat.1.s", "title": {"hi": "मैं: -आमि", "en": "I: -āmi"}, "strength": 0.5, "seen": 1, "last": "2026-12-24"}
  ],
  "samples": []
}
```
<!-- end -->

#### `GET /drills/topics`

Everything one can practise. `fresh: true` means that new exercises can be made.

<!-- example drill_topics -->
```http
GET /api/v1/drills/topics
```
```json
[
  {"id": "script.final-a", "title": {"hi": "शब्द के अंत का अ बोलना", "en": "speaking the final a"}, "strength": null, "seen": 0, "fresh": false},
  {"id": "script.visarga", "title": {"hi": "विसर्ग ः", "en": "the sign ः (visarga)"}, "strength": null, "seen": 0, "fresh": true},
  "… 194 more"
]
```
<!-- end -->

#### `GET /drills`

Exercises on one topic, or on one word with `skill=word:gam.v1`. Mark them with `/exercises/grade`. They are forgotten when the program stops; an old one then gives 404 `exercise.not_found`: fetch new ones.

<!-- example make_drill -->
```http
GET /api/v1/drills?skill=case.2.s&n=2
```
```json
[
  {
    "id": "drill:310f84f7a5f6",
    "kind": "choose",
    "prompt": {"hi": "इस वाक्य में **श्लोकम्** का काम क्या है?", "en": "What does **श्लोकम्** do in this sentence?"},
    "show": {"slp1": "SikzikA SlokaM liKati.", "deva": "शिक्षिका श्लोकं लिखति।", "iast": "śikṣikā ślokaṃ likhati."},
    "options": [{"left": null, "text": {"hi": "“किससे, किसके साथ” (साधन या साथ, तृतीया)", "en": "with or by what (instrumental)"}}, "… 3 more"],
    "answers": [],
    "hints": [],
    "explain": {"hi": "शिक्षिका श्लोक लिखती हैं। (एक शिक्षिका)", "en": "The woman teacher writes the verse."},
    "skills": ["case.2.s", "word:Sloka.n"],
    "source": null
  },
  {
    "id": "drill:c162041a695f",
    "kind": "choose",
    "prompt": {"hi": "गुरु पानी पीते हैं। (एक गुरु)", "en": "The guru drinks water."},
    "show": {"slp1": "guruH ___ pibati.", "deva": "गुरुः ___ पिबति।", "iast": "guruḥ ___ pibati."},
    "options": [{"left": null, "text": {"hi": "**जलात्**", "en": "**जलात्**"}}, "… 3 more"],
    "answers": [],
    "hints": [],
    "explain": null,
    "skills": ["case.2.s", "word:jala.n"],
    "source": null
  }
]
```
<!-- end -->

### Placement check

Optional: "start with lesson 1" must always be possible.

#### `GET /placement`

The items, the free piece, and `levels`: descriptions from which the learner picks the one that fits the piece.

<!-- example get_placement -->
```http
GET /api/v1/placement
```
```json
{
  "title": {"hi": "कहाँ से शुरू करें?", "en": "Where should you start?"},
  "minutes": 35,
  "intro": {
    "hi": "यह परीक्षा नहीं है। इससे केवल यह पता चलता है कि कौन-सा पाठ आपके लिए पहला हो। जो न आए, उसे  …",
    "en": "This is not an exam. It only shows which lesson should be your first. Leave blank whatever …"
  },
  "marking": [
    {"hi": "सन्धि की जाँच नहीं होती: बालको विद्यालयं गच्छति उतना ही सही है जितना बालकः विद्यालयं गच्छति।", "en": "Joined and unjoined spellings are equally right."},
    {"hi": "शब्दों का क्रम कोई भी हो सकता है।", "en": "Any word order is right."},
    "… 1 more"
  ],
  "items": [
    {
      "exercise": {
        "id": "P-1",
        "kind": "to_sanskrit",
        "prompt": {"hi": "लड़का विद्यालय जाता है।", "en": "The boy goes to school."},
        "show": null,
        "options": [],
        "answers": [],
        "hints": [],
        "explain": null,
        "skills": ["govern.gam"],
        "source": null
      },
      "stage": "A",
      "tests": {"hi": "जाने का लक्ष्य: द्वितीया या चतुर्थी, सप्तमी नहीं (२.३.१२)", "en": "The goal of going: accusative or dative, not locative (2.3.12)"},
      "scored": true,
      "minutes": null
    },
    {
      "exercise": {
        "id": "P-2",
        "kind": "to_sanskrit",
        "prompt": {"hi": "वे दोनों पढ़ते हैं।", "en": "The two of them read."},
        "show": null,
        "options": [],
        "answers": [],
        "hints": [],
        "explain": null,
        "skills": ["tense.lat.3.d", "agree.verb"],
        "source": null
      },
      "stage": "A",
      "tests": {"hi": "द्विवचन (१.४.२२)", "en": "The dual (1.4.22)"},
      "scored": true,
      "minutes": null
    },
    "… 12 more"
  ],
  "levels": [
    {"hi": "लेख में अपनी शैली है", "en": "the free piece already has a style of its own"},
    {"hi": "लेख एक पन्ना भर है, भूलें छोटी हैं", "en": "the free piece fills a page with only small errors"},
    "… 3 more"
  ]
}
```
<!-- end -->

#### `POST /placement/grade`

Marks one item and records nothing. Keep the results.

<!-- example grade_placement -->
```http
POST /api/v1/placement/grade
{"item_id": "P-1", "answer": "बालकः विद्यालयं गच्छति"}
```
```json
{
  "graded": {"correct": true, "close": false, "verdict": "right", "message": {"hi": "सही।", "en": "Right."}, "expected": [], "diagnostics": []},
  "outcome": "right",
  "recorded": false
}
```
<!-- end -->

#### `POST /placement/suggest`

All results together: where to begin, and why.

<!-- example suggest_start -->
```http
POST /api/v1/placement/suggest
{"results": {"P-1": true, "P-2": false}, "level": null}
```
```json
{
  "lesson": "A01",
  "reason": {"hi": "सही उत्तर: 12 में से 1। इस हिसाब से पाठ A01 से शुरू करना ठीक रहेगा।", "en": "Right answers: 1 of 12. That points to lesson A01 as the place to begin."}
}
```
<!-- end -->

#### `POST /placement/begin`

The learner agrees. Earlier lessons stay open.

<!-- example begin_at -->
```http
POST /api/v1/placement/begin
{"lesson": "A01"}
```
```json
{"stage": "A", "lessons_done": [], "next_lesson": "A01", "due": 0, "words_known": 0, "skills": [], "samples": []}
```
<!-- end -->

## 5. Review

#### `GET /review`

What comes back today. Ask for a few cards at a time, show one, and ask again when they are done. `done: true` with its `message` is the clear end. `origin` says whether a card comes from a lesson, a saved word or a mistake.

<!-- example review_today -->
```http
GET /api/v1/review?n=1
```
```json
{
  "cards": [
    {
      "id": "mistake:agree.verb",
      "exercise": {
        "id": "drill:cf68becd8b28",
        "kind": "fill",
        "prompt": {"hi": "हम दोनों घर में रहते हैं। (शब्द: **वसति**)", "en": "We two live in the house. (Word: **वसति**)"},
        "show": {"slp1": "AvAM gfhe ___.", "deva": "आवां गृहे ___।", "iast": "āvāṃ gṛhe ___."},
        "options": [],
        "answers": [],
        "hints": [],
        "explain": null,
        "skills": ["agree.verb", "tense.lat.1.d", "word:vas.v1"],
        "source": null
      },
      "due": "2026-12-23",
      "interval_days": 0.0,
      "ease": 2.2,
      "lapses": 0,
      "origin": "mistake"
    }
  ],
  "due": 13,
  "done": false,
  "message": {"hi": "आज के लिए 13 बचे हैं।", "en": "13 left for today."}
}
```
<!-- end -->

#### `POST /review/{card_id}`

Like `/exercises/grade`, and plans when the card returns: `card.due`. `due` is how many are left today.

<!-- example answer_card -->
```http
POST /api/v1/review/mistake:agree.verb
{"exercise_id": "drill:cf68becd8b28", "answer": "vasAvaH"}
```
```json
{
  "graded": {"correct": true, "close": false, "verdict": "right", "message": {"hi": "सही।", "en": "Right."}, "expected": [], "diagnostics": []},
  "outcome": "right",
  "recorded": true,
  "card": {
    "id": "mistake:agree.verb",
    "exercise": {
      "id": "drill:cf68becd8b28",
      "kind": "fill",
      "prompt": {"hi": "हम दोनों घर में रहते हैं। (शब्द: **वसति**)", "en": "We two live in the house. (Word: **वसति**)"},
      "show": {"slp1": "AvAM gfhe ___.", "deva": "आवां गृहे ___।", "iast": "āvāṃ gṛhe ___."},
      "options": [],
      "answers": [],
      "hints": [],
      "explain": null,
      "skills": ["agree.verb", "tense.lat.1.d", "word:vas.v1"],
      "source": null
    },
    "due": "2026-12-27",
    "interval_days": 3.0,
    "ease": 2.22,
    "lapses": 0,
    "origin": "mistake"
  },
  "due": 12
}
```
<!-- end -->

#### `POST /review/{card_id}/settle`

After `you_decide`.

<!-- example settle_card -->
```http
POST /api/v1/review/skill:syntax.negation/settle
{
  "exercise_id": "drill:709e47e2b66c",
  "graded": {
    "correct": false,
    "close": false,
    "verdict": "unsure",
    "message": {"hi": "हमारा उत्तर: आज मैं नहीं जाता", "en": "Our answer: Today I do not go"},
    "expected": [],
    "diagnostics": [
      {
        "code": "answer.unlisted",
        "level": "check",
        "start": 0,
        "end": 0,
        "title": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"},
        "hints": [],
        "explain": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"},
        "rules": [],
        "confidence": 0.5
      }
    ]
  },
  "same": false
}
```
```json
{
  "graded": {
    "correct": false,
    "close": false,
    "verdict": "wrong",
    "message": {"hi": "हमारा उत्तर: आज मैं नहीं जाता", "en": "Our answer: Today I do not go"},
    "expected": [],
    "diagnostics": []
  },
  "outcome": "not_yet",
  "recorded": true,
  "card": {
    "id": "skill:syntax.negation",
    "exercise": {
      "id": "drill:709e47e2b66c",
      "kind": "type_form",
      "prompt": {"hi": "इसे “नहीं” के साथ लिखिए। (आदमी नदी में नहीं नहाता है।)", "en": "Say that it is not so. (The man does not bathe in the river.)"},
      "show": {"slp1": "naraH nadyAM snAti.", "deva": "नरः नद्यां स्नाति।", "iast": "naraḥ nadyāṃ snāti."},
      "options": [],
      "answers": [],
      "hints": [],
      "explain": null,
      "skills": ["syntax.negation"],
      "source": null
    },
    "due": "2026-12-25",
    "interval_days": 1.0,
    "ease": 2.0,
    "lapses": 1,
    "origin": "lesson"
  },
  "due": 11
}
```
<!-- end -->

## 6. Library

#### `GET /library/passages`

Model passages, the easiest first; `level` and `tag` narrow them.

<!-- example list_passages -->
```http
GET /api/v1/library/passages?level=1
```
```json
[
  {
    "id": "mama-grham",
    "level": 1,
    "kind": "reader",
    "title": {"hi": "मेरा घर", "en": "My home"},
    "author": {"hi": "sanstok", "en": "sanstok"},
    "work": {"hi": "sanstok के लिए लिखा गया", "en": "Written for sanstok"},
    "start": {
      "slp1": "etat mama gfham . atra mama mAtA vasati . aham api atra vasAmi .",
      "deva": "एतत् मम गृहम् । अत्र मम माता वसति । अहम् अपि अत्र वसामि ।",
      "iast": "etat mama gṛham . atra mama mātā vasati . aham api atra vasāmi ."
    },
    "words": 11,
    "tags": ["home", "beginner"],
    "composed": true
  },
  {
    "id": "pratah",
    "level": 1,
    "kind": "reader",
    "title": {"hi": "सवेरा", "en": "Morning"},
    "author": {"hi": "sanstok", "en": "sanstok"},
    "work": {"hi": "sanstok के लिए लिखा गया", "en": "Written for sanstok"},
    "start": {
      "slp1": "praBAtaM Bavati . sUryaH udeti . KagAH kUjanti . bAlaH uttizWati . saH mAtaraM n",
      "deva": "प्रभातं भवति । सूर्यः उदेति । खगाः कूजन्ति । बालः उत्तिष्ठति । सः मातरं नमति ।",
      "iast": "prabhātaṃ bhavati . sūryaḥ udeti . khagāḥ kūjanti . bālaḥ uttiṣṭhati . saḥ mātar"
    },
    "words": 11,
    "tags": ["nature", "beginner", "time"],
    "composed": true
  },
  "… 14 more"
]
```
<!-- end -->

#### `GET /library/passages/{passage_id}`

Text, word-by-word meaning, translation (hide it until asked), what makes it work, one exercise. For the panel of a word, give its `lemma` to `/words/by-lemma`.

<!-- example get_passage -->
```http
GET /api/v1/library/passages/mama-grham
```
```json
{
  "id": "mama-grham",
  "level": 1,
  "kind": "reader",
  "title": {"hi": "मेरा घर", "en": "My home"},
  "text": {
    "slp1": "etat mama gfham . atra mama mAtA vasati . aham api atra vasAmi .",
    "deva": "एतत् मम गृहम् । अत्र मम माता वसति । अहम् अपि अत्र वसामि ।",
    "iast": "etat mama gṛham . atra mama mātā vasati . aham api atra vasāmi ."
  },
  "words": [
    {
      "at": "एतत्",
      "word": {"slp1": "etat", "deva": "एतत्", "iast": "etat"},
      "lemma": {"slp1": "etad", "deva": "एतद्", "iast": "etad"},
      "features": {"pos": "pron", "gender": "n", "case": 1, "number": 1},
      "form": {"hi": "नपुंसकलिंग, प्रथमा एकवचन", "en": "neuter, nominative singular"},
      "parts": [],
      "meaning": {"hi": "यह", "en": "this"}
    },
    {
      "at": "मम",
      "word": {"slp1": "mama", "deva": "मम", "iast": "mama"},
      "lemma": {"slp1": "asmad", "deva": "अस्मद्", "iast": "asmad"},
      "features": {"pos": "pron", "case": 6, "number": 1},
      "form": {"hi": "षष्ठी एकवचन", "en": "genitive singular"},
      "parts": [],
      "meaning": {"hi": "मेरा", "en": "my"}
    },
    "… 9 more"
  ],
  "translation": {"hi": "यह मेरा घर है। यहाँ मेरी माँ रहती हैं। मैं भी यहीं रहता हूँ।", "en": "This is my home. My mother lives here. I live here too."},
  "works": [
    {"hi": "पहले वाक्य में क्रिया है ही नहीं; \"है\" अपने आप समझ लिया जाता है", "en": "The first sentence has no verb at all; \"is\" is understood"},
    {"hi": "तीनों वाक्य तीन-चार शब्दों के हैं और हर एक में एक ही बात है", "en": "Each sentence has three or four words and one thought"}
  ],
  "exercise": {
    "hi": "\"माता\" की जगह अपने घर के किसी और का नाम रखकर दूसरा वाक्य फिर लिखिए",
    "en": "Write the second sentence again with someone else from your home in place of mātā"
  },
  "author": {"hi": "sanstok", "en": "sanstok"},
  "work": {"hi": "sanstok के लिए लिखा गया", "en": "Written for sanstok"},
  "location": "",
  "composed": true,
  "tags": ["home", "beginner"],
  "source": null,
  "check": "unchecked",
  "note": null
}
```
<!-- end -->

#### `GET /library/idioms`

`q` searches in all languages. The same holds for maxims and sayings.

<!-- example list_idioms -->
```http
GET /api/v1/library/idioms?q=धैर्य
```
```json
[
  {
    "id": "dhairyam-avalamb",
    "phrase": {"slp1": "DEryamavalamb", "deva": "धैर्यमवलम्ब्", "iast": "dhairyamavalamb"},
    "present": {"slp1": "DEryam avalambate", "deva": "धैर्यम् अवलम्बते", "iast": "dhairyam avalambate"},
    "literal": {"hi": "धैर्य का सहारा लेना", "en": "hang on to courage"},
    "meaning": {"hi": "हिम्मत रखना, धीरज धरना", "en": "to take courage"},
    "use": {"hi": "ढाढ़स बँधाने का सबसे सीधा वाक्य: धैर्यम् अवलम्बस्व", "en": "The most direct way to hearten someone: dhairyam avalambasva"},
    "example": {
      "text": {
        "slp1": "tadatra DEryamavalambya pratIkAraScintyatAm",
        "deva": "तदत्र धैर्यमवलम्ब्य प्रतीकारश्चिन्त्यताम्",
        "iast": "tadatra dhairyamavalambya pratīkāraścintyatām"
      },
      "meaning": {"hi": "इसलिए अब धीरज रखकर कोई उपाय सोचिए", "en": "so take courage here and think of a remedy"},
      "source": {"id": "hitopadesa", "where": "1.32", "url": "https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/conllu/files/Hitopade%C5%9B …"},
      "composed": false
    },
    "hindi": "धीरज धरना, हिम्मत रखना",
    "readers": "wide",
    "tags": ["feeling", "courage", "letter", "speech"],
    "check": "checked",
    "note": null
  },
  {
    "id": "klaibyam-gam",
    "phrase": {"slp1": "klEbyaM gam", "deva": "क्लैब्यं गम्", "iast": "klaibyaṃ gam"},
    "present": {"slp1": "klEbyaM gacCati", "deva": "क्लैब्यं गच्छति", "iast": "klaibyaṃ gacchati"},
    "literal": {"hi": "कायरता की ओर जाना", "en": "go to unmanliness"},
    "meaning": {"hi": "हिम्मत हार जाना", "en": "to lose heart"},
    "use": {
      "hi": "प्रायः मना करने के लिए आता है। मूल शब्द में \"नपुंसकता\" का भाव है, इसलिए आज धैर्यम् अवलम्बस …",
      "en": "Mostly used to say \"do not\". The word itself means unmanliness, so today dhairyam avalamba …"
    },
    "example": {
      "text": {"slp1": "klEbyaM mA sma gamaH pArTa", "deva": "क्लैब्यं मा स्म गमः पार्थ", "iast": "klaibyaṃ mā sma gamaḥ pārtha"},
      "meaning": {"hi": "हे पार्थ, कायर मत बनो", "en": "do not give way to weakness, Pārtha"},
      "source": {"id": "gita", "where": "2.3", "url": "https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/conllu/files/Mah%C4%81bh%C4 …"},
      "composed": false
    },
    "hindi": "हिम्मत हारना",
    "readers": "wide",
    "tags": ["feeling", "courage"],
    "check": "checked",
    "note": null
  }
]
```
<!-- end -->

#### `GET /library/maxims`

A picture that settles a point.

<!-- example list_maxims -->
```http
GET /api/v1/library/maxims?q=crow
```
```json
[
  {
    "id": "kaka-taliya",
    "text": {"slp1": "kAkatAlIyanyAyaH", "deva": "काकतालीयन्यायः", "iast": "kākatālīyanyāyaḥ"},
    "literal": {"hi": "कौआ और ताड़ का फल", "en": "the crow and the palm fruit"},
    "meaning": {
      "hi": "कौआ ताड़ पर बैठा और उसी क्षण फल गिरा। दोनों में कारण का संबंध नहीं, केवल संयोग है",
      "en": "A crow sat on a palm and at that moment a fruit fell. Neither caused the other; it was chance"
    },
    "use": {"hi": "जब दो घटनाएँ केवल संयोग से साथ घटें", "en": "When two things happen together only by chance"},
    "example": {
      "text": {"slp1": "kAkatAlIyavatprAptaM dfzwvApi niDimagrataH", "deva": "काकतालीयवत्प्राप्तं दृष्ट्वापि निधिमग्रतः", "iast": "kākatālīyavatprāptaṃ dṛṣṭvāpi nidhimagrataḥ"},
      "meaning": {"hi": "संयोग से मिला ख़ज़ाना सामने देखकर भी", "en": "even on seeing before one a treasure that came by pure chance"},
      "source": {"id": "hitopadesa", "where": "0.35", "url": "https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/conllu/files/Hitopade%C5%9B …"},
      "composed": false
    },
    "hindi": "अंधे के हाथ बटेर",
    "readers": "wide",
    "tags": ["chance", "story", "argument"],
    "source": {"id": "jacob", "where": "part 1", "url": "https://archive.org/details/PKEQ_laukika-nyaya-anjalih-a-handful-of-popular-maxims-current …"},
    "check": "checked",
    "note": null
  },
  {
    "id": "kaka-danta-pariksha",
    "text": {"slp1": "kAkadantaparIkzAnyAyaH", "deva": "काकदन्तपरीक्षान्यायः", "iast": "kākadantaparīkṣānyāyaḥ"},
    "literal": {"hi": "कौए के दाँत जाँचना", "en": "examining a crow's teeth"},
    "meaning": {"hi": "कौए के दाँत होते ही नहीं, इसलिए उनकी जाँच बेकार है", "en": "A crow has no teeth, so the examination is useless"},
    "use": {"hi": "जब कोई खोजबीन बिना प्रयोजन की हो", "en": "When an inquiry has no purpose"},
    "example": {
      "text": {"slp1": "alam anayA kAkadantaparIkzayA", "deva": "अलम् अनया काकदन्तपरीक्षया", "iast": "alam anayā kākadantaparīkṣayā"},
      "meaning": {"hi": "कौए के दाँत गिनना अब बस कीजिए", "en": "enough of this counting of crow's teeth"},
      "source": null,
      "composed": true
    },
    "hindi": "बाल की खाल निकालना",
    "readers": "wide",
    "tags": ["argument", "essay", "satire"],
    "source": {"id": "jacob", "where": "part 1", "url": "https://archive.org/details/PKEQ_laukika-nyaya-anjalih-a-handful-of-popular-maxims-current …"},
    "check": "checked",
    "note": null
  },
  "… 1 more"
]
```
<!-- end -->

#### `GET /library/sayings`

`misquoted=true` gives the commonly misquoted ones, each with its `correction`.

<!-- example list_sayings -->
```http
GET /api/v1/library/sayings?misquoted=true
```
```json
[
  {
    "id": "janani-janmabhumih",
    "text": {"slp1": "jananI janmaBUmiSca svargAdapi garIyasI", "deva": "जननी जन्मभूमिश्च स्वर्गादपि गरीयसी", "iast": "jananī janmabhūmiśca svargādapi garīyasī"},
    "literal": {"hi": "माता और जन्मभूमि स्वर्ग से भी बढ़कर हैं", "en": "Mother and native land are greater than heaven"},
    "meaning": {"hi": "अपनी माँ और अपनी मिट्टी से बढ़कर कुछ नहीं", "en": "Nothing is dearer than one's mother and one's native soil"},
    "use": {"hi": "\"एक प्रसिद्ध उक्ति है\" लिखिए; \"वाल्मीकि\" या \"राम ने कहा\" मत लिखिए", "en": "Write \"a well-known saying\", not \"Vālmīki\" or \"Rāma said\""},
    "speaker": null,
    "hindi": "",
    "readers": "wide",
    "tags": ["misquoted", "homeland", "speech"],
    "source": {
      "id": "vacaspatya",
      "where": "entry जन्मभूमि, as a floating verse",
      "url": "https://sa.wikisource.org/wiki/%E0%A4%B5%E0%A4%BE%E0%A4%9A%E0%A4%B8%E0%A5%8D%E0%A4%AA%E0%A …"
    },
    "check": "checked",
    "note": null,
    "correction": {
      "verdict": "untraced",
      "belief": {"hi": "यह वाल्मीकि रामायण में राम का वचन है", "en": "Rāma says it in Vālmīki's Rāmāyaṇa"},
      "facts": {
        "hi": "रामायण के समीक्षित पाठ में यह पंक्ति नहीं है। कहा जाता है कि 1930 के मद्रास के एक संस्करण  …",
        "en": "The line is not in the critical text of the Rāmāyaṇa. A Madras edition of 1930 is reported …"
      },
      "instead": null
    }
  },
  {
    "id": "sarve-bhavantu",
    "text": {
      "slp1": "sarve Bavantu suKinaH sarve santu nirAmayAH . sarve BadrARi paSyantu mA kaScidduHKaBAgBavet",
      "deva": "सर्वे भवन्तु सुखिनः सर्वे सन्तु निरामयाः । सर्वे भद्राणि पश्यन्तु मा कश्चिद्दुःखभाग्भवेत्",
      "iast": "sarve bhavantu sukhinaḥ sarve santu nirāmayāḥ . sarve bhadrāṇi paśyantu mā kaścidduḥkhabhāgbhavet"
    },
    "literal": {
      "hi": "सब सुखी हों, सब नीरोग हों, सब भला देखें, किसी के हिस्से दुख न आए",
      "en": "May all be happy, may all be free of illness, may all see good, may no one have a share of sorrow"
    },
    "meaning": {"hi": "सबके कल्याण की प्रार्थना", "en": "A prayer for the good of all"},
    "use": {"hi": "\"एक पारंपरिक प्रार्थना\" लिखिए; \"उपनिषद\" मत लिखिए", "en": "Write \"a traditional prayer\"; do not write \"Upaniṣad\""},
    "speaker": null,
    "hindi": "",
    "readers": "wide",
    "tags": ["misquoted", "blessing", "speech", "letter"],
    "source": null,
    "check": "unchecked",
    "note": null,
    "correction": {
      "verdict": "untraced",
      "belief": {"hi": "यह उपनिषद का मंत्र है", "en": "It is a mantra from an Upaniṣad"},
      "facts": {
        "hi": "जिन उपनिषदों और पुराणों में खोजा गया, उनमें नहीं मिली। इससे बहुत मिलती-जुलती पंक्ति बौद्ध  …",
        "en": "It was not found in the Upaniṣads and Purāṇas searched. A very close wording stands in a B …"
      },
      "instead": null
    }
  },
  "… 20 more"
]
```
<!-- end -->

#### `GET /library/patterns`

Sentence patterns of great writers.

<!-- example list_patterns -->
```http
GET /api/v1/library/patterns?level=1
```
```json
[
  {
    "id": "object-command",
    "level": 1,
    "title": {"hi": "दो शब्द का आदेश", "en": "The two-word command"},
    "frame": {"slp1": "… vada", "deva": "… वद", "iast": "… vada"},
    "how": {
      "hi": "जिसके बारे में कहना है उसे द्वितीया (को) में रखिए, फिर आज्ञा की क्रिया (लोट्): सत्यम् + वद",
      "en": "Put the thing in the accusative, then the command form of the verb: satyam + vada"
    },
    "use": {"hi": "सलाह, विदाई, पत्र का अंतिम भाग", "en": "Advice, farewell, the end of a letter"},
    "example": {
      "text": {"slp1": "satyaM vada . DarmaM cara", "deva": "सत्यं वद । धर्मं चर", "iast": "satyaṃ vada . dharmaṃ cara"},
      "meaning": {"hi": "सच बोलो। धर्म पर चलो", "en": "Speak the truth. Do what is right"},
      "source": {"id": "taittiriyopanisad", "where": "1.11", "url": "https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/conllu/files/Taittir%C4%ABy …"},
      "composed": false
    },
    "try_it": {"hi": "अपने लिए दो शब्द के तीन आदेश लिखिए", "en": "Write three two-word commands to yourself"},
    "passage": "satyam-vada",
    "tags": ["teaching", "letter"],
    "check": "checked"
  },
  {
    "id": "asti-nama",
    "level": 1,
    "title": {"hi": "कहानी का दरवाज़ा", "en": "The door into a story"},
    "frame": {"slp1": "asti … nAma …", "deva": "अस्ति … नाम …", "iast": "asti … nāma …"},
    "how": {
      "hi": "अस्ति (है), फिर जगह सप्तमी (में) में, फिर नाम, \"नाम\", और वह क्या है: अस्ति … पर्वते … नाम  …",
      "en": "asti, \"there is\"; the place in the locative; the name; nāma; and what it is. The name and  …"
    },
    "use": {"hi": "कहानी, किसी जगह या व्यक्ति का परिचय", "en": "Stories; introducing a place or a person"},
    "example": {
      "text": {"slp1": "asti hastinApure vilAso nAma rajakaH", "deva": "अस्ति हस्तिनापुरे विलासो नाम रजकः", "iast": "asti hastināpure vilāso nāma rajakaḥ"},
      "meaning": {"hi": "हस्तिनापुर में विलास नाम का एक धोबी था", "en": "In Hastināpura there was a washerman named Vilāsa"},
      "source": {"id": "hitopadesa", "where": "3.10", "url": "https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/conllu/files/Hitopade%C5%9B …"},
      "composed": false
    },
    "try_it": {"hi": "अपने गाँव या शहर के किसी एक व्यक्ति को इसी तरह दरवाज़े से भीतर लाइए", "en": "Bring one person of your village or town in through this door"},
    "passage": "gardabhah",
    "tags": ["story"],
    "check": "checked"
  },
  "… 2 more"
]
```
<!-- end -->

#### `GET /library/rules`

Grammar cards: plain words, right examples, wrong ones. `disputed` holds both views where scholars disagree.

<!-- example list_rules -->
```http
GET /api/v1/library/rules?level=1
```
```json
[
  {
    "id": "6.1.101",
    "title": {"hi": "एक जैसे दो स्वर = एक लम्बा स्वर", "en": "Two like vowels = one long vowel"},
    "say": {
      "hi": "एक ही तरह के दो स्वर मिलें, तो एक लम्बा स्वर बनता है: न + अस्ति = नास्ति। इसे “दीर्घ सन्धि …",
      "en": "Two vowels of the same kind make one long vowel: na + asti = nāsti. Hindi words like vidyā …"
    },
    "detail": null,
    "sutra": {"slp1": "akaH savarRe dIrGaH", "deva": "अकः सवर्णे दीर्घः", "iast": "akaḥ savarṇe dīrghaḥ"},
    "examples": [
      {
        "text": {"slp1": "vidyA + Alaya = vidyAlaya", "deva": "विद्या + आलय = विद्यालय", "iast": "vidyā + ālaya = vidyālaya"},
        "meaning": {"hi": "विद्यालय", "en": "school"},
        "source": null,
        "composed": true
      },
      "… 2 more"
    ],
    "wrong": [],
    "sources": [{"id": "kaumudi", "where": "6.1.101", "url": ""}, "… 1 more"],
    "level": 1,
    "disputed": null,
    "see": ["6.1.87", "6.1.77"]
  },
  {
    "id": "8.3.15",
    "title": {"hi": "रामस् से रामः", "en": "rāmas to rāmaḥ"},
    "say": {
      "hi": "शब्द के अन्त का स् या र् वाक्य के अन्त में विसर्ग (ः) बन जाता है: रामः। क् और प् से पहले भ …",
      "en": "A final s or r becomes visarga (ḥ) at the end of a sentence: rāmaḥ. Before k and p we also …"
    },
    "detail": null,
    "sutra": {"slp1": "KaravasAnayorvisarjanIyaH", "deva": "खरवसानयोर्विसर्जनीयः", "iast": "kharavasānayorvisarjanīyaḥ"},
    "examples": [
      {
        "text": {"slp1": "rAmas = rAmaH", "deva": "रामस् = रामः", "iast": "rāmas = rāmaḥ"},
        "meaning": {"hi": "राम", "en": "Rama"},
        "source": {"id": "kaumudi", "where": "8.3.15", "url": ""},
        "composed": false
      },
      "… 1 more"
    ],
    "wrong": [],
    "sources": [{"id": "kaumudi", "where": "8.3.15", "url": ""}, "… 2 more"],
    "level": 1,
    "disputed": null,
    "see": ["8.3.34", "8.3.37", "script.visarga"]
  },
  "… 71 more"
]
```
<!-- end -->

#### `GET /library/rules/{rule_id}`

The card behind any `rules[].id`. The `id` of the answer can differ, when a small rule is explained on the card of its neighbour.

<!-- example get_rule -->
```http
GET /api/v1/library/rules/2.3.12
```
```json
{
  "id": "2.3.12",
  "title": {"hi": "जहाँ जाएँ: द्वितीया या चतुर्थी", "en": "Where you go: accusative or dative"},
  "say": {
    "hi": "सचमुच चलकर कहीं जाएँ, तो जगह द्वितीया या चतुर्थी में आ सकती है। रास्ता ख़ुद हमेशा द्वितीया …",
    "en": "When someone really travels, the place reached may take the accusative or the dative. The  …"
  },
  "detail": null,
  "sutra": {
    "slp1": "gatyarTakarmaRi dvitIyAcaturTyO cezwAyAmanaDvani",
    "deva": "गत्यर्थकर्मणि द्वितीयाचतुर्थ्यौ चेष्टायामनध्वनि",
    "iast": "gatyarthakarmaṇi dvitīyācaturthyau ceṣṭāyāmanadhvani"
  },
  "examples": [
    {
      "text": {"slp1": "grAmAya gacCati", "deva": "ग्रामाय गच्छति", "iast": "grāmāya gacchati"},
      "meaning": {"hi": "गाँव जाता है।", "en": "He goes to the village."},
      "source": {"id": "kashika", "where": "2.3.12", "url": ""},
      "composed": false
    },
    {
      "text": {"slp1": "grAmaM gacCati", "deva": "ग्रामं गच्छति", "iast": "grāmaṃ gacchati"},
      "meaning": {"hi": "गाँव जाता है।", "en": "He goes to the village."},
      "source": {"id": "kashika", "where": "2.3.12", "url": ""},
      "composed": false
    }
  ],
  "wrong": [],
  "sources": [{"id": "kashika", "where": "2.3.12", "url": ""}, {"id": "kaumudi", "where": "2.3.12", "url": ""}],
  "level": 2,
  "disputed": null,
  "see": ["case.goal"]
}
```
<!-- end -->

#### `GET /library/figures`

The eight figures of speech to learn first.

<!-- example list_figures -->
```http
GET /api/v1/library/figures
```
```json
[
  {
    "id": "upama",
    "order": 1,
    "name": {"slp1": "upamA", "deva": "उपमा", "iast": "upamā"},
    "does": {"hi": "एक चीज़ को दूसरी जैसी बताती है", "en": "Likens one thing to another"},
    "how": {
      "hi": "चार हिस्से होते हैं: जिसकी बात है, जिससे तुलना है, दोनों का साझा गुण, और इव (जैसा)। इव तुल …",
      "en": "It has four parts: the thing, what it is compared to, the shared quality, and iva, \"like\". …"
    },
    "example": {
      "text": {"slp1": "kamalamiva muKaM manojYametat", "deva": "कमलमिव मुखं मनोज्ञमेतत्", "iast": "kamalamiva mukhaṃ manojñametat"},
      "meaning": {"hi": "यह मुख कमल जैसा सुंदर है", "en": "this face is lovely like a lotus"},
      "source": {"id": "kavyaprakasa", "where": "9", "url": "https://sa.wikisource.org/wiki/%E0%A4%95%E0%A4%BE%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%AA%E0%A …"},
      "composed": false
    },
    "try_it": {"hi": "अपने किसी प्रिय का एक गुण लीजिए और रोज़ दिखनेवाली किसी चीज़ से मिलाइए", "en": "Take one quality of someone dear and match it to something you see every day"},
    "check": "checked"
  },
  {
    "id": "arthantaranyasa",
    "order": 2,
    "name": {"slp1": "arTAntaranyAsaH", "deva": "अर्थान्तरन्यासः", "iast": "arthāntaranyāsaḥ"},
    "does": {"hi": "अपनी बात के साथ एक ऐसा सच रखता है जिसे सब मानते हैं", "en": "Backs a particular case with a truth everyone accepts, or the reverse"},
    "how": {
      "hi": "पहले अपनी बात कहिए, फिर एक सामान्य सच; बीच में प्रायः हि आता है। क्रम उलटा भी हो सकता है",
      "en": "State the case, then a general truth, often with hi, \"for\". The order may be reversed"
    },
    "example": {
      "text": {
        "slp1": "bfhatsahAyaH kAryAntaM kzodIyAnapi gacCati . saMBUyAmBoDimaByeti mahAnadyA nagApagA",
        "deva": "बृहत्सहायः कार्यान्तं क्षोदीयानपि गच्छति । संभूयाम्भोधिमभ्येति महानद्या नगापगा",
        "iast": "bṛhatsahāyaḥ kāryāntaṃ kṣodīyānapi gacchati . saṃbhūyāmbhodhimabhyeti mahānadyā nagāpagā"
      },
      "meaning": {
        "hi": "बड़ा सहायक मिले तो छोटा भी काम पूरा कर लेता है; पहाड़ी नाला बड़ी नदी से मिलकर समुद्र तक पह …",
        "en": "With a great ally even the small reach their goal: a hill stream joined to a great river r …"
      },
      "source": {"id": "sahityadarpana", "where": "10", "url": "https://sa.wikisource.org/wiki/%E0%A4%B8%E0%A4%BE%E0%A4%B9%E0%A4%BF%E0%A4%A4%E0%A5%8D%E0%A …"},
      "composed": false
    },
    "try_it": {
      "hi": "अपने जीवन की एक छोटी घटना लिखिए और उसके नीचे वह सच जो सब पर लागू हो",
      "en": "Write one small event of your life, and under it the truth that holds for everyone"
    },
    "check": "checked"
  },
  "… 6 more"
]
```
<!-- end -->

#### `GET /library/faults`

Ten faults to look for in one's own text.

<!-- example list_faults -->
```http
GET /api/v1/library/faults
```
```json
[
  {
    "id": "main-point-in-compound",
    "order": 1,
    "question": {"hi": "क्या मुख्य बात किसी समास के भीतर दब गई है?", "en": "Is the main point buried in a compound?"},
    "weak": {
      "text": {"slp1": "amuktA BavatA nATa muhUrtamapi sA purA", "deva": "अमुक्ता भवता नाथ मुहूर्तमपि सा पुरा", "iast": "amuktā bhavatā nātha muhūrtamapi sā purā"},
      "meaning": {"hi": "हे नाथ, पहले वह पल भर को भी आपसे अन-छोड़ी थी", "en": "before, lord, she was un-left by you even for a moment"},
      "source": {"id": "sahityadarpana", "where": "7", "url": "https://sa.wikisource.org/wiki/%E0%A4%B8%E0%A4%BE%E0%A4%B9%E0%A4%BF%E0%A4%A4%E0%A5%8D%E0%A …"},
      "composed": false
    },
    "why": {
      "hi": "ज़ोर \"नहीं\" पर है, पर \"अ\" बनकर वह शब्द में छिप गया। न को अलग रखिए, तब वह सुनाई देगा",
      "en": "The stress is on \"not\", but as a- it has vanished into the word. Let na stand alone and it …"
    },
    "better": {
      "text": {"slp1": "na muktA BavatA nATa muhUrtamapi sA purA", "deva": "न मुक्ता भवता नाथ मुहूर्तमपि सा पुरा", "iast": "na muktā bhavatā nātha muhūrtamapi sā purā"},
      "meaning": {"hi": "हे नाथ, पहले आपने उसे पल भर भी नहीं छोड़ा", "en": "before, lord, you did not leave her even for a moment"},
      "source": null,
      "composed": true
    },
    "check": "checked"
  },
  {
    "id": "news-not-in-verb",
    "order": 2,
    "question": {"hi": "क्या असली ख़बर मुख्य क्रिया में है?", "en": "Is the news in the main verb?"},
    "weak": {
      "text": {"slp1": "Ananditasvapakzo'sO parapakzAn hanizyati", "deva": "आनन्दितस्वपक्षोऽसौ परपक्षान् हनिष्यति", "iast": "ānanditasvapakṣo'sau parapakṣān haniṣyati"},
      "meaning": {"hi": "अपने पक्ष को आनंदित कर चुका वह शत्रु-पक्ष को मारेगा", "en": "having gladdened his own side, he will kill the enemy"},
      "source": {"id": "sahityadarpana", "where": "7", "url": "https://sa.wikisource.org/wiki/%E0%A4%B8%E0%A4%BE%E0%A4%B9%E0%A4%BF%E0%A4%A4%E0%A5%8D%E0%A …"},
      "composed": false
    },
    "why": {
      "hi": "कहना यह था कि वह अपनों को आनंद देगा, पर वह बात विशेषण में छिप गई। जो नई बात है, उसे क्रिया बनाइए",
      "en": "The point was that he will gladden his own, and it is hidden in an adjective. Put what is  …"
    },
    "better": {
      "text": {"slp1": "parapakzAn hatvA svapakzam Anandayizyati", "deva": "परपक्षान् हत्वा स्वपक्षम् आनन्दयिष्यति", "iast": "parapakṣān hatvā svapakṣam ānandayiṣyati"},
      "meaning": {"hi": "शत्रुओं को मारकर वह अपनों को आनंदित करेगा", "en": "having killed the enemy, he will gladden his own side"},
      "source": null,
      "composed": true
    },
    "check": "checked"
  },
  "… 8 more"
]
```
<!-- end -->

#### `GET /library/checklist`

Steps for revising a finished piece; `kind` narrows them.

<!-- example revising_steps -->
```http
GET /api/v1/library/checklist?kind=letter
```
```json
[
  {
    "id": "read-aloud",
    "order": 1,
    "ask": {"hi": "क्या पूरा लेख एक बार ज़ोर से पढ़ा?", "en": "Have you read the whole piece aloud once?"},
    "do": {"hi": "जहाँ साँस टूटे या ज़ुबान अटके, वहाँ वाक्य दो कर दीजिए", "en": "Where your breath runs out or your tongue catches, make two sentences"},
    "kinds": []
  },
  {
    "id": "grammar",
    "order": 2,
    "ask": {"hi": "क्या जाँच में कोई व्याकरण की भूल बची है?", "en": "Does the checker still show an error of grammar?"},
    "do": {
      "hi": "पहले भूलें सुधारिए: कर्ता और क्रिया का मेल, विशेषण और संज्ञा का मेल, विभक्ति",
      "en": "Mend errors first: subject with verb, adjective with noun, and the case each verb asks for"
    },
    "kinds": []
  },
  "… 17 more"
]
```
<!-- end -->

#### `GET /library/tags`

Names of the tags.

<!-- example list_tags -->
```http
GET /api/v1/library/tags
```
```json
[{"id": "letter", "title": {"hi": "पत्र", "en": "Letter"}}, {"id": "story", "title": {"hi": "कहानी", "en": "Story"}}, "… 53 more"]
```
<!-- end -->

#### `GET /library/false-friends`

Words that mean something else in Hindi.

<!-- example list_false_friends -->
```http
GET /api/v1/library/false-friends?word=अनुवाद
```
```json
[
  {
    "word": {"slp1": "anuvAda", "deva": "अनुवाद", "iast": "anuvāda"},
    "kind": "meaning",
    "hindi": {"hi": "एक भाषा से दूसरी में बदलना", "en": "translation"},
    "sanskrit": {"hi": "समझाने के लिए दोहराना", "en": "repeating by way of explanation"},
    "also": true,
    "warn": "ask",
    "say": {
      "hi": "हिन्दी में “अनुवाद” = एक भाषा से दूसरी में बदलना। संस्कृत में इसका पहला अर्थ है: समझाने के …",
      "en": "In Hindi anuvāda means “translation”. In Sanskrit it first of all means “repeating by way  …"
    },
    "instead": [],
    "sources": [{"id": "mw", "where": "p. 38", "url": ""}, "… 1 more"]
  }
]
```
<!-- end -->

## 7. My writing

### Saving

1. Load the piece and keep its `version`.
2. Send the whole piece back with that `version`. The answer has the new one: keep it for the next save.
3. If the piece was changed in another window, the answer is **409 `piece.changed_elsewhere`**. Nothing is overwritten, and the text that was sent is kept as a file in the piece's folder. Load the piece again, show both texts, and let the person choose.

Send one save at a time, and wait for its answer before the next. Sending the same save twice does no harm.

#### `GET /pieces`

All pieces in short. `kind`, `status`, `q` to search, `sort` by `updated`, `created` or `title`.

<!-- example list_pieces -->
```http
GET /api/v1/pieces?q=ग्रामः&status=draft&sort=updated
```
```json
[
  {
    "id": "2026-12-24-mama-gramah",
    "kind": "essay",
    "title": "मम ग्रामः",
    "start": "मम ग्रामः सुन्दरः अस्ति। तत्र नदी वहति।",
    "status": "draft",
    "created": "2026-12-24T18:43:50+05:30",
    "updated": "2026-12-24T18:43:50+05:30",
    "words": 7,
    "version": 2,
    "where": "pieces"
  }
]
```
<!-- end -->

#### `POST /pieces`

A new piece. Author and place come from the settings unless they are given.

<!-- example create_piece -->
```http
POST /api/v1/pieces
{"kind": "essay", "title": "मम ग्रामः", "text": "मम ग्रामः सुन्दरः अस्ति।"}
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 1
}
```
<!-- end -->

#### `GET /pieces/{piece_id}`

<!-- example get_piece -->
```http
GET /api/v1/pieces/2026-12-24-mama-gramah
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति। तत्र नदी वहति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "मेरे गाँव के बारे में",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 2
}
```
<!-- end -->

#### `PUT /pieces/{piece_id}`

Saves the text and all details: title, author, place, for whom, why, `glosses` (notes on words), `explanation`, both translations. `id`, `created` and `updated` are the program's own: what is sent for them changes nothing. The same holds for the `kind` of a timed piece.

<!-- example save_piece -->
```http
PUT /api/v1/pieces/2026-12-24-mama-gramah
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति। तत्र नदी वहति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "मेरे गाँव के बारे में",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 1
}
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति। तत्र नदी वहति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "मेरे गाँव के बारे में",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 2
}
```
<!-- end -->

#### `GET /templates`

Guides to start from, one for each kind of piece.

<!-- example list_templates -->
```http
GET /api/v1/templates
```
```json
[
  {
    "kind": "journal",
    "title": {"hi": "दैनन्दिनी (डायरी)", "en": "Journal page"},
    "what": {
      "hi": "रोज़ थोड़ा लिखने के लिए। छोटे वाक्य काफ़ी हैं; यही सबसे आसान शुरुआत है।",
      "en": "For writing a little every day. Short sentences are enough; this is the easiest way to begin."
    },
    "parts": [
      {
        "id": "day",
        "name": "",
        "title": {"hi": "दिन और जगह", "en": "Day and place"},
        "what": {
          "hi": "तिथि और स्थान पूरा लिखिए। सौ साल बाद पढ़ने वाले को 'आज' और 'यहाँ' से कुछ पता नहीं चलेगा।",
          "en": "Write the date and place in full. In a hundred years, 'today' and 'here' will tell a reader nothing."
        },
        "questions": [{"hi": "आज कौन-सा दिन है? आप कहाँ हैं?", "en": "What day is it? Where are you?"}, "… 1 more"],
        "optional": false
      },
      "… 3 more"
    ],
    "tips": [{"hi": "पहले सप्ताह में दिन के तीन वाक्य बहुत हैं।", "en": "In the first week, three sentences a day are plenty."}, "… 2 more"],
    "formulas": [
      {
        "part": "thought",
        "text": {
          "slp1": "SlAGyaH sa eva guRavAn rAgadvezabahizkftA . BUtArTakaTane yasya sTeyasyeva sarasvatI ..",
          "deva": "श्लाघ्यः स एव गुणवान् रागद्वेषबहिष्कृता । भूतार्थकथने यस्य स्थेयस्येव सरस्वती ॥",
          "iast": "ślāghyaḥ sa eva guṇavān rāgadveṣabahiṣkṛtā . bhūtārthakathane yasya stheyasyeva sarasvatī .."
        },
        "meaning": {
          "hi": "वही गुणी प्रशंसा के योग्य है जिसकी वाणी बीती बात कहते समय न्यायाधीश की तरह राग और द्वेष से …",
          "en": "Only that person of merit deserves praise whose speech, like a judge's, keeps out love and …"
        },
        "note": {"hi": "याद रखने की बात, नकल करने का वाक्य नहीं।", "en": "Something to keep in mind, not a line to copy."},
        "source": {"id": "rajatarangini", "where": "1.7", "url": ""}
      }
    ],
    "sources": [{"id": "samagra-itihas-4", "where": "p. 2200", "url": ""}]
  },
  {
    "kind": "letter",
    "title": {"hi": "पत्र", "en": "Letter"},
    "what": {
      "hi": "किसी एक व्यक्ति से बात करने के लिए, चाहे वह आज का मित्र हो या भविष्य का कोई अनजान पाठक।",
      "en": "For speaking to one person, a friend today or an unknown reader in the future."
    },
    "parts": [
      {
        "id": "greeting",
        "name": "",
        "title": {"hi": "अभिवादन", "en": "Greeting"},
        "what": {
          "hi": "किसे लिख रहे हैं और कहाँ से, यह पहले ही बता दीजिए। शब्द उस व्यक्ति के अनुसार चुनिए।",
          "en": "Say first whom you are writing to and from where. Choose words that suit that person."
        },
        "questions": [{"hi": "पत्र किसके लिए है? वह आपका कौन है?", "en": "Who is the letter for? What are they to you?"}, "… 1 more"],
        "optional": false
      },
      "… 3 more"
    ],
    "tips": [
      {
        "hi": "अच्छे पत्र के छह गुण, जो कौटिल्य ने गिनाए हैं: बातों का सही क्रम, आपसी मेल, पूरापन, मधुरता …",
        "en": "Six merits of a good letter, listed by Kauṭilya: right order, connection, completeness, sw …"
      },
      "… 1 more"
    ],
    "formulas": [
      {
        "part": "greeting",
        "text": {"slp1": "svasti", "deva": "स्वस्ति", "iast": "svasti"},
        "meaning": {"hi": "कल्याण हो", "en": "May it be well"},
        "note": {"hi": "पारंपरिक पत्र इसी शब्द से शुरू होता है।", "en": "The traditional letter begins with this word."},
        "source": {"id": "apte-guide", "where": "§§427–437", "url": ""}
      },
      "… 3 more"
    ],
    "sources": [{"id": "arthashastra", "where": "2.10.5–12", "url": ""}, "… 2 more"]
  },
  "… 6 more"
]
```
<!-- end -->

#### `GET /templates/{kind}`

Parts, guiding questions and model lines.

<!-- example get_template -->
```http
GET /api/v1/templates/letter
```
```json
{
  "kind": "letter",
  "title": {"hi": "पत्र", "en": "Letter"},
  "what": {
    "hi": "किसी एक व्यक्ति से बात करने के लिए, चाहे वह आज का मित्र हो या भविष्य का कोई अनजान पाठक।",
    "en": "For speaking to one person, a friend today or an unknown reader in the future."
  },
  "parts": [
    {
      "id": "greeting",
      "name": "",
      "title": {"hi": "अभिवादन", "en": "Greeting"},
      "what": {
        "hi": "किसे लिख रहे हैं और कहाँ से, यह पहले ही बता दीजिए। शब्द उस व्यक्ति के अनुसार चुनिए।",
        "en": "Say first whom you are writing to and from where. Choose words that suit that person."
      },
      "questions": [{"hi": "पत्र किसके लिए है? वह आपका कौन है?", "en": "Who is the letter for? What are they to you?"}, "… 1 more"],
      "optional": false
    },
    {
      "id": "news",
      "name": "",
      "title": {"hi": "कुशल-समाचार", "en": "News and good wishes"},
      "what": {"hi": "अपना हाल बताइए और उनका पूछिए। दो-तीन वाक्य काफ़ी हैं।", "en": "Say how you are and ask how they are. Two or three sentences are enough."},
      "questions": [{"hi": "आप कैसे हैं? पिछली बार के बाद क्या बदला?", "en": "How are you? What has changed since last time?"}],
      "optional": false
    },
    "… 2 more"
  ],
  "tips": [
    {
      "hi": "अच्छे पत्र के छह गुण, जो कौटिल्य ने गिनाए हैं: बातों का सही क्रम, आपसी मेल, पूरापन, मधुरता …",
      "en": "Six merits of a good letter, listed by Kauṭilya: right order, connection, completeness, sw …"
    },
    {"hi": "जाने-पहचाने शब्द चुनिए; स्पष्टता उन्हीं से आती है।", "en": "Choose well-known words; they are what makes a letter clear."}
  ],
  "formulas": [
    {
      "part": "greeting",
      "text": {"slp1": "svasti", "deva": "स्वस्ति", "iast": "svasti"},
      "meaning": {"hi": "कल्याण हो", "en": "May it be well"},
      "note": {"hi": "पारंपरिक पत्र इसी शब्द से शुरू होता है।", "en": "The traditional letter begins with this word."},
      "source": {"id": "apte-guide", "where": "§§427–437", "url": ""}
    },
    {
      "part": "matter",
      "text": {"slp1": "sapraRAmaM prArTayate", "deva": "सप्रणामं प्रार्थयते", "iast": "sapraṇāmaṃ prārthayate"},
      "meaning": {"hi": "प्रणाम सहित निवेदन करता है", "en": "with a bow, makes this request"},
      "note": {
        "hi": "पुराने ढंग में लिखने वाला अपने बारे में अन्य पुरुष में लिखता है: 'अमुक ... निवेदन करता है'।",
        "en": "In the old manner the writer speaks of themselves in the third person: 'So-and-so requests ...'."
      },
      "source": {"id": "pathak-7", "where": "p. 530", "url": ""}
    },
    "… 2 more"
  ],
  "sources": [{"id": "arthashastra", "where": "2.10.5–12", "url": ""}, {"id": "apte-guide", "where": "§§427–437", "url": ""}, "… 1 more"]
}
```
<!-- end -->

#### `GET /pieces/{piece_id}/versions`

Every version, newest first.

<!-- example list_versions -->
```http
GET /api/v1/pieces/2026-12-24-mama-gramah/versions
```
```json
[
  {"version": 2, "saved": "2026-12-24T18:43:50+05:30", "title": "मम ग्रामः", "words": 7, "outside": false},
  {"version": 1, "saved": "2026-12-24T18:43:50+05:30", "title": "मम ग्रामः", "words": 4, "outside": false}
]
```
<!-- end -->

#### `GET /pieces/{piece_id}/versions/{version}`

The piece as it was.

<!-- example get_version -->
```http
GET /api/v1/pieces/2026-12-24-mama-gramah/versions/1
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 1
}
```
<!-- end -->

#### `POST /pieces/{piece_id}/versions/{version}/restore`

The old version becomes the newest one. Nothing in between is lost.

<!-- example restore_version -->
```http
POST /api/v1/pieces/2026-12-24-mama-gramah/versions/1/restore
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "",
  "status": "draft",
  "helped": false,
  "version": 3
}
```
<!-- end -->

#### `DELETE /pieces/{piece_id}`

Moves it to the trash, with its history.

<!-- example delete_piece -->
```http
DELETE /api/v1/pieces/2026-12-24-mama-gramah
```
```json
[
  {
    "id": "2026-12-24-mama-gramah",
    "kind": "essay",
    "title": "मम ग्रामः",
    "start": "मम ग्रामः सुन्दरः अस्ति।",
    "status": "finished",
    "created": "2026-12-24T18:43:50+05:30",
    "updated": "2026-12-24T18:43:50+05:30",
    "words": 4,
    "version": 5,
    "where": "trash"
  }
]
```
<!-- end -->

#### `GET /trash`

The program never empties the trash.

<!-- example list_trash -->
```http
GET /api/v1/trash
```
```json
[
  {
    "id": "2026-12-24-mama-gramah",
    "kind": "essay",
    "title": "मम ग्रामः",
    "start": "मम ग्रामः सुन्दरः अस्ति।",
    "status": "finished",
    "created": "2026-12-24T18:43:50+05:30",
    "updated": "2026-12-24T18:43:50+05:30",
    "words": 4,
    "version": 5,
    "where": "trash"
  }
]
```
<!-- end -->

#### `POST /trash/{piece_id}/restore`

Back out of the trash.

<!-- example restore_deleted -->
```http
POST /api/v1/trash/2026-12-24-mama-gramah/restore
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "CC BY-SA 4.0",
  "status": "finished",
  "helped": false,
  "version": 5
}
```
<!-- end -->

### Finish and preserve

#### `GET /pieces/{piece_id}/readiness`

The guided page: each line with `filled`, `needed` and why it matters. `cautions` are things to think about before giving a copy away. `folder` is where the package will go.

<!-- example piece_readiness -->
```http
GET /api/v1/pieces/2026-12-24-mama-gramah/readiness
```
```json
{
  "lines": [
    {
      "field": "text",
      "title": {"hi": "पाठ", "en": "The text"},
      "why": {"hi": "इसके बिना रखने को कुछ नहीं।", "en": "Without it there is nothing to keep."},
      "filled": true,
      "needed": true
    },
    {
      "field": "title",
      "title": {"hi": "शीर्षक", "en": "Title"},
      "why": {"hi": "इसी नाम से लोग इसे खोजेंगे।", "en": "People will look for it by this name."},
      "filled": true,
      "needed": false
    },
    "… 9 more"
  ],
  "cautions": [],
  "without_pdf": null,
  "folder": "/home/you/Sanstok/packages"
}
```
<!-- end -->

#### `GET /licences`

To choose from. Nothing is chosen for the person. Show the warning that an open licence cannot be taken back.

<!-- example list_licences -->
```http
GET /api/v1/licences
```
```json
[
  {
    "id": "CC BY-SA 4.0",
    "name": {"hi": "नाम रखें, इसी लाइसेंस में बाँटें", "en": "Keep my name, share alike"},
    "allows": {
      "hi": "कोई भी इसकी नकल कर सकता है, इसे छाप, बेच, बदल और अनुवाद कर सकता है। उसे आपका नाम देना होगा …",
      "en": "Anyone may copy, print, sell, change and translate it. They must keep your name and give t …"
    },
    "url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "good_for_lasting": true
  },
  {
    "id": "CC BY 4.0",
    "name": {"hi": "केवल नाम रखें", "en": "Keep my name"},
    "allows": {
      "hi": "कोई भी इसकी नकल कर सकता है, इसे छाप, बेच, बदल और अनुवाद कर सकता है। उसे बस आपका नाम देना होगा।",
      "en": "Anyone may copy, print, sell, change and translate it. They only have to keep your name."
    },
    "url": "https://creativecommons.org/licenses/by/4.0/",
    "good_for_lasting": true
  },
  "… 3 more"
]
```
<!-- end -->

#### `GET /pieces/{piece_id}/preview`

The finished page. Show `html` in `<iframe sandbox="" srcdoc=…>`, with the attribute empty. `left_out` says what could not be shown.

<!-- example preview_piece -->
```http
GET /api/v1/pieces/2026-12-24-mama-gramah/preview
```
```json
{"html": "<!DOCTYPE html>\n<html lang=\"sa\">\n<head>\n<meta charset=\"utf-8\">\n<meta http-equiv=\"Content-S …", "left_out": []}
```
<!-- end -->

#### `POST /pieces/{piece_id}/finish`

Marks it as finished, with the chosen licence. It can still be edited.

<!-- example finish_piece -->
```http
POST /api/v1/pieces/2026-12-24-mama-gramah/finish
{"licence": "CC BY-SA 4.0"}
```
```json
{
  "id": "2026-12-24-mama-gramah",
  "kind": "essay",
  "title": "मम ग्रामः",
  "text": "मम ग्रामः सुन्दरः अस्ति।",
  "created": "2026-12-24T18:43:50+05:30",
  "updated": "2026-12-24T18:43:50+05:30",
  "author": "लेखकः",
  "place": "",
  "audience": "",
  "purpose": "",
  "vikrama_date": "",
  "translation_hi": "",
  "translation_en": "",
  "explanation": "",
  "glosses": [],
  "licence": "CC BY-SA 4.0",
  "status": "finished",
  "helped": false,
  "version": 5
}
```
<!-- end -->

#### `POST /pieces/{piece_id}/export`

Makes the package. `folder` is optional: a folder in the person's home or on a USB drive. `without_pdf` says why there is no PDF, if so. Show `keep_copies`.

<!-- example export_piece -->
```http
POST /api/v1/pieces/2026-12-24-mama-gramah/export
{"folder": ""}
```
```json
{
  "folder": "/home/you/Sanstok/packages/2026-12-24-mama-gramah-v5",
  "files": ["0-READ-ME.txt", "SHA256SUMS.txt", "… 7 more"],
  "damaged": [],
  "without_pdf": null,
  "keep_copies": {
    "hi": "इस फ़ोल्डर की कम से कम तीन प्रतियाँ रखिए: अलग-अलग जगहों पर, और एक ऐसी जो इंटरनेट से जुड़ी  …",
    "en": "Keep at least three copies of this folder, in different places, one of them offline. Check …"
  }
}
```
<!-- end -->

#### `GET /packages`

Earlier packages in the usual place, each checked for damage.

<!-- example check_packages -->
```http
GET /api/v1/packages
```
```json
[{"folder": "/home/you/Sanstok/packages/2026-12-24-mama-gramah-v5", "damaged": []}]
```
<!-- end -->

## 8. Progress

#### `GET /progress`

`samples` are the three numbers over time. `skills` have the weakest first; the `id` of one leads to `/drills?skill=…`.

<!-- example get_progress -->
```http
GET /api/v1/progress
```
```json
{
  "stage": "A",
  "lessons_done": ["A01"],
  "next_lesson": "A02",
  "due": 11,
  "words_known": 2,
  "skills": [
    {"id": "syntax.negation", "title": {"hi": "न और निषेध", "en": "negation"}, "strength": 0.298, "seen": 2, "last": "2026-12-24"},
    {"id": "tense.lat.1.s", "title": {"hi": "मैं: -आमि", "en": "I: -āmi"}, "strength": 0.41, "seen": 1, "last": "2026-12-22"},
    "… 1 more"
  ],
  "samples": [
    {
      "piece_id": "2026-12-24-adya",
      "started": "2026-12-24T18:43:50+05:30",
      "minutes": 15,
      "ended": "2026-12-24T18:43:50+05:30",
      "seconds": 1,
      "words": 7,
      "words_per_minute": 420.0,
      "late": false,
      "version": 2,
      "accuracy": 1.0,
      "range": {"cases": 2, "tenses": 1, "participles": 0, "persons": 2, "voices": 1, "derived_verbs": 0, "compounds": 0}
    }
  ]
}
```
<!-- end -->

#### `GET /progress/words`

The words behind `words_known`, and the saved ones.

<!-- example list_known_words -->
```http
GET /api/v1/progress/words
```
```json
{
  "known": [],
  "saved": [
    {
      "id": "gam.v1",
      "lemma": {"slp1": "gam", "deva": "गम्", "iast": "gam"},
      "kind": {"hi": "क्रिया", "en": "verb"},
      "meaning": {"hi": "जाना", "en": "to go"},
      "hindi_missing": false,
      "reviewed": false,
      "level": 1,
      "rank": 31
    }
  ]
}
```
<!-- end -->

## 9. Home

#### `GET /home`

`next_step.kind`: `first_start`, `sample_running`, `review`, `lesson` or `write`; `target` is the id of the lesson or piece. Then `continue_piece`, `due` and `sample_due`.

<!-- example home -->
```http
GET /api/v1/home
```
```json
{
  "next_step": {
    "kind": "lesson",
    "title": {"hi": "आज मैं लिखता हूँ", "en": "Today I write"},
    "say": {"hi": "आप अपने बारे में एक सच्चा वाक्य लिख सकेंगे।", "en": "You can write one true sentence about yourself."},
    "target": "A01"
  },
  "progress": {"stage": "A", "lessons_done": [], "next_lesson": "A01", "due": 0, "words_known": 0, "skills": [], "samples": []},
  "continue_piece": null,
  "due": 0,
  "sample_due": false,
  "last_sample": null
}
```
<!-- end -->

## 10. Settings and first start

First start: `/home` answers `first_start` until `started` is set, a lesson is done or a draft is there. Choose the language, send it with `started: true`, then open lesson `A01` or the placement check.

#### `GET /settings`

`folder` is where the writing is kept.

<!-- example get_settings -->
```http
GET /api/v1/settings
```
```json
{
  "settings": {
    "language": "hi",
    "latin": false,
    "text_size": 100,
    "hint_speed": "normal",
    "theme": "system",
    "style": null,
    "author": "",
    "place": "",
    "export_folder": "",
    "started": false
  },
  "folder": "/home/you/Sanstok",
  "packages": "/home/you/Sanstok/packages"
}
```
<!-- end -->

#### `PATCH /settings`

Send only what changes.

| Setting | Values |
|---|---|
| `language` | `hi`, `en` |
| `latin` | Show Latin letters beside Devanagari |
| `text_size` | 50 to 300, in percent |
| `hint_speed` | `slow`, `normal`, `quick`: how soon hints lead to the answer. The backend only stores it; the screens act on it |
| `theme` | `system`, `light`, `dark` |
| `style` | `simple`, `lasting`, `traditional`: how words are joined, see [Write](#1-write). `null`, the usual value, lets the program go by the lessons done |
| `author`, `place` | Put on new pieces |
| `export_folder` | Where packages go; empty for the usual place |
| `started` | The first start is done |

<!-- example change_settings -->
```http
PATCH /api/v1/settings
{"language": "hi", "latin": true, "author": "लेखकः", "started": true}
```
```json
{
  "settings": {
    "language": "hi",
    "latin": true,
    "text_size": 100,
    "hint_speed": "normal",
    "theme": "system",
    "style": null,
    "author": "लेखकः",
    "place": "",
    "export_folder": "",
    "started": true
  },
  "folder": "/home/you/Sanstok",
  "packages": "/home/you/Sanstok/packages"
}
```
<!-- end -->

#### `GET /sources`

Whose work this stands on, with licences. Any `source.id` can be looked up here.

<!-- example list_sources -->
```http
GET /api/v1/sources?id=vaidya
```
```json
[
  {
    "id": "vaidya",
    "module": "dictionary",
    "label": "L. R. Vaidya, The Standard Sanskrit-English Dictionary, 1889 (digitised by the Cologne Dig …",
    "url": "https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/lrv",
    "licence": "GNU GPL 3.0"
  },
  {
    "id": "vaidya",
    "module": "glosses",
    "label": "L. R. Vaidya, The Standard Sanskrit-English Dictionary, 1889 (digitised by the Cologne Dig …",
    "url": "https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/lrv",
    "licence": "GNU GPL 3.0"
  },
  "… 1 more"
]
```
<!-- end -->
