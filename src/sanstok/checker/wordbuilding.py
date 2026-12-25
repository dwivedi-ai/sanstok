"""Single faults of word building that beginners make all the time, each from a rule card: mahatrAja, nfpatyA, yaTASaktiH,
sOndaryatA, tatvam, gamati. The form that was meant is known at once, so nothing has to be guessed.
"""

from __future__ import annotations

from dataclasses import replace

from .. import corpus, dictionary, forms, sandhi
from ..contracts import Bi
from ..text import sounds
from .finding import Finding, Repair, one
from .morph import conjugate, reform
from .say import explained, with_words
from .words import R, W, entry_count, entry_genders, readings

_ESTABLISHED = 20                                            # uses in old texts after which nobody should be asked about a form


def known_fault(w: W) -> Finding | None:
    for look in (_great, _king, _lord, _as_far_as, _double_abstract, _learning, _misspelt, _having_drunk, _one_for_two, _that_one, _having_strength, _quality, _they_give, _we_do, _mother):
        if found := look(w):
            return found
    return None


def _ask(w: W, form: str, say: Bi, rules: tuple[str, ...], level: str = "check", weight: int = 90) -> Finding:
    return Finding(
        "form.word-building", level, w.i, with_words("{w}: क्या {f} कहना था?", "{w}: did you mean {f}?", w=w.text, f=form),
        [with_words("{w} किन टुकड़ों से बना है?", "Which parts is {w} made of?", w=w.text)], explained(say, *rules), rules, [Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=form), (one(w, form),))], confidence=0.93 if level == "error" else 0.8, weight=weight)


def _great(w: W) -> Finding | None:
    """mahatrAjaH: in a compound of description mahat becomes mahA (6.3.46)."""
    for shape in ("mahat", "mahad", "mahAn"):
        rest = w.text.removeprefix(shape)
        if rest.startswith(("tam", "tar", "tv", "tA")):
            return None                                      # mahattama "greatest", mahattva "greatness" are no compounds
        if rest != w.text and len(rest) > 3 and not w.any(lambda r: r.source == "forms" and not r.members) and any(r.source == "forms" and r.nominal for r in readings("mahA" + rest)):
            return _ask(w, "mahA" + rest, with_words("{a} समास के पहले भाग में {b} बन जाता है।", "At the front of a compound {a} becomes {b}.", a="mahat", b="mahA"), ("6.3.46", "compound.karmadharaya"), "check" if shape == "mahad" else "error", 99)
    return None


def _king(w: W) -> Finding | None:
    """mahArAjYaH: at the end of such a compound rAjan is declined like rAma (5.4.91)."""
    if w.top is None or not w.known or not (w.top.members and w.top.lemma == "rAjan" or w.top.lemma.endswith(("hArAjan", "DirAjan"))) or not w.top.case:
        return None
    head = next((w.text[: -len(f)] for f in reform("", replace(w.top, lemma="rAjan", entry="rAjan.n", krt="", verb=None, members=0), case=w.top.case) if w.text.endswith(f)), None)
    entry = next((e for e in dictionary.by_lemma("rAja") if e.nominal), None)
    if not head or entry is None:
        return None
    made = [f.text.slp1 for f in forms.decline_cell(entry.nominal, "m", w.top.case, w.top.number)]
    return _ask(w, head + made[0], with_words("ऐसे समास के अंत में {a} का रूप {b} जैसा चलता है।", "At the end of such a compound {a} is declined like {b}.", a="rAjan", b="rAma"), ("5.4.91",)) if made and head + made[0] != w.text else None


_KIN = {"mAt": "mAtA", "pit": "pitA", "BrAt": "BrAtA", "duhit": "duhitA", "svas": "svasA", "jAmAt": "jAmAtA"}
_LIKE_LATA = {"Am": (2, 1), "ayA": (3, 1), "AyE": (4, 1), "AyAH": (6, 1), "AyAm": (7, 1), "AH": (1, 3), "ABiH": (3, 3), "Asu": (7, 3), "asya": (6, 1), "ena": (3, 1), "Aya": (4, 1)}


def _mother(w: W) -> Finding | None:
    """mAtAm for mAtaram: the word is mAtf, and only its nominative sounds like latA."""
    for base, name in _KIN.items():
        cell = _LIKE_LATA.get(w.text.removeprefix(base)) if w.text.startswith(base) else None
        if cell is None or corpus.form_count(w.text) >= _ESTABLISHED:
            continue
        model = next((r for r in readings(name) if r.lemma.endswith("f") and r.nominal and r.case == 1 and r.number == 1), None)
        good = reform(name, model, case=cell[0], number=cell[1]) if model else None
        if good and good[0] != w.text:
            return _ask(w, good[0], with_words("{a} का मूल शब्द ऋ से समाप्त होता है। उसके रूप लता या राम जैसे नहीं चलते: {f}।", "The stem behind {a} ends in ṛ, so it is not declined like latā or rāma: {f}.", a=name, f=good[0]), ("noun.r",))
    return None


_PATI = {"patyA": 3, "patye": 4, "patyuH": 6, "patyO": 7}


def _lord(w: W) -> Finding | None:
    """nfpatyA: pati alone is irregular, at the end of a compound it is declined like kavi (1.4.8)."""
    ending = next((e for e in _PATI if w.text.endswith(e) and len(w.text) > len(e) + 1), None)
    if ending is None or w.any(lambda r: r.source == "forms" and not r.members and not r.lemma.endswith("pati")):
        return None
    head = w.text[: -len(ending)]
    entry = next((e for e in dictionary.by_lemma("kavi") if e.nominal and e.pos == "n"), None)
    if entry is None or not any(r.lemma.endswith("pati") for r in readings(head + "patiH")):
        return None
    made = forms.decline_cell(entry.nominal, "m", _PATI[ending], 1)[0].text.slp1.replace("kav", "pat", 1).replace("R", "n")
    return _ask(w, head + made, with_words("{a} अकेला हो तो {x}, पर समास के अंत में {f}।", "{a} by itself makes {x}; at the end of a compound it is {f}.", a="pati", x=ending, f=head + made), ("noun.pati",))


def _as_far_as(w: W) -> Finding | None:
    """yaTASaktiH: such a compound never changes and has no visarga."""
    bare = w.text.rstrip("H")
    if bare == w.text or not w.text.startswith(("yaTA", "prati", "anu", "upa")) or w.known:
        return None
    if not any(r.pos == "ind" and r.source == "forms" for r in readings(bare)):
        return None
    return _ask(w, bare, with_words("{f} जैसा समास अव्यय है: उसका रूप कभी नहीं बदलता।", "A compound like {f} never changes its form.", f=bare), ("compound.avyayibhava",), "check" if w.text.startswith("yaTA") else "error")   # yaTA viDiH, "as the rule is", may be printed together


def _own_entry(r: R) -> bool:
    """Not so for words made from another: pAtratA is filed under pAtra, bAlikA under bAlaka."""
    return r.entry.split(".")[0] == r.lemma


def _double_abstract(w: W) -> Finding | None:
    """sOndaryatA: sOndarya is already the quality."""
    base, ending = w.text[:-2], w.text[-2:]
    if ending != "tA" or not base.endswith("ya") or any(r.source == "forms" and _own_entry(r) and not r.members and not r.krt for r in w.rs):
        return None
    if not any(e.pos == "n" and e.nominal and e.nominal.genders == ["n"] for e in dictionary.by_lemma(base)):
        return None
    return _ask(w, base + "m", with_words("{b} का अर्थ ही वह गुण है। “-ता” दोबारा नहीं लगता।", "{b} already names the quality. A second -tā is not needed.", b=base + "m"), ("hindi.abstract",))


def _learning(w: W) -> Finding | None:
    """vidvAnatA for vidvattA: -tA goes on the stem, not on the nominative."""
    for wrong, right in (("mahAnatA", "mahattA"), ("vAnatA", "vattA"), ("mAnatA", "mattA")):
        form = w.text.removesuffix(wrong) + right
        if w.text.endswith(wrong) and (not w.known or w.text == wrong) and any(r.source in ("forms", "kosha") for r in readings(form)):
            return _ask(w, form, with_words("“-ता” मूल शब्द में लगता है, प्रथमा वाले रूप में नहीं: {f}।", "-tā goes on the base of the word, not on its nominative: {f}.", f=form), ("hindi.abstract",))
    return None


def _having_drunk(w: W) -> Finding | None:
    """pAtvA is from pA "protect"; "having drunk" is pItvA."""
    if w.text != "pAtvA":
        return None
    return _ask(w, "pItvA", with_words("{a} का अर्थ है “बचाकर”। “पीकर” के लिए {b} है।", "{a} means “having protected”. For “having drunk” it is {b}.", a="pAtvA", b="pItvA"), ("voice.absolutive",))


_MISSPELT = {"kfpyA": "kfpayA", "kfpyAH": "kfpayA", "ArSIvAdaH": "ASIrvAdaH", "ArSIvAdam": "ASIrvAdam"}   # CSU guide, p. 38


def _misspelt(w: W) -> Finding | None:
    form = _MISSPELT.get(w.text)
    if form is None or corpus.form_count(w.text) >= _ESTABLISHED:
        return None
    return _ask(w, form, with_words("इस शब्द का सही रूप {f} है।", "The right spelling is {f}.", f=form), ("script.letters",))


_DOUBLED = {"tatva": "tattva", "mahatva": "mahattva", "satva": "sattva", "ujvala": "ujjvala"}


def _one_for_two(w: W) -> Finding | None:
    """tatvam for tattvam."""
    for short, right in _DOUBLED.items():
        if w.text.startswith(short):
            form = right + w.text[len(short):]
            if any(r.source == "forms" for r in readings(form)):
                return _ask(w, form, with_words("{f} में वही व्यंजन दो बार है। पुरानी किताबों में एक वाला रूप भी छपा मिलता है।", "{f} has the same consonant twice. Old books also print it with one.", f=form), ("script.doubling",), "suggestion")
    return None


_PRONOUN_AS_NOUN = {"tAya": "tasmE", "sarvAya": "sarvasmE", "anyAya": "anyasmE", "yAya": "yasmE", "sarvAt": "sarvasmAt", "anyAt": "anyasmAt", "sarvARAm": "sarvezAm", "anyAnAm": "anyezAm"}


def _that_one(w: W) -> Finding | None:
    """tAya for tasmE: pronouns have endings of their own."""
    form = _PRONOUN_AS_NOUN.get(w.text)
    if form is None or corpus.form_count(w.text) >= _ESTABLISHED:
        return None
    return _ask(w, form, with_words("सर्वनाम के अंत {x} जैसे शब्दों से अलग हैं।", "Pronouns have endings of their own, unlike words such as {x}.", x="rAma"), ("pron.sarva",) if w.text[0] in "sa" else ("pron.tad",))


def _having_strength(w: W) -> Finding | None:
    """balamAn for balavAn: after a the ending is -vat (8.2.9)."""
    for wrong, right in (("amAn", "avAn"), ("amantam", "avantam"), ("amantaH", "avantaH"), ("amatA", "avatA"), ("amataH", "avataH")):
        base = w.text.removesuffix(wrong)
        if base != w.text and any(e.count for e in dictionary.by_lemma(base + "avat")) and not w.any(lambda r: r.source == "forms" and not r.members and entry_count(r.entry) > 5):
            return _ask(w, base + right, with_words("“अ” से समाप्त होने वाले शब्द के बाद “-वत्” लगता है, “-मत्” नहीं।", "After a word in -a the ending is -vat, not -mat.", ), ("word.having",))
    return None


def _quality(w: W) -> Finding | None:
    """laGutvaH: words in -tva are neuter."""
    if not w.text.endswith("tvaH") or w.text.endswith("kftvaH") or len(w.text) < 6 or w.any(lambda r: r.source == "forms" and bool(r.entry) and not r.members):
        return None
    return _ask(w, w.text[:-1] + "m", with_words("“-त्व” वाले शब्द नपुंसकलिंग होते हैं: {f}।", "Words in -tva are neuter: {f}.", f=w.text[:-1] + "m"), ("word.tva",))


_NO_N = {"dadanti": "dadati", "daDanti": "daDati", "juhvanti": "juhvati", "biByanti": "biByati", "jAgranti": "jAgrati", "SAsanti": "SAsati"}


_WEAK = {"karomaH": "kurmaH", "karovaH": "kurvaH", "karotaH": "kurutaH", "karoTaH": "kuruTaH", "karoTa": "kuruTa", "karonti": "kurvanti"}


def _we_do(w: W) -> Finding | None:
    """karomaH for kurmaH: karo- only in the singular."""
    found = _weak(w.text)
    return _ask(w, found[0], found[1], (found[2],)) if found else None


def _weak(word: str) -> tuple[str, Bi, str] | None:
    form = _WEAK.get(word)
    return (form, with_words("{k} केवल एकवचन में आता है: {a}; आगे {f}।", "{k} is for the singular only: {a}; otherwise {f}.", k="karo", a="karomi", f=form), "verb.irregular") if form else None


def _they_give(w: W) -> Finding | None:
    """dadanti for dadati: "they" without an n."""
    form = _NO_N.get(w.text)
    return _ask(w, form, with_words("इस क्रिया में “वे” वाले रूप में {n} नहीं आता: {f}।", "This verb has no {n} in the “they” form: {f}.", n="n", f=form), ("verb.irregular",)) if form else None


def other_gender(w: W) -> Finding | None:
    """mitraH "friend", PalAH: the dictionary has the word in another gender only."""
    if not w.is_nominal or not w.known or w.top.krt or w.top.members or w.top.pos != "n" or corpus.form_count(w.text) >= _ESTABLISHED:
        return None
    if not _own_entry(w.top):
        return None
    allowed = entry_genders(w.top.entry)
    if not allowed or any(not r.krt and r.nominal and r.gender in entry_genders(r.entry) for r in w.rs):
        return None
    good = reform(w.text, replace(w.top, gender=allowed[0]))
    return _ask(w, good[0], with_words("शब्दकोश में {l} का लिंग दूसरा है।", "In the dictionary {l} has another gender.", l=w.top.lemma), ("gender.dictionary",)) if good else None


# ------------------------------------------------------------------ faults that the reader takes for two words

_CHANGED = {"gam": "gam.v1", "dfS": "dfS.v1", "sad": "sad.v1", "pracC": "pracC.v6", "yam": "yam.v1", "sTA": "sTA.v1"}
_ENDINGS = {"Ami": (1, 1), "asi": (2, 1), "ati": (3, 1), "AvaH": (1, 2), "aTaH": (2, 2), "ataH": (3, 2), "AmaH": (1, 3), "aTa": (2, 3), "anti": (3, 3)}
_IN_AN = ("rAjan", "Atman", "nAman", "karman", "janman", "brahman")


def glued_fault(whole: str) -> tuple[str, Bi, str] | None:
    """The form that was meant, why, and the rule."""
    return _somebodys(whole) or _kings_man(whole) or _root_as_present(whole) or _weak(whole)


def _somebodys(word: str) -> tuple[str, Bi, str] | None:
    """kaScitasya for kasyacit: kaH changes and -cit stays."""
    rest = word.removeprefix("kaScit")
    cells = {"asya": (6, 1), "ena": (3, 1), "am": (2, 1), "Aya": (4, 1), "e": (7, 1), "smE": (4, 1), "smin": (7, 1)}
    if rest == word or rest not in cells:
        return None
    spec = next(e.nominal for e in dictionary.by_lemma("kim") if e.nominal)
    form = sandhi.join(forms.decline_cell(spec, "m", *cells[rest])[0].text.slp1, "cit")[0].text.replace(" ", "")
    return form, with_words("{a} में बीच का {b} बदलता है और {c} वैसा ही रहता है: {f}।", "In {a} the {b} in it changes and {c} stays as it is: {f}.", a="kaScit", b="kaH", c="cit", f=form), "pron.tad"


def _kings_man(word: str) -> tuple[str, Bi, str] | None:
    """rAjanpuruzaH: a stem in -an loses its n at the front of a compound (8.2.7)."""
    stem = next((x for x in _IN_AN if word.startswith(x)), None)
    rest = word.removeprefix(stem) if stem else ""
    if len(rest) < 4 or rest[0] not in sounds.CONSONANTS or not any(r.source == "forms" and r.nominal and not r.members for r in readings(rest)):
        return None
    return stem[:-1] + rest, with_words("समास के पहले भाग में {a} का {n} हट जाता है।", "At the front of a compound {a} drops its {n}.", a=stem, n="n"), "compound.general"


def _root_as_present(word: str) -> tuple[str, Bi, str] | None:
    """gamati for gacCati: these verbs have another shape in the present."""
    for name, entry in _CHANGED.items():
        slot = _ENDINGS.get(word.removeprefix(name)) if word.startswith(name) else None
        found = dictionary.get(entry) if slot else None
        if found is None or found.verb is None:
            continue
        made = conjugate(R(name, entry, "v", "", 0, slot[1], slot[0], "lat", "active", "P", "", "", "", 0.5, "forms", found.verb, 0))
        if made and made[0] != word:
            return made[0], with_words("वर्तमान में {a} का रूप बदल जाता है: {f}।", "In the present {a} changes its shape: {f}.", a=name, f=made[0]), "verb.changed-present"
    return None
