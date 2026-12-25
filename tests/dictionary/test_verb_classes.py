"""The table a learner sees is made from the class of the verb, so the class has to make the forms that stand in the texts."""

import json
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from importlib.resources import files

import pytest

from sanstok import dictionary, paths
from sanstok.contracts import VerbSpec

TENSES = ("lat", "lan", "lot", "vidhilin")
ENOUGH = 5                                         # forms in the third person


def _table():
    """Rows of verb_classes.tsv under the heading they stand under."""
    out, heading = defaultdict(list), ""
    for line in files("sanstok.dictionary.sources").joinpath("verb_classes.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("# ----"):
            heading = line.removeprefix("# ---- ").split(",")[0].split(":")[0]
        elif line[0] != "#":
            out[heading].append(line.split("\t"))
    return out


def test_the_table_is_well_formed():
    rows = [r for listed in _table().values() for r in listed]
    assert len(rows) > 100 and all(len(r) == 5 and r[0].isdigit() and r[4].strip() for r in rows)
    assert [ref for ref, n in Counter(r[0] for r in rows).items() if n > 1] == []


@pytest.fixture(scope="module")
def used():
    """Spelling of a verb -> its forms in the third person of the present system, active, with their number in the corpus."""
    path = paths.data_dir() / "corpus.db"
    if not path.exists():
        pytest.skip("data/corpus.db is not built")
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    place = {}
    for i, raw in db.execute("SELECT id, features FROM feats"):
        f = json.loads(raw)
        if f.get("pos") == "v" and f.get("lakara") in TENSES and f.get("voice", "active") == "active" and f.get("person") == 3:
            place[i] = f["lakara"], f["number"]
    out = defaultdict(Counter)
    for lemma, form, feats, n in db.execute(f"""SELECT lemma.slp1, form.slp1, feats, form_count.n FROM form_count JOIN lemma ON lemma.id = form_count.lemma
            JOIN form ON form.id = form_count.form WHERE lemma.pos = 'v' AND feats IN ({",".join(map(str, place))})"""):
        out[lemma][(*place[feats], form)] += n
    return {lemma: c for lemma, c in out.items() if c.total() >= ENOUGH}


@lru_cache(maxsize=None)
def _made(root, gana, upadesha, prefixes):
    from sanstok import forms
    from sanstok.corpus.spelling import key
    out = set()
    for padas in ([], ["P"], ["A"]):                # the voice may be the other one; that is no question of the class
        verb = VerbSpec(root=root, gana=gana, upadesha=upadesha, prefixes=list(prefixes), padas=padas)
        for lakara in TENSES:
            for number in (1, 2, 3):
                try:
                    out |= {(lakara, number, key(f.text.slp1, None)) for f in forms.conjugate_cell(verb, lakara, 3, number)}
                except (ValueError, KeyError):
                    pass
    return out


def test_no_verb_stands_under_a_class_that_another_beats(used):
    """The rule of verb_classes.tsv, counted again: no other class of the root makes one and a half times as many forms."""
    from sanstok.corpus.spelling import key
    from sanstok.forms import analyse_verb_root
    stays = {r[1] for heading, rows in _table().items() if not heading.startswith("By the counts") for r in rows}
    wrong, seen = {}, 0
    for lemma, forms_used in used.items():
        entries = [e for e in dictionary.by_lemma(lemma) if e.verb and e.verb.gana != 10 and not e.verb.derived]
        if not entries or lemma in stays:
            continue
        seen += 1
        counted = Counter()
        for (lakara, number, form), n in forms_used.items():
            counted[lakara, number, key(form, None)] += n
        mine = set().union(*(_made(e.verb.root, e.verb.gana, e.verb.upadesha, tuple(e.verb.prefixes)) for e in entries))
        own = sum(n for f, n in counted.items() if f in mine)
        if own >= 0.6 * counted.total():
            continue
        classes = {(e.verb.root, e.verb.gana) for e in entries}
        for root in {e.verb.root for e in entries}:
            for one in analyse_verb_root(root):
                if one.gana != 10 and (root, one.gana) not in classes:
                    made = _made(root, one.gana, one.upadesha, tuple(entries[0].verb.prefixes))
                    if (other := sum(n for f, n in counted.items() if f in made)) > 1.5 * own:
                        wrong[lemma] = (f"{root}.v{one.gana}", other, [e.id for e in entries], own)
    assert seen > 1500
    assert wrong == {}


@pytest.mark.parametrize(("lemma", "entry_id", "third"), [
    ("Bf", "Bf.v3", "biBarti"), ("vf", "vf.v5", "vfRoti"), ("buD", "buD.v4", "buDyate"), ("nibuD", "ni-buD.v1", "niboDati"), ("tfp", "tfp.v4", "tfpyati"),
    ("BraMS", "BraMS.v4", "BraSyati"), ("Acam", "A-cam.v1", "AcAmati"), ("Akfz", "A-kfz.v1", "Akarzati"), ("mfz", "mfz.v4", "mfzyati"),
    ("aparAD", "apa-rAD.v4", "aparADyati"), ("apAs", "apa-as.v4", "apAsyati"), ("kzi", "kzi.v5", "kziRoti"), ("kzuB", "kzuB.v4", "kzuByati"),
    ("riz", "riz.v4", "rizyati"), ("Kid", "Kid.v4", "Kidyate"), ("paritap", "pari-tap.v4", "paritapyate"), ("prAR", "pra-an.v2", "prARiti"),
    ("nu", "nu.v2", "nOti"), ("udgF", "ud-gF.v6", "udgirati"), ("vizwamB", "vi-stamB.v9", "vizwaBnAti"), ("sajj", "sajj.v1", "sajjate"),
    ("pramI", "pra-mI.v4", "pramIyate"), ("vyfD", "vi-fD.v4", "vyfDyati"),
])
def test_verbs_that_a_reader_reported(lemma, entry_id, third):
    from sanstok import forms
    entry = dictionary.get(entry_id)
    assert entry.id == entry_id
    assert third in [f.text.slp1 for f in forms.conjugate_cell(entry.verb, "lat", 3, 1)]
    assert entry_id in [e.id for e in dictionary.by_lemma(lemma)]


def test_the_commoner_class_comes_first():
    assert [h.entry.id for h in dictionary.search("Bf").hits][0] == "Bf.v3"
    assert dictionary.get("Bf.v3").count > 1000 > dictionary.get("Bf.v1").count
    assert dictionary.get("buD.v4").count > 1000 and dictionary.get("vf.v5").count > 300 and dictionary.get("vf.v9").count > 800


def test_what_a_prefix_means_stands_under_the_class_in_use():
    """The root list explains pari-tap, apa-rAD and A-kfz under another class than the texts have."""
    for old, new in (("pari-tap.v1", "pari-tap.v4"), ("apa-rAD.v5", "apa-rAD.v4"), ("A-kfz.v6", "A-kfz.v1"), ("anu-tap.v1", "anu-tap.v4")):
        assert dictionary.get(old).id == new
