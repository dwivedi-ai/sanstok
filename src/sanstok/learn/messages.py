"""What the learner is told, in Hindi and English: first what is right, then where to look. Short, calm, no praise.

Words of Sanskrit stand in **bold**, as in the lessons.
"""

from __future__ import annotations

from ..contracts import Bi, Features
from ..text import deva
from .slips import Slip

CASES: dict[int, Bi] = {
    1: Bi(hi="“कौन, क्या” (कर्ता, प्रथमा)", en="who or what does it (nominative)"),
    2: Bi(hi="“किसे, क्या, कहाँ को” (कर्म या लक्ष्य, द्वितीया)", en="the object or the goal (accusative)"),
    3: Bi(hi="“किससे, किसके साथ” (साधन या साथ, तृतीया)", en="with or by what (instrumental)"),
    4: Bi(hi="“किसके लिए, किसे देना” (चतुर्थी)", en="for or to whom (dative)"),
    5: Bi(hi="“कहाँ से” (अलग होना, पञ्चमी)", en="from where (ablative)"),
    6: Bi(hi="“किसका” (षष्ठी)", en="whose, of what (genitive)"),
    7: Bi(hi="“कहाँ, कब” (में, पर; सप्तमी)", en="where or when (locative)"),
    8: Bi(hi="पुकारने का रूप (सम्बोधन)", en="the calling form (vocative)"),
}
NUMBERS: dict[int, Bi] = {1: Bi(hi="एक", en="one"), 2: Bi(hi="दो", en="two"), 3: Bi(hi="दो से अधिक", en="more than two")}
PERSONS: dict[int, Bi] = {1: Bi(hi="“मैं, हम”", en="“I, we”"), 2: Bi(hi="“तुम”", en="“you”"),
                          3: Bi(hi="“वह, वे” (और “आप”)", en="“he, she, they” (and the polite “you”)")}
GENDERS: dict[str, Bi] = {"m": Bi(hi="पुल्लिंग", en="masculine"), "f": Bi(hi="स्त्रीलिंग", en="feminine"), "n": Bi(hi="नपुंसकलिंग", en="neuter")}
TIMES: dict[str, Bi] = {
    "lat": Bi(hi="वर्तमान", en="the present"), "lan": Bi(hi="भूतकाल", en="the past"), "lrt": Bi(hi="भविष्य", en="the future"),
    "lot": Bi(hi="आज्ञा या प्रार्थना", en="a command or request"), "vidhilin": Bi(hi="“चाहिए, हो सकता है”", en="“should, may”"),
    "lit": Bi(hi="पुराना भूतकाल (लिट्)", en="the perfect"), "lun": Bi(hi="भूतकाल (लुङ्)", en="the aorist"),
    "lut": Bi(hi="भविष्य (लुट्)", en="the second future"),
    "lrn": Bi(hi="“ऐसा होता तो”", en="“would have”"), "ashirlin": Bi(hi="आशीर्वाद", en="a blessing"),
}
SHAPES: dict[str, Bi] = {
    "ta": Bi(hi="**-त** वाला भूतकाल", en="the past in **-त**"), "tavat": Bi(hi="**-तवत्** वाला भूतकाल", en="the past in **-तवत्**"),
    "tva": Bi(hi="“करके” (**-त्वा**)", en="“having done” (**-त्वा**)"),
    "ya_absolutive": Bi(hi="उपसर्ग के साथ “करके” (**-य**)", en="“having done” after a prefix (**-य**)"),
    "tum": Bi(hi="“करने के लिए” (**-तुम्**)", en="“to do” (**-तुम्**)"), "at": Bi(hi="“करते हुए” (**-अत्**)", en="“while doing” (**-अत्**)"),
    "ana": Bi(hi="“करते हुए” (**-मान**)", en="“while doing” (**-मान**)"),
    "ya_passive": Bi(hi="“किया जाता हुआ” (**-यमान**)", en="“being done” (**-यमान**)"),
    "tavya": Bi(hi="“करना चाहिए” (**-तव्य**)", en="“must be done” (**-तव्य**)"),
    "aniya": Bi(hi="“करने योग्य” (**-अनीय**)", en="“to be done” (**-अनीय**)"),
    "ya_gerundive": Bi(hi="“करने योग्य” (**-य**)", en="“to be done” (**-य**)"),
    "ana_noun": Bi(hi="काम का नाम (**-अन**: “करना”)", en="the name of the action (**-अन**: “doing”)"),
    "a_noun": Bi(hi="क्रिया से बनी संज्ञा", en="the noun made from this verb"), "ti_noun": Bi(hi="क्रिया से बनी संज्ञा (**-ति**)", en="the noun in **-ति**"),
    "aka": Bi(hi="“करने वाला” (**-अक**)", en="“one who does” (**-अक**)"), "tf": Bi(hi="“करने वाला” (**-तृ**)", en="“one who does” (**-तृ**)"),
}


def sanskrit(slp1: str) -> str:
    return f"**{deva(slp1.replace('_', ' '))}**"


def _bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


def join(*parts: Bi | None) -> Bi:
    kept = [p for p in parts if p]
    return Bi(hi=" ".join(p.hi for p in kept), en=" ".join(p.en for p in kept))


# ------------------------------------------------------------------ fixed sentences

RIGHT = _bi("सही।", "Right.")
RIGHT_TOO = _bi("यह भी सही है।", "This is right too.")
REST_RIGHT = _bi("बाकी शब्द ठीक हैं।", "The other words are right.")
EMPTY = _bi("अभी कुछ लिखा नहीं गया।", "Nothing has been written yet.")
UNCHANGED = _bi("यह वही वाक्य है जो दिया गया था; भूल अभी उसी में है।", "This is the sentence as it was given; the mistake is still in it.")
SAME_WORD = _bi("यह वही रूप है जो दिया गया था। इसे बदलना है।", "This is the form as it was given. It has to change.")
STILL_JOINED = _bi("शब्द ठीक पहचाने हैं। यहाँ हर शब्द अलग, अपने मूल अंत के साथ लिखना है।",
                   "The words are the right ones. Here each is to stand alone, with its own ending.")
NOT_JOINED = _bi("शब्द सही हैं। यहाँ उन्हें जोड़कर लिखना है।", "The words are right. Here they are to be written joined.")
SAVED = _bi("आपका लेख सहेजने के लिए तैयार है। इसकी जाँच अभी नहीं हुई है।", "Your text can be saved. It has not been checked.")
CHOICE_WRONG = _bi("यह विकल्प ठीक नहीं है।", "This choice does not fit.")
UNLISTED = _bi("यह हमारे उत्तर से अलग लिखा है, इसलिए हम पक्का नहीं कह सकते। दोनों को मिलाकर देखिए; बात एक हो तो आपका वाक्य भी ठीक हो सकता है।",
               "This is worded differently from our answer, so we cannot be sure. Compare the two; if they say the same, yours may be right as well.")
NOTHING_KNOWN = _bi("इसमें हमारे उत्तर का कोई शब्द नहीं मिला। हमारा उत्तर देखकर एक बार फिर लिखिए।",
                    "We found none of the words of our answer here. Look at ours and write it once more.")
SEVERAL = _bi("एक साथ कई जगह अंतर है।", "It differs in several places.")
ORDER = _bi("शब्द सब सही हैं। क्रम देखिए: कुछ शब्द यहाँ साथ-साथ रहते हैं।",
            "All the words are right. Look at the order: some of them belong side by side here.")
PLAIN = _bi("अक्षर मेल खाते हैं, पर रोमन में बिना चिह्नों के लिखने से दीर्घ मात्रा और विसर्ग नहीं दिखते। हमारे रूप से मिलाइए, या देवनागरी में लिखिए।",
            "The letters agree, but plain Latin typing does not show long vowels or visarga. Compare with our spelling, or write in Devanagari.")
GRAMMAR_HOLDS = _bi("व्याकरण की दृष्टि से इसमें हमें कोई भूल नहीं मिली।", "We found no mistake of grammar in it.")


def practise(form: str) -> Bi:
    return _bi(f"यहाँ {sanskrit(form)} वाले रूप का अभ्यास है; एक बार वह भी लिखकर देखिए।",
               f"This exercise practises the form {sanskrit(form)}; write it once as well.")


NOT_FIRST = _bi("यह छोटा रूप वाक्य के आरंभ में नहीं आता; वहाँ पूरा रूप लिखिए।", "This short form cannot open a sentence; write the full form there.")
NEGATED = _bi("**न** से बात उलट जाती है: एक वाक्य कहता है कि ऐसा है, दूसरा कि ऐसा नहीं है।",
              "**न** turns the meaning round: one sentence says that it is so, the other that it is not.")


GENDER_OPEN = _bi("वाक्य से लिंग तय न होता हो तो आपका रूप भी सही है।", "If the sentence does not say who they are, your form is right as well.")


YOU_OPEN = _bi("आपने बात एक से नहीं, कई लोगों से कही है: **यूयम्**। वाक्य से यह तय नहीं होता, इसलिए आपका उत्तर भी ठीक है।",
               "You are speaking to several people, not to one: **यूयम्**. The sentence does not say which, so your answer is right as well.")
ORDER_OPEN = _bi("शब्द सब सही हैं, पर उनका क्रम हमारे उत्तर से अलग है। देखिए कि हर शब्द उसी के पास है जिसकी वह बात कहता है।",
                 "All the words are right, but they stand in another order than ours. See that each is near the word it speaks of.")
BY_OR_OF = _bi("**-तव्य, -अनीय, -य** वाले रूप के साथ करने वाला तृतीया में भी आता है और षष्ठी में भी।",
               "With the forms in **-तव्य, -अनीय, -य** the doer may stand in the instrumental or in the genitive.")
NEARNESS = _bi("“पास” और “दूर” के शब्द द्वितीया, तृतीया, पंचमी या सप्तमी में आ सकते हैं।",
               "Words for “near” and “far” may stand in the accusative, instrumental, ablative or locative.")


def compound(typed: str) -> Bi:
    return _bi(f"{sanskrit(typed)}: आपने शब्दों को जोड़कर एक शब्द (समास) बनाया है। बात वही हो तो यह भी ठीक है; हमारे उत्तर से मिलाइए।",
               f"{sanskrit(typed)}: you have made one word of several, a compound. If it says the same, it is right as well; compare with ours.")


def short_before_vowel(ours: str) -> Bi:
    return _bi(f"पर मूल रूप {sanskrit(ours)} है, दीर्घ स्वर के साथ। दूसरे स्वर से पहले उसे ह्रस्व लिखना केवल एक पुराना विकल्प है।",
               f"But the word itself is {sanskrit(ours)}, with a long vowel. Writing it short before another vowel is only an old option.")


def tiles_left(words: list[str]) -> Bi:
    named = ", ".join(f"**{w}**" for w in words)
    return Bi(hi=f"{named} के बिना भी वाक्य ठीक है, पर यहाँ दिए हुए सारे शब्द लगाइए।",
              en=f"The sentence is correct without {named} too, but here use all the words given.")


def words_missing(count: int) -> Bi:
    if count == 1:
        return _bi("एक शब्द छूट गया है।", "One word is missing.")
    return _bi(f"जो लिखा है वह ठीक है। {count} शब्द अभी छूटे हैं।", f"What you have written is right. {count} words are still missing.")


def sentence(note: Bi | None) -> Bi | None:
    """A note of the library as a full sentence."""
    if note is None:
        return None
    return _bi(note.hi.rstrip(" ।.;") + "।", note.en.rstrip(" .;")[:1].upper() + note.en.rstrip(" .;")[1:] + ".")


def our_meaning(meaning: str) -> Bi:
    return _bi(f"आपके शब्द हमारे शब्दों से अलग हैं। हमारा अर्थ: “{meaning}”। बात एक ही हो तो आपका उत्तर ठीक है।",
               f"Your wording differs from ours. Our meaning: “{meaning}”. If it says the same, your answer is right.")


def meaning_opposite(ours: str) -> Bi:
    return _bi(f"“नहीं” देखिए: एक वाक्य कहता है कि ऐसा है, दूसरा कि ऐसा नहीं है। हमारा अर्थ: “{ours}”।",
               f"Look at the “not”: one says that it is so, the other that it is not. Our meaning: “{ours}”.")


def pairs_wrong(right: int, total: int) -> Bi:
    return _bi(f"{total} में से {right} जोड़े सही हैं। बाकी को फिर मिलाइए।", f"{right} of {total} pairs are right. Match the others again.")


# ------------------------------------------------------------------ one difference

def _named(names: dict, key: object) -> Bi:
    return names.get(key, _bi("दूसरा रूप", "another form"))


def _kind_of_form(f: Features) -> Bi:
    if f.krt:
        return _named(SHAPES, f.krt)
    if f.lakara:
        return _named(TIMES, f.lakara)
    return _bi("संज्ञा का रूप", "a noun form")


def explain_all(slips: list[Slip]) -> Bi:
    """At most two differences; the same difference in two words is said once."""
    first = slips[0]
    if len(slips) > 1 and slips[1].kind == first.kind == "number" and slips[1].want and first.want and slips[1].want.number == first.want.number:
        both = Slip("number", first.expected, first.typed, first.want, first.have)
        said = explain(both)
        pair = f"{sanskrit(first.typed)}, {sanskrit(slips[1].typed)}"
        return _bi(said.hi.replace(sanskrit(first.typed), pair, 1), said.en.replace(sanskrit(first.typed), pair, 1))
    return join(*(explain(s) for s in slips[:2]))


def explain(slip: Slip) -> Bi:
    """What to look at. The right form itself is shown separately, as the expected answer."""
    typed, want, have = sanskrit(slip.typed) if slip.typed else "", slip.want, slip.have
    match slip.kind:
        case "visarga":
            if slip.typed.endswith("H"):
                return _bi(f"{typed}: अंत में विसर्ग (ः) नहीं आता।", f"{typed}: no visarga (ः) at the end.")
            return _bi(f"{typed}: अंत में विसर्ग (ः) छूट गया है।", f"{typed}: the visarga (ः) at the end is missing.")
        case "final-m":
            return _bi(f"{typed}: अंत का **म्** (या बिंदी) छूट गया है।", f"{typed}: the final **म्** (or its dot) is missing.")
        case "halant":
            return _bi(f"{typed}: आख़िरी अक्षर पर हलन्त (्) चाहिए। संस्कृत में अंत का अ बोला जाता है।",
                       f"{typed}: the last letter needs a halanta (्). In Sanskrit a final a is spoken.")
        case "length":
            return _bi(f"{typed}: मात्रा देखिए, ह्रस्व और दीर्घ का अंतर है।",
                       f"{typed}: look at the vowels; one should be long where it is short, or the other way round.")
        case "sibilant":
            return _bi(f"{typed}: **श**, **ष** और **स** में से दूसरा अक्षर चाहिए।", f"{typed}: another of **श**, **ष** and **स** belongs here.")
        case "natva":
            return _bi(f"{typed}: **न** और **ण** देखिए। **र**, **ष** या **ऋ** के बाद **न** प्रायः **ण** हो जाता है।",
                       f"{typed}: look at **न** and **ण**. After **र**, **ष** or **ऋ** an **न** usually becomes **ण**.")
        case "breath":
            return _bi(f"{typed}: एक व्यंजन पास की ध्वनि से बदल गया है।", f"{typed}: one consonant has been swapped for a neighbour.")
        case "letters":
            return _bi(f"{typed}: एक-दो अक्षर अलग हैं।", f"{typed}: a letter or two differ.")
        case "space":
            return _bi(f"{typed}: इसे एक साथ, बिना जगह छोड़े लिखते हैं।", f"{typed}: this is written as one word.")
        case "avagraha":
            return _bi(f"{typed}: यहाँ आरंभ का अ छिपा है। अलग लिखें तो **अ** दिखेगा, जोड़ें तो ऽ लगेगा।",
                       f"{typed}: an initial a is hidden here. Apart, write the **अ**; joined, write ऽ.")
        case "causative" if want and want.derived:
            return _bi(f"{typed}: इसमें करने वाला ख़ुद करता है। यहाँ “करवाना” वाला रूप चाहिए।",
                       f"{typed}: here one acts oneself. The sentence needs the form for making someone else do it.")
        case "causative":
            return _bi(f"{typed}: यह “करवाना” वाला रूप है। यहाँ करने वाला ख़ुद करता है।",
                       f"{typed}: this form means making someone else do it. Here one acts oneself.")
        case "sandhi" if " " in slip.expected:
            return _bi(f"{typed}: ये शब्द जुड़कर ऐसे नहीं लिखे जाते। अलग-अलग ये {sanskrit(slip.expected)} हैं।",
                       f"{typed}: joined, these words are not written like this. Apart they are {sanskrit(slip.expected)}.")
        case "sandhi":
            return _bi(f"{typed}: इस जगह संधि से यह रूप नहीं बनता। अकेला शब्द {sanskrit(slip.expected)} है।",
                       f"{typed}: joining does not give this form here. By itself the word is {sanskrit(slip.expected)}.")
        case "number":
            return _bi(f"{typed}: वचन बदलिए। यहाँ {_named(NUMBERS, want.number).hi} की बात है, यह रूप {_named(NUMBERS, have.number).hi} के लिए है।",
                       f"{typed}: change the number. This form is for {_named(NUMBERS, have.number).en}; here it is {_named(NUMBERS, want.number).en}.")
        case "case":
            return _bi(f"{typed}: शब्द सही है, अंत बदलेगा। यहाँ {_named(CASES, want.case).hi} वाला रूप चाहिए।",
                       f"{typed}: the word is right, its ending changes. Here it must show {_named(CASES, want.case).en}.")
        case "gender":
            return _bi(f"{typed}: लिंग देखिए। यहाँ {_named(GENDERS, want.gender).hi} चाहिए।",
                       f"{typed}: look at the gender. Here it is {_named(GENDERS, want.gender).en}.")
        case "person":
            return _bi(f"{typed}: क्रिया का अंत कर्ता से नहीं मिलता। यहाँ {_named(PERSONS, want.person).hi} वाला अंत चाहिए।",
                       f"{typed}: the ending does not fit the doer. Here it is the ending for {_named(PERSONS, want.person).en}.")
        case "time":
            return _bi(f"{typed}: क्रिया सही है, काल बदलेगा। यहाँ {_kind_of_form(want).hi} चाहिए।",
                       f"{typed}: the right verb in another tense. Here it is {_kind_of_form(want).en}.")
        case "shape" | "past":
            return _bi(f"{typed}: क्रिया सही है, रूप दूसरा है। यहाँ {_kind_of_form(want).hi} चाहिए।",
                       f"{typed}: the right verb in another shape. Here it is {_kind_of_form(want).en}.")
        case "voice":
            return _bi(f"{typed}: क्रिया सही है, पर वाच्य दूसरा है: करने वाला आगे है या जिस पर काम हुआ, यह देखिए।",
                       f"{typed}: the right verb, but look whether the sentence is about the doer or about what is done.")
        case "vocative":
            return _bi(f"{typed}: यह पुकारने का रूप है। यहाँ {_named(CASES, want.case).hi} वाला रूप चाहिए।",
                       f"{typed}: this is the calling form. Here it must show {_named(CASES, want.case).en}.")
        case "ending":
            return _bi(f"{typed}: शब्द सही है, अंत दूसरा चाहिए{_place(want).hi}।",
                       f"{typed}: the word is right, but it needs another ending{_place(want).en}.")
        case "pada":
            return _bi(f"{typed}: यह क्रिया अंत का दूसरा वर्ग लेती है (**-ति** या **-ते**)।",
                       f"{typed}: this verb takes the other set of endings (**-ति** or **-ते**).")
        case "augment":
            return _bi(f"{typed}: भूतकाल के आरंभ का **अ-** छूट गया है।", f"{typed}: the **अ-** that opens the past is missing.")
        case "form":
            return _bi(f"{typed}: शब्द सही है, पर उसका रूप ऐसे नहीं बनता।", f"{typed}: the word is right, but its form is made differently.")
        case "stem":
            return _bi(f"{typed}: यह कोश वाला मूल शब्द है। वाक्य में इसे अंत (विभक्ति) चाहिए।",
                       f"{typed}: this is the bare word, as dictionaries list it. In a sentence it needs an ending.")
        case "variant":
            return _bi(f"{typed}: यह भी शुद्ध रूप है।", f"{typed}: this form is correct as well.")
        case "compound":
            return compound(slip.typed)
        case "missing":
            return words_missing(1)
        case "extra":
            return _bi(f"{typed}: यह शब्द हमारे उत्तर में नहीं है।", f"{typed}: this word is not in our answer.")
        case "copula":
            return _bi(f"{typed}: यहाँ क्रिया पहले से है। हिन्दी के “हूँ, है” के लिए अलग शब्द नहीं चाहिए।",
                       f"{typed}: there is a verb already. Hindi हूँ and है need no word of their own here.")
        case "order":
            return ORDER
        case "unknown":
            return _bi(f"{typed}: यह शब्द हमारे कोश में नहीं मिला।", f"{typed}: we did not find this word in our dictionary.")
        case "word":
            return _bi(f"{typed}: यह दूसरा शब्द है।", f"{typed}: this is another word.")
    return SEVERAL


def _place(f: Features | None) -> Bi:
    if f is None or not f.case and not f.person:
        return _bi("", "")
    if f.person:
        return _bi(f": {_named(PERSONS, f.person).hi}, {_named(NUMBERS, f.number).hi} के लिए",
                   f": the one for {_named(PERSONS, f.person).en}, for {_named(NUMBERS, f.number).en}")
    return _bi(f": {_named(CASES, f.case).hi}, {_named(NUMBERS, f.number).hi} के लिए",
               f": {_named(CASES, f.case).en}, for {_named(NUMBERS, f.number).en}")


def other_word(typed: str, hi: str, en: str) -> Bi:
    return _bi(f"{sanskrit(typed)} दूसरा शब्द है" + (f" (“{hi}”)" if hi else "") + "। अर्थ वही बैठता हो तो यह भी ठीक है; हमारे उत्तर से मिलाइए।",
               f"{sanskrit(typed)} is another word" + (f" (“{en}”)" if en else "") + ". If the meaning fits, it is right as well; compare with ours.")


def dropped_visarga(joined: str, word: str) -> Bi:
    return _bi(f"जोड़कर बोलने में यहाँ विसर्ग हट जाता है, इसलिए {sanskrit(joined)} ठीक है। अकेला शब्द {sanskrit(word)} है।",
               f"The visarga drops here when the words are joined, so {sanskrit(joined)} is right. By itself the word is {sanskrit(word)}.")
