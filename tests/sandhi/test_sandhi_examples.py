"""Examples printed in the notes and in the Kashika (KV), each with the rule it stands for.

"ln" is the line of notes 02 that gives the example. _ is a space in the result; the first result is the usual one.
"""

import pytest

from sanstok.sandhi import join, pausa

KIND = {"s": "sentence", "c": "compound", "p": "prefix"}

NOTES = """
173 c daitya ari daityAri
173 c SrI ISa SrISa
174 c upa indra upendra
174 c gaNgA udaka gaNgodaka
174 c mahA fzi maharzi
175 c kfzRa ekatva kfzREkatva
175 c gaNgA oGa gaNgOGa
176 s iti Aha ityAha
176 s maDu iva maDviva
177 s cakrI atra cakryatra|cakri_atra
178 s hare ava hare'va
178 s te api te'pi
179 s te AgatAH ta_AgatAH|tayAgatAH
180 s vizRo iha vizRa_iha|vizRaviha
181 s tasmE adadAt tasmA_adadAt|tasmAyadadAt
181 s SriyE arTaH SriyA_arTaH
182 s tO eva tAveva|tA_eva
183 c brahmA fzi brahmarzi|brahmafzi
183 c sapta fzi saptarzi|saptafzi
194 p pra fcCati prArcCati
195 p pra ejate prejate
195 p upa ozati upozati
196 p upa eti upEti
196 p upa eDate upEDate
197 c akza UhinI akzOhiRI
197 c sva Ira svEra
197 p pra UQa prOQa
197 p pra eza prEza
198 c suKa fta suKArta
198 p pra fRa prArRa
199 s SivAya om SivAyom
200 s kva eva kvEva|kveva
200 s tava eva tavEva
201 c bimba ozWa bimbozWa|bimbOzWa
202 c Saka anDu SakanDu
202 c manas IzA manIzA
202 c patat aYjali pataYjali
204 c go agra gavAgra|go'gra|goagra
204 c go indra gavendra
204 c go akza gavAkza
207 s kimu uktam kimu_uktam|kimvuktam
208 c hotf fkAra hotFkAra|hotfkAra
216 s amI ISAH amI_ISAH
217 s amU AsAte amU_AsAte
218 s i indraH i_indraH
218 s u umeSaH u_umeSaH
219 s aho ISAH aho_ISAH
220 s vizRo iti vizRa_iti|vizRaviti|vizRo_iti
221 s u iti u_iti|viti|U~_iti
273 s SivaH arcyaH Sivo'rcyaH
274 s SivaH vandyaH Sivo_vandyaH
275 s kaH Aste ka_Aste|kayAste
276 s devAH iha devA_iha|devAyiha
277 s devAH yAnti devA_yAnti
278 s agniH atra agniratra
279 s punaH ramate punA_ramate
279 s hariH ramyaH harI_ramyaH
280 s prAtaH atra prAtaratra
281 s rAmaH cinoti rAmaScinoti
281 s rAmaH wIkate rAmazwIkate
282 s kaH karoti kaH_karoti
282 s kaH pacati kaH_pacati
283 s hariH Sete hariH_Sete|hariSSete
284 s rAmaH sTAtA rAmaH_sTAtA|rAmassTAtA|rAma_sTAtA
285 s kaH tsaruH kaH_tsaruH
285 s vAsaH kzOmam vAsaH_kzOmam
294 c ahan ahaH aharahaH
294 c ahan gaRa ahargaRa
294 c ahan rUpa ahorUpa
294 c ahan rAtra ahorAtra
294 c ahan pati aharpati|ahaHpati
300 s saH SamBuH sa_SamBuH
300 s ezaH vizRuH eza_vizRuH
303 s saH aham so'ham
303 s ezaH atra ezo'tra
304 s saH indraH sa_indraH
305 s saH eza sa_eza|sEza
310 s BoH acyuta Bo_acyuta
310 s BoH devAH Bo_devAH
311 s BagoH namaH Bago_namaH
316 p namaH karoti namaskaroti|namaHkaroti
316 p puraH karoti puraskaroti
317 p duH kfta duzkfta
317 c niH Pala nizPala
317 p AviH kfta Avizkfta
318 p tiraH kartA tiraskartA|tiraHkartA
319 s dviH karoti dviH_karoti|dvizkaroti
319 c catuH kapAla catuzkapAla
320 s sarpiH karoti sarpiH_karoti|sarpizkaroti
321 c DanuH kapAla DanuzkapAla
322 c ayaH kAra ayaskAra
322 c payaH kAma payaskAma
322 c ayaH pAtra ayaspAtra
323 c SiraH pada Siraspada
324 c yaSaH kalpa yaSaskalpa
325 c BAH kara BAskara
325 c BrAtuH putra BrAtuzputra
326 c vAcaH pati vAcaspati
331 c prAya citta prAyaScitta
332 s yaSaH karoti yaSaH_karoti
332 c punaH kAra punaHkAra
332 c svaH kAma svaHkAma
332 c gIH kAra gIHkAra
395 c vAk ISa vAgISa
395 c cit rUpa cidrUpa
396 s tat karoti tatkaroti
397 s etat murAriH etanmurAriH|etadmurAriH
398 c cit maya cinmaya
398 c tat mAtra tanmAtra
399 s vAk hariH vAgGariH|vAghariH
400 c sat cit saccit
400 c tat wIkA tawwIkA
400 s SArNgin jaya SArNgiYjaya
401 s san zazWaH sanzazWaH
402 s zaw te zawte
402 s zaw santaH zawsantaH|zawtsantaH
402 c zaw navati zaRRavati
402 c zaw nagarI zaRRagarI
403 c tat laya tallaya
403 s vidvAn liKati vidvAl~liKati
404 s tat SivaH tacCivaH|tacSivaH
404 s vAk Sete vAkSete|vAkCete
405 s vAk Scyotati vAkScyotati
405 s tat Slokena tacClokena
406 s san saH sansaH|santsaH
407 s san SamBuH saYCamBuH|saYcCamBuH|saYcSamBuH|saYSamBuH
408 s prAN zazWaH prANzazWaH|prANkzazWaH
409 s pratyaN AtmA pratyaNNAtmA
409 s san acyutaH sannacyutaH
410 s BavAn cinoti BavAMScinoti
410 s BavAn tarati BavAMstarati
411 s BavAn tsarukaH BavAntsarukaH
411 s praSAn tanoti praSAntanoti
412 s harim vande hariM_vande
413 s tvam karozi tvaM_karozi|tvaNkarozi
415 s samrAw atra samrAqatra
415 c sam rAj samrAj
416 c Siva CAyA SivacCAyA
417 p A CAdayati AcCAdayati
417 s mA Cidat mAcCidat
418 s lakzmI CAyA lakzmI_CAyA|lakzmIcCAyA
419 p ut sTAna utTAna
419 p ut stamBana uttamBana
420 p sam karoti saMskaroti
421 c pum kokila puMskokila
425 s kAn kAn kAMskAn
480 p pra namati praRamati
481 p pari nIyate pariRIyate
481 p pra nadati praRadati
481 p pra nazwa pranazwa
483 p pra hiRoti prahiRoti
483 p pra hinoti prahiRoti
483 p pra BavAni praBavARi|praBavAni
483 p ni gadati nigadati
483 p pra nigadati praRigadati|pranigadati
483 p pra aniti prARiti
483 p pra hanyAt prahaRyAt
483 p pra Gnanti praGnanti
483 p pra yAnIya prayARIya
497 p ni sIdati nizIdati
497 p ni sIdat nizIdat
497 p prati sIdati pratisIdati
497 p aBi siYcati aBiziYcati
497 p ni aseDat nyazeDat
587 c rAjan puruza rAjapuruza
587 c rAjan aSva rAjASva
585 c vApI aSva vApyaSva
589 c yuDi sTira yuDizWira
589 c agni stoma agnizwoma
589 c mAtf svasf mAtfzvasf
589 c hari sena harizeRa
589 c su sAman suzAman
591 c tat kara taskara|tatkara
591 c bfhat pati bfhaspati
592 c zaw daSa zoqaSa
593 c eka daSa ekAdaSa
598 c dru nasa druRasa
599 c agre vana agrevaRa
599 c pra vana pravaRa
599 c Sara vana SaravaRa
599 c dUrvA vana dUrvAvana|dUrvAvaRa
600 c pUrva ahna pUrvAhRa
600 c sarva ahna sarvAhRa
601 c mAza vApena mAzavApena|mAzavApeRa
602 c vftra hanO vftrahaRO
602 c hari kAmena harikAmeRa
""".strip().splitlines()

# KV under the sutra named: what the rule does and, just as important, where it stops.
KASHIKA = """
6.1.89 p upa ihi upehi
6.1.95 s kA om kom
8.3.41 s vAyuH karoti vAyuH_karoti
8.3.41 c muhuH kAma muhuHkAma
8.3.46 s payaH karoti payaH_karoti
8.3.63 p aBi asiYcat aByaziYcat
8.3.63 p pari azeDat paryazeDat
8.3.64 p aBi tasTO aBitazWO
8.3.65 p aBi stOti aBizwOti
8.3.65 p pari sTAsyati parizWAsyati
8.3.65 p aBi svajate aBizvajate
8.3.66 p vi sIdati vizIdati
8.3.66 p ni asIdat nyazIdat
8.3.70 p pari sevate parizevate
8.3.70 p ni sahate nizahate
8.3.71 p pari astOt paryazwOt|paryastOt
8.3.72 p vi syandate vizyandate|visyandate
8.3.113 p prati seDayati pratizeDayati
8.3.114 p prati stabDaH pratistabDaH
8.4.5 c Amra vana AmravaRa
8.4.6 c SirIza vana SirIzavana|SirIzavaRa
8.4.10 c kzIra pAna kzIrapAna|kzIrapARa
8.4.13 c svarga kAminO svargakAmiRO
8.4.14 p pra nardati pranardati
8.4.15 p pra mInAti pramIRAti
8.4.17 p pra nipatati praRipatati|pranipatati
8.4.18 p pra nikaroti pranikaroti
8.4.22 p pra hanana prahaRana
8.4.29 p pra yAna prayARa
8.4.29 p pari mAna parimARa
8.4.34 p pra Bavana praBavana
8.4.34 p pari gamana parigamana
8.2.19 p parA ayate palAyate|parAyate
""".strip().splitlines()


@pytest.mark.parametrize("line", NOTES + KASHIKA)
def test_example(line):
    _, kind, a, b, expected = line.split()
    wanted = [x.replace("_", " ") for x in expected.split("|")]
    got = [j.text for j in join(a, b, context=KIND[kind])]
    assert got[0] == wanted[0], got
    assert set(wanted) <= set(got), got


# Both readings of the rule exist, so the joined text must be offered, though not first.
@pytest.mark.parametrize(("a", "b", "text", "why"), [
    ("sam", "karoti", "saMsskaroti", "KV 6.1.137 writes ss"),
    ("dur", "nIti", "durRIti", "Whitney 192a against the varttika on 8.4.16"),
    ("tvam", "ca", "tvaYca", "8.4.59"),
])
def test_also_allowed(a, b, text, why):
    context = "sentence" if a == "tvam" else "prefix"
    got = [j.text for j in join(a, b, context=context)]
    assert text in got[1:], (why, got)


# Notes 02, 1.1.11: a dual in I U e never merges. The flag says it is a dual.
@pytest.mark.parametrize(("a", "b"), [("harI", "etO"), ("vizRU", "imO"), ("gaNge", "amU"), ("pacete", "imO"), ("yAcete", "arTam")])
def test_dual_stays_apart(a, b):
    assert [j.text for j in join(a, b, a_flags={"dual"})] == [f"{a} {b}"]
    assert join(a, b)[0].text != f"{a} {b}"


def test_flags():
    assert join("A", "evam", a_flags={"particle"})[0].text == "A evam"               # line 218
    assert join("A", "uzRam")[0].text == "ozRam"
    assert join("Siva", "ehi", b_flags={"has_A"})[0].text == "Sivehi"                # line 199
    assert join("savitaH", "atra", a_flags={"r_final"})[0].text == "savitaratra"     # vocative of -f, line 292
    assert join("savitaH", "atra")[0].text == "savito'tra"


def test_original_sounds_are_understood():
    """rAmas, punar and tad may be given as they are before the pause rules."""
    assert join("rAmas", "ca")[0].text == "rAmaSca"
    assert join("punar", "api")[0].text == "punarapi"
    assert join("tad", "karoti")[0].text == "tatkaroti"


def test_rules_are_named():
    assert "6.1.87" in join("upa", "indra")[0].rules
    assert join("te", "api")[0].rules == ("6.1.109",)
    assert join("tat", "karoti")[0].rules == ()


# Notes 02 section 2, table of pause forms.
@pytest.mark.parametrize(("word", "expected"), [t.split() for t in """
vAc vAk|yuj yuk|viS viw|rAj rAw|samrAj samrAw|lih liw|duh Duk|upAnah upAnat|buD But|dfS dfk|diS dik|ftvij ftvik|rAmas rAmaH|punar punaH
tudants tudan|Urj Urk|tad tat|ahaM aham|zaz zaw|kakuB kakup|prAYc prAN|vaRij vaRik|marut marut|rAjan rAjan|devI devI|tyaj tyak
""".replace("\n", "|").strip("|").split("|")])
def test_pausa(word, expected):
    assert pausa(word) == expected
