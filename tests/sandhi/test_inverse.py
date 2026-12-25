"""`splits` undoes `join`: for every pair, every permitted result, every context. And nothing it returns is made up."""

from itertools import product

import pytest

from sanstok.sandhi import join, splits
from sanstok.sandhi.joining import prepare
from sanstok.sandhi.shapes import NONE

FIRST = """rAma sItA kavi nadI guru vaDU pitf vane vizRo tasmE gO rAmaH bAlAH kaviH guruH vAyoH punaH pitaH saH ezaH BoH aham tat vAk samrAw
kakup kurvan vidvAn prAN sugaR ahaH svaH rAjan yogin manas a u A mA go catuH aho amI ahar vAc diS iva an tvam kva iha mahat zaz hari SUrpa akza
su ayas namas aDas sam zaw kimu pum bfhat DanuH yaSaH Amra dUrvA kzIra yuDi agni mAtf Saka dviH na iti kAn nFn praSAn""".split()
SECOND = """atra Agacchati iti ISvaraH uvAca UrDvam fziH eva EkyaM ozWaH OzaDam karoti KAdati gacCati Gawah ca Catram jayati JaraH wIkA qamaru tatra
Tut dAnam Danam namati paWati Palam balam BaraRam mama yAti ramate liKati vadati SfRoti Slokena Scyotati zaw sarvam skandaH stOti spfSati hasati
hrasvaH hnute hyaH puruzaH kAraH kfta kAmena rUpam fRam nagaram om pati kzamA tsaruH sTAnam vanam pAnam ahna akzi indra UhinI fta stoma svasf sena
anDu daSa kAn Pena navati kAlena yogena vApena hanO""".split()
PREFIX = """pra parA apa sam anu ava niH duH vi A ni aDi api ati su ut aBi prati pari upa antaH namaH puraH tiraH AviH prAduH aBini vyA samA praRi
upasam samupa""".split()
VERB = """eti eDate ezate Uhati UQaH fcCati namati nayati namanam nindati nftyati nipatati nikaroti hinoti mInAti yAnam mAnam Bavanam gamanam anIyam
vapAni aniti hanti hanyate hananam sIdati asIdat siYcati asiYcat stOti astOt stutiH tizWati sTAnam sTitaH tasTO sevate sevanam sahate asahata sannaH
syandate stabDaH karoti kftam kriyate kurvanti akarot rAjan ayate Capati carati gacCati ihi Agamat Asti fzi hasati jayati liKati Bavati vahati
lapati ohate iyam rakzati ramaRam sama supta vanam UQa eza""".split()
STEM = """vAc yuj yaj sfj dfS diS viS praC dviz cakz buD boD doh duh lih ruh roh nah vah dah druh guh goh daD laB runD ruD manas havis cakzus rAjan
brahman pur gir div BU BrU SrI nadI kavi guru pitf deva latA go nO Bo nE paca pac cinu Saknu gam han Bid yuYj baD banD marut vidvas ahan Iq iz
pumans jagam tyaj vas As SAs majj Brajj vfSc yaSas catur puzp kur""".split()
ENDING = """a A am as aH i I e E o O os Am ena Ani ati anti Bis BiH ByAm Byas su sya syati si se sva Dve Di Dvam ta tas ti te tum tva TaH ya yati yA
mi mas ma vas na nA ni ra la sta Iya ika aka ana mAna anIya""".split()

GRIDS = {"sentence": (FIRST, SECOND), "compound": (FIRST, SECOND), "prefix": (PREFIX + FIRST[:20], VERB + SECOND[:30]), "inside": (STEM, ENDING)}
FLAGS = [NONE, *(frozenset({f}) for f in ("r_final", "dual", "particle"))]


def cases(context):
    for a, b in product(*GRIDS[context]):
        if context == "inside":
            yield a, a, b, NONE, NONE
            continue
        seen = set()
        for flags in FLAGS:
            first, kept = prepare(a, flags)
            for b_flags in (NONE, frozenset({"has_A"})) if b[0] in "eoa" and not flags else (NONE,):
                if (kept, b_flags) not in seen:
                    seen.add((kept, b_flags))
                    yield a, first, b, flags, b_flags


@pytest.mark.parametrize("context", GRIDS)
def test_every_join_comes_apart(context):
    count, lost = 0, []
    for a, first, b, flags, b_flags in cases(context):
        known = flags if context == "inside" else prepare(a, flags)[1]
        for j in join(a, b, a_flags=flags, b_flags=b_flags, context=context):
            count += 1
            if not any(s.left == first and s.right == b and s.flags <= known and s.right_flags <= b_flags for s in splits(j.text, j.at, context)):
                lost.append((a, b, set(flags), j))
    assert not lost, (len(lost), count, lost[:10])
    assert count > 4000


CHUNKS = """kaScitkAntAvirahaguruRA rAmogacCati te'pi ityAha tacCrutvA tAMSca punarapi sEzadASaraTI vAgGari tadDi zaRRavati harikAmeRa nizIdati praRipatati
BAskaraH namaskftya saMskftam uttizWata aharahaH ahorAtram gavAgram taswIkate upEti prejate vfkzacCAyA BavAMstatra tallInaH sannacyutaH""".split()


@pytest.mark.parametrize("context", GRIDS)
def test_nothing_is_made_up(context):
    """Joining what `splits` returns gives the text back, apart from spaces."""
    for chunk in CHUNKS:
        for i in range(len(chunk) + 1):
            for s in splits(chunk, i, context):
                again = {j.text.replace(" ", "") for j in join(s.left, s.right, a_flags=s.flags, b_flags=s.right_flags, context=context)}
                assert chunk in again, (chunk, i, s, again)


@pytest.mark.parametrize(("chunk", "left", "right"), [
    ("ity Aha", "iti", "Aha"), ("rAmaS ca", "rAmaH", "ca"), ("te 'pi", "te", "api"), ("tac CrutvA", "tat", "SrutvA"), ("tad Di", "tat", "hi"),
    ("rAmogacCati", "rAmaH", "gacCati"), ("pratyaNN AtmA", "pratyaN", "AtmA"), ("so 'ham", "saH", "aham"), ("tAMs tu", "tAn", "tu"),
])
def test_other_spacing_is_read(chunk, left, right):
    """Notes 01 section 5: printers space the same join differently."""
    found = [s for i in range(len(chunk) + 1) for s in splits(chunk, i) if (s.left, s.right) == (left, right)]
    assert found and not found[0].usual_spacing


def test_fusion_has_every_source():
    """Notes 02 section 10: a fused A has four sources, and C after c comes from t + S or from a vowel + C."""
    pairs = {(s.left[-1], s.right[0]) for s in splits("vidyAlaya", 4, "compound")}
    assert {("a", "a"), ("a", "A"), ("A", "a"), ("A", "A")} <= pairs
    found = {(s.left, s.right) for i in (2, 3) for s in splits("tacCaste", i, "sentence")}
    assert {("tat", "Saste"), ("ta", "Caste")} <= found


def test_contexts_are_told_apart():
    by_words = {(s.left, s.right): s.contexts for s in splits("rAjapuruza", 4)}
    assert "compound" in by_words["rAjan", "puruza"]
    assert "sentence" not in by_words["rAjan", "puruza"]
    assert all("prefix" not in s.contexts for s in splits("rAmeRa", 3))
