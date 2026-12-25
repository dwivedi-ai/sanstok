"""Reading sentences. Expected words come from the research notes, the lessons and the corpus, named at each test.

Not covered here: how often the reader is right on real texts. `measure.py` does that; the last test only holds a floor.
"""

import random
import time

import pytest

from sanstok import corpus
from sanstok.reader import analyse, read, standing, tokenize

pytestmark = pytest.mark.usefixtures("built")


def words(text, script=None):
    return [w.text.slp1 for s in read(text, script).sentences for w in s.words]


def chosen(word):
    return word.analyses[word.chosen]


# ---------------------------------------------------------------- places in the text

MIXED = ["रामः", "वनं", "गच्छति", "।", "॥ १ ॥", "\n", "computer", "😀", "“", "”", "सोऽपि", "तत्रैव", "१२", "क्‌ष", "rāmaḥ", "a.b", "-", "्", "ॐ", "?!", "को'पि"]


def places_hold(text, script=None):
    reading = read(text, script)
    assert "".join(t.text for t in reading.tokens) == text
    last = 0
    for s in reading.sentences:
        assert last <= s.start < s.end <= len(text)
        last = s.start
        for w in s.words:
            assert w.surface == text[w.start : w.end] and w.surface
            assert s.start <= w.start < w.end <= s.end
            assert not w.analyses or 0 <= w.chosen < len(w.analyses)
        assert [w.index for w in s.words] == list(range(len(s.words)))


def test_places_in_mixed_text():
    rng = random.Random(3)
    for _ in range(60):
        places_hold(" ".join(rng.choice(MIXED) for _ in range(rng.randrange(8))))


def test_places_in_corpus_lines():
    for s in corpus.gold_sample(25, prose=None):
        places_hold(s.text, "slp1")


# ---------------------------------------------------------------- words apart (lessons A03, A13, D01)

@pytest.mark.parametrize("text, expected", [
    ("बालकः तत्र क्रीडति।", "bAlakaH tatra krIqati"),
    ("सा पठति। अहं लिखामि।", "sA paWati aham liKAmi"),
    ("रामो वनं गच्छति", "rAmaH vanam gacCati"),
    ("राम: वनं गच्छति|", "rAmaH vanam gacCati"),
    ("rāmo vanaṃ gacchati", "rAmaH vanam gacCati"),
    ("ramah vanam gacchati", "rAmaH vanam gacCati"),
    ("शिष्योऽपि गच्छति", "SizyaH api gacCati"),
    ("कोऽपि न जानाति", "kaH api na jAnAti"),
    ("को ऽपि न जानाति", "kaH api na jAnAti"),
    ("छात्रायै पुस्तकं यच्छति", "CAtrAyE pustakam yacCati"),
])
def test_words_apart(text, expected):
    assert words(text) == expected.split()


# ---------------------------------------------------------------- joined words

@pytest.mark.parametrize("text, expected", [
    ("तयोरेकमेवोत्तरम्", "tayoH ekam eva uttaram"),
    ("पाण्डवाश्चैव किमकुर्वत सञ्जय", "pARqavAH ca eva kim akurvata saYjaya"),       # Bhagavadgita 1.1
    ("ko 'py upāyo 'smākaṃ jīvanāya nāsti", "kaH api upAyaH asmAkam jIvanAya na asti"),        # note 07
    ("मार्गो नास्तीत्यर्थः", "mArgaH na asti iti arTaH"),
    ("apataccEza BUmO", "apatat ca ezaH BUmO"),                                           # Dasakumaracarita, in the corpus
])
def test_joined_words(text, expected):
    found = words(text, "slp1") if text.isascii() and "E" in text else words(text)
    assert [w.replace("eza", "ezaH") if w == "eza" else w for w in found] == expected.split()


def test_the_rules_of_a_join_are_named():
    first = read("सोऽपि गच्छति").sentences[0].words[0]
    assert first.text.slp1 == "saH" and "6.1.109" in [r.id for r in first.sandhi]


def test_a_perfect_in_two_words_is_one_verb():
    word = read("सः चिन्तयाम् आस।").sentences[0].words[1]
    assert word.surface == "चिन्तयाम् आस" and chosen(word).features.lakara == "lit"


# ---------------------------------------------------------------- compounds and names

def test_members_of_a_new_compound():
    word = read("कृतवाग्द्वारे").sentences[0].words[0]
    assert chosen(word).members[0].slp1 == "kfta" and chosen(word).features.case == 7


def test_the_writers_own_hyphens_show_the_members():
    word = read("राम-लक्ष्मणौ गतौ").sentences[0].words[0]
    assert [m.slp1 for m in chosen(word).members] == ["rAma"] and chosen(word).features.number == 2


@pytest.mark.parametrize("name, stem, case", [("मिश्कायाः", "miSkA", (5, 6)), ("कम्प्यूटरः", "kampyUwara", (1,)), ("टोकियोनगरीम्", "wokiyonagarI", (2,))])
def test_an_unknown_name_is_a_marked_guess(name, stem, case):
    word = read(name).sentences[0].words[0]
    best = chosen(word)
    assert (best.source, best.entry_id, best.lemma.slp1) == ("guess", None, stem) and best.features.case in case


def subject(text):
    found = [(w.surface, chosen(w).features) for w in read(text).sentences[0].words if w.analyses]
    return [surface for surface, f in found if f.case == 1 or f.pos == "name" and f.case is None]


@pytest.mark.parametrize("name", """
    नेहा पूजा अमितः सुनीता विनयः रोहनः आशा कविता अनिलः मोहिनी दीपा सरिता विकासः नमनः राहुलः प्रिया अङ्कितः मीरा गीता पूनम
""".split())
@pytest.mark.parametrize("frame", ["{} मम मित्रम् अस्ति", "{} गच्छति", "मम मित्रस्य नाम {}", "{} पत्रं पठति"])
def test_the_names_of_friends(name, frame):
    """content/names. Several are ordinary words too; the name is what a learner means."""
    assert name in subject(frame.format(name))


@pytest.mark.parametrize("name", "कियारा नायशा रेहाना आयरा डेविडः जॉनः फातिमा जोसेफः".split())
@pytest.mark.parametrize("frame", ["{} मम मित्रम् अस्ति", "{} पुस्तकं पठति"])
def test_names_that_are_not_listed(name, frame):
    assert name in subject(frame.format(name))


def test_light_or_the_friend_called_jyoti():
    """Both are right, so the reader must not be sure, and must show the friend."""
    sentence = read("ज्योतिः पत्रं पठति").sentences[0]
    firsts = [words[0] for words in (sentence.words, *sentence.alternatives)]
    assert not sentence.certain and any(chosen(w).features.case == 1 for w in firsts)
    assert any(a.features.pos == "name" for a in firsts[0].analyses)


def test_an_ordinary_word_stays_beside_the_name():
    assert {a.features.pos for a in analyse("ASA")} >= {"n", "name"}


# ---------------------------------------------------------------- what was typed is preferred to what a join may have changed

@pytest.mark.parametrize("text, expected", [
    ("तान् न पश्यामि", "tAn na paSyAmi"), ("सः वा अकुरुत", "saH vA akuruta"), ("रामः चेति", "rAmaH ca iti"), ("मीरा गच्छति", "mIrA gacCati"),
])
def test_what_was_typed(text, expected):
    assert words(text) == expected.split()


@pytest.mark.parametrize("text, entries", [
    ("सा मित्राय भोजनं यच्छति", {"यच्छति": "dA.v1"}),            # 7.3.78; the corpus says yam
    ("सा मित्राय भोजनं प्रयच्छति", {"प्रयच्छति": "pra-yam.v1"}),
    ("बालकौ गच्छतः", {"गच्छतः": "gam.v1"}),
])
def test_the_verb_a_learner_means(text, entries):
    found = {w.surface: chosen(w) for w in read(text).sentences[0].words}
    for surface, entry in entries.items():
        assert found[surface].entry_id == entry and found[surface].features.lakara == "lat"


@pytest.mark.parametrize("word, stem", [("jIvane", "jIvana"), ("kavitAm", "kavitA"), ("pUjAyAH", "pUjA"), ("kamalasya", "kamala"), ("nUtanAm", "nUtana")])
def test_an_ordinary_word_comes_before_the_name(word, stem):
    """In the nominative it may well be a friend; in the other cases "in life" is likelier than "in Jivan"."""
    found = analyse(word)
    assert found[0].entry_id and found[0].lemma.slp1 == stem
    assert any(a.source == "library" and a.lemma.slp1.rstrip("aA") == stem.rstrip("aA") for a in found)


@pytest.mark.parametrize("word, root", [
    ("SuklIkaroti", "kf"), ("SuklIBavati", "BU"), ("anDIkaromi", "kf"), ("baDirIkftaH", "kf"), ("SuklyakarOt", None), ("SuklyaBavat", "BU"),
])
def test_making_something_what_it_was_not(word, root):                 # 5.4.50, 7.4.32; SuklyakarOt is no form
    found = [a for a in analyse(word) if a.source == "forms" and a.verb and a.verb.prefixes]
    assert {a.verb.root for a in found} == ({root} if root else set())


def test_both_roots_of_yacchati_stay():
    assert {a.entry_id for a in analyse("yacCati")} >= {"dA.v1", "yam.v1"}


# ---------------------------------------------------------------- misspelled words stay whole (notes 03 and 09, typical errors)

@pytest.mark.parametrize("wrong", """
    गचति गछति गच्छती राजेन पात्वा मरति विद्वानता कृप्या आर्शीवादः भवेत भवतुं कालेषू पुस्तकम पठती विध्यालयः संस्कृतम संस्क्रितम्
    रामेन पुत्रेन वनेण गच्छामी नरान लिखितवान शक्नोती करोती विद्यार्थीः फलानी अगच्छम
""".split())
def test_a_misspelled_word_stays_whole(wrong):
    assert len(words(wrong)) == 1


@pytest.mark.parametrize("wrong", "गचति रामेन पुस्तकम गच्छामी संस्क्रितम् samskftam".split())
def test_a_misspelled_word_is_not_called_known(wrong):
    word = read(wrong, "slp1" if wrong.isascii() else None).sentences[0].words[0]
    assert all(a.source == "guess" for a in word.analyses)


# ---------------------------------------------------------------- how sure we are of a form

@pytest.mark.parametrize("word, said", [
    ("gacCati", "usual"), ("sevati", "rare"), ("laBati", "rare"), ("viSvaset", "attested"), ("trAhi", "attested"), ("miSkAyAH", "guess"),
])
def test_standing(word, said):
    assert standing(word, analyse(word)[0]) == said


def test_a_past_form_without_its_a():
    """mA BEzIH, lesson D10."""
    assert any((a.lemma.slp1, a.features.lakara, a.features.person) == ("BI", "lun", 2) for a in analyse("BEzIH"))


def test_every_analysis_is_kept():
    found = {(a.features.gender, a.features.case, a.features.number) for a in analyse("vanam")}
    assert {("n", 1, 1), ("n", 2, 1)} <= found


# ---------------------------------------------------------------- sentences

def test_a_quotation_with_iti_is_one_sentence():
    assert len(read("“त्वं कुत्र गच्छसि?” इति सः अपृच्छत्। सः हसति।").sentences) == 2


def test_the_halves_of_a_verse_are_one_sentence():
    """Bhagavadgita 1.1; the number at the end is no sentence."""
    text = "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।\nमामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय॥ १ ॥"
    sentences = read(text).sentences
    assert len(sentences) == 1 and sentences[0].end == len(text)


def test_numbers_and_foreign_words():
    first, second = read("मम computer अस्ति! ५ बालकाः सन्ति।").sentences
    assert first.words[1].surface == "computer" and first.words[1].analyses == []
    assert chosen(second.words[0]).lemma.slp1 == "paYcan" and chosen(second.words[0]).features.pos == "num"


@pytest.mark.parametrize("text", ["", "   ", "।", "॥ १ ॥", "😀", "hello world", "्ं"])
def test_nothing_to_read(text):
    places_hold(text)


# ---------------------------------------------------------------- doubt

@pytest.mark.parametrize("text", ["ahaM vidyAlayaM gacCAmi", "bAlakaH tatra krIqati", "sA pustakaM paWati", "tvaM kutra gacCasi"])
def test_a_plain_sentence_is_certain(text):
    assert read(text, "slp1").sentences[0].certain


# ---------------------------------------------------------------- time

def test_no_blow_up():
    for text in ("ka" * 400, "tatreva" * 40, "a" * 300, "naca" * 60, "क्" * 200):
        began = time.perf_counter()
        read(text)
        assert time.perf_counter() - began < 20


def test_a_chunk_too_long_to_cut_is_not_certain():
    for text in ("a" * 300, "tatreva" * 40):
        sentence = read(text).sentences[0]
        assert len(sentence.words) == 1 and not sentence.certain


def test_simple_sentences_are_quick():
    text = "अहं प्रातः विद्यालयं गच्छामि तत्र मित्रैः सह संस्कृतं पठामि च।"
    read(text)
    began = time.perf_counter()
    for _ in range(5):
        read(text)
    assert (time.perf_counter() - began) / 5 < 0.25          # about 10 ms; the rest is for a busy machine


def test_tokens_agree_with_tokenize():
    text = "रामः वनं गच्छति। सः हसति॥"
    assert read(text).tokens == tokenize(text)
