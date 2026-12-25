"""Nothing a person writes may ever be lost or silently changed."""

from __future__ import annotations

import errno
import os
import stat
import threading
import time

import pytest

from sanstok import writing as w
from sanstok.writing import files, names, store

OLD = "अहं ग्रामे अवसम् ।\n"
NEW = "अहं नगरे वसामि ।\nतत्र मम मित्रम् अस्ति ॥ १ ॥\n"

STRANGE_TITLES = [
    "मम बाल्यम्", "🙂🙏", "a/b\\c", "../../etc/passwd", "", "   ", ".", "..", "CON", "x" * 5000, "क्ष्म्य" * 800,
    "yes", "null", "~", "2026", "2026-12-24", "- a", "a: b # c", "'", '"', "{a}", "*x", "&x", "!!python/object", "%x",
    "line\nbreak", "tab\there", " spaces ", "\u2028\x85\u200d", "\x00\x07", "ॐ", "தமிழ்", "a" + "\u0301" * 50,
]


# ------------------------------------------------------------------ plain use

def test_folder_name_is_readable():
    piece = w.create("memoir", "मम बाल्यम्")
    assert piece.id == f"{piece.created[:10]}-mama-balyam"


@pytest.mark.parametrize("title", STRANGE_TITLES)
def test_any_title_is_kept_and_stays_inside_the_folder(title, pieces):
    piece = w.create("journal", title, text=NEW)
    assert w.get(piece.id) == piece
    assert piece.title == title
    assert [p.name for p in pieces.iterdir() if p.name != ".lock"] == [piece.id]
    assert piece.id.isascii() and len(piece.id) < 80


def test_same_title_twice():
    ids = {w.create("journal", "दिनम्").id for _ in range(3)}
    assert len(ids) == 3


@pytest.mark.parametrize("text", [
    "", "a\r\nb\rc\n", "\n\n x \n\n", "क्‍ष लिड्‌भिः", "\x00\x1f", "🙂" * 10, "é e\u0301", "---\n...\n", "\t"])
def test_text_file_holds_exactly_what_was_written(text, pieces):
    piece = w.create("journal", "x", text=text)
    assert (pieces / piece.id / "text.txt").read_bytes() == text.encode("utf-8")
    assert w.get(piece.id).text == text


def test_all_fields_come_back():
    from sanstok.contracts import Bi, Gloss, Sa

    gloss = Gloss(word=Sa(slp1="satya", deva="सत्यम्", iast="satyam"), meaning=Bi(hi="सच: 'सही'", en="truth # yes"))
    piece = w.create("essay", "सत्यम्", text=NEW, author="क: ख", place="काशी", audience="सबके लिए\nऔर", purpose="- क्यों",
                     translation_hi="हिंदी\n", translation_en="English\r\n", explanation="व्याख्या", glosses=[gloss],
                     licence="CC BY-SA 4.0", helped=True)
    assert w.get(piece.id) == piece
    changed = w.save(piece.model_copy(update={"translation_en": "", "glosses": [], "helped": False}))
    assert w.get(piece.id) == changed
    assert changed.translation_en == "" and changed.glosses == []


def test_long_parts_are_files_of_their_own_and_empty_ones_are_absent(pieces):
    piece = w.create("essay", "x", text=OLD, translation_hi="मैं गाँव में रहता था।")
    present = {p.name for p in (pieces / piece.id).iterdir()}
    assert present == {"text.txt", "about.yaml", "translation-hindi.txt", "history"}


def test_very_long_text(pieces):
    text = "कोऽन्यः कालमतिक्रान्तं नेतुं प्रत्यक्षतां क्षमः ।\n" * 40_000         # about two million characters
    started = time.perf_counter()
    piece = w.create("memoir", "दीर्घम्", text=text)
    piece = w.save(piece.model_copy(update={"text": text + "अन्तः"}))
    assert w.get(piece.id).text == text + "अन्तः"
    assert w.get(piece.id, 1).text == text
    assert time.perf_counter() - started < 5


def test_folders_are_private(pieces):
    piece = w.create("journal", "x", text=OLD)
    assert stat.S_IMODE((pieces / piece.id).stat().st_mode) == 0o700
    assert stat.S_IMODE((pieces / piece.id / "text.txt").stat().st_mode) == 0o600


# ------------------------------------------------------------------ versions

def test_every_save_keeps_the_earlier_version():
    piece = w.create("journal", "x", text="एकम्")
    for text in ("द्वे", "त्रीणि"):
        piece = w.save(piece.model_copy(update={"text": text}))
    assert piece.version == 3
    assert [v.version for v in w.history(piece.id)] == [3, 2, 1]
    assert [w.get(piece.id, n).text for n in (1, 2, 3)] == ["एकम्", "द्वे", "त्रीणि"]
    assert not any(v.outside for v in w.history(piece.id))


def test_saving_without_a_change_makes_no_version():
    piece = w.create("journal", "x", text=OLD)
    assert w.save(piece) == piece
    assert len(w.history(piece.id)) == 1


def test_restore_brings_back_an_old_version_and_loses_nothing():
    piece = w.create("journal", "x", text=OLD)
    w.save(piece.model_copy(update={"text": NEW}))
    back = w.restore(piece.id, 1)
    assert (back.text, back.version) == (OLD, 3)
    assert w.get(piece.id, 2).text == NEW


def test_finish_marks_the_piece_and_refuses_an_empty_one():
    piece = w.create("journal", "x", text=OLD)
    assert w.finish(piece.id).status == "finished"
    with pytest.raises(w.WritingError):
        w.finish(w.create("journal", "y", text="  \n").id)


def test_list_is_newest_first(clock):
    a = w.create("journal", "a", text=OLD)
    clock.forward(minutes=1)
    b = w.create("letter", "b", text=OLD)
    assert [p.id for p in w.list_pieces()] == [b.id, a.id]
    clock.forward(minutes=1)
    w.save(a.model_copy(update={"text": NEW}))
    assert [p.id for p in w.list_pieces()] == [a.id, b.id]
    assert [p.id for p in w.list_pieces("letter")] == [b.id]


def test_reading_an_empty_library_creates_nothing(private_folder):
    assert w.list_pieces() == []
    with pytest.raises(w.NotFound):
        w.get("2026-12-24-x")
    assert not private_folder.exists()


# ------------------------------------------------------------------ trash

def test_delete_moves_to_trash_with_all_versions(private_folder):
    piece = w.create("journal", "x", text=OLD)
    piece = w.save(piece.model_copy(update={"text": NEW}))
    w.delete(piece.id)
    assert w.list_pieces() == []
    assert (private_folder / "trash" / piece.id / "text.txt").read_text(encoding="utf-8") == NEW
    assert w.create("journal", "x").id != piece.id                  # so that undo always has a free place
    assert w.undo_delete(piece.id) == piece
    assert w.get(piece.id, 1).text == OLD


# ------------------------------------------------------------------ ids that try to leave the folder

@pytest.mark.parametrize("bad", ["", ".", "..", "../x", "a/b", "/etc", "a\\b", "x\x00", ".lock", " x", "C:x", "x" * 300, "a\nb"])
def test_bad_ids_are_refused_everywhere(bad, private_folder):
    w.create("journal", "x", text=OLD)
    for use in (w.get, w.delete, w.history, w.finish, w.undo_delete, w.end_sample, lambda i: w.restore(i, 1),
                lambda i: w.export(i, private_folder / "out")):
        with pytest.raises(w.BadId):
            use(bad)
    piece = w.list_pieces()[0]
    with pytest.raises(w.BadId):
        w.save(piece.model_copy(update={"id": bad}))


def test_a_link_out_of_the_folder_is_refused(pieces, tmp_path):
    w.create("journal", "x")
    (tmp_path / "elsewhere").mkdir()
    (tmp_path / "elsewhere" / "text.txt").write_text("secret")
    (pieces / "link").symlink_to(tmp_path / "elsewhere")
    with pytest.raises(w.BadId):
        w.get("link")
    assert len(w.list_pieces()) == 1


# ------------------------------------------------------------------ edits made in another program

def test_an_outside_edit_becomes_a_version_of_its_own(pieces):
    piece = w.create("journal", "x", text=OLD)
    (pieces / piece.id / "text.txt").write_text(NEW, encoding="utf-8")
    found = w.get(piece.id)
    assert (found.text, found.version) == (NEW, 2)
    assert [v.outside for v in w.history(piece.id)] == [True, False]
    assert w.get(piece.id).version == 2                            # reading again adds nothing
    saved = w.save(found.model_copy(update={"text": NEW + "पुनः"}))
    assert saved.version == 3 and w.get(piece.id, 2).text == NEW and w.get(piece.id, 1).text == OLD


def test_saving_over_an_outside_edit_is_refused_and_both_texts_survive(pieces):
    loaded = w.create("journal", "x", text=OLD)
    top = pieces / loaded.id / "text.txt"
    top.write_text("बाहर से", encoding="utf-8")
    for _ in range(2):                                             # trying twice keeps one copy
        with pytest.raises(w.Conflict):
            w.save(loaded.model_copy(update={"text": NEW}))
    assert top.read_text(encoding="utf-8") == "बाहर से"
    kept = list((pieces / loaded.id).glob("not-merged-*.txt"))
    assert [k.read_text(encoding="utf-8") for k in kept] == [NEW]


def test_a_second_outside_edit_after_loading_is_noticed_too(pieces):
    piece = w.create("journal", "x", text=OLD)
    top = pieces / piece.id / "text.txt"
    top.write_text("प्रथमम्", encoding="utf-8")
    loaded = w.get(piece.id)
    top.write_text("द्वितीयम्", encoding="utf-8")
    with pytest.raises(w.Conflict):
        w.save(loaded.model_copy(update={"text": NEW}))
    assert w.get(piece.id).text == "द्वितीयम्"
    assert w.get(piece.id, 2).text == "प्रथमम्"


def test_an_outside_edit_that_goes_back_to_an_old_text_is_respected(pieces):
    piece = w.create("journal", "x", text=OLD)
    piece = w.save(piece.model_copy(update={"text": NEW}))
    (pieces / piece.id / "text.txt").write_text(OLD, encoding="utf-8")
    assert w.get(piece.id).text == OLD
    (pieces / piece.id / "text.txt").write_text(NEW, encoding="utf-8")
    assert w.get(piece.id).text == NEW
    assert w.get(piece.id).version == 4


@pytest.mark.parametrize("data, text", [
    (b"\xef\xbb\xbf" + NEW.encode(), NEW), (NEW.encode("utf-16"), NEW), (b"\xffabc\xe0", "\ufffdabc\ufffd"), (b"", "")])
def test_other_encodings_are_read_and_their_bytes_kept(pieces, data, text):
    piece = w.create("journal", "x", text=OLD)
    (pieces / piece.id / "text.txt").write_bytes(data)
    found = w.get(piece.id)
    assert found.text == text
    w.save(found.model_copy(update={"text": "नवम्"}))
    assert (pieces / piece.id / "history" / "0002" / "text.txt").read_bytes() == data


def test_facts_edited_by_hand(pieces):
    piece = w.create("journal", "x", text=OLD, author="क")
    about = pieces / piece.id / "about.yaml"
    about.write_text(about.read_text(encoding="utf-8").replace("title: x", "title: 2026")
                     .replace("kind: journal", "kind: letter") + "my_note: रखो\nhelped: maybe\n", encoding="utf-8")
    found = w.get(piece.id)
    assert (found.title, found.kind, found.author, found.helped) == ("2026", "letter", "क", False)
    w.save(found.model_copy(update={"text": NEW}))
    assert "my_note: रखो" in about.read_text(encoding="utf-8")


@pytest.mark.parametrize("damage", ["title: [unclosed", "", "just words", "\x00\x01"])
def test_a_broken_facts_file_does_not_hide_the_text(pieces, damage):
    piece = w.create("journal", "मम", text=OLD, author="क")
    (pieces / piece.id / "about.yaml").write_text(damage, encoding="utf-8")
    found = w.get(piece.id)
    assert (found.text, found.title, found.author) == (OLD, "मम", "क")
    assert (pieces / piece.id / "about-unreadable.yaml").read_text(encoding="utf-8") == damage
    assert w.save(found.model_copy(update={"text": NEW})).text == NEW


@pytest.mark.parametrize("lost", ["text.txt", "about.yaml"])
def test_a_file_deleted_by_accident_comes_back(pieces, lost):
    piece = w.create("journal", "मम", text=OLD)
    (pieces / piece.id / lost).unlink()
    assert w.get(piece.id) == piece
    assert (pieces / piece.id / lost).exists()


def test_a_folder_made_by_hand_is_a_piece(pieces):
    w.create("journal", "x")
    (pieces / "मेरी कविता").mkdir()
    (pieces / "मेरी कविता" / "text.txt").write_text(NEW, encoding="utf-8")
    piece = next(p for p in w.list_pieces() if p.id == "मेरी कविता")
    assert (piece.text, piece.title) == (NEW, "मेरी कविता")
    saved = w.save(piece.model_copy(update={"text": OLD, "title": "कविता"}))
    assert w.get("मेरी कविता") == saved
    assert w.get("मेरी कविता", 1).text == NEW


# ------------------------------------------------------------------ crashes

_STEPS = ["fsync", "replace", "rename", "open", "mkdir", "unlink"]


def _die_at(step: int) -> None:
    """Make this process vanish, as in a power cut, at the given call into the operating system."""
    left = [step]

    def dying(real):
        def call(*args, **kwargs):
            if left[0] == 0:
                os._exit(9)
            left[0] -= 1
            return real(*args, **kwargs)
        return call

    for name in _STEPS:
        setattr(os, name, dying(getattr(os, name)))


def _in_a_process_that_dies(step: int, work) -> bool:
    """Run `work` in a copy of this process. True if it was killed before it finished."""
    child = os.fork()
    if child == 0:
        try:
            _die_at(step)
            work()
            os._exit(0)
        except BaseException:
            os._exit(7)
    code = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
    assert code in (0, 9)
    return code == 9


@pytest.mark.skipif(not hasattr(os, "fork"), reason="needs fork")
def test_a_power_cut_at_any_moment_of_a_save(pieces):
    step, results = 0, set()
    while True:
        piece = w.create("journal", f"piece {step}", text=OLD, translation_en="old")
        new = piece.model_copy(update={"text": NEW, "translation_en": "", "translation_hi": "नया", "author": "क"})
        died = _in_a_process_that_dies(step, lambda: w.save(new))     # noqa: B023
        found = w.get(piece.id)
        # all old or all new, never a mixture
        if found.text == OLD:
            assert found == piece
        else:
            assert found.model_copy(update={"updated": ""}) == new.model_copy(update={"version": 2, "updated": ""})
        assert (pieces / piece.id / "text.txt").read_text(encoding="utf-8") == found.text
        after = w.save(found.model_copy(update={"text": "ततः परम्"}))
        assert w.get(piece.id) == after
        assert not list((pieces / piece.id).rglob(files.TEMPORARY + "*"))
        results.add(found.text)
        if not died:
            break
        step += 1
    assert step > 15 and results == {OLD, NEW}


@pytest.mark.skipif(not hasattr(os, "fork"), reason="needs fork")
def test_a_power_cut_while_creating_leaves_a_whole_piece_or_none():
    step = 0
    while _in_a_process_that_dies(step, lambda: w.create("journal", f"new {step}", text=NEW)):     # noqa: B023
        assert all(p.text == NEW for p in w.list_pieces())
        step += 1
    assert step > 5


def test_a_full_disk_at_any_moment(pieces, monkeypatch):
    real = files.write_new
    for step in range(12):
        piece = w.create("journal", f"piece {step}", text=OLD)
        left = [step]

        def full(path, data, mode=0o600):
            if left[0] <= 0:                                         # noqa: B023
                path.write_bytes(data[: len(data) // 2])             # half a file, then no space
                raise OSError(errno.ENOSPC, "No space left on device", str(path))
            left[0] -= 1                                             # noqa: B023
            real(path, data, mode)

        with monkeypatch.context() as patch:
            patch.setattr(files, "write_new", full)
            try:
                saved = w.save(piece.model_copy(update={"text": NEW}))
            except w.StorageError as error:
                assert str(pieces) not in str(error)
                saved = piece
            assert w.get(piece.id) == saved                          # readable while the disk is still full
        assert w.get(piece.id) == saved
        assert (pieces / piece.id / "text.txt").read_text(encoding="utf-8") == saved.text


def test_two_programs_at_once_lose_nothing():
    piece = w.create("journal", "x", text="")

    def work(name: str) -> None:
        for n in range(10):
            while True:
                now = w.get(piece.id)
                try:
                    w.save(now.model_copy(update={"text": f"{now.text}{name}{n}\n"}))
                    break
                except w.Conflict:
                    continue

    threads = [threading.Thread(target=work, args=(name,)) for name in "कख"]
    [t.start() for t in threads]
    [t.join() for t in threads]
    found = w.get(piece.id)
    assert sorted(found.text.split()) == sorted(f"{a}{n}" for a in "कख" for n in range(10))
    assert found.version == 21


# ------------------------------------------------------------------ privacy

def test_errors_never_repeat_what_was_written(caplog, pieces, monkeypatch):
    secret = "गुप्तम्"
    piece = w.create("journal", secret, text=secret)
    raised = []

    def attempt(action):
        with pytest.raises(w.WritingError) as caught:
            action()
        raised.append(caught.value)

    attempt(lambda: w.create(secret, "x"))
    attempt(lambda: w.create("journal", "x", nothing=secret))
    attempt(lambda: w.create("journal", secret, text=secret + "\ud800"))
    attempt(lambda: w.get(secret))
    (pieces / piece.id / "text.txt").write_text("x")
    attempt(lambda: w.save(piece.model_copy(update={"text": secret * 2})))
    monkeypatch.setattr(files, "write_folder", lambda *a, **k: (_ for _ in ()).throw(OSError(28, "full", secret)))
    attempt(lambda: w.save(w.get(piece.id).model_copy(update={"text": secret * 3})))
    for error in raised:
        shown = f"{error} {error.message} {error.args}"
        assert secret not in shown and names.slug(secret) not in shown
        assert error.message.hi and error.message.en
        assert error.__suppress_context__ or error.__context__ is None
    assert caplog.text == ""


def test_store_module_uses_no_fixed_place(private_folder):
    assert store.pieces_dir().is_relative_to(private_folder)
    assert store.trash_dir().is_relative_to(private_folder)


def test_facts_survive_any_characters():
    import random

    chance = random.Random(1)
    letters = "अ क्\u093f\u200c\u200d ab \"'#:-\\[]{}|>%@`!&*?,=\t\n\r\x00\x7f\x85\u2028\u2029\ufeff🙂é0~"
    piece = w.create("journal", "x", text=OLD)
    for _ in range(300):
        title, purpose = ("".join(chance.choices(letters, k=chance.randrange(1, 40))) for _ in range(2))
        piece = w.save(piece.model_copy(update={"title": title, "purpose": purpose}))
        assert w.get(piece.id) == piece


def test_the_trash_can_be_listed(private_folder):
    assert w.list_trash() == []
    kept, first, second = (w.create("journal", title) for title in ("एकम्", "द्वे", "त्रीणि"))
    w.delete(first.id)
    w.delete(second.id)
    assert {p.id for p in w.list_trash()} == {first.id, second.id} and [p.id for p in w.list_pieces()] == [kept.id]
    w.undo_delete(first.id)
    assert [p.id for p in w.list_trash()] == [second.id]


def test_only_what_has_changed_is_read_again(pieces, monkeypatch):
    """The list is asked for at every check of a text: after years of writing it must not read everything each time."""
    made = [w.create("journal", str(i), text="अ") for i in range(5)]
    w.list_pieces()
    read, real = [], store._current
    monkeypatch.setattr(store, "_current", lambda folder: read.append(folder.name) or real(folder))
    assert len(w.list_pieces()) == 5 and w.running_sample() is None and read == []
    text, times = pieces / made[2].id / "text.txt", (pieces / made[2].id / "text.txt").stat()
    text.write_text("आ", encoding="utf-8")                                 # another program, same length ...
    os.utime(text, ns=(times.st_atime_ns, times.st_mtime_ns))               # ... and it puts the old time back
    assert {p.text for p in w.list_pieces()} == {"अ", "आ"} and set(read) == {made[2].id}


def test_a_list_can_be_changed_without_changing_the_next_one():
    w.create("journal", "एकम्")
    w.list_pieces()[0].title = "अन्यत्"
    assert w.list_pieces()[0].title == "एकम्"
