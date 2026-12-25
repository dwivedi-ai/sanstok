"""The command `sanstok`: setup, serve, check, word, doctor, credits. Every line in Hindi and English."""

from __future__ import annotations

import argparse
import logging
import sys
import time
from collections.abc import Callable
from pathlib import Path

from . import paths, setup
from .contracts import Bi, CheckResult, Diagnostic

PORT = 8108
_MARKS = {"error": Bi(hi="गलती", en="error"), "check": Bi(hi="देखिए", en="check this"), "suggestion": Bi(hi="सुझाव", en="suggestion"),
          "unknown": Bi(hi="अनजान शब्द", en="unknown word")}
_OK, _FOUND, _FAILED = 0, 1, 2


def say(hi: str, en: str, *, to=None) -> None:
    print(hi, file=to or sys.stdout)
    print(en, file=to or sys.stdout, flush=True)


def _say(both: Bi, *, to=None) -> None:
    say(both.hi, both.en, to=to)


# ------------------------------------------------------------------ setup

class _Progress:
    """One line for each thing done; on a terminal the share runs along in place."""

    def __init__(self) -> None:
        self.item, self.text, self.start, self.moving = "", "", 0.0, sys.stdout.isatty()

    def __call__(self, item: setup.Item, text: str, share: float | None) -> None:
        if item.key != self.item:
            self.item, self.text, self.start = item.key, "", time.monotonic()
            print(f"\n{item.title.hi}\n{item.title.en}", flush=True)
        if share == 1.0 and not text:
            self._line(f"  ✓ {time.monotonic() - self.start:.0f} s", "\n")
        elif text and (text != self.text or self.moving):
            done = f" {share:.0%}" if share else ""
            self._line(f"  {text}{done}", "" if self.moving else "\n")
            self.text = text

    def _line(self, text: str, end: str) -> None:
        print(f"\r\033[K{text}" if self.moving else text, end=end, flush=True)


def _setup(asked: argparse.Namespace) -> int:
    again, only = asked.again or (), asked.only
    todo = setup.plan(again, only)
    if not todo:
        say("सब कुछ पहले से तैयार है।", "Everything is already here.")
        return _OK
    say(f"यहाँ रखा जाएगा: {paths.data_dir()}", f"It will be kept in: {paths.data_dir()}")
    say(f"ज़रूरी जगह: लगभग {setup.space_needed(todo)} MB। बीच में रोक सकते हैं; फिर चलाने पर आगे से शुरू होगा।",
        f"Room needed: about {setup.space_needed(todo)} MB. You may stop it at any time; it goes on from there when you run it again.")
    report = setup.run(_Progress(), again, only)
    print()
    for key, why in report.failed.items():
        title = next(i.title for i in setup.ITEMS if i.key == key)
        say(f"✗ {title.hi}: {why.hi}", f"  {title.en}: {why.en}", to=sys.stderr)
    if report.failed:
        return _FAILED
    say("तैयार। अब चलाइए: uv run sanstok serve", "Ready. Now run: uv run sanstok serve")
    return _OK


# ------------------------------------------------------------------ serve

def _serve(asked: argparse.Namespace) -> int:
    import uvicorn

    from .api import create_app
    from .api.guard import local_origin
    try:
        frontends = [local_origin(address) for address in asked.frontend]
    except ValueError:
        say("--frontend में इसी कंप्यूटर का पता दीजिए, जैसे http://localhost:5173", "--frontend takes an address on this computer, such as http://localhost:5173", to=sys.stderr)
        return _FAILED
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    say(f"चल रहा है: http://127.0.0.1:{asked.port}  (रोकने के लिए Ctrl+C)", f"Running at http://127.0.0.1:{asked.port}  (Ctrl+C to stop)")
    # No access log: the addresses hold what the person searched for.
    uvicorn.run(create_app(frontends), host="127.0.0.1", port=asked.port, access_log=False, log_level="warning", server_header=False)
    return _OK


# ------------------------------------------------------------------ check, word

def _place(text: str, at: int) -> str:
    before = text[:at]
    return f"{before.count(chr(10)) + 1}:{at - (before.rfind(chr(10)) + 1) + 1}"


def _show(text: str, found: Diagnostic) -> None:
    mark = _MARKS[found.level]
    print(f"\n{_place(text, found.start)}  {text[found.start:found.end]}  [{mark.hi} · {mark.en}]")
    print(f"  {found.title.hi}\n  {found.title.en}")
    for fix in found.fixes[:3]:
        print(f"  → {fix.result.strip()}")


def _check(asked: argparse.Namespace) -> int:
    from .api.learner import style_in_use
    from .checker import check
    try:
        text = sys.stdin.read() if asked.file == "-" else Path(asked.file).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        say("यह फ़ाइल पढ़ी नहीं जा सकी। यह UTF-8 में सादा पाठ होनी चाहिए।", "This file could not be read. It has to be plain text in UTF-8.", to=sys.stderr)
        return _FAILED
    result: CheckResult = check(text, style=style_in_use(asked.style))
    for found in result.diagnostics:
        _show(text, found)
    print()
    _say(result.summary)
    return _OK if result.ok else _FOUND


def _word(asked: argparse.Namespace) -> int:
    from . import dictionary, forms
    from .api.describing import brief
    found = dictionary.search(asked.word, limit=asked.limit)
    if not found.hits:
        say("यह शब्द नहीं मिला।", "This word was not found.")
        return _FOUND
    for n, hit in enumerate(found.hits):
        one = brief(hit.entry)
        typed = f"  ← {hit.form.text.deva}" if hit.matched == "form" and hit.form else ""
        print(f"\n{one.lemma.deva}  {one.lemma.iast}  ({one.kind.hi} · {one.kind.en}){typed}")
        print(f"  {one.meaning.hi}\n  {one.meaning.en}" if not one.hindi_missing else f"  {one.meaning.en}  (हिंदी अर्थ अभी नहीं)")
        if n == 0:
            for button in forms.family(hit.entry, upto=asked.level, tables=False).transformations:
                print(f"    {button.sample.text.deva}  {button.sample.text.iast}  — {button.title.hi} · {button.title.en}")
    return _OK


# ------------------------------------------------------------------ doctor, credits

def _doctor(_: argparse.Namespace) -> int:
    say(f"डेटा: {paths.data_dir()}", f"Data: {paths.data_dir()}")
    say(f"आपकी रचनाएँ: {paths.user_dir()}", f"Your writing: {paths.user_dir()}")
    wrong = 0
    print()
    for item in setup.ITEMS:
        there, spoilt = setup.is_there(item), setup.damaged(item)
        state = Bi(hi="नहीं है", en="missing") if not there else Bi(hi="ख़राब", en="damaged") if spoilt else Bi(hi="पुराना", en="out of date") \
            if not setup.is_fresh(item) else Bi(hi="ठीक", en="fine")
        wrong += state.en != "fine"
        print(f"{'✓' if state.en == 'fine' else '✗'} {item.title.hi} · {item.title.en}: {state.hi} · {state.en}" + "".join(f"\n    {name}" for name in spoilt))
    print()
    wrong += sum(not _opens(name, title, first) for name, (title, first) in _parts().items())
    wrong += _bad_lessons()
    from .writing import pdf_problem
    if why := pdf_problem():
        _say(why)
        wrong += 1
    if wrong:
        say("\nकमी पूरी करने के लिए चलाइए: uv run sanstok setup", "To mend what is missing, run: uv run sanstok setup")
        return _FOUND
    say("\nसब ठीक है।", "All is well.")
    return _OK


def _bad_lessons() -> int:
    """Lesson files that could not be used, for whoever writes them. The learner only misses the lesson."""
    from .learn import problems
    found = problems()
    if found:
        say(f"\nये पाठ-फ़ाइलें ठीक नहीं हैं ({len(found)}):", f"These lesson files have mistakes ({len(found)}):")
        for problem in found:
            print(f"    {problem.file} {problem.place}: {problem.message}")
    return len(found)


def _parts() -> dict[str, tuple[Bi, Callable[[], None]]]:
    from .api.parts import OPENING
    return OPENING


def _opens(name: str, title: Bi, first: Callable[[], None]) -> bool:
    start = time.monotonic()
    try:
        first()
    except paths.MissingData:
        problem = Bi(hi="डेटा नहीं है", en="its data is missing")
    except Exception as error:
        problem = Bi(hi=f"नहीं चला ({type(error).__name__})", en=f"does not work ({type(error).__name__})")
    else:
        print(f"✓ {title.hi} · {title.en}: {time.monotonic() - start:.1f} s", flush=True)
        return True
    print(f"✗ {title.hi} · {title.en}: {problem.hi} · {problem.en}", flush=True)
    return False


def _credits(asked: argparse.Namespace) -> int:
    from .api import credits
    if not asked.write:
        print(credits.as_markdown())
        return _OK
    readme = Path(asked.write)
    changed = credits.write_into(readme)
    say("श्रेय-सूची बदली गई।" if changed else "श्रेय-सूची पहले से सही है।", "The credits were updated." if changed else "The credits are already up to date.")
    return _OK


# ------------------------------------------------------------------ the command line

def _level(text: str) -> int:
    if text not in "12345" or len(text) != 1:
        raise argparse.ArgumentTypeError("1 to 5")
    return int(text)


def _port(text: str) -> int:
    if not text.isdecimal() or not 1024 <= int(text) <= 65535:
        raise argparse.ArgumentTypeError("1024 to 65535")
    return int(text)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sanstok", description="संस्कृत लिखना सीखिए · Learn to write Sanskrit")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    one = commands.add_parser("setup", help="भाषा का डेटा लाना और बनाना · fetch and build the language data")
    one.add_argument("--only", action="append", choices=setup.KEYS, help="only this item (may be given more than once)")
    one.add_argument("--again", action="append", choices=setup.KEYS, help="make this item anew, and what depends on it")
    one.set_defaults(run=_setup)

    one = commands.add_parser("serve", help="प्रोग्राम चलाना · run the program for the browser")
    one.add_argument("--port", type=_port, default=PORT)
    one.add_argument("--frontend", action="append", default=[], metavar="ADDRESS",
                     help="a page on this computer that may use it, such as http://localhost:5173 (may be given more than once)")
    one.set_defaults(run=_serve)

    one = commands.add_parser("check", help="किसी फ़ाइल की संस्कृत जाँचना · check the Sanskrit in a file")
    one.add_argument("file", metavar="FILE", help="a text file, or - for standard input")
    one.add_argument("--style", choices=("lasting", "simple", "traditional"))
    one.set_defaults(run=_check)

    one = commands.add_parser("word", help="शब्द का अर्थ और रूप · a word, its meaning and what it can become")
    one.add_argument("word", metavar="WORD")
    one.add_argument("--limit", type=int, choices=range(1, 21), default=3, metavar="1-20")
    one.add_argument("--level", type=_level, default=2, help="how many forms: 1 the first ones, 5 all")
    one.set_defaults(run=_word)

    one = commands.add_parser("doctor", help="क्या है, क्या नहीं है · what is here, what is missing")
    one.set_defaults(run=_doctor)

    one = commands.add_parser("credits", help="किनके काम पर यह बना है · whose work this stands on")
    one.add_argument("--write", metavar="README", help="put the list into this file")
    one.set_defaults(run=_credits)
    return parser


def main(arguments: list[str] | None = None) -> int:
    asked = _parser().parse_args(arguments)
    try:
        return asked.run(asked)
    except setup.SetupError as problem:
        _say(problem.message, to=sys.stderr)
    except paths.MissingData:
        say("भाषा का डेटा अभी नहीं है। चलाइए: uv run sanstok setup", "The language data is not here yet. Run: uv run sanstok setup", to=sys.stderr)
    except KeyboardInterrupt:
        say("\nरोका गया।", "Stopped.", to=sys.stderr)
    return _FAILED


if __name__ == "__main__":
    sys.exit(main())
