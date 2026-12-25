"""Stages D and E use joined text, compounds, old tenses and quotations, which the word tests of `test_lessons` cannot read.
Here each such word is declared once, in the lists below, by its parts; the program joins the parts again and must
arrive at what the lesson says. Verse examples are scanned syllable by syllable.

What this does not cover: whether a sentence says what its translation says, and whether an answer list is complete.
"""

from __future__ import annotations

import re
from functools import lru_cache
from itertools import product

import pytest

import sanskrit_words as sw
from lesson_files import read, slp1
from test_lessons import ALSO, LESSONS, known, sanskrit, shown_in, stems, texts, uses

from sanstok.paths import content_dir, data_dir
from sanstok.sandhi import join
from sanstok.text import weights

# Words written together in the lessons, given apart. A trailing * marks a dual that never joins.
JOINED = """
न अस्ति
च इति
अद्य एव
इति अपि
वने अत्र
वने आसीत्
रामः अपि
रामः गच्छति
रामः इव
बालकाः आगताः
कविः अत्र
रामः च
रामः तत्र
सः गच्छति
एषः बालकः
सः अपि
सः आगतः
पुनः अपि
प्रातः एव
कविः रचयति
अत्र एकः वृद्धः कविः आसीत्
सः प्रतिदिनं नद्याः तीरे उपविशति
एकदा एकः शिशुः तत्र आगतः
सः कविः अद्य अपि तं शिशुं स्मरति
बालकः वदति
अत्र एव
अस्तु एतत्
गुरुः अवदत्
नृपः अत्र
एषः वृक्षः अतीव
मातृदेवः भव
पितृदेवः भव
छात्रः अपि तत्र अगच्छत्
शिष्यः अपि तत्र अगमत्
तत् एव
तत् न
तत् च
तत् जलम्
तत् लिखति
तत् श्रुत्वा
वाक् एव
तस्मिन् एव
तान् च
तान् तत्र
तान् जनान्
सत्यम् एव
सत्यात् न प्रमदितव्यम्
धर्मात् न प्रमदितव्यम्
कुशलात् न प्रमदितव्यम्
जगत् इदम्
एतत् श्रुत्वा
गुरून् च
कवी* अत्र आगतौ
तत् वचनं श्रुत्वा
तूष्णीम् अभवत्
सत्यम् अस्ति
सत्यात् न भेतव्यम्
सत्यात् भेतव्यम्
विनयात् याति
वागर्थौ इव
अभ्यासः हि
कौशलम् आवहति
उदबिन्दुः अपि
निम्नताम् आदधाति
दशरथः राजा
चेत् इदम्
द्वन्द्वम् अयोजयिष्यत्
अस्मिन् द्वये
विफलः अभविष्यत्
कः अपि
चेत् न
भवेत् लोके
शरत् चन्द्रः इव
शुद्धोदनः नाम
सम्पत्तयः तस्य
चर्म आवृता इव
अनार्यस्य ईदृशम्
कः अतिभारः
कः विदेशः
पिता इव
सखा इव
प्रियाय अर्हसि
च अल्पविषया
तितीर्षुः दुस्तरम्
मोहात् उडुपेन अस्मि
सूर्यप्रभवः वंशः
भोगेषु इन्द्रियाणाम्
तृप्तेः उपशान्तिः तत् सुखम्
लौल्यात् अनुपशान्तिः तत् दुःखम्
च इन्द्रियाणाम्
यतः भोगाभ्यासम् अनु
तस्मात् अनुपायः
यत्र धूमः तत्र अग्निः
जह्यात् विचिकित्साम्
हि अल्पम्
अनल्पम् अप्रत्यक्षम् अस्ति
यैः एव
तावत् इन्द्रियैः
प्रत्यक्षम् उपलभ्यते
तानि एव
च अप्रत्यक्षाणि
तत् यथा
भोगाभ्यासः इति
किम् अपि
सह एव
शेष्व एवम्
श्रेयः न
परः वा इति
वसुधा एव
च अयम्
मृगः मम
बन्धुः तथा
भवान् अपि
जन्मभूमिः च
स्वर्गात् अपि
प्रसिद्धार्थम् इन्दोः इन्दीवरद्युति
तनोति इति
ताम्रः ताम्रः एव
एव अस्तम् एति
महताम् एकरूपता
भोगाः न
भुक्ताः वयम् एव
भुक्ताः तपः न
कालः न
यातः वयम् एव
याताः तृष्णा
जीर्णाः वयम् एव
रथम् एव
प्रग्रहम् एव
एकः हि दोषः गुणसंनिपाते
निमज्जति इन्दोः
किरणेषु इव अङ्कः
कम् अपि
सः बालः एव
बलवतः विधेः वशात् उपसंपन्नया
जातस्नेहः तु
पिता एव अस्य
मातृताम् अकरोत्
पितुः अधोमुखी
ब्रूयात् न
सत्यम् अप्रियम्
न अनृतम्
ब्रूयात् एषः
ध्रुवः मृत्युः
क्षयान्ताः निचयाः
संयोगाः विप्रयोगान्ताः मरणान्तम्
विप्रयोगान्ताः मरणान्तम्
द्विचतुष्पादयोः ह्रस्वम्
दीर्घम् अन्ययोः
सुखस्य अनन्तरम्
दुःखस्य अनन्तरम्
ददाति अस्मै
मनः दुर्निग्रहम्
यत् दृष्टम्
यत् मया
वहति एषा
सत्यम् एतत् न संशयः
मात्राः तथा
तृतीये अपि
सा आर्या
पुरुषसिंहम् उपैति
लक्ष्मीः दैवेन
देयम् इति
कापुरुषाः वदन्ति
भवेत् यस्मिन् अभ्यासेन
तेन एव
दीपः इव
वृक्षः इव
पथि छत्रम् इव
स्थेयस्य इव
केचित् इह
प्रथयन्ति अवज्ञाम्
तान् प्रति
न एषः
उत्पत्स्यते अस्ति
कालः हि अयम्
निरवधिः विपुला
प्रबन्धम् अनेकादर्शगतम्
रचितः तर्कसंग्रहः
"""
# Compounds: bare stems, then the last member with its ending. A negative a- or an -tA/-tva is written as a member too.
COMPOUNDS = """
मातृ देवः
पितृ देवः
अ प्रियस्य
सुन्दर ता
स्व भाषायाः
निज भाषायाः
राज पुत्रः
नील कमलम्
राम लक्ष्मणौ
राम लक्ष्मणाः
राम लक्ष्मणः
पीत अम्बरः
सुख दुःखे
राम लक्ष्मण भरताः
राम सीते
सीता रामौ
सीता रामाः
हस्त पादम्
विशाल नेत्रा
विशाल नेत्रे
विशाल नेत्रम्
कृत निश्चयः
कृत निश्चया
वाक् अर्थौ
वाक् अर्थ प्रतिपत्तये
पार्वती परमेश्वरौ
परम ईश्वरः
सूर्य चन्द्रौ
चन्द्र सूर्यौ
अन् उचितम्
स पुत्रः
सह पुत्रः
स पुत्रकः
स परिवारः
माता पितरौ
राज पुत्र कथा
विद्वत् पितरम्
गुरु कुलम्
ग्राम जनाः
मधुर फलम्
नदी तीरे
जन हितम्
मित्र गृहम्
प्रिय मित्रस्य
नदी तीर वृक्ष छायायाम्
वृक्ष छायायाम्
अन्ध कविः
अन्ध कवेः
उद बिन्दुः
रूप विधान यत्नः
स्पृहणीय शोभम्
इतिहास लेखकः
इतिहास कारः
उपानह् गूढ पादस्य
जन्म भूमिः
पाप समाचारः
हर्ष निर्भरः
लन्दन नगरे
दिल्ली नगरे
दिल्ली नगर्याम्
दिल्ली नगरम्
दिल्ली नगरीम्
जाल पुटम्
जाल स्थानम्
दूर स्थाः
दूर स्थः
दूर स्थान्
रेल यानम्
रेल यानेन
दूर दर्शनम्
नृ पतिः
नृ पतिना
नृ पतेः
कपोत युगलम्
पूजा स्थानम्
सूर्य प्रभवः
अल्प विषया
भोग अभ्यासेन
भोग अभ्यासः
नास्तिक्य बुद्धिः
नास्तिक्य बुद्धिम्
अन् अल्पम्
अ प्रत्यक्षाणि
अ प्रत्यक्षम्
भोग अभ्यासम्
श्रोतृ गणः
लघु चेतसाम्
लघु चेताः
उदार चरितानाम्
उदार चरितः
काकतालीय न्यायः
काकतालीय न्यायेन
अन्ध गज न्यायः
अन्ध गज न्यायेन
देहली दीप न्यायः
ग्राम वृद्ध वचन श्रवणम्
कमल जन्म भूमिः
वीर पुत्रः
नदी जलम्
प्रसिद्ध अर्थम्
इन्दीवर द्युति
प्रतीति सुभगम्
इन्दु द्युतिः
अ विस्मृता
अ विस्मृतः
विस्मरण रहितः
एक रूपता
विद्या दीपः
स्मृति दीपः
कूप जलम्
कारण माला
गुण संनिपाते
विशेष उक्तिः
नव पलाश पलाश वनम्
ललित लवङ्ग लता परिशीलन कोमल मलय समीरे
मधुकर निकर करम्बित कोकिल कूजित कुञ्ज कुटीरे
जात स्नेहः
चषक द्वयम्
शून्य गृह द्वार उपविष्टा
लीला कमल पत्राणि
अ प्रियम्
अन् ऋतम्
क्षय अन्ताः
पतन अन्ताः
विप्रयोग अन्ताः
मरण अन्तम्
निशा अन्तम्
पश्चात्ताप अन्तः
गृह अन्ता
मौन अन्ताः
आनन्द अन्तः
प्रभात अन्तः
प्रभात अन्ता
क्षमा अन्ताः
क्षमा अन्तः
गीत अन्तानि
सागर अन्ताः
जल बिन्दु निपातेन
द्वि चतुः पादयोः
पूर्व अर्धः
पुरुष सिंहम्
पुरुष सिंहः
स्व संदर्भम्
स्व संदर्भः
राग द्वेष बहिष्कृता
भूत अर्थ कथने
भूत अर्थः
सप्त वर्षः
सप्त वर्षा
भावि जनेभ्यः
अन् एक आदर्श गतम्
विक्रम संवत्
सप्त वर्षीयः
सप्त वर्षीया
तृतीय दिनाङ्के
"""
# Verbs with a prefix that the Kosha lacks: prefix, then the form of the plain verb.
PREFIXED = """
परि भवति
परि अभवत्
"""
# Correct words that neither our lexicon nor the Kosha has: names, modern words, rare forms. Reason after #.
OTHER = """
चिरन्तनेन # चिरम् + तन, P. 4.3.23
चिरन्तनम्
सामाजिकी धार्मिकी # feminine of -ika is -iki, P. 4.1.15
यथाशक्ति # avyayibhava, P. 2.1.7; DCS 30 times, e.g. MBh 1.123
रामलक्ष्मणभरताः # names
दशरथः # name
भैषीः भूत् # aorist without the augment, after mA
शुद्धोदनः # name
लिङ्कनः लिङ्कनस्य # a name, n09 3
गान्धिः गान्धेः # a name, declined like kavi, n09 3
एलिजाबेत् # a name left bare, n09 3
डेविडस्य लन्दने # names
दिल्ली दिल्लीम् दिल्ल्याम् # a city, declined like nadI
सङ्गणकम् सङ्गणकेन सङ्गणकं संगणकेन गणकम् गणकेन # n09 3
प्रतिशतम् प्रतिशतं # avyayibhava, n08 A2
रेलयानम् रेलयानेन दूरवाणी दूरभाषः जालपुटम् जालस्थानम् अन्तर्जालम् रुग्णालयः # n09 3
भुवि श्रियः श्रियम् श्रियि पुमांसः पुमांसम् पुमान् # n03 3.6, 2.5, 2.6; the same in sanstok.forms
मिलिष्यावः # a form seen today, named as such in D15-3
दृढीभवति दृढीकरोति एकीभूतौ एकीभवतः एकीभवति एकीकरोति लघूभूतः लघूभवति लघूकरोति स्पष्टीभवति स्पष्टीकरोति स्पष्टीकृतवान् स्पष्टीकृत्य स्वीकरोति स्वीकृतवान् स्वीकृत्य # cvi, P. 5.4.50, 7.4.26, 7.4.32
स्वीकृता स्वीकृतम् स्पष्टीभूतम् # cvi, P. 5.4.50, 7.4.32
केचित् # ke + cit, P. 8.3.7 does not apply; MBh and everywhere
आभूषणम् # Apte ābhūṣaṇa; Hindi too
अनुपशान्तिः # YSBhā 2.15
कठिनत्वात् # -tva taught in D05, ablative as deva
भैष्ट # mā + aorist of bhī, BhāgPur 4.8.82
केनचित् # kena + cit
काकतालीयन्यायेन # kākatālīya P. 5.3.106; Jacob's collection
निमज्जति # KumSaṃ 1.3; masj class 6, P. 8.4.53
गुणसंनिपाते # KumSaṃ 1.3
कञ्चित् # kam + cit, parasavarna P. 8.4.59
अधोमुखी # KumSaṃ 6.84; adhas + mukha, feminine -I P. 4.1.54
ब्रूयादेष # ब्रूयात् + एषः before a consonant, ManuS 4.138; P. 6.1.132
श्रुतबोधः # name of a book
सुवृत्ततिलकम् # name of a book
उपेन्द्रवज्रा # name of a metre
इन्द्रवज्रा # name of a metre
मन्दाक्रान्ता # name of a metre
च्छत्रम् # chattram after a short vowel, P. 6.1.73
च्छत्रमिव # chattram after a short vowel, P. 6.1.73, + iva
उद्योगिनम् # accusative of udyogin, Hitop 0.33
चतुर्थके # caturthaka, Śrutabodha 4
स्वसंदर्भम् # Suvṛttatilaka 3.27
नैष # na + eṣaḥ before a consonant, P. 6.1.132
२०२६ # a year
२०८३ # a year
अन्नंभट्टेन # a name, Tarkasaṃgraha 77.2
"""
# Words that stand only inside quotations; their meaning is given with the line.
QUOTED = """
सकृन्निपातमात्रेणोदबिन्दुरपि
नास्तिक्यबुद्धिम्
"""
# (metre, line or verse) for every verse that a lesson shows as an example of its metre.
VERSES: list[tuple[str, str]] = [
    # E11
    ("anuzwuB", "उद्यमेन हि सिध्यन्ति कार्याणि न मनोरथैः"),
    ("anuzwuB", "जलबिन्दुनिपातेन क्रमशः पूर्यते घटः"),
    # E12
    ("anuzwuB", "श्लोके षष्ठं गुरु ज्ञेयं सर्वत्र लघु पञ्चमम् । द्विचतुष्पादयोर्ह्रस्वं सप्तमं दीर्घमन्ययोः"),
    ("anuzwuB", "सुखस्यानन्तरं दुःखं दुःखस्यानन्तरं सुखम्"),
    ("anuzwuB", "सत्येन पूयते साक्षी धर्मः सत्येन वर्धते"),
    ("anuzwuB", "कालः पचति भूतानि कालः संहरति प्रजाः"),
    ("anuzwuB", "माता दुग्धं ददात्यस्मै सत्यं वदति सा सदा"),
    ("anuzwuB", "दुग्धं माता ददात्यस्मै ग्रामं गच्छति मे पिता"),
    # E13
    ("anuzwuB", "गृहे नास्ति पिता वृद्धः शून्या तिष्ठति पीठिका । दीपं ददाति मे माता द्वारि तत्र दिने दिने"),
    ("anuzwuB", "यद् दृष्टं यन्मया भुक्तं यत् पित्रा कथितं पुरा । तत् सर्वं लिखितं पत्रे तुभ्यं तिष्ठतु सर्वदा"),
    ("anuzwuB", "असंशयं महाबाहो मनो दुर्निग्रहं चलम् । अभ्यासेन तु कौन्तेय वैराग्येण च गृह्यते"),
    ("anuzwuB", "दीपं ददाति मे माता कूपे वारि सुशीतलम्"),
    ("anuzwuB", "दीपं ददाति मे माता वहत्येषा शनैः शनैः"),
    ("anuzwuB", "दीपं ददाति मे माता सत्यमेतन्न संशयः"),
    # E14
    ("upajAti", "माता गृहे दीप इव प्रकाशा । पिता वने वृक्ष इव प्रशान्तः"),
    ("indravajrA", "मित्रं पथि च्छत्रमिव प्रियं मे"),
    ("upendravajrA", "पिता वने वृक्ष इव प्रशान्तः"),
    ("vasantatilakA", "उद्योगिनं पुरुषसिंहमुपैति लक्ष्मीः । दैवेन देयमिति कापुरुषा वदन्ति"),
    ("mandAkrAntA", "कश्चित्कान्ताविरहगुरुणा स्वाधिकारात्प्रमत्तः"),
    ("anuzwuB", "वृत्ते यस्य भवेद्यस्मिन्नभ्यासेन प्रगल्भता । स तेनैव विशेषेण स्वसंदर्भं प्रदर्शयेत्"),
    ("AryA", "यस्याः पादे प्रथमे द्वादश मात्रास्तथा तृतीयेऽपि । अष्टादश द्वितीये चतुर्थके पञ्चदश सार्या"),
    # E15
    ("anuzwuB", "श्लाघ्यः स एव गुणवान् रागद्वेषबहिष्कृता । भूतार्थकथने यस्य स्थेयस्येव सरस्वती"),
    ("vasantatilakA", "ये नाम केचिदिह नः प्रथयन्त्यवज्ञां । जानन्ति ते किमपि तान्प्रति नैष यत्नः"),
    ("vasantatilakA", "उत्पत्स्यतेऽस्ति मम कोऽपि समानधर्मा । कालो ह्ययं निरवधिर्विपुला च पृथ्वी"),
]

KOSHA = data_dir() / "vidyut" / "kosha"
IDS = sorted(k for k in LESSONS if k[0] in "DE")
stage_de = pytest.mark.parametrize("lid", IDS)


AFFIXES = {"a", "an", "tA", "tAm", "tayA", "tAyAH", "tvam", "tvena", "su", "dur"}


def lines(block: str) -> list[list[str]]:
    return [words for line in block.splitlines() if (words := line.split("#")[0].split())]


def joins(words: list[str], context: str) -> set[str]:
    """Every permitted way to write these words together. A trailing * marks a dual that never joins."""
    first, *rest = words
    out = {slp1(first.rstrip("*"))}
    for i, word in enumerate(rest):
        flags = frozenset({"dual"}) if words[i].endswith("*") else frozenset()
        out = {" ".join([*head[:-1], r.text]) for text in out for head in [text.split(" ")]
               for r in join(head[-1], slp1(word.rstrip("*")), a_flags=flags, context=context)}
    return out


@lru_cache(maxsize=None)
def declared() -> dict[str, list[str]]:
    """Joined piece -> the words it is made of."""
    out: dict[str, list[str]] = {}
    for block, context in ((JOINED, "sentence"), (COMPOUNDS, "compound"), (PREFIXED, "prefix")):
        for words in lines(block):
            own = {sw.tidy(slp1(w.strip("*-"))) for w in words}
            for text in joins(words, context):
                for piece in map(sw.tidy, text.split()):
                    if piece not in own:          # a word that did not change is no explanation of itself
                        out.setdefault(piece, []).extend(words)
    return out


@lru_cache(maxsize=1)
def kosha():
    if not KOSHA.exists():
        pytest.skip("data/vidyut is not downloaded")
    from vidyut.kosha import Kosha
    return Kosha(str(KOSHA))


@lru_cache(maxsize=None)
def readings(word: str) -> list:
    ends = {"H": "sr", "m": "M", "t": "d", "k": "gc", "w": "qjS"}.get(word[-1], "")
    return [e for w in [word, *(word[:-1] + c for c in ends)] for e in kosha().get(w)]


def is_word(word: str) -> bool:
    return word in AFFIXES or word in uses(frozenset(sw.lexicon())) or word in stems() or bool(readings(word))


def spelled(block: str) -> set[str]:
    return {sw.tidy(slp1(w.strip("*-"))) for words in lines(block) for w in words}


@stage_de
def test_every_word_is_accounted_for(lid):
    other, quoted, joined = spelled(OTHER), spelled(QUOTED), declared()
    wrong = {(p, w) for p, w in sanskrit(LESSONS[lid])
             if not (is_word(w) or w in joined or w in other or w in quoted)}
    assert not wrong


def test_the_parts_are_words():
    other, quoted = spelled(OTHER), spelled(QUOTED)
    parts = {w for words in lines(JOINED) for w in words} | {words[-1] for words in lines(COMPOUNDS)}
    wrong = {w for w in parts for s in [sw.tidy(slp1(w.strip("*-")))]
             if not (is_word(s) or s in other or s in quoted or s in declared())}
    assert not wrong


def _verb_keys(entries) -> set[tuple[str, ...]]:
    verbs = [sw.lexicon()[e]["verb"] for e in entries if "verb" in sw.lexicon().get(e, {})]
    return {(v["upadesha"], *v.get("prefixes", [])) for v in verbs}


def _keys(reading) -> set[tuple[str, ...]]:
    """What a reading belongs to: ("stem", x) for a noun, (root, prefixes...) for a verb and all that is made from it."""
    base = getattr(reading, "pratipadika_entry", None)
    dhatu = getattr(reading, "dhatu_entry", None) or getattr(base, "dhatu_entry", None)
    out = {("stem", reading.lemma)} if base is not None else set()
    if dhatu is not None:
        out.add((dhatu.dhatu.aupadeshika, *[{"AN": "A"}.get(p, p) for p in dhatu.dhatu.prefixes]))
    return out


@stage_de
def test_vocabulary_is_introduced(lid):
    """Every word is taught by the syllabus up to here, or explained in this lesson or in an earlier `explain` step."""
    entries, _, shown = known(lid)
    can = uses(frozenset(entries))
    local = {w for pair in texts(LESSONS[lid]) for w in shown_in(pair["hi"])}
    keys = _verb_keys(entries)
    keys |= {("stem", sw.lexicon()[e]["nominal"]["stem"]) for e in entries if "nominal" in sw.lexicon().get(e, {})}
    keys |= {k for w in shown | local for r in readings(w) for k in _keys(r)}

    vouched = spelled(OTHER)

    def met(word: str, trail: frozenset[str] = frozenset()) -> bool:
        if word in trail:                         # a word joined with itself in the list: no help in explaining it
            return False
        if word in vouched or word in AFFIXES or word in can or word in shown or word in local or word in stems():
            return True
        if any(_keys(r) & keys for r in readings(word)):
            return True
        return word in declared() and all(met(sw.tidy(slp1(w.strip("*-"))), trail | {word}) for w in declared()[word])

    quoted = spelled(QUOTED)
    unmet = {(p, w) for p, w in sanskrit(LESSONS[lid]) if not p.endswith(ALSO) and w not in quoted and not met(w)}
    assert not unmet


# ------------------------------------------------------------------ metre

@pytest.mark.parametrize("n", range(len(VERSES)))
def test_verses_scan(n):
    metre, text = VERSES[n]
    assert not faults(metre, text), text


PATTERNS = {                                      # notes 08, section B4; the last syllable of a line may be either
    "indravajrA": "GGLGGLLGLGG", "upendravajrA": "LGLGGLLGLGG", "vaMSasTa": "LGLGGLLGLGLG", "drutavilambita": "LLLGLLGLLGLG",
    "vasantatilakA": "GGLGLLLGLLGLGG", "mAlinI": "LLLLLLGGGLGGLGG", "mandAkrAntA": "GGGGLLLLLGGLGGLGG",
    "SiKariRI": "LGGGGGLLLLLGGLLLG", "SArdUlavikrIqita": "GGGLLGLGLLLGGGLGGLG", "sragDarA": "GGGGLGGLLLLLLGGLGGLGG",
}


def syllable_weights(line: str) -> str:
    return weights(re.sub(r"[^A-Za-z']", "", slp1(line)))


def faults(metre: str, text: str) -> list[str]:
    lines_ = [part.strip() for part in re.split("[।॥\n]", text) if part.strip()]
    if metre == "anuzwuB":
        return [f for half in lines_ for f in half_sloka(syllable_weights(half))]
    if metre == "AryA":
        return [f for half, moras in zip(lines_, (30, 27), strict=True) for f in arya_half(syllable_weights(half), moras)]
    found = [syllable_weights(x) for x in lines_]
    want = {PATTERNS[m] for m in (["indravajrA", "upendravajrA"] if metre == "upajAti" else [metre])}
    size = len(next(iter(want)))
    quarters = [w[i:i + size] for w in found for i in range(0, len(w), size)]
    return [f"{q}" for q in quarters if q[:-1] not in {w[:-1] for w in want}]


EVEN = re.compile("(?!.LL.|.GLG).{4}LGL.")       # the shloka, notes 08, section B3
ODD = re.compile("(?!.LL.).{4}LGG.|(?!.LL).{3}GLLL.|.GLGGLL.|.GGGGLL.|.GLGGGG.|(?!.LL).{3}GGLG.")


def half_sloka(w: str) -> list[str]:
    """Sixteen syllables: the first eight pathya or one of the four vipulas."""
    if len(w) != 16:
        return [f"{len(w)} syllables: {w}"]
    return [f"odd quarter: {w[:8]}"] * (not ODD.fullmatch(w[:8])) + [f"even quarter: {w[8:]}"] * (not EVEN.fullmatch(w[8:]))


def arya_half(w: str, moras: int) -> list[str]:
    """Seven groups of four moras and a last syllable; in the short half the sixth group is one light syllable."""
    groups, i = [], 0
    for n in range(1, 8):
        size, start = (1 if n == 6 and moras == 27 else 4), i
        while i < len(w) - 1 and sum(1 if x == "L" else 2 for x in w[start:i]) < size:
            i += 1
        groups.append(w[start:i])
        if sum(1 if x == "L" else 2 for x in w[start:i]) != size:
            return [f"group {n} is {w[start:i]}: {w}"]
    out = [f"group {n} is LGL: {w}" for n in (1, 3, 5, 7) if groups[n - 1] == "LGL"]
    if moras == 30 and groups[5] not in ("LGL", "LLLL"):
        out.append(f"group 6 is {groups[5]}: {w}")
    if i != len(w) - 1:
        out.append(f"{len(w) - i} syllables after the seventh group: {w}")
    return out


# ------------------------------------------------------------------ rule cards

def test_rule_steps_name_real_cards():
    cards = set()
    for path in (content_dir() / "rules").glob("cards_*.yaml"):
        cards |= {card["id"] for card in read(path)}
    named = {(lid, s["rule"]) for lid, lesson in LESSONS.items() if lid[0] in "DE" for s in lesson["steps"] if s["kind"] == "rule"}
    assert not {(lid, rule) for lid, rule in named if rule not in cards}
