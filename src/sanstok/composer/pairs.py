"""Everyday words that go together: all that `advise` may offer. Chosen by hand for sanstok, because a beginner copies what is offered.

A word that is not in these lists gets no suggestion of that kind; a thin list is better than a strange sentence. The
corpus was asked first: most adjectives here stand beside their noun in it (ramyam vanam, tIkzRaH bARaH, dakziRaH
hastaH). It cannot choose alone: its neighbours come from old texts, many on medicine, and beside KAd "eat" it finds
teeth before fruit. At run time it only decides the order inside a list.
"""

from __future__ import annotations

from .wording import bi


def _nouns(line: str) -> tuple[str, ...]:
    return tuple(f"{word}.n" for word in line.split())


def _littles(line: str) -> tuple[str, ...]:
    return tuple(f"{word}.ind" for word in line.split())


def _table(rows: str, ending: str = "n") -> dict[str, tuple[str, ...]]:
    """Rows "word word: word word" to {id: ids}. Verbs are written with their class: gam.v1."""
    found: dict[str, tuple[str, ...]] = {}
    for row in rows.strip().splitlines():
        left, right = row.split(":")
        for word in left.split():
            found[word if ".v" in word else f"{word}.n"] = tuple(w if ".v" in w else f"{w}.{ending}" for w in right.split())
    return found


# ------------------------------------------------------------------ what, whom, where to

OBJECTS = _table("""
KAd.v1: Pala Amra modaka odana
Buj.v7: Bojana anna odana
Bakz.v10: Pala anna modaka
pA.v1: jala dugDa
pac.v1: odana Bojana SAka
paW.v1: pustaka pAWa Sloka patra
aDi-i.v2: vyAkaraRa SAstra
Sikz.v1: saMskfta nftya
liK.v6: patra vAkya Sloka kaTA
rac.v10: Sloka kaTA citra
dfS.v1: candra vfkza nadI citra
Sru.v1: kaTA gIta vacana
vad.v1: satya saMskfta
BAz.v1: satya saMskfta
kaT.v10: kaTA
kf.v8: kArya pariSrama
dA.v3: pustaka Pala Dana jala
nI.v1: jala pustaka Pala
A-nI.v1: jala pustaka Pala
krI.v9: pustaka Pala vastra
smf.v1: mAtf guru deva
iz.v6: jala Pala suKa jYAna
jYA.v9: satya mArga uttara
cint.v10: upAya
tyaj.v1: kroDa Baya gfha
laB.v1: jYAna Dana suKa
rakz.v1: deSa Darma putra
pUj.v10: deva guru
nam.v1: guru deva mAtf
pra-nam.v1: guru deva
sev.v1: guru pitf
gE.v1: gIta Sloka
spfS.v6: jala puzpa
sic.v6: vfkza latA
tF.v1: nadI samudra
A-ruh.v1: vfkza parvata raTa
ava-lok.v10 Ikz.v1: candra citra nadI
dfS.v1.2: citra mArga
GrA.v1: puzpa ganDa
grah.v9: pustaka Pala puzpa
sTA.v1.2: pustaka Gawa
api-DA.v3 ud-Gaw.v10: dvAra
pra-kzal.v10: hasta muKa vastra
pari-DA.v3: vastra
vi-krI.v9: Pala vastra puzpa
kzip.v6: kanduka
vah.v1: BAra jala
A-raB.v1 sam-Ap.v5.2: kArya
pra-Ap.v5 aDi-gam.v1: jYAna suKa Dana
anu-BU.v1: suKa duHKa Ananda
sah.v1: duHKa
pra-iz.v4.2: patra
prati-Ikz.v1: mitra guru
anu-gam.v1 anu-sf.v1: guru pitf
A-hve.v1: bAlaka putra
vand.v1: guru deva
DyE.v1: deva
ji.v1: Satru
cur.v10: Dana
varR.v10: vana nagara
""")
GOALS = _table("""
gam.v1: gfha vana grAma vidyAlaya
yA.v2: vana nagara gfha
pra-viS.v6: gfha vana nagara
nI.v1: gfha grAma nagara
""")
TWO_OBJECTS = {                                              # these take a person and a thing, both in the second case (1.4.51)
    "pracC.v6": (_nouns("guru pitf"), _nouns("praSna mArga")),
    "yAc.v1": (_nouns("nfpa pitf"), _nouns("Dana jala")),
    "brU.v2": (_nouns("guru bAlaka"), _nouns("satya vacana")),
    "vac.v2": (_nouns("guru bAlaka"), _nouns("satya vacana")),
    "SAs.v2": (_nouns("Sizya putra"), _nouns("Darma")),
}
RECEIVERS = _nouns("mitra mAtf")
TAKE_A_RECEIVER = frozenset({"dA.v3", "kaT.v10", "liK.v6", "ruc.v1", "pra-iz.v4.2"})

# ------------------------------------------------------------------ where, with what, how, when

PLACES = _table("""
vas.v1 ni-vas.v1 prati-vas.v1: grAma nagara gfha vana
krIq.v1: udyAna gfha
sTA.v1: gfha dvAra
svap.v2: SayyA gfha
SI.v2: SayyA BUmi
upa-viS.v6: Asana BUmi
pat.v1: BUmi jala
cal.v1: mArga
DAv.v1: mArga udyAna
car.v1 Bram.v1: vana udyAna
KAd.v1 Buj.v7: gfha
pac.v1: pAkaSAlA gfha
paW.v1: vidyAlaya gfha
liK.v6: patra
gE.v1: mandira gfha
nft.v4: saBA
sic.v6: udyAna
pUj.v10: mandira gfha
snA.v2: nadI
""")
SURFACES = frozenset(_nouns("patra pattra pustikA Palaka SilA BUmi Asana SayyA raTa aSva gaja vfkza BUtala"))   # one sits or writes on these
HERE = {"gam.v1": _littles("tatra"), "yA.v2": _littles("tatra"), "nI.v1": _littles("tatra"), "A-gam.v1": _littles("atra"), "A-nI.v1": _littles("atra")}
ANYWHERE = _littles("atra tatra")
MEANS = _table("""
liK.v6: leKanI
gam.v1 A-gam.v1: yAna
KAd.v1: hasta
krIq.v1: kanduka
sic.v6: jala
spfS.v6: hasta
""")
HOW = {
    **dict.fromkeys(("gam.v1", "yA.v2", "cal.v1"), _littles("SIGram SanEs")),
    **dict.fromkeys(("A-gam.v1", "DAv.v1", "pac.v1", "A-nI.v1", "prati-A-gam.v1", "nis-gam.v1"), _littles("SIGram")),
    **dict.fromkeys(("KAd.v1", "Buj.v7", "pA.v1", "pra-viS.v6"), _littles("SanEs")),
    **dict.fromkeys(("gE.v1", "has.v1", "rud.v2"), _littles("uccEs")),
    **dict.fromkeys(("liK.v6", "Sru.v1", "jYA.v9", "kf.v8"), _littles("samyak")),
    "vad.v1": _littles("SanEs uccEs"), "paW.v1": _littles("samyak uccEs"),
}
DAILY = frozenset("""gam.v1 A-gam.v1 yA.v2 paW.v1 liK.v6 KAd.v1 Buj.v7 pA.v1 pac.v1 krIq.v1 gE.v1 nft.v4 kf.v8 Sru.v1 pUj.v10 nam.v1
    pra-nam.v1 snA.v2 DAv.v1 cal.v1 sic.v6 ud-sTA.v1 smf.v1 Sikz.v1 aDi-i.v2 dfS.v1 vah.v1 Bram.v1 upa-viS.v6 pracC.v6 dA.v3 A-nI.v1
    nI.v1 kaT.v10 svap.v2""".split())                        # can be done every day
ALWAYS = frozenset("vad.v1 brU.v2 vac.v2 smf.v1 has.v1 rakz.v1 sev.v1 nam.v1 rud.v2".split())
LASTING = frozenset("vas.v1 ni-vas.v1 prati-vas.v1 iz.v6 sTA.v1 svap.v2".split())   # "now", not "every day"
PASSING = frozenset(f"{word}.adj" for word in "SrAnta rugRa prasanna svasTa krudDa duHKita duHKin hfzwa suKin BIta ekAkin".split())   # true today, not always
TODAY = {"past": "hyas.ind", "lrt": "Svas.ind"}              # any other time: adya

# ------------------------------------------------------------------ who, and what they do

DOERS = _nouns("bAlaka bAlikA guru nara")
DOERS_OF = _table("""
vi-kas.v1: puzpa kamala
jval.v1: agni dIpa
dah.v1: agni
ud-i.v2: sUrya candra
pra-kAS.v1: sUrya dIpa
vA.v2: vAyu
vfz.v1: meGa
pat.v1: Pala patra bAlaka
ruc.v1 svad.v1: modaka Pala
ud-qI.v4: Kaga
vfD.v1: vfkza bAlaka
""")
NO_ONE_DOES = frozenset("Suz.v4 vid.v4 vft.v1 ud-pad.v4 sam-BU.v1 pra-BU.v1 pra-vft.v1 pra-sf.v1 naS.v4 sam-Ap.v5 jan.v4 Sam.v4".split())   # said of things
DOES = _table("""
nadI: vah.v1
sUrya candra: ud-i.v2
agni dIpa: jval.v1
vAyu: vA.v2
meGa: vfz.v1
Pala patra jala: pat.v1
puzpa kamala: vi-kas.v1
raTa: cal.v1
Kaga pakzin kAka Suka haMsa: ud-qI.v4
matsya sarpa: cal.v1
mayUra: nft.v4
aSva mfga: DAv.v1 cal.v1
SiSu: rud.v2 svap.v2 has.v1
kavi leKaka: liK.v6 paW.v1
""")
PERSONS_DO = ("gam.v1", "vad.v1", "paW.v1", "has.v1")
ANIMALS_DO = ("gam.v1", "KAd.v1", "svap.v2")
DONE_TO_BEINGS = ("dfS.v1",)
DONE_TO_THINGS = ("dfS.v1", "iz.v6", "A-nI.v1")
SEEN = frozenset({"nature", "places", "home", "travel"})     # topics of what one can see
IN_THE_HAND = frozenset({"food", "dress", "play"})           # and of what one can see, want and bring
BY_CASE = {4: ("dA.v3", "kaT.v10"), 5: ("A-gam.v1",), 7: ("vas.v1", "krIq.v1", "svap.v2", "upa-viS.v6", "paW.v1")}   # when only such a word is there

FOOD_OF = _table("""
siMha vyAGra vfka: mAMsa
go Denu aSva mfga gaja hastin aja SaSaka gardaBa vfzaBa: tfRa
vAnara Suka Kaga pakzin: Pala
mUzaka: anna
""")
HOME_OF = _table("""
siMha vyAGra vfka mfga gaja hastin SaSaka SfgAla sarpa mayUra: vana
vAnara Suka Kaga pakzin kAka kokila: vfkza
matsya maRqUka: jala
""")

# ------------------------------------------------------------------ what kind of

ADJECTIVES = _table("""
Pala: maDura rakta uttama
Amra: maDura pIta
jala udaka vAri: SItala uzRa nirmala
dugDa kzIra: uzRa maDura
odana Bojana anna: uzRa uttama
modaka maDu: maDura
SAka: harita nava
daDi: maDura amla
Gfta tEla: uzRa
taRqula: Sveta
vastra: nava Sveta rakta
BUzaRa alaNkAra: sundara
mAlA: sundara
pustaka granTa: nava uttama
patra: dIrGa sundara
kaTA: adButa dIrGa
gIta: maDura sundara
Sloka kAvya kavitA: uttama sundara
vAkya: dIrGa spazwa
pAWa praSna: praTama
uttara: ucita spazwa
BAzA: maDura prAcIna
vacana: maDura hita
vAc vARI svara Dvani saNgIta: maDura
Sabda: maDura
upadeSa: uttama hita
sandeSa vArtA: SuBa
nAman: sundara
citra: sundara adButa
nftya: sundara
jYAna vidyA: uttama
gfha: sundara viSAla nava
Bavana prAsAda: viSAla sundara
mandira devAlaya: sundara prAcIna
vidyAlaya pAWaSAlA pustakAlaya: viSAla nava
grAma ASrama udyAna tIra: sundara ramya
nagara nagarI: sundara viSAla
deSa: sundara viSAla
vana araRya: ramya mahat
nadI: sundara viSAla
parvata giri: ucca mahat
samudra sAgara: gaBIra mahat
kUpa: gaBIra
vfkza taru: ucca mahat
SAKA: dIrGa harita
latA: sundara
puzpa kusuma: sundara rakta Sveta
kamala padma: sundara rakta
tfRa: harita
kzetra: harita viSAla
mArga paTin: dIrGa
candra: sundara
AkASa gagana: nIla nirmala
meGa: kfzRa
vAyu pavana: SItala
vfzwi: mahat
hima: SItala Sveta
SilA: mahat
raTa: nava uttama
nOkA yAna lokayAna: nava
Gawa pAtra: nava pUrRa
Asana: uttama
SayyA: komala
leKanI: nava nIla
leKa: uttama dIrGa
kanduka: nava rakta
krIqanaka: nava sundara
ratna: uttama sundara
suvarRa: SudDa
bARa kaRwaka viza: tIkzRa
daRqa: dIrGa
hasta kara pARi pAda bAhu karRa: dakziRa
netra nayana: sundara dakziRa
muKa vadana: sundara
keSa: kfzRa dIrGa
danta: Sveta
SarIra deha: svasTa durbala
OzaDa: hita
manas citta: SudDa sTira
hfdaya: SudDa
budDi: sTira
Dana: bahu
suKa duHKa Baya Soka kroDa harza bala cintA yaSas kIrti: mahat
kArya karman pariSrama Srama prayatna yatna utsava lABa yudDa senA anDakAra rAjya: mahat
Ananda prIti Darma: parama
Ayus jIvana: dIrGa
mitra: priya parama
saKi saKI suhfd atiTi putra putrI duhitf: priya
mAtf pitf jananI janaka BrAtf BaginI svasf agraja anuja patnI pati BAryA mAtula pOtra pOtrI: priya
pitAmaha pitAmahI mAtAmaha mAtAmahI: vfdDa priya
guru AcArya aDyApaka Sikzaka paRqita: vidvas vfdDa
CAtra Sizya vidyArTin: budDimat catura
bAlaka bAla kumAra bAlikA bAlA kanyA kumArI: catura sundara
SiSu: sundara
yuvan vIra sEnika: balavat nirBaya
yuvati: sundara
nara puruza manuzya mAnava: budDimat daridra
nArI strI mahilA: vfdDa budDimat
rAjan nfpa mahArAja: DArmika vfdDa
rAjYI: sundara DArmika
rAjaputra: balavat sundara
mantrin: vfdDa budDimat
kfzaka Bikzu: daridra vfdDa
vaRij: Danin
brAhmaRa: vidvas daridra
kavi leKaka: mahat
muni fzi sADu yogin: vfdDa SAnta
deva: mahat
vEdya cikitsaka sAraTi kumBakAra: kuSala
Satru ari: balavat
durjana vfka: krUra
sajjana: dayAlu
paTika: SrAnta
rogin: durbala
sevaka cora vAnara SfgAla: catura
aSva: Sveta kfzRa
gaja hastin: mahat Sveta
siMha: mahat balavat
vyAGra: balavat krUra
go Denu: Sveta kfzRa
vatsa aja SaSaka haMsa: Sveta
sarpa: kfzRa dIrGa
mfga Kaga pakzin mayUra: sundara
kokila kAka Bramara: kfzRa
Suka: harita
kukkura Svan biqAla mArjAra: kfzRa Sveta
matsya: mahat
""", "adj")

LINKS = {"tatas.ind": bi("फिर, उसके बाद", "then, after that"), "kintu.ind": bi("लेकिन", "but"), "atas.ind": bi("इसलिए", "so, therefore")}
