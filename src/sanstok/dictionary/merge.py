"""From source rows to words: one `Word` per real word, with its senses in a sensible order.

Rows are first grouped by family (noun, adjective, verb ...) and spelling. Inside a group, rows that share a
meaning become one word; rows that share none stay apart as homonyms: `kara` "hand" and `kara` "ray, tax".
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace

from ..text import normalize
from . import keys
from .prefixes import usual
from .records import RawSense, Row, VerbKey
from .verbs import ALWAYS_SAN, WITH_PREFIX, Listing, Roots, classes, headword, resolve

PRONOUNS = {"asmad", "yuzmad", "tad", "etad", "idam", "adas", "yad", "kim", "enad", "tyad", "Bavat", "sarva", "viSva", "anya", "anyatara",
            "itara", "katara", "katama", "yatara", "yatama", "tatara", "tatama", "ekatara", "ekatama", "uBa", "uBaya", "sva", "kaScit",
            "kaScana"}
NUMERALS = {"eka": "mfn", "dvi": "mfn", "tri": "mfn", "catur": "mfn", "paYcan": "mfn", "zaz": "mfn", "saptan": "mfn", "azwan": "mfn",
            "navan": "mfn", "daSan": "mfn", "ekAdaSan": "mfn", "dvAdaSan": "mfn", "trayodaSan": "mfn", "caturdaSan": "mfn",
            "paYcadaSan": "mfn", "zoqaSan": "mfn", "saptadaSan": "mfn", "azwAdaSan": "mfn", "navadaSan": "mfn", "viMSati": "f",
            "triMSat": "f", "catvAriMSat": "f", "paYcASat": "f", "zazwi": "f", "saptati": "f", "aSIti": "f", "navati": "f", "Sata": "n",
            "sahasra": "n", "kati": "mfn"}
SAME_WORD = {"mad": "asmad", "tvad": "yuzmad", "ka": "kim"}          # what the corpus calls some pronouns
PLURAL_ONLY = {("ap", "f")}                                           # note 03: ap "water" has only a plural
_GENERIC = re.compile(r"^(?:a )?(?:kind|species|sort|particular|class|name|n) (?:of )?|^name$")
_NAME_SENSE = re.compile(r"^(?:\([^)]*\) )?(?:a |an )?(?:name|epithet|proper name)s? of (?!a (?:plant|metre|particular|kind|measure|disease|section|sacrifice|"
                         r"tree|bird|fish|gem|month|day|number|Sāman|weapon|verse|weight|class|part|muscle|stone|musical))", re.I)
_ORDER = {"glosses": 0, "dcs": 1, "wiktionary": 2, "ashtadhyayi": 3, "vaidya": 4, "indian_names": 5}


@dataclass(slots=True)
class Word:
    lemma: str
    pos: str
    rows: list[Row] = field(default_factory=list)
    verb: VerbKey | None = None
    listing: Listing | None = None
    genders: list[str] = field(default_factory=list)
    terms: set[str] = field(default_factory=set)
    senses: list[RawSense] = field(default_factory=list)
    id: str = ""
    feminine: str = ""
    hindi: list[str] = field(default_factory=list)          # Hindi that a source gives without saying for which meaning
    given: list[RawSense] = field(default_factory=list)     # senses of content/meanings, for a word that is not in content/glosses

    @property
    def core(self) -> Row | None:
        return next((r for r in self.rows if r.src == "glosses"), None)

    @property
    def own(self) -> list[RawSense]:
        """The senses that we have written ourselves."""
        return [*(self.core.senses if self.core else ()), *self.given]

    @property
    def tagged(self) -> int:
        return sum(r.count for r in self.rows if r.src == "dcs")

    def add(self, row: Row) -> None:
        self.rows.append(row)
        self.genders += [g for g in row.genders if g not in self.genders]
        self.terms |= terms(row)


def gloss_terms(en: str) -> set[str]:
    out = {keys.english(p) for p in re.split(r"[,;:]", re.sub(r"\([^)]*\)", "", en))}
    return {t for t in out if t and not _GENERIC.match(t)}


def terms(row: Row) -> set[str]:
    out: set[str] = set()
    for s in row.senses:
        out |= gloss_terms(s.en)
        out |= {keys.english(t) for t in s.terms}
    return out


def _tokens(words: set[str]) -> set[str]:
    return {w for t in words for w in t.split() if len(w) > 3}


def _overlap(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    exact = len(a & b)
    return exact + 0.25 * len((_tokens(a) & _tokens(b)) - (a & b))


_WORD = re.compile(r"[^\W\d_]+")
_IAST = re.compile("[āīūṛṝḷṃṁḥṅñṭḍṇśṣ]")


def english_words(rows: Iterable[Row]) -> set[str]:
    """Words that the meanings use again and again, so that a scrap without any of them can be told from a meaning."""
    seen = Counter(w for r in rows for s in r.senses for w in set(_WORD.findall(s.en)) if w.isascii() and w.islower())
    return {w for w, n in seen.items() if n >= 8}


def is_scrap(en: str, english: set[str]) -> bool:
    """A piece of Sanskrit where a meaning should stand: "ṣaṇṇāṃ sādhikārāṇāṃ rājaputrāṇāṃ ...", "nīla-dūrvā".

    Names ("Brahmā, Viṣṇu"), pointers ("= rājāvarta") and anything in Devanagari stay: a reader can use them.
    """
    if re.search(r"=|->|[\u0900-\u097f]", en):
        return False
    words = _WORD.findall(re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", en))
    return (len(words) > 1 and any(_IAST.search(w) for w in words)
            and not any(w[0].isupper() or w in english or (w.isascii() and w.endswith("ing")) for w in words))


_EMPTY = frozenset("kind sort species variety particular name with from that which this their also into upon over under being having made used like".split())


def _words_of(row: Row) -> set[str]:
    """Every telling word of the meanings: "a kind of rice" and "a sort of rice (sown in May)" share rice."""
    return {w for s in row.senses for w in re.findall(r"[a-z]{4,}", s.en.lower())} - _EMPTY


# ---------------------------------------------------------------- nouns, adjectives, particles

def _usual_end(ind: str) -> str:
    """kvacid, samantataH: the word list writes some indeclinables as they stand before another word. Here kvacit, samantatas."""
    if ind.endswith(("cid", "ced")):
        return f"{ind[:-1]}t"
    return f"{ind[:-1]}s" if len(ind) > 5 and ind.endswith(("taH", "SaH", "EH", "tvaH")) else ind


def normalise(row: Row) -> None:
    """Closed classes are the same words in every source, whatever the source calls them."""
    if row.pos == "num" and f"{row.lemma}n" in NUMERALS:                    # nava "nine", as some write navan
        row.lemma = f"{row.lemma}n"
    if row.pos == "pron" and row.lemma in SAME_WORD:
        row.lemma = SAME_WORD[row.lemma]
    if row.src != "glosses" and row.pos == "ind" and (usual := _usual_end(row.lemma)) != row.lemma:
        row.spelled, row.lemma = row.lemma, usual
    if row.src == "glosses" or row.pos not in ("adj", "pron", "num", "n") and row.ref not in RESPELLED:
        return
    if row.src in ("dcs", "wiktionary") and row.ref in RESPELLED:
        row.spelled, row.lemma = row.lemma, RESPELLED[row.ref]
    elif not row.spelled and (usual := keys.usual_stem(row.lemma)) != row.lemma:
        row.spelled, row.lemma = row.lemma, usual
    if row.lemma in PRONOUNS and row.pos in ("adj", "pron"):
        row.pos = "pron"
    elif row.lemma in NUMERALS and (row.pos != "n" or NUMERALS[row.lemma] != "mfn"):
        row.pos, row.genders = "num", tuple(NUMERALS[row.lemma])
    elif row.pos in ("pron", "num"):
        row.pos = "adj"
    if row.pos == "n" and (row.lemma, "f") in PLURAL_ONLY and "water" in terms(row):
        row.genders, row.only_number = ("f",), 3


# Rows of the DCS word list, by number, and of Wiktionary, by page. RESPELLED: another spelling of a word, vfTak "in vain", atIsAra;
# the masculine daMzwra, "tusk" like the usual daMzwrA; uB, niH; kadala.
RESPELLED = {"141599": "vfTA", "7314": "atisAra", "दंष्ट्र": "daMzwrA", "कदल": "kadalI", "170620": "uBa", "169772": "nis"}
# JOINED: a second row for a word that is there already in the other gender or in other words -> the row it belongs to, "glosses" for
# our own entry. The last two are rows of Wiktionary, by the beginning of their meaning. AgnIDra (the priest, his place) and
# dAtf (giver, giving) stay two.
JOINED = {
    "141598": "glosses", "141599": "glosses",            # vfTA
    "44136": "glosses", "64468": "glosses",              # namaskAra, yAdfSa
    "170620": "glosses", "52168": "glosses", "167010": "glosses",                    # uB, ced, kadAcid
    "75316": "75566", "174635": "135368", "137434": "137432",                        # vasu, kzatra, muni (also a land named after a sage)
    "1467": "1464", "125491": "125490", "2199": "2198",  # kadala, golaka, kambu
    "Wife of Kashyapa": "146784", "name of a mountain (forming": "130027",          # diti, ganDamAdana
}
_NAMES = {"146784"}                                                        # Diti, "wife of Kashyapa"


def nominals(rows: Iterable[Row], pos_of: dict[str, set[str]]) -> list[Word]:
    """`pos_of` holds the part of speech our own words have, so that eka is a numeral in every source if it is one there."""
    groups: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for row in rows:
        normalise(row)
        ours = pos_of.get(row.lemma, set())
        if row.src != "glosses" and row.pos in ("adj", "pron", "num") and row.pos not in ours and len(ours & {"adj", "pron", "num"}) == 1:
            row.pos = (ours & {"adj", "pron", "num"}).pop()
        groups[row.family, keys.fold(row.lemma)].append(row)
    words: list[Word] = []
    for group in groups.values():
        # Of two DCS words spelled alike the one that means what ours means comes first: pIta "yellow" before pIta "drunk".
        mine = set().union(*(terms(r) for r in group if r.src == "glosses"))
        words += _cluster(sorted(group, key=lambda r: (_ORDER[r.src], bool(mine) and _overlap(terms(r), mine) == 0, -r.count, -len(r.senses))))
    return words


def _cluster(rows: list[Row]) -> list[Word]:
    words: list[Word] = []
    for row in rows:
        best = _match(row, words)
        if best is None:
            best = Word(row.lemma, row.pos)
            words.append(best)
        best.add(row)
    return words


def _match(row: Row, words: list[Word]) -> Word | None:
    """The word this row belongs to, or None when it is a word of its own."""
    if row.src == "glosses" or not words:
        return None
    target = JOINED.get(row.ref) if row.src == "dcs" else next((t for start, t in JOINED.items() if row.senses and row.senses[0].en.startswith(start)), None)
    if target and (home := next((w for w in words if any(target in (r.src, r.ref) for r in w.rows)), None)):
        return home
    mine = terms(row)
    scored = []
    for w in words:
        shared = _overlap(mine, w.terms)
        same_gender = not row.genders or not w.genders or bool(set(row.genders) & set(w.genders))
        scored.append((shared + 0.5 * same_gender, same_gender, shared, w))
    _, same_gender, shared, best = max(scored, key=lambda x: x[0])
    inflected = row.pos in ("n", "name")
    if shared >= 1 or (shared > 0 and same_gender):
        # The same meaning in another gender is one word with two genders only if a source prints them together.
        return best if same_gender or row.src != "dcs" or shared >= 2 else None
    if not inflected and row.src != "dcs":
        return best
    if row.src == "dcs":
        ours = [w for w in words if w.core and not any(r.src == "dcs" for r in w.rows)]
        fits = [w for w in ours if not inflected or set(row.genders) & set(w.genders)]
        if len(fits) == 1 and (not inflected or row.count > 20 or _words_of(row) & _words_of(fits[0].core)):
            return fits[0]
        return best if same_gender and not mine else None
    fits = [w for w in words if not row.genders or set(row.genders) & set(w.genders)]
    return fits[0] if len(fits) == 1 else None


# ---------------------------------------------------------------- verbs

def _root_key(key: VerbKey) -> VerbKey:
    return key._replace(root=key.root.replace("x", "f").replace("cC", "C"))


def _listing_groups(roots: Roots, order: dict[str, int]) -> dict[tuple[str, int], list[list[Listing]]]:
    """Listings of the Dhatupatha with one spelling and class, grouped by meaning, the usual one first."""
    out: dict[tuple[str, int], list[list[Listing]]] = defaultdict(list)
    for one in sorted(roots.listings, key=lambda x: (order.get(x.upadesha, 99), not x.common, x.code)):
        groups = out[_root_key(VerbKey(one.root, one.gana))[:2]]
        # gup: gopAyati (gupU~) and jugupsate (gupa~\\) are two verbs, however near their meanings are.
        apart = one.gana == 1 and one.root in ALWAYS_SAN
        home = next((g for g in groups if g[0].upadesha == one.upadesha or
                     not apart and (g[0].terms & one.terms or not one.terms or not g[0].terms)), None)
        if home is None:
            groups.append([one])
        else:
            home.append(one)
    return out


def verbs(core: list[Row], dcs: list[Row], wiktionary: list[Row], dhatu: list[Row], roots: Roots,
          order: dict[str, int]) -> tuple[list[Word], list[tuple[Row, str]]]:
    """All verbs, and the rows for which no root could be found (they become words without forms)."""
    groups = _listing_groups(roots, order)
    words: dict[tuple[VerbKey, str], Word] = {}
    unresolved: list[tuple[Row, str]] = []
    settled: set[tuple[str, tuple[str, ...]]] = set()
    commonest: dict[tuple[str, tuple[str, ...]], tuple[VerbKey, Listing | None]] = {}
    by_code = {one.code: (key, i) for key, gs in groups.items() for i, g in enumerate(gs) for one in g}

    def place(key: VerbKey, listing: Listing | None, row: Row) -> None:
        """The first listing of a spelling is the plain word; further ones are homonyms and need their code in the key."""
        plain = _root_key(key)
        found = groups.get(plain[:2], [])
        if listing and listing.code in by_code:
            i = by_code[listing.code][1]
        else:                                               # no listing named: the one that our own word has, else the usual one
            i = next((n for n, g in enumerate(found) if any(roots.is_ours(x) for x in g)), 0)
        if row.upadesha:
            i = next((n for n, g in enumerate(found) if any(x.upadesha == row.upadesha for x in g)), 0)
        code = "" if i == 0 else found[i][0].code
        word = words.get((plain, code))
        if word is None:
            chosen = found[i][0] if found else None
            if row.upadesha and found:
                chosen = next((x for x in found[i] if x.upadesha == row.upadesha), chosen)
            if row.src in ("glosses", "dcs"):
                lemma = headword(key, row, chosen)
            else:
                lemma = re.sub(r"a?t[ie]$", "", row.lemma) if key.derived else usual(key.prefixes, key.root, chosen.upadesha if chosen else "")
            word = words[plain, code] = Word(normalize(lemma), "v", verb=key, listing=chosen)
        word.add(row)

    for row in core:
        if row.verb:
            place(row.verb, None, row)
    for row in dhatu:
        if row.verb and not row.verb.prefixes and (home := by_code.get(row.ref)):
            place(VerbKey(row.verb.root, row.verb.gana), groups[home[0]][home[1]][0], row)
    for row in sorted(dcs, key=lambda r: (bool(r.parts), -r.count)):
        found = resolve(row, roots)
        if found.key is None:
            unresolved.append((row, found.why))
            continue
        if not found.key.derived:                           # the rows come by use
            commonest.setdefault((found.key.root, found.key.prefixes), (found.key, found.listing))
            if row.ref in roots.settled:
                settled.add((found.key.root, found.key.prefixes))
        if not row.parts and not found.key.derived:
            roots.weight[found.key.root, found.key.gana] += row.count
        place(found.key, found.listing, row)
    listed = {w.verb for w in words.values()}
    for row in dhatu:                                       # what a prefix makes of a root; the first listing speaks for the spelling
        if row.verb and row.verb.prefixes and (home := by_code.get(row.ref.split()[0])) and home[1] == 0:
            key, listing = row.verb, groups[home[0]][0][0]
            if key not in listed and (key.root, key.prefixes) in settled:       # apa-rAD: the list has it under class 5
                key, listing = commonest[key.root, key.prefixes]
            place(key, listing, row)
    for row in wiktionary:
        hit = _wiktionary_verb(row, roots)
        if hit is None:
            unresolved.append((row, "root not in the Dhatupatha"))
        else:
            key, listing = hit
            place(key, listing, row)
    return list(words.values()), unresolved


def _wiktionary_verb(row: Row, roots: Roots) -> tuple[VerbKey, Listing | None] | None:
    """Wiktionary files a verb under 'he goes', and names the root; class numbers there are not always right."""
    assert row.verb is not None
    from .prefixes import split_group
    root, gana, prefixes, _ = row.verb
    meaning = frozenset(w for s in row.senses[:3] for w in re.findall(r"[a-z]+", s.en.lower()))
    stem = re.sub(r"a?t[ie]$", "", row.lemma)
    if gana and stem.endswith("ay"):
        options = roots.options(stem)
    else:
        options = [o for o in roots.options(root) if not o[1]]
        if gana and not prefixes and not row.lemma.startswith(root[:1]):
            for cut in range(len(row.lemma) - 2, 0, -1):
                if (group := split_group(row.lemma[:cut])) and row.lemma[cut:cut + 1] in (root[:1], "z" if root[:1] == "s" else root[:1]):
                    prefixes = group
                    break
            else:
                return None
    if not options:
        return None
    # rizyati stays with riz of class 4 when the texts or our own words have that verb.
    options = [o for o in options if gana and o[0].gana == gana and (roots.is_ours(o[0]) or roots.weight.get((o[0].root, gana), 0))] or options
    best = roots.choose(options, {gana} if gana else set(), meaning, meaning, stem.endswith("ay") and gana != 0, bool(prefixes))
    if best is None:
        return None
    one, derived = best
    if prefixes and (used := WITH_PREFIX.get((one.root, one.gana))):
        one = next(x for x in roots.by_name[one.root] if x.gana == used)
    return VerbKey(one.root, one.gana, prefixes, derived), one


# ---------------------------------------------------------------- senses

def settle_genders(words: Iterable[Word]) -> None:
    """A source that writes "mf" beside a noun means two nouns: masculine in -a, feminine in -A or -I. Give each stem its own gender."""
    nouns: dict[str, list[Word]] = defaultdict(list)
    for w in words:
        if w.pos in ("n", "name") and w.core is None:
            nouns[w.lemma].append(w)
    for w in (w for found in nouns.values() for w in found):
        last = w.lemma[-1]
        if last in "AI" and "f" in w.genders:
            w.genders = ["f"]
        elif last in "AI" and w.genders == ["n"]:                 # no neuter ends so
            w.genders = []
        elif last == "a" and "f" in w.genders:
            w.feminine = _feminine_partner(w, nouns)
            if not w.feminine:
                w.genders = [g for g in w.genders if g != "f"]


def _feminine_partner(w: Word, nouns: dict[str, list[Word]]) -> str:
    """The feminine in -A or -I that means the same, if a source lists it."""
    mine = {t for s in w.senses for t in gloss_terms(s.en)}
    for ending in "AI":
        for other in nouns.get(w.lemma[:-1] + ending, []):
            if "f" in other.genders and mine & {t for s in other.senses for t in gloss_terms(s.en)}:
                return other.lemma
    return ""


_INTIMATE = re.compile(r"\b(?:sex|sexual\w*|copulat\w*|ejaculat\w*|fart|semen|penis|vulva|vagina|genitalia)\b")


def _late(s: RawSense, plain: bool) -> bool:
    """Terms of a science; and what the tagged medical and erotic texts add to everyday words ("fart" to vAyu, "wind").
    `plain`: that is what the word means above all, as with SiSna."""
    return s.usage == "technical" or not plain and s.where == "tagged senses" and bool(_INTIMATE.search(s.en))


def order_senses(word: Word) -> None:
    """Our own senses first; then what the texts use most; then the rest in the order of the sources."""
    core = word.own
    listed = [s for r in word.rows if r.src == "dcs" for s in r.senses]
    listed.sort(key=lambda s: -s.count)
    others = [s for r in word.rows if r.src == "wiktionary" for s in r.senses if s.usage != "vedic"]
    vedic = [s for r in word.rows if r.src == "wiktionary" for s in r.senses if s.usage == "vedic"]
    roots = [s for r in word.rows if r.src == "ashtadhyayi" for s in r.senses]
    used, unused = [s for s in listed if s.count], [s for s in listed if not s.count]
    out = [_copy(s) for s in core]
    plain = bool(listed and listed[0].count and _INTIMATE.search(listed[0].en))
    everyday = [s for s in (*used, *others, *unused) if not _late(s, plain)]
    technical = [s for s in (*used, *others, *unused) if _late(s, plain)]
    pointers = [s for s in everyday if s.en.startswith("=")]              # "= bhīṣaṇa" tells a learner nothing
    everyday = [s for s in everyday if not s.en.startswith("=")]
    for s in [*everyday, *roots, *technical, *pointers, *vedic]:
        _absorb(out, s)
    word.hindi = [s.hi for s in out if not s.en]
    word.senses = [s for s in out if s.en] or out


def _absorb(out: list[RawSense], new: RawSense) -> None:
    """Add a sense, or fold it into one that already says the same. A list of glosses keeps only what is new in it."""
    if not new.en:
        if new.hi:
            out.append(_copy(new))
        return
    if (repeated := repeats(new, out)) is not None:
        _strengthen(repeated, new)
        repeated.terms += tuple(gloss_terms(new.en))
        return
    mine = gloss_terms(new.en)
    pieces = [] if re.search(r"[(:=]", new.en) else [p.strip() for p in new.en.split(",")]
    home = None
    for old in out:
        theirs = gloss_terms(old.en)
        first = keys.english(re.split(r"[,;:]", new.en)[0])
        if (mine and mine <= theirs) or (first and first in theirs and len(mine & theirs) * 2 >= len(mine)) or _alike(mine, theirs):
            _strengthen(old, new)
            return
        if shared := {keys.english(p) for p in pieces} & theirs:
            home = home or old
            pieces = [p for p in pieces if keys.english(p) not in shared]
    added = _copy(new)
    if home is not None:
        if pieces and new.hi:                                              # Hindi for ten meanings at once is not the Hindi of one of them
            out.append(RawSense("", new.hi))
        _strengthen(home, replace(new, hi="") if pieces else new)
        added.en, added.examples, added.count = ", ".join(pieces), (), 0
        added.hi = added.hi_by = ""
    if added.en:
        out.append(added)


def says_the_same(new: RawSense, have: list[RawSense]) -> RawSense | None:
    """The sense that already gives every Hindi or every English gloss of a line of ours, or begins with the same word in both languages."""
    def pieces(text: str, key: Callable[[str], str]) -> list[str]:
        return [key(p) for p in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", text)) if p.strip()]

    en, hi = pieces(new.en, keys.english), pieces(new.hi, keys.hindi)
    for s in have:
        their_en, their_hi = pieces(s.en, keys.english), pieces(s.hi, keys.hindi)
        if en and set(en) <= set(their_en) or hi and set(hi) <= set(their_hi) or (en[:1], hi[:1]) == (their_en[:1], their_hi[:1]) and en and hi:
            return s
    return None


def repeats(new: RawSense, senses: list[RawSense]) -> RawSense | None:
    """The sense of our own that already says this in other words: at least half of the glosses are ours."""
    mine = gloss_terms(new.en)
    ours = [s for s in senses if s.id]
    said = set().union(*(gloss_terms(s.en) for s in ours)) if ours else set()
    if not mine or len(mine & said) * 2 < len(mine):
        return None
    return max(ours, key=lambda s: len(mine & gloss_terms(s.en)))


def _alike(a: set[str], b: set[str]) -> bool:
    """Long definitions that differ in a word or two."""
    x, y = _tokens(a), _tokens(b)
    return len(x) >= 3 and len(x & y) / len(x | y) >= 0.7


def _strengthen(old: RawSense, new: RawSense) -> None:
    old.count = max(old.count, new.count)
    old.terms += new.terms
    old.examples = old.examples or new.examples
    if new.hi and not old.hi:
        old.hi, old.hi_by = new.hi, new.hi_by


def _copy(s: RawSense) -> RawSense:
    return replace(s)


def is_name(word: Word) -> bool:
    if word.pos != "n" or word.core:
        return word.pos == "name"
    listed = [s.en for r in word.rows for s in r.senses if s.en]
    named = [e for e in listed if _NAME_SENSE.match(e)]
    return bool(listed) and (len(named) == len(listed) or all(r.pos == "name" for r in word.rows) or any(r.ref in _NAMES for r in word.rows))


# ---------------------------------------------------------------- ids

def base_id(word: Word) -> str:
    if word.verb:
        prefixes = ("Srad" if p == "Srat" else p for p in word.verb.prefixes)
        return normalize("-".join((*prefixes, word.verb.root))) + f".v{word.verb.gana}"
    if word.pos == "v":                                   # no root known: a verb made from a noun, or one missing from the Dhatupatha
        seen = classes(word.rows[0].klass) - {10} or {10}
        return f"{word.lemma}.v{10 if word.lemma.endswith('y') else min(seen)}"
    return f"{word.lemma}.{word.pos}"


_KIND = {"": 0, "causative": 1, "desiderative": 2, "intensive": 3}


def give_ids(words: list[Word], taken: Iterable[str] = (), kept: dict[str, str] | None = None) -> None:
    """Stable ids: ours as written; the others in an order that depends only on the sources. The commonest gets the bare id.

    An id never comes to mean another word: `taken` are old ids that now lead elsewhere, `kept` (number in the DCS list -> id)
    holds on to an id when a new or changed word would push its owner to another number."""
    kept = kept or {}
    used = {*taken, *kept.values()}
    groups: dict[str, list[Word]] = defaultdict(list)
    for w in words:
        if w.core:
            w.id = w.core.id
            used.add(w.id)
        elif pinned := next((kept[r.ref] for r in w.rows if r.src == "dcs" and r.ref in kept), None):
            w.id = pinned
        else:
            groups[base_id(w)].append(w)
    for base, group in groups.items():
        group.sort(key=lambda w: (_KIND[w.verb.derived] if w.verb else 0, -w.tagged, _ORDER[w.rows[0].src], -len(w.senses), w.rows[0].ref))
        n = 1
        for w in group:
            if w.verb and w.verb.derived and n == 1:
                n = 2                                    # the bare id is the plain verb, even when no source lists it
            while (candidate := base if n == 1 else f"{base}.{n}") in used:
                n += 1
            w.id = candidate
            used.add(candidate)
