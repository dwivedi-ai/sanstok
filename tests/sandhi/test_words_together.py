import pytest

from sanstok.sandhi import compound, link

# Notes 05 section 7 (tables C, E, G, H, I) and notes 02 section 7.
@pytest.mark.parametrize(("members", "kind", "stem"), [
    ("rAjan puruza", None, "rAjapuruza"), ("sat cit Ananda", None, "saccidAnanda"), ("manas raTa", None, "manoraTa"), ("tapas vana", None, "tapovana"),
    ("a aSva", "tatpurusha", "anaSva"), ("mahat rAjan", "karmadharaya", "mahArAja"), ("mahat putra", "tatpurusha", "mahatputra"),
    ("rAjan saKi", "tatpurusha", "rAjasaKa"), ("parama ahan", "karmadharaya", "paramAha"), ("sarva ahan", "tatpurusha", "sarvAhRa"),
    ("pUrva ahan", "tatpurusha", "pUrvAhRa"), ("ahan rAtri", "tatpurusha", "ahorAtra"), ("sarva rAtri", "tatpurusha", "sarvarAtra"),
    ("parama go", "karmadharaya", "paramagava"), ("jala paTin", "tatpurusha", "jalapaTa"), ("a rAjan", "tatpurusha", "arAjan"),
    ("su rAjan", "tatpurusha", "surAjan"), ("viSAla akzi", "bahuvrihi", "viSAlAkza"), ("su meDA", "bahuvrihi", "sumeDas"),
    ("dus meDA", "bahuvrihi", "durmeDas"), ("priya Darma", "bahuvrihi", "priyaDarman"), ("su ganDa", "bahuvrihi", "suganDi"),
    ("su hfdaya", "bahuvrihi", "suhfd"), ("mAtf pitf", "dvandva", "mAtApitf"),
    # stems whose vowel is long before a pause (8.2.76), div (6.1.131), names with R (8.4.3), agnIzoma (6.3.27, 8.3.82)
    ("ASis vAda", None, "ASIrvAda"), ("gir vARa", None, "gIrvARa"), ("pur jana", None, "pUrjana"), ("Dur vaha", None, "DUrvaha"),
    ("div loka", None, "dyuloka"), ("rAma ayana", None, "rAmAyaRa"), ("nAra ayana", None, "nArAyaRa"),
    ("uttara ayana", None, "uttarAyaRa"), ("dakziRa ayana", None, "dakziRAyana"), ("para ayana", None, "parAyaRa"), ("agni soma", "dvandva", "agnIzoma"),
])
def test_compound(members, kind, stem):
    assert compound(members.split(), kind)[0].text == stem


def test_compound_edges():
    assert compound([]) == []
    assert compound(["rAma"])[0].text == "rAma"
    assert {c.text for c in compound(["bimba", "ozWa"])} == {"bimbozWa", "bimbOzWa"}


SENTENCE = "saH rAmaH vanam gacCati . tatra ca ekaH vyAGraH asti , iti janAH AhuH . kaH api na asti".split()


@pytest.mark.parametrize(("style", "text"), [
    # words apart, m to M, and the fused everyday forms: notes 09 section 1, CSU guide p. 53
    ("simple", "saH rAmaH vanaM gacCati . tatra ca ekaH vyAGraH asti, iti janAH AhuH . ko'pi nAsti"),
    # visarga rules as well: the light mode of notes 02 section 8
    ("lasting", "sa rAmo vanaM gacCati . tatra ca eko vyAGro'sti, iti janA AhuH . ko'pi nAsti"),
    ("traditional", "sa rAmo vanaM gacCati . tatra cEko vyAGro'sti, iti janA AhuH . ko'pi nAsti"),
])
def test_styles(style, text):
    assert link(SENTENCE, None, style).text == text


# Notes 02 section 9, "Several boundaries in a row".
def test_one_vowel_word_joins_its_verb_first():
    assert link("indra A ihi".split(), None, "traditional").text == "indrehi"
    assert link("Siva A ihi".split(), None, "traditional").text == "Sivehi"


def test_junctions_do_not_feed_each_other():
    assert link("te AgatAH".split(), None, "traditional").text == "ta AgatAH"
    assert link("tasmE uddhara".split(), None, "traditional").text == "tasmA uddhara"


def test_flags():
    assert link(["harI", "etO"], [{"dual"}, None], "traditional").text == "harI etO"
    assert link(["rAma", "atra", "Agaccha"], [{"vocative"}, None, None], "traditional").text == "rAma atrAgaccha"
    assert link(["asti", "iti"], [{"pause"}, None], "traditional").text == "asti iti"
    with pytest.raises(ValueError):
        link(["a", "b"], [None])


def test_joints_and_spans_point_into_the_text():
    words = "vidyA AlayaH ca iti Aha".split()
    r = link(words, None, "traditional")
    assert r.text == "vidyAlayaScetyAha"
    assert [r.text[a:b] for a, b in r.spans] == ["vidyA", "AlayaS", "ce", "ety", "Aha"]
    assert [r.text[j.start : j.end] for j in r.joints] == ["A", "S", "e", "y"]
    assert r.joints[0].rules == ("6.1.101",) and all(j.merged for j in r.joints)
    assert link([], None).text == ""
