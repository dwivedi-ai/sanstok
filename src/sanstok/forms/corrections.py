"""Where we do not take Vidyut's answer as it comes. One place, each row with its source.

Repair    Vidyut's form is wrong: change it.
DROPPED   Vidyut's form is wrong: leave it out.
ADDED     Vidyut lacks a form that the sources give.
LATER     Vidyut's forms are all correct, but it does not know which one people use: move these back.

Two corrections live elsewhere because they are not about spelling: which root is meant (`roots.PREFERRED`),
and which endings a verb takes (`voice.ROWS`). Five more are set right in `engine`: the augment after alam, puras,
svI, and in apalAyata; the aorist in -i of the passive and impersonal (3.1.66); pra + UcuH = procuH, pra + uzita =
prozita (6.1.87); BrAmyati (7.3.74); and KyA for cakz before most suffixes (2.4.54).

"note 04", "note 05" are in docs/research_notes/How to write correct Sanskrit/. "DCS 45:2" counts tokens in the
Digital Corpus of Sanskrit: the form we put first against the one we put later.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from ..contracts import Bi

VOWELS = "aAiIuUfFxeEoO"


# ------------------------------------------------------------------ wrong

@dataclass(frozen=True)
class Repair:
    find: str
    put: str
    why: str


# Roots written with R in the Dhatupatha (nam, nI, naS, nud, nah ...) turn their first n to R after pra, parA,
# pari, nir. When the root is doubled, the first n is the one of the added syllable; Vidyut leaves it dental.
REDUPLICATED_N = Repair(
    rf"(pra|prA|pari|parya|parA|nir|nira)n([{VOWELS}]M?n)", r"\1R\2",
    "8.4.14; praRanAma, praRinAya, pariRinye in the Digital Corpus of Sanskrit (28, 16 and 8 times), never with n")


# The long A of krAmati stands wherever the ending is parasmaipada and the present stem is used; the participle in -at
# counts as such (1.4.99). Vidyut has kramat.
KRAMAT = Repair(r"kram(y?at)$", r"krAm\1", "7.3.76; krAman, krAmyan in the ashtadhyayi.com table of participles")


# hu keeps juhv- before a vowel. Vidyut knows this only for hu as the Dhatupatha spells it, without atmanepada.
JUHV = Repair(r"juhuv(?=[AeI]|at|an)", "juhv", "6.4.87; note 04 §1 juhvAte, juhvate")


# raYj loses its nasal in the causative, of deer (6.4.24, vartika) and is then short (6.4.92). Vidyut has rAjayati.
RAJAYATI = Repair(r"(?<=r)Aj(?=[aAi]?y|i)", "aj", "Kashika 6.4.24: rajayati mfgAn")


# The nasal that laB takes after A- and upa- (7.1.65-66) drops again before the -y- of the passive and of "having ...ed".
LABHY = Repair(r"lamBy", "laBy", "6.4.24, and Kashika 7.1.65 on AlaByaH; DCS AlaBya, AlaByate 105:0")


# ve "weave" takes y in the causative like So, Co, so, hve, vye, pA. Vidyut has vApayati.
VAYAYATI = Repair(r"(?<=vA)p|(?<=vIva)p", "y", "7.3.37, Kashika: vAyayati")


# Roots whose causative is short by the list in the Dhatupatha (6.4.92), but which good writers also use with the long
# vowel, most of them more often (Digital Corpus of Sanskrit: cAlayati 199:15, BrAmayati 194:22, prajvAlayati 59:7,
# udGAwayati 22:1; Gita 18.61 BrAmayan). Vidyut gives only the short form, or gives both only without a prefix.
LONG_TOO = {"cal": "cal", "Bram": "Bram", "smf": "smar", "nam": "[nR]am", "jval": "jval", "Gaw": "Gaw"}


def with_long_vowel(texts: tuple[str, ...], root: str, when: str) -> tuple[str, ...]:
    """The causatives as they come, and beside them those with the long vowel. `when` is a tense or a krt name."""
    if root not in LONG_TOO or when == "lun":                    # acIcalat has its own rule, 7.4.93
        return texts
    long = [re.sub(rf"({LONG_TOO[root]})(?=[aiIy])", lambda m: m[1][:-2] + "A" + m[1][-1], t) for t in texts]
    if when == "ya_absolutive":                                   # unnamayya, but unnAmya: -ay- stays only after a light syllable (6.4.56)
        long = [t.removesuffix("ayya") + "ya" if t.endswith("ayya") and t not in texts else t for t in long]
    return tuple(dict.fromkeys((*texts, *long)))


# sam + yata = saMyata, ud + yata = udyata. Vidyut drops the y after the consonant of a prefix (samata, udata).
YATA = Repair(r"(sa)m(?=at(a|avat|ya|i)$)|(ud|dur|nir)(?=at(a|avat|ya|i)$)", "", "DCS udyata 1050, saMyata 409; udata, samata 0")


def _with_y(m: re.Match[str]) -> str:
    return "saMy" if m[1] else m[3] + "y"


# -ay- of the causative stays before -ya only after a light syllable: gamayya, but samarpya, saMstamBya (6.4.56).
# Vidyut looks at the vowel alone and has samarpayya.
HEAVY_AYYA = Repair(rf"(?<=[^{VOWELS}MH][^{VOWELS}])ayya$", "ya", "6.4.56 laGu-pUrvAt, 1.4.11; DCS samarpya 17, samarpayya 0")


def repair(text: str, upadesha: str, prefix: str, when: str = "", derived: str = "") -> str:
    """`when` is a tense or a krt name."""
    if upadesha == "ra\\nja~^" and derived == "causative":
        text = re.sub(RAJAYATI.find, RAJAYATI.put, text)
    if upadesha == "ve\\Y" and derived == "causative":
        text = re.sub(VAYAYATI.find, VAYAYATI.put, text, count=1)
    if upadesha.startswith("qula\\Ba") and not derived and when != "ya_gerundive":
        text = re.sub(LABHY.find, LABHY.put, text)
    if upadesha == "ya\\ma~" and when in ("ta", "tavat", "ya_absolutive", "ti_noun"):
        text = re.sub(YATA.find, _with_y, text)
    if when == "ya_absolutive":
        text = re.sub(HEAVY_AYYA.find, HEAVY_AYYA.put, text)
    if when == "at":
        text = re.sub(KRAMAT.find, KRAMAT.put, text)
    if when in ("lat", "lan", "lot", "vidhilin"):
        text = re.sub(JUHV.find, JUHV.put, text)
    nopadesha = upadesha.startswith("R") and prefix in ("pra", "parA", "pari", "nis", "nir")
    if nopadesha and "Nkz" not in text:       # not before the z of naS: 8.4.36
        return re.sub(REDUPLICATED_N.find, REDUPLICATED_N.put, text, count=1)
    return text


@dataclass(frozen=True)
class Drop:
    find: str
    root: str
    when: str
    why: str


# Stems that Vidyut derives by joining rules that exclude each other.
DROPPED = [
    Drop(r"[aA]N[kg][nt]|[aA]cita", "aYc", "ta tavat tva",
         "6.4.30 keeps the nasal only when the sense is 'honour', and then 7.2.53 demands -i-: aYcita, else akna, akta"),
    Drop(r"tyAgya", "tyaj", "ya_gerundive", "vartika on 7.3.66: tyAjya"),
]


def dropped(text: str, root: str, when: str) -> bool:
    return any(d.root == root and when in d.when.split() and re.search(d.find, text) for d in DROPPED)


# ------------------------------------------------------------------ missing

@dataclass(frozen=True)
class Added:
    root: str                # name in the root table
    gana: int                # 0 = every class
    stem: str                # as it stands without a prefix
    first: bool              # is it the usual form?
    rule: str
    note: Bi | None = None
    instead: str = ""        # Vidyut's stem that it replaces
    derived: str = ""
    krt: str = "ta"          # the stem in -tavat follows the one in -ta
    after: str = ""          # only behind this prefix


_WORN = Bi(hi="“घटा हुआ, दुबला”।", en="“Wasted, worn thin”.")
ADDED = [
    Added("vid", 6, "vitta", True, "8.2.58", Bi(hi="“भोगा हुआ, जाना-माना”; संज्ञा के रूप में “धन”। केवल “पाया हुआ” के लिए “विन्न”।",
                                            en="“Enjoyed, famed”; as a noun “wealth”. For a plain “found” the rule gives vinna.")),
    Added("kzi", 1, "kzIRa", True, "8.2.46", _WORN),
    Added("kzi", 5, "kzIRa", True, "8.2.46", _WORN),
    Added("kzi", 6, "kzIRa", True, "8.2.46", _WORN),
    Added("mA", 3, "mita", True, "7.4.40", instead="mIta"),
    Added("mA", 4, "mita", True, "7.4.40", instead="mIta"),
    Added("mA", 3, "mitvA", True, "7.4.40", instead="mItvA", krt="tva"),
    Added("mA", 4, "mitvA", True, "7.4.40", instead="mItvA", krt="tva"),
    Added("mA", 3, "miti", True, "7.4.40", instead="mIti", krt="ti_noun"),
    Added("mA", 4, "miti", True, "7.4.40", instead="mIti", krt="ti_noun"),
    Added("me", 1, "mita", True, "7.4.40", instead="mIta"),
    Added("du", 0, "dUna", True, "8.2.44", instead="duta"),
    Added("hfz", 0, "hfzwa", True, "7.2.29"),                          # DCS hfzwa 238, prahfzwa 112; hfzita of hair standing on end
    Added("pF", 0, "pUrRa", True, "7.2.27"),                           # DCS pUrRa 87, saMpUrRa 32; pUrta (8.2.57) 0
    Added("stamB", 1, "stabDa", True, "7.2.15"),                       # DCS stabDa 19, stamBita 0
    Added("Sam", 1, "Samya", True, "6.4.56", derived="causative", krt="ya_absolutive"),      # DCS niSamya 342, niSAmya 1
    Added("siD", 1, "sidDa", True, "7.2.15"),                          # DCS nizidDa 47, pratizidDa 63; -ziDita 0
    Added("siD", 1, "sedDum", True, "7.2.44", krt="tum"),              # DCS nizedDum 2, nizeDitum 0
    Added("siD", 1, "sedDavya", True, "7.2.44", krt="tavya"),
    Added("dA", 3, "datta", True, "7.4.47", after="pra"),              # verse in the Kashika: pradatta; DCS pradatta 36, pratta 9
    Added("pUr", 10, "pUrRa", True, "7.2.27"),
    Added("Ap", 5, "Apayya", False, "6.4.57", derived="causative", krt="ya_absolutive"),
    Added("kzi", 0, "kzIya", True, "6.4.59", instead="kzitya", krt="ya_absolutive"),
    Added("SrA", 0, "Sfta", False, "6.1.27", Bi(hi="“पकाया हुआ”, दूध या हवि के लिए।", en="“Cooked”, of milk or an oblation.")),
    Added("SrE", 1, "Sfta", False, "6.1.27", Bi(hi="“पकाया हुआ”, दूध या हवि के लिए।", en="“Cooked”, of milk or an oblation.")),
    Added("qI", 0, "qIna", True, "8.2.45", instead="qiyita"),                       # Kashika 7.2.14: uqqIna
    Added("styE", 0, "styAna", True, "8.2.43", instead="styAta"),
    Added("lag", 1, "lagna", True, "7.2.18", Bi(hi="“लगा हुआ, जुड़ा हुआ”।", en="“Attached, clinging to”.")),
    Added("kzuB", 0, "kzubDa", False, "7.2.18", Bi(hi="“मथा हुआ”; उपमा से “अशान्त, उथल-पुथल”।", en="“Churned”, and by comparison “agitated”.")),
    Added("SyE", 1, "SIna", False, "8.2.47", Bi(hi="“जमा हुआ”, जैसे घी।", en="“Congealed”, as ghee.")),
    Added("SyE", 1, "SIta", False, "6.1.24", Bi(hi="“ठंडा”।", en="“Cold”.")),
    Added("Bid", 7, "Bitta", False, "8.2.59", Bi(hi="केवल संज्ञा: “टुकड़ा”।", en="Only as a noun: “a fragment”.")),
    Added("f", 0, "fRa", False, "8.2.60", Bi(hi="केवल संज्ञा: “कर्ज़”।", en="Only as a noun: “debt”.")),
    Added("car", 1, "cIrRa", False, "", Bi(hi="प्रायः व्रत के साथ: “पूरा किया हुआ”।", en="Mostly of vows: “observed, carried out”.")),
    Added("Ir", 2, "IrRa", False, ""),                                              # Whitney 957, no sutra
    Added("Cad", 10, "Canna", True, "7.2.27"),
    Added("Cad", 10, "Canna", True, "7.2.27", derived="causative"),
    Added("jYA", 9, "jYapta", False, "7.2.27", derived="causative"),
    Added("dam", 4, "dAnta", False, "7.2.27", derived="causative"),
    Added("Sam", 4, "SAnta", False, "7.2.27", derived="causative"),
    Added("pUr", 0, "pUrRa", False, "7.2.27", derived="causative"),
    Added("df", 6, "dftya", True, "3.1.109", instead="dArya", krt="ya_gerundive"),
    Added("guh", 1, "guhya", True, "3.1.109", krt="ya_gerundive"),
    Added("duh", 2, "duhya", False, "3.1.109", krt="ya_gerundive"),
    Added("SaMs", 1, "Sasya", False, "3.1.109", krt="ya_gerundive"),
    Added("ji", 1, "jayya", False, "6.1.81", Bi(hi="“जो जीता जा सके”।", en="“That can be conquered”."), krt="ya_gerundive"),
    Added("kzi", 0, "kzayya", False, "6.1.81", Bi(hi="“जो नष्ट किया जा सके”।", en="“That can be destroyed”."), krt="ya_gerundive"),
    Added("krI", 9, "krayya", False, "6.1.82", Bi(hi="“बेचने के लिए रखा हुआ”।", en="“Laid out for sale”."), krt="ya_gerundive"),
    Added("DAv", 1, "DAvita", True, "", Bi(hi="“दौड़ा हुआ”। नियम का दूसरा रूप “धौत” प्रायः “धुला हुआ” के अर्थ में आता है।",
                                            en="“Having run”. The other form, dhauta, mostly means “washed”.")),
]


def added(root: str, gana: int, derived: str, krt: str, prefix: str = "") -> tuple[Added, ...]:
    """`prefix` is the one next to the root."""
    return tuple(a for a in ADDED if a.root == root and a.gana in (0, gana) and a.derived == derived and a.krt == krt
                 and a.after in ("", prefix))


# ------------------------------------------------------------------ correct, but not the first choice

Status = Literal["permitted", "rare"]


@dataclass(frozen=True)
class Later:
    find: str                    # regular expression on the SLP1 form
    roots: str = ""              # only these roots; empty = any
    when: str = ""               # only these tenses or krt names; empty = any
    status: Status = "permitted"
    rule: str = ""
    note: Bi | None = None       # for the reader
    why: str = ""                # for us
    weight: int = 1              # higher = further back


_BLESSING = Bi(hi="केवल आशीर्वाद या शुभकामना में: “ऐसा हो!”", en="Only in blessings and good wishes: “may it be so!”")
_RUN = Bi(hi="जब अर्थ “दौड़ना” हो।", en="When the sense is “run”.")
_AHA = Bi(hi="“आह” का अर्थ है “कहता है” या “उसने कहा”। इसके केवल पाँच रूप हैं।", en="Āha means “says” or “said”. Only five such forms exist.")
_VEDA = Bi(hi="रूप पुराने भूतकाल (लिट्) का है, अर्थ वर्तमान का: “जानता है”।", en="Built like the perfect, but the meaning is present: “knows”.")
_UPASKR = Bi(hi="“स्” वाला रूप सजाने, सुधारने या कुछ जोड़ने के अर्थ में आता है।", en="The form with s is for adorning, improving or adding something.")
_PRAISE = Bi(hi="“-म्भ-” वाला रूप केवल प्रशंसा के अर्थ में।", en="The form with -mbh- only when praising.")
_MIND = Bi(hi="“दोष-” वाला रूप केवल मन के बिगड़ने के अर्थ में।", en="The form with -o- only of a troubled mind.")
_DEER = Bi(hi="केवल हिरन के शिकार के अर्थ में।", en="Only of hunting deer.")
_ONE_ROOT = Bi(hi="यहाँ “पलाय्” को पूरी धातु मानकर “अ” सबसे आगे लगा है।", en="Here palāy is treated as one root, so the a- stands in front of all.")
_FANNING = Bi(hi="“ज” वाला रूप केवल पंखा झलने के अर्थ में।", en="The form with j only of fanning.")
_CEASELESS = Bi(hi="“-य” वाला यह रूप भी ठीक है।", en="The form with -y- is right too.")
_SPELLING = Bi(hi="वही शब्द, केवल अनुस्वार की जगह पंचम वर्ण लिखा है।", en="The same word; only the nasal is written differently.")
_LIKE_S = Bi(hi="वही शब्द; केवल विसर्ग की जगह अगला अक्षर दोहराया गया है।", en="The same word; only the visarga is written like the s after it.")
SECOND_PASSIVE = Bi(hi="कर्मवाच्य और भाववाच्य में यह दूसरा रूप भी बनता है।", en="A second form that only the passive and the impersonal have.")

LATER = [
    # present system
    Later(r"At$", when="lot", status="rare", rule="7.1.35", note=_BLESSING, weight=5),
    Later(r"kr[Aa]my", "kram", when="lat lan lot vidhilin at ana", rule="3.1.70", note=_CEASELESS, why="note 04 §1 krAmati"),
    Later(r"DAv", "sf", when="lat lan lot vidhilin at", status="rare", rule="7.3.78", note=_RUN, why="Kaumudi on 7.3.78"),
    Later(r"[tw][ua]v[Iy]|r[ua]v[Iy]", "stu ru tu", when="lat lan lot vidhilin", rule="7.3.95", why="note 04 §1 stOti; DCS 57:0"),
    Later(r"lazy", "laz", when="lat lan lot vidhilin at ana", rule="3.1.70", why="DCS 39:1"),
    Later(r"kzR", "takz akz", when="lat lan lot vidhilin at", rule="3.1.76", why="DCS takzati 16:0"),
    Later(r"Bn[ouv]", "stamB stumB skamB skumB", when="lat lan lot vidhilin at", rule="3.1.82", why="DCS staBnAti 47:1"),
    Later(r"mArj[aAe]", "mfj", when="lat lan lot", rule="7.2.114", why="DCS mfjanti 45:2"),
    Later(r"(Aha|AhatuH|AhuH|AtTa|AhaTuH)$", "brU", when="lat", rule="3.4.84", note=_AHA, why="note 04 §1 bravIti"),
    Later(r"(ved(a|aTuH|itTa)|vetTa|vid(atuH|uH|aTuH|a|va|ma))$", "vid", when="lat", rule="3.4.83", note=_VEDA, why="note 04 §1 vetti"),
    Later(r"vidANk", "vid", when="lot", rule="3.1.41", why="note 04 §1 vettu"),
    Later(r"a[tH]$", "rud svap Svas an jakz", when="lan", rule="7.3.99", why="note 04 §1 arodIt/arodat"),
    Later(r"uH$", "dviz", when="lan", rule="3.4.112", why="note 04 §1 advizan/advizuH"),
    Later(r"An$", "yA vA BA snA pA KyA rA lA dA psA drA SrA prA mA", when="lan", rule="3.4.111", why="DCS ayuH 58:0"),
    Later(r"jahi[tvmh]|jahAhi", "hA", when="lat lot lan", rule="6.4.116", why="note 04 §1 jahItaH/jahitaH"),
    Later(r"biBi[tTvmhy]", "BI", when="lat lot lan vidhilin", rule="6.4.115", why="note 04 §1 biBItaH/biBitaH"),
    Later(r"[nR][vm](aH|ahe|a|ahi)$", "su ci vf DU Sru tan man", when="lat lan", rule="6.4.107", why="note 04 §1 sunuvaH/sunvaH"),
    # sounds
    Later(r"[gG][iaA]l", "gF", rule="8.2.21"),
    Later(r"kS", "cakz", status="rare", rule="2.4.54", weight=3, why="Kaumudi 2.4.54 gives both; KyA in all common use"),
    Later(r"dh", rule="8.4.62", why="ud + h: udDarati", weight=1),
    Later(r"cS", rule="8.4.63", why="ucCvasiti"),
    Later(r"(ni|du)(ss|SS|zz)", rule="8.3.36", note=_LIKE_S, why="printed texts of the DCS: niHs, niHS, duHs, duHS 2034, niss ... 16"),
    Later(r"tT[tT]", status="rare", rule="8.4.65", weight=2),
    Later(r"(?<=r)C", "f fcC", rule="8.4.65"),
    Later(r"lamB", "laB", when="ya_gerundive", rule="7.1.66", note=_PRAISE),
    Later(r"up[aA]sk|upacask", "kf", rule="6.1.139", why="DCS upakaroti 20:0", note=_UPASKR),
    # with and without i
    Later(r"[rl]I(z|t)", "vf kF tF gF pF jF SF dF stF", rule="7.2.38"),
    Later(r"(sra|kra|tra|dra|mra|spra)[pkzs]|akrAk|atrAp|adrAp", "sfp kfz tfp dfp mfS spfS", rule="6.1.59"),
    Later(r"arts", "nft kft cft Cfd tfd", rule="7.2.57"),
    Later(r"^(?!.*[iI][zt])", "trap gAh guh kfp syand sU DU", when="lrt lut lrn lun ashirlin tavya tum tr", rule="7.2.44"),
    Later(r"gopAy", "gup", when="lrt lut lrn lun lit ashirlin ta tavat tva ya_absolutive tavya tum tr aka aniya ana_noun a_noun",
          rule="3.1.31", weight=2),
    Later(r"kAm(ay|i|y)", "kam", when="lrt lut lrn lit lun ashirlin ta tavat tva tum tavya tr", rule="3.1.31"),
    # past tenses
    Later(r"adarS|(?<=[aAyv])darS[aA]?[tnmH]", "dfS", when="lun", rule="3.1.57", why="DCS adrAkzIt 110:1, adrAkzuH 14:0; but adarSam 19:71"),
    Later(r"jani$", "jan", when="lun", rule="3.1.61", why="DCS ajanizwa 50:0"),
    Later(r"Brem", "Bram", when="lit", rule="6.4.124", why="DCS baBramuH 28:2"),
    Later(r"vedi[zt]", "vid", when="lrt lut lrn tavya tum tr", rule="7.2.10", why="DCS vetsyati 48:0"),
    Later(r"cakam", "kam", when="lun", rule="3.1.48"),
    Later(r"asik[tzT]|alip[tsT]", "sic lip", when="lun", rule="3.1.54", why="note 04 §3 asicata"),
    Later(r"iTa$", when="lit", rule="7.2.63", why="note 04 §3 dadATa/dadiTa, papakTa/peciTa"),
    # derived verbs
    Later(r"vamay|vamya", "vam", rule="6.4.92", why="DCS vAmayati 40:2"),
    Later(r"(gla|sna|jva)[pl]ay", "glE snA jval", rule="6.4.92", why="note 04 §6 snApayati"),
    Later(r"(cal|Bram|smar|jval)(y|it)|(cal|Bram|smar)ay", "cal Bram smf jval", rule="6.4.92", why="DCS cAlayati 199:15, BrAmayati 194:22, smArayati 31:5"),
    Later(r"(upa[nR]|pari[nR])am(ay|y|it)|(ud|d)Gaw(ay|y|it)", "nam Gaw", rule="6.4.92", why="DCS pariRAmayati 88:4, upanAmayati 20:0, udGAwayati 22:1"),
    Later(r"(?<!upa)(?<!pari)(?<=[a-zA-Z])[nR]Am(ay|y|it)", "nam", rule="6.4.92", why="DCS unnamayati 19:2, sannamayati 14:4"),
    Later(r"cAp", "ci", rule="6.1.54"),
    Later(r"BApay|bIBap", "BI", rule="6.1.56", why="note 04 §6"),
    Later(r"BAyay|bIBay", "BI", rule="6.1.56", weight=2, why="with the atmanepada of 1.3.68 only BIzayate, BApayate"),
    Later(r"^mokz", "muc", rule="7.4.57"),
    Later(r"doz", "duz", rule="6.4.91", why="DCS dUzayati 81:0", note=_MIND),
    Later(r"DUpAy", "DUp", rule="3.1.31", why="DCS DUpayati 92:0"),
    Later(r"raj[aAi]?y|raji", "raYj", status="rare", rule="6.4.24", why="Kashika 6.4.24, vartika; DCS raYjayati 145:0", note=_DEER),
    # participles, gerundives, absolutives
    Later(r"[aA]N[kgG]|[aA]k[nt]|[aA]cita", "aYc", when="ta tavat tva"),
    Later(r"vidat$", "vid", when="at", rule="3.2.124", why="note 05 §1 vidvas; DCS 1284:8"),
    Later(r"m[uo]gD|mogD", "muh", when="ta tavat", rule="8.2.33", why="DCS mUQa 711:199",
          note=Bi(hi="“भोला, सुन्दर” के अर्थ में प्रायः यही रूप।", en="The usual form in the sense “innocent, charming”.")),
    Later(r"[aA]pavit|pavit", "pU", when="ta tavat tva", rule="7.2.51", why="DCS pUta 626:0"),
    Later(r"^(?!((praty|anv)?A|(vi)?nir)ga).*gatya$|([nR]a|ra|ya)tya$", "gam nam ram yam", when="ya_absolutive", rule="6.4.38",
          why="DCS praRamya 520:0, aBigamya 187:0, upagamya 89:0"),
    Later(r"^((praty|anv)?A|(vi)?nir)gamya$", "gam", when="ya_absolutive", rule="6.4.38", why="DCS Agatya 385:269, nirgatya 119:12, pratyAgatya 8:1; but samAgamya 146:20"),
    Later(r"Sakit|luBit|kliSit", "Sak luB kliS", when="ta tavat tva", rule="7.2.50", why="DCS Sakta 504:15, lubDa 313:4, klizwa 102:0"),
    Later(r"utt", "nud und", when="ta tavat", rule="8.2.56", why="note 05 §1; DCS nunna 56:11"),
    Later(r"vitta", "vid", when="ta", rule="8.2.56", why="note 05 §1"),
    Later(r"vidit", "vid", when="ta tavat", rule="7.2.35", weight=2, why="note 05 §1: vidita belongs to vetti"),
    Later(r"hrIR", "hrI", when="ta tavat", rule="8.2.56", why="DCS hrIta 16:0"),
    Later(r"vizPur", "sPur sPul", rule="8.3.76", why="DCS visPurat 39:1"),
    Later(r"pariRizW", "sTA", rule="8.4.18", why="DCS parinizWita 35:1"),
    Later(r"viRy|viRi", "as", rule="8.4.18", why="DCS pravinyaset 8:0"),
    Later(r"aDiyat", "i", when="at", rule="6.4.77", why="DCS aDIyat 33:0"),
    Later(r"(?<!N)[gk]tvA$|mastvA|(?<!M)zwvA", "BaYj raYj majj naS", when="tva", rule="6.4.32", why="DCS BaNktvA 29:2"),
    Later(r"(spar|kar|sar|mar|tar|dar)[kzp][zwt]", "spfS kfz sfp mfS tfp dfp", when="tum tavya tr", rule="6.1.59",
          why="DCS sprazwum 22:0, krazwum 13:0", weight=2),
    Later(r"vahya", "vah", when="ya_gerundive", rule="3.1.102", why="DCS vAhya 18:0",
          note=Bi(hi="केवल “सवारी, गाड़ी” के अर्थ में।", en="Only in the sense “vehicle”.")),
    Later(r"up[aA]sk[iIa]r|pr[ai]t[iy]a?sk[iIa]r", "kF", rule="6.1.140", why="DCS upakIrRa 11:0"),
    Later(r"DO[tv]", "DAv", when="tva", rule="7.2.56", why="DCS DAvitvA 9:0"),
    Later(r"KAy", "Kan", when="lat lan lot vidhilin ya_passive ya_absolutive", rule="6.4.43", why="DCS KanyamAna 9:0"),
    Later(r"[sz]ahit", "sah", when="ta tavat tva tum tavya tr", rule="7.2.48", why="DCS vizoQum 5:0"),
    Later(r"[mdnshD][ro]?[uoei]h[iI]t", "druh muh snih snuh", when="tva tum tavya tr", rule="7.2.45"),
    Later(r"^apal", "ay", note=_ONE_ROOT, why="DCS palAyata 12:2; note 04 §7 has apalAyata from Whitney 1087c"),
    Later(r"vAj|vIvaj", "vA", rule="7.3.38", note=_FANNING, why="Kashika: vAjayati only of fanning"),
    Later(r"lA(ya$|t)", "lI", rule="6.1.51"),
    Later(r"lAyay|lAyi", "lI", rule="7.2.115"),
    Later(r"lIn|lAl", "lI", rule="7.3.39", weight=2, note=Bi(hi="केवल घी जैसी चिकनी वस्तु पिघलाने के अर्थ में।", en="Only of melting ghee and other fats.")),
    Later(r"[pv]Akya|[jt]ogya|yogya|Bogya|[rs][eo][gk]ya|Aggya", when="ya_gerundive", rule="7.3.52",
          why="DCS vAcya 388, pAcya 136, yojya 372, none with a guttural"),
]


@lru_cache(maxsize=None)
def _compiled() -> tuple[tuple[re.Pattern[str], frozenset[str], frozenset[str], Later], ...]:
    return tuple((re.compile(row.find), frozenset(row.roots.split()), frozenset(row.when.split()), row) for row in LATER)


def _spelling_twin(text: str) -> str:
    """The same word with every nasal written as anusvara: sandarSate and saMdarSate are one word."""
    return re.sub(r"[NYRnm](?=[kKgGNcCjJYwWqQRtTdDpPbB])", "M", text)


def _stop_dropped(text: str, others: tuple[str, ...]) -> bool:
    """runDe beside rundDe: a stop may drop between a nasal and a stop of the same kind (8.4.65)."""
    return any(len(o) == len(text) + 1 and re.sub(r"(?<=n)[td](?=[tTdD])", "", o) == text for o in others)


def _stop_doubled(text: str, others: tuple[str, ...]) -> bool:
    """jagdDa beside jagDa, piRqQi beside piRQi: here the short spelling is the one in use (Kashika 8.4.65)."""
    return any(len(o) == len(text) - 1 and re.sub(r"(?<=g)d(?=D)|(?<=R)q(?=Q)", "", text) == o for o in others)


@dataclass(frozen=True)
class Ranked:
    text: str
    status: Literal["usual", "permitted", "rare"]
    rule: str = ""
    note: Bi | None = None


# The perfect with a helping verb: note 04 §3 finds -Asa commonest in the parasmaipada; the atmanepada has -cakre.
_HELPERS = {"P": ("AmAs", "AYcak", "AmbaBU"), "A": ("AYcak", "AmAs", "AmbaBU")}


def _helper(text: str, pada: str) -> int:
    return next((n for n, h in enumerate(_HELPERS[pada], 1) if h in text), 0)


def _short_twin(text: str, others: tuple[str, ...]) -> bool:
    """cakara beside cakAra: in "I did" the vowel may stay short (7.1.91)."""
    return any(o.count("A") > text.count("A") and o.replace("A", "a") == text.replace("A", "a") for o in others)


def rank(texts: tuple[str, ...], root: str, when: str, *, m_first: bool = True, pada: str = "P",
         behind: tuple[str, ...] = (), behind_rule: str = "", behind_note: Bi | None = None) -> tuple[Ranked, ...]:
    """Order the forms of one cell, the usual one first. `when` is a tense or a krt name.

    `m_first`: write saMgacCati before saNgacCati (prefixes); inside a word caNkramyate comes first.
    `behind`: forms the caller knows to be second choices, with the rule that allows them.
    """
    if len(texts) == 1:
        return (Ranked(texts[0], "usual"),)
    found = []
    for i, text in enumerate(texts):
        rows = [row for pattern, roots, whens, row in _compiled()
                if (not roots or root in roots) and (not whens or when in whens) and pattern.search(text)]
        weight = sum(row.weight for row in rows)
        rule, note = (rows[0].rule, next((r.note for r in rows if r.note), None)) if rows else ("", None)
        if when == "lit" and (helper := _helper(text, pada)):
            weight, rule = weight + helper, rule or "3.1.40"
        if when == "lit" and _short_twin(text, texts):
            weight, rule = weight + 1, rule or "7.1.91"
        if text in behind:
            weight, rule, note = weight + 5, rule or behind_rule, note or behind_note
        rare = any(row.status == "rare" for row in rows)
        if _stop_dropped(text, texts) or _stop_doubled(text, texts):
            weight, rule = weight + 1, rule or "8.4.65"
        if any(o != text and _spelling_twin(o) == _spelling_twin(text) and (o.count("M") > text.count("M")) == m_first
               for o in texts):
            weight, rule, note = weight + 1, rule or "8.4.59", note or _SPELLING
        found.append((weight, i, Ranked(text, "rare" if rare else "permitted", rule, note)))
    found.sort(key=lambda x: x[:2])
    best = found[0]
    first = Ranked(best[2].text, "usual")
    return first, *(r for _, _, r in found[1:])
