"""One web page that needs nothing else: no network, no scripts, the font inside."""

from __future__ import annotations

import base64
from html import escape

from ..contracts import Bi
from . import fonts
from .document import Document, Section

_STYLE = """
:root { color-scheme: light; }
body { margin: 0; background: #fbfaf7; color: #1d1b18; font: 1.2rem/1.9 "Lasting", "Shobhika", "Tiro Devanagari Sanskrit", serif; }
main { max-width: 38rem; margin: 0 auto; padding: 4rem 1.5rem 5rem; }
h1 { font-size: 2.2rem; line-height: 1.5; font-weight: normal; text-align: center; margin: 0; }
h2 { font-size: 1.2rem; font-weight: normal; margin: 3.5rem 0 1.2rem; padding-bottom: .3rem; border-bottom: 1px solid #b9b2a5; }
.en { font-size: .88em; color: #5b554b; }
.when, .close { text-align: center; }
.close { margin-top: 4rem; font-size: 1.35rem; }
dl { display: grid; grid-template-columns: minmax(8rem, 1fr) 2.2fr; gap: .5rem 1.5rem; margin: 2.5rem 0 0; font-size: 1.02rem; line-height: 1.7; }
dt { color: #5b554b; }
dd { margin: 0; }
dt span, dd span, .note span { display: block; }
.words { white-space: pre-wrap; overflow-wrap: anywhere; }
.note { font-size: .95rem; line-height: 1.7; color: #5b554b; }
.glosses { display: block; margin: 0; font-size: inherit; }
.glosses dt { color: inherit; margin-top: .8rem; }
.glosses dd { padding-left: 1.5rem; font-size: 1.05rem; }
@media (max-width: 34rem) { dl { display: block; } dt { margin-top: .9rem; } }
@media print { body { background: none; font-size: 12pt; } main { max-width: none; padding: 0; } h2 { break-after: avoid; } }
"""


def render(document: Document) -> str:
    piece = document.piece
    facts = _facts(document.facts)
    left_out = "".join(f'<p class="note">{_both(b)}</p>' for b in document.left_out)
    close = f'<p class="close" lang="sa">{escape(document.closing_line)}</p>' if document.closing_line else ""
    author = f'<meta name="author" content="{escape(piece.author)}">\n' if piece.author else ""
    return f"""<!DOCTYPE html>
<html lang="sa">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; font-src data:">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(document.title)}</title>
{author}<style>{_font()}{_STYLE}</style>
</head>
<body>
<main>
<header>
<h1>{escape(document.title)}</h1>
<p class="when">{escape(document.date_line)}</p>
{facts}
</header>
{"".join(map(_section, document.sections))}
<footer>
{close}
{_facts(document.closing)}
{left_out}
</footer>
</main>
</body>
</html>
"""


def _font() -> str:
    path = fonts.folder() / fonts.MAIN
    if not path.is_file():
        return ""
    data = base64.b64encode(path.read_bytes()).decode()
    return ("/* Font: Shobhika, (c) 2016 IIT Bombay, SIL Open Font License 1.1 */\n"
            f'@font-face {{ font-family: "Lasting"; src: url(data:font/otf;base64,{data}) format("opentype"); }}')


def _both(text: Bi) -> str:
    if text.hi == text.en:
        return f"<span>{_words(text.hi)}</span>"
    return f'<span lang="hi">{_words(text.hi)}</span><span class="en" lang="en">{_words(text.en)}</span>'


def _words(text: str) -> str:
    # a bare carriage return would be read back as a line feed
    return escape(text).replace("\r", "&#13;")


def _facts(rows: list[tuple[Bi, Bi]]) -> str:
    return "<dl>\n" + "".join(f"<dt>{_both(label)}</dt><dd>{_both(value)}</dd>\n" for label, value in rows) + "</dl>"


def _section(section: Section) -> str:
    lang = "" if section.lang == "und" else section.lang
    note = f'<p class="note">{_both(section.note)}</p>\n' if section.note else ""
    body = f'<div class="words" lang="{lang}">{_words(section.body)}</div>\n' if section.body else ""
    if section.glosses:
        body += '<dl class="glosses">\n' + "".join(
            f'<dt><span lang="sa">{_words(g.word.deva)}</span> <span class="en" lang="sa-Latn">{_words(g.word.iast)}'
            f"</span></dt><dd>{_both(g.meaning)}</dd>\n" for g in section.glosses) + "</dl>\n"
    return (f'<section id="{section.id}">\n<h2><span lang="hi">{escape(section.heading.hi)}</span> · '
            f'<span class="en" lang="en">{escape(section.heading.en)}</span></h2>\n{note}{body}</section>\n')
