// The printed page of a lasting copy. All words come from data.json as plain strings, never as markup.
#let d = json("data.json")

#set document(title: d.title, author: d.author, date: datetime(year: d.date.at(0), month: d.date.at(1), day: d.date.at(2)))
// Fixed edges keep the lines even where two scripts meet; the space between lines leaves room for deep stacks.
#set text(font: d.fonts, size: 12pt, lang: "sa", fallback: false, spacing: 85%, top-edge: 0.75em, bottom-edge: -0.25em)
#set par(leading: 0.85em, spacing: 0.85em, justify: false)
#set page(
  paper: "a5",
  margin: (x: 18mm, top: 18mm, bottom: 20mm),
  footer: context align(center, text(size: 9pt, str(counter(page).get().first()).clusters().map(c => d.digits.at(int(c))).join())),
)
#show heading: set text(weight: "regular")
#show heading.where(level: 1): it => align(center, block(above: 0pt, below: 1.1em, text(size: 21pt, it.body)))
#show heading.where(level: 2): it => block(above: 2.2em, below: 1em, sticky: true, {
  text(size: 13pt, it.body)
  v(-0.5em)
  line(length: 100%, stroke: 0.4pt + luma(120))
})

// A run is ("text", words), ("keep", words that stay on one line) or ("break", "").
#let run((kind, words)) = if kind == "keep" { box(words) } else if kind == "break" { linebreak() } else { words }
// A short stanza stays on one page.
#let stanza(s) = block(breakable: not s.whole, above: 1.45em, below: 1.45em, for l in s.lines { par(l.map(run).join()) })
#let small(body) = text(size: 9.5pt, fill: luma(60), body)
#let both(pair, sep) = {
  text(lang: "hi", pair.hi)
  if pair.hi != "" and pair.en != "" and pair.hi != pair.en { sep }
  if pair.hi != pair.en { text(lang: "en", pair.en) }
}
#let facts(rows) = grid(
  columns: (32%, 1fr), column-gutter: 4mm, row-gutter: 0.8em,
  ..rows.map(r => (small(both(r.label, [ · ])), text(size: 10.5pt, both(r.value, linebreak())))).flatten()
)

#heading(level: 1, d.title)
#if d.date_line != "" { align(center, text(size: 10.5pt, d.date_line)) }
#v(0.8em)
#facts(d.facts)

#for s in d.sections {
  heading(level: 2, {
    text(lang: "hi", s.heading.hi)
    [ · ]
    text(size: 10.5pt, lang: "en", s.heading.en)
  })
  if s.note != none { small(both(s.note, linebreak())) }
  text(lang: s.lang, script: if s.script == none { auto } else { s.script }, for st in s.stanzas { stanza(st) })
  for g in s.glosses {
    par(hanging-indent: 1.2em, {
      text(size: 12pt, g.word)
      if g.latin != "" { [ (]; text(script: "latn", g.latin); [)] }
      [ — ]
      both(g.meaning, [; ])
    })
  }
}

#v(2.4em)
#block(breakable: false, {
  if d.closing_line != "" { align(center, block(below: 1.4em, text(size: 13pt, d.closing_line))) }
  line(length: 100%, stroke: 0.4pt + luma(120))
  facts(d.closing)
  if d.left_out.len() > 0 { v(0.6em) }
  for l in d.left_out { small(both(l, linebreak())); parbreak() }
})
