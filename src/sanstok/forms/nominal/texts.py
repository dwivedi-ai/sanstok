"""What the learner reads: names of cases, numbers, genders and classes, and the notes on odd forms.

The plain meaning always comes first, the grammarians' name second."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ...contracts import Bi


def _bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


# case -> (plain meaning, name)
CASES: dict[int, tuple[Bi, Bi]] = {
    1: (_bi("कौन, क्या (करने वाला)", "who, what (the doer)"), _bi("प्रथमा", "nominative, 1st")),
    2: (_bi("किसे, क्या; को (जिस पर काम हो)", "whom, what (the object)"), _bi("द्वितीया", "accusative, 2nd")),
    3: (_bi("से, के द्वारा, के साथ", "by, with"), _bi("तृतीया", "instrumental, 3rd")),
    4: (_bi("के लिए, को (देना)", "for, to"), _bi("चतुर्थी", "dative, 4th")),
    5: (_bi("से (अलग होना), के कारण", "from, because of"), _bi("पञ्चमी", "ablative, 5th")),
    6: (_bi("का, के, की", "of, ’s"), _bi("षष्ठी", "genitive, 6th")),
    7: (_bi("में, पर", "in, on, at"), _bi("सप्तमी", "locative, 7th")),
    8: (_bi("हे …! (पुकारना)", "O …! (calling)"), _bi("सम्बोधन", "vocative")),
}
NUMBERS: dict[int, tuple[Bi, Bi]] = {
    1: (_bi("एक", "one"), _bi("एकवचन", "singular")),
    2: (_bi("दो", "two"), _bi("द्विवचन", "dual")),
    3: (_bi("दो से अधिक", "more than two"), _bi("बहुवचन", "plural")),
}
GENDERS: dict[str, Bi] = {
    "m": _bi("पुंलिंग", "masculine"),
    "f": _bi("स्त्रीलिंग", "feminine"),
    "n": _bi("नपुंसकलिंग", "neuter"),
    "mfn": _bi("तीनों लिंग", "all genders"),
}

ROWS = [_bi(f"{plain.hi} — {name.hi}", f"{plain.en} — {name.en}") for plain, name in CASES.values()]
COLUMNS = [_bi(f"{plain.hi} — {name.hi}", f"{plain.en} — {name.en}") for plain, name in NUMBERS.values()]
CELLS = {(c, n): _bi(f"{case.hi}; {number.hi} ({case_name.hi} {number_name.hi})",
                     f"{case.en}; {number.en} ({case_name.en}, {number_name.en})")
         for c, (case, case_name) in CASES.items() for n, (number, number_name) in NUMBERS.items()}

# How a word reads in each case; {} is the meaning of the word.
MEANING: dict[int, Bi] = {
    1: _bi("{} (काम करने वाला)", "{} (as the doer)"),
    2: _bi("{} को", "{} (as the object)"),
    3: _bi("{} से, {} के द्वारा", "by or with {}"),
    4: _bi("{} के लिए", "for {}"),
    5: _bi("{} से (अलग)", "from {}"),
    6: _bi("{} का, के, की", "of {}"),
    7: _bi("{} में, {} पर", "in or on {}"),
    8: _bi("हे {}!", "O {}!"),
}

HOW_TO_READ = _bi(
    "हर पंक्ति बताती है कि शब्द वाक्य में क्या काम कर रहा है। तीन खाने हैं: एक, दो, और दो से अधिक।",
    "Each row says what the word does in the sentence. The three columns are one, two, and more than two.")
AGREES = _bi("यह शब्द अपने संज्ञा-शब्द जैसा रूप लेता है: वही लिंग, वही विभक्ति, वही वचन।",
             "This word takes the same gender, case and number as the noun it goes with.")

CLASSES: dict[str, Bi] = {
    "a": _bi("“अ” पर समाप्त शब्द, जैसे “राम, फल”। सबसे अधिक शब्द इसी तरह चलते हैं।",
             "Words ending in -a, such as rāma, phala. Most words follow this pattern."),
    "A": _bi("“आ” पर समाप्त स्त्रीलिंग शब्द, जैसे “माला”।", "Feminine words ending in -ā, such as mālā."),
    "A_root": _bi("धातु के “आ” पर समाप्त शब्द, जैसे “विश्वपा”। बहुत कम मिलते हैं।",
                  "Words ending in the -ā of a root, such as viśvapā. Very rare."),
    "A_name": _bi("“हाहा” जैसा नाम, जिसमें “आ” बना रहता है।", "A name such as hāhā, which keeps its -ā."),
    "A_mother": _bi("“माँ” के अर्थ वाले शब्द, जैसे “अम्बा”। पुकारने में “हे अम्ब!”।",
                    "Words for “mother”, such as ambā. In calling: he amba!"),
    "i": _bi("ह्रस्व “इ” पर समाप्त शब्द, जैसे “कवि, मति, वारि”।", "Words ending in short -i, such as kavi, mati, vāri."),
    "u": _bi("ह्रस्व “उ” पर समाप्त शब्द, जैसे “गुरु, धेनु, मधु”।", "Words ending in short -u, such as guru, dhenu, madhu."),
    "I": _bi("दीर्घ “ई” पर समाप्त स्त्रीलिंग शब्द, जैसे “नदी”।", "Feminine words ending in long -ī, such as nadī."),
    "I_s": _bi("“लक्ष्मी” जैसे शब्द: “नदी” की तरह, पर पहले रूप में विसर्ग: “लक्ष्मीः”।",
               "Words like lakṣmī: as nadī, but the first form keeps -ḥ: lakṣmīḥ."),
    "I_root": _bi("“धी, श्री” जैसे शब्द, जिनमें स्वर से पहले “ई” का “इय्” होता है: “धियः”।",
                  "Words like dhī and śrī, where ī becomes iy before a vowel: dhiyaḥ."),
    "I_root_y": _bi("“सेनानी” जैसे शब्द, जिनमें स्वर से पहले “ई” का “य्” होता है: “सेनान्यः”।",
                    "Words like senānī, where ī becomes y before a vowel: senānyaḥ."),
    "I_name": _bi("“ई” पर समाप्त कुछ पुंलिंग शब्द, जैसे “ययी, वातप्रमी”। बहुत कम मिलते हैं।",
                  "A few masculine words in -ī, such as yayī, vātapramī. Very rare."),
    "U": _bi("दीर्घ “ऊ” पर समाप्त स्त्रीलिंग शब्द, जैसे “वधू”।", "Feminine words ending in long -ū, such as vadhū."),
    "U_root": _bi("“भू” जैसे शब्द, जिनमें स्वर से पहले “ऊ” का “उव्” होता है: “भुवः”।",
                  "Words like bhū, where ū becomes uv before a vowel: bhuvaḥ."),
    "U_root_v": _bi("“खलपू” जैसे शब्द, जिनमें स्वर से पहले “ऊ” का “व्” होता है: “खलप्वः”।",
                    "Words like khalapū, where ū becomes v before a vowel: khalapvaḥ."),
    "U_name": _bi("“ऊ” पर समाप्त कुछ पुंलिंग शब्द, जैसे “हूहू”। बहुत कम मिलते हैं।",
                  "A few masculine words in -ū, such as hūhū. Very rare."),
    "f_agent": _bi("“करने वाला” बताने वाले शब्द, जैसे “कर्तृ, दातृ”: “कर्ता, कर्तारम्”।",
                   "Words for a doer, such as kartṛ, dātṛ: kartā, kartāram."),
    "f_kin": _bi("रिश्तों के शब्द, जैसे “पितृ, मातृ”: “पिता, पितरम्”।", "Words for relatives, such as pitṛ, mātṛ: pitā, pitaram."),
    "an": _bi("“अन्” पर समाप्त शब्द, जैसे “राजन्, आत्मन्, नामन्”।", "Words ending in -an, such as rājan, ātman, nāman."),
    "an_short": _bi("“पूषन्, अर्यमन्”: “राजन्” जैसे, पर “पूषणम्” में स्वर ह्रस्व।",
                    "pūṣan and aryaman: like rājan, but with a short vowel in pūṣaṇam."),
    "han": _bi("“-हन्” (मारने वाला) पर समाप्त शब्द, जैसे “वृत्रहन्”।", "Words ending in -han “slayer”, such as vṛtrahan."),
    "in": _bi("“वाला” बताने वाले “-इन्” शब्द, जैसे “गुणिन्, विद्यार्थिन्”।", "Words in -in “having”, such as guṇin, vidyārthin."),
    "mat": _bi("“वाला” बताने वाले “-मत्, -वत्” शब्द, जैसे “बुद्धिमत्, भगवत्”; और “गतवत्” (जो गया)।",
               "Words in -mat, -vat “having”, such as buddhimat, bhagavat; also gatavat “having gone”."),
    "mahat": _bi("“महत्” (बड़ा): “महान्, महान्तम्”।", "mahat “great”: mahān, mahāntam."),
    "at": _bi("“करता हुआ” बताने वाले शब्द, जैसे “गच्छत्” (जाता हुआ)।", "Words for “doing”, such as gacchat “going”."),
    "at_both": _bi("“तुदत्” जैसे शब्द, जिनके स्त्रीलिंग में दो रूप सही हैं: “तुदन्ती, तुदती”।",
                   "Words like tudat, with two feminines: tudantī, tudatī."),
    "at_weak": _bi("“कुर्वत्, सत्” जैसे शब्द, जिनका स्त्रीलिंग “-अती” है: “कुर्वती, सती”।",
                   "Words like kurvat, sat, with a feminine in -atī: kurvatī, satī."),
    "at_redup": _bi("“ददत्” जैसे शब्द, जिनमें “न्” नहीं आता: “ददत्, ददतम्”।", "Words like dadat, which take no n: dadat, dadatam."),
    "as": _bi("“अस्” पर समाप्त शब्द, जैसे “मनस्, चन्द्रमस्”।", "Words ending in -as, such as manas, candramas."),
    "is": _bi("“इस्, उस्” पर समाप्त शब्द, जैसे “हविस्, धनुस्”।", "Words ending in -is, -us, such as havis, dhanus."),
    "yas": _bi("“अधिक” बताने वाले “-यस्” शब्द, जैसे “श्रेयस्, गरीयस्”।", "Words of comparison in -yas, such as śreyas, garīyas."),
    "vas": _bi("“विद्वस्” जैसे शब्द: “विद्वान्, विद्वांसम्, विदुषः”।", "Words like vidvas: vidvān, vidvāṃsam, viduṣaḥ."),
    "ac": _bi("दिशा बताने वाले “-अच्” शब्द, जैसे “प्राच्, प्रत्यच्”।", "Words of direction in -ac, such as prāc, pratyac."),
    "stop": _bi("दूसरे व्यञ्जन पर समाप्त शब्द, जैसे “वाच्, मरुत्, दिश्”।", "Words ending in another consonant, such as vāc, marut, diś."),
    "pron_t": _bi("सर्वनाम जैसे चलने वाले “अन्य, इतर, कतर”; नपुंसक में “अन्यत्”।",
                  "anya, itara, katara: they follow the pronouns; neuter anyat."),
    "pron_m": _bi("सर्वनाम जैसे चलने वाले “सर्व, विश्व, एक”: “सर्वे, सर्वस्मै”।",
                  "sarva, viśva, eka: they follow the pronouns: sarve, sarvasmai."),
    "pron_free": _bi("“पूर्व, पर, स्व” आदि: कुछ खानों में सर्वनाम जैसा और साधारण, दोनों रूप सही।",
                     "pūrva, para, sva and others: in some boxes both the pronoun form and the plain form are right."),
    "pron_plural": _bi("“प्रथम, अल्प, अर्ध” आदि: बहुवचन में दो रूप: “प्रथमाः, प्रथमे”।",
                       "prathama, alpa, ardha and others: two plurals: prathamāḥ, prathame."),
    "pron_order": _bi("“द्वितीय, तृतीय”: कुछ एकवचन रूप सर्वनाम जैसे भी: “द्वितीयस्मै”।",
                      "dvitīya, tṛtīya: some singular forms may also follow the pronouns: dvitīyasmai."),
    "special": _bi("इस शब्द की अपनी अलग तालिका है। इसे अलग से याद करना होता है।",
                   "This word has a table of its own. It has to be learnt separately."),
}

NOTES: dict[str, Bi] = {
    "enclitic": _bi("छोटा रूप। वाक्य के आरम्भ में या “च, वा, एव” से पहले नहीं आता।",
                    "The short form. It never begins a sentence and never stands before ca, vā, eva."),
    "short_stem": _bi("इसी शब्द के छोटे रूप से बना; अर्थ वही है। अधिकतर पुराने ग्रन्थों और काव्य में।",
                      "Made from a shorter form of the same word; same meaning. Mostly in old texts and verse."),
    "pati": _bi("“पति” अकेला हो तो व्याकरण पहला रूप ही मानता है; यह रूप महाकाव्यों में मिलता है और समास के अंत में नियमित है।",
                "For pati standing alone grammar gives the first form; this one occurs in the epics and is regular at the end of a compound."),
    "maghavat": _bi("“मघवत्” से बना रूप; अर्थ वही है।", "Made from maghavat, another form of the same name."),
    "jaras": _bi("“जरा” (बुढ़ापा) का दूसरा रूप “जरस्”। कम मिलता है।", "From jaras, another form of jarā “old age”. Less common."),
    "ushanah": _bi("ग्रन्थों में मिलता है, पर पाणिनि के अनुसार “उशना” होना चाहिए।",
                   "Found in texts, but by Pāṇini’s rule it should be uśanā."),
    "tas": _bi("“से” के अर्थ में “-तः” वाला रूप; बहुत चलता है।", "The form in -tas “from”; very common."),
    "again": _bi("केवल तब, जब उसी की बात दोबारा हो रही हो। वाक्य के आरम्भ में नहीं आता।",
                 "Only when the same person or thing is mentioned again. It never begins a sentence."),
    "pradhi": _bi("“नदी” की तरह माना हुआ रूप; विद्वानों में मतभेद है।", "Treated like nadī; the authorities disagree."),
    "ubhaya": _bi("“उभय” का द्विवचन विवादित है; दो के लिए “उभौ” लिखिए।", "The dual of ubhaya is disputed; for two write ubhau."),
    "eka_dual": _bi("“एक” का द्विवचन लगभग नहीं चलता; कुछ व्याकरण इसे मानते ही नहीं।",
                    "The dual of eka is hardly ever used; some grammars do not accept it."),
    "eka_plural": _bi("बहुवचन में “एक” का अर्थ है “कुछ, कई लोग”।", "In the plural eka means “some”."),
    "scores": _bi("यहाँ अर्थ बदलता है: “दो बीस”, “कई बीस”। साधारण गिनती में एकवचन ही आता है।",
                  "The meaning changes here: “two twenties”, “many twenties”. For plain counting use the singular."),
    "compound_n": _bi("समास में “न” और “ण” दोनों सही हैं।", "In a compound both n and ṇ are right here."),
    "other_feminine": _bi("स्त्रीलिंग के दूसरे सही रूप से बना।", "Made from the other correct feminine of this word."),
    "one_number": _bi("यह शब्द प्रायः इस वचन में नहीं आता।", "This word is not normally used in this number."),
    "no_s": _bi("बिना विसर्ग का रूप; “ः” वाला रूप लिखना अच्छा है।", "The form without -ḥ; the one with -ḥ is better."),
    "verse": _bi("पुराने काव्य में मिलता है; गद्य में पहला रूप लिखिए।", "Found in older verse; in prose write the first form."),
    "suBru": _bi("कवियों में यही रूप अधिक मिलता है, पर कड़े नियम से “सुभ्रूः” होना चाहिए।",
                 "Poets mostly use this form, though the strict rule asks for subhrūḥ."),
}


@lru_cache(maxsize=1)
def rules() -> dict[str, tuple[str, Bi]]:
    """rule id -> (what it changes, one plain sentence). Kinds: ending, stem, word, why."""
    out = {}
    for line in Path(__file__).with_name("rules.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        rule, kind, hi, en = line.split("\t")
        out[rule] = (kind, _bi(hi, en))
    return out
