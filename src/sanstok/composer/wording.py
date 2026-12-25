"""What the writer reads: one plain line for each word. The meaning comes first, the name in grammar after it."""

from __future__ import annotations

from ..contracts import Bi, Features


def bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


CASES = {
    1: bi("प्रथमा विभक्ति", "the nominative, the 1st case"),
    2: bi("द्वितीया विभक्ति", "the accusative, the 2nd case"),
    3: bi("तृतीया विभक्ति", "the instrumental, the 3rd case"),
    4: bi("चतुर्थी विभक्ति", "the dative, the 4th case"),
    5: bi("पञ्चमी विभक्ति", "the ablative, the 5th case"),
    6: bi("षष्ठी विभक्ति", "the genitive, the 6th case"),
    7: bi("सप्तमी विभक्ति", "the locative, the 7th case"),
    8: bi("सम्बोधन", "the vocative, the calling form"),
}
NUMBERS = {1: bi("एकवचन", "singular"), 2: bi("द्विवचन", "dual"), 3: bi("बहुवचन", "plural")}
HOW_MANY = {1: bi("एक", "one"), 2: bi("दो", "two"), 3: bi("दो से अधिक", "more than two")}
GENDERS = {"m": bi("पुंलिंग", "masculine"), "f": bi("स्त्रीलिंग", "feminine"), "n": bi("नपुंसकलिंग", "neuter")}

ROLES = {
    "agent": bi("काम करने वाला", "the doer"),
    "topic": bi("वह, जिसके बारे में बात हो रही है,", "what the sentence is about"),
    "causee": bi("काम करवाए जाने वाला", "the one who is made to act"),
    "object": bi("कर्म (जिस पर काम हो)", "the object, what the action falls on,"),
    "content": bi("इस क्रिया का दूसरा कर्म", "the second object of this verb"),
    "instrument": bi("साधन या कारण", "the means or the cause"),
    "companion": bi("साथी", "the companion"),
    "recipient": bi("पाने वाला (या जिसके लिए काम हो)", "the receiver, or the one the action is for,"),
    "source": bi("आरम्भ का स्थान या कारण", "the point the action starts from"),
    "place": bi("जगह", "the place"),
    "relation": bi("मालिक (जिसका यह हो)", "the one it belongs to"),
    "time": bi("समय", "the time"),
    "address": bi("पुकारा जाने वाला", "the one being called"),
    "other": bi("क्रिया का साथी शब्द", "a word this verb calls for"),
}
WHO = {
    (3, 1): bi("वह", "he, she or it"), (3, 2): bi("वे दोनों", "those two"), (3, 3): bi("वे", "they"),
    (2, 1): bi("तुम (एक)", "you (one)"), (2, 2): bi("तुम दोनों", "you two"), (2, 3): bi("तुम सब", "you all"),
    (1, 1): bi("मैं", "I"), (1, 2): bi("हम दोनों", "we two"), (1, 3): bi("हम", "we"),
}
TENSES = {
    "lat": bi("वर्तमान काल", "the present"),
    "lan": bi("भूतकाल", "the past"),
    "lrt": bi("भविष्यत् काल", "the future"),
    "lot": bi("आज्ञा या निवेदन का रूप", "the form for a command or a request"),
    "vidhilin": bi("“करना चाहिए, कर सकता है” का रूप", "the form for “should” and “may”"),
    "lit": bi("बहुत पुरानी, अपनी आँखों से न देखी घटना का भूतकाल", "the past of old events the speaker did not see"),
    "lut": bi("तय दिन वाला भविष्यत् काल", "the future with a fixed day"),
    "lun": bi("साहित्यिक भूतकाल", "the literary past, the aorist"),
    "lrn": bi("“ऐसा होता तो”: जो हुआ नहीं", "“would have”: what did not happen"),
    "ashirlin": bi("आशीर्वाद का रूप", "the form for a blessing"),
}
_KRT = {
    "ta": bi("“-त” वाला भूतकाल", "the past form in -ta"),
    "tavat": bi("“-तवत्” वाला भूतकाल", "the past form in -tavat"),
    "tavya": bi("“करना चाहिए” का रूप, -तव्य", "the “must be done” form in -tavya"),
    "aniya": bi("“करना चाहिए” का रूप, -अनीय", "the “should be done” form in -anīya"),
    "ya_gerundive": bi("“करने योग्य” का रूप, -य", "the “to be done” form in -ya"),
    "tva": bi("“करके”: पहले यह काम, -त्वा", "“having done”: this comes first, -tvā"),
    "ya_absolutive": bi("“करके”: पहले यह काम; आगे उपसर्ग है, इसलिए -त्वा नहीं, -य", "“having done”: this comes first; there is a prefix, so -ya and not -tvā"),
    "tum": bi("“करने के लिए, करना”, -तुम्", "“to do”, -tum"),
    "at": bi("“करता हुआ”", "“doing”, at the same time"),
    "ana": bi("“करता हुआ”", "“doing”, at the same time"),
    "ya_passive": bi("“किया जाता हुआ”", "“being done”"),
}


def krt(name: str) -> Bi:
    return _KRT[name]


def form_name(f: Features) -> Bi:
    """Short name of a noun form: “dative singular”."""
    case, number = CASES[f.case], NUMBERS[f.number]
    return bi(f"{case.hi}, {number.hi}", f"{case.en.split(',')[0].removeprefix('the ')} {number.en}")


def sentence(line: Bi) -> Bi:
    """A note from the library as a sentence of its own: capital letter, full stop."""
    return bi(line.hi if line.hi[-1] in "।?!" else f"{line.hi}।", f"{line.en[0].upper()}{line.en[1:]}" + ("" if line.en[-1] in ".?!" else "."))
