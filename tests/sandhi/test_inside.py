"""Stem + ending: the examples of notes 02 section 6 (tables 6a to 6g), given with the sutra or Whitney section there."""

import pytest

from sanstok.sandhi import join

EXAMPLES = """
vAc ya vAcya|ved mi vedmi|rAme su rAmezu|vak syati vakzyati
rAm ena rAmeRa|arjun ena arjunena|puzpa Ani puzpARi|brahman A brahmaRA|kur vanti kurvanti
boD syate Botsyate|doh syate Dokzyate|nigoh syate niGokzyate|duh ta dugDa|abuD Dvam aBudDvam
daD te Datte|daD TaH DatTaH|daD se Datse|daD Dve DadDve
laB ta labDa|buD ta budDa|runD tas rundDas
duh Bis DugBis|duh su Dukzu|ruh ta rUQa|roh syati rokzyati|lih Bis liqBis|lih su liwsu|nah ta nadDa|nah syati natsyati
lih ta lIQa|dfh ta dfQa|vah tum voQum|sah tum soQum|dah ta dagDa
vac ta vakta|vac syati vakzyati|yuj ta yukta|yaj tum yazwum|sfj ta sfzwa|dfS ta dfzwa|drak syati drakzyati|praC ta prazwa|praC syati prakzyati
tyaj ta tyakta|dviz ti dvizwi|dvez si dvekzi|cakz te cazwe|yuj Dve yugDve
iz ta izwa|Iq te Iwwe|yaj na yajYa|yAc nA yAcYA|praS na praSna
yaSAns i yaSAMsi|Akram syate AkraMsyate|SAm ta SAnta|gumP ita gumPita|jagam vAn jaganvAn|agam ma aganma
vas syati vatsyati|gir Bis gIrBis|div yati dIvyati|gir su gIrzu|catur su caturzu
Bo a Bava|nE aka nAyaka|go ya gavya|nO ya nAvya|SrI as Sriyas|BrU as Bruvas|Saknu anti Saknuvanti|paca anti pacanti
haviMs i haviMzi|havis su haviHzu|payas su payaHsu|tisf as tisras|agni sAt agnisAt|yaSas Bis yaSoBis|rAjan Bis rAjaBis|ahan Bis ahoBis
""".replace("\n", "|").strip("|").split("|")


@pytest.mark.parametrize("line", EXAMPLES)
def test_example(line):
    stem, ending, word = line.split()
    got = [j.text for j in join(stem, ending, context="inside")]
    assert got[0] == word, got


@pytest.mark.parametrize(("stem", "ending", "word"), [("payas", "su", "payassu"), ("havis", "su", "havizzu"), ("runD", "tas", "runDas")])
def test_second_spelling(stem, ending, word):
    """8.3.16 with 8.3.36 (payassu), 8.4.65 (runDas)."""
    assert word in [j.text for j in join(stem, ending, context="inside")][1:]


def test_stems_are_not_voiced_before_vowels():
    assert join("marut", "as", context="inside")[0].text == "marutas"
    assert join("marut", "atra")[0].text == "marudatra"
