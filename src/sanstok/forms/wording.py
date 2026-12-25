"""The words a learner reads: tenses, persons, participles and other changes, in simple Hindi and English.

Plain name first; the Sanskrit name only in the explanation. Meanings of the tenses: note 04 §2.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..contracts import Bi


@dataclass(frozen=True)
class Wording:
    title: Bi
    explain: Bi
    level: int
    term: str = ""           # the grammarians' name, SLP1


def _w(hi: str, en: str, hi2: str, en2: str, level: int, term: str = "") -> Wording:
    return Wording(Bi(hi=hi, en=en), Bi(hi=hi2, en=en2), level, term)


TENSES: dict[str, Wording] = {
    "lat": _w("वर्तमान", "Present",
              "जो अभी हो रहा है, रोज़ होता है, या हमेशा सच है। व्याकरण में नाम: लट् लकार।",
              "What is happening now, happens regularly, or is always true. Name in grammar: laṭ.", 1, "law"),
    "lan": _w("भूतकाल", "Past",
              "जो बीत चुका: “गया, पढ़ा”। शब्द के आगे “अ” जुड़ता है। व्याकरण में नाम: लङ् लकार।",
              "What is over: “went, read”. An a- is added in front of the root. Name in grammar: laṅ.", 1, "laN"),
    "lrt": _w("भविष्य", "Future",
              "जो आगे होगा: “जाएगा, पढ़ेगा”। पहचान: “-स्य-” या “-इष्य-”। व्याकरण में नाम: लृट् लकार।",
              "What will happen: “will go”. The sign is -sya- or -iṣya-. Name in grammar: lṛṭ.", 1, "lfw"),
    "lot": _w("आज्ञा और प्रार्थना", "Command and request",
              "“करो, कीजिए, वह करे”: आज्ञा, अनुरोध या आशीर्वाद। व्याकरण में नाम: लोट् लकार।",
              "“Do!, please do, let him do”: an order, a request or a blessing. Name in grammar: loṭ.", 1, "low"),
    "vidhilin": _w("चाहिए, हो सकता है", "Should, may, would",
                   "नियम, सलाह, सम्भावना या इच्छा: “करना चाहिए, कर सकता है, करे”। व्याकरण में नाम: विधिलिङ् लकार।",
                   "Rules, advice, possibility or a wish: “should do, may do, would do”. Name in grammar: vidhiliṅ.", 3, "viDiliN"),
    "lit": _w("पुराने समय का भूतकाल", "Past of old stories",
              "बहुत पहले की बात, जो कहने वाले ने देखी नहीं: कथा और काव्य में। व्याकरण में नाम: लिट् लकार।",
              "Long ago, not seen by the speaker: for legends and poetry. Name in grammar: liṭ.", 5, "liw"),
    "lut": _w("दूर का भविष्य", "Distant future",
              "जो आज नहीं, बाद में किसी दिन होगा: “कल जाएगा”। साधारण भविष्य हर जगह चल जाता है। व्याकरण में नाम: लुट् लकार।",
              "Not today but on a later day: “will go tomorrow”. The ordinary future is always right too. Name in grammar: luṭ.", 5, "luw"),
    "lun": _w("साहित्यिक भूतकाल", "Literary past",
              "कोई भी बीती बात, आज की भी; साहित्य में मिलता है। “मा” के साथ मनाही: “मत करो”। व्याकरण में नाम: लुङ् लकार।",
              "Anything past, even today; found in literature. With mā it forbids: “don't”. Name in grammar: luṅ.", 5, "luN"),
    "lrn": _w("यदि ऐसा होता", "If it had been so",
              "जो हुआ नहीं: “यदि वर्षा होती, तो अन्न होता”। दोनों वाक्यों में यही रूप आता है। व्याकरण में नाम: लृङ् लकार।",
              "What did not happen: “if it had rained, there would have been food”. Both halves use it. Name in grammar: lṛṅ.", 5, "lfN"),
    "ashirlin": _w("आशीर्वाद", "Blessing",
                   "केवल आशीर्वाद और शुभकामना में: “ऐसा हो!” आज्ञा वाला रूप भी यही काम करता है। व्याकरण में नाम: आशीर्लिङ् लकार।",
                   "Only for blessings and good wishes: “may it be!” The command form does the same work. Name in grammar: āśīrliṅ.", 5, "ASIrliN"),
}

PASSIVE_LEVEL = {"lat": 3, "lan": 3, "lrt": 4, "lot": 3, "vidhilin": 4}

PERSONS = {3: Bi(hi="वह / वे", en="he, she, it / they"), 2: Bi(hi="तू / तुम", en="you"), 1: Bi(hi="मैं / हम", en="I / we")}
NUMBERS = {1: Bi(hi="एक", en="one"), 2: Bi(hi="दो", en="two"), 3: Bi(hi="दो से अधिक", en="more than two")}
_WHO = {(3, 1): ("वह", "he, she, it"), (3, 2): ("वे दोनों", "those two"), (3, 3): ("वे सब", "they"),
        (2, 1): ("तू, तुम", "you (one)"), (2, 2): ("तुम दोनों", "you two"), (2, 3): ("तुम सब", "you all"),
        (1, 1): ("मैं", "I"), (1, 2): ("हम दोनों", "we two"), (1, 3): ("हम सब", "we")}
WHO = {k: Bi(hi=hi, en=en) for k, (hi, en) in _WHO.items()}

VOICE_P = Bi(hi="इस क्रिया के प्रत्यय: परस्मैपद (-ति, -तः, -अन्ति)।", en="Endings of this verb: parasmaipada (-ti, -taḥ, -anti).")
VOICE_A = Bi(hi="इस क्रिया के प्रत्यय: आत्मनेपद (-ते, -एते, -अन्ते)।", en="Endings of this verb: ātmanepada (-te, -ete, -ante).")
PASSIVE = Bi(hi="कर्मवाच्य: काम पर ज़ोर, करने वाले पर नहीं। करने वाला तृतीया में आता है, और क्रिया कर्म के अनुसार बदलती है।",
             en="Passive: the stress is on what is done. The doer takes the instrumental case (“by”), and the verb agrees with the thing done.")
IMPERSONAL = Bi(hi="भाववाच्य: जिस क्रिया का कर्म नहीं होता, उसमें केवल काम कहा जाता है: “मुझसे सोया जाता है”। सदा एक ही रूप रहता है।",
                en="Impersonal: a verb without an object just states the action: “sleeping is done by me”. It always keeps this one form.")

# Words made from the root. Uses: note 05 §1-§5.
KRT: dict[str, Wording] = {
    "ta": _w("हो चुका, किया हुआ", "done, gone",
             "काम पूरा हो चुका: “गत” गया हुआ, “कृत” किया हुआ। जिस पर काम हुआ उसे बताता है; जाने, बैठने, सोने जैसी क्रियाओं में करने वाले को भी। "
             "संज्ञा जैसा ही रूप लेता है। व्याकरण में नाम: क्त प्रत्यय।",
             "The action is complete: gata “gone”, kṛta “done”. It describes the thing acted on, and with verbs like go, sit, sleep "
             "also the doer. It takes the same form as its noun. Name in grammar: kta, past participle.", 2, "kta"),
    "tavat": _w("जिसने किया", "who has done",
                "भूतकाल कहने का सरल ढंग: “सः गतवान्”, वह गया; “सा गतवती”, वह गई। केवल करने वाले को बताता है। व्याकरण में नाम: क्तवतु प्रत्यय।",
                "An easy way to say the past: saḥ gatavān “he went”, sā gatavatī “she went”. It always describes the doer. "
                "Name in grammar: ktavatu.", 2, "ktavatu"),
    "at": _w("करता हुआ", "doing, while doing",
             "एक काम करते-करते दूसरा: “गच्छन् पठति”, चलता हुआ पढ़ता है। अकेले “वह जा रहा है” कहने के लिए वर्तमान काल लीजिए। व्याकरण में नाम: शतृ प्रत्यय।",
             "One action while another goes on: gacchan paṭhati “reads while walking”. To say just “he is going” use the present tense. "
             "Name in grammar: śatṛ, present participle.", 3, "Satf"),
    "ana": _w("करता हुआ", "doing, while doing",
              "एक काम करते-करते दूसरा: “वर्धमान” बढ़ता हुआ। आत्मनेपद वाली क्रियाओं का रूप। व्याकरण में नाम: शानच् प्रत्यय।",
              "One action while another goes on: vardhamāna “growing”. The shape used by ātmanepada verbs. "
              "Name in grammar: śānac, present participle.", 3, "SAnac"),
    "ya_passive": _w("जो किया जा रहा है", "being done",
                     "जिस पर अभी काम हो रहा है: “पठ्यमानं पुस्तकम्”, पढ़ी जा रही पुस्तक।",
                     "What is being acted on right now: paṭhyamānaṃ pustakam “the book being read”.", 4),
    "syat": _w("जो करने वाला है", "about to do",
               "जो आगे करेगा या करना चाहता है: “गमिष्यन्” जाने वाला, जो जाएगा।", "Who will do or means to do: gamiṣyan “about to go”.", 5),
    "syamana": _w("जो करने वाला है", "about to do",
                  "जो आगे करेगा या करना चाहता है। आत्मनेपद वाला रूप।", "Who will do or means to do. The ātmanepada shape.", 5),
    "tavya": _w("करना चाहिए (-तव्य)", "must be done (-tavya)",
                "कर्तव्य या ज़रूरत: “मया गन्तव्यम्”, मुझे जाना चाहिए। करने वाला “से” वाले रूप (तृतीया) में आता है। व्याकरण में नाम: तव्य प्रत्यय।",
                "Duty or need: mayā gantavyam “I must go”. The doer takes the “by” case (instrumental). Name in grammar: tavya.", 3, "tavya"),
    "aniya": _w("करने योग्य (-अनीय)", "fit to be done (-anīya)",
                "योग्य या उचित: “दर्शनीय” देखने योग्य, “करणीय” करने योग्य। व्याकरण में नाम: अनीयर् प्रत्यय।",
                "Fit or proper: darśanīya “worth seeing”, karaṇīya “to be done”. Name in grammar: anīyar.", 3, "anIyar"),
    "ya_gerundive": _w("करने योग्य (-य)", "fit to be done (-ya)",
                       "योग्य या सम्भव: “पेय” पीने योग्य, “देय” देने योग्य। हर धातु में रूप थोड़ा अलग बनता है, इसलिए याद रखिए।",
                       "Fit or possible: peya “drinkable”, deya “to be given”. The shape differs from root to root, so learn it.", 4),
    "tva": _w("करके", "having done",
              "पहले यह, फिर वह: “पठित्वा गच्छति”, पढ़कर जाता है। दोनों काम एक ही व्यक्ति करता है। यह शब्द कभी नहीं बदलता। व्याकरण में नाम: क्त्वा प्रत्यय।",
              "First this, then that: paṭhitvā gacchati “reads and then goes”. The same person does both. The word never changes. "
              "Name in grammar: ktvā.", 2, "ktvA"),
    "ya_absolutive": _w("करके", "having done",
                        "पहले यह, फिर वह: “आगत्य वदति”, आकर बोलता है। आगे उपसर्ग (प्र, आ, वि …) हो तो “त्वा” की जगह “य” आता है। "
                        "यह शब्द कभी नहीं बदलता। व्याकरण में नाम: ल्यप् प्रत्यय।",
                        "First this, then that: āgatya vadati “comes and speaks”. With a prefix (pra, ā, vi …) -ya stands in place of -tvā. "
                        "The word never changes. Name in grammar: lyap.", 2, "lyap"),
    "tum": _w("करने के लिए", "to do",
              "इच्छा, उद्देश्य या सामर्थ्य: “पठितुम् इच्छति”, पढ़ना चाहता है। यह शब्द कभी नहीं बदलता। व्याकरण में नाम: तुमुन् प्रत्यय।",
              "A wish, a purpose or an ability: paṭhitum icchati “wants to read”. The word never changes. Name in grammar: tumun, infinitive.",
              2, "tumun"),
    "ana_noun": _w("काम का नाम (-अन)", "the act of doing (-ana)",
                   "क्रिया से बनी संज्ञा: “गमनम्” जाना, “पठनम्” पढ़ना। सदा नपुंसकलिंग। हर धातु से बनती है।",
                   "A noun for the action: gamanam “going”, paṭhanam “reading”. Always neuter. Every root can form it.", 3, "lyuw"),
    "ti_noun": _w("काम या उसका फल (-ति)", "the act or its result (-ti)",
                  "क्रिया से बनी संज्ञा: “गति” चाल, “कृति” रचना। सदा स्त्रीलिंग।",
                  "A noun for the action or its result: gati “motion”, kṛti “a work”. Always feminine.", 3, "ktin"),
    "a_noun": _w("काम का नाम (-अ)", "the act or the thing (-a)",
                 "क्रिया से बनी संज्ञा: “पाक” पकाना, “जय” जीत। प्रायः पुंलिंग।",
                 "A noun for the action: pāka “cooking”, jaya “victory”. Mostly masculine.", 4, "GaY"),
    "tr": _w("करने वाला (-तृ)", "the doer (-tṛ)",
             "जो काम करता है: “कर्ता” करने वाला, “दाता” देने वाला। स्त्रीलिंग में “-त्री”।",
             "Who does it: kartā “doer”, dātā “giver”. The feminine ends in -trī.", 4, "tfc"),
    "aka": _w("करने वाला (-अक)", "the doer (-aka)",
              "जो काम करता है: “पाठक” पढ़ने वाला, “लेखक” लिखने वाला। स्त्रीलिंग में “-इका”।",
              "Who does it: pāṭhaka “reader”, lekhaka “writer”. The feminine ends in -ikā.", 4, "Rvul"),
    "in_agent": _w("जिसका यह स्वभाव है (-इन्)", "who does it by habit (-in)",
                   "प्रायः किसी शब्द के बाद जुड़ता है: “सत्यवादी”, सदा सच बोलने वाला।",
                   "Mostly stands after another word: satyavādī “who always speaks the truth”.", 5, "Rini"),
}

DERIVED: dict[str, Wording] = {
    "causative": _w("करवाना", "make someone do it",
                    "काम दूसरे से करवाना: “पठति” पढ़ता है, “पाठयति” पढ़ाता है। इसके अपने सब काल बनते हैं। व्याकरण में नाम: णिजन्त, प्रेरणार्थक।",
                    "To make someone else act: paṭhati “reads”, pāṭhayati “teaches”. It has all tenses of its own. "
                    "Name in grammar: ṇijanta, causative.", 3, "Rijanta"),
    "desiderative": _w("करना चाहना", "want to do it",
                       "एक ही शब्द में “करना चाहता है”: “पिपासति” पीना चाहता है। सरल ढंग: “पातुम् इच्छति”। व्याकरण में नाम: सन्नन्त।",
                       "“Wants to do” in one word: pipāsati “wants to drink”. The simple way is pātum icchati. "
                       "Name in grammar: sannanta, desiderative.", 5, "sannanta"),
    "intensive": _w("बार-बार या ज़ोर से करना", "do it again and again, or hard",
                    "“देदीप्यते” बहुत चमकता है। बहुत कम आता है; “पुनः पुनः” या “भृशम्” के साथ साधारण क्रिया लिखना सरल है। व्याकरण में नाम: यङन्त।",
                    "dedīpyate “shines brightly”. Rare; the plain verb with punaḥ punaḥ “again and again” is simpler. "
                    "Name in grammar: yaṅanta, intensive.", 5, "yaNanta"),
}

SECOND_SET = {
    "P": Bi(hi="दूसरे प्रत्यय: -ति वाले", en="other endings: -ti"),
    "A": Bi(hi="दूसरे प्रत्यय: -ते वाले", en="other endings: -te"),
}
_PASSIVE_TITLES = {
    "lat": ("किया जाता है", "is done"), "lan": ("किया गया", "was done"), "lrt": ("किया जाएगा", "will be done"),
    "lot": ("किया जाए", "let it be done"), "vidhilin": ("किया जाना चाहिए", "should be done"),
    "lit": ("किया गया: पुरानी कथाओं में", "was done: in old stories"), "lut": ("किया जाएगा: बाद में किसी दिन", "will be done: on a later day"),
    "lun": ("किया गया: साहित्य में", "was done: in literature"), "lrn": ("यदि किया जाता", "if it had been done"),
    "ashirlin": ("किया जाए: आशीर्वाद", "may it be done: a blessing"),
}
IMPERSONAL_TITLE = Bi(hi="केवल काम, बिना कर्म", en="the action alone, no object")
PROHIBITION = _w("मत करो", "Don't do it",
                 "“मा” के साथ साहित्यिक भूतकाल का रूप, आगे के “अ” के बिना। केवल मनाही के लिए। व्याकरण में नाम: माङ् के साथ लुङ्।",
                 "mā with the literary past, without its a- in front. Only for forbidding. Name in grammar: luṅ with māṅ.", 4)
WANTING = _w("करने की इच्छा, और इच्छा रखने वाला", "the wish to do, and who wishes",
             "“जिज्ञासा” जानने की इच्छा, “जिज्ञासु” जानना चाहने वाला। ये संज्ञा-शब्द “करना चाहना” वाली क्रिया से बहुत अधिक चलते हैं।",
             "jijñāsā “the wish to know”, jijñāsu “who wishes to know”. These words are far commoner than the verb they come from.", 4)
WISH = Bi(hi="करने की इच्छा (-आ)", en="the wish to do it (-ā)")
WISHING = Bi(hi="करने की इच्छा रखने वाला (-उ)", en="who wishes to do it (-u)")
UNCHANGING = _w("यह शब्द नहीं बदलता", "this word never changes",
                "इसे अव्यय कहते हैं। लिंग, वचन, विभक्ति और काल का इस पर कोई असर नहीं होता। जैसा है वैसा ही लिखिए।",
                "It is called an avyaya, an indeclinable. Gender, number, case and tense do not touch it. Write it just as it is.", 1, "avyaya")
UNKNOWN = _w("इसके रूप अभी हमारे पास नहीं", "we cannot make its forms yet",
             "यह शब्द रूप बदलता है, पर इसके रूप अभी हम नहीं बना पाते। इसका अर्थ यह नहीं कि रूप होते नहीं, या आपका लिखा रूप ग़लत है।",
             "This word does change its form, but we cannot make the forms yet. That does not mean it has none, "
             "or that a form you wrote is wrong.", 1)
PREFIX = _w("क्रिया के आगे जुड़ता है", "goes in front of a verb",
            "यह उपसर्ग है। अकेला नहीं आता; क्रिया के आगे जुड़कर उसका अर्थ बदलता है: “गच्छति” जाता है, “आगच्छति” आता है।",
            "This is a prefix (upasarga). It does not stand alone; in front of a verb it changes the meaning: gacchati “goes”, āgacchati “comes”.",
            2, "upasarga")


def passive(lakara: str) -> Wording:
    """The passive of a tense in words of its own: "was done", not the "went, read" of the active."""
    hi, en = _PASSIVE_TITLES[lakara]
    names = TENSES[lakara].explain.hi, TENSES[lakara].explain.en
    name_hi, name_en = names[0][names[0].index("व्याकरण में नाम"):], names[1][names[1].index("Name in grammar"):]
    return Wording(Bi(hi=hi, en=en), Bi(hi=f"“{hi.split(':')[0]}”। {PASSIVE.hi} {name_hi}", en=f"“{en.split(':')[0]}”. {PASSIVE.en} {name_en}"),
                   PASSIVE_LEVEL.get(lakara, 5), TENSES[lakara].term)


def for_fixed(pos: str) -> Wording:
    """What to say about a word for which there is nothing to inflect."""
    return {"ind": UNCHANGING, "prefix": PREFIX}.get(pos, UNKNOWN)
