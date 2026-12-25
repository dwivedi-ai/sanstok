"""Words made straight from a root that are not finite verbs: participles, "to be done", "having done", "to do", nouns.

`stems` gives every permitted stem (or finished word, for the indeclinables), the usual one first.
"""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from ..contracts import Bi, Features, Form, Krt, NominalSpec, RuleRef, VerbSpec, sa
from . import engine, finite, voice
from .corrections import LONG_TOO, VOWELS, Ranked, added, dropped, rank
from .engine import Verb, natva

# Krt name in our contracts -> suffixes in Vidyut, the likelier first.
SUFFIXES: dict[str, tuple[str, ...]] = {
    "ta": ("kta",), "tavat": ("ktavatu",), "at": ("Satf",), "ana": ("SAnac",), "tavya": ("tavya",), "aniya": ("anIyar",),
    "ya_gerundive": ("kyap", "yat", "Ryat"), "tva": ("ktvA",), "ya_absolutive": ("ktvA",), "tum": ("tumun",),
    "ana_noun": ("lyuw",), "ti_noun": ("ktin",), "a_noun": ("GaY", "ac", "ap"), "tr": ("tfc",), "aka": ("Rvul",),
    "in_agent": ("Rini",),
}
RULES = {"ta": "3.2.102", "tavat": "3.2.102", "at": "3.2.124", "ana": "3.2.124", "ya_passive": "3.2.124",
         "syat": "3.3.14", "syamana": "3.3.14", "tavya": "3.1.96", "aniya": "3.1.96", "ya_gerundive": "3.1.124",
         "tva": "3.4.21", "ya_absolutive": "7.1.37", "tum": "3.3.10", "ana_noun": "3.3.115", "ti_noun": "3.3.94",
         "a_noun": "3.3.18", "tr": "3.1.133", "aka": "3.1.133", "in_agent": "3.2.78"}
INDECLINABLE = ("tva", "ya_absolutive", "tum")
_PADA = {"at": "P", "syat": "P", "ana": "A", "syamana": "A"}
_SUFFIX_RULE = {"kyap": "3.1.109", "yat": "3.1.97", "Ryat": "3.1.124", "GaY": "3.3.18", "ac": "3.3.56", "ap": "3.3.57"}

# Roots whose usual gerundive is not the first of kyap, yat, Ryat: kArya beside kftya (3.1.120).
_RYAT_FIRST = ("kf", "Bf", "gup")
_UNSURE = Bi(hi="नियम से यह रूप बनता है, पर हमारे कोश में नहीं मिला। लिखने से पहले “-अन” वाला रूप सोचिए।",
             en="The rule allows this form, but our word list does not have it. The noun in -ana is safer.")


# ------------------------------------------------------------------ stems

def _from_present(verb: Verb, krt: str) -> tuple[str, ...]:
    """gamyate -> gamyamAna, karizyati -> karizyat, karizyate -> karizyamARa, laBate -> laBamAna."""
    lakara, kind, pada = {"ya_passive": ("lat", "passive", "A"), "syat": ("lrt", "active", "P"),
                          "syamana": ("lrt", "active", "A"), "ana": ("lat", "active", "A")}[krt]
    found = []
    for r in finite.forms(verb, lakara, 3, 1, kind, pada):
        if krt == "syat":
            found.append(r.text[:-2] + "t")
        elif r.text.endswith("ate"):
            found.append(natva(r.text[:-2] + "mAna"))
    return tuple(found)


def _texts(verb: Verb, krt: str) -> tuple[tuple[str, str], ...]:
    """(stem, sutra) in Vidyut's order."""
    if krt in ("ya_passive", "syat", "syamana"):
        return tuple((t, RULES[krt]) for t in _from_present(verb, krt))
    suffixes = SUFFIXES[krt]
    if krt == "ya_gerundive" and verb.root.name in _RYAT_FIRST:
        suffixes = ("Ryat", "kyap", "yat")
    if krt == "a_noun" and verb.root.name[-1] in "iIuUfFeEo" and not verb.derived:
        suffixes = ("ac", "ap", "GaY") if verb.root.name[-1] in "iI" else ("ap", "GaY")      # caya 3.3.56, stava 3.3.57
    elif krt == "a_noun":
        suffixes = ("GaY", "ap")                                       # -ac on other roots names the doer (3.1.134)
    out: dict[str, str] = {}
    for suffix in suffixes:
        for text in finite.spelled(verb, engine.krdanta(verb, suffix), krt):
            if suffix != "kyap" or not text.endswith("A"):             # vidyA, SayyA, kftyA are nouns
                out.setdefault(text, _SUFFIX_RULE.get(suffix, RULES[krt]) if len(suffixes) > 1 else RULES[krt])
    if krt == "ana" and not out:
        out = {t: RULES[krt] for t in _from_present(verb, krt)}
    return tuple(out.items())


def _with_prefix(verb: Verb, stem: str, named: bool = False) -> str:
    """A stem that Vidyut lacks, joined to the prefixes the way a stem it has is joined. `named`: the rule names this prefix."""
    if not verb.prefixes:
        return stem
    bare, whole = engine.krdanta(replace(verb, prefixes=()), "kta"), engine.krdanta(verb, "kta")
    joined = next((w[:-len(b)] + stem for w in whole for b in bare if w.endswith(b)), "")
    alike = named or any(w.endswith(b[1:]) for w in whole for b in bare)    # niziDita beside siDita; not prastIma beside styAna
    if not joined and alike and stem[0] not in VOWELS:
        before = engine.before(verb)[0]
        joined = before + ("z" if any(w.startswith(before + "z") for w in whole) else stem[0]) + stem[1:]
    return joined.replace("istabD", "izwabD")                              # vi + stabDa = vizwabDa, 8.3.67


_STRONG = {"a": "A", "i": "e", "u": "o", "f": "ar"}


def _weaker(text: str, others: tuple[str, ...]) -> bool:
    """taqita beside tAqita, puzita beside pozita: without the causative-like suffix of class 10."""
    return any(text[:i] + _STRONG[c] + text[i + 1:] in others for i, c in enumerate(text) if c in _STRONG)


@lru_cache(maxsize=16384)
def stems(verb: Verb, krt: Krt) -> tuple[Ranked, ...]:
    if krt in _PADA:
        tense = "lat" if krt in ("at", "ana") else "lrt"
        if _PADA[krt] not in {c.pada for c in voice.in_tense(verb, tense) if c.listed}:
            return ()
    if (krt == "tva") == bool(verb.prefixes) and krt in ("tva", "ya_absolutive"):
        return ()
    rules = {t: rule for t, rule in _texts(verb, krt) if not dropped(t, verb.root.name, krt)}
    if not rules:
        return ()
    order = tuple(rules)
    behind: tuple[str, ...] = ()
    if verb.root.gana == 10 or verb.derived == "causative":
        behind = tuple(t for t in order if finite.lacks_ay(t, order, krt) or _weaker(t, order) and verb.root.name not in LONG_TOO)
        if krt in ("ta", "tavat"):                                              # vaYcita before vakta
            whole = {s + "ita" + krt.removeprefix("ta") for s in finite.before_ay(verb)}
            behind += tuple(t for t in order if t not in whole | set(behind)) if whole & set(order) else ()
    ranked = rank(order, verb.root.name, krt, m_first=finite.m_first(verb), behind=behind, behind_rule="3.1.25")
    return _add_known(verb, krt, tuple(replace(r, rule=r.rule or rules[r.text]) for r in ranked))


def _add_known(verb: Verb, krt: str, ranked: tuple[Ranked, ...]) -> tuple[Ranked, ...]:
    """Put in the stems of `corrections.ADDED`."""
    ending = "vat" if krt == "tavat" else ""
    prefix = verb.prefixes[-1] if verb.prefixes else ""
    for extra in added(verb.root.name, verb.root.gana, verb.derived, "ta" if krt == "tavat" else krt, prefix):
        text = _with_prefix(verb, extra.stem, named=bool(extra.after))
        if not text:
            continue
        new = Ranked(text + ending, "usual" if extra.first else "permitted", extra.rule, extra.note)
        rest = tuple(r for r in ranked if r.text != new.text and not (extra.instead and r.text.endswith(extra.instead + ending)))
        if extra.first or not rest:
            rest = tuple(replace(r, status="permitted" if r.status == "usual" else r.status) for r in rest)
            ranked = (replace(new, status="usual"), *rest)
        else:
            ranked = (*rest[:1], new, *rest[1:])
    return ranked


# ------------------------------------------------------------------ nouns that people really use

@lru_cache(maxsize=1)
def _known_nouns() -> frozenset[str]:
    return frozenset(Path(__file__).with_name("nouns.txt").read_text().split())


def is_known_noun(stem: str) -> bool:
    """Is this noun in -a or -ti in the word list of the Digital Corpus of Sanskrit?"""
    return stem in _known_nouns()


# ------------------------------------------------------------------ public

def nonfinite(spec: VerbSpec, krt: Krt) -> list[Form]:
    """Every permitted word or stem of this kind, the usual one first. Empty where the kind does not exist for the verb:
    -tvA with a prefix, -ya without one, -at for a verb with atmanepada only."""
    verb = finite.verb_of(spec)
    derived = "intensive" if verb.derived.startswith("intensive") else verb.derived
    pos = "ind" if krt in INDECLINABLE else "n" if krt.endswith("_noun") else "adj"
    features = Features(pos=pos, krt=krt, derived=derived,
                        voice={"ta": None, "tavat": "active", "at": "active", "ana": "active", "ya_passive": "passive"}.get(krt))
    out = []
    for r in stems(verb, krt):
        status, note = r.status, r.note
        if krt in ("ti_noun", "a_noun") and not is_known_noun(r.text):
            status, note = "rare", note or _UNSURE
        out.append(Form(text=sa(r.text), features=features, status=status, rules=[RuleRef(id=r.rule)] if r.rule else [], note=note))
    if krt in ("ti_noun", "a_noun"):
        out.sort(key=lambda f: f.status == "rare")
    return out


# ------------------------------------------------------------------ declinable stems

def _present_class(verb: Verb) -> str:
    """How -at declines, in the terms of `sanstok.forms.nominal`: gacCantI, tudatI or tudantI, kurvatI, dadat."""
    gana, name = verb.root.gana, verb.root.name
    if verb.derived:
        return "at_redup" if verb.derived == "intensive P" else "at"
    if gana == 3 or (gana == 2 and name in ("jakz", "jAgf", "daridrA", "cakAs", "SAs", "dIDI", "vevI")):
        return "at_redup"
    if gana == 6 or (gana == 2 and name.endswith("A")):
        return "at_both"
    if name == "Sru":
        return "at_weak"
    return "at" if gana in (1, 4, 10) else "at_weak"


def nominal_spec(verb: Verb, krt: Krt, stem: str) -> NominalSpec:
    """How to decline the stem."""
    if krt == "ti_noun":
        return NominalSpec(stem=stem, pos="n", genders=["f"])
    if krt == "ana_noun":
        return NominalSpec(stem=stem, pos="n", genders=["n"])
    if krt == "a_noun":
        return NominalSpec(stem=stem, pos="n", genders=["m"])
    klass = {"tavat": "mat", "at": _present_class(verb), "syat": "at_both", "tr": "f_agent", "in_agent": "in"}.get(krt, "a")
    if stem.endswith("vas"):
        klass = "vas"
    return NominalSpec(stem=stem, pos="adj", genders=["m", "f", "n"], klass=klass,
                       feminine=stem[:-3] + "ikA" if krt == "aka" else "")


def participle(spec: VerbSpec, krt: Krt) -> NominalSpec | None:
    """The usual stem of this kind, ready for `decline`. None for indeclinables and where the kind does not exist."""
    found = participles(spec, krt)
    return found[0] if found else None


def participles(spec: VerbSpec, krt: Krt) -> list[NominalSpec]:
    """Every permitted stem of this kind, the usual one first: nunna and nutta, kArya and kftya."""
    if krt in INDECLINABLE:
        return []
    verb = finite.verb_of(spec)
    return [nominal_spec(verb, krt, form.text.slp1) for form in nonfinite(spec, krt)]
