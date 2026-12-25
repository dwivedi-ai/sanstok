"""Subject and verb seen together: two subjects joined by ca, predicates in the dual and plural, and forms such as gacCataH or
vadanti that can be a finite verb or a participle. Two make a dual, more a plural (1.4.21, 1.4.22), the verb follows its subject
(1.4.105, 1.4.107, 1.4.108), and a predicate agrees with it. The sentences were written for this test. After each stands what the
words that matter are: case and number of a noun, or v with person and number of a finite verb.

Not covered: joined writing, and subjects joined without ca.
"""

from __future__ import annotations

import pytest

from sanstok.contracts import Analysis, Word
from sanstok.reader import read

pytestmark = pytest.mark.usefixtures("built")

SENTENCES = """
nehA rohanaH ca mama mitre staH. | nehA=11 rohanaH=11 mitre=12 staH=v32
jIvane suKaM duHKaM ca AgacCataH gacCataH ca. | jIvane=71 suKam=11 duHKam=11 AgacCataH=v32 gacCataH=v32
rAmaH sItA ca vanaM gacCataH. | rAmaH=11 sItA=11 vanam=21 gacCataH=v32
bAlakaH bAlikA ca paWataH. | bAlakaH=11 bAlikA=11 paWataH=v32
mAtA pitA ca gfhe vasataH. | mAtA=11 pitA=11 gfhe=71 vasataH=v32
rAmaH ca lakzmaRaH ca vane vasataH. | rAmaH=11 lakzmaRaH=11 vane=71 vasataH=v32
guruH SizyaH ca vadataH. | guruH=11 SizyaH=11 vadataH=v32
Palam puzpaM ca patataH. | Palam=11 puzpam=11 patataH=v32
mitraM BrAtA ca hasataH. | mitram=11 BrAtA=11 hasataH=v32
sUryaH candraH ca AkASe BavataH. | sUryaH=11 candraH=11 AkASe=71 BavataH=v32
nehA rAhulaH ca pustakaM liKataH. | nehA=11 rAhulaH=11 pustakam=21 liKataH=v32
bAlakO krIqataH. | bAlakO=12 krIqataH=v32
bAlike gItaM gAyataH. | bAlike=12 gItam=21 gAyataH=v32
tO jalaM pibataH. | tO=12 jalam=21 pibataH=v32
te Pale patataH. | Pale=12 patataH=v32
mama pitA mAtA ca vfdDO staH. | pitA=11 mAtA=11 vfdDO=12 staH=v32
rAmaH lakzmaRaH ca BrAtarO staH. | rAmaH=11 lakzmaRaH=11 BrAtarO=12 staH=v32
rAmaH lakzmaRaH ca vIrO AstAm. | vIrO=12 AstAm=v32
sItA gItA ca mama saKyO staH. | sItA=11 gItA=11 saKyO=12 staH=v32
sItA gItA ca Sikzike staH. | Sikzike=12 staH=v32
pustakaM leKanI ca atra staH. | pustakam=11 staH=v32
mama dve mitre staH. | dve=12 mitre=12 staH=v32
tasyAH netre sundare staH. | netre=12 sundare=12 staH=v32
ete Pale maDure staH. | ete=12 Pale=12 maDure=12 staH=v32
satyaM DarmaH ca mitre BavataH. | satyam=11 DarmaH=11 mitre=12 BavataH=v32
jYAnaM DanaM ca bale staH. | jYAnam=11 Danam=11 bale=12 staH=v32
rAmaH lakzmaRaH sItA ca vanaM gacCanti. | rAmaH=11 lakzmaRaH=11 sItA=11 vanam=21 gacCanti=v33
nehA rohanaH amitaH ca mama mitrARi santi. | nehA=11 rohanaH=11 amitaH=11 mitrARi=13 santi=v33
suKaM duHKaM BayaM ca jIvane Bavanti. | suKam=11 duHKam=11 Bayam=11 jIvane=71 Bavanti=v33
Palam puzpaM pattraM ca patanti. | Palam=11 puzpam=11 pattram=11 patanti=v33
mitrARi satyaM vadanti. | mitrARi=13 satyam=21 vadanti=v33
PalAni maDurARi santi. | PalAni=13 maDurARi=13 santi=v33
tAni pustakAni sundarARi Asan. | tAni=13 pustakAni=13 sundarARi=13 Asan=v33
te bAlakAH guRinaH santi. | te=13 bAlakAH=13 guRinaH=13 santi=v33
bAlakAH balinaH Bavanti. | bAlakAH=13 balinaH=13 Bavanti=v33
rAjAnaH balinaH Asan. | rAjAnaH=13 balinaH=13 Asan=v33
mitrARi paWanti liKanti ca. | mitrARi=13 paWanti=v33 liKanti=v33
mAtA BojanaM pacate. | mAtA=11 Bojanam=21 pacate=v31
bAlakaH mitraM Bavati. | bAlakaH=11 mitram=11 Bavati=v31
saH gfhaM yAti. | saH=11 gfham=21 yAti=v31
te gfhaM yAnti. | te=13 gfham=21 yAnti=v33
tO gfhaM yAtaH. | tO=12 gfham=21 yAtaH=v32
bAlakaH AgacCati. | bAlakaH=11 AgacCati=v31
saH dine dine gacCati. | saH=11 dine=71 gacCati=v31
janAH annaM BuYjate. | janAH=13 annam=21 BuYjate=v33
te karma kurvate. | te=13 karma=21 kurvate=v33
puzpARi vikasanti. | puzpARi=13 vikasanti=v33
pustakaM patati. | pustakam=11 patati=v31
kaviH guruH ca mitre staH. | kaviH=11 guruH=11 mitre=12 staH=v32
pUjA dIpA ca mama BaginyO staH. | pUjA=11 dIpA=11 BaginyO=12 staH=v32
amitaH vinayaH ca CAtrO AstAm. | amitaH=11 vinayaH=11 CAtrO=12 AstAm=v32
anilaH sunItA ca nagaraM gacCataH. | anilaH=11 sunItA=11 nagaram=21 gacCataH=v32
gajaH aSvaH ca jalaM pibataH. | gajaH=11 aSvaH=11 jalam=21 pibataH=v32
Danam yaSaH ca naSyataH. | Danam=11 yaSaH=11 naSyataH=v32
SIlaM vidyA ca narasya BUzaRe staH. | SIlam=11 vidyA=11 narasya=61 BUzaRe=12 staH=v32
dinaM rAtriH ca gacCataH. | dinam=11 rAtriH=11 gacCataH=v32
lABaH hAniH ca same BavataH. | lABaH=11 hAniH=11 BavataH=v32
mama dve pustake staH. | dve=12 pustake=12 staH=v32
gfhe dve mAle staH. | gfhe=71 dve=12 mAle=12 staH=v32
sUryaH candraH tArakAH ca AkASe santi. | sUryaH=11 candraH=11 tArakAH=13 AkASe=71 santi=v33
gajaH aSvaH siMhaH ca vane vasanti. | gajaH=11 aSvaH=11 siMhaH=11 vane=71 vasanti=v33
mAtA pitA putraH ca AgacCanti. | mAtA=11 pitA=11 putraH=11 AgacCanti=v33
pattrARi patanti. | pattrARi=13 patanti=v33
mitrARi hasanti. | mitrARi=13 hasanti=v33
puzpARi raktAni Bavanti. | puzpARi=13 raktAni=13 Bavanti=v33
vanAni SItalAni santi. | vanAni=13 SItalAni=13 santi=v33
ete janAH DaninaH santi. | ete=13 janAH=13 DaninaH=13 santi=v33
te mama BrAtaraH Asan. | te=13 BrAtaraH=13 Asan=v33
yuvAM mama mitre sTaH. | yuvAm=12 mitre=12 sTaH=v22
AvAM mitre svaH. | AvAm=12 mitre=12 svaH=v12
mama pitA dillInagare vasati. | pitA=11 vasati=v31
"""

# The other way round: a locative that is a place, an accusative pair, a participle.
OPPOSITE = """
rAmaH sItA ca gfhe staH. | rAmaH=11 sItA=11 gfhe=71 staH=v32
mama BrAtA BaginI ca nagare staH. | BrAtA=11 BaginI=11 nagare=71 staH=v32
sA suKaM duHKaM ca sahate. | sA=11 suKam=21 duHKam=21 sahate=v31
bAlakaH PalaM jalaM ca icCati. | bAlakaH=11 Palam=21 jalam=21 icCati=v31
bAlakO PalaM jalaM ca icCataH. | bAlakO=12 Palam=21 jalam=21 icCataH=v32
bAlakAH PalaM jalaM puzpaM ca icCanti. | bAlakAH=13 Palam=21 jalam=21 puzpam=21 icCanti=v33
aham mitraM guruM ca paSyAmi. | aham=11 mitram=21 gurum=21 paSyAmi=v11
vadataH guroH vacanaM SfRomi. | vadataH=61 guroH=61 vacanam=21 SfRomi=v11
gacCataH bAlakasya pustakaM patati. | gacCataH=61 bAlakasya=61 pustakam=11 patati=v31
BavataH nAma kim. | BavataH=61 nAma=11/i
BavataH putraH kutra gacCati. | BavataH=61 putraH=11 gacCati=v31
saH gacCantaM bAlakaM paSyati. | saH=11 gacCantam=21 bAlakam=21 paSyati=v31
rAme vanaM gacCati sItA roditi. | rAme=71 vanam=21 gacCati=71/v31 sItA=11 roditi=v31
rAmaH sItA ca vane staH. | rAmaH=11 sItA=11 vane=71 staH=v32
bAlakaH bAlikA ca vidyAlaye staH. | vidyAlaye=71 staH=v32
"""


# A dual or a locative: in the corpus a dual verb has such a word as its subject about as often as not.
OPEN = """
mitre atra krIqataH. | mitre=12 krIqataH=v32
"""


def says(a: Analysis) -> str:
    f = a.features
    return f"v{f.person}{f.number}" if f.lakara else f"{f.case}{f.number}" if f.case else "i"


def cases(block: str) -> list[tuple[str, str]]:
    return [tuple(line.split(" | ")) for line in block.strip().splitlines()]


def agree(words: list[Word], expected: str) -> bool:
    found: dict[str, set[str]] = {}
    for w in words:
        found.setdefault(w.text.slp1, set()).add(says(w.analyses[w.chosen]))
    wanted = (item.split("=") for item in expected.split())
    return all(found[word] <= set(what.split("/")) for word, what in wanted)


@pytest.mark.parametrize("text, expected", cases(SENTENCES) + cases(OPPOSITE))
def test_the_words_agree(text, expected):
    assert agree(read(text, "slp1").sentences[0].words, expected)


@pytest.mark.parametrize("text, expected", cases(OPEN))
def test_both_readings_are_offered(text, expected):
    sentence = read(text, "slp1").sentences[0]
    assert not sentence.certain
    assert any(agree(words, expected) for words in (sentence.words, *sentence.alternatives))
