"""Words that the sound rules alone cannot decide, each group with its rule.

Everything is in SLP1 and in pause form (punaH, not punar). Sources: notes 02 sections 2-7, with the examples of the
Kashika under each sutra (ashtadhyayi.com data). `starts` lists hold the first letters of the second word, so that
every inflected form is covered.
"""

from __future__ import annotations

# ---------------------------------------------------------------- final r or s? (8.2.66; notes 02 section 4)

R_FINAL = frozenset(
    "punaH prAtaH antaH ahaH dvAH vAH UDaH ajAgaH gIH pUH DUH catuH "
    "pitaH mAtaH BrAtaH duhitaH jAmAtaH".split()             # vocatives of -f stems; others need the flag
)
R_OR_S = frozenset({"svaH"})                                 # svar "heaven" or sva "own"
AHAN = frozenset({"ahan", "ahaH"})
AHAN_O = ("rUpa", "rAtr", "raTantara")                       # ahorAtra (8.2.68 with varttika)
R_BEFORE_PATI = frozenset({"ahaH", "gIH", "DUH"})            # aharpati or ahaHpati (8.2.70)

# ---------------------------------------------------------------- words that do not merge (1.1.11-19, 6.1.125)

ADAS_DUALS = frozenset({"amI", "amU"})                       # 1.1.12
VOWEL_PARTICLES = frozenset({"i", "u"})                      # 1.1.14; a, A, e, o only with the flag
O_PARTICLES = frozenset({"aho", "aTo", "utAho", "Aho", "no", "mo", "ho"})   # 1.1.15
BHO = frozenset({"BoH", "BagoH", "aGoH"})                    # 8.3.17
SAH = frozenset({"saH", "ezaH"})                             # 6.1.132
EVA_E = frozenset({"kva", "iha", "adya"})                    # kveva "where, I wonder" (6.1.94, varttika)
TIMES = frozenset({"dviH", "triH", "catuH"})                 # "twice", 8.3.43
LONG_IN_PAUSE = {"gir": "gIH", "pur": "pUH", "Dur": "DUH", "ASis": "ASIH", "sajus": "sajUH"}    # 8.2.76: gIrvARa, ASIrvAda
IS_US = frozenset("sarpiH yajuH haviH DanuH jyotiH barhiH cakzuH AyuH vapuH".split())   # 8.3.44

# ---------------------------------------------------------------- whole pairs with a result of their own

# (first, second) -> (joined, rule). The second is matched at its beginning.
COMPOUND_PAIRS: dict[tuple[str, str], tuple[str, str]] = {
    ("akza", "UhinI"): ("akzOhiRI", "6.1.89"), ("sva", "Ira"): ("svEra", "6.1.89"), ("sva", "Irin"): ("svErin", "6.1.89"),
    ("Saka", "anDu"): ("SakanDu", "6.1.94"), ("karka", "anDu"): ("karkanDu", "6.1.94"), ("kula", "awA"): ("kulawA", "6.1.94"),
    ("sIman", "anta"): ("sImanta", "6.1.94"), ("manaH", "IzA"): ("manIzA", "6.1.94"), ("patat", "aYjali"): ("pataYjali", "6.1.94"),
    ("sAra", "aNga"): ("sAraNga", "6.1.94"),
    ("kaH", "kaH"): ("kaskaH", "8.3.48"), ("BAH", "kar"): ("BAskar", "8.3.48"), ("ahaH", "kar"): ("ahaskar", "8.3.48"),
    ("SunaH", "karRa"): ("SunaskarRa", "8.3.48"), ("BrAtuH", "putra"): ("BrAtuzputra", "8.3.48"),
    ("ayaH", "kAnta"): ("ayaskAnta", "8.3.48"), ("ayaH", "kARqa"): ("ayaskARqa", "8.3.48"), ("medaH", "piRqa"): ("medaspiRqa", "8.3.48"),
    ("sadyaH", "kAla"): ("sadyaskAla", "8.3.48"), ("vAcaH", "pati"): ("vAcaspati", "8.3.53"),
    ("bfhat", "pati"): ("bfhaspati", "6.1.157"), ("vanaH", "pati"): ("vanaspati", "6.1.157"), ("vana", "pati"): ("vanaspati", "6.1.157"),
    ("tat", "kara"): ("taskara", "6.1.157"), ("prAya", "citta"): ("prAyaScitta", "6.1.157"),
    ("go", "pada"): ("gozpada", "6.1.145"), ("zaw", "daSa"): ("zoqaSa", "6.3.109"),
    ("eka", "daSa"): ("ekAdaSa", "6.3.109"), ("viSva", "nara"): ("viSvAnara", "6.3.129"),
    ("go", "akza"): ("gavAkza", "6.1.123"), ("go", "indra"): ("gavendra", "6.1.124"),
    ("yuDi", "sTira"): ("yuDizWira", "8.3.95"), ("agni", "stoma"): ("agnizwoma", "8.3.82"), ("agni", "stut"): ("agnizwut", "8.3.82"),
    ("mAtf", "svas"): ("mAtfzvas", "8.3.84"), ("pitf", "svas"): ("pitfzvas", "8.3.84"), ("aNguli", "saNga"): ("aNgulizaNga", "8.3.80"),
    ("hari", "sena"): ("harizeRa", "8.3.99"), ("vAri", "sena"): ("vArizeRa", "8.3.99"), ("su", "sAman"): ("suzAman", "8.3.98"),
    ("tri", "stuB"): ("trizwuB", "8.3.98"),
    ("go", "sTa"): ("gozWa", "8.3.97"), ("BUmi", "sTa"): ("BUmizWa", "8.3.97"), ("dvi", "sTa"): ("dvizWa", "8.3.97"),
    ("tri", "sTa"): ("trizWa", "8.3.97"), ("ku", "sTa"): ("kuzWa", "8.3.97"), ("agni", "sTa"): ("agnizWa", "8.3.97"),
    ("rAma", "ayana"): ("rAmAyaRa", "8.4.3"), ("nAra", "ayana"): ("nArAyaRa", "8.4.3"), ("nArA", "ayana"): ("nArAyaRa", "8.4.3"),
    ("uttara", "ayana"): ("uttarAyaRa", "8.4.3"), ("para", "ayana"): ("parAyaRa", "8.4.3"), ("agni", "soma"): ("agnIzoma", "6.3.27"),
    ("dru", "nasa"): ("druRasa", "8.4.3"), ("SUrpa", "naKA"): ("SUrpaRaKA", "8.4.3"),
}
# In these the ordinary result is a different, equally good word, and stands beside the special one.
ALSO_ORDINARY = frozenset({("tat", "kara"), ("vana", "pati"), ("go", "pada"),
                           ("BUmi", "sTa"), ("dvi", "sTa"), ("tri", "sTa"), ("hari", "sena"), ("vAri", "sena")})

# ---------------------------------------------------------------- compounds

FTA_RNA = {"pra", "vatsatara", "kambala", "vasana", "fRa", "daSa"}                       # prArRa (6.1.89, varttika)
KEEPS_S = ("kAr", "kar", "kft", "kfti", "kAm", "kaMs", "kumB", "pAtr", "kuS", "karRI")   # ayaskAra (8.3.46)
SUFFIXES_KEEP_S = frozenset({"pASa", "kalpa", "ka", "kAmya"})                            # yaSaskalpa (8.3.38-39)
INDECLINABLE_H = frozenset("punaH antaH prAtaH svaH SvaH muhuH uccEH nIcEH SanEH ahaH gIH pUH DUH dvAH vAH".split())
PADA_KEEPS_S = frozenset({"aDaH", "SiraH"})                                              # aDaspada (8.3.47)
VANA_ALWAYS = frozenset("puragA miSrakA siDrakA SArikA kowarA agre pra niH antaH Sara ikzu plakza Amra kArzya Kadira pIyUkzA".split())   # 8.4.4-5
VANA_EITHER = frozenset("dUrvA mUrvA SirIza badarI".split())                             # 8.4.6

# ---------------------------------------------------------------- prefixes (1.4.58-59, and gati words 1.4.60-78)

PREFIXES = tuple("pra parA apa sam anu ava niH duH vi A ni aDi api ati su ut aBi prati pari upa".split())
GATI = tuple("antaH namaH puraH tiraH AviH prAduH bahiH".split())
N_TRIGGERS = frozenset({"pra", "parA", "pari", "niH", "antaH"})                          # 8.4.14; duH: 8.4.14 varttika, Whitney 192a disagrees

KR = ("kar", "kAr", "kur", "kf", "cakAr", "cakr", "cakf", "cikIr", "kriy", "akar", "akur", "akAr", "akf")   # forms of kf "do"
ETI = ("eti", "ezi", "emi", "etu", "etA", "etavy", "etum", "ezyat", "ezyA", "ezyant", "ezyas", "ezyaT", "eD")       # 6.1.89
PRA_VRDDHI_WORDS = frozenset({"Uha", "UhaH", "Uham", "eza", "ezaH", "ezam", "ezya", "ezyaH", "ezyam"})
NO_RETROFLEX_N = ("nard", "nAw", "nAT", "nAD", "nand", "nakk", "nfty", "nart", "nft", "nazw", "nazwa", "naNkz")   # 8.4.14, 8.4.36, 6.1.65
NI_ROOTS = ("gad", "nad", "pat", "pad", "dad", "daD", "dAsy", "DAsy", "dAy", "DAy", "dAn", "DAn", "Di", "hit", "mim", "may", "sy", "han",
            "yA", "vA", "drA", "psA", "vap", "vah", "SAm", "cin", "deg", "DA", "dA")      # 8.4.17
OPTIONAL_NI = ("niMs", "nikz", "nind")                                                     # 8.4.33
KRT_N_BARRED = ("BA", "Bav", "BAv", "pav", "pAv", "kam", "kAm", "gam", "gAm", "pyA", "vep")   # 8.4.34

# Roots whose s turns after a prefix in i or u, by the letters their forms begin with. (8.3.65-70)
S_ROOTS: tuple[tuple[str, frozenset[str] | None, str], ...] = tuple(
    (start, prefixes, rule)
    for starts, prefixes, rule in (
        ("suno sunu sunv suv sya syat syant stO stav stu sto sTA sTi sTe sTI senay seD "
         "sidD sizeD siYc sic sik siz sec sek saj saYj sakt saNg svaj svaYj svaNg sTO sTu", None, "8.3.65"),
        ("sId sadan sadat sadya sAd sann sats sasAd sed", frozenset({"ni", "vi", "pari", "aBi", "anu", "su", "aDi", "ati", "api"}), "8.3.66"),
        ("stamB staBn staB stabD", None, "8.3.67"),
        ("sev sita sIv syU sahat sahan sahya sahe sahi sAh soQ skar skAr skf skur", frozenset({"pari", "ni", "vi"}), "8.3.70"),
    )
    for start in starts.split()
)
S_OPTIONAL = ("syand", "sajj")                               # 8.3.72; sajj is another root than saYj
S_UNCHANGED = frozenset({("prati", "stabD"), ("ni", "stabD")})   # 8.3.114
