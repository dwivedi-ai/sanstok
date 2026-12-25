"""Nouns, adjectives, pronouns and numerals: every form, and why it looks that way.

Everything is generated from our own rules and tables (docs/research_notes, note 03 and note 08);
nothing here calls Vidyut. A form is built as "stem shape + ending + rule numbers", so that the
same data produces the table, the list of permitted forms and the explanation.

The stem
- SLP1. A hyphen may mark the joint of a compound: "BU-pati", "cora-Baya". It never appears in the
  output, but it tells the engine that the last member decides the class, and it unlocks the
  optional n/R of 8.4.11 (corabhayena, corabhayeRa). Without a hyphen the stem counts as one word.
- An adjective, participle or numeral is given in its masculine stem; its feminine stem is found by
  `feminine()` unless `spec.feminine` names it.

- Corpus spellings with the strong stem are understood: hanumant = hanumat, jagant = jagat, ahar = ahan.
- Grammarians' labels and bare consonants (liN, aR, l) have no table: `decline` returns an empty list.
- A noun in -a that is also marked feminine gets a feminine stem of its own: yojanA, kadalI.

`NominalSpec.klass` may be left empty; the class is then guessed from the stem. Set it to override:

  a            deva, phala. Also -ta, -mAna, -Ana, -tavya, -anIya, -ya: gata, laBamAna, kartavya
  A            mAlA                       A_root   viSvapA (root in -A)      A_mother  ambA
  i  u         kavi mati vAri, guru Denu maDu
  I            nadI                       I_s      lakzmI (keeps -H)
  I_root       DI, SrI, suDI (-iy-)       I_root_y senAnI, praDI (-y-)       I_name    yayI
  U            vaDU                       U_root   BU, svayamBU (-uv-)       U_root_v  KalapU (-v-)
  f_agent      kartf (kartAram)           f_kin    pitf, mAtf (pitaram)
  an           rAjan, Atman, nAman        an_short pUzan, aryaman            han       vftrahan
  in           guRin, tapasvin
  mat          DImat, Bagavat, and every -tavat: gatavat                     mahat     mahat
  as  is       manas candramas, havis Danus
  yas          Sreyas, garIyas            vas      vidvas, tasTivas (perfect participle)
  ac           pratyac, prAc              stop     any other consonant: vAc, marut, diS, gir

  Present and future participles in -at differ only in the neuter dual and the feminine stem:
  at           classes 1, 4, 10, causative, desiderative: gacCat -> gacCantI       (7.1.81)
  at_both      class 6, class 2 roots in -A, futures: tudat -> tudantI or tudatI   (7.1.80)
  at_weak      classes 2, 5, 7, 8, 9: sat, kurvat, sunvat, krIRat -> kurvatI
  at_redup     class 3, intensives and jakz, jAgf, daridrA, cakAs, SAs: dadat (no n in the
               masculine: dadat, dadatO)                                           (7.1.78)

  pron_t       anya, itara, katara (neuter anyat)          pron_m      sarva, viSva, eka
  pron_free    pUrva, para, sva (pUrvasmAt or pUrvAt)      pron_plural praTama, alpa (praTame)
  pron_order   dvitIya, tftIya (dvitIyasmE or dvitIyAya)

`feminine`, `comparative` and `superlative` all return a list, usual first; it is empty when the word has none.
`feminines.tsv` holds counts from real texts for words whose feminine the rules alone do not settle.
`explain_nominal(entry, features, text="")` explains the usual form, or the permitted form named by `text` (SLP1).
Internal helpers may change; import only the names in __all__.

Words with a table of their own (saKi, pati, go, paTin, tad, asmad, tri ...) report the class
"special" and need no klass.
"""

from .explain import explain_nominal
from .tables import comparative, decline, decline_cell, feminine, stem_class, stem_classes, superlative
from .transform import nominal_transformations

__all__ = ["comparative", "decline", "decline_cell", "explain_nominal", "feminine", "nominal_transformations",
           "stem_class", "stem_classes", "superlative"]
